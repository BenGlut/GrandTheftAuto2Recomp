# Grand Theft Auto 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 546,468,384 bytes, MD5 fc12c6afd1ac7898310014121560c4ba, SHA-1 acf178b3339290974b6da40f4769b017590b6d6a, CRC-32 31485628.
- Serial SLES-01404, volume GTA2. Program SLES_014.04: load 0x80010000, entry 0x800156D8, size 0x29800.

## Disc contents (read 2026-12-28, `tools/study/ls_disc.py`: 192 files)

- Programs: `SLES_014.04` (start program), `FRONTEND.OVL` (1.6 MB), `GAME.OVL` (1.86 MB). No other file holds code (`scan_code.py`, 187 data files).
- Three districts: `DATA/{WIL,STE,BIL}.GMP` (map), `.STY` (graphics, about 890 KB each), 22 to 23 `.SCR` mission scripts each; 9 bonus maps in `DATA/BONUS`.
- Languages: five folders `DATA/{ENGLISH,FRENCH,GERMAN,ITALIAN,SPANISH}`, 13 `.FXT` text files each (`TKEY` header). The front end has a
  "SELECT LANGUAGE" screen and its own menu text inside `FRONTEND.OVL`. Which screen asks, and whether the choice is saved: not seen yet.
- Saves: memory card `bu00:`, product code `BESLES-01404`; "LOAD GAME" and save prompts are in `FRONTEND.OVL`. Where the game saves in play: not seen yet.
- Music and sound: radio in `DATA/AUDIO/{BIL,STE,WIL}.XA` (110 MB each, 8 channels, XA stereo 18,900 Hz); menu music `FRONTEND/FRONTEND.XA`
  (stereo, 37,800 Hz); intro video `FRONTEND/INTRO.SXA` (with sound); effects in `DATA/AUDIO/*.RAW` + `.SDT`.
- Pictures for DualPass HD (rule C73): `LOADING/*.TIM` (9), `FRONTEND/*.TIM` (3), the `.STY` graphics, `DATA/ENDSTUFF.PAK`,
  `DATA/NYC.GCI`, the intro video (not looked at yet).

## Played (2026-12-28, build of commit "InitHeap", Mac mini SKYNET, hidden window, silent)

- Reached and seen: legal screens, intro video, title, language choice (5 flags), main menu, player name, start area 1, the streets of area 1, pause
  menu, the save screens. `first_run.py`: 50.6 VBlanks/s over about 182 s, 36 pictures, 30 different. `miss_total` 0 on every run.
- Controls (on foot): CROSS forwards, SQUARE backwards, LEFT/RIGHT turn (about 4.5 degrees a frame), START pause. The D-pad does not walk.
- Player name `BIGSCORE` gives $1,000,000 (cheat names are in `FRONTEND.OVL`).
- Sound on foot: `underruns` 0, voices audible (peak 20650), sound from the disc (XA, intro and
  menus) audible for 1,126,312 frames; no music on foot (the radio plays in cars, below).
  `out.overflow_drops` keeps growing (893,748 to 986,207 over 30 s of game, dummy audio driver, hidden window): to measure in the gate.

## Saving (seen 2026-12-28)

- The save point is the "JESUS SAVES" church next to the start point of area 1, by the floppy disk. It costs $50,000 (`50000` at 0x80107F74;
  script `WIL.SCR` command 864, opcode 438, loaded at 0x80128B50; the routine that builds the save data is 0x800BF738).
- Flow: "THIS IS A STATUS SAVE POINT" (CIRCLE confirms, TRIANGLE cancels), front end loads, memory card screen, CROSS on a free block, CROSS for
  yes, "GAME SAVED AS BIGSCORE0", CROSS: back in the district, $50,000 less ($999,600 to $949,600).
- **Walking there opens it** (`tools/run/church.sh`: the player stops near x 40.2, y 34.4, with no write to memory). The position is read in 16.16
  blocks at 0x8011FAC4. A second save asks to overwrite; the card then held one game.
- **Restart and load** (`tools/run/load.sh`): LOAD GAME shows "1 GAMES AVAILABLE, BIGSCORE0", "LOAD COMPLETED OK", the district loads with the
  saved money, the player at the church.
- **Car and radio**: TRIANGLE next to a car gets in (again: gets out); CROSS drives. Roads start north-east of the church (about x 43.5,
  y 28.5). In a van the XA input is audible (714,506 more audible frames over 17 s of game, `underruns` 0). Not checked by ear.
- Card: `saves-test/` on the machine that ran the game. Product code `BESLES-01404`.

## Pictures (read 2026-12-28; the basis of `tools/assets/gta2_hdpack.py`)

- The picture files are identical on the three discs (`*.STY`, loading screens, the 15 palettes and 74 pieces of
  `FRONTEND.OVL`): one HD tool serves the three.
- District file (`WIL/STE/BIL.STY`), from the end: 6 tile pages of 34816 bytes (64 x 256 words, 4 bits, 8 x 8 tiles of
  32 x 32; the 16 colours of tile n at byte 32768 + 32 n), before them 298 palettes of 512 bytes, before them 8 sprite
  pages of 61440 bytes (128 x 240 words). Every page is uploaded whole and unchanged (compared with video memory).
- Sprite records: 2956 of 8 bytes `{u8 bytes wide, u8 h, u16 texels wide, u32 offset in the sprite pages}`, in seven
  kinds whose counts are the first 7 u16 of the file (kind 0 cars and kind 6 damage pieces: 256 colours; the others 16).
  Palette number of each record of kinds 0 to 5: a u16 table. Record table and palette table: WIL 0x1e78/0xd0c,
  STE 0x1e68/0xcfc, BIL 0x1f90/0xe24.
  Sprite pages start at 37436 (WIL), 37420 (STE), 37716 (BIL). STE's last tile page is 96 bytes short (61 palettes), so
  its offsets cannot be counted from the end of the file: 0.1.0 to 0.3.0 did, and replaced nothing in district 2.
- Since 0.2.0 the HD tool reads the menu program's own table (`menu_table`): after the records `{u32 0, u32 size, bytes}` (from offset 8) come
  `{u32 count, u32 0}`, `count` entries of 16 bytes (width, height, palette number at +8, 256 colours at +9) and the palettes (512 bytes each).
  248 drawings on each of the three discs.
- Menu pictures: `FRONTEND.OVL`, records `{u32 0, u32 size, pixels}` of 256 colours; 52 background pieces of 112 x 128,
  one palette per 4 pieces.
- Loading screens and legal texts are 16-bit pictures copied straight into the picture memory: no textured draw.
- Map (`*.GMP`, chunk `CMAP`): 256 x 256 u16 column offsets, columns `{u8 height, u8 offset, u16 block}`, then 12-byte
  blocks (4 sides, lid, arrows, ground type: 1 = road). Tile numbers go up to 1023 while the pages hold 384: the
  remap is not found, so the HD tool takes the roads by the tint of one plain road tile a district.

## DualPass HD (2026-12-28)

`tools/assets/gta2_hdpack.py` makes 140 pictures from a disc: 116 sheets and 24 car pages. Pass 1 takes about 2 minutes
on 4 cores here.

- A sprite page holds 16-colour sprites AND 256-colour cars. It gets two palette-index pictures: `<crc>-index.png`
  (16 colours) and `<crc>-index8.png` (256). The second name needs psxrecomp with `HD_TEXTURE_PALETTE_INDEXED8`
  (fe48cbcd, in kit-common-next and pinned since 2026-12-28); CMakeLists.txt refuses an
  older engine, which would draw the cars as noise.
- Cars: many car records have no size, so the disc does not say which palette each car uses. Pass 1 picks, for each
  16 x 16 square, the car palette or repaint (218..253) that reads it with the least noise. One fixed palette drew
  ripples on the taxi.
- Cars and damage pieces keep pass 1. Loading and legal screens are copied straight into the frame buffer: no
  texture draw, nothing to replace.
- The launcher switch is `mods/plugins/gta2_hd_textures.cpp` with `mods/preloaded/packages/gta2.hd-textures`.
  `tools/run/hd.sh` plays the same steps with it off or on, at 4x.

## Code

- `SLES_014.04`: 0x80010000 to 0x80039800. It loads `frontend.ovl` and `game.ovl` (names at 0x80010000 and 0x80010010) at
  **0x80039378**, the end of its list of constructors, one over the other (calls at 0x80011d58 and 0x80011e00).
- Code runs named in `aot/overlays.json`: front end 0x80125ED0..0x80136B68 (the file is mostly data), game 0x8003937C..0x80106A78
  (pointer tables follow). Extraction checked on the disc: 2 images. `overlay_region_floor = "0x39378"` in `game.toml`.
- **Free BIOS and InitHeap** (read in the memory, 2026-12-28): with the engine's OpenBIOS the game left to address 0 right after its
  start. `InitHeap(0x80039364, ...)` wrote a block header at 0x80039368, over the second constructor (the list at 0x80039360
  holds 0x8001260C, 0x80012AE8, 0x80015684). The console writes one zero at the base. Repaired by two `[[recompiler.patch]]`
  entries in `game.toml`; the game calls no other heap function.
- To be studied: frame step (50 or 25 pictures), pads, where text and language are chosen.

## Commands

Every generate, build and game run goes through the pool of the Mac minis (rules C66, C69, C71); a tag that holds `-gen`, `-title` or `-route`
is refused for a build job. Debug port 4473. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
python3 -I "<notes>/shared/pool.py" build <this folder> gta2-build1 'tools/run/generate.sh && tools/run/build.sh && tools/run/run.sh build-release tools/run/first_run.py' logs
```

## 0.1.0: the kit as a new player gets it (2026-12-28, kit of commit bdd413a, `tools/run/kit.sh`)

- Set-up from the zip by the launcher's buttons (Check tools, Generate & rebuild): the built game opened by itself after 115 s (Mac mini M6).
  The disc was given with `--disc`: the system's file window cannot be scripted.
- Confirm BIOS and Disc, PLAY, new game, save in the church (`saves/card1.mcd`), program closed, opened again without `--disc`, loaded: the
  church with the saved money. Unknown code 0 in both runs.
- 20 minutes on that kit, real sound device muted: slowest half minute 49.74 VBlanks a second, 32 % of a core, 220 MB at most, the device read
  1201 s of sound in 1201 s, underruns 0, `overflow_drops` 0, unknown code 0, interpreter 24,321 instructions. The pictures show walking, a van
  driven, a crossroads full of cars.
- Menu music (film build, quick mode, 2026-12-28): 20 s recorded at the main menu fit a stream of `FRONTEND/FRONTEND.XA` (curve fit 0.85),
  0.9 dB above that stretch of the disc's own track (`sound_level.py` of the Myst port). The radio is heard in a car (CD input audible 227 s of
  the 20 minutes); it was not compared, and nobody listened to it.
- The take of the README is on foot: the traffic is not the same from one take to the next, and the script did not get the player into a car
  in eight takes. The 20-minute test did drive (a van).

## 0.2.0 (2026-12-29)

- Pictures, built program, Mac mini (M6): textured draws with an HD picture 97.9 to 100 % in the five languages (`tools/run/hd_cover.sh`,
  figures in `docs/hd-coverage.json`). Left as on the disc: the 12 full-screen TIM pictures, the films, `ENDSTUFF.PAK`.
- Getting into a car by script (`tools/run/car.py`): walk to the crossroads, find the moving objects from three memory pictures, go to the
  nearest, press Triangle once, hold Cross: in a car the second 60 pictures go further than 0.65 blocks.
- Sprites of a page lie over one another, each with its own palette: where they do, the HD index picture keeps to the entries around
  (`keep_local`), else a dashboard icon got magenta dots.
- Dithering (rule C92, 2026-12-29): off, on and fine give the same picture at 4x with HD in the church and in a street (only the walkers
  differ, they move between the shots); the default stays.

## 0.3.0 (2026-12-29)

- Sprites changed size (owner's report: the car "has two sizes"): the game projects no vertex with the GTE (0 entries in the GTE ring); the CPU
  computes the four corners of a car, person or object in 18.14 fixed point (0x8004B0D0, then 0x80087438, 0x80087B8C, 0x80087F20) and cuts them
  to whole dots, each side for itself. `sprite_precision.c` keeps the fraction for the renderer only (PGXP shadow of the packet's vertex words);
  guest memory, collisions and save states are as before. The same drive filmed with and without it (`GTA2_BEFORE=1 tools/run/kit.sh film`):
  on the straight stretch the taxi was 16.0 then 17.8 dots wide every 16 pictures, now 16.9 to 17.3 (HD on); only sprites differ, not the
  ground. `mod_cmd sprite_precision 0` turns it off for comparisons.
- The HD pack of this version was made again at every start during the trials: the launcher expected pictures of version 2, the tool wrote 3.
  CMakeLists.txt now reads the number from the tool, and `kit.sh hd` starts the game a second time.
