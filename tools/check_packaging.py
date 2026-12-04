#!/usr/bin/env python3
"""Check packaging/kilix-content.json against facts this repository owns.

The file mirrors the game's row in the kilix-content catalog, which stays
authoritative. Its source ref is the commit the catalog last pinned, not this
checkout's, so only its form is checked here.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_CAPABILITIES = {"kitty-graphics", "kitty-keyboard", "kitty-mouse", "audio"}


def main() -> int:
    data = json.loads((ROOT / "packaging/kilix-content.json").read_text(encoding="utf-8"))
    makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
    binary = re.search(r"^BIN := (\S+)$", makefile, re.M).group(1)
    problems = []
    if data.get("schema_version") != 1 or len(data.get("content", [])) != 1:
        problems.append("expected schema_version 1 and exactly one content row")
        row = {}
    else:
        row = data["content"][0]
    checks = {
        "id": row.get("id") == "pleb-tower",
        "kind": row.get("kind") == "game",
        "binary": row.get("binary") == binary,
        "build": row.get("build") == ["make", "all"] and re.search(r"^all:", makefile, re.M),
        "source": row.get("source", {}).get("repository") == "https://github.com/itsmygithubacct/pleb-tower"
                  and re.fullmatch(r"[0-9a-f]{40}", row.get("source", {}).get("ref", "")),
        "capabilities": set(row.get("capabilities", [])) == EXPECTED_CAPABILITIES,
        "launch": row.get("launch") == {"mode": "terminal", "preferred_size": "960x684"},
    }
    problems += [f"{name} does not match the repository" for name, ok in checks.items() if not ok]
    for problem in problems:
        print(f"FAIL packaging/kilix-content.json: {problem}")
    if not problems:
        print("PASS packaging row matches build, binary, capabilities and launch size")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
