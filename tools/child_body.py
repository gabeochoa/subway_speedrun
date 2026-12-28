#!/usr/bin/env python3
"""A ten year old out of an adult body, with a child's proportions rather than a small grown-up: about 1.35 m,
legs short, shoulders narrow, and a head nearly the size it will always be. Every filmed frame goes through the
same remap, so the walk stays a walk. Run from the game folder."""
import shutil, struct
import numpy as np
SRC, OUT = 'resources/people/Male_Adult_11', 'resources/people/Zzz_Child_01'
# (adult height, child height, how wide there)
KEYS = np.array([[-.2, -.14, .80], [0, 0, .80], [.45, .30, .76], [.90, .60, .72], [1.20, .84, .68], [1.45, 1.02, .68], [1.56, 1.10, .84], [1.68, 1.22, .99], [1.85, 1.38, .99], [2.2, 1.72, .99]])
def remap(p):
    p = np.array(p, 'f8'); y = p[..., 1]
    p[..., 1] = np.interp(y, KEYS[:, 0], KEYS[:, 1])
    wide = np.interp(y, KEYS[:, 0], KEYS[:, 2]); p[..., 0] *= wide; p[..., 2] *= np.minimum(wide + .06, .94)
    return p
def moves(data, low, size):
    q = np.frombuffer(data, '<u2').reshape(-1, 4).copy()
    p = remap(np.array(low) + q[:, :3] / 65535 * np.array(size))
    lo, hi = p.min(0), p.max(0); lo -= .001; size = hi - lo + .001
    q[:, :3] = np.round((p - lo) / size * 65535).astype('<u2')
    return q.tobytes(), list(lo), list(size)
b = bytearray(open(SRC + '.person', 'rb').read())
h = struct.unpack_from('<6I', b, 0); g = list(struct.unpack_from('<9f', b, 24)); points, frames = h[1], h[3] + h[4]
at = 60 + h[5] * 12
heads = np.frombuffer(bytes(b[at:at + frames * 12]), '<f4').reshape(-1, 3)
b[at:at + frames * 12] = remap(heads).astype('<f4').tobytes()
at += frames * 12 + points * 8 + h[2] * 2
data, low, size = moves(bytes(b[at:]), g[3:6], g[6:9]); b[at:] = data
g[2] *= .68; g[3:6], g[6:9] = low, size; b[24:60] = struct.pack('<9f', *g)
open(OUT + '.person', 'wb').write(b)
for kind, n in (('sitting', 8), ('playing', 18)):
    b = bytearray(open(f'{SRC}.{kind}', 'rb').read()); box = list(struct.unpack_from('<6f', b, 12))
    heads = np.frombuffer(bytes(b[36:36 + n * 12]), '<f4').reshape(-1, 3); b[36:36 + n * 12] = remap(heads).astype('<f4').tobytes()
    data, low, size = moves(bytes(b[36 + n * 12:]), box[:3], box[3:]); b[36 + n * 12:] = data; b[12:36] = struct.pack('<6f', *low, *size)
    open(f'{OUT}.{kind}', 'wb').write(b)
for kind in ('clothes', 'tex'): shutil.copy(f'{SRC}.{kind}', f'{OUT}.{kind}')
print('child: top of the head about 1.35 m')
