#!/usr/bin/env python3
"""alive.py [seconds]: does the game keep running? Reads the frame counter (port 4473) once a second; fails when the game is gone or stands still."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
last = -1
for s in range(int((sys.argv[1:] or ['20'])[0])):
    try: now = call('frame')['frame']
    except (OSError, ValueError, KeyError): sys.exit(f'GONE after {s} s, last frame {last}')
    if s > 5 and now == last: sys.exit(f'STILL at frame {now}')
    last = now; time.sleep(1)
picture(f'{W}/logs/shots/alive.png'); print(f'ALIVE at frame {last}; unknown:', call('dispatch_stats').get('miss_total'), 'interpreted:', call('dirty_ram_stats'))
