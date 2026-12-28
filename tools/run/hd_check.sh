#!/bin/bash
# hd_check.sh <pack folder>: the same walk from a new game to the crossroads, with "DualPass HD textures" off then on (hd.sh),
# at 4x; the HD counters are printed (applied_draws: draws really replaced). Pictures in work/hd/shots/{original,hd}.
cd "$(dirname "$0")/../.." || exit 1
R="$(grep '^NEW=' tools/run/kit.sh | cut -d'"' -f2)"; R="${R%%goto:*} hd goto:41.2:35.5 goto:42.5:35.5 goto:42.6:30.0 goto:43.4:27.8 200 hd"
tools/run/hd.sh original "$R" || exit 1
cp logs/game.log work/hd/original.log
tools/run/hd.sh hd "$R" "$1" || exit 1
