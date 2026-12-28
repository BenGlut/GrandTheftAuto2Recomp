# Grand Theft Auto 2 (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 546,468,384 bytes, MD5 fc12c6afd1ac7898310014121560c4ba, SHA-1 acf178b3339290974b6da40f4769b017590b6d6a, CRC-32 31485628.
- Serial SLES-01404, volume GTA2. Program SLES_014.04: load 0x80010000, entry 0x800156D8, size 0x29800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80039800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4473. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh gta2-gen tools/run/generate.sh
tools/heavy_lock.sh gta2-build tools/run/build.sh
tools/heavy_lock.sh gta2-first tools/run/run.sh build-release tools/run/first_run.py
```
