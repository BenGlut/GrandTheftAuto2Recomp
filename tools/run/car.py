#!/usr/bin/env python3
"""car.py "<walk steps to the church's street>": walk there and on to the
streets, then get into a car. The cars are found in memory: pairs of 16.16 map positions that move
faster than a walker between two readings of the whole memory (the game held by PSX_X_DEBUG_PAUSE=1). The player walks into the road of the
nearest one, which makes it stop, and presses TRIANGLE; he is in it when CROSS takes him further than a walker goes. The state is then kept in
save state slot 5 and pictures in logs/walk. Run it with run.sh; film.py uses get_in()."""
import math, os, runpy, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from dbg import call, frames, picture
from goto import goto, put, where
W = os.path.abspath(f'{H}/../..')
def apart(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def hold(bit, n, after=0):
    put(1, 0xFFFF & ~(1 << bit)); frames(n); put(1, 0xFFFF)
    if after: frames(after)
TRIANGLE, CROSS, SQUARE, LEFT, RIGHT = 12, 14, 15, 7, 5
STREET = [(41.2, 35.5), (42.5, 35.5), (42.6, 30.0), (43.4, 27.8)]      # from the church's save point to a crossroads with traffic
def ram(): return bytes.fromhex(call('read_ram', addr='0x80000000', len=0x200000)['hex'])
def step(n):
    r = call('step', frames=n, wait=True)
    if not r.get('ok'): sys.exit(f'FAILED: step: {r}')
def moving():
    """[(distance to the player, address, (x, y), (dx, dy) a second)] of what moves faster than a walker, nearest first."""
    if not call('pause').get('ok'): sys.exit('FAILED: no pause (PSX_X_DEBUG_PAUSE=1 is missing)')
    dumps = [ram()]
    for _ in range(2): step(25); dumps.append(ram())
    p = where(); call('continue')
    if not os.path.exists(f'{W}/logs/ram/car-2.bin'):          # the first reading is kept, to look into offline (game data: stays in logs/)
        os.makedirs(f'{W}/logs/ram', exist_ok=True)
        for k, d in enumerate(dumps): open(f'{W}/logs/ram/car-{k}.bin', 'wb').write(d)
    words = [memoryview(d).cast('i') for d in dumps]; top = 256 << 16; out = []
    a, b, c = words
    for i in range(len(a) - 1):
        x = a[i]
        if x == b[i] and a[i + 1] == b[i + 1]: continue
        y = a[i + 1]
        if not (65536 < x < top and 65536 < y < top): continue
        v1 = (b[i] - x, b[i + 1] - y); v2 = (c[i] - b[i], c[i + 1] - b[i + 1])
        m1 = math.hypot(*v1) / 65536; m2 = math.hypot(*v2) / 65536
        if not (0.4 < m1 < 4 and 0.4 < m2 < 4): continue                  # half a second: a walker covers 0.3 at most
        if (v1[0] * v2[0] + v1[1] * v2[1]) / (m1 * m2) / 65536 ** 2 < 0.9: continue
        q = (c[i] / 65536, c[i + 1] / 65536); d = apart(p, q)
        if d < 12: out.append((d, 0x80000000 + 4 * i, q, (2 * v2[0] / 65536, 2 * v2[1] / 65536)))
    return sorted(out)
def driving():
    """True when CROSS takes him further than a walker goes; he is stopped again. A walker makes 0.47 blocks in 60 pictures at
    the most; a car is still slow in the first 60, so the next 60 count. TRIANGLE must not be pressed again in a car: it gets him out."""
    frames(100); put(1, 0xFFFF & ~(1 << CROSS)); a = where(); frames(60); b = where(); frames(60); c = where(); put(1, 0xFFFF)
    print(f'  CROSS held: {apart(a, b):.2f} blocks in the first 60 pictures, {apart(b, c):.2f} in the next 60', flush=True)
    if apart(b, c) <= 0.65: return False
    hold(SQUARE, 25, 80); return True
def press_for_car(n):
    """TRIANGLE n times beside whatever stands there."""
    for _ in range(n):
        a = where(); hold(TRIANGLE, 6, 40); b = where()
        if apart(a, b) > 0.15 and driving(): return True
    return False
def get_in(rounds=25):
    for turn in range(8):                              # the church is in the way: the walk goes round it on a second or later try
        for point in STREET: goto(*point)
        if apart(where(), STREET[-1]) < 1.5: break
        hold(RIGHT if turn % 2 else LEFT, 7 + 6 * turn); hold(SQUARE, 12, 12)       # another heading for the next try
    print(f'street: at {where()} after {turn + 1} tries', flush=True)
    picture(f'{W}/logs/walk/street.png')
    for r in range(rounds):
        found = moving()
        print(f'round {r}: {len(found)} moving, player at {where()}', flush=True)
        for d, addr, q, v in found[:5]: print(f'  {addr:08x} at ({q[0]:.2f}, {q[1]:.2f}) {d:.2f} away, speed ({v[0]:.2f}, {v[1]:.2f}) blocks a second', flush=True)
        if not found: frames(150); continue
        d, addr, q, v = found[0]
        speed = math.hypot(*v); way = (v[0] / speed, v[1] / speed)
        ahead = (q[0] + way[0] * min(4, 2 + speed), q[1] + way[1] * min(4, 2 + speed))      # in front of it: a driver stops for him
        goto(*ahead); picture(f'{W}/logs/walk/road-{r:02d}.png')
        if press_for_car(8): return True
    return False
if __name__ == '__main__':
    route = sys.argv[1]; sys.argv = ['walk.py', route]; runpy.run_path(f'{H}/walk.py', run_name='__main__')
    if not get_in(): sys.exit('NO CAR')
    r = call('savestate', op='save', slot=5); frames(100); s = call('savestate_status')
    picture(f'{W}/logs/walk/in-car.png'); print(f'IN A CAR at {where()}; state: {r.get("ok")} {s.get("last_ok")}')
