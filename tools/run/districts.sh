#!/bin/bash
# districts.sh <pack folder>: the HD counters in districts 2 and 3. Player name ITSALLUP (a code of the game, all areas open), then
# START ON AREA, a walk, and at the end the textures in video memory that the pack has no picture for. Pictures in work/hd/shots/area-N.
cd "$(dirname "$0")/../.." || exit 1
PACK="$1"; RC=0
press() { local k; for k in "$@"; do printf '%s*6 8 ' "$k"; done; }
NAME="$(press SQUARE SQUARE SQUARE SQUARE SQUARE SQUARE DOWN CROSS DOWN RIGHT RIGHT RIGHT CROSS LEFT CROSS UP UP LEFT LEFT CROSS DOWN RIGHT RIGHT RIGHT CROSS CROSS DOWN RIGHT CROSS UP RIGHT RIGHT RIGHT CROSS)"
WALK="200 hd UP*150 LEFT*20 UP*200 TRIANGLE*10 100 UP*200 LEFT*30 UP*250 hd uploads RIGHT*40 UP*250 TRIANGLE*10 100 UP*300 LEFT*30 UP*300 200 hd uploads"
for a in 2 3; do
  right="RIGHT*6 30"; [ $a = 3 ] && right="RIGHT*6 30 RIGHT*6 30"
  rm -rf logs/walk
  tools/run/hd.sh "area-$a" "1500 START*6 200 START*6 300 CROSS*6 300 CROSS*6 200 CROSS*6 100 $NAME CIRCLE*6 100 DOWN*6 10 DOWN*6 10 $right 100 hd CROSS*6 1800 hd $WALK" "$PACK" > "logs/area-$a.log" 2>&1 || { echo "area $a failed"; tail -5 "logs/area-$a.log"; RC=1; }
  python3 -I - "$a" "logs/area-$a.log" <<'PY'
import re, sys
a, t = sys.argv[1], open(sys.argv[2]).read()
got = [(int(x), int(q)) for q, x in re.findall(r"'draw_queries': (\d+).*?'applied_draws': (\d+)", t)]
miss = re.findall(r"'miss_total': (\d+)", t)
pages = len(re.findall(r'MISS [0-9a-f]{8} (?:128 240|64 256) ', t))
print('SCENE area %s [district %s: start and walk] %d %d' % (a, a, got[-1][0] - got[0][0], got[-1][1] - got[0][1]))
print('area %s: %d readings, district pages without a picture %d, unknown dispatches %s' % (a, len(got), pages, miss[-1] if miss else '?'))
PY
done
exit $RC
