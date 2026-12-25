# Surfaces for the big hall: tile, stone floor, slat ceiling, signs, lit ads.   python3 tools/textures_hall.py OUT_DIR
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O = sys.argv[1] + '/'; R = np.random.default_rng(12)
EN = '/System/Library/Fonts/HelveticaNeue.ttc'; JP = [p for p in __import__('glob').glob('/System/Library/Fonts/*W6.ttc')][0]
F = lambda s, p=EN, i=1: ImageFont.truetype(p, s, index=i if p == EN else 0)

def noise(h, w, scales, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4')
    for s, a in scales:
        n = r.random((max(2, h // s), max(2, w // s))).astype('f4'); n = np.pad(n, ((0, 1), (0, 1)), 'wrap')
        o += a * np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
    o -= o.min(); return o / o.max()
def blur(a, k):
    for ax in (0, 1):
        for _ in range(3): a = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
    return a
def save(n, c): Image.fromarray((np.clip(c, 0, 1) * 255 + R.uniform(0, .99, c.shape)).clip(0, 255).astype('u1')).save(O + n + '.png', compress_level=1)
def normal(n, h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    v = np.stack([-gx, gy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype('u1')).save(O + n + '_n.png', compress_level=1)
def tiles(W, H, tw, th, gap, seed, wobble):
    y, x = np.mgrid[0:H, 0:W].astype('f4'); u, v = x % tw, y % th; e = np.minimum(np.minimum(u, tw - u), np.minimum(v, th - v)); g = np.clip((e - gap) / 1.5, 0, 1)
    r = np.random.default_rng(seed); n = int(np.ceil(H / th)) * 997 + 997; t = r.normal(0, 1, n)[((y // th) * 131 + x // tw).astype(int) % n]
    return g, t * wobble, x, y

# floor: 7.5 m square of speckled stone, 0.625 m slabs, worn dull along the walking lines
S = 2048; g, t, x, y = tiles(S, S, S / 12, S / 12, 1.3, 1, .018); sp = R.random((S, S)); n = noise(S, S, [(700, 1), (180, .6), (50, .3)], 2)
c = np.stack([.505 + t, .495 + t, .47 + t], -1) + ((sp > .93) * .10 - (sp < .10) * .13)[..., None] * np.array([1, .98, .93]); c *= (.80 + .26 * n)[..., None]; c = c * g[..., None] + .20 * (1 - g[..., None])
sc = Image.new('L', (S, S), 0); d = ImageDraw.Draw(sc)
for _ in range(900): a, b = R.random(2) * S; q = R.uniform(-1, 1, 2) * 46; d.line((a, b, a + q[0], b + q[1]), fill=int(R.uniform(30, 110)), width=1)
for _ in range(170): a, b = R.random(2) * S; q = R.uniform(2, 6); d.ellipse((a - q, b - q, a + q, b + q), fill=int(R.uniform(120, 220)))
c *= 1 - .42 * (np.asarray(sc.filter(ImageFilter.GaussianBlur(.8))) / 255.)[..., None]; save('hall_floor', c); normal('hall_floor', g + n * .5, 1.3)
# wall: 7.5 x 3.75 m of glazed 15 cm tile with a black skirting
W, H = 2048, 1024; g, t, x, y = tiles(W, H, W / 50, H / 25, 1.1, 4, .02); n = noise(H, W, [(500, 1), (120, .6), (30, .3)], 5); z = 1 - y / H
c = np.stack([.86 + t, .865 + t, .85 + t], -1) * (.90 + .12 * n)[..., None]; c = c * g[..., None] + .42 * (1 - g[..., None]); c *= (1 - np.clip(.10 - z, 0, 1) * 3 * n)[..., None]; c = np.where((z < .042)[..., None], .055, c)
save('hall_wall', c); normal('hall_wall', g, 1.5)
# column cladding: 0.95 m wide, 3.75 m tall enamel panels
W, H = 512, 2048; y, x = np.mgrid[0:H, 0:W].astype('f4'); seam = np.minimum(np.abs(x - W / 2), np.minimum(y % (H / 4), H / 4 - y % (H / 4))); s = np.clip((seam - 1.2) / 1.5, 0, 1); n = noise(H, W, [(300, 1), (60, .5), (14, .2)], 6)
c = np.stack([.84 * np.ones_like(n), .845 * np.ones_like(n), .835 * np.ones_like(n)], -1) * (.90 + .12 * n)[..., None] * (.35 + .65 * s)[..., None]; c *= (1 - np.clip(y / H - .90, 0, 1) * 3.5 * n)[..., None]; save('hall_column', c); normal('hall_column', s + n * .1, 1.6)
# ceiling: metal slats
S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); p = x % (S / 25); s = np.clip((np.minimum(p, S / 25 - p) - 2.0) / 1.5, 0, 1); e = np.clip((np.minimum(y % (S / 2), S / 2 - y % (S / 2)) - 1) / 1.2, 0, 1); n = noise(S, S, [(300, 1), (80, .5)], 8)
c = np.stack([.70 * np.ones_like(n), .70 * np.ones_like(n), .68 * np.ones_like(n)], -1) * (.88 + .14 * n)[..., None] * (.12 + .88 * s * e)[..., None]; save('hall_ceiling', c); normal('hall_ceiling', s, 2.2)
save('plain', np.ones((64, 64, 3)) * .92)
c = noise(256, 256, [(40, 1), (9, .5)], 9); st = noise(256, 4, [(3, 1)], 10).repeat(64, 1); save('brushed', np.stack([.56 + .06 * st + .04 * c] * 3, -1))
# ---- signs: sixteen boards, 1024 x 208 each
L = [('G', (255, 149, 0), 'Garnet Line', 'Old Harbour', '石榴線'), ('H', (238, 72, 138), 'Harbor Line', 'Lantern Hill', '港線'), ('J', (0, 158, 219), 'Juniper Line', 'Northgate', '杜松線'), ('K', (126, 62, 214), 'Kiln Line', 'Saltworks', '窯線'), ('E', (0, 158, 84), 'Elm Line', 'Paper Street', '楡線'), ('M', (0, 121, 112), 'Moss Line', 'Deep Wells', '苔線'), ('F', (244, 98, 22), 'Ferry Line', 'Castle Quay', '渡線'), ('C', (32, 92, 220), 'Cinder Line', 'Foundry', '灰線'), ('A', (226, 26, 48), 'Ascot Line', 'Queens Arch', '朝線'), ('L', (164, 74, 16), 'Lantern Line', 'Wick Lane', '灯線')]
A = Image.new('RGB', (1024, 208 * 16), (12, 12, 14)); d = ImageDraw.Draw(A)
def arrow(d, x, y, k, col):
    P = {'r': [(-52, -11), (14, -11), (-14, -40), (12, -40), (52, 0), (12, 40), (-14, 40), (14, 11), (-52, 11)]}['r']; Q = {'r': lambda a, b: (a, b), 'l': lambda a, b: (-a, b), 'u': lambda a, b: (b, -a), 'd': lambda a, b: (b, a)}[k]; d.polygon([(x + Q(a, b)[0], y + Q(a, b)[1]) for a, b in P], fill=col)
for i in range(16):
    y0 = 208 * i; w = i in (4, 9)
    if w:
        d.rectangle((0, y0, 1024, y0 + 208), fill=(250, 208, 20)); arrow(d, 100, y0 + 104, 'l' if i == 4 else 'r', (16, 16, 16)); d.text((200, y0 + 26), '出口', font=F(74, JP), fill=(16, 16, 16)); d.text((372, y0 + 24), 'Exit', font=F(82), fill=(16, 16, 16)); d.text((200, y0 + 124), ('A1 to A24' if i == 4 else 'B7 to B31') + '   Street, taxis', font=F(46), fill=(40, 40, 40)); continue
    ch, col, name, last, jp = L[(i * 7) % 10 if i < 10 else (i * 3 + 1) % 10]; k = 'rludrrludrlurdlr'[i]; left = k == 'l'; ax = 88 if left else 936; ox = 150 if left else 0
    arrow(d, ax, y0 + 104, k, (244, 244, 240)); cx = ox + 108; d.ellipse((cx - 78, y0 + 26, cx + 78, y0 + 182), fill=col); d.ellipse((cx - 53, y0 + 51, cx + 53, y0 + 157), fill=(250, 250, 250)); f = F(84); b = d.textbbox((0, 0), ch, font=f); d.text((cx - (b[0] + b[2]) / 2, y0 + 104 - (b[1] + b[3]) / 2), ch, font=f, fill=(16, 16, 18))
    d.text((ox + 212, y0 + 22), name, font=F(76), fill=(246, 246, 242)); f = F(44, JP); d.text((ox + 212, y0 + 116), jp, font=f, fill=(246, 246, 242)); d.text((ox + 212 + d.textlength(jp, font=f) + 22, y0 + 118), 'for ' + last, font=F(44, EN, 0), fill=(190, 192, 196)); d.rectangle((0, y0 + 200, 1024, y0 + 208), fill=col)
save('signs', np.asarray(A).astype('f4') / 255)
# ---- lit ads: eight pictures, 512 x 384 each, in two rows
A = Image.new('RGB', (2048, 768)); T = [('SLEEP', 'on the last train', (18, 28, 74), (244, 196, 88)), ('SOUP', 'floor three, all night', (206, 58, 30), (255, 226, 170)), ('NEW LEGS', 'shoes for tunnels', (12, 128, 116), (238, 244, 230)), ('LOST?', 'so is everyone', (244, 206, 32), (28, 28, 30)), ('PLUM', 'fizzy, cold, loud', (124, 40, 120), (255, 190, 214)), ('UPSTAIRS', 'they have weather', (120, 182, 224), (255, 255, 255)), ('RADIO 9', 'music for corridors', (30, 30, 34), (240, 70, 60)), ('BREAD', 'before your train', (232, 212, 178), (120, 62, 26))]
for i, (a, b, bg, fg) in enumerate(T):
    im = Image.new('RGB', (512, 384), bg); d = ImageDraw.Draw(im); r = np.random.default_rng(i); k = i % 4
    if k == 0: d.ellipse((270, 120, 560, 410), fill=fg); d.ellipse((220, 90, 480, 350), fill=bg)
    elif k == 1: [d.pieslice((250 + j * 26, 130 + j * 22, 540 - j * 26, 420 - j * 22), 0, 360, fill=tuple(int(v * (1 - .14 * j)) for v in fg)) for j in range(4)]
    elif k == 2: [d.polygon([(200 + j * 60, 384), (260 + j * 60, 384), (330 + j * 60, 150), (270 + j * 60, 150)], fill=fg if j % 2 else tuple(int(v * .75) for v in fg)) for j in range(5)]
    else: [d.rectangle((300 + (j % 3) * 66, 150 + (j // 3) * 66, 354 + (j % 3) * 66, 204 + (j // 3) * 66), fill=fg if (j * 5) % 3 else tuple(int(v * .6 + 60) for v in fg)) for j in range(9)]
    f = F(92 if len(a) < 7 else 70); d.text((26, 20), a, font=f, fill=fg if sum(bg) < 480 else (24, 24, 26)); d.text((28, 122), b, font=F(27, EN, 0), fill=(255, 255, 255) if sum(bg) < 480 else (40, 40, 40)); A.paste(im, ((i % 4) * 512, (i // 4) * 384))
save('ads', np.asarray(A).astype('f4') / 255)
print('ok')
