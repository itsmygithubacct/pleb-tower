#!/usr/bin/env python3
"""Level Pleb Tower's audio bank to a written mix policy.

Every WAV is measured with ITU-R BS.1770 K-weighting (standard library only):
music by gated integrated loudness, effects by their loudest 400 ms
momentary block. Each cue belongs to a tier with a target loudness, and each
variant gets its own runtime gain so that variants of one cue match and tiers
sit in a fixed order. The WAV files are never rewritten; only manifest gains
change, so source hashes and provenance stay valid.

    python3 tools/audio_mix.py           # check the manifest against the policy
    python3 tools/audio_mix.py --write   # measure and store gains in the manifest
    python3 tools/audio_mix.py --report  # print the per-cue table
"""

from __future__ import annotations

import argparse
import array
import json
import math
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

GAME_ROOT = Path(__file__).resolve().parents[1]
BLOCK_SECONDS = 0.4
HOP_SECONDS = 0.1
ABSOLUTE_GATE = -70.0
RELATIVE_GATE = 10.0
MIN_GAIN = 0.2
MAX_GAIN = 2.0
PEAK_CEILING = 1.0  # Full scale after the cue gain; the buses add ~7 dB of headroom.
MEASURE_TOLERANCE_DB = 0.05

# Target loudness in LUFS for each tier, before the runtime buses. Music is
# measured integrated; effects by their loudest momentary block.
TIERS: dict[str, float] = {
    "music-loop": -27.0,   # title, build and wave beds under the action
    "music-boss": -25.0,   # the final wave pushes a little harder
    "music-sting": -26.0,  # victory and defeat stings
    "tick": -28.0,         # cursor ticks, several per second
    "interface": -24.0,    # menus, pause and mode toggles
    "combat": -19.0,       # weapons, impacts and enemy chatter, often stacked
    "action": -17.0,       # the player's own purchases and repairs
    "alert": -14.0,        # wave, integrity, boss and outcome alerts
}

CUE_TIERS: dict[str, str] = {
    "music.title": "music-loop",
    "music.build": "music-loop",
    "music.wave": "music-loop",
    "music.boss": "music-boss",
    "music.victory": "music-sting",
    "music.defeat": "music-sting",
    "ui.cursor": "tick",
    "ui.confirm": "interface",
    "ui.cancel": "interface",
    "ui.invalid": "interface",
    "build.mode": "interface",
    "state.pause": "interface",
    "fire.rapid": "combat",
    "fire.artillery": "combat",
    "fire.control": "combat",
    "fire.antiair": "combat",
    "fire.disable": "combat",
    "impact.impact": "combat",
    "impact.pierce": "combat",
    "impact.splash": "combat",
    "impact.deflect": "combat",
    "impact.hardened": "combat",
    "impact.shield_break": "combat",
    "unit.spawn": "combat",
    "unit.death": "combat",
    "unit.split": "combat",
    "unit.emit": "combat",
    "unit.suppressor_halt": "combat",
    "fixture.hit": "combat",
    "build.place": "action",
    "build.sell": "action",
    "build.repair": "action",
    "build.upgrade": "action",
    "build.reroute": "action",
    "fixture.repaired": "action",
    "fixture.critical": "alert",
    "fixture.destroyed": "alert",
    "unit.boss_entrance": "alert",
    "unit.boss_split": "alert",
    "state.wave_incoming": "alert",
    "state.wave_cleared": "alert",
    "state.integrity_lost": "alert",
    "state.integrity_critical": "alert",
    "state.campaign_unlock": "alert",
    "state.victory": "alert",
    "state.defeat": "alert",
}


class MixError(ValueError):
    """The manifest does not follow the mix policy."""


def _k_weighting(rate: int) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """BS.1770 shelf and RLB high-pass biquads, derived for any sample rate."""
    gain_db = 3.999843853973347
    k = math.tan(math.pi * 1681.974450955533 / rate)
    q = 0.7071752369554196
    vh = 10.0 ** (gain_db / 20.0)
    vb = vh ** 0.4996667741545416
    a0 = 1.0 + k / q + k * k
    shelf = ((vh + vb * k / q + k * k) / a0, 2.0 * (k * k - vh) / a0,
             (vh - vb * k / q + k * k) / a0,
             2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0)
    k = math.tan(math.pi * 38.13547087602444 / rate)
    q = 0.5003270373238773
    a0 = 1.0 + k / q + k * k
    highpass = (1.0, -2.0, 1.0,
                2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0)
    return shelf, highpass


def _biquad(samples: list[float], c: tuple[float, ...]) -> list[float]:
    b0, b1, b2, a1, a2 = c
    out = [0.0] * len(samples)
    x1 = x2 = y1 = y2 = 0.0
    for index, value in enumerate(samples):
        y = b0 * value + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, value, y1, y
        out[index] = y
    return out


def _lufs(mean_square: float) -> float:
    return -0.691 + 10.0 * math.log10(mean_square) if mean_square > 0.0 else -200.0


def measure(path: Path | str) -> dict[str, float]:
    """Integrated and maximum momentary loudness (LUFS) and sample peak."""
    with wave.open(str(path), "rb") as wav:
        rate = wav.getframerate()
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
            raise MixError(f"{path}: expected mono 16-bit PCM")
        pcm = array.array("h")
        pcm.frombytes(wav.readframes(wav.getnframes()))
    if sys.byteorder != "little":
        pcm.byteswap()
    samples = [value / 32768.0 for value in pcm]
    peak = max((abs(value) for value in samples), default=0.0)
    shelf, highpass = _k_weighting(rate)
    weighted = _biquad(_biquad(samples, shelf), highpass)
    block = round(BLOCK_SECONDS * rate)
    hop = round(HOP_SECONDS * rate)
    running = [0.0]
    total = 0.0
    for value in weighted:
        total += value * value
        running.append(total)
    if len(weighted) < block:
        # A sound shorter than one block is heard against the silence after it.
        blocks = [total / block]
    else:
        blocks = [(running[start + block] - running[start]) / block
                  for start in range(0, len(weighted) - block + 1, hop)]
    gated = [ms for ms in blocks if _lufs(ms) > ABSOLUTE_GATE]
    integrated = -200.0
    if gated:
        threshold = _lufs(sum(gated) / len(gated)) - RELATIVE_GATE
        kept = [ms for ms in gated if _lufs(ms) > threshold]
        integrated = _lufs(sum(kept) / len(kept))
    return {
        "integrated_lufs": round(integrated, 2),
        "momentary_max_lufs": round(_lufs(max(blocks)), 2),
        "peak": round(peak, 6),
    }


def _metric(cue_id: str) -> str:
    return "integrated_lufs" if cue_id.startswith("music.") else "momentary_max_lufs"


def gain_for(cue_id: str, loudness: dict[str, float]) -> float:
    """The runtime gain that brings one measured variant to its tier."""
    tier = CUE_TIERS.get(cue_id)
    if tier is None:
        raise MixError(f"cue has no mix tier: {cue_id}")
    gain = 10.0 ** ((TIERS[tier] - loudness[_metric(cue_id)]) / 20.0)
    if loudness["peak"] > 0.0:
        gain = min(gain, PEAK_CEILING / loudness["peak"])
    return round(max(MIN_GAIN, min(MAX_GAIN, gain)), 4)


def _measure_bank(audio_root: Path, files: list[str]) -> list[dict[str, float]]:
    paths = [audio_root / name for name in files]
    with ProcessPoolExecutor() as pool:
        return list(pool.map(measure, paths))


def apply(manifest: dict[str, Any], audio_root: Path) -> None:
    """Measure every variant and store its loudness and runtime gain."""
    cues = manifest["cues"]
    unknown = sorted(set(cues) - set(CUE_TIERS))
    if unknown:
        raise MixError(f"cues without a mix tier: {unknown}")
    files = [name for cue in cues.values() for name in cue["files"]]
    measured = dict(zip(files, _measure_bank(audio_root, files)))
    for cue_id, cue in cues.items():
        cue["mix_tier"] = CUE_TIERS[cue_id]
        cue["loudness"] = [measured[name] for name in cue["files"]]
        cue["gains"] = [gain_for(cue_id, measured[name]) for name in cue["files"]]
        cue.pop("gain", None)
    manifest["mix"] = {
        "method": "ITU-R BS.1770 K-weighting; music by gated integrated "
                  "loudness, effects by the loudest 400 ms momentary block",
        "tiers_lufs": dict(TIERS),
        "gain_range": [MIN_GAIN, MAX_GAIN],
        "peak_ceiling": PEAK_CEILING,
    }


def check(manifest: dict[str, Any], audio_root: Path) -> list[str]:
    """Problems between the manifest, the WAV files and the policy."""
    problems: list[str] = []
    cues = manifest.get("cues", {})
    if manifest.get("mix", {}).get("tiers_lufs") != TIERS:
        problems.append("manifest mix tiers differ from tools/audio_mix.py")
    files = [name for cue in cues.values() for name in cue.get("files", [])]
    measured = dict(zip(files, _measure_bank(audio_root, files)))
    for cue_id, cue in sorted(cues.items()):
        if cue.get("mix_tier") != CUE_TIERS.get(cue_id):
            problems.append(f"{cue_id}: mix tier {cue.get('mix_tier')!r}")
            continue
        stored = cue.get("loudness", [])
        gains = cue.get("gains", [])
        if len(stored) != len(cue["files"]) or len(gains) != len(cue["files"]):
            problems.append(f"{cue_id}: one loudness and gain per variant required")
            continue
        for name, row, gain in zip(cue["files"], stored, gains):
            now = measured[name]
            for key in ("integrated_lufs", "momentary_max_lufs"):
                if abs(now[key] - row.get(key, math.inf)) > MEASURE_TOLERANCE_DB:
                    problems.append(f"{name}: {key} {now[key]} but manifest {row.get(key)}")
            if gain != gain_for(cue_id, row):
                problems.append(f"{name}: gain {gain} but policy {gain_for(cue_id, row)}")
            if gain * now["peak"] > PEAK_CEILING + 1e-4:
                problems.append(f"{name}: peak {gain * now['peak']:.3f} after gain")
    return problems


def report(manifest: dict[str, Any]) -> None:
    for cue_id, cue in sorted(manifest["cues"].items(),
                              key=lambda item: (item[1]["mix_tier"], item[0])):
        metric = _metric(cue_id)
        levels = [row[metric] + 20.0 * math.log10(gain)
                  for row, gain in zip(cue["loudness"], cue["gains"])]
        raw = [row[metric] for row in cue["loudness"]]
        print(f"{cue_id:<26} {cue['mix_tier']:<11} target {TIERS[cue['mix_tier']]:6.1f} "
              f"raw {min(raw):6.1f}..{max(raw):6.1f} mixed {min(levels):6.1f}..{max(levels):6.1f} "
              f"gains {', '.join(f'{gain:.3f}' for gain in cue['gains'])}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--audio-root", type=Path, default=GAME_ROOT / "assets/audio")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--report", action="store_true")
    args = parser.parse_args()
    path = args.audio_root / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if args.write:
        apply(manifest, args.audio_root)
        path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"audio mix written: {sum(len(c['files']) for c in manifest['cues'].values())} variants")
        return 0
    if args.report:
        report(manifest)
        return 0
    problems = check(manifest, args.audio_root)
    for problem in problems:
        print(f"FAIL {problem}", file=sys.stderr)
    if not problems:
        print(f"PASS audio-mix cues={len(manifest['cues'])} tiers={len(TIERS)}")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
