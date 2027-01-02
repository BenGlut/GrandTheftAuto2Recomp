Grand Theft Auto 2 Recompiled 0.4.0 (PlayStation, European disc SLES-01404), a native program.
New in this version: **the HD textures now work in the second district** (versions 0.2.0 and 0.3.0 replaced nothing there), and a newer
engine. Early work.

**You need your own disc**, as a `.cue` file with its `.bin` file. **No BIOS file is needed**: the free OpenBIOS is in the kit. No game code,
picture, sound or BIOS of Sony is in it.

**Updating from 0.3.0, 0.2.0 or 0.1.0:** close the game, unzip the new kit over the same folder, open **Grand_Theft_Auto_2** and click
**Generate & rebuild** again. It compiles the whole game again (some minutes); memory cards, save states and settings stay. If you
moved or renamed the folder after installing it, unzip into a new one. The HD pack is made again at the next start. Updating was tried on macOS only.

1. Download the kit of your system and unzip it. `README.md` lists the build tools to install first (Windows: none).
2. Open **Grand_Theft_Auto_2**, click **Check tools** if asked, choose your `.cue`, click **Generate & rebuild**,
   then **Confirm BIOS and Disc** and **PLAY**.
3. For the HD textures: in the launcher open **Mods**, turn on **DualPass HD textures (from your disc)**, choose OpenGL and an internal
   resolution of 4x or more, then **PLAY**. The pack is made once (about 3 and a half minutes on a Mac mini M6, with a 52 MB download for the AI pass).

| Tested | macOS (Apple Silicon) | Windows | Linux |
|---|---|---|---|
| Kit set up from the zip and a disc | yes: built in about 2 minutes on a Mac mini (M6) | not tested: only the kit's tools were started, without a disc | yes: on a new Ubuntu 24.04 in a container, the game built, opened and played its opening films (software picture) |
| New game to the streets, save, load after a restart | yes, by script | not tested | not tested |
| DualPass HD made by the launcher from that disc | yes: 128 s on a Mac mini (M6), every textured draw of the loaded scene replaced, kept at the next start | not tested | not tested |
| Update from 0.3.0: save and save state still load | yes: memory cards unchanged, the state loads, same program as a new set-up | not tested | not tested |
| DualPass HD in districts 2 and 3 (reached with the game's own `ITSALLUP` code) | yes: every textured draw of the start and a short walk | not tested | not tested |
| 20 minutes with the HD textures, about 15 of them on foot in the streets (cars were driven in shorter runs) | yes: never under 49.7 of 50 frames a second, no sound underrun | not tested | not tested |

**No person has played it yet**: scripts did. The sound was measured on a Mac, not judged by ear.
