<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/mark-dark.svg">
  <img src="docs/mark.svg" alt="Rubrix games" height="66">
</picture>

# Rubrix games

[![Verify](https://github.com/RubrixProject/games/actions/workflows/verify.yml/badge.svg)](https://github.com/RubrixProject/games/actions/workflows/verify.yml)

[Rubrix](https://github.com/RubrixProject/rubrix) · [Engine](https://github.com/RubrixProject/engine) · [Studio](https://github.com/RubrixProject/studio) · [Launcher](https://github.com/RubrixProject/launcher) · [SDK](https://github.com/RubrixProject/sdk) · [Contracts](https://github.com/RubrixProject/contracts) · [Games](https://github.com/RubrixProject/games)

**Tideball** is a two-team physics game in a floating stadium. Score in the opposite goal. White balls count once and gold counts twice. Reach seven first or lead after 90 seconds. A new round starts six seconds later. Playing solo, aim for seven before time runs out.

![Tideball at Breakwater](docs/tideball.png)

Use the [Player download](https://github.com/RubrixProject/rubrix/releases) and open Tideball-1.rbix in Launcher. Use Host to create a room and share the invitation privately. For a solo challenge choose Play.

| Control | Action |
|---|---|
| Click, mouse, WASD | Capture, aim and move. Blue attacks toward the coral net behind its initial view |
| Shift, Space | Dash and jump |
| Hold E or left button | Kick within 3.6 m in the direction you face |
| Right button | Lob over a defender |
| Escape | Release the pointer |

## Edit and distribute

Open Examples/Tideball from the portable Studio kit. Change a seat or a stripe, F5 to play, then File → Export game. Choose your own slug and keep your signing key private. Credit bundled dependencies. The example code is 0BSD and the original game artwork is CC0.

[Tideball rules](crates/tideball/src/lib.rs) · [Scene generator](make.py) · [Multiplayer rehearsal](rehearse.py) · [Separate controlled comparison](compare/README.md)

From this folder after source setup, replace KIT with an absolute path to the released kit.exe. Pick a fresh project folder. Use the same command after changing Rust gameplay.

    python make.py KIT ../Tideball
    KIT ../Tideball simulate 1
    KIT ../Tideball multiplayer 1 4
    KIT ../Tideball play 1

The last command opens a game for a person. The generator uses the public editing operations to construct 100,000 static visuals. It does not import Engine code. Studio needs its preview programs beside kit. To reproduce the full Windows authoring rehearsal with a locally built offscreen Studio example and FFmpeg on PATH, run the following from the games folder.

    python rehearse.py ../build/cargo/release/kit.exe ../build/cargo/release/examples/act.exe ../build/Rubrix/rubrix.exe ../Tideball ../live-test

Only a temporary test signer is used. The output ends with two playable versions and silent multiplayer footage. Never use a test identity for updates to a real game.

## Build and test independently

From an empty directory with Git, Python 3.11+, [rustup](https://rustup.rs) and a C++ toolchain, run the commands below. On Windows use the Visual Studio C++ build tools and Windows SDK.

    git clone https://github.com/RubrixProject/games.git
    cd games
    python prepare.py --check

The helper fetches pinned source dependencies beside the clone and installs the pinned Rust 1.100.0 toolchain with the Wasm target. It refuses to overwrite an existing checkout. For subsequent changes run `cargo build --locked --workspace` and `cargo test --locked --workspace`. Use `--local NAME` to opt into a local dependency or follow the [integrated guide](https://github.com/RubrixProject/rubrix/blob/main/handbook/engineering/develop.md).

Windows 11 x64 is the tested system. Game interface 0.4 and v0 formats may change. [Status and limitations](STATUS.md) · [Contributing](https://github.com/RubrixProject/.github/blob/main/CONTRIBUTING.md) · [Private security reports](https://github.com/RubrixProject/.github/blob/main/SECURITY.md) · [Licensing including 0BSD](LICENSING.md)


## Verify Tideball release 1

Compare the full signing fingerprint in Launcher. The game signature covers the content. The Windows executables are unsigned.

    66b6b1200a400e09f2600e7da3ec365e47fa47c3c0870d4403f0069d96efdc3b

SHA-256 of Tideball-1.rbix

    0126145e83367b20e72c96ebf1255777d495f4207d4561eca2c270e786e5925f
