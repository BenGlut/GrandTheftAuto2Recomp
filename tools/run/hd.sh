#!/bin/bash
# hd.sh <name> "<walk steps>" [pack folder]: walk.py at 4x internal resolution with "DualPass HD textures" switched on as the launcher
# does it, with that pack in its place. Without a pack folder the switch stays off: the pictures to compare with. Pictures in work/hd/shots/<name>.
cd "$(dirname "$0")/../.." || exit 1
MODS=build-release/mods; DIR="$MODS/texture-packs/SLES-01404-dualpass"; ST="$MODS/state.toml"
rm -rf "$DIR" "$ST"; trap 'rm -rf "$DIR" "$ST"' EXIT
if [ -n "$3" ]; then
  mkdir -p "$MODS/texture-packs"; cp -R "$3" "$DIR"
  printf 'format_version = 2\n\n[[package]]\nid = "gta2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "gta2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$ST"
fi
RES=4x tools/run/run.sh build-release tools/run/walk.py "$2 quit"; RC=$?
rm -rf "work/hd/dumps/$1"; [ -d "$DIR/dumps" ] && { mkdir -p work/hd/dumps; cp -R "$DIR/dumps" "work/hd/dumps/$1"; }
rm -rf "work/hd/shots/$1"; mkdir -p work/hd/shots; cp -R logs/walk "work/hd/shots/$1"
grep -i "hd-textures\|hd texture" logs/game.log | head -20
exit $RC
