#!/bin/bash
# kit.sh first <kit.zip> <new folder>   the macOS kit as a new player gets it, by clicks in its windows: unzip, open, "Generate & rebuild",
#                                       "Confirm BIOS and Disc", PLAY; new game, save in the church, quit, open again, PLAY, load the game.
# kit.sh setup <kit.zip> <new folder>   the set-up alone; kit.sh play <set up kit folder>: what follows it.
# kit.sh soak <set up kit folder> [20]    the 20 minutes of a release on that kit, from its saved game: tools/run/soak.py.
# kit.sh hd <set up kit folder>: the launcher makes the HD pack, the saved game shows it.
# kit.sh update <new kit.zip> <set up older kit folder>: the new zip over it, the window asks for a rebuild.
# kit.sh updbuild <that folder> <fresh set-up of the same zip> <y>: Generate & rebuild; same program, save and state load.
# kit.sh film <set up kit folder> <take folder>   a take in the streets at 4x from the saved game: tools/run/film.py.
# From Broken Sword's tools/run/kit.sh. The disc is given with --disc at the first opening: the system's file window cannot be scripted.
# Window hidden (SHOW=1: shown). Pictures in logs/kit. Heavy: through the queue (shared/pool.py).
source "$(dirname "$0")/env.sh"; MODE="$1"; L="$W/logs/kit"; CUE="$W/$(ls ISO/*.cue | head -1)"; mkdir -p "$L" logs/walk
PORT=4473; busy() { lsof -nP -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; }
free_port() {                       # a compile that the game started can outlive it and keeps the debug port open: wait for it
  local n=0
  while busy && [ $n -lt 300 ]; do sleep 2; n=$((n + 1)); done
  busy && { echo "FAILED: port $PORT stays taken"; exit 1; }; return 0
}
R=""; stop() { [ -n "$R" ] && { kill $R 2>/dev/null; wait $R 2>/dev/null; }; pkill -f "$K/build-release/Grand_Theft_Auto_2" 2>/dev/null; R=""; }; trap stop EXIT
HIDE="LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1"; [ -n "${SHOW:-}" ] && HIDE=""
open_kit() {                       # open_kit <name> <seconds to wait> <launcher script> [arguments]: what a player's double click does
  local name="$1" limit="$2" script="$3" t; shift 3; free_port; t=$(date +%s); rm -f "$L/$name"-*.png
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="${TMPDIR:-/tmp}" PSX_VSYNC=0 $HIDE \
      LNG_FORCE_USABLE_BOUNDS=1920x1080 PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 ${SOUND_ENV-SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy} ${KIT_ENV:-} LNG_SCRIPT="$script" \
      zsh -lc '[ -n "$1" ] && PATH="$1:$PATH"; shift; exec ./Grand_Theft_Auto_2 "$@"' kit "${KIT_PATH:-}" "$@" ) > "$L/$name.log" 2>&1 & R=$!
  while [ $(( $(date +%s) - t )) -lt "$limit" ]; do
    sleep 2
    busy && { echo "$name: the game runs $(( $(date +%s) - t )) s after opening"; return 0; }
    kill -0 $R 2>/dev/null || break
  done
  echo "FAILED: $name: the game did not start"; grep -v audiodiag "$L/$name.log" | tail -15 | cut -c1-200; exit 1
}
play() { echo "wait:120;shot:$L/$1-1.png;click:969,820;wait:54000"; }           # the PLAY button of the launcher
setup_script() {                   # "Check tools", then "Generate & rebuild", where they are in a window of 1100x880
  echo "wait:120;shot:$L/setup1.png;click:323,548;wait:600;shot:$L/setup2.png;click:366,766;wait:600;shot:$L/setup3.png;wait:54000"; }
build_as_player() {                # opens the unzipped kit and waits until the game it built opens by itself (the file window cannot be scripted)
  rm -f "$L"/setup*.png; local i t=$(date +%s)
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="${TMPDIR:-/tmp}" PSX_VSYNC=0 $HIDE LNG_FORCE_USABLE_BOUNDS=1920x1080 \
      SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_SCRIPT="$(setup_script)" \
      zsh -lc 'export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; exec ./Grand_Theft_Auto_2 --disc "$1"' kit "$CUE" ) > "$L/setup.log" 2>&1 & R=$!
  for i in $(seq 360); do
    sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break
  done
  grep -q "game config .*build-release" "$L/setup.log" || { echo "FAILED: the built game did not open (see $L/setup*.png)"; grep -v audiodiag "$L/setup.log" | tail -12 | cut -c1-200; exit 1; }
  echo "built, and the game's own window opened by itself: $(( $(date +%s) - t )) s"; sleep 45; stop; pkill -f "$K/" 2>/dev/null; sleep 3
}
own_port() {                       # the setup starts the game again without our arguments: the tested copy's game.toml names the project's port
  local f
  for f in "$K/game.toml" "$K/build-release/game.toml"; do [ -f "$f" ] && "$PY" - "$f" $PORT <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
s, n = re.subn(r'(?m)^debug_port[ \t]*=.*$', 'debug_port = %s' % sys.argv[2], s, count=1)
if not n: s, n = re.subn(r'(?m)^\[runtime\][ \t]*$', '[runtime]\ndebug_port = %s' % sys.argv[2], s, count=1)
if not n: sys.exit('no [runtime] in ' + p)
open(p, 'w').write(s)
PY
  done; return 0
}
route() {                          # route <name> "<walk.py steps>": drive the running game; its pictures go to logs/kit/<name>
  local name="$1" rc; rm -rf logs/walk; mkdir -p logs/walk
  "$PY" tools/run/walk.py "$2" > "$L/route-$name.log" 2>&1; rc=$?; rm -rf "$L/$name"; cp -R logs/walk "$L/$name"
  grep -E "unknown|interpreted|goto ended|FAILED" "$L/route-$name.log" | cut -c1-200 | tail -6; [ $rc = 0 ] || exit $rc
}
LOAD="1500 START 200 START 300 CROSS 300 DOWN CROSS 500 CROSS 300 CROSS 600 CROSS 900 CROSS 1500 ram:loaded"
NEW="1500 START*6 200 START*6 300 CROSS*6 300 CROSS*6 200 CROSS*6 100 SQUARE*6 8 SQUARE*6 8 SQUARE*6 8 SQUARE*6 8 SQUARE*6 8 SQUARE*6 8 RIGHT*6 8 CROSS*6 8 DOWN*6 8 LEFT*6 8 CROSS*6 8 UP*6 8 RIGHT*6 8 RIGHT*6 8 RIGHT*6 8 RIGHT*6 8 RIGHT*6 8 RIGHT*6 8 CROSS*6 8 DOWN*6 8 DOWN*6 8 LEFT*6 8 LEFT*6 8 LEFT*6 8 LEFT*6 8 CROSS*6 8 UP*6 8 UP*6 8 CROSS*6 8 DOWN*6 8 RIGHT*6 8 RIGHT*6 8 RIGHT*6 8 RIGHT*6 8 CROSS*6 8 DOWN*6 8 LEFT*6 8 LEFT*6 8 LEFT*6 8 LEFT*6 8 LEFT*6 8 CROSS*6 8 UP*6 8 UP*6 8 RIGHT*6 8 RIGHT*6 8 RIGHT*6 8 CROSS*6 8 CIRCLE*6 100 DOWN*6 10 DOWN*6 10 CROSS*6 1800 goto:40.25:35.2 goto:40.25:34.3 400 CIRCLE*10 200 CIRCLE*10 1500 CROSS 300 CROSS 600 CROSS 900"
# the walk can stop a step short and the save window then opens under the last presses: answer it once more
NEW="$NEW 600 CIRCLE*10 200 CIRCLE*10 1500 CROSS 300 CROSS 600 CROSS 900"
saved() { head -c 8192 "$1" | grep -q BESLES-01404; }
state() {                          # state save|load: the save state of slot 1, through the running game
  "$PY" -c 'import sys, time; sys.path.insert(0, "tools/run"); from dbg import call
r = call("savestate", op=sys.argv[1], slot=1); assert r.get("ok"), r
for i in range(100):
    time.sleep(.2); s = call("savestate_status")
    if not s.get("pending"): break
print("state", sys.argv[1], "ok" if s.get("last_ok") else s); sys.exit(0 if s.get("last_ok") else 1)' "$1"; }
updated_play() {                   # after the update: PLAY, the saved game, then the save state made by the older version
  open_kit updnew 120 "$(play updnew)"; route updnew "$LOAD"; state load || exit 1; sleep 3; "$PY" tools/run/walk.py "300" > "$L/route-updstate.log" 2>&1
  rm -rf "$L/updstate"; cp -R logs/walk "$L/updstate"; stop; echo "KIT UPDATE DONE"
}
confirm_and_play() { echo "wait:120;shot:$L/$1-1.png;click:479,759;wait:600;shot:$L/$1-2.png;click:969,820;wait:54000"; }
unzip_new() { [ -e "$K" ] && { echo "$K exists"; exit 2; }; mkdir -p "$K" && unzip -q "$Z" -d "$K" || exit 1; K="$(cd "$K" && pwd)"; own_port || exit 1; }
play_as_player() {                 # "Confirm BIOS and Disc", PLAY, a new game saved in the church; quit; open again, PLAY, load the game
  rm -rf "$L"/open* "$L"/again*; own_port || exit 1
  open_kit open 120 "$(confirm_and_play open)"
  route new "$NEW quit"; stop; sleep 3
  local C="" f; for f in $(find "$K" -name card1.mcd); do saved "$f" && C="$f"; done
  [ -n "$C" ] || { echo "FAILED: no save on the card"; exit 1; }; echo "the save is in ${C#$K/}"
  open_kit again 120 "$(play again)"                             # no --disc: the choice must have been kept
  route load "$LOAD quit"; stop
  echo "KIT FIRST DONE: look at the pictures of logs/kit"
}
case "$MODE" in
first) Z="$2"; K="$3"; unzip_new
  # a first opening without a disc, for the pictures of what a player is asked (nothing is kept of it)
  ( cd "$K" && env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="${TMPDIR:-/tmp}" $HIDE LNG_FORCE_USABLE_BOUNDS=1920x1080 SDL_AUDIO_DRIVER=dummy \
      SDL_AUDIODRIVER=dummy LNG_SCRIPT="wait:120;click:323,548;wait:600;shot:$L/nodisc.png;quit" \
      zsh -lc 'export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; exec ./Grand_Theft_Auto_2' ) > "$L/nodisc.log" 2>&1
  build_as_player; play_as_player ;;
setup) Z="$2"; K="$3"; unzip_new; build_as_player; du -sh "$K"; echo "KIT SETUP DONE" ;;
play)  K="$(cd "$2" && pwd)" || exit 1; play_as_player ;;
soak)                                           # PLAY in the launcher, the saved game, then soak.py
  K="$(cd "$2" && pwd)" && own_port || exit 1
  # a kit set up on another of our machines: its stored disc path points there
  for f in "$K/build-release/settings.toml" "$K/build-release/disc.cfg" "$K/build-release/rom.cfg"; do [ -f "$f" ] && sed -i '' "s#/Users/[^/]*/RecompWorker/GTA2Recomp/ISO#$W/ISO#" "$f"; done
  # the real sound device, muted (rule C46: the test device of the minis reads too slowly): nothing comes out of the computer
  [ -f "$K/build-release/settings.toml" ] || : > "$K/build-release/settings.toml"
  for f in $(find "$K" -name settings.toml); do "$PY" tools/run/volume.py "$f" 0; echo "volume 0 in ${f#$K/}"; done
  SOUND_ENV="SDL_AUDIO_DRIVER=coreaudio SDL_AUDIODRIVER=coreaudio"; open_kit soak 120 "$(confirm_and_play soak)"
  route soak "$LOAD"; rm -rf logs/shots; mkdir -p logs/shots
  "$PY" tools/run/soak.py "${3:-20}" > "$L/soak-run.log" 2>&1; rc=$?; rm -rf "$L/soak-shots"; cp -R logs/shots "$L/soak-shots"; stop
  tail -20 "$L/soak-run.log" | cut -c1-250; exit $rc ;;
hd)                                             # hd <set up kit folder>: the HD switch on (what the Mods page writes), PLAY: the pack is made
  K="$(cd "$2" && pwd)" || exit 1; own_port || exit 1; rm -rf "$L"/hd*     # by the launcher, the saved game loaded, the HD pictures counted
  printf 'format_version = 2\n\n[[package]]\nid = "gta2.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "gta2.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$K/build-release/mods/state.toml"
  rm -rf "$K/build-release/mods/texture-packs"     # "play" waits for the pack; a click and a wait would end before it
  t=$(date +%s); open_kit hd 900 "wait:120;shot:$L/hd-1.png;play;wait:54000"; echo "from PLAY to the game, pack made: $(( $(date +%s) - t )) s"
  cat "$K/build-release/mods/texture-packs/SLES-01404-dualpass/status.txt" 2>/dev/null | head -5
  route hd "$LOAD"
  "$PY" -c 'import sys; sys.path.insert(0, "tools/run"); from dbg import call; r = call("hd_textures"); print({k: r.get(k) for k in ("replacements", "active", "draw_queries", "matched_draws", "applied_draws")}); sys.exit(0 if r.get("applied_draws") else 1)' || exit 1
  stop; sleep 3; t=$(date +%s); open_kit hd2 60 "$(play hd2)"; echo "second start, the pack kept: $(( $(date +%s) - t )) s"; stop ;;   # a pack made again takes minutes
update)                                         # update <new kit.zip> <folder set up from the older kit, with its save>: a state is saved, the new
  Z="$2"; K="$(cd "$3" && pwd)" || exit 1; own_port || exit 1; rm -rf "$L"/upd*     # zip goes over it, the root program is opened and its window shot
  open_kit updold 120 "$(play updold)"; route updold "$LOAD"; state save || exit 1; stop; sleep 3
  cards() { find "$K" -name card1.mcd -exec md5 -q {} + | sort | tr '\n' ' '; }; before="$(cards)"
  echo "$before" > "$L/upd-cards.txt"; unzip -oq "$Z" -d "$K" || exit 1
  ( cd "$K" && env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="${TMPDIR:-/tmp}" $HIDE LNG_FORCE_USABLE_BOUNDS=1920x1080 SDL_AUDIO_DRIVER=dummy \
      SDL_AUDIODRIVER=dummy LNG_SCRIPT="wait:300;shot:$L/upd-window.png;quit" \
      zsh -lc 'export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; exec ./Grand_Theft_Auto_2 --disc "$1"' kit "$CUE" ) > "$L/upd-window.log" 2>&1
  grep "codegen_setup:" "$L/upd-window.log" || { echo "FAILED: the new kit did not ask for a rebuild"; exit 1; }
  echo "KIT UPDATE OPENED" ;;
updbuild)                                       # updbuild <that folder> <fresh set-up of the same zip> <y of Generate & rebuild in upd-window.png>
  K="$(cd "$2" && pwd)" && F="$(cd "$3" && pwd)" || exit 1; own_port || exit 1
  setup_script() { echo "wait:120;shot:$L/upd1.png;click:366,$Y;wait:600;shot:$L/upd2.png;wait:54000"; }; Y="$4"
  build_as_player; own_port || exit 1
  cards() { find "$K" -name card1.mcd -exec md5 -q {} + | sort | tr '\n' ' '; }
  [ "$(cards)" = "$(cat "$L/upd-cards.txt")" ] && echo "memory cards unchanged by the update" || { echo "FAILED: the cards changed"; exit 1; }
  program() { e="$1/build-release/Grand_Theft_Auto_2"; echo "$(size -m "$e" | awk '/__text/ {print $3; exit}') $(nm -j "$e" | sort | shasum | cut -c1-12) $("$1/build-release/overlay_toolchain/psxrecomp-game" --codegen-hash 2>/dev/null | tail -1)"; }
  echo "updated: $(program "$K")"; echo "fresh:   $(program "$F")"
  [ "$(program "$K")" = "$(program "$F")" ] || { echo "FAILED: not the program of a fresh set-up"; exit 1; }
  echo "version of the folder: $(cat "$K/VERSION")"
  updated_play ;;
updload) K="$(cd "$2" && pwd)" && own_port || exit 1; updated_play ;;    # the end of updbuild alone
film)                                           # film <set up kit folder> <take folder>: PLAY, a new game to the first street, tools/run/film.py
  K="$(cd "$2" && pwd)" || exit 1; export GTA2_PORT=4498; PORT=4498      # its own port (rule C88); other games' tests stop whatever listens on theirs
  # a player's build refuses to record its sound (rule C50): the take is made with a second build of the same installed kit, in the mode "quick"
  if [ ! -x "$K/build-film/Grand_Theft_Auto_2" ]; then
    ( cd "$K" && "$PY" psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-film --exe-basename Grand_Theft_Auto_2 \
        --no-pgo --cmake-extra=-DPSX_BUILD_MODE=quick ) > "$L/film-build.log" 2>&1 || { echo "FAILED: the film build"; tail -15 "$L/film-build.log" | cut -c1-200; exit 1; }
  fi
  for f in mods saves settings.toml input.ini keybinds.ini; do [ -e "$K/build-release/$f" ] && { rm -rf "$K/build-film/$f"; cp -R "$K/build-release/$f" "$K/build-film/"; }; done
  [ -f "$K/build-film/game.toml" ] || cp "$K/build-release/game.toml" "$K/build-film/"
  K="$K/build-film"; own_port || exit 1
  KIT_ENV="PSX_X_DEBUG_PAUSE=1 PSX_INTERNAL_RESOLUTION=4x"; open_kit film 900 "wait:120;shot:$L/film-1.png;play;wait:54000"   # "play": this folder makes its HD pack first
  route film "$LOAD"; "$PY" tools/run/film.py "$3" > "$L/film-run.log" 2>&1; rc=$?; stop; grep -v '^ *$' "$L/film-run.log" | tail -40 | cut -c1-250; exit $rc ;;
music)                                          # the menu's music recorded by the film's build (after "film"), to compare with the disc's
  K="$(cd "$2" && pwd)/build-film" || exit 1; export GTA2_PORT=4497; PORT=4497; own_port || exit 1
  open_kit music 120 "$(play music)"; route music "1500 START 200 START 300 CROSS 300 1500 wav:menu"; stop; ls -l "$L/music/menu.wav" ;;
*) sed -n 2,7p "$0"; exit 2 ;;
esac
