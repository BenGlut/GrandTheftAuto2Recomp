#!/bin/bash
# streets.sh: from power on to the first district with a new player: English, Play, Start on area, then a walk. Pictures and sound in logs/walk.
cd "$(dirname "$0")/../.." || exit 1
exec tools/run/run.sh build-release tools/run/walk.py "1500 START 200 START 300 CROSS 300 ram:menu CROSS 200 DOWN DOWN CROSS 500 500 CROSS 500 CROSS 500 wav:start UP*150 LEFT*40 UP*150 TRIANGLE 100 UP*200 wav:street CROSS*200 300 ram:street"
