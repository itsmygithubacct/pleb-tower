# Pleb Tower

Pleb Tower is a terminal-native, top-down tower defense game for Kitty-protocol
terminals, built in C11 on the shared Kilix game stack.

Installable on demand from the Kilix content catalog as `pleb-tower`
(`kilix games play pleb-tower`, or `kilix install pleb-tower`); the catalog pins
the current `main` commit, `9e4595ee`.

![HOLDOUT on Rail Yard: upgraded defenses firing at Array machines during wave 10.](docs/gameplay.png)

*HOLDOUT on Rail Yard, wave 10 of 15. Captured from the game renderer during a normal-budget playthrough.*

## What it does

- Two campaigns on two maps: in HOLDOUT the residents of Maple Loop defend
  against the Array's machines; in CORDON you command the Array against civilian
  groups. Clearing HOLDOUT on either map unlocks CORDON on both.
- Maple Loop (23 build pads) and Rail Yard (20 pads), each with separately tuned
  waves ending in a boss.
- Eight tower roles and nine enemy types, including armour-piercing fire,
  hardened frames, splitters, air units, repairers and Suppressors.
- Upgrades, repairs, targeting modes, an enemy field guide, double speed, zoom,
  and per-map, per-campaign records.
- Keyboard, mouse and gamepad controls.
- Headless self-tests, deterministic frame and audio renders, and a balance
  simulator that runs the shipping combat code.

## Quick start

Needs a C11 compiler, make, Python 3, zlib, libm, pthreads, and a Kitty-protocol
terminal (Kilix, kitty, Ghostty, WezTerm).

```sh
git clone --recurse-submodules https://github.com/itsmygithubacct/pleb-tower.git
cd pleb-tower
make
./pleb-tower
```

From Kilix: Kilix 95 Start → Programs → Games → Pleb Tower; the TUI's
Programs → Games → Pleb Tower; or `kilix games play pleb-tower`. The first
launch downloads and builds the pinned version; `--setup-only` installs it
ahead of time, and `kilix games enable pleb-tower` shows it if it was hidden.

## Usage

| Action | Keyboard | Mouse | Gamepad |
| --- | --- | --- | --- |
| Move cursor | WASD / arrows | pointer | stick / d-pad |
| Place / confirm | Enter / Space | left click | A |
| Cancel | Escape | right click | B |
| Upgrade / Repair / Sell | U / R / Backspace | inspector buttons | Y / LB / LB + A |
| Call wave early | Tab | countdown | RB |
| Combat speed 1x / 2x | F | speed label | RB during combat |
| Enemy field guide | I | NEXT enemy / [I] | Back / Select |
| Pause menu (and Exit game) | Esc / P | — | Start |
| Help / Mute | H / M | — | — |

| Command | What it does |
|---|---|
| `./pleb-tower --map rail-yard --campaign 0` | start Rail Yard in HOLDOUT (`--campaign 1` is CORDON) |
| `./pleb-tower --mute` | play without audio |
| `./pleb-tower --selftest` | headless integrity check |
| `./pleb-tower --render-test f.ppm`, `--audio-test f.wav` | one deterministic frame, or the sound bank without a device |
| `make test`, `make sanitize` | unit suites and full player-input runs; ASan/UBSan |
| `make balance`, `make test-terminal`, `make release-gate` | strategy runs, a real-PTY terminal test, everything together |

The full guide (first-wave advice, beacons, the HUD, targeting) and the
complete control table are in [docs/gameplay.md](docs/gameplay.md).

## How it works

```
 content/campaigns.json ──tools/compile_content.py──▶ generated C header (never checked in)
 assets/graphics masters ──make graphics──▶ atlases ─┐
 assets/audio sources   ──make audio────▶ sound bank ┤
                                                      ▼
 src/  fixed-step simulation, towers, waves ──▶ kilix-game-sdk:
                                               kilix-ui, kilix-top-down-engine, kilix-assets,
                                               kilix-world, kilix-story, kilix-game-kit
                                               (terminal session, soft-raster, pcm-mixer, kilix-state)
```

Both maps, both fixture sets, both enemy rosters and the map-specific wave
scripts live in one JSON file; the content compiler validates geometry, waves and
stable map slots and generates a C header at build time. Art is cooked from
immutable masters into atlases and checked against a manifest; the sound bank is
rebuilt and verified the same way. The game runs the same fixed simulation steps
at 1x and 2x speed. The release gate runs reviewed build orders through the
shipping binary, so the balance figures come from the real combat code rather
than a model. Assets are found relative to the executable, so the game can be
launched from any directory.

## Documentation

- [docs/gameplay.md](docs/gameplay.md): story, campaigns and maps, launching
  and building, the gameplay guide, all controls and the eight tower roles.
- [docs/development.md](docs/development.md): every verification target, the
  balance evidence and the content pipeline.
- [docs/provenance.md](docs/provenance.md): where the art, score and sound
  effects come from. Sprite sheets, the Maple Loop background and the score were
  generated from original project prompts; sound effects are procedural or built
  from CC0/public-domain recordings.

## Related repositories

- [kilix-game-sdk](https://github.com/itsmygithubacct/kilix-game-sdk#readme),
  pinned at `third_party/kilix-game-sdk` (the other `third_party/` entries are
  symlinks into it), supplies kilix-game-kit, kilix-assets, kilix-story,
  kilix-world, kilix-top-down-engine, kilix-ui and kilix-game-tools, and through
  the game kit [kitty-terminal-session](https://github.com/itsmygithubacct/kitty-terminal-session#readme),
  [kitty-input](https://github.com/itsmygithubacct/kitty-input#readme),
  [kitty-framebuffer](https://github.com/itsmygithubacct/kitty-framebuffer#readme),
  [soft-raster](https://github.com/itsmygithubacct/soft-raster#readme),
  [pcm-mixer](https://github.com/itsmygithubacct/pcm-mixer#readme) and
  [kilix-state](https://github.com/itsmygithubacct/kilix-state#readme).
- [python-sound-generator](https://github.com/itsmygithubacct/python-sound-generator#readme)
  renders the sound effects in `tools/generate_audio.py`.
- [kilix-content](https://github.com/itsmygithubacct/kilix-content#readme) holds
  the catalog entry that installs it; `packaging/kilix-content.json` is this
  repository's own description of that entry.
- [kilix-games](https://github.com/itsmygithubacct/kilix-games#readme) holds the
  other Kilix games.

## Part of Plebian-OS

Pleb Tower is one of the repositories behind
[Plebian-OS](https://github.com/itsmygithubacct/plebian-os#readme), a Debian
install whose desktop is [Kilix](https://github.com/itsmygithubacct/kilix#readme)
running the [Kilix 95](https://github.com/itsmygithubacct/kilix-95#readme)
desktop through [Pleb](https://github.com/itsmygithubacct/pleb#readme).
It reaches a user as the `pleb-tower` entry of the Kilix content catalog,
installed and built on first launch. The map of every repository and how it
ships is on the
[components page](https://github.com/itsmygithubacct/plebian-os/blob/main/docs/components.md).

## Licence

See `LICENSE`.
