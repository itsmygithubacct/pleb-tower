# Pleb Tower

Build on the inside of a bend, call the next wave early for salvage, and keep the blue hub standing. In **HOLDOUT**, the residents defend their block against the Array. Clear any district to unlock **CORDON**, take the other side, and defend the same road in reverse.

![The relay station at sunset on the Pleb Tower title screen.](docs/signal-station.png)

## Choose a district

| District | HOLDOUT / CORDON waves | Build pads | What to watch |
| --- | --- | --- | --- |
| Maple Loop | 15 / 12 | 23 | A sheltered hairpin lets early guns cover a long stretch of road. |
| Rail Yard | 15 / 12 | 20 | The loading bend has good sightlines but exposes towers to return fire. |
| Silt Lock | 10 / 9 | 20 | Three stretches of causeway share a central battery. Two bosses arrive in the final escort. |
| Salt Steps | 6 / 6 | 12 | A short deployment with early air traffic. Cover both stair landings. |

![A HOLDOUT defense firing on Salt Steps.](docs/salt-steps.png)

Choose **Endless** on the map screen to keep your defenses after the final wave. The last four formations return with stronger units after each boss. The game records your longest hold separately for each side and district.

The eight base tower roles include weapons, control and support. At the first upgrade, a rapid gun can become a **Pulse Fork**, exchanging piercing shots for short-range ground blasts. Artillery can become a **Sky Bell** with longer reach and air targeting. The **Lock Tender** repairs nearby units and releases two flyers when its tank breaks at half health.

![CORDON defenses on the Silt Lock causeway.](docs/silt-lock.png)

## Build and launch

Use a C11 compiler, Make, Python 3, zlib, libm, pthreads and a Kitty graphics protocol terminal. The build uses the pinned recursive submodules. Pillow is needed to cook or verify graphics. Audio is optional.

```sh
git clone --recurse-submodules https://github.com/itsmygithubacct/pleb-tower.git
cd pleb-tower
make
./pleb-tower
```

From Kilix, choose Pleb Tower under Games or run `kilix games play pleb-tower`. The catalog controls the installed revision. From a checkout, these commands start specific operations or run offline checks.

```sh
./pleb-tower --map salt-steps --campaign 0
./pleb-tower --map silt-lock --campaign 1 --endless --mute
./pleb-tower --selftest
./pleb-tower --render-test frame.ppm
./pleb-tower --audio-test bank.wav
make test
make release-gate
```

## Controls

| Action | Keyboard | Mouse | Gamepad |
| --- | --- | --- | --- |
| Move / choose | WASD or arrows | Pointer | Stick / d-pad |
| Build / confirm | Enter or Space | Left click | A |
| Close / back | Esc | Right click | B |
| Campaign / Endless on map screen | T | Mode label | X |
| Upgrade / branch refit | U / V | Upgrade / gold refit label | Y / LB + Y |
| Repair / sell | R / Backspace | Inspector rows | LB / LB + A |
| Target mode | T | Inspector rows | X |
| Call wave early | Tab | Countdown | RB |
| Combat speed | F | Speed label | RB |
| Enemy field guide | I | Enemy in NEXT row | Back / Select |
| Zoom | Z | Wheel | Right stick click |
| Pause and settings | P or Esc | Right click on board | Start |
| Help / mute | H / M | Help label | |

The first wave waits while you build. Pause to set volume, change motion effects, or switch between illustrated terrain and a high-contrast schematic. Calm, Standard and Storm set enemy health for the next deployment. Settings, campaign unlocks, clear records and endless high scores use the Kilix state store in `$XDG_DATA_HOME/pleb-tower`, normally `~/.local/share/pleb-tower`.

## Project guides

- [Gameplay and controls](docs/gameplay.md)
- [Build, verification and balance](docs/development.md)
- [Asset provenance](assets/PROVENANCE.md)
- [Changelog](CHANGELOG.md)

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
  the catalog entry that installs it. `packaging/kilix-content.json` mirrors
  that entry; the catalog stays authoritative, and the mirrored `ref` is the
  commit the catalog last pinned. `make test-content` checks the rest of the
  row against this repository.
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
