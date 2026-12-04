# Changelog

## Unreleased

### Changed

- Salt Steps HOLDOUT: the wave 6 Controller has 28% of its base health
  instead of 32%. It used to die only just in time at Standard, and 5%
  more enemy health ended the run.
- The reviewed Salt Steps HOLDOUT order now builds anti-air, a T3 Jammer
  Mast, and clears at 20/20; the old order never afforded its mast.
- `--simulate` accepts `--health PERCENT`, and `make balance` requires every
  reviewed order to clear at 105% enemy health.

### Fixed

- Starting in a terminal that is still opening its tab no longer fails:
  the graphics probe waits three seconds and runs once more when the
  reply comes late, so `kilix games play` reaches the title screen.

## 0.2.4

- Added Silt Lock and Salt Steps, including a paired boss escort and a six-wave short operation. All four districts support HOLDOUT and CORDON.
- Added Endless deployments, escalating enemy health, recurring bosses and per-district survival records.
- Added Pulse Fork and Sky Bell upgrade paths. Lock Tenders repair their escorts and release flyers at half health.
- Added an illustrated relay station title, live Silt Lock demonstration, instrument panels and reduced-motion-aware boss feedback.
- Added adjustable volume, next-run difficulty, illustrated or schematic terrain and motion controls in the pause menu.
- Expanded save migration, player-input, balance and terminal coverage. Previous campaign unlocks and records carry forward.
