#!/usr/bin/env python3
"""make_icon.py: draws this project's own icon (a yellow car seen from above on a night street) into assets/psxrecomp.png and .ico,
the names the build reads. Drawn here, shape by shape: no picture of the game is used. Needs nothing but Python."""
import os, struct, zlib

N = 1024
img = [bytearray(4 * N) for _ in range(N)]

def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

def fill(points, colour, to=None):
    """Fill a polygon; with `to`, shade from colour at its top to `to` at its bottom."""
    top, bottom = min(y for _, y in points), max(y for _, y in points)
    for y in range(int(top), int(bottom)):
        xs = sorted(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1])
                    if (y0 <= y + 0.5) != (y1 <= y + 0.5))
        c = bytes((*(mix(colour, to, (y - top) / (bottom - top)) if to else colour), 255))
        for a, b in zip(xs[::2], xs[1::2]):
            a, b = max(0, round(a)), min(N, round(b))
            img[y][4 * a:4 * b] = c * (b - a)

def rounded(radius):
    import math
    arc = lambda cx, cy, a0: [(cx + radius * math.cos(math.radians(a0 + k * 6)), cy + radius * math.sin(math.radians(a0 + k * 6))) for k in range(16)]
    r = radius
    return arc(r, r, 180) + arc(N - r, r, 270) + arc(N - r, N - r, 0) + arc(r, N - r, 90)

fill(rounded(200), (38, 40, 52), to=(14, 15, 22))
fill([(236, 0), (788, 0), (788, 1024), (236, 1024)], (60, 63, 74), to=(34, 36, 45))                # the street
for x in (236, 772):                                                                               # its two edges
    fill([(x, 0), (x + 16, 0), (x + 16, 1024), (x, 1024)], (150, 152, 160))
for y in (40, 232, 784, 920):                                                                      # the dashes of the middle
    fill([(498, y), (526, y), (526, y + 104), (498, y + 104)], (236, 232, 214))
for x in (316, 640):                                                                               # four wheels
    for y in (330, 640):
        fill([(x, y), (x + 68, y), (x + 68, y + 128), (x, y + 128)], (12, 12, 16))
fill([(408, 190), (616, 190), (668, 250), (676, 800), (640, 860), (384, 860), (348, 800), (356, 250)], (255, 204, 48), to=(230, 130, 20))  # the car
fill([(420, 400), (604, 400), (636, 486), (388, 486)], (34, 52, 84), to=(88, 130, 176))            # windscreen
fill([(408, 500), (616, 500), (616, 660), (408, 660)], (255, 214, 86), to=(244, 176, 40))          # roof
fill([(388, 676), (636, 676), (608, 738), (416, 738)], (34, 52, 84))                               # rear window
for x in (398, 562):                                                                               # head and tail lamps
    fill([(x, 214), (x + 64, 214), (x + 64, 246), (x, 246)], (255, 250, 220))
    fill([(x, 818), (x + 64, 818), (x + 64, 842), (x, 842)], (214, 40, 40))
for k in range(4):                                                                                 # a taxi stripe of squares
    fill([(412 + 50 * k, 560 + 26 * (k % 2)), (462 + 50 * k, 560 + 26 * (k % 2)), (462 + 50 * k, 586 + 26 * (k % 2)), (412 + 50 * k, 586 + 26 * (k % 2))], (30, 30, 36))

def png(size):
    k = N // size; rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            r = g = b = a = 0
            for j in range(k):
                p = img[y * k + j][4 * x * k:4 * (x + 1) * k]
                r += sum(p[0::4]); g += sum(p[1::4]); b += sum(p[2::4]); a += sum(p[3::4])
            row += bytes((r * 255 // a, g * 255 // a, b * 255 // a, a // (k * k))) if a else bytes(4)
        rows.append(bytes(row))
    def chunk(kind, data): return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b'')

assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
sizes = (16, 32, 64, 128, 256); parts = [png(s) for s in sizes]
with open(os.path.join(assets, 'psxrecomp.png'), 'wb') as f: f.write(parts[-1])
with open(os.path.join(assets, 'psxrecomp.ico'), 'wb') as f:
    f.write(struct.pack('<HHH', 0, 1, len(sizes))); at = 6 + 16 * len(sizes)
    for s, p in zip(sizes, parts):
        f.write(struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(p), at)); at += len(p)
    f.write(b''.join(parts))
print('assets/psxrecomp.png and .ico written')
