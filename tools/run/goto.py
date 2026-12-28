"""goto.py: walk the player on foot to a map point, reading where the player is (GTA2, European disc). Used by walk.py and pad.py."""
import math
from dbg import call, frames
BIT = dict(CROSS=14, SQUARE=15, LEFT=7, RIGHT=5)
def put(port, b): call('set_input', port=port, buttons=hex(b), connected=1)
PLAYER = 0x8011FAC4                                      # x, y of the player, 16.16 blocks (GTA2, European disc)
def where(): b = bytes.fromhex(call('read_ram', addr=hex(PLAYER), len=8)['hex']); return [int.from_bytes(b[k:k + 4], 'little') / 65536 for k in (0, 4)]
def press(name, n): put(1, 0xFFFF & ~(1 << BIT[name])); frames(n); put(1, 0xFFFF); frames(12)
def goto(tx, ty):
    still = 0
    for _ in range(80):
        x, y = where(); d = math.hypot(tx - x, ty - y)
        if d < 0.08 or still >= 6: break
        press('CROSS', 3 + min(9, int(d * 6))); nx, ny = where(); moved = math.hypot(nx - x, ny - y)
        if moved < 0.02:                                 # against a wall: turn a little, step back
            still += 1; press('RIGHT', 8); press('SQUARE', 6); continue
        err = math.degrees(math.atan2(ty - ny, tx - nx) - math.atan2(ny - y, nx - x))
        err = (err + 180) % 360 - 180                    # y grows downwards: a positive error is a turn to the right
        if math.hypot(tx - nx, ty - ny) >= 0.08 and abs(err) > 8: press('RIGHT' if err > 0 else 'LEFT', max(2, int(abs(err) / 4.5)))
    print('goto ended at', where(), 'target', (tx, ty), flush=True)
