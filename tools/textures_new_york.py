# Surfaces for the New York area: tiled walls, station names, hanging signs and the wall map.
#   python3 tools/textures_new_york.py TEXTURE_DIR
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
O = os.path.abspath(sys.argv[1]) + '/'; HERE = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(7)
HV = '/System/Library/Fonts/HelveticaNeue.ttc'; TIMES = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
def font(s, bold=True): return ImageFont.truetype(HV, s, index=1 if bold else 0)
def blur(a, r):
    a = a.astype('f4'); k = max(1, int(round(r)))
    for ax in (0, 1):
        for _ in range(3): a = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
    return a
def noise(h, w, scales, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4')
    for s, a in scales:
        n = r.random((max(2, h // s), max(2, w // s))).astype('f4'); n = np.pad(n, ((0, 1), (0, 1)), 'wrap'); o += a * np.asarray(Image.fromarray(n, 'F').resize((w, h), Image.BICUBIC))
    o -= o.min(); return o / o.max()
def save(n, c): Image.fromarray(np.clip(c * 255 + R.normal(0, .6, c.shape), 0, 255).astype('u1')).save(O + n + '.png', compress_level=1)
def normal(n, h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.stack([-gx, gy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype('u1')).save(O + n + '_n.png', compress_level=1)

def wall(name, seed, band=None, grime=1.0, foot=True, bumps=None):
    """4.5 x 3.05 m of 3 by 6 inch white tile, with or without a mosaic band and a dark foot."""
    W, H = 4096, 2776; tw, th = W / 30, H / 40; y, x = np.mgrid[0:H, 0:W].astype('f4'); row = np.floor(y / th); xo = (x + (row % 2) * tw / 2) % W; col = np.floor(xo / tw); u = xo - col * tw; v = y - row * th
    e = np.minimum(np.minimum(u, tw - u), np.minimum(v, th - v)); grout = np.clip((e - 2.2) / 1.6, 0, 1); r = np.random.default_rng(seed); tid = (row * 31 + col).astype(int) % 1300; tone = r.normal(0, 1, 1300)[tid]
    base = np.stack([.82 + .022 * tone, .805 + .022 * tone, .745 + .026 * tone], -1); base[r.random(1300)[tid] < .02] *= .86
    n1 = noise(H, W, [(900, 1), (300, .6), (90, .35), (24, .2)], seed + 1); n2 = noise(H, W, [(40, 1), (12, .7), (5, .4)], seed + 2); up = 1 - y / H
    if band is not None:
        q = 11.0; top = H * .215; inside = (y > top) & (y < H * .335); mx = np.floor(x / q); my = np.floor((y - top) / q); rr = int(H * .12 / q); d = np.abs(((mx + rr // 2) % 28) - 14) + np.abs(my - rr / 2)
        pick = np.where((my < 2) | (my > rr - 3), 3, np.where((my < 4) | (my > rr - 5), 1, np.where(d < 5, 1, np.where(d < 8, 2, np.where(d < 13, 0, 4))))); jit = r.normal(0, .035, (400, 60))[mx.astype(int) % 400, np.clip(my.astype(int), 0, 59)]
        gap = np.minimum(np.minimum(x % q, q - x % q), np.minimum((y - top) % q, q - (y - top) % q)); base = np.where(inside[..., None], np.array(band)[pick] + jit[..., None], base); grout = np.where(inside, np.clip((gap - .7) / 1.2, 0, 1), grout)
    if foot: base = np.where((y > H * .945)[..., None], np.array([.13, .12, .11]) + .02 * tone[..., None], base)
    c = base * grout[..., None] + np.array([.36, .33, .28]) * (.7 + .5 * n2[..., None]) * (1 - grout[..., None])
    drip = blur(np.where(noise(4, W, [(60, 1), (14, .8)], seed + 5)[:1] > .68, 1., 0.).repeat(H, 0) * np.clip((up - .2) * 1.6, 0, 1), 6) * .5
    dirt = np.clip(n1 * 1.25 - .42, 0, 1) * .42 + drip * .38 * n1
    if foot: dirt = dirt + np.clip(.16 - up, 0, 1) * 2.6 * (.5 + .7 * n2) + np.clip(up - .93, 0, 1) * 3 * n1
    save(name, c * (1 - np.clip(dirt * grime, 0, .75)[..., None] * np.array([.62, .72, .92])))
    if bumps: normal(bumps, blur(grout, 1.1) + tone * .012 * grout, 1.6)

wall('wall_flatiron', 11, [[.10, .17, .34], [.62, .42, .12], [.80, .76, .62], [.07, .10, .20], [.16, .30, .30]], .8, bumps='wall_band')
wall('wall_slope', 23, [[.36, .08, .10], [.74, .70, .56], [.14, .26, .16], [.10, .16, .11], [.20, .34, .22]], .8)
wall('wall_tile', 31, None, .55, False, 'wall_tile')
wall('wall_old', 43, None, 1.5, False)

# Station names in mosaic, one above the other.
def names(rows):
    S = Image.new('RGB', (1496, 429 * len(rows)))
    for i, (t, back, line, word) in enumerate(rows):
        T = Image.new('RGB', (1500, 430), back); d = ImageDraw.Draw(T); d.rectangle((14, 14, 1486, 416), outline=line, width=22); d.rectangle((48, 48, 1452, 382), outline=word, width=9); s = 250
        while (f := ImageFont.truetype(TIMES, s)).getlength(t) > 1300: s -= 6
        b = d.textbbox((0, 0), t, font=f); d.text((750 - (b[0] + b[2]) / 2, 215 - (b[1] + b[3]) / 2), t, font=f, fill=word); a = np.asarray(T.resize((136, 39), Image.BOX).resize((1496, 429), Image.NEAREST)).astype('f4') / 255
        a = a * np.random.default_rng(3).normal(1, .07, (39, 136)).repeat(11, 0).repeat(11, 1)[..., None]; yy, xx = np.mgrid[0:429, 0:1496]; g = np.clip((np.minimum(np.minimum(xx % 11, 11 - xx % 11), np.minimum(yy % 11, 11 - yy % 11)) - .7) / 1.2, 0, 1)[..., None]; S.paste(Image.fromarray((np.clip(a * g + .28 * (1 - g), 0, 1) * 255).astype('u1')), (0, 429 * i))
    S.resize((1024, 512 * len(rows) // 2 * 2 // 2), Image.LANCZOS).save(O + 'names.png')
names([('FLATIRON', (18, 28, 58), (150, 104, 34), (214, 204, 172)), ('PARK SLOPE', (74, 20, 24), (30, 56, 36), (222, 214, 184))])

# Hanging signs: two columns of ten boards.  Every line keeps its letter, its ring shape and its color from the map.
MAP = json.load(open(HERE + '/../map/underground.json')); LINE = {l['id']: l for l in MAP['lines']}
def bullet(d, x, y, r, line):
    l = LINE[line]; c = l['color']; s = l['symbol']['ring_shape']
    if s == 'diamond': d.polygon([(x, y - r * 1.22), (x + r * 1.22, y), (x, y + r * 1.22), (x - r * 1.22, y)], fill=c)
    elif s == 'square': d.rounded_rectangle((x - r, y - r, x + r, y + r), r * .16, fill=c)
    else: d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    if s == 'ring': d.ellipse((x - r * .90, y - r * .90, x + r * .90, y + r * .90), outline='white', width=max(2, int(r * .09)))
    f = font(int(r * 1.45)); b = d.textbbox((0, 0), l['symbol']['text'], font=f); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), l['symbol']['text'], font=f, fill='white')
def arrow(d, x, y, r, way):
    import math
    a = {'up': 0, 'right': 90, 'down': 180, 'left': 270, 'up right': 45, 'up left': -45}[way] * math.pi / 180; c, s = math.cos(a), math.sin(a); t = lambda px, py: (x + (px * c - py * s) * r, y + (px * s + py * c) * r)
    d.line([t(0, 1), t(0, -.8)], fill='white', width=int(r * .26)); d.line([t(-.72, -.18), t(0, -.92), t(.72, -.18)], fill='white', width=int(r * .26), joint='curve')
BOARDS = [  # lines, words, second language, arrow, side the arrow is on
    (['line_j', 'line_j_express'], 'Transfer', 'Transbordo', 'up', 'left'),                         # 0  Flatiron platform, both ways out
    ([], 'Exit', 'Salida', 'up', 'left'),                                                            # 1
    (['line_j', 'line_j_express'], 'Park Slope', 'Transbordo', 'up right', 'right'),                 # 2  hall, from the platform
    ([], 'Exit  23 St', 'Salida', 'left', 'left'),                                                   # 3
    (['line_j', 'line_j_express'], 'Transfer', 'Transbordo', 'up', 'right'),                         # 4  into the passage
    (['line_j', 'line_j_express'], 'Straight ahead', 'Siga adelante', 'up', 'right'),                # 5  in the passage
    (['line_j', 'line_j_express'], 'Platform', 'Andén', 'down', 'right'),                            # 6  top of the stairs
    (['line_j_express'], 'Express to Hibiya', 'Expreso', 'left', 'left'),                            # 7  Park Slope platform
    (['line_j'], 'to East Village', 'Local', 'right', 'right'),                                      # 8
    (['line_f'], 'Transfer', 'Transbordo', 'up', 'left'),                                            # 9  the way back
    (['line_f'], 'Flatiron', 'Transbordo', 'up', 'right'),                                           # 10
    (['line_f'], 'Platform', 'Andén', 'down', 'left'),                                               # 11
    (['line_f'], 'to Westmount', 'Local', 'left', 'left'),                                           # 12 Flatiron platform
    ([], 'Exit  Park Slope', 'Salida', 'right', 'right'),                                            # 13
    ([], 'No exit', 'Sin salida', None, 'left'),                                                     # 14
    ([], 'Enter here', 'Entrada', 'down', 'left'),                                                   # 15
    (['line_f'], 'to Westmount', 'Local', 'right', 'right'),                                         # 16 the same signs from the other side
    (['line_f'], 'Flatiron', 'Transbordo', 'up right', 'right'),                                     # 17
    (['line_j_express'], 'Express to Hibiya', 'Expreso', 'right', 'right'),                          # 18
    (['line_j'], 'to East Village', 'Local', 'left', 'left'),                                        # 19
]
def board(lines, words, second, way, side):
    W, H = 1024, 192; im = Image.new('RGB', (W, H), (15, 15, 16)); d = ImageDraw.Draw(im); d.rectangle((0, 12, W, 15), fill=(232, 232, 228)); y = 104; x = 26; end = W - 26
    if way and side == 'left': arrow(d, x + 48, y, 46, way); x += 130
    if way and side == 'right': arrow(d, end - 48, y, 46, way); end -= 130
    for l in lines: bullet(d, x + 56, y, 50, l); x += 132
    x += 6 if lines else 0; s = 92
    while font(s).getlength(words) > end - x: s -= 2
    f = font(s); d.text((x, y - 4), words, font=f, fill=(242, 242, 238), anchor='lm' if not second else 'ls') if not second else d.text((x, 118), words, font=f, fill=(242, 242, 238), anchor='ls')
    if second: d.text((x + 2, 168), second, font=font(38, False), fill=(206, 206, 202), anchor='ls')
    return im
S = Image.new('RGB', (2048, 2048), (15, 15, 16))
for i, b in enumerate(BOARDS): S.paste(board(*b), (1024 * (i % 2), 192 * (i // 2)))
a = np.asarray(S).astype('f4') / 255; q = noise(2048, 2048, [(300, 1), (60, .6)], 5); Image.fromarray((np.clip(a * (.88 + .12 * q[..., None]) + .012 * q[..., None], 0, 1) * 255).astype('u1')).save(O + 'sign_new_york.png', compress_level=1)

# The map on the wall. It does not say where you are.
m = Image.open(HERE + '/../map/map.png').convert('RGB').crop((230, 230, 1290, 1290)); s = Image.new('RGB', (1024, 1024), (250, 249, 246)); m.thumbnail((980, 980), Image.LANCZOS); s.paste(m, ((1024 - m.size[0]) // 2, (1024 - m.size[1]) // 2)); s.save(O + 'map.png')

# The lit arrow on a ticket gate, and the sky at the top of the street stairs.
g = Image.new('RGB', (128, 128), (4, 10, 6)); ImageDraw.Draw(g).polygon([(64, 18), (104, 62), (78, 62), (78, 110), (50, 110), (50, 62), (24, 62)], fill=(60, 235, 110)); g.save(O + 'go.png')
y = np.linspace(0, 1, 128)[:, None]; Image.fromarray((np.stack([.05 + .10 * y, .07 + .12 * y, .12 + .16 * y], -1).repeat(128, 1) * 255).astype('u1')).save(O + 'night.png')
