#!/usr/bin/env python3
"""media.py: what the README and the site need, made from a take of tools/run/film.py and from stills of the running game.
  media.py sheet <take folder> [step]            a contact sheet of every step-th picture (default 50): <take>/sheet.jpg
  media.py hero  <take folder> <first> [top]     docs/readme/hero.webp: 6 s from picture <first>, 25 a second, 880x496 (top: 0..1, where the 16:9 cut is)
  media.py still <picture> <name>                docs/screenshots/<name>.jpg, 960 wide
  media.py mp4   <take folder>                   <take>/take.mp4: every picture at 50 a second with the sound (ffmpeg)
Needs a Python with Pillow (python3.13 of Homebrew has it)."""
import os, subprocess, sys
from PIL import Image
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
def ext(take): return 'jpg' if os.path.exists(f'{take}/frames/f0000.jpg') else 'png'
def frame(take, i): return four_three(Image.open(f'{take}/frames/f{i:04d}.{ext(take)}').convert('RGB'))
def four_three(im): return im if im.width * 3 == im.height * 4 else im.resize((1280, 960), Image.LANCZOS)      # the console's picture, shown as 4:3
def count(take): return len([f for f in os.listdir(f'{take}/frames') if f.startswith('f') and f.endswith('.' + ext(take))])
a = sys.argv[1:]
if len(a) >= 2 and a[0] == 'sheet':
    take, step = a[1], int(a[2]) if len(a) > 2 else 50; ids = list(range(0, count(take), step)); cw, ch, cols = 320, 240, 6
    sheet = Image.new('RGB', (cols * cw, (len(ids) + cols - 1) // cols * ch), (160, 0, 0))
    for k, i in enumerate(ids): sheet.paste(frame(take, i).resize((cw - 2, ch - 2)), (k % cols * cw, k // cols * ch))
    sheet.save(f'{take}/sheet.jpg', quality=88); print(f'{take}/sheet.jpg', len(ids), 'of', count(take))
elif len(a) >= 3 and a[0] == 'hero':
    take, first, top = a[1], int(a[2]), float(a[3]) if len(a) > 3 else .5; out = []
    for i in range(first, first + 300, 2):
        im = frame(take, i); h = round(im.width * 496 / 880); y = round((im.height - h) * top)
        out.append(im.crop((0, y, im.width, y + h)).resize((880, 496), Image.LANCZOS))
    os.makedirs(f'{W}/docs/readme', exist_ok=True); p = f'{W}/docs/readme/hero.webp'
    out[0].save(p, save_all=True, append_images=out[1:], duration=40, loop=0, quality=70, method=4); print(p, os.path.getsize(p) // 1024, 'KB')
elif len(a) == 3 and a[0] == 'still':
    im = Image.open(a[1]).convert('RGB'); os.makedirs(f'{W}/docs/screenshots', exist_ok=True); p = f'{W}/docs/screenshots/{a[2]}.jpg'
    im.resize((960, 720), Image.LANCZOS).save(p, quality=86); print(p, os.path.getsize(p) // 1024, 'KB')
elif len(a) == 2 and a[0] == 'mp4':
    take = a[1]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '50', '-i', f'{take}/frames/f%04d.{ext(take)}', '-i', f'{take}/sound.wav',
                    '-vf', 'scale=1280:960:flags=lanczos,setsar=1', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{take}/take.mp4'], check=True)
    print(f'{take}/take.mp4')
else: sys.exit(__doc__)
