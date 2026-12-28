#!/bin/bash
# load.sh: from power on, LOAD GAME, the first game of the card in saves-test, then on into the district. Pictures in logs/walk.
# The card must hold a game: saved in play at the church (NOTES.md, "Saving").
cd "$(dirname "$0")/../.." || exit 1
exec tools/run/run.sh build-release tools/run/walk.py "1500 START 200 START 300 CROSS 300 DOWN CROSS 500 CROSS 300 CROSS 600 CROSS 900 CROSS 1500 ram:loaded"
