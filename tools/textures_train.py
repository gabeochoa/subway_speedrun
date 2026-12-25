# Surfaces for the subway car: fluted stainless, laminate, bucket seats, ads and signs.   python3 tools/textures_train.py OUT_DIR
import sys, numpy as np
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = sys.argv[1] + '/'; R = np.random.default_rng(41)
EN = '/System/Library/Fonts/HelveticaNeue.ttc'
F = lambda s, i=1: ImageFont.truetype(EN, s, index=i)

def noise(h, w, scales, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4')
    for s, a in scales:
        n = r.random((max(2, h // s), max(2, w // s))).astype('f4'); n = np.pad(n, ((0, 1), (0, 1)), 'wrap')
        o += a * np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
    o -= o.min(); return o / o.max()
def blur(a, k):
    a = a.astype('f4')
    for ax in (0, 1):
        for _ in range(3): a = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
    return a
def save(n, c): Image.fromarray((np.clip(c, 0, 1) * 255 + R.uniform(0, .99, c.shape)).clip(0, 255).astype('u1')).save(O + n + '.png', compress_level=1)
def save_im(n, im): save(n, np.asarray(im).astype('f4') / 255)
def normal(n, h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    v = np.stack([-gx, gy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype('u1')).save(O + n + '_n.png', compress_level=1)
def scuffs(c, n, lo, hi, dark=.35, seed=0):   # scratches and shoe marks, worst low down
    H, W = c.shape[:2]; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(n):
        x, y = r.random() * W, (lo + (hi - lo) * r.random() ** 1.6) * H; a = r.normal(0, .5); ln = r.uniform(6, 90)
        d.line((x, y, x + ln * np.cos(a), y + ln * np.sin(a) * .3), fill=int(r.uniform(40, 190)), width=1 if r.random() < .8 else 2)
    return c * (1 - dark * (np.asarray(im.filter(ImageFilter.GaussianBlur(.7))) / 255.)[..., None])

# ---- outside: 2.3 m of car side, from h -0.12 to 2.08, so the fluting, sash rail and stripe line up on every panel and door leaf
S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); z = -.12 + (1 - y / S) * 2.20; n = noise(S, S, [(420, 1), (110, .6), (28, .3)], 1)
st = noise(S, 16, [(4, 1), (2, .7)], 2).repeat(64, 1); st = blur(st, 1)      # brushed along the car
hgt = np.zeros((S, S), 'f4')
for a, b, p, k in ((.045, .80, .040, 1.0), (1.80, 2.08, .034, .55)):          # fluted bands below the windows and up by the roof
    m = (z > a) & (z < b); hgt += m * k * (.5 + .5 * np.sin(6.283 * (z - a) / p)) ** 1.4
hgt += ((z > .80) & (z < .865)) * .55                                          # the sash rail stands proud
base = np.stack([.645, .655, .66], -1)[None, None] * (.79 + .20 * n + .09 * st)[..., None]
c = base * (.83 + .23 * blur(hgt, 1))[..., None]                              # light caught on each flute
c *= (1 - .5 * np.clip(.06 - z, 0, 1) * 4 * (.4 + .6 * n))[..., None]         # road grime along the bottom edge
c *= (1 - .18 * np.clip(n * 1.35 - .55, 0, 1) * (z < 1.7))[..., None]
stripe = (z > 1.705) & (z < 1.79); c = np.where(stripe[..., None], np.array([.035, .14, .38]) * (.85 + .2 * n)[..., None], c)
c = np.where(((z > 1.69) & (z <= 1.705))[..., None], np.array([.78, .80, .80]), c)
for h in (.045, .80, .865, 1.69, 1.80): c *= (1 - .55 * np.exp(-((z - h) / .004) ** 2))[..., None]; hgt -= .8 * np.exp(-((z - h) / .004) ** 2)
for u in (0., .25, .5, .75):                                                  # panel seams, with a rain streak under each
    e = np.minimum(np.abs(x / S - u), 1 - np.abs(x / S - u)) * S; c *= (1 - .5 * np.exp(-(e / 1.4) ** 2))[..., None]; hgt -= .7 * np.exp(-(e / 1.4) ** 2)
    c *= (1 - .16 * np.exp(-(e / 9) ** 2) * np.clip(1.68 - z, 0, 1) * n)[..., None]
im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
for u in (0, 256, 512, 768, 1024):
    for yy in range(30, S, 34): d.ellipse((u - 13, yy - 2, u - 9, yy + 2), fill=(96, 98, 100)); d.ellipse((u + 9, yy - 2, u + 13, yy + 2), fill=(150, 152, 154))
for h in (.83, 1.66):
    yy = (1 - (h + .12) / 2.20) * S
    for xx in range(12, S, 26): d.ellipse((xx - 2, yy - 2, xx + 2, yy + 2), fill=(102, 104, 106))
c = scuffs(np.asarray(im).astype('f4') / 255, 260, .55, 1.0, .22, 3); save('car_steel', c); normal('car_steel', blur(hgt, 1), 1.7)

# ---- inside walls: 2.3 m of warm laminate, h 0 to 2.12
y, x = np.mgrid[0:S, 0:S].astype('f4'); z = (1 - y / S) * 2.12; n = noise(S, S, [(500, 1), (130, .55), (34, .25)], 4); sp = np.random.default_rng(5).random((S, S))
c = np.stack([.795, .765, .695], -1)[None, None] * (.92 + .10 * n)[..., None]; c += ((sp > .986) * .05 - (sp < .012) * .07)[..., None]
c *= (1 - .30 * np.clip(.5 - z, 0, 1) * np.clip(n * 1.4 - .45, 0, 1))[..., None]
hgt = np.ones((S, S), 'f4')
for u in (0., .25, .5, .75):
    e = np.minimum(np.abs(x / S - u), 1 - np.abs(x / S - u)) * S; c *= (1 - .38 * np.exp(-(e / 1.3) ** 2))[..., None]; hgt -= np.exp(-(e / 1.3) ** 2)
for h in (.12, .855, 1.685): c *= (1 - .34 * np.exp(-((z - h) / .0035) ** 2))[..., None]; hgt -= np.exp(-((z - h) / .0035) ** 2)
c = np.where((z < .12)[..., None], np.array([.23, .23, .225]) * (.8 + .3 * n)[..., None], c)   # kick plate
c = scuffs(c, 320, .55, 1.0, .16, 6); save('car_wall', c); normal('car_wall', blur(hgt, 1), 1.2)

# ---- floor: the full 2.82 m width by 2.3 m, dark speckled, worn pale where people stand
H, W = 1024, 1024; y, x = np.mgrid[0:H, 0:W].astype('f4'); n = noise(H, W, [(600, 1), (170, .65), (46, .3)], 7)
c = np.stack([.145, .145, .15], -1)[None, None] * (.75 + .55 * n)[..., None]
c += (np.exp(-((x / W - .5) / .20) ** 2) * .045 + np.exp(-((np.abs(x / W - .5) - .30) / .07) ** 2) * .02)[..., None] * np.array([1, .98, .92])
c *= (1 - .5 * np.exp(-(np.minimum(y, H - y) / 2.0) ** 2))[..., None]
im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
for _ in range(6000):
    a, b = r.random(2); k = r.random(); col = (168, 168, 162) if k < .34 else (105, 108, 114) if k < .72 else (62, 76, 104) if k < .86 else (128, 88, 58) if k < .94 else (58, 58, 62)
    s = r.uniform(.6, 1.8); d.ellipse((a * W - s, b * H - s * .7, a * W + s, b * H + s * .7), fill=tuple(int(v * r.uniform(.55, 1)) for v in col))
for _ in range(240):   # gum, flattened and dark
    a, b = (r.random(), r.random()); s = r.uniform(3, 8); d.ellipse((a * W - s, b * H - s, a * W + s, b * H + s), fill=(24, 23, 22))
c = scuffs(np.asarray(im).astype('f4') / 255, 500, 0, 1.0, -.18, 9); save('car_floor', c)

# ---- one bucket seat each way: orange and yellow, back above cushion. The shading is the moulding.
W, H = 1024, 512; px = np.zeros((H, W, 3), 'f4')
for i, col in enumerate((np.array([.63, .24, .065]), np.array([.74, .46, .11]))):
    for (y0, y1, deep) in ((0, 320, 1.0), (320, 512, .8)):
        h, w = y1 - y0, 512; yy, xx = np.mgrid[0:h, 0:w].astype('f4'); u, v = xx / w, yy / h
        bowl = np.exp(-(((u - .5) / .31) ** 2 + ((v - (.58 if deep == 1 else .45)) / .36) ** 2))
        ribs = .5 + .5 * np.sin(6.283 * u * 9); ribs = ribs * np.exp(-((u - .5) / .26) ** 2) * (1 - v * .25)
        edge = np.clip(np.minimum(u, 1 - u) / .055, 0, 1); lip = np.exp(-(v / .09) ** 2) if deep == 1 else np.exp(-((1 - v) / .12) ** 2)
        n = noise(h, w, [(160, 1), (42, .5), (10, .25)], 10 + i + int(y0)); sp = np.random.default_rng(20 + i + int(y0)).random((h, w))
        e = np.sqrt(((u - .5) / .345) ** 2 + ((v - (.58 if deep == 1 else .45)) / .40) ** 2); rim = np.exp(-((e - 1) / .10) ** 2); low = np.exp(-((e - 1.08) / .09) ** 2) * np.clip(v - .35, 0, 1)
        gr = sum(np.exp(-((u - q) / .007) ** 2) for q in (.32, .41, .5, .59, .68)) * np.exp(-((v - .5) / .42) ** 2)
        k = (.74 + .26 * edge) * (1 - .09 * deep * bowl - .16 * gr + .08 * lip) * (.92 + .12 * n) + (sp > .994) * .06 - (sp < .006) * .05
        sheen = np.exp(-(((u - .30 - v * .25) / .13) ** 2)) * .05 * edge
        px[y0:y1, i * 512:(i + 1) * 512] = col * k[..., None] + sheen[..., None]
px = scuffs(px, 420, 0, 1.0, .18, 11); save('car_seat', px)

# ---- ceiling: full width by 2.3 m, panels, vent slots, speakers, and the channels the lamps sit in
S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); n = noise(S, S, [(460, 1), (120, .5), (30, .2)], 12)
c = np.stack([.85, .84, .80], -1)[None, None] * (.91 + .11 * n)[..., None]
for u in (.06, .5, .94): c *= (1 - .35 * np.exp(-(((x / S - u) * S) / 1.4) ** 2))[..., None]
for v in (0., .5): e = np.minimum(np.abs(y / S - v), 1 - np.abs(y / S - v)) * S; c *= (1 - .35 * np.exp(-(e / 1.4) ** 2))[..., None]
im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
for cx in (228, 796): d.rectangle((cx - 52, 0, cx + 52, S), fill=(168, 166, 158)); d.rectangle((cx - 46, 0, cx + 46, S), fill=(196, 194, 186))
for cy in (128, 640):   # vent grille down the middle
    d.rounded_rectangle((402, cy, 622, cy + 256), 18, fill=(178, 176, 168))
    for yy in range(cy + 16, cy + 248, 13): d.line((418, yy, 606, yy), fill=(112, 112, 108), width=4)
for cy in (512,):
    d.ellipse((462, cy - 50, 562, cy + 50), fill=(172, 170, 162))
    for a in range(0, 360, 24):
        for rr in (14, 26, 38): xx, yy = 512 + rr * np.cos(np.radians(a + rr)), cy + rr * np.sin(np.radians(a + rr)); d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=(80, 80, 78))
save('car_ceiling', scuffs(np.asarray(im).astype('f4') / 255, 90, 0, 1, .08, 13))

# ---- roof and underframe
S = 512; y, x = np.mgrid[0:S, 0:S].astype('f4'); n = noise(S, S, [(300, 1), (80, .6), (22, .3)], 14)
c = np.stack([.43, .43, .42], -1)[None, None] * (.78 + .34 * n)[..., None]
for v in (0., .5): e = np.minimum(np.abs(y / S - v), 1 - np.abs(y / S - v)) * S; c *= (1 - .45 * np.exp(-(e / 1.6) ** 2))[..., None]
for u in (.25, .75): c *= (1 - .35 * np.exp(-(((x / S - u) * S) / 1.6) ** 2))[..., None]
save('car_roof', scuffs(c, 200, 0, 1, .25, 15))
n = noise(S, S, [(260, 1), (70, .7), (18, .4)], 16); c = np.stack([.085, .080, .075], -1)[None, None] * (.6 + .8 * n)[..., None]
c += (np.clip(n * 1.5 - .8, 0, 1) * .03)[..., None] * np.array([1, .6, .4]); save('car_dark', c)

# ---- a door leaf: smooth stainless, brushed upright, scuffed where bags and boots hit it. 0.65 m by 1.98 m, stripe in the same place as the side.
W, H = 512, 1024; y, x = np.mgrid[0:H, 0:W].astype('f4'); z = (1 - y / H) * 1.98; n = noise(H, W, [(400, 1), (100, .55), (26, .25)], 17)
st = noise(16, W, [(4, 1), (2, .7)], 18).repeat(64, 0); c = np.stack([.575, .585, .59], -1)[None, None] * (.82 + .16 * n + .08 * blur(st, 1))[..., None]
c *= (1 - .35 * np.clip(.28 - z, 0, 1) * (1.2 + n))[..., None]; c *= (1 - .14 * np.clip(n * 1.4 - .6, 0, 1))[..., None]
c = np.where(((z > 1.705) & (z < 1.79))[..., None], np.array([.04, .13, .34]) * (.88 + .18 * n)[..., None], c)
c = np.where(((z > 1.69) & (z <= 1.705))[..., None], np.array([.78, .80, .80]), c)
for h in (.06, .86, 1.69, 1.80): c *= (1 - .45 * np.exp(-((z - h) / .004) ** 2))[..., None]
for u in (.015, .985): c *= (1 - .5 * np.exp(-(((x / W - u) * W) / 1.6) ** 2))[..., None]
save('car_door', scuffs(scuffs(c, 240, .35, 1.0, .20, 19), 160, .8, 1.0, .28, 20))

# ---- ad cards. Three rows for the stretches between doors (3.3 m), one for the ends (1.55 m).
CARDS = [('HOT SLICE', 'open until the last train', (188, 42, 34), (250, 198, 70), 0), ('GO UPSTATE', 'two hours from here', (26, 66, 98), (126, 196, 208), 1),
 ('TRAIN POEM', 'the river keeps its own time', (238, 232, 216), (40, 46, 70), 2), ('PLUM', 'fizzy, cold, loud', (118, 38, 116), (255, 192, 216), 3),
 ('QUIET HOURS', 'a play in three stops', (232, 222, 196), (38, 88, 68), 1), ('NEW LEGS', 'shoes for tunnels', (14, 124, 112), (238, 244, 230), 3),
 ('RADIO 9', 'music for corridors', (30, 30, 36), (242, 74, 62), 0), ('SOUP', 'floor three, all night', (202, 60, 30), (255, 228, 172), 3),
 ('SLEEP', 'on the last train', (20, 30, 78), (246, 198, 90), 0), ('LOST?', 'so is everyone', (242, 204, 34), (28, 28, 32), 2),
 ('BREAD', 'before your train', (230, 210, 176), (122, 64, 28), 1), ('DENTIST', 'two stops, no lectures', (222, 238, 240), (24, 110, 140), 2)]
def card(d, x0, y0, w, h, t):
    big, small, bg, fg, k = t; d.rectangle((x0, y0, x0 + w, y0 + h), fill=(240, 238, 232)); d.rectangle((x0 + 7, y0 + 7, x0 + w - 7, y0 + h - 7), fill=bg)
    x1, y1 = x0 + w - 7, y0 + h - 7; light = sum(bg) > 470
    if k == 0: d.ellipse((x1 - h * .78, y0 + 14, x1 - 8, y1 - 14), fill=fg); d.ellipse((x1 - h * .92, y0 + 4, x1 - h * .22, y1 - 34), fill=bg)
    elif k == 1:
        for i in range(6): d.polygon([(x0 + w * .52 + i * w * .085, y1), (x0 + w * .60 + i * w * .085, y0 + h * (.30 + .07 * ((i * 37) % 5))), (x0 + w * .68 + i * w * .085, y1)], fill=tuple(int(v * (.55 + .08 * i)) for v in fg))
    elif k == 3:
        for i in range(5): d.rectangle((x0 + w * .60 + i * w * .078, y1 - h * (.35 + .11 * ((i * 29) % 5)), x0 + w * .665 + i * w * .078, y1), fill=fg if i % 2 else tuple(int(v * .65) for v in fg))
    else:
        for i in range(5): d.rectangle((x0 + w * .58, y0 + 26 + i * (h - 44) / 5, x0 + w * (.94 - .05 * ((i * 13) % 3)), y0 + 32 + i * (h - 44) / 5), fill=tuple(int(v * .55 + 90) for v in fg))
    f = F(int(h * .34) if len(big) < 9 else int(h * .26)); d.text((x0 + 22, y0 + h * .13), big, font=f, fill=(24, 24, 28) if light else fg)
    d.text((x0 + 24, y0 + h * .58), small, font=F(int(h * .135), 0), fill=(50, 50, 54) if light else (240, 240, 236))
    d.rectangle((x0 + 22, y1 - 14, x0 + 90, y1 - 8), fill=fg)
def line_map(d, x0, y0, w, h):
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=(238, 236, 228)); d.rectangle((x0 + 7, y0 + 7, x0 + w - 7, y0 + h - 7), fill=(246, 244, 238))
    d.rectangle((x0 + 7, y0 + 7, x0 + w - 7, y0 + 34), fill=(18, 18, 22)); d.text((x0 + 16, y0 + 10), 'The underground', font=F(19), fill='white')
    cols = [(0, 57, 166), (238, 60, 44), (0, 150, 80), (250, 170, 20)]
    for j, col in enumerate(cols):
        yy = y0 + h * (.34 + .17 * j); pts = [(x0 + 18 + i * (w - 36) / 7, yy + ((i * (j + 2) * 17) % 23) - 11) for i in range(8)]; d.line(pts, fill=col, width=5, joint='curve')
        for p in pts[::2]: d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill='white', outline=(30, 30, 34), width=2)
A = Image.new('RGB', (2048, 768), (52, 53, 55)); d = ImageDraw.Draw(A)
for row in range(4):
    y0 = row * 192; d.rectangle((0, y0, 2048, y0 + 10), fill=(130, 132, 134)); d.rectangle((0, y0 + 182, 2048, y0 + 192), fill=(110, 112, 114))
    items = ([CARDS[(row * 4 + i) % 12] for i in range(4)] if row < 3 else [CARDS[2], CARDS[7]])
    if row == 1: items[1] = None
    w = 2048 / len(items)
    for i, t in enumerate(items):
        if t is None: line_map(d, i * w + 14, y0 + 16, w - 28, 160)
        else: card(d, i * w + 14, y0 + 16, w - 28, 160, t)
    for i in range(len(items) + 1): d.rectangle((i * w - 4, y0, i * w + 4, y0 + 192), fill=(96, 98, 100))
save('car_ads', np.asarray(A).astype('f4') / 255 * .96)

# ---- signs and stickers, one sheet. train.py names the corners of each piece.
MAP = {l['id']: l for l in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../map/underground.json'))['lines']}
def bullet(d, x, y, r, l):
    c, s = l['color'], l['symbol']['ring_shape']
    if s == 'diamond': d.polygon([(x, y - r * 1.2), (x + r * 1.2, y), (x, y + r * 1.2), (x - r * 1.2, y)], fill=c)
    else: d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    if s == 'ring': d.ellipse((x - r * .9, y - r * .9, x + r * .9, y + r * .9), outline='white', width=max(2, int(r * .09)))
    f = F(int(r * 1.5)); b = d.textbbox((0, 0), l['symbol']['text'], font=f); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), l['symbol']['text'], font=f, fill='white')
SHEET = Image.new('RGB', (1024, 2048), (112, 115, 117))   # one row for each train in the plan: F, J express, J
for row, (line, toward, kind, number) in enumerate((('line_f', 'Westmount', 'Local', '8142'), ('line_j_express', 'Hibiya', 'Express', '9307'), ('line_j', 'East Village', 'Local', '9064'))):
    l = MAP[line]
    A = Image.new('RGB', (1024, 512), (112, 115, 117)); d = ImageDraw.Draw(A)
    d.rectangle((0, 0, 640, 140), fill=(8, 8, 11)); bullet(d, 70, 70, 54, l)
    d.text((148, 18), toward.upper(), font=F(min(56, int(56 * 480 / F(56).getlength(toward.upper())))), fill=(255, 176, 44)); d.text((150, 84), kind, font=F(38, 0), fill=(255, 176, 44))
    for yy in range(0, 140, 4): d.line((0, yy, 640, yy), fill=(0, 0, 0), width=1)
    d.text((664, 8), number, font=F(86), fill=(22, 22, 26)); d.text((668, 102), 'CITY TRANSIT', font=F(26), fill=(34, 38, 60))
    d.rectangle((0, 140, 640, 240), fill=(20, 20, 24)); d.text((58, 168), 'Stand clear of the closing doors', font=F(35), fill=(242, 242, 238))
    for xx in (24, 606): d.ellipse((xx - 11, 179, xx + 11, 201), fill=(190, 30, 24))
    d.rectangle((640, 140, 800, 300), fill=(244, 198, 26)); d.rectangle((650, 150, 790, 290), outline=(20, 20, 20), width=4); d.text((664, 166), 'MIND', font=F(36), fill=(18, 18, 18)); d.text((664, 206), 'THE', font=F(36), fill=(18, 18, 18)); d.text((664, 246), 'GAP', font=F(36), fill=(18, 18, 18))
    d.rectangle((800, 140, 1024, 340), fill=(170, 172, 172)); d.rectangle((812, 152, 1012, 328), outline=(90, 92, 94), width=3); d.text((832, 164), 'CREW CALL', font=F(30), fill=(30, 30, 34))
    d.ellipse((872, 214, 952, 294), fill=(178, 26, 20)); d.ellipse((886, 228, 938, 280), fill=(210, 44, 34))
    for yy in range(306, 326, 6): d.line((840, yy, 984, yy), fill=(90, 92, 94), width=3)
    bullet(d, 100, 340, 78, l)
    line_map(d, 200, 240, 440, 272)
    d.rectangle((640, 340, 1024, 512), fill=(240, 238, 230)); d.rectangle((640, 340, 1024, 382), fill=(0, 57, 166)); d.text((662, 348), 'Riding with us', font=F(30), fill='white')
    for i, t in enumerate(('Offer your seat', 'Keep bags off seats', 'No smoking', 'Hold the rail')): d.text((664, 394 + i * 28), '•  ' + t, font=F(22, 0), fill=(34, 34, 38))
    SHEET.paste(A, (0, 512 * row))
save_im('car_sign', SHEET)
print('ok')
