#!/usr/bin/env python3
"""film.py <folder>: film a scene of the streets with the pad: every guest picture (frames/f0000.png and up), the game's sound (sound.wav),
take.txt. The game is running, stands by the road of the first district and was started with PSX_X_DEBUG_PAUSE=1 (tools/run/kit.sh film).
The inputs are the SCENE below, so they are the same twice: a save state is taken, the scene is played picture by picture, the state is loaded again
and the scene is played at a stretch for the sound. PSX_INTERNAL_RESOLUTION=4x gives pictures at four times the console's size."""
import math, os, sys, time
from dbg import call, picture
from goto import where
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); os.makedirs(f'{OUT}/frames', exist_ok=True); 
# (pictures, buttons held): TO_ROAD is played before the take; then the script gets into a car, and SCENE is filmed; 50 pictures a second
TO_ROAD = [(100, '')]                                   # tools/run/kit.sh film walks to the crossroads before
SCENE = [(100, 'CROSS'), (20, 'CROSS+LEFT'), (130, 'CROSS'), (20, 'CROSS+RIGHT'), (170, 'CROSS'), (25, 'CROSS+LEFT'), (120, 'CROSS'),
         (25, 'CROSS+RIGHT'), (150, 'CROSS'), (40, 'SQUARE'), (20, 'CROSS+LEFT'), (150, 'CROSS'), (20, 'CROSS+RIGHT'), (110, 'CROSS')]
BIT = dict(UP=4, RIGHT=5, DOWN=6, LEFT=7, TRIANGLE=12, CIRCLE=13, CROSS=14, SQUARE=15)
def pad(keys):
    b = 0xFFFF
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    return dict(port=1, buttons=hex(b), connected=1)
def hold(keys, n): call('set_input', **pad(keys)); step(n); call('set_input', **pad(''))

DRIVING = 1.6                                 # blocks in 40 pictures: a car; a walker covers about half of it
def fail(why): sys.exit('FAILED: ' + why)
def step(n):
    while n > 0:
        k = min(n, 250); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
def shot(path):
    if os.path.exists(path): os.remove(path)
    if not call('screenshot_hires', path=path).get('ok'): fail('no picture')
def state(op):
    r = call('savestate', op=op, slot=4)
    if not r.get('ok'): fail(f'savestate {op}: {r}')
    for _ in range(100):
        step(2); s = call('savestate_status')              # a state is written or read at a VBlank
        if not s.get('pending'):
            if not s.get('last_ok'): fail(f'savestate {op}: {s}')
            return
    fail(f'savestate {op} never done')

def plan():
    """picture number -> the calls made before it is played"""
    events, at = {}, 0
    for n, keys in SCENE: events.setdefault(at, []).append(('set_input', pad(keys))); at += n
    return events, at
def get_in():
    """Onto the road, then TRIANGLE each time a car may be close, until the player moves as fast as a car (cars stop for someone in the road)."""
    for n, keys in TO_ROAD: hold(keys, n)
    for i in range(30):
        step(60); hold('TRIANGLE', 6); step(90); a = where(); hold('CROSS', 40); b = where(); d = math.hypot(b[0] - a[0], b[1] - a[1])
        print(f'try {i}: moved {d:.2f} blocks in 40 pictures, at {b}', flush=True)
        if d > DRIVING: hold('SQUARE', 50); step(50); return True
    return False
def play(pictures):
    """The scene from its save state; returns the sound samples of its first and after its last picture."""
    state('load'); a = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)['tap_total']
    marks = sorted(set(events) | {total})
    at = 0
    while at < total:
        for cmd, kw in events.get(at, []):
            r = call(cmd, **kw)
            if not r.get('ok'): fail(f'{cmd}: {r}')
        if pictures: step(1); shot(f'{OUT}/frames/f{at:04d}.png'); at += 1
        else: nxt = next(m for m in marks if m > at); step(nxt - at); at = nxt
    b = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)['tap_total']
    return a, b

events, total = plan()
r = call('pause')
if not r.get('ok'): fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
print('in a car' if get_in() else 'NO CAR: the take is on foot', flush=True)
state('save')
play(False)                                  # the first load of a run of the program does not replay the same (seen on Spyro)
play(True)
a, b = play(False)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): fail(f'no sound: {r}')
os.remove(f'{OUT}/one.wav')
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Grand Theft Auto 2 (European disc, SLES-01404), the macOS kit set up on this computer: the streets of the first district
pictures: frames/f0000.png to f{total - 1:04d}.png, {total}, every guest picture, 50 a second, internal resolution 4x of the console's lines
sound: sound.wav, 44100 Hz stereo, {b - a} samples, the same inputs played again from the same save state
how it was played: by a script, not a person
unknown dispatches: {miss}
''')
if miss != 0: fail('code was called that nobody translated')
print('FILM OK', total, 'pictures', (b - a) / 44100, 's of sound')
