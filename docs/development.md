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
shipping combat code with real funds, placement, upgrades, and repairs. Maple
Loop clears at 20/20 integrity in HOLDOUT and 17/20 in CORDON; Rail Yard clears
both at 20/20. Simulation times are about 6.9 / 10.3 minutes on Maple Loop and
12.3 / 7.3 minutes on Rail Yard, excluding planning. The player-input tests
complete all four runs at mixed 1x/2x speed and verify separate records, saved
unlocks, map selection, and restart behavior. Persistence tests migrate a real
v1 save payload without losing scores. Ground-only, unsupported, and economy-only
HOLDOUT strategies still lose on Maple Loop.

Enemy spawns use their campaign's stats, including the 4,600-health CORDON boss
and the 6,500-health HOLDOUT boss. The runtime simulator accepts
`--map rail-yard --simulate 0 plan.order`. Each order line is
`wave pad fixture tier`; tier `255` requests a repair. JSON build orders use
`"action": "repair"` instead of a tier for that action.

`tools/balance_sim.py` remains an approximate Python model for exploration;
it omits projectile travel and several combat behaviours. The release gate
uses `tools/balance_runtime.py` and the shipping binary instead. Tests write
reviewable frames and an audio preview into `build/`.

## Content

`content/campaigns.json` is the single source of truth for both maps, both
fixture sets, both rosters and the map-specific wave scripts. `tools/compile_content.py`
validates geometry, campaign overrides, waves and stable map slots and generates a C header. Generated content is
never checked in.
