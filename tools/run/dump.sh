#!/bin/bash
# dump.sh <name> "<walk steps>": walk.py with the engine's "HD Texture Packs" mod in capture mode. The original textures met on the way
# are written to work/dump/<name>/dumps (game data: that folder is ignored by git, and stays on our computers).
cd "$(dirname "$0")/../.." || exit 1
W="$PWD"; PACK="$W/work/dump/$1"; ST=build-release/mods/state.toml
rm -rf "$PACK"; mkdir -p "$PACK/replacements" "$PACK/dumps"
cat > "$ST" <<TOML
format_version = 2

[[package]]
id = "psx.enhancement.hd-textures"
version = "1.0.0"

[[feature]]
package_id = "psx.enhancement.hd-textures"
id = "hd-textures"
enabled = true
[feature.resources]
pack = "$PACK"
[feature.values]
replacements = "false"
dump = "true"
TOML
trap 'rm -f "$ST"' EXIT
tools/run/run.sh build-release tools/run/walk.py "$2 quit"; RC=$?
cp -R logs/walk "$PACK/walk"
find "$PACK/dumps" -name "*.png" | wc -l
exit $RC
