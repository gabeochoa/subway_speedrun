# Surfaces for 14 St-Union Sq: tiles, friezes, painted steel, signs, and what the trains say on their sides.
#   python3 tools/textures_union_sq.py TEXTURE_DIR PLAN_DIR      after union_sq.py has written the plan and boards.json there
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
O = os.path.abspath(sys.argv[1]) + '/'; WHERE = sys.argv[2]; ONLY = set(sys.argv[3:]); HERE = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(7)
HV = '/System/Library/Fonts/HelveticaNeue.ttc'; TIMES = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
font = lambda s, i=1: ImageFont.truetype(HV, int(s), index=i)
want = lambda *n: not ONLY or ONLY & set(n)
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
def save(n, c): Image.fromarray(np.clip(c * 255 + R.normal(0, .6, c.shape), 0, 255).astype('u1')).save(O + n + '.png', compress_level=1); print(n, flush=True)
def normal(n, h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.stack([-gx, gy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype('u1')).save(O + n + '_n.png', compress_level=1)
rgb = lambda *c: np.array(c, 'f4')
GREEN, DEEP, TAN, BUFF, BLUE, BRICK, CREAM = rgb(.10, .27, .19), rgb(.05, .15, .11), rgb(.62, .50, .32), rgb(.74, .66, .46), rgb(.13, .22, .40), rgb(.46, .16, .10), rgb(.80, .77, .67)

# ---- walls, 4.5 m by 3.05 m.  Heights are metres off the floor
W, H, ACROSS, TALL = 4096, 2776, 4.5, 3.05
def tiles(tw, th, seed, half=False, line=.0016, tone=.018):
    """Glazed tiles tw by th metres.  Returns the color and how high the glaze stands."""
    y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Z = x / W * ACROSS, TALL - y / H * TALL; row = np.floor(Z / th); xo = (X + (row % 2) * tw / 2 * half) % ACROSS; col = np.floor(xo / tw + 1e-4); e = np.minimum(np.minimum(xo - col * tw, tw - xo + col * tw), np.minimum(Z - row * th, th - Z + row * th))
    glaze = np.clip((e - line) / .0016, 0, 1); r = np.random.default_rng(seed); tid = (row * 47 + col).astype(int) % 2003; t = r.normal(0, 1, 2003)[tid]; c = np.stack([.80 + tone * t, .795 + tone * t, .755 + tone * 1.1 * t], -1); c[r.random(2003)[tid] < .012] *= .84; return X, Z, c, glaze, t
def age(c, glaze, X, Z, seed, grime, foot=.0):
    n1 = noise(H, W, [(900, 1), (300, .6), (90, .35), (24, .2)], seed + 1); n2 = noise(H, W, [(40, 1), (12, .7), (5, .4)], seed + 2); c = c * glaze[..., None] + rgb(.40, .38, .33) * (.7 + .5 * n2[..., None]) * (1 - glaze[..., None])
    run = blur(np.where(noise(4, W, [(70, 1), (16, .8)], seed + 5)[:1] > .70, 1., 0.).repeat(H, 0) * np.clip((TALL - .5 - Z) * .9, 0, 1) * np.clip((Z - .2) * .8, 0, 1), 6)
    dirt = np.clip(n1 * 1.25 - .45, 0, 1) * .36 + run * .30 * n1 + np.clip(.45 - Z, 0, 1) * .55 * (.4 + .7 * n2) + np.clip(Z - 2.75, 0, 1) * 1.4 * n1; return c * (1 - np.clip(dirt * grime, 0, .8)[..., None] * rgb(.60, .70, .88))
def mosaic(c, glaze, X, Z, lo, q, art):
    """Lays little tiles q metres wide from height lo up.  art is rows of letters, top first, repeated sideways."""
    PAL = {'g': GREEN, 'd': DEEP, 't': TAN, 'b': BUFF, 'u': BLUE, 'r': BRICK, 'w': CREAM}; rows, cols = len(art), len(art[0]); my = np.floor((lo + rows * q - Z) / q).astype(int); mx = np.floor(X / q + 1e-4).astype(int); inside = (my >= 0) & (my < rows); A = np.array([[PAL[k] for k in l] for l in art], 'f4')
    pick = A[np.clip(my, 0, rows - 1), mx % cols] * (1 + np.random.default_rng(5).normal(0, .09, (997,))[(mx * 131 + my * 17) % 997])[..., None]; fx, fz = X / q % 1 * q, (Z - lo) / q % 1 * q; e = np.minimum(np.minimum(fx, q - fx), np.minimum(fz, q - fz)); c[inside] = pick[inside]; glaze[inside] = np.clip((e - .0009) / .0012, 0, 1)[inside]
def warning(c, glaze, X, Z, lo=.05, hi=.25):
    """The red and white stripes that mean there is no room to stand here."""
    m = (Z > lo) & (Z < hi); s = np.floor(((X - (Z - lo) * 1.0) / .1875) * 1.) % 2 == 0; c[m] = np.where(s[..., None], rgb(.56, .09, .07), rgb(.78, .76, .71))[m]; glaze[m] = 1; low = Z <= lo; c[low] = rgb(.05, .048, .045); glaze[low] = 1
def picture(c, glaze, X, Z, x0, z0, wide, tall, paint, q=.022):
    """A mosaic picture: paint draws it, then it is cut into tiles."""
    n, m = int(wide / q), int(tall / q); im = Image.new('RGB', (n * 8, m * 8)); paint(ImageDraw.Draw(im), n * 8, m * 8); a = np.asarray(im.resize((n, m), Image.BOX)).astype('f4') / 255; a = a * np.random.default_rng(9).normal(1, .09, (m, n, 1)); u, v = (X - x0) / wide, 1 - (Z - z0) / tall; i = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); c[i] = a[np.clip((v[i] * m).astype(int), 0, m - 1), np.clip((u[i] * n).astype(int), 0, n - 1)]
    fx, fz = u * n % 1 * q, v * m % 1 * q; e = np.minimum(np.minimum(fx, q - fx), np.minimum(fz, q - fz)); glaze[i] = np.clip((e - .0009) / .0012, 0, 1)[i]
I8 = lambda c: tuple(int(v * 255) for v in c)
def panel_edges(c, X, Z, top, sides=True):
    p = X % 1.5; m = (Z > .25) & (Z < top) & (((p < .115) | (p > 1.385)) if sides else False); m |= (Z > top - .05) & (Z < top); c[m] = GREEN * (1 + .5 * (c[m][:, :1] - .8))
FRIEZE_L = ['dddddddddddddddd', 'gggggggggggggggg', 'gttggggggggggttg', 'gtbtgguuuuggtbtg', 'gttgguubbuuggttg', 'ggggguubbuuggggg', 'gttgguubbuuggttg', 'gtbtgguuuuggtbtg', 'gttggggggggggttg', 'gggggggggggggggg', 'dddddddddddddddd']
FRIEZE_B = ['dddddddddddddddddd', 'gggggggggggggggggg', 'grrrggtttttttggrrr', 'grbrggtgggggtggrbr', 'grrrggtgbbbgtggrrr', 'ggggggtgbubgtggggg', 'grrrggtgbbbgtggrrr', 'grbrggtgggggtggrbr', 'grrrggtttttttggrrr', 'gggggggggggggggggg', 'dddddddddddddddddd']
def hexagon(d, w, h):
    d.rectangle((0, 0, w, h), fill=I8(GREEN)); c = (w / 2, h / 2)
    for r, col in ((.50, DEEP), (.45, BUFF), (.39, BLUE)): d.polygon([(c[0] + r * w * math.cos(math.radians(a)), c[1] + r * h * 1.1 * math.sin(math.radians(a))) for a in range(0, 360, 60)], fill=I8(col))
    f = ImageFont.truetype(TIMES, int(h * .62)); d.text((c[0], c[1]), 'U', font=f, fill=I8(CREAM), anchor='mm')
def bowery(d, w, h):
    """Broadway and the Bowery Road, 1828: a fork in a country road, a few houses, trees and a wide sky."""
    d.rectangle((0, 0, w, h), fill=I8(BRICK)); b = w * .06; d.rectangle((b, b, w - b, h - b), fill=(150, 176, 178)); d.rectangle((b, h * .55, w - b, h - b), fill=(104, 118, 62)); d.polygon([(w * .30, h - b), (w * .72, h - b), (w * .56, h * .55), (w * .50, h * .55)], fill=(196, 172, 122)); d.polygon([(w * .52, h * .72), (w - b, h * .60), (w - b, h * .66), (w * .54, h * .80)], fill=(196, 172, 122))
    for x, s, k in ((.16, .20, (178, 74, 52)), (.36, .14, (214, 196, 158)), (.72, .16, (186, 92, 60))): d.rectangle((w * x, h * (.55 - s * .7), w * (x + s), h * .57), fill=k); d.polygon([(w * (x - .02), h * (.55 - s * .7)), (w * (x + s / 2), h * (.55 - s * 1.35)), (w * (x + s + .02), h * (.55 - s * .7))], fill=(72, 52, 46))
    for x in (.10, .60, .90): d.ellipse((w * (x - .07), h * .30, w * (x + .07), h * .54), fill=(48, 84, 50)); d.rectangle((w * (x - .01), h * .50, w * (x + .01), h * .60), fill=(70, 50, 36))
    d.ellipse((w * .74, h * .12, w * .84, h * .22), fill=(236, 210, 140))

if want('wall_l'):
    X, Z, c, g, t = tiles(.10, .10, 11); panel_edges(c, X, Z, 2.24); mosaic(c, g, X, Z, 2.24, .03125, FRIEZE_L); picture(c, g, X, Z, 2.25 - .20, 2.24, .40, .344, hexagon); warning(c, g, X, Z); normal('wall_l', blur(g, 1.1) + t * .012 * g, 1.6); save('wall_l', age(c, g, X, Z, 11, .75))
if want('wall_bway'):
    X, Z, c, g, t = tiles(.10, .10, 23); panel_edges(c, X, Z, 2.24); mosaic(c, g, X, Z, 2.24, .03125, FRIEZE_B); picture(c, g, X, Z, 2.25 - .24, 2.16, .48, .48, bowery); warning(c, g, X, Z); save('wall_bway', age(c, g, X, Z, 23, .75))
if want('wall_lex'):
    X, Z, c, g, t = tiles(.09, .28, 31, tone=.012); c += rgb(-.02, .0, .02); m = (Z > 2.24) & (Z < 2.52); c[m] = BLUE * (1 + .8 * (c[m][:, :1] - .8)); warning(c, g, X, Z); normal('wall_lex', blur(g, 1.1) + t * .010 * g, 1.6); save('wall_lex', age(c, g, X, Z, 31, 1.0))
if want('wall_plain'):
    X, Z, c, g, t = tiles(.10, .10, 43); band = ['dddddddddddddd', 'gggggggggggggg', 'gtttttgddddddg', 'gtbbbtgddddddg', 'gtbbbtgddddddg', 'gtttttgddddddg', 'gggggggggggggg', 'dddddddddddddd']; mosaic(c, g, X, Z, 2.30, .032142857, band); f = Z < .20; c[f] = rgb(.21, .20, .19) * (1 + .6 * (c[f][:, :1] - .8)); normal('wall_plain', blur(g, 1.1) + t * .012 * g, 1.6); save('wall_plain', age(c, g, X, Z, 43, .85))
if want('wall_mezz'):
    X, Z, c, g, t = tiles(.10, .10, 57); art = ['dddddddddddddddddddd', 'gggggggggggggggggggg', 'guuuuuggtttggrrrrrgg', 'gubbbuggtbtggrbbbrgg', 'gubwbuggtbtggrbwbrgg', 'gubbbuggtbtggrbbbrgg', 'guuuuuggtttggrrrrrgg', 'gggggggggggggggggggg', 'dddddddddddddddddddd']; mosaic(c, g, X, Z, 2.06, .0375, art)
    def fourteen(d, w, h): d.rectangle((0, 0, w, h), fill=I8(DEEP)); d.rectangle((w * .05, h * .08, w * .95, h * .92), fill=I8(GREEN)); d.text((w / 2, h / 2), '14', font=ImageFont.truetype(TIMES, int(h * .86)), fill=I8(CREAM), anchor='mm')
    picture(c, g, X, Z, 2.0, 2.0375, .5, .36, fourteen, .0125); f = Z < .15; c[f] = rgb(.20, .19, .18) * (1 + .6 * (c[f][:, :1] - .8)); save('wall_mezz', age(c, g, X, Z, 57, .6))
if want('wall_old'):
    X, Z, c, g, t = tiles(.15, .0755, 61, True, tone=.03); c *= rgb(.97, .95, .88); mosaic(c, g, X, Z, 2.10, .025, ['uuuuuuuuuu', 'ubbbbbbbbu', 'ububbbbubu', 'ubbuuuubbu', 'ubbuwwubbu', 'ubbuuuubbu', 'ububbbbubu', 'ubbbbbbbbu', 'uuuuuuuuuu'])
    m = Z > 2.62; k = Z[m] - 2.62; c[m] = rgb(.72, .52, .16)[None] * (.72 + .5 * np.abs(np.sin(k * 26)))[:, None] * (1 + .035 * np.sign(np.sin(X[m] * 2 * math.pi / .15)))[:, None]; f = Z < .22; c[f] = rgb(.30, .15, .10) * (1 + .8 * (c[f][:, :1] - .75)); normal('wall_old', blur(g, 1.1) + t * .014 * g, 1.6); save('wall_old', age(c, g, X, Z, 61, 1.5))

# ---- floors, 4.5 m each way, in foot-square tiles
def floor(name, base, seed, vary, odd=None):
    S = 3072; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S / 15; u, v = x % q, y % q; tid = (np.floor(y / q) * 15 + np.floor(x / q)).astype(int); r = np.random.default_rng(seed); t = r.normal(0, 1, 225); e = np.minimum(np.minimum(u, q - u), np.minimum(v, q - v)); g = np.clip((e - 1.6) / 1.6, 0, 1); c = base * (1 + vary * t[tid])[..., None]
    if odd is not None: pale = np.zeros(225, bool); pale.reshape(15, 15)[4:6, 8:12] = True; c = np.where(pale[tid][..., None], odd * (1 + .05 * t[tid])[..., None], c)
    n1 = noise(S, S, [(760, 1), (260, .7), (90, .4)], seed + 1); n2 = noise(S, S, [(34, 1), (12, .8), (5, .5)], seed + 2); sp = r.random((S, S)).astype('f4'); c = c + ((sp > .965) * .035 - (sp < .035) * .04)[..., None]; c = c * (.76 + .30 * n1 + .10 * n2)[..., None]; c = c * g[..., None] + rgb(.10, .095, .09) * (.7 + .6 * n2)[..., None] * (1 - g[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(330): a, b = r.random(2) * S; s = r.uniform(5, 13); d.ellipse((a - s, b - s * r.uniform(.6, 1), a + s, b + s * r.uniform(.6, 1)), fill=(16, 15, 14, int(r.uniform(110, 210))))
    normal(name, blur(g, 1.2) * .9 + n2 * .25 + t[tid] * .05, 1.1); save(name, np.asarray(im).astype('f4') / 255)
if want('floor_tile'): floor('floor_tile', rgb(.36, .355, .35), 71, .05, rgb(.52, .50, .44))
if want('floor_mezz'): floor('floor_mezz', rgb(.44, .42, .385), 83, .045)

# ---- ceilings, 3 m each way: painted over many times, with old leaks
if want('ceiling_us'):
    S = 2048; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(700, 1), (240, .6), (80, .3)], 91); n2 = noise(S, S, [(40, 1), (13, .8), (5, .5)], 92); c = rgb(.70, .685, .64)[None, None] * (.86 + .14 * n1 + .05 * n2)[..., None]; leak = np.clip(noise(S, S, [(520, 1), (130, .5), (36, .3)], 93) * 1.7 - 1.12, 0, 1); c = c * (1 - leak[..., None] * rgb(.30, .40, .55)); edge = np.exp(-((leak - .10) / .05) ** 2) * .16; c = c * (1 - edge[..., None] * rgb(.5, .8, 1.)); chip = np.clip(noise(S, S, [(60, 1), (16, .8)], 94) * 3 - 2.45, 0, 1); c = c * (1 - .45 * chip)[..., None]
    for q in (0, S // 2): d = np.minimum(np.abs(y - q), S - np.abs(y - q)); c *= (1 - .35 * np.exp(-(d / 2.2) ** 2))[..., None]
    save('ceiling_us', c)

# ---- painted steel, from the green
if want('steel'):
    a = np.asarray(Image.open(O + 'green.png').convert('RGB')).astype('f4') / 255; l = a.mean(-1, keepdims=True); l = l / l.mean()
    for n, c, k in (('rust', rgb(.57, .37, .20), .55), ('blue_steel', rgb(.135, .235, .30), .7), ('red_steel', rgb(.50, .045, .035), .6)): save(n, c * (1 - k + k * l))

# ---- the black plates on the columns, and the names on the walls
if want('plates'):
    P = Image.new('RGB', (512, 2048))
    for i, (a, b) in enumerate((('Union', 'Square'), ('14', 'Street'), ('Union', 'Square'), ('14', 'Street'))):
        T = Image.new('RGB', (600, 840), (17, 17, 18)); d = ImageDraw.Draw(T); d.rectangle((0, 40, 600, 52), fill=(214, 214, 208)); d.text((42, 296), a, font=font(172), fill=(236, 236, 230), anchor='ls'); d.text((42, 474), b, font=font(172 if b == 'Street' else 158), fill=(236, 236, 230), anchor='ls'); [d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(70, 70, 70)) for x in (28, 572) for y in (84, 812)]; P.paste(T.resize((512, 512), Image.LANCZOS), (0, 512 * i))
    save('plates', np.asarray(P).astype('f4') / 255)
if want('tablets'):
    S = Image.new('RGB', (1536, 1840))
    for i in range(4):
        if i < 3: T = Image.new('RGB', (1536, 460), (17, 17, 18)); d = ImageDraw.Draw(T); d.rectangle((0, 26, 1536, 34), fill=(214, 214, 208)); s = 176; w = '14 Street-Union Sq'; s = min(s, s * 1420 / font(s).getlength(w)); d.text((768, 262), w, font=font(s), fill=(238, 238, 232), anchor='mm')
        else:
            T = Image.new('RGB', (1536, 460), I8(DEEP)); d = ImageDraw.Draw(T); d.rectangle((22, 22, 1514, 438), fill=I8(BUFF)); d.rectangle((40, 40, 1496, 420), fill=I8(GREEN)); d.rectangle((66, 66, 1470, 394), outline=I8(CREAM), width=8); w = 'UNION SQUARE'; s = 260
            while ImageFont.truetype(TIMES, s).getlength(w) > 1300: s -= 6
            d.text((768, 234), w, font=ImageFont.truetype(TIMES, s), fill=I8(CREAM), anchor='mm'); a = np.asarray(T.resize((140, 42), Image.BOX).resize((1540, 462), Image.NEAREST).crop((0, 0, 1536, 460))).astype('f4') / 255; a = a * np.random.default_rng(3).normal(1, .07, (42, 140)).repeat(11, 0).repeat(11, 1)[:460, :1536, None]; yy, xx = np.mgrid[0:460, 0:1536]; g = np.clip((np.minimum(np.minimum(xx % 11, 11 - xx % 11), np.minimum(yy % 11, 11 - yy % 11)) - .7) / 1.2, 0, 1)[..., None]; T = Image.fromarray((np.clip(a * g + .28 * (1 - g), 0, 1) * 255).astype('u1'))
        S.paste(T, (0, 460 * i))
    save('tablets', np.asarray(S).astype('f4') / 255)

# ---- hanging signs, from boards.json
PLAN = [l.split() for l in open(WHERE + '/union_sq.plan')]; SERVICE = [dict(zip(('train', 'letter', 'color', 'ring', 'ink', 'toward', 'bound', 'row', 'seats'), l[1:])) for l in PLAN if l and l[0] == 'service']
FACE = {s['letter']: (s['color'], s['ink']) for s in SERVICE}
def bullet(d, x, y, r, letter, diamond=False):
    c, ink = FACE[letter]; d.polygon([(x, y - r * 1.2), (x + r * 1.2, y), (x, y + r * 1.2), (x - r * 1.2, y)], fill=c) if diamond else d.ellipse((x - r, y - r, x + r, y + r), fill=c); d.text((x, y + r * .02), letter, font=font(r * 1.42), fill=ink, anchor='mm')
def arrow(d, x, y, r, way):
    a = {'up': 0, 'right': 90, 'down': 180, 'left': 270, 'up right': 45, 'up left': -45}[way] * math.pi / 180; c, s = math.cos(a), math.sin(a); t = lambda px, py: (x + (px * c - py * s) * r, y + (px * s + py * c) * r); d.line([t(0, 1), t(0, -.8)], fill='white', width=int(r * .26)); d.line([t(-.72, -.18), t(0, -.92), t(.72, -.18)], fill='white', width=int(r * .26), joint='curve')
def board(letters, words, way, side):
    warn = words.startswith('!'); W2, H2 = 1024, 192; im = Image.new('RGB', (W2, H2), (150, 22, 16) if warn else (15, 15, 16)); d = ImageDraw.Draw(im); d.rectangle((0, 12, W2, 15), fill=(232, 232, 228)); y, x, end = 104, 26, W2 - 26
    if way and side == 'left': arrow(d, x + 48, y, 46, way); x += 130
    if way and side == 'right': arrow(d, end - 48, y, 46, way); end -= 130
    if side == 'right' and way: x = max(x, end - len(letters) * 132 - 20 - max(font(64 if '\n' in words else 92).getlength(w) for w in words.split('\n')))
    for l in letters: bullet(d, x + 56, y, 50, l); x += 132
    x += 6 if letters else 0; lines = words.lstrip('!').split('\n'); s = 92 if len(lines) == 1 else 68
    while max(font(s).getlength(w) for w in lines) > end - x: s -= 2
    for i, w in enumerate(lines): d.text((x, y - 3 + (i - (len(lines) - 1) / 2) * s * 1.10), w, font=font(s), fill=(242, 242, 238), anchor='lm')
    return im
if want('sign_board'):
    B = json.load(open(WHERE + '/boards.json')); S = Image.new('RGB', (2048, 4096), (15, 15, 16)); assert len(B) <= 42, len(B)
    for i, b in enumerate(B): S.paste(board(*b[:4]), (1024 * (i % 2), 192 * (i // 2)))
    a = np.asarray(S).astype('f4') / 255; q = noise(4096, 2048, [(300, 1), (60, .6)], 5); save('sign_board', a * (.88 + .12 * q[..., None]) + .012 * q[..., None])

# ---- the wall map, a lit arrow for the gates, the sky at the top of the street stairs, and the plate over the gap
if want('small'):
    Image.open(HERE + '/../map/nyc/wall.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(O + 'map.png')
    g = Image.new('RGB', (128, 128), (4, 10, 6)); ImageDraw.Draw(g).polygon([(64, 18), (104, 62), (78, 62), (78, 110), (50, 110), (50, 62), (24, 62)], fill=(60, 235, 110)); g.save(O + 'go.png')
    y = np.linspace(0, 1, 128)[:, None]; Image.fromarray((np.stack([.05 + .10 * y, .07 + .12 * y, .12 + .16 * y], -1).repeat(128, 1) * 255).astype('u1')).save(O + 'night.png')
    G = Image.new('RGB', (512, 1024), (30, 30, 31)); d = ImageDraw.Draw(G)
    for j in range(64):
        for i in range(32): x, y = i * 16 + 8, j * 16 + 8; s = 5; d.line((x - s, y - s * (1 if (i + j) % 2 else -1), x + s, y + s * (1 if (i + j) % 2 else -1)), fill=(66, 66, 68), width=3)
    T = Image.new('L', (1024, 512), 0); td = ImageDraw.Draw(T); [td.text((512, 150 + i * 108), w, font=font(92), fill=255, anchor='mm') for i, w in enumerate(('STAND CLEAR', 'OF MOVING', 'PLATFORM'))]; G.paste((206, 170, 20), (0, 0), T.rotate(90, expand=True).point(lambda v: int(v * .86))); save('gap', np.asarray(G).astype('f4') / 255)

# ---- the sides of the trains, one row for each service
def cards(d, x0, y0, w, h):
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=(238, 236, 228)); m = Image.open(HERE + '/../map/nyc/wall.png').convert('RGB'); return m.crop((200, 500, 1700, 500 + int(1500 * h / w))).resize((int(w) - 14, int(h) - 14), Image.LANCZOS)
if want('car_sign'):
    S = Image.new('RGB', (768, 384 * (max(int(s['row']) for s in SERVICE) + 2)), (112, 115, 117)); steel = (112, 115, 117)
    for s in SERVICE:
        A = Image.new('RGB', (1024, 512), steel); d = ImageDraw.Draw(A); to = s['toward'].replace('_', ' '); rnd = np.random.default_rng(int(s['row']) + 50); number = str(rnd.integers(5200, 5900) if s['letter'] in 'NRWQ' else rnd.integers(8100, 8600) if s['letter'] == 'L' else rnd.integers(7200, 7900)); kind = 'Express' if 'express' in s['train'] or s['ring'] == 'diamond' else 'Local'; dia = s['ring'] == 'diamond'
        d.rectangle((0, 0, 640, 140), fill=(8, 8, 11)); bullet(d, 70, 70, 54, s['letter'], dia); d.text((148, 18), to, font=font(min(58, 58 * 480 / font(58).getlength(to))), fill=(255, 176, 44)); d.text((150, 84), kind, font=font(38, 0), fill=(255, 176, 44))
        for yy in range(0, 140, 4): d.line((0, yy, 640, yy), fill=(0, 0, 0), width=1)
        d.text((664, 8), number, font=font(86), fill=(22, 22, 26)); d.rectangle((0, 140, 640, 240), fill=(20, 20, 24)); d.text((58, 168), 'Stand clear of the closing doors', font=font(35), fill=(242, 242, 238)); [d.ellipse((xx - 11, 179, xx + 11, 201), fill=(190, 30, 24)) for xx in (24, 606)]
        d.rectangle((640, 140, 800, 300), fill=(244, 198, 26)); d.rectangle((650, 150, 790, 290), outline=(20, 20, 20), width=4); [d.text((664, 166 + 40 * i), w, font=font(36), fill=(18, 18, 18)) for i, w in enumerate(('MIND', 'THE', 'GAP'))]; d.rectangle((800, 140, 1024, 340), fill=(170, 172, 172)); d.rectangle((812, 152, 1012, 328), outline=(90, 92, 94), width=3); d.text((832, 164), 'CREW CALL', font=font(30), fill=(30, 30, 34)); d.ellipse((872, 214, 952, 294), fill=(178, 26, 20)); d.ellipse((886, 228, 938, 280), fill=(210, 44, 34)); [d.line((840, yy, 984, yy), fill=(90, 92, 94), width=3) for yy in range(306, 326, 6)]
        bullet(d, 100, 340, 78, s['letter'], dia); A.paste(cards(d, 200, 240, 440, 272), (207, 247)); d.rectangle((640, 340, 1024, 512), fill=(240, 238, 230)); d.rectangle((640, 340, 1024, 382), fill=(28, 28, 32)); d.text((662, 348), 'Riding with us', font=font(30), fill='white'); [d.text((664, 394 + i * 28), '•  ' + t, font=font(22, 0), fill=(34, 34, 38)) for i, t in enumerate(('Offer your seat', 'Keep bags off seats', 'No smoking', 'Hold the rail'))]
        S.paste(A.resize((768, 384), Image.LANCZOS), (0, 384 * int(s['row'])))
    save('car_sign', np.asarray(S).astype('f4') / 255)
