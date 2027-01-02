#!/usr/bin/env python3
"""gta2_hdpack.py - make an HD texture pack for Grand Theft Auto 2 from your own disc (Europe SLES-01404,
France SLES-02453 or USA SLUS-00789: their pictures are the same).

  python3 tools/assets/gta2_hdpack.py [disc .cue or .bin] [--out PACK FOLDER] [--ai] [--jobs N] [--only WIL,STE,BIL,MENU]

Run from a set-up kit it needs no argument: it reads the disc in disc/ and writes the pack where the launcher looks for
it, build-release/mods/texture-packs/<game id>-dualpass. The launcher runs it for you when you turn on "DualPass HD
textures (from your disc)" in its Mods page (OpenGL); this is the command line version.
Python 3.9 or newer, standard library only. Keep the pack on your machine: it is made from the game's artwork.

Each district file (WIL.STY, STE.STY, BIL.STY) holds 8 pages of sprites and 6 pages of 64 tiles, uploaded whole; the
front end program holds the menu pictures in pieces, with a table of their sizes and palettes. Every sprite, tile and piece is enlarged 4 times on its own, so
nothing bleeds between neighbours. Tiles and sprite pages are stored as palette indices (one image a page, named after
the CRC-32 of the page): they follow every palette the game uses with them (clothes, car paints, shadows, fades). A sprite
page is read with 16 colours (<crc>-index.png) and, for the cars and their damage pieces, with 256 (<crc>-index8.png,
which the engine takes for 256-colour draws). The cars are redrawn square by square, each in the paint it was drawn for.

Two passes ("DualPass HD"), shared with other games in dualpass.py: pass 1 is ours; with --ai, pass 2 (Real-ESRGAN,
downloaded once, a graphics card with Vulkan or Metal) redraws them; its dots come back to the palette's entries. A
tile or a square of a car that pass 2 moves further from the original keeps pass 1 (measured one by one). The loading screens and legal texts are copied by the game straight into the picture memory:
no texture is drawn, so they stay as they are.
"""
import functools
import multiprocessing
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d

VERSION = 4                                              # raise it when the pictures change: the launcher then makes the pack again
SCALE = 4
PACK_DIR = 'gta2-texture-replacements'
BOOT = {'SLES_014.04': 'SLES-01404', 'SLES_024.53': 'SLES-02453', 'SLUS_007.89': 'SLUS-00789'}
# A tile or a square of a car keeps pass 1 when pass 2, brought back to the original size, is this much further from the original than pass 1.
AWAY = (float(os.environ.get('GTA2_HD_AWAY', '1.0')), float(os.environ.get('GTA2_HD_AWAY_PLUS', '0.0')))

PAINTS = (218, 254)                                       # the palettes the game repaints cars with
BLOCK = 16                                                # texels: the square for which one car palette is chosen
MARGIN = 4                                                # texels around it that both passes see
CARS = []                                                 # (number of the art, the page's squares of pass 2, place)
ICON_BYTES = 1344                                        # the menu's small icons, 48 x 28
# A district file: size, palette-number table of the sprites, sprite records, start of the sprite pages. STE's last tile
# page stops 96 bytes short of the others, so nothing here is counted from the end of the file.
CITIES = {'WIL.STY': (890428, 0xd0c, 0x1e78, 37436), 'STE.STY': (890316, 0xcfc, 0x1e68, 37420),
          'BIL.STY': (890708, 0xe24, 0x1f90, 37716)}
# Sprites stand one kind after the other; the file starts with the count of each. Kind 0 = cars (256 colours),
# 1 to 5 = people, objects, effects, letters (16 colours), 6 = car damage pieces (256 colours).
SPRITE_KINDS = 7
PAGE_BYTES, SPRITE_PAGES, TILE_PAGES, TILE_PAGE, TILE_BYTES, PALETTES = 61440, 8, 6, 32768, 34816, 152576
# ---------------------------------------------------------------- disc

class Disc:
    """ISO 9660 reader for the data track (raw 2352-byte sectors or plain 2048-byte ones)."""

    def __init__(self, path):
        if path.lower().endswith('.cue'):
            path = self.first_file(path)
        self.f = open(path, 'rb')
        self.f.seek(0)
        raw = self.f.read(12) == b'\0' + b'\xff' * 10 + b'\0'
        self.size, self.skip = (2352, 24) if raw else (2048, 0)
        volume = self.read(16, 2048)
        if volume[1:6] != b'CD001':
            sys.exit('%s: not a PlayStation disc image (use the .cue or the first .bin track)' % path)
        self.files = {}
        self.walk(*self.extent(volume[156:190]))

    @staticmethod
    def first_file(cue):
        with open(cue, encoding='utf-8', errors='replace') as f:
            for line in f:
                line = line.strip()
                if line.upper().startswith('FILE'):
                    name = line.split('"')[1] if '"' in line else line.split()[1]
                    return os.path.join(os.path.dirname(cue), name)
        sys.exit('%s: no FILE line' % cue)

    @staticmethod
    def extent(record):
        return struct.unpack_from('<I', record, 2)[0], struct.unpack_from('<I', record, 10)[0]

    def read(self, sector, size):
        out = []
        for i in range((size + 2047) // 2048):
            self.f.seek((sector + i) * self.size + self.skip)
            out.append(self.f.read(2048))
        return b''.join(out)[:size]

    def walk(self, sector, size):
        data, i = self.read(sector, size), 0
        while i < len(data):
            n = data[i]
            if n == 0:
                i = (i // 2048 + 1) * 2048
                continue
            record = data[i:i + n]
            name = record[33:33 + record[32]].decode('ascii', 'replace').split(';')[0]
            if name not in ('\0', '\x01'):
                if record[25] & 2:
                    self.walk(*self.extent(record))
                else:
                    self.files[name.upper()] = self.extent(record)
            i += n


# ---------------------------------------------------------------- enlarging (palette index in, palette index out)

def looks_like(colours, tolerance=3.0):
    memo = {}

    def lab(v):
        r, g, b = v & 31, v >> 5 & 31, v >> 10 & 31
        return .299 * r + .587 * g + .114 * b, r - g, b - g

    def near(a, b):
        if a == b:
            return True
        key = (a, b) if a < b else (b, a)
        same = memo.get(key)
        if same is None:
            p, q = colours[a], colours[b]
            if (p == 0) != (q == 0):
                same = False
            else:
                p, q = lab(p), lab(q)
                same = abs(p[0] - q[0]) * 2 + (abs(p[1] - q[1]) + abs(p[2] - q[2])) / 2 <= tolerance
            memo[key] = same
        return same
    return near


def scale2x(px, w, h, near):
    """Scale2x with a colour tolerance: turns staircases into diagonals."""
    out, wide = [0] * (w * h * 4), w * 2
    for y in range(h):
        row = y * w
        up = row - w if y else row
        down = row + w if y < h - 1 else row
        o = y * 2 * wide
        for x in range(w):
            e = px[row + x]
            b, k = px[up + x], px[down + x]
            d = px[row + x - 1] if x else e
            f = px[row + x + 1] if x < w - 1 else e
            e0 = e1 = e2 = e3 = e
            if b != k and d != f and not near(b, k) and not near(d, f):
                if near(d, b): e0 = d
                if near(b, f): e1 = f
                if near(d, k): e2 = d
                if near(k, f): e3 = f
            i = o + x * 2
            out[i], out[i + 1], out[i + wide], out[i + wide + 1] = e0, e1, e2, e3
    return out


def taps(scale):
    """Mitchell-Netravali filter: four (source offset, weight) pairs for each position inside a source texel."""
    b = c = 1 / 3

    def k(x):
        x = abs(x)
        if x < 1:
            return ((12 - 9 * b - 6 * c) * x ** 3 + (-18 + 12 * b + 6 * c) * x * x + 6 - 2 * b) / 6
        if x < 2:
            return ((-b - 6 * c) * x ** 3 + (6 * b + 30 * c) * x * x + (-12 * b - 48 * c) * x + 8 * b + 24 * c) / 6
        return 0.0
    out = []
    for i in range(scale):
        at = (i + .5) / scale - .5
        first = int(at // 1) - 1
        out.append([(first + j, k(at - first - j)) for j in range(4)])
    return out


def fill_pinholes(px, w, h, colours):
    """Lone transparent texels in an almost solid tile (the black of the original palette) take the darkest colour around
    them: once the rest is smooth they would stand out as black dots. Fences and trees have more holes and stay as they are."""
    holes = [i for i, v in enumerate(px) if not colours[v]]
    if not holes or len(holes) * 16 > len(px):
        return px
    out = list(px)
    for i in holes:
        x, y = i % w, i // w
        ring = [px[j * w + k] for j in range(max(y - 1, 0), min(y + 2, h)) for k in range(max(x - 1, 0), min(x + 2, w))]
        ring = [v for v in ring if colours[v]]
        if len(ring) >= 5:
            out[i] = min(ring, key=lambda v: .299 * (colours[v] & 31) + .587 * (colours[v] >> 5 & 31) + .114 * (colours[v] >> 10 & 31))
    return out


def undither(px, w, h, colours, reach=3.6):
    """Colours as (r, g, b, coverage), each texel averaged with the neighbours of nearly the same colour: the dithering of
    the 16-colour originals melts into gradients, real edges stay."""
    rgb = [(v & 31, v >> 5 & 31, v >> 10 & 31, 1.0 if v else 0.0) for v in colours]
    share, out = {}, []

    def weight(a, b):
        if not colours[a] or not colours[b]:
            return 0.0
        p, q = rgb[a], rgb[b]
        off = .299 * abs(p[0] - q[0]) + .587 * abs(p[1] - q[1]) + .114 * abs(p[2] - q[2])
        off += .15 * (abs(p[0] - p[1] - q[0] + q[1]) + abs(p[2] - p[1] - q[2] + q[1]))
        return max(0.0, 1 - off / reach)
    ring = [(-1, -1, .5), (0, -1, 1), (1, -1, .5), (-1, 0, 1), (1, 0, 1), (-1, 1, .5), (0, 1, 1), (1, 1, .5)]
    for y in range(h):
        for x in range(w):
            me = px[y * w + x]
            r, g, b, cover = rgb[me]
            total = 1.0
            for dx, dy, k in ring:
                other = px[min(max(y + dy, 0), h - 1) * w + min(max(x + dx, 0), w - 1)]
                if other == me:
                    f = k
                else:
                    f = share.get((me, other))
                    if f is None:
                        f = share[me, other] = weight(me, other)
                    f *= k
                if f:
                    q = rgb[other]
                    r += q[0] * f; g += q[1] * f; b += q[2] * f; total += f
            out.append((r / total, g / total, b / total, cover))
    return out


def smooth(px, w, h, colours, scale, texels=None):
    """Interpolates the colours, then goes back to the palette: to a colour found around the texel or, with 16 colours,
    to another entry that the drawing uses when that one is clearly closer (the artist's own colour ramps). Never to an
    entry it does not use: the game draws the same picture with other palettes too, and there it may be any colour."""
    weights = taps(scale)
    rgb = [(v & 31, v >> 5 & 31, v >> 10 & 31, 1.0 if v else 0.0) for v in colours]
    others = [i for i in sorted(set(px)) if colours[i]] if len(colours) <= 16 else []
    clear = colours.index(0) if 0 in colours else 0
    texels = texels or [rgb[v] for v in px]
    rows = []
    for y in range(h):
        line, row = texels[y * w:(y + 1) * w], []
        for x in range(w):
            for pairs in weights:
                r = g = b = c = 0.0
                for o, k in pairs:
                    q = line[min(max(x + o, 0), w - 1)]
                    k *= q[3]
                    r += q[0] * k; g += q[1] * k; b += q[2] * k; c += k
                row.append((r, g, b, c))
        rows.append(row)
    out, memo = [], {}
    for y in range(h):
        lines = [px[min(max(y + o, 0), h - 1) * w:][:w] for o in (-1, 0, 1)]
        around = []
        for x in range(w):
            near = set()
            for line in lines:
                near.update(line[max(x - 1, 0):x + 2])
            around.append(tuple(sorted(i for i in near if colours[i])))
        for pairs in weights:
            (r0, k0), (r1, k1), (r2, k2), (r3, k3) = [(rows[min(max(y + o, 0), h - 1)], k) for o, k in pairs]
            for x in range(w * scale):
                near = around[x // scale]
                a, b, c, d = r0[x], r1[x], r2[x], r3[x]
                cover = a[3] * k0 + b[3] * k1 + c[3] * k2 + d[3] * k3
                if cover < .5 or not near:
                    out.append(clear)
                    continue
                if len(near) == 1 and not others:
                    out.append(near[0])
                    continue
                red = (a[0] * k0 + b[0] * k1 + c[0] * k2 + d[0] * k3) / cover
                green = (a[1] * k0 + b[1] * k1 + c[1] * k2 + d[1] * k3) / cover
                blue = (a[2] * k0 + b[2] * k1 + c[2] * k2 + d[2] * k3) / cover
                key = (int(red * 2), int(green * 2), int(blue * 2), near)
                best = memo.get(key)
                if best is None:
                    least = 1e9
                    for i in others or near:
                        q = rgb[i]
                        off = .299 * (q[0] - red) ** 2 + .587 * (q[1] - green) ** 2 + .114 * (q[2] - blue) ** 2
                        if i not in near:
                            off = off * 3 + .15
                        if off < least:
                            least, best = off, i
                    memo[key] = best
                out.append(best)
    return out


def first_pass(a):
    """pass 1 of this game, x4 -> rows of palette indices. Tiles and 256-colour pictures are smoothed; sprites and letters
    keep their outlines crisp. A car that the game damages while it runs is enlarged the same way (gta_hd_sprite.c)."""
    w, h, colours, part = a.w, a.h, a.pal, list(a.px)
    tile, bits = a.more
    if tile or bits == 8:
        part = smooth(part, w, h, colours, SCALE, undither(part, w, h, colours))
    else:
        part = smooth(scale2x(part, w, h, looks_like(colours)), w * 2, h * 2, colours, SCALE // 2)
    return [bytes(part[r * w * SCALE:(r + 1) * w * SCALE]) for r in range(h * SCALE)]


def plain(a):
    """dualpass.py asks every drawing for its pass 1: it gets ours."""
    return d.Kept(a, first_pass(a))


def distance(a, rows):
    """how far a picture x4 is from the drawing, once brought back to its size: the mean difference of its dots"""
    w, h, colours = a.w, a.h, a.pal
    rgb = [(v & 31, v >> 5 & 31, v >> 10 & 31) if v else None for v in colours]
    total = 0.0
    for y in range(h):
        for x in range(w):
            seen = [rgb[rows[y * SCALE + j][x * SCALE + i]] for j in range(SCALE) for i in range(SCALE)]
            seen = [c for c in seen if c]
            own = rgb[a.px[y * w + x]]
            if own is None or len(seen) * 2 < SCALE * SCALE:
                total += 0.0 if (own is None) == (len(seen) * 2 < SCALE * SCALE) else 16.0
                continue
            r, g, b = (sum(c[k] for c in seen) / len(seen) - own[k] for k in range(3))
            total += abs(.299 * r + .587 * g + .114 * b) + (abs(r - g) + abs(b - g)) / 2
    return total / (w * h)


def car_entries(a, dots, one):
    """pass 2 of a square of a car, RGBA x4 -> rows of palette indices. Each dot takes the nearest colour among the entries
    of the texels around it, never one from farther: the game repaints the cars, and there such an entry may be any colour.
    Where two of these entries look the same in this paint, the one of pass 1 stays, for the same reason."""
    w, h, px = a.w, a.h, a.px
    rgb = [d.c16(v) for v in a.pal]
    memo, out = {}, []
    for y in range(h):
        lines = [bytearray(w * SCALE) for _ in range(SCALE)]
        for x in range(w):
            near = {px[r * w + c] for r in range(max(y - 1, 0), min(y + 2, h)) for c in range(max(x - 1, 0), min(x + 2, w))}
            solid = tuple(sorted(i for i in near if a.pal[i]))
            clear = next((i for i in sorted(near) if not a.pal[i]), None)
            for j in range(SCALE):
                row = dots[y * SCALE + j]
                for i in range(x * SCALE, (x + 1) * SCALE):
                    r, g, b, seen = row[i * 4:i * 4 + 4]
                    if clear is not None and (not seen or not solid):
                        lines[j][i] = clear
                        continue
                    key = solid, r >> 2, g >> 2, b >> 2
                    entry = memo.get(key)
                    if entry is None:
                        entry = memo[key] = min(solid, key=lambda n: 2 * (rgb[n][0] - r) ** 2 + 4 * (rgb[n][1] - g) ** 2
                                                + 3 * (rgb[n][2] - b) ** 2)
                    lines[j][i] = entry
        out += [bytes(line) for line in lines]
    same = d.alike(a)
    if same:
        out = [bytes(p if same[e << 8 | p] else e for e, p in zip(two, first)) for two, first in zip(out, one)]
    return out


def compare(job):
    """-> (number, distance of pass 1, distance of pass 2, rows of pass 1, rows of pass 2)"""
    k, a, ai = job
    one = first_pass(a)
    two = ai.rows() if isinstance(ai, d.Kept) else car_entries(a, ai, one)
    return k, distance(a, one), distance(a, two), one, two


def keep_first(arts, hd, say, pool, p0, p1):
    """the last word on pass 2: a tile or a square of a car that pass 2 moves further from the original keeps pass 1; the
    squares of the cars that pass are handed to car_page()"""
    cars = {k: (squares, at) for k, squares, at in CARS}
    jobs = [(k, arts[k], v) for k, v in hd.items() if v is not None and (arts[k].more[0] or k in cars)]
    report = []
    for k, one, two, first, second in say.pool(pool.imap_unordered(compare, jobs), len(jobs), p0, p1, 'Comparing the two passes'):
        kept = two > one * AWAY[0] + AWAY[1]
        if kept:
            hd[k] = None                                 # dualpass.py then takes pass 1
        elif k in cars:
            squares, at = cars[k]
            squares[at] = second
        if k in cars:
            hd[k] = None                                 # car_page() writes these, not dualpass.py
        if os.environ.get('GTA2_HD_REPORT'):
            a = arts[k]
            report.append((k, a.w, a.h, a.pal, bytes(a.px), one, two, first, second, kept, k in cars))
    taken = sum(len(s) for s in {id(squares): squares for _, squares, _ in CARS}.values())
    both = sum(v is not None for v in hd.values()) + taken
    print('gta2_hdpack: %d drawings with both passes, %d with pass 1 only (of the cars\' squares: %d of %d with both)'
          % (both, len(arts) - both, taken, len(CARS)), file=sys.stderr)
    if os.environ.get('GTA2_HD_REPORT'):
        import pickle
        with open(os.environ['GTA2_HD_REPORT'], 'wb') as f:
            pickle.dump(sorted(report), f)


# ---------------------------------------------------------------- what the game uploads

def colours_at(data, at, n):
    return struct.unpack_from('<%dH' % n, data, at)


def cut_out(px, row, x, y, w, h):
    return [v for r in range(y, y + h) for v in px[r * row + x:r * row + x + w]]


def district(data, name, arts, sheets, pool):
    size, numbers_at, records_at, pages = CITIES[name]
    if len(data) != size:
        raise ValueError('%s of this disc is not the one this tool knows.' % name)
    counts = struct.unpack_from('<%dH' % SPRITE_KINDS, data, 0)
    kind_of = [k for k, n in enumerate(counts) for _ in range(n)]
    total = len(kind_of)
    numbers = struct.unpack_from('<%dH' % (total - counts[6]), data, numbers_at)   # the damage pieces have none
    palettes = pages + SPRITE_PAGES * PAGE_BYTES
    tiles = palettes + PALETTES
    data = data.ljust(tiles + TILE_PAGES * TILE_BYTES, b'\0')      # the palettes a short last page lacks: empty slots
    paints = [colours_at(data, palettes + 512 * n, 256)         # the cars' own palettes, then their other paints
              for n in [*sorted(set(numbers[:counts[0]])), *range(*PAINTS)]]
    rects = [[] for _ in range(SPRITE_PAGES)]                    # page -> (x, y, w, h, palette number), 16 colours
    for i in range(total - counts[6]):
        w, h, z, off = struct.unpack_from('<BBHI', data, records_at + 8 * i)
        page, y, x = off // PAGE_BYTES, off % PAGE_BYTES // 256, off % 256
        if kind_of[i] == 0 or w <= 1 or h <= 1 or page >= SPRITE_PAGES:
            continue                                             # a car, or an empty place
        h, w = min(h, 240 - y), min(w, 256 - x)
        wide = z if 2 * w - 1 <= z <= 2 * w else 2 * w
        rects[page].append((2 * x, y, wide, h, numbers[i]))
    cars = []
    for page in range(SPRITE_PAGES):
        data_at = pages + page * PAGE_BYTES
        upload = data[data_at:data_at + PAGE_BYTES]
        crc = zlib.crc32(upload)
        if crc in sheets:
            continue
        nibbles = [v for b in upload for v in (b & 15, b >> 4)]
        places = {}
        for x, y, w, h, number in sorted(rects[page]):
            if (x, y, w, h) not in places:
                places[x, y, w, h] = len(arts)
                pal = colours_at(data, palettes + 512 * number, 16)
                arts.append(d.Art(w, h, bytes(cut_out(nibbles, 512, x, y, w, h)), pal, follow=1, more=(False, 4)))
        # The cars and their damage pieces: the game reads the same page with 256 colours, in a second picture.
        sheets[crc] = dict(w=128, h=240, data=upload, put={}, index=(0, places))
        cars.append((crc, upload, shared(places)))
    for (crc, upload, texels), chosen in zip(cars, pool.starmap(paint_of, [(upload, paints) for _, upload, _ in cars])):
        squares = {}                                             # filled by keep_first() with the AI's squares
        for (left, top), n in chosen.items():
            part, w, h = square(upload, left, top)
            if any(part):
                CARS.append((len(arts), squares, (left, top)))
                arts.append(d.Art(w, h, part, paints[n], flat=False, more=(False, 8)))
        sheets[crc]['finish'] = functools.partial(sprite_page, upload, paints, chosen, squares, texels)
    for page in range(TILE_PAGES):
        data_at = tiles + page * TILE_BYTES
        upload = data[data_at:data_at + TILE_PAGE]
        crc = zlib.crc32(upload)
        nibbles = [v for b in upload for v in (b & 15, b >> 4)]
        places = {}
        for n in range(64):
            pal = colours_at(data, data_at + TILE_PAGE + 32 * n, 16)
            x, y = 32 * (n % 8), 32 * (n // 8)
            part = cut_out(nibbles, 256, x, y, 32, 32)
            if not any(pal[v] for v in part):
                continue                                         # an empty slot
            a = d.Art(32, 32, bytes(fill_pinholes(part, 32, 32, pal)), pal, flat=False, follow=1, more=(True, 4))
            places[x, y, 32, 32] = len(arts)
            arts.append(a)
        if places and crc not in sheets:
            sheets[crc] = dict(w=64, h=256, data=upload, put={}, index=(0, places))


def menu_table(data):
    """FRONTEND.OVL: a word, the menu pictures one after the other ({0, size} then size bytes of palette numbers), their count,
    16 bytes for each (width, height, then at 8 its palette and at 9 whether it has 256 colours), the count of palettes, the
    palettes of 256 colours. -> [(picture bytes, width, height, palette number, 256 colours)], where the palettes start"""
    at, found = 8, []
    while at + 8 <= len(data):
        zero, size = struct.unpack_from('<II', data, at)
        if zero or not size or at + 8 + size > len(data):
            break
        found.append(data[at + 8:at + 8 + size])
        at += 8 + size
        at += -at % 4
    if not found or struct.unpack_from('<II', data, at) != (len(found), 0):
        raise ValueError('The menu pictures of this disc were not found.')
    table = at + 8
    palettes = table + 16 * len(found) + 4
    if struct.unpack_from('<I', data, palettes - 4)[0] > 64:
        raise ValueError('The menu palettes of this disc were not found.')
    out = []
    for i, upload in enumerate(found):
        w, h, number, wide = (data[table + 16 * i + k] for k in (0, 1, 8, 9))
        out.append((upload, w, h, number, bool(wide)))
    return out, palettes


def menus(data, arts, sheets):
    pictures, palettes = menu_table(data)
    for upload, w, h, number, wide in pictures:
        # A line of four dots is a mark of the program, not a picture.
        if w < 4 or h < 4 or len(upload) != (w * h if wide else w * h // 2):
            continue
        mode, words = (1, w // 2) if wide else (0, w // 4)
        px = upload if wide else bytes(v for b in upload for v in (b & 15, b >> 4))
        pal = colours_at(data, palettes + 512 * number, 256 if wide else 16)
        crc = zlib.crc32(upload)
        sheet = sheets.get(crc)
        if sheet and (sheet['index'] or (mode, pal) in sheet['put']):
            continue                                             # the same picture again, in the same colours
        a = d.Art(w, h, px, pal, more=(False, 8))
        if not sheet:
            sheet = sheets[crc] = dict(w=words, h=h, data=upload, put={}, index=None)
            if len(upload) == ICON_BYTES:
                # The small icons have short palettes of their own: an index picture follows whichever it is.
                a.follow = 1
                sheet['index'] = (mode, {(0, 0, w, h): len(arts)})
                arts.append(a)
                continue
        sheet['put'][mode, pal] = {(0, 0, w, h): len(arts)}
        arts.append(a)


def read(source, only, say):
    disc = Disc(source)
    if not any(name in disc.files for name in BOOT):
        raise ValueError('This is not a Grand Theft Auto 2 disc (Europe, France or USA).')
    only = {n.strip().upper() for n in (only or '').split(',') if n.strip()}
    arts, sheets = [], {}
    CARS.clear()
    with multiprocessing.Pool() as pool:                         # paint_of() is the slow part of reading
        for name in CITIES:
            if only and name[:-4] not in only:
                continue
            district(disc.read(*disc.files[name]), name, arts, sheets, pool)
    if not only or 'MENU' in only:
        menus(disc.read(*disc.files['FRONTEND.OVL']), arts, sheets)
    return arts, sheets


def reading(upload, pal):
    """-> for each texel of a 256 x 240 page, how rough it looks next to its neighbour in this palette, and its lightness"""
    light = [.299 * (v & 31) + .587 * (v >> 5 & 31) + .114 * (v >> 10 & 31) for v in pal]
    lit = [light[v] for v in upload]
    return [abs(a - b) for a, b in zip(lit, lit[1:] + lit[:1])], lit


def paint_of(upload, paints):
    """Which car's palette each BLOCK x BLOCK square of a page was drawn for: the one that shows it with the least noise
    for its contrast. The disc does not say it for every car (many records have no size), and pass 1 mixes colours that
    look alike: in another car's palette it draws ripples."""
    read_in = [reading(upload, p) for p in paints]
    chosen = {}
    for top in range(0, 240, BLOCK):
        for left in range(0, 256, BLOCK):
            around = [y * 256 + x for y in range(max(top - 4, 0), min(top + BLOCK + 4, 240))
                      for x in range(max(left - 4, 0), min(left + BLOCK + 4, 256)) if upload[y * 256 + x]]
            scores = []
            for rough, lit in read_in:
                mean = sum(lit[i] for i in around) / max(len(around), 1)
                spread = sum(abs(lit[i] - mean) for i in around)
                scores.append(sum(rough[i] for i in around) / spread if spread > len(around) else 9.0)
            chosen[left, top] = min(range(len(paints)), key=scores.__getitem__)
    return chosen


def shared(places):
    """the texels of a page that two drawings or more cover"""
    once, twice = set(), set()
    for x, y, w, h in places:
        here = {(c, r) for r in range(y, y + h) for c in range(x, x + w)}
        twice |= once & here
        once |= here
    return sorted(twice)


def keep_local(upload, texels, written):
    """Sprites lie over one another in a page, each with its own palette: where they do, the drawing on top must not give
    a dot an entry that the other one's palette holds for another colour (magenta dots in an icon of the dashboard).
    There, a dot keeps to the entries of the texels around it; else it takes its own texel's."""
    with open(written, 'rb') as f:
        data = f.read()
    w, h = struct.unpack_from('>II', data, 16)
    at, packed = 8, b''
    while at < len(data):
        size, kind = struct.unpack_from('>I4s', data, at)
        if kind == b'IDAT':
            packed += data[at + 8:at + 8 + size]
        at += 12 + size
    raw = bytearray(zlib.decompress(packed))
    line = w * 4 + 1
    rgba = bytearray(b''.join(raw[y * line + 1:(y + 1) * line] for y in range(h)))
    px = bytes(v for b in upload for v in (b & 15, b >> 4))
    across, down = w // SCALE, h // SCALE
    for x, y in texels:
        near = {px[r * across + c] for r in range(max(y - 1, 0), min(y + 2, down)) for c in range(max(x - 1, 0), min(x + 2, across))}
        own = px[y * across + x]
        for j in range(SCALE):
            a = ((y * SCALE + j) * w + x * SCALE) * 4
            for i in range(a, a + SCALE * 4, 4):
                if rgba[i] not in near:
                    rgba[i] = own
    d.png(written, w, h, bytes(rgba))


def square(upload, left, top):
    """the square of a sprite page at that place, with its margin -> (its dots, width, height)"""
    x0, y0, x1, y1 = max(left - MARGIN, 0), max(top - MARGIN, 0), min(left + BLOCK + MARGIN, 256), min(top + BLOCK + MARGIN, 240)
    return b''.join(upload[y * 256 + x0:y * 256 + x1] for y in range(y0, y1)), x1 - x0, y1 - y0


def sprite_page(upload, paints, chosen, squares, texels, written):
    """the last step of a sprite page's index picture"""
    if written.endswith('-index.png'):
        keep_local(upload, texels, written)
        car_page(upload, paints, chosen, squares, written)


def car_page(upload, paints, chosen, squares, written):
    """The 256-colour index picture of a sprite page, written beside the 16-colour one: the cars are drawn with it,
    a damaged car from the same page. written: the 16-colour index picture that dualpass.py has just written."""
    path = written[:-4] + '8.png'
    wide, row = bytearray(256 * SCALE * 240 * SCALE), 256 * SCALE
    for (left, top), n in chosen.items():                        # each square is enlarged with a margin around it
        x0, y0 = max(left - MARGIN, 0), max(top - MARGIN, 0)
        part, w, h = square(upload, left, top)
        rows = squares.get((left, top)) or first_pass(d.Art(w, h, part, paints[n], more=(False, 8)))
        for y in range(top * SCALE, min(top + BLOCK, 240) * SCALE):
            a = y * row + left * SCALE
            wide[a:a + BLOCK * SCALE] = rows[y - y0 * SCALE][(left - x0) * SCALE:(left - x0 + BLOCK) * SCALE]
    rgba = bytearray(b'\0\0\0\xff' * len(wide))
    rgba[::4] = wide
    d.png(path, 256 * SCALE, 240 * SCALE, bytes(rgba))


def game_id(source):
    disc = Disc(source)
    return next((v for k, v in BOOT.items() if k in disc.files), None)


d.plain = plain
TOOL = d.Tool('Grand Theft Auto 2', 'gta2_hdpack.py', VERSION, PACK_DIR, read, __doc__, blend=keep_first,
              only=('--only', 'parts to read, for tests: WIL,STE,BIL,MENU'))
TOOL.ours = r'[0-9a-f]{8}-([0-9a-f]{8}|index|index8)\.png'


def main():
    # Run from a set-up kit it needs no argument.
    here = os.path.dirname(os.path.abspath(__file__))
    kit = os.path.dirname(os.path.dirname(here))
    argv = sys.argv[1:]
    disc = next((a for a in argv if os.path.isfile(a) and a.lower().endswith(('.cue', '.bin', '.img', '.iso'))), None)
    if '-h' not in argv and '--help' not in argv:
        if not disc:
            folder = os.path.join(kit, 'disc')
            cues = sorted(f for f in (os.listdir(folder) if os.path.isdir(folder) else []) if f.lower().endswith('.cue'))
            if len(cues) != 1:
                sys.exit('give the path of your disc image (.cue)')
            disc = os.path.join(folder, cues[0])
            argv.insert(0, disc)
        if '--out' not in argv:
            if not os.path.isdir(os.path.join(kit, 'build-release')):
                sys.exit('no build-release folder here: finish the first start of the kit, or give --out')
            game = game_id(disc)
            if not game:
                sys.exit('This is not a Grand Theft Auto 2 disc (Europe, France or USA).')
            argv += ['--out', os.path.join(kit, 'build-release', 'mods', 'texture-packs', game + '-dualpass')]
    sys.argv[1:] = argv
    d.run(TOOL)


if __name__ == '__main__':
    main()
