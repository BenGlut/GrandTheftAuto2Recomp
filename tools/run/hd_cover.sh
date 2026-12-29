#!/bin/bash
# hd_cover.sh <pack folder>: the HD counters scene by scene, once for each of the five languages of the European disc: language choice, main
# menu, name entry, the district's start and a walk. The English run also lists, at each scene, the textures the pack has no picture for.
# Lines "SCENE <language> <scene> <applied> <queries> <unknown>" are what docs/hd-coverage.json is made of.
cd "$(dirname "$0")/../.." || exit 1
PACK="$1"; NEW="$(grep '^NEW=' tools/run/kit.sh | cut -d'"' -f2)"; NEW="${NEW%%goto:*}"
HEAD="1500 START*6 200 START*6 300 "; FLAGS=("" "en" "fr" "de" "es" "it"); RC=0
for n in 1 2 3 4 5; do
  L="${FLAGS[$n]}"; R="${NEW#$HEAD}"; R="${R#CROSS\*6 }"; right=""; for _ in $(seq 2 $n); do right="${right}RIGHT*6 30 "; done
  steps="$HEAD hd ${right}CROSS*6 $R"
  steps="${steps/300 CROSS\*6 200 CROSS\*6/300 hd CROSS*6 200 CROSS*6}"; steps="${steps/UP\*6 8 RIGHT\*6 8 RIGHT/UP*6 8 hd RIGHT}"
  steps="$steps 200 hd goto:41.2:35.5 goto:42.5:35.5 goto:42.6:30.0 goto:43.4:27.8 200 hd"
  [ "$L" = en ] && steps="${steps// hd / hd uploads } uploads"      # English also lists, at each scene, the textures the pack has no picture for
  tools/run/hd.sh "cover-$L" "$steps" "$PACK" > "logs/cover-$L.log" 2>&1 || { echo "run $L failed"; tail -5 "logs/cover-$L.log"; RC=1; }
  python3 -I - "$L" "logs/cover-$L.log" <<'PY'
import ast, re, sys
lang, log = sys.argv[1], sys.argv[2]
got = [(int(a), int(q)) for q, a in re.findall(r"'draw_queries': (\d+).*?'applied_draws': (\d+)", open(log).read())]
names = ['boot to the language choice', 'language choice to main menu', 'menus to the name entry', 'name entry to the district', 'walk in the district']
prev = (0, 0); miss = re.findall(r"'miss_total': (\d+)", open(log).read())
for name, (a, q) in zip(names, got):
    print(f'SCENE {lang} [{name}] {a - prev[0]} {q - prev[1]}'); prev = (a, q)
print(f'{lang}: {len(got)} readings, unknown dispatches {miss[-1] if miss else "?"}')
PY
done
exit $RC
