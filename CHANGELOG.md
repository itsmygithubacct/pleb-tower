# Changelog

## Unreleased

### Changed

- Ctrl+C leaves play and menus alone. Esc opens the pause menu, where
  Exit game closes the game and restores the terminal.
- Salt Steps HOLDOUT: the wave 6 Controller has 28% of its base health
  instead of 32%. It used to die only just in time at Standard, and 5%
  more enemy health ended the run.
- The reviewed Salt Steps HOLDOUT order now builds anti-air, a T3 Jammer
  Mast, and clears at 20/20; the old order never afforded its mast.
- `--simulate` accepts `--health PERCENT`, and `make balance` requires every
  reviewed order to clear at 105% enemy health.
- Leveled the sound mix. Every cue variant now has a measured gain that
  brings it to its tier: alerts above purchases, purchases above combat,
  combat above menus. Variants of one impact no longer differ by up to 8 dB,
  the frequent artillery and disable shots no longer drown out wave alerts,
  and the title music is no longer 7 dB quieter than the boss music.
  `make verify-audio` checks the policy.
- The audio targets accept `SOUND_GENERATOR_DIR` for checkouts outside the
  usual source tree.
- The volume setting follows a squared taper, so each 25% step is clearly
  audible. 75% used to be only 2.5 dB below 100%.

### Fixed

- Normal exits no longer send redundant frame resets to Kitty. An
  interrupted frame still triggers terminal recovery.
- saves work when ~/.local/share is a symlink.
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
