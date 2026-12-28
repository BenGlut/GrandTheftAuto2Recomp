"""soaktools.py: pictures and verdicts for tools/run/soak.py (from the steps.py that our ports share)."""
import os, struct, sys, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = f'{W}/logs/shots'; os.makedirs(OUT, exist_ok=True)
NONE = 0xFFFF; T0 = time.time(); _n = 0
def ram(a, n):
    for _ in range(20):
        try: return bytes.fromhex(call('read_ram', addr=hex(a), len=n)['hex'])
        except (KeyError, ValueError): time.sleep(0.2)
    sys.exit('FAILED: the debug server does not give the memory')
def u32(a): return int.from_bytes(ram(a, 4), 'little')
def u16(a): return int.from_bytes(ram(a, 2), 'little')
def u8(a): return ram(a, 1)[0]
def frame(): return call('frame')['frame']
def say(*a): print(f'{time.time() - T0:6.1f}s frame {frame()}', *a, flush=True)
def shot(name):
    global _n; _n += 1; p = f'{OUT}/{_n:03d}-{name}.png'
    if os.path.exists(p): os.remove(p)
    picture(p); end = time.time() + 5                                                    # the game writes it with its next picture
    while time.time() < end:
        if os.path.exists(p) and open(p, 'rb').read()[-8:-4] == b'IEND': return p
        time.sleep(0.02)
    sys.exit(f'FAILED: no picture {p}')
def fail(why):
    try: shot('failed'); print(call('dispatch_stats'))
    except (OSError, ValueError, SystemExit) as e: print('no answer from the game:', e)
    sys.exit(f'FAILED: {why}')
def pixels(path):
    """Every 97th pixel of a PNG, as bytes. Only what the debug server writes: 8 bits, RGB or RGBA, not interlaced."""
    d = open(path, 'rb').read(); i, z = 8, b''
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8:i + 8 + n]; i += 12 + n
        if k == b'IHDR': w, h, depth, kind = struct.unpack('>IIBB', c[:10])
        elif k == b'IDAT': z += c
    if depth != 8 or kind not in (2, 6): raise ValueError(f'{path}: depth {depth}, kind {kind}')
    q = 4 if kind == 6 else 3; raw = zlib.decompress(z); line = w * q; old = bytearray(line); out = bytearray()
    for y in range(h):
        t = raw[y * (line + 1)]; r = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        if t:
            for x in range(line):
                a = r[x - q] if x >= q else 0; b = old[x]; c = old[x - q] if x >= q else 0
                if t == 1: p = a
                elif t == 2: p = b
                elif t == 3: p = (a + b) // 2
                else: p = min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2]
                r[x] = (r[x] + p) & 255
        old = r
        for x in range(y * 31 % 97, w, 97): out += r[x * q:x * q + 3]
    return bytes(out)
def same(a, b, much=0.05):
    """True when at most `much` of the pixels changed clearly."""
    if a is None or b is None or len(a) != len(b): return False
    n = len(a) // 3; return sum(max(abs(a[i + j] - b[i + j]) for j in range(3)) > 40 for i in range(0, 3 * n, 3)) <= much * n

def report():
    """The three figures every route ends with. Fails on code that nobody translated."""
    m = call('dispatch_stats'); print('unknown dispatches:', m); print('interpreter:', call('dirty_ram_stats').get('insns_run'), 'instructions')
    a = call('audio_stats'); o = a.get('out', {}); print('sound:', [(t['name'], t['audible'], t['peak']) for t in a['taps']], 'underruns', o.get('underruns'))
    if m.get('miss_total') != 0: fail('code was called that nobody translated')

