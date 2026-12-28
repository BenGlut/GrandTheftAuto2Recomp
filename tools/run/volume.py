#!/usr/bin/env python3
"""volume.py <settings.toml> <0..100>: set the player's volume in a built game's settings, keeping the rest of the file."""
import re, sys
p, v = sys.argv[1], int(sys.argv[2]); s = open(p).read()
if re.search(r'(?m)^volume\s*=', s): s = re.sub(r'(?m)^volume\s*=.*$', f'volume = {v}', s)
elif '[audio]' in s: s = s.replace('[audio]', f'[audio]\nvolume = {v}')
else: s += f'\n[audio]\nvolume = {v}\n'
open(p, 'w').write(s)
