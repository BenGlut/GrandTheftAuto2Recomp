<p align="center">
  <img src="docs/logo.svg" width="420" alt="Our logo: a yellow car seen from above, and the name">
</p>

<h1 align="center">Grand Theft Auto 2 Recompiled</h1>

<p align="center">
  <b>The 1999 PlayStation game of the city seen from above, running as a native program on your computer.</b><br>
  No BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/grand-theft-auto-2/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/grand-theft-auto-2/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/grand-theft-auto-2/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/grand-theft-auto-2/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/GrandTheftAuto2Recomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/GrandTheftAuto2Recomp?label=version&color=ffc22e" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/GrandTheftAuto2Recomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/GrandTheftAuto2Recomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="At the wheel of a taxi through the streets of the first district, with the HD textures" width="760">
</p>

<p align="center"><sub>Recorded from this port, HD textures on.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **Music from your disc** | **5 languages** |

</div>

**Languages in the game:** 🇬🇧 English · 🇫🇷 French · 🇩🇪 German · 🇪🇸 Spanish · 🇮🇹 Italian

**The disc you need:** *Grand Theft Auto 2*, the European PlayStation version, reference SLES-01404. The reference is printed on the disc and
on its box. The French (SLES-02453) and American (SLUS-00789) discs are not supported yet.

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [HD textures](#hd-textures)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/street.jpg" alt="On foot at a crossroads where cars wait"> | <img src="docs/screenshots/train.jpg" alt="The elevated train crosses above the street"> | <img src="docs/screenshots/drive.jpg" alt="At the wheel of a taxi, with the HD textures"> |
| <img src="docs/screenshots/language.jpg" alt="The five flags of the language screen"> | <img src="docs/screenshots/menu.jpg" alt="The main menu"> | <img src="docs/screenshots/save.jpg" alt="The slots of the memory card, one holding a saved game"> |

<p align="center"><sub>Pictures from this port.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **The game** | Intro, menus and the streets of the first district, on foot and in cars. The second and third districts were reached and walked a little; missions are not tested yet |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | A game was saved in the church, and loaded again after a restart |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed and sound** | 20 minutes, about 15 of them walking in the streets, on a Mac mini (M6; cars were driven in shorter runs): never under 49.7 of the disc's 50 frames a second, no sound underrun, 220 MB of memory |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **HD textures** | DualPass HD, made from your disc: in the five languages, 98 to 100 % of the textured drawing of the menus and the first district used them, and all of it in a short walk in the other two |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | The five of the European disc, chosen on its own first screen |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

This is an **early version**. A script set it up from the macOS kit and played it (Apple Silicon); **no person has played it yet**, and a real controller
is not tested. With 0.1.0, on a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the kit and walked in the streets of the first
district, and on a fresh Ubuntu 24.04 (x86-64) with the packages below the installed game started; speed and sound were not measured on either.
With 0.4.0, on a new Ubuntu 24.04 in a container, the kit built the game from the disc, which opened and played its opening
films. The HD textures were tried on a Mac only. Tell us how far
you get: [open an issue](https://github.com/BenGlut/GrandTheftAuto2Recomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | First minutes played by a script | Starts on Ubuntu 24.04, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/GrandTheftAuto2Recomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/GTA2`.

### 2. Have your disc image ready

You need the **European PlayStation disc, SLES-01404**, as a `.cue` file with its `.bin` file beside it. To make an image from your own
disc, use [redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Grand_Theft_Auto_2`** (`Grand_Theft_Auto_2.exe` on Windows).
2. If the setup window asks for the build tools, click **Check tools**.
3. Click **Browse Disc** and choose your `.cue` file, leave the BIOS as it is, then click **Generate & rebuild** and wait while the game is
   built: **about 2 minutes** on a Mac mini (M6).
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/GTA2
> ```

**To update:** close the game, unzip the new kit over the same folder and replace the files, then open **`Grand_Theft_Auto_2`**: the
window names the version it found. Click **Generate & rebuild** again; it compiles the whole game again (some minutes). Your memory
cards, save states, settings and HD textures stay. If you moved or renamed the folder after installing it, unzip into a new one.

## HD textures

In the launcher open **Mods** and turn on **DualPass HD textures (from your disc)**. Choose OpenGL and an internal resolution of 4x or more,
then **PLAY**. The pack is made once on your computer from your own disc: each picture is enlarged 4 times by a clean-up pass, then redrawn by an
AI (Real-ESRGAN, 52 MB downloaded once; it needs a graphics card with Vulkan or Metal). It takes about 3 and a half minutes on a Mac mini (M6). The cars
and the roads get both passes too; where the AI takes a tile or a piece of a car too far from the original, the first pass stays. The full-screen loading and legal pictures and the films stay as
on the disc. Nothing drawn by the game's authors is in the kit or in this repository.

## Controls

The buttons of the original pad, on the keyboard:

| Pad | Key | In the game |
|:---:|:---:|---|
| Cross | `X` | Walk forwards, accelerate, accept |
| Square | `Z` | Walk backwards, brake |
| Left / Right | Arrow keys | Turn |
| Triangle | `A` | Get into or out of a car |
| Start | `Enter` | Pause |

Every key can be changed in the launcher's **Controller** page. The game saves in a church, on a memory card.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European PlayStation version, SLES-01404, is supported. Choose the `.cue` file, not the `.bin`, and keep both in the same folder,
with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/GrandTheftAuto2Recomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/GrandTheftAuto2Recomp
```

```bash
cd GrandTheftAuto2Recomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Grand_Theft_Auto_2
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the game is made and how it was tested.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/`, `aot/` | Configuration of the game, list of its functions, the two programs it loads later |
| `tools/` | Checks and the scripts that play the game |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/`, `site/` | The pictures of this page, the facts for the players' site |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md) | How the game works and what was tested |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. Required Notice: Copyright BenGlut
(https://github.com/BenGlut/GrandTheftAuto2Recomp). The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Rockstar Games, DMA Design or the publishers of the game. Names and
pictures belong to their owners. No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
