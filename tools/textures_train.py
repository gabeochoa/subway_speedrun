# Surfaces for the subway cars: brushed stainless, white and cream walls, benches, bucket seats, ads and the three fronts.
#   python3 tools/textures_train.py OUT_DIR [names]
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = sys.argv[1] + '/'; ONLY = set(sys.argv[2:]); R = np.random.default_rng(41); EN = '/System/Library/Fonts/HelveticaNeue.ttc'
F = lambda s, i=1: ImageFont.truetype(EN, int(s), index=i)
want = lambda *n: not ONLY or ONLY & set(n)
def noise(h, w, scales, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4')
    for s, a in scales:
        n = r.random((max(2, h // s), max(2, w // s))).astype('f4'); n = np.pad(n, ((0, 1), (0, 1)), 'wrap'); o += a * np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
    o -= o.min(); return o / o.max()
def blur(a, k):
    a = a.astype('f4')
    for ax in (0, 1):
        for _ in range(3): a = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
    return a
def save(n, c): Image.fromarray((np.clip(c, 0, 1) * 255 + R.uniform(0, .99, c.shape)).clip(0, 255).astype('u1')).save(O + n + '.png', compress_level=1); print(n, flush=True)
def normal(n, h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.stack([-gx, gy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype('u1')).save(O + n + '_n.png', compress_level=1)
def scuffs(c, n, lo, hi, dark=.35, seed=0):
    H, W = c.shape[:2]; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(n): x, y = r.random() * W, (lo + (hi - lo) * r.random() ** 1.6) * H; a = r.normal(0, .5); ln = r.uniform(6, 90); d.line((x, y, x + ln * np.cos(a), y + ln * np.sin(a) * .3), fill=int(r.uniform(40, 190)), width=1 if r.random() < .8 else 2)
    return c * (1 - dark * (np.asarray(im.filter(ImageFilter.GaussianBlur(.7))) / 255.)[..., None])
line = lambda a, at, w: np.exp(-((a - at) / w) ** 2)

# ---- the outside, 2.3 m of car side from h -0.12 to 2.08.  Stainless reflects the platform in soft upright bands
S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); z = -.12 + (1 - y / S) * 2.20
def steel(name, seed, ribs):
    n = noise(S, S, [(420, 1), (110, .6), (28, .3)], seed); st = blur(noise(S, 16, [(3, 1), (2, .7)], seed + 1).repeat(64, 1), 1); band = noise(4, S, [(230, 1), (96, .7), (40, .3)], seed + 2)[:1].repeat(S, 0); h = np.zeros((S, S), 'f4')
    c = np.stack([.70, .672, .625], -1)[None, None] * (.70 + .16 * n + .06 * st + .24 * band)[..., None]
    for a in ribs: h += line(z, a, .012); c *= (1 + .20 * line(z, a + .008, .008) - .32 * line(z, a - .014, .008))[..., None]
    for a in (.02, 1.92): c *= (1 - .30 * line(z, a, .004))[..., None]; h -= .6 * line(z, a, .004)
    c *= (1 - .42 * np.clip(.16 - z, 0, 1) * 3.2 * (.4 + .6 * n))[..., None]
    for u in (0., .5): e = np.minimum(np.abs(x / S - u), 1 - np.abs(x / S - u)) * S; c *= (1 - .34 * np.exp(-(e / 1.3) ** 2))[..., None]; h -= .6 * np.exp(-(e / 1.3) ** 2)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); yy = (1 - (2.00 + .12) / 2.20) * S
    for xx in range(10, S, 30): d.ellipse((xx - 2, yy - 2, xx + 2, yy + 2), fill=(118, 112, 104)); d.point((xx - 1, yy - 1), (214, 208, 198))
    save(name, scuffs(np.asarray(im).astype('f4') / 255, 220, .5, 1.0, .16, seed)); normal(name, blur(h, 1), 1.5)
if want('car_steel'): steel('car_steel', 1, (.36,))
if want('car_steel_r68'): steel('car_steel_r68', 21, (.30, .39, .48, .57, .80))
if want('car_steel_r62'): steel('car_steel_r62', 31, ())  # plain stainless, no ribs and no stripe
if want('car_steel_r211'):
    steel('car_steel_r211', 71, ())
    im = Image.open(O + 'car_steel_r211.png'); d = ImageDraw.Draw(im); Y = lambda h: (1 - (h + .12) / 2.20) * S
    d.rectangle((0, Y(2.08), S, Y(1.90)), fill=(8, 38, 96)); d.rectangle((0, Y(1.90), S, Y(1.865)), fill=(196, 154, 62)); im.save(O + 'car_steel_r211.png', compress_level=1)  # the blue stripe with its gold edge

# ---- inside walls, 2.3 m wide, h 0 to 2.12: white in the newer cars, cream in the R68
def lining(name, base, seed, kick):
    y, x = np.mgrid[0:S, 0:S].astype('f4'); z = (1 - y / S) * 2.12; n = noise(S, S, [(500, 1), (130, .55), (34, .25)], seed); c = np.stack(base, -1)[None, None] * (.93 + .09 * n)[..., None]; h = np.ones((S, S), 'f4')
    c *= (1 - .24 * np.clip(.5 - z, 0, 1) * np.clip(n * 1.4 - .45, 0, 1))[..., None]
    for u in (0., .5): e = np.minimum(np.abs(x / S - u), 1 - np.abs(x / S - u)) * S; c *= (1 - .34 * np.exp(-(e / 1.3) ** 2))[..., None]; h -= np.exp(-(e / 1.3) ** 2)
    for a in (.12, .78): c *= (1 - .3 * line(z, a, .0035))[..., None]; h -= line(z, a, .0035)
    c = np.where((z < .12)[..., None], np.array(kick) * (.8 + .3 * n)[..., None], c); save(name, scuffs(c, 260, .55, 1.0, .13, seed)); return h
if want('car_wall'): normal('car_wall', blur(lining('car_wall', [.755, .715, .625], 4, (.20, .20, .195)), 1), 1.2)
if want('car_white'): lining('car_white', [.80, .80, .785], 34, (.22, .22, .22))
if want('car_wall_r62'):  # warm cream, with the brown band the older cars carry at hand height
    normal('car_wall_r62', blur(lining('car_wall_r62', [.78, .71, .58], 44, (.16, .14, .12)), 1), 1.2)
    im = Image.open(O + 'car_wall_r62.png'); d = ImageDraw.Draw(im); d.rectangle((0, (1 - .86 / 2.12) * S, S, (1 - .78 / 2.12) * S), fill=(96, 66, 42)); im.save(O + 'car_wall_r62.png', compress_level=1)

# ---- floor: black with a fine pale speckle, polished down the middle
if want('car_floor'):
    H = W = 1024; y, x = np.mgrid[0:H, 0:W].astype('f4'); n = noise(H, W, [(600, 1), (170, .65), (46, .3)], 7); c = np.stack([.040, .040, .043], -1)[None, None] * (.75 + .5 * n)[..., None] + (np.exp(-((x / W - .5) / .22) ** 2) * .010)[..., None]
    c *= (1 - .4 * np.exp(-(np.minimum(y, H - y) / 2.0) ** 2))[..., None]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
    for _ in range(5200): a, b = r.random(2); s = r.uniform(.5, 1.4); k = r.random(); col = (138, 138, 134) if k < .5 else (92, 96, 104) if k < .85 else (70, 78, 98); d.ellipse((a * W - s, b * H - s * .7, a * W + s, b * H + s * .7), fill=tuple(int(v * r.uniform(.22, .55)) for v in col))
    for _ in range(120): a, b = r.random(2); s = r.uniform(3, 7); d.ellipse((a * W - s, b * H - s, a * W + s, b * H + s), fill=(14, 14, 14))
    save('car_floor', scuffs(np.asarray(im).astype('f4') / 255, 420, 0, 1.0, -.20, 9))

# ---- seats.  Both pictures hold two seats side by side, back above cushion
def seats(name, cols, dish, ribs, seam, seed):
    W, H = 1024, 512; px = np.zeros((H, W, 3), 'f4')
    for i, col in enumerate(cols):
        for y0, y1, back in ((0, 320, True), (320, 512, False)):
            h, w = y1 - y0, 512; yy, xx = np.mgrid[0:h, 0:w].astype('f4'); u, v = xx / w, yy / h; bowl = np.exp(-(((u - .5) / .33) ** 2 + ((v - (.58 if back else .45)) / .40) ** 2)); edge = np.clip(np.minimum(u, 1 - u) / .05, 0, 1); n = noise(h, w, [(160, 1), (42, .5), (10, .25)], seed + i + y0); sp = np.random.default_rng(seed + 20 + i + y0).random((h, w))
            gr = sum(np.exp(-((u - q) / .007) ** 2) for q in (.32, .41, .5, .59, .68)) * np.exp(-((v - .5) / .42) ** 2) * ribs; lip = np.exp(-(v / .09) ** 2) if back else np.exp(-((1 - v) / .12) ** 2)
            k = (1 - seam + seam * edge) * (1 - dish * bowl - .16 * gr + .08 * lip) * (.93 + .11 * n); px[y0:y1, i * 512:(i + 1) * 512] = np.array(col) * k[..., None] + (np.exp(-(((u - .30 - v * .25) / .13) ** 2)) * .05 * edge)[..., None] + ((sp > .99) * .04)[..., None]
    save(name, scuffs(px, 320, 0, 1.0, .15, seed))
if want('car_seat'): seats('car_seat', ((.76, .27, .045), (.86, .56, .13)), .09, 1, .26, 10)
if want('car_bench'): seats('car_bench', ((.285, .30, .395), (.285, .30, .395)), .05, 0, .16, 60)
if want('car_seat_r62'): seats('car_seat_r62', ((.84, .17, .05), (.96, .56, .17)), .10, 0, .20, 62)  # glossy red and orange buckets, in blocks
if want('car_bench_r211'): seats('car_bench_r211', ((.05, .10, .34), (.96, .78, .08)), .04, 0, .12, 72)  # navy, and yellow where the seats fold up
if want('car_floor_r211'):
    H = W = 1024; n = noise(H, W, [(500, 1), (120, .6)], 73); c = np.stack([.035, .05, .13], -1)[None, None] * (.75 + .5 * n)[..., None]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); r = np.random.default_rng(74)
    for _ in range(7000): a, b = r.random(2); d.ellipse((a * W, b * H, a * W + 2, b * H + 2), fill=(150, 165, 200) if r.random() < .6 else (210, 180, 90))
    save('car_floor_r211', np.asarray(im).astype('f4') / 255)
if want('car_screen_r211'):  # a digital ad screen, our own words
    A = Image.new('RGB', (1024, 384), (10, 18, 46)); d = ImageDraw.Draw(A)
    for i, (big, small, bg, fg) in enumerate((('GO', 'the next train is yours', (8, 38, 96), (250, 205, 70)), ('SOUP', 'all night, corner of Fulton', (150, 42, 20), (255, 230, 190)))):
        x = i * 512; d.rectangle((x + 8, 8, x + 504, 376), fill=bg); d.ellipse((x + 330, 40, x + 500, 300), fill=fg); d.text((x + 36, 70), big, font=F(120), fill=fg); d.text((x + 40, 240), small, font=F(34, 0), fill=(240, 240, 240))
    save('car_screen_r211', np.asarray(A).astype('f4') / 255)
if want('car_doorlight'): Image.new('RGB', (64, 64), (40, 230, 130)).save(O + 'car_doorlight.png')
if want('car_bench_r179'): seats('car_bench_r179', ((.13, .22, .52), (.13, .22, .52)), .05, 0, .14, 79)
if want('car_find'):  # the FIND screen: what is coming, in blue and white
    A = Image.new('RGB', (1024, 384), (12, 14, 20)); d = ImageDraw.Draw(A); d.rectangle((10, 10, 1014, 374), fill=(232, 236, 242)); d.rectangle((10, 10, 1014, 92), fill=(8, 38, 96)); d.text((36, 28), 'Next stops', font=F(52), fill='white')
    for i, t in enumerate(('This stop', 'Next stop', 'Further stops', 'Last stop')): y = 126 + i * 62; d.ellipse((42, y, 74, y + 32), fill=(30, 160, 70) if i else (220, 170, 30)); d.text((100, y - 4), t, font=F(42, 0), fill=(20, 24, 34))
    save('car_find', np.asarray(A).astype('f4') / 255)

# ---- ceiling, ribbed lengthways
if want('car_ceiling'):
    y, x = np.mgrid[0:S, 0:S].astype('f4'); n = noise(S, S, [(460, 1), (120, .5), (30, .2)], 12); c = np.stack([.70, .695, .67], -1)[None, None] * (.92 + .10 * n)[..., None]; c *= (1 - .13 * (np.sin(x / S * 2 * math.pi * 40) > .55) * (np.abs(x / S - .5) < .30))[..., None]
    for u in (.12, .5, .88): c *= (1 - .32 * np.exp(-(((x / S - u) * S) / 1.4) ** 2))[..., None]
    for v in (0., .5): e = np.minimum(np.abs(y / S - v), 1 - np.abs(y / S - v)) * S; c *= (1 - .32 * np.exp(-(e / 1.4) ** 2))[..., None]
    save('car_ceiling', scuffs(c, 60, 0, 1, .06, 13))

# ---- roof, underneath, and a door leaf
if want('car_roof'):
    q = 512; y, x = np.mgrid[0:q, 0:q].astype('f4'); n = noise(q, q, [(300, 1), (80, .6), (22, .3)], 14); c = np.stack([.40, .395, .38], -1)[None, None] * (.74 + .36 * n)[..., None]
    for v in np.arange(0, 1, .125): e = np.minimum(np.abs(x / q - v), 1 - np.abs(x / q - v)) * q; c *= (1 - .30 * np.exp(-(e / 1.6) ** 2))[..., None]
    save('car_roof', scuffs(c, 200, 0, 1, .25, 15)); n = noise(q, q, [(260, 1), (70, .7), (18, .4)], 16); save('car_dark', np.stack([.060, .058, .056], -1)[None, None] * (.6 + .8 * n)[..., None])
if want('car_door'):   # 0.65 m by 1.98 m
    W, H = 512, 1024; y, x = np.mgrid[0:H, 0:W].astype('f4'); z = (1 - y / H) * 1.98; n = noise(H, W, [(400, 1), (100, .55), (26, .25)], 17); st = noise(16, W, [(4, 1), (2, .7)], 18).repeat(64, 0); c = np.stack([.665, .645, .61], -1)[None, None] * (.80 + .16 * n + .08 * blur(st, 1))[..., None]; c *= (1 - .30 * np.clip(.28 - z, 0, 1) * (1.2 + n))[..., None]
    for h in (.06,): c *= (1 - .4 * line(z, h, .004))[..., None]
    save('car_door', scuffs(scuffs(c, 200, .35, 1.0, .16, 19), 140, .8, 1.0, .24, 20))

# ---- ad cards, made up
CARDS = [('HOT SLICE', 'open until the last train', (188, 42, 34), (250, 198, 70), 0), ('GO UPSTATE', 'two hours from here', (26, 66, 98), (126, 196, 208), 1), ('TRAIN POEM', 'the river keeps its own time', (238, 232, 216), (40, 46, 70), 2), ('PLUM', 'fizzy, cold, loud', (118, 38, 116), (255, 192, 216), 3),
 ('QUIET HOURS', 'a play in three stops', (232, 222, 196), (38, 88, 68), 1), ('NEW LEGS', 'shoes for tunnels', (14, 124, 112), (238, 244, 230), 3), ('RADIO 9', 'music for corridors', (30, 30, 36), (242, 74, 62), 0), ('SOUP', 'corner of 14th, all night', (202, 60, 30), (255, 228, 172), 3),
 ('SLEEP', 'on the last train', (20, 30, 78), (246, 198, 90), 0), ('LOST?', 'so is everyone', (242, 204, 34), (28, 28, 32), 2), ('BREAD', 'before your train', (230, 210, 176), (122, 64, 28), 1), ('DENTIST', 'two stops, no lectures', (222, 238, 240), (24, 110, 140), 2)]
def card(d, x0, y0, w, h, t):
    big, small, bg, fg, k = t; x1, y1 = x0 + w, y0 + h; light = sum(bg) > 470; d.rectangle((x0, y0, x1, y1), fill=bg)
    if k == 0: d.ellipse((x1 - h * .82, y0 + 10, x1 - 8, y1 - 10), fill=fg); d.ellipse((x1 - h * .96, y0 + 2, x1 - h * .26, y1 - 32), fill=bg)
    elif k == 1:
        for i in range(6): d.polygon([(x0 + w * .52 + i * w * .085, y1), (x0 + w * .60 + i * w * .085, y0 + h * (.30 + .07 * ((i * 37) % 5))), (x0 + w * .68 + i * w * .085, y1)], fill=tuple(int(v * (.55 + .08 * i)) for v in fg))
    elif k == 3:
        for i in range(5): d.rectangle((x0 + w * .60 + i * w * .078, y1 - h * (.35 + .11 * ((i * 29) % 5)), x0 + w * .665 + i * w * .078, y1), fill=fg if i % 2 else tuple(int(v * .65) for v in fg))
    else:
        for i in range(5): d.rectangle((x0 + w * .58, y0 + 26 + i * (h - 44) / 5, x0 + w * (.94 - .05 * ((i * 13) % 3)), y0 + 32 + i * (h - 44) / 5), fill=tuple(int(v * .55 + 90) for v in fg))
    d.text((x0 + 22, y0 + h * .13), big, font=F(h * .34 if len(big) < 9 else h * .26), fill=(24, 24, 28) if light else fg); d.text((x0 + 24, y0 + h * .58), small, font=F(h * .135, 0), fill=(50, 50, 54) if light else (240, 240, 236))
if want('car_ads'):
    A = Image.new('RGB', (2048, 768), (40, 41, 43)); d = ImageDraw.Draw(A)
    for row in range(4):
        for i in range(4): card(d, i * 512 + 5, row * 192 + 5, 502, 182, CARDS[(row * 4 + i) % 12])
    save('car_ads', np.asarray(A).astype('f4') / 255 * .95)

# ---- window frames, with the glass left out.  Metal, screws, and a black rubber seal against the glass
def frame(name, wide, tall, edge=.052, corner=.20):
    k = 1024 / (wide + 2 * edge) if wide > tall else 512 / (wide + 2 * edge); W, H = int(round((wide + 2 * edge) * k)) // 4 * 4, int(round((tall + 2 * edge) * k)) // 4 * 4; y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Y = np.abs(x + .5 - W / 2) / k, np.abs(y + .5 - H / 2) / k
    def far(w, h, r): a, b = X - (w / 2 - r), Y - (h / 2 - r); return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r   # metres outside a rounded box
    out, seal = far(wide + 2 * edge, tall + 2 * edge, corner + edge), far(wide, tall, corner); t = np.clip(seal / edge, 0, 1); up = (H / 2 - y) / k; n = noise(H, W, [(220, 1), (60, .6), (14, .3)], 81 + int(wide * 100)); lit = np.where(np.abs(up) > tall / 2 - corner, np.sign(up), up / (tall / 2)) * (t - .5) * 2
    c = np.stack([.74, .715, .67], -1)[None, None] * (.80 + .15 * n + .10 * lit)[..., None]; c = c * (1 - .45 * np.exp(-((out + .003) / .003) ** 2) - .30 * np.exp(-((seal - .012) / .003) ** 2))[..., None]; c = np.where((seal < .010)[..., None], np.array([.030, .030, .032]) * (1 + .6 * np.exp(-((seal + .002) / .003) ** 2))[..., None], c); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); mid = edge * .58; hw, hh = wide / 2 + mid, tall / 2 + mid; r = corner + mid; run = [(a, s * hh) for s in (-1, 1) for a in np.arange(-(hw - r), hw - r + .01, max(.12, (hw - r) / 3))] + [(s * hw, b) for s in (-1, 1) for b in np.arange(-(hh - r), hh - r + .01, max(.12, (hh - r) / 2))] + [(s * (hw - r + r * .707), v * (hh - r + r * .707)) for s in (-1, 1) for v in (-1, 1)]
    for a, b in run: px, py, q = W / 2 + a * k, H / 2 + b * k, .0058 * k; d.ellipse((px - q, py - q, px + q, py + q), fill=(96, 92, 86)); d.ellipse((px - q * .7, py - q * .8, px + q * .5, py + q * .4), fill=(206, 200, 188)); d.line((px - q * .5, py + q * .2, px + q * .5, py - q * .3), fill=(80, 76, 70), width=max(1, int(q * .3)))
    a = np.clip(.5 - out * k, 0, 1) * np.clip(.5 + (seal + .016) * k, 0, 1); Image.fromarray(np.dstack([np.asarray(im), (a * 255).astype('u1')])).save(O + name + '.png', compress_level=1); print(name, W, H, flush=True)
if want('frames'): frame('frame_wide', 1.72, .86, corner=.17); frame('frame_end', .58, .86, corner=.16); frame('frame_door', .42, .80, .045, .15)
if want('frames'):   # the round sticker
    A = Image.new('RGBA', (800, 800), (0, 0, 0, 0)); d = ImageDraw.Draw(A); d.ellipse((6, 6, 794, 794), fill=(222, 219, 210, 255)); d.ellipse((248, 92, 552, 396), fill=(34, 62, 128, 255)); d.text((400, 246), 'NYC', font=F(138), fill=(240, 240, 236, 255), anchor='mm'); [d.text((400, 484 + 118 * i), t, font=F(106), fill=(34, 62, 128, 255), anchor='mm') for i, t in enumerate(('New York City', 'Subway'))]; A.resize((512, 512), Image.LANCZOS).save(O + 'frame_disc.png')

# ---- coil springs, from one car to the next
if want('small'):
    y, x = np.mgrid[0:64, 0:64].astype('f4'); q = (x / 64 + y / 4) % 1; Image.fromarray((np.clip(np.stack([.62, .56, .49], -1)[None, None] * (.25 + .9 * np.sin(q * math.pi) ** 1.4)[..., None], 0, 1) * 255).astype('u1')).save(O + 'spring.png')

# ---- the yellow loops on the poles, and the lamps on the ends
if want('small'):
    for n, c in (('loop', (206, 168, 22)), ('headlight', (255, 244, 220)), ('taillight', (255, 30, 24))): Image.new('RGB', (64, 64), c).save(O + n + '.png')

# ---- the fronts, x -1.5 to 1.5 and h -0.55 to 2.75, lights off.  The lamps and the letter are added in the game
def front(kind):
    W, H = 768, 844; X = lambda v: (v + 1.5) / 3 * W; Y = lambda v: (2.75 - v) / 3.3 * H; n = noise(H, W, [(300, 1), (90, .5), (24, .25)], 71); c = np.stack([.66, .635, .59], -1)[None, None] * (.74 + .26 * n)[..., None]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
    box = lambda x0, x1, h0, h1, col, r=0: d.rounded_rectangle((X(x0), Y(h1), X(x1), Y(h0)), r / 3 * W, fill=col)
    def glass(x0, x1, h0, h1, rim=(150, 146, 138), r=.09): box(x0 - .04, x1 + .04, h0 - .04, h1 + .04, rim, r + .03); box(x0, x1, h0, h1, (16, 19, 22), r); d.polygon([(X(x0 + .05), Y(h1 - .04)), (X(x0 + .20), Y(h1 - .04)), (X(x0 + .12), Y(h0 + .06)), (X(x0 + .03), Y(h0 + .06))], fill=(30, 35, 40))
    if kind == 'r160':
        for s in (-1, 1): box(min(s * .42, s * 1.5), max(s * .42, s * 1.5), .62, 2.75, (17, 17, 19), .05); glass(min(s * .52, s * 1.26), max(s * .52, s * 1.26), 1.02, 1.84, (34, 34, 36)); box(min(s * .60, s * 1.32), max(s * .60, s * 1.32), .66, .90, (10, 10, 11), .06)
        box(-.42, .42, 2.02, 2.75, (17, 17, 19))
    elif kind == 'r142':
        box(-1.5, 1.5, .92, 2.75, (24, 25, 29))
        for s in (-1, 1): glass(min(s * .56, s * 1.24), max(s * .56, s * 1.24), 1.06, 1.94, (142, 142, 138)); box(min(s * .54, s * 1.34), max(s * .54, s * 1.34), .28, .90, (126, 18, 24), .05); box(min(s * .72, s * 1.14), max(s * .72, s * 1.14), .38, .80, (18, 16, 18), .06)
    elif kind == 'r179':
        box(-1.5, 1.5, .55, 2.75, (16, 17, 20))  # the black mask, silver below it
        for s in (-1, 1):
            glass(min(s * .50, s * 1.30), max(s * .50, s * 1.30), .96, 1.98, (40, 40, 44), .12)
            for x, col in ((.82, (30, 30, 32)), (1.12, (90, 16, 14))): d.ellipse((X(s * x - .11), Y(.76), X(s * x + .11), Y(.54)), fill=col, outline=(150, 150, 148), width=4)
            d.line((X(s * .60), Y(1.96), X(s * 1.0), Y(1.12)), fill=(10, 10, 12), width=5)
    elif kind == 'r62':
        # a flat stainless face: a cab window each side of the middle door, the right one carrying the bullet,
        # paired headlights low down, marker lamps, and the black anti-climber
        glass(-1.22, -.56, 1.08, 1.92, (112, 110, 104)); box(.50, 1.28, 1.02, 1.98, (14, 14, 15), .05)
        for s in (-1, 1):
            box(min(s * .66, s * 1.24), max(s * .66, s * 1.24), .30, .62, (34, 33, 32), .04)
            for x in (.80, 1.08): d.ellipse((X(s * x - .085), Y(.54), X(s * x + .085), Y(.37)), fill=(18, 18, 18), outline=(150, 146, 138), width=4)
            d.ellipse((X(s * 1.30 - .055), Y(.94), X(s * 1.30 + .055), Y(.83)), fill=(90, 14, 14), outline=(40, 38, 36), width=3)
            box(min(s * 1.28, s * 1.36), max(s * 1.28, s * 1.36), .35, 1.45, (58, 56, 52), .02)  # grab iron
        for q in (.10, .16, .22): d.line((X(-1.5), Y(q), X(1.5), Y(q)), fill=(28, 27, 26), width=5)
    elif kind == 'r211':
        box(-1.5, 1.5, -.02, 2.75, (7, 30, 82))  # the whole face is blue
        for s in (-1, 1):
            glass(min(s * .50, s * 1.34), max(s * .50, s * 1.34), .92, 2.02, (5, 12, 34), .14)  # picture windows
            d.polygon([(X(s * 1.5), Y(.62)), (X(s * .72), Y(-.02)), (X(s * 1.5), Y(-.02))], fill=(176, 178, 180))  # silver below
            for i in range(6): x, h = s * (1.24 - i * .085), .34 + i * .075; d.ellipse((X(x - .035), Y(h + .035), X(x + .035), Y(h - .035)), fill=(235, 244, 255))
            d.line((X(s * .62), Y(2.0), X(s * 1.05), Y(1.15)), fill=(12, 12, 14), width=5)  # wiper
        box(-.34, .34, 2.18, 2.42, (4, 6, 16), .03)
    else:
        for s in (-1, 1): glass(min(s * .50, s * 1.28), max(s * .50, s * 1.28), 1.04, 1.92, (120, 118, 112)); box(min(s * .72, s * 1.16), max(s * .72, s * 1.16), .62, .86, (60, 58, 56), .06)
        for q in (.34, .42, .50): d.line((X(-1.5), Y(q), X(1.5), Y(q)), fill=(122, 117, 108), width=3)
    box(-.40, .40, -.02, 2.0, (10, 36, 92) if kind == 'r211' else (150, 144, 134), .03); d.rounded_rectangle((X(-.40), Y(2.0), X(.40), Y(-.02)), 6, outline=(62, 60, 57), width=4); glass(-.24, .24, 1.05, 1.74, (118, 114, 106)); d.line((X(.31), Y(.95), X(.31), Y(1.25)), fill=(40, 40, 40), width=6)
    for a in range(3): d.arc((X(-.44), Y(1.0 - .2 * a), X(.44), Y(.60 - .2 * a)), 10, 170, fill=(38, 38, 38), width=4)   # the chains across the door
    d.rectangle((0, Y(-.06), W, H), fill=(20, 20, 20)); d.rectangle((0, Y(-.02), W, Y(-.10)), fill=(96, 92, 86)); save('front_' + kind, np.asarray(im).astype('f4') / 255 * (.9 + .12 * n[..., None]))
for k in ('r160', 'r68', 'r142', 'r62', 'r211', 'r179'):
    if want('front_' + k): front(k)
