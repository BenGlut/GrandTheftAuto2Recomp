#!/usr/bin/env python3
"""film.py <folder> [pictures]: film a drive in the streets with the pad: every guest picture (frames/f0000.jpg and up, 1440 x 1080), the game's sound
(sound.wav), take.txt, and with HD textures on the same drive with the original textures (original/f0000.jpg and up). The game is running, stands
by the road of the first district and was started with PSX_X_DEBUG_PAUSE=1 (tools/run/kit.sh film). The player gets into a car (car.py); the
drive is then chosen half a second at a time, by trying a few inputs from a save state and keeping the one that goes furthest, and those inputs
are played again from the first save state, picture by picture for each set of textures and once at a stretch for the sound.
PSX_INTERNAL_RESOLUTION=4x gives pictures at four times the console's size."""
import math, os, shutil, subprocess, sys, time
from dbg import call, picture
from goto import where
from car import get_in
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); TOTAL = int(sys.argv[2]) if len(sys.argv) > 2 else 1200         # about 50 pictures a second: 24 s
for d in ('frames', 'original', 'before'): shutil.rmtree(f'{OUT}/{d}', ignore_errors=True); os.makedirs(f'{OUT}/{d}')
FFMPEG = shutil.which('ffmpeg') or '/opt/homebrew/bin/ffmpeg'
def keep(folder, first, n):
    """the pictures as they are kept: JPG 1440 x 1080; the PNG ones, ten times as heavy, go at once (a mini's disk is small)"""
    d = f'{OUT}/{folder}'
    subprocess.run([FFMPEG, '-loglevel', 'error', '-y', '-start_number', str(first), '-i', f'{d}/f%04d.png', '-frames:v', str(n), '-vf',
                    'scale=1440:1080:flags=lanczos', '-pix_fmt', 'yuvj420p', '-q:v', '2', '-start_number', str(first), f'{d}/f%04d.jpg'], check=True)
    for i in range(first, first + n): os.remove(f'{d}/f{i:04d}.png')
BIT = dict(UP=4, RIGHT=5, DOWN=6, LEFT=7, TRIANGLE=12, CIRCLE=13, CROSS=14, SQUARE=15)
def pad(keys):
    b = 0xFFFF
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    return dict(port=1, buttons=hex(b), connected=1)
def hold(keys, n): call('set_input', **pad(keys)); step(n); call('set_input', **pad(''))

def fail(why): sys.exit('FAILED: ' + why)
def step(n):
    while n > 0:
        k = min(n, 250); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
def shot(path):
    if os.path.exists(path): os.remove(path)
    if not call('screenshot_hires', path=path).get('ok'): fail('no picture')
def state(op, slot=4):
    call('set_input', **pad(''))                          # the frames a state takes are played with nothing held
    r = call('savestate', op=op, slot=slot)
    if not r.get('ok'): fail(f'savestate {op}: {r}')
    for _ in range(100):
        step(2); s = call('savestate_status')              # a state is written or read at a VBlank
        if not s.get('pending'):
            if not s.get('last_ok'): fail(f'savestate {op}: {s}')
            return
    fail(f'savestate {op} never done')

def apart(a, b): return math.hypot(b[0] - a[0], b[1] - a[1])
DECIDE, AHEAD = 30, 75                                       # pictures between two choices, pictures looked ahead
# (name, [(pictures, buttons)], cost): the cost in blocks keeps the car straight where turning gains little
CHOICES = [('straight', [(AHEAD, 'CROSS')], 0), ('left', [(10, 'CROSS+LEFT'), (AHEAD - 10, 'CROSS')], 0.3),
           ('right', [(10, 'CROSS+RIGHT'), (AHEAD - 10, 'CROSS')], 0.3), ('hard left', [(DECIDE, 'CROSS+LEFT'), (AHEAD - DECIDE, 'CROSS')], 0.6),
           ('hard right', [(DECIDE, 'CROSS+RIGHT'), (AHEAD - DECIDE, 'CROSS')], 0.6)]
BACK = [('back left', [(DECIDE, 'SQUARE+LEFT'), (AHEAD - DECIDE, 'CROSS')], 0), ('back right', [(DECIDE, 'SQUARE+RIGHT'), (AHEAD - DECIDE, 'CROSS')], 0)]
def run(parts, pictures):
    """Plays the first <pictures> of the parts; returns the way the player went, in blocks."""
    way, last = 0, where()
    for n, keys in parts:
        n = min(n, pictures)
        if not n: break
        call('set_input', **pad(keys))
        while n:
            k = min(n, 15); step(k); n -= k; pictures -= k; now = where(); way += apart(last, now); last = now
    return way
def calibrate():
    """How many pictures with nothing held a save and a load of a state add to a drive: the number for which one stretch ends where the same
    stretch with a save and a load in its middle ends."""
    def stretch(middle):
        state('load'); run([(40, 'CROSS')], 40); middle(); run([(60, 'CROSS+LEFT')], 60); return where()
    def saved(): state('save', 6); state('load', 6)
    def held(n): call('set_input', **pad('')); n and step(n)
    state('load'); want = stretch(saved)
    near = sorted((apart(want, stretch(lambda: held(g))), g) for g in range(5))
    print(f'a save and a load count for {near[0][1]} pictures (off by {near[0][0]:.4f} blocks; next {near[1][1]}: {near[1][0]:.4f})', flush=True)
    return near[0][1]
def drive(total):
    """Chooses the inputs of the whole drive from save state 4; returns [(picture, buttons)] and where the player ends."""
    events, at, names = [], 0, []
    gap = calibrate(); state('load'); mark, due = (0, where()), 300
    while at < total:
        state('save', 6)
        def tried(choices):
            out = []
            for name, parts, cost in choices:
                state('load', 6); start = where(); way = run(parts, AHEAD); out.append((apart(start, where()) + 0.3 * way - cost, name, parts))
            return out
        scores = tried(CHOICES)
        if max(scores)[0] < 1.5: scores += tried(BACK)                     # stuck against something: try backing out
        score, name, parts = max(scores)
        state('load', 6); events.append((at, '')); at += gap; n = max(0, min(DECIDE, total - at)); pos = 0
        for length, keys in parts:
            if pos >= n: break
            events.append((at + pos, keys)); pos += length
        run(parts, n); at += n; names.append(name)
        if at >= due:                                 # a walker makes 2.5 blocks in 300 pictures: arrested, out of the car or stuck
            if apart(mark[1], where()) < 3.5:
                why = f'the car no longer goes: {apart(mark[1], where()):.1f} blocks in the 300 pictures before {at}'
                if mark[0] < 1000: fail(why)
                print(f'{why}: the take ends at {mark[0]}', flush=True); call('set_input', **pad('')); return events, mark[1], mark[0]
            mark, due = (at, where()), due + 300
        if len(names) % 10 == 0: print(f'{at} pictures chosen, at {where()}, last: {names[-10:]}', flush=True)
    call('set_input', **pad(''))
    return events, where(), total
def play(pictures):
    """The drive from its save state, pictures kept in <pictures> (a folder name) if one is given; returns the sound samples at both ends."""
    state('load'); a = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)['tap_total']
    marks = sorted(set(events) | {TOTAL})
    at = kept = 0
    while at < TOTAL:
        if at in events:
            r = call('set_input', **pad(events[at]))
            if not r.get('ok'): fail(f'set_input: {r}')
        if pictures:
            step(1); shot(f'{OUT}/{pictures}/f{at:04d}.png'); at += 1
            if at % 200 == 0 or at == TOTAL: keep(pictures, kept, at - kept); kept = at
        else: nxt = next(m for m in marks if m > at); step(nxt - at); at = nxt
    b = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)['tap_total']
    return a, b

if not get_in(): fail('no car')
r = call('pause')
if not r.get('ok'): fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
state('save')
chosen, end, TOTAL = drive(TOTAL); events = dict(chosen)          # of two choices at the same picture, the later one
play(None)                                   # the first load of a run of the program does not replay the same (seen on Spyro)
hd = call('hd_textures'); with_hd = bool(hd.get('replacements') and hd.get('active'))
play('frames'); at_end = where(); after = call('hd_textures')
if apart(at_end, end) > 0.3: fail(f'the replay does not repeat the drive: it ends at {at_end}, the chosen drive at {end}')
if os.environ.get('GTA2_BEFORE'):   # the same drive with the sprites cut to whole dots, as before 0.3.0, to set side by side
    os.makedirs(f'{OUT}/before'); call('mod_cmd', name='sprite_precision', args='0'); play('before'); call('mod_cmd', name='sprite_precision', args='1')
    if apart(at_end, where()) > 0.05: fail('the drive with the whole dots differs')
a, b = play(None)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): fail(f'no sound: {r}')
os.remove(f'{OUT}/one.wav')
second = 'no second set: the HD textures are off'
if with_hd:
    q, ap = after['draw_queries'] - hd['draw_queries'], after['applied_draws'] - hd['applied_draws']
    r = call('hd_textures', replacements=0)
    if not r.get('ok') or r.get('replacements'): fail(f'HD textures stay on: {r}')
    play('original'); other = where()
    if apart(at_end, other) > 0.05: fail(f'the two drives differ: {at_end} and {other}')
    second = f'original/f0000.jpg to f{TOTAL - 1:04d}.jpg, the same inputs from the same save state; frames/ has the HD textures (at least {ap} draws of {q} replaced over the take and its sound run)'
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Grand Theft Auto 2 (European disc, SLES-01404), the macOS kit set up on this computer: a drive in the first district
pictures: frames/f0000.jpg to f{TOTAL - 1:04d}.jpg (1440 x 1080), {TOTAL}, every guest picture, 50 a second, internal resolution 4x of the console's lines
original textures: {second}
sound: sound.wav, 44100 Hz stereo, {b - a} samples ({(b - a) / 44100:.2f} s: with it, play the pictures at {TOTAL * 44100 / (b - a):.3f} a second, the
console's own rate), the same inputs played again from the same save state
how it was played: by a script, not a person; the car ends at ({at_end[0]:.2f}, {at_end[1]:.2f}), chosen drive ended at ({end[0]:.2f}, {end[1]:.2f})
unknown dispatches: {miss}
''')
print(open(f'{OUT}/take.txt').read())
