# Verifying and authoring Pleb Tower

The verification targets, the balance evidence and the content pipeline, moved here from the README.

## Verify

```sh
make test            # unit suites, complete player-input runs, art and audio
make sanitize        # ASan/UBSan
make test-content    # content compiler, 23 validation rules
make graphics        # cook atlases from immutable masters
make verify-graphics # manifest, dimensions, checksums
make audio           # rebuild the sound bank
make verify-audio    # format, hashes, levels, loop seams
make balance         # strategies against the shipping C combat code
make test-terminal   # real PTY, decoded Kitty frames, mouse, resize, clean exit
make release-gate    # tests, sanitizers, asset verification, balance, terminal
```

The reviewed spending priorities in `content/build_orders.json` run through the
shipping combat code with real funds, placement, upgrades, and repairs. The standard-difficulty integrity results for HOLDOUT and CORDON are 20/17 on Maple Loop, 20/20 on Rail Yard, 19/20 on Silt Lock and 20/20 on Salt Steps. Salt Steps takes about three to four simulated minutes. `make balance` also replays every reviewed order with enemies at 105% of their authored health and requires a clear, so no district hangs on one exact outcome; Maple Loop CORDON is the narrowest at 14/20 there. The player-input tests complete all eight deployments at mixed speed and verify separate records, unlocks, map selection and restart. Persistence tests cover legacy one- and two-district records. Ground-only, unsupported, and economy-only
HOLDOUT strategies still lose on Maple Loop.

Enemy spawns use their campaign's stats, including the 4,600-health CORDON boss
and the 6,500-health HOLDOUT boss. The runtime simulator accepts
`--map rail-yard --simulate 0 plan.order`, and `--health PERCENT` (50 to 200)
scales enemy health the way the difficulty setting does (Calm 75, Storm 130). Each order line is
`wave pad fixture tier`; tier `255` requests a repair. JSON build orders use
`"action": "repair"` instead of a tier for that action.

`tools/balance_sim.py` remains an approximate Python model for exploration;
it omits projectile travel and several combat behaviours. The release gate
uses `tools/balance_runtime.py` and the shipping binary instead. Tests write
reviewable frames and an audio preview into `build/`.

## Content

`content/campaigns.json` is the single source of truth for four maps, both
fixture sets, both rosters and the map-specific wave scripts. `tools/compile_content.py`
validates geometry, campaign overrides, waves and stable map slots and generates a C header. Generated content is
never checked in.
