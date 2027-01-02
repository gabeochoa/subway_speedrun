# Surfaces for 14 St-Union Sq: tiles, friezes, painted steel, signs, and what the trains say on their sides.
#   python3 tools/textures_union_sq.py TEXTURE_DIR PLAN_DIR      after union_sq.py has written the plan and boards.json there
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
O = os.path.abspath(sys.argv[1]) + '/'; WHERE = sys.argv[2]; ONLY = set(sys.argv[3:]); HERE = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(7)
HV = '/System/Library/Fonts/HelveticaNeue.ttc'; TIMES = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
font = lambda s, i=1: ImageFont.truetype(HV, int(s), index=i)
OFFERED = set()
def want(*n): OFFERED.update(n); return not ONLY or ONLY & set(n)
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
OLIVE, UMBER, WINE = rgb(.35, .30, .17), rgb(.17, .14, .09), rgb(.40, .07, .10)
GREEN, DEEP, TAN, BUFF, BLUE, BRICK, CREAM = rgb(.10, .27, .19), rgb(.05, .15, .11), rgb(.62, .50, .32), rgb(.74, .66, .46), rgb(.13, .22, .40), rgb(.46, .16, .10), rgb(.80, .77, .67)

# ---- walls, 4.5 m by 3.05 m.  Heights are metres off the floor
W, H, ACROSS, TALL = 4096, 2776, 4.5, 3.05
def tiles(tw, th, seed, half=False, line=.0016, tone=.018):
    """Glazed tiles tw by th metres.  Returns the color and how high the glaze stands."""
    y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Z = x / W * ACROSS, TALL - y / H * TALL; row = np.floor(Z / th); xo = (X + (row % 2) * tw / 2 * half) % ACROSS; col = np.floor(xo / tw + 1e-4); e = np.minimum(np.minimum(xo - col * tw, tw - xo + col * tw), np.minimum(Z - row * th, th - Z + row * th))
    glaze = np.clip((e - line) / .0016, 0, 1); r = np.random.default_rng(seed); tid = (row * 47 + col).astype(int) % 2003; t = r.normal(0, 1, 2003)[tid]; c = np.stack([.80 + tone * t, .795 + tone * t, .755 + tone * 1.1 * t], -1); c[r.random(2003)[tid] < .008] *= .90; return X, Z, c, glaze, t
def age(c, glaze, X, Z, seed, grime, foot=.0):
    n1 = noise(H, W, [(900, 1), (300, .6), (90, .35), (24, .2)], seed + 1); n2 = noise(H, W, [(40, 1), (12, .7), (5, .4)], seed + 2); c = c * glaze[..., None] + rgb(.69, .67, .61) * (.75 + .4 * n2[..., None]) * (1 - glaze[..., None])
    run = blur(np.where(noise(4, W, [(70, 1), (16, .8)], seed + 5)[:1] > .70, 1., 0.).repeat(H, 0) * np.clip((TALL - .5 - Z) * .9, 0, 1) * np.clip((Z - .2) * .8, 0, 1), 6)
    dirt = np.clip(n1 * 1.25 - .45, 0, 1) * .36 + run * .30 * n1 + np.clip(.45 - Z, 0, 1) * .55 * (.4 + .7 * n2) + np.clip(Z - 2.75, 0, 1) * 1.4 * n1; return c * (1 - np.clip(dirt * grime, 0, .8)[..., None] * rgb(.60, .70, .88))
def mosaic(c, glaze, X, Z, lo, q, art):
    """Lays little tiles q metres wide from height lo up.  art is rows of letters, top first, repeated sideways."""
    PAL = {'o': OLIVE, 'k': UMBER, 'n': WINE, 'g': GREEN, 'd': DEEP, 't': TAN, 'b': BUFF, 'u': BLUE, 'r': BRICK, 'w': CREAM}; rows, cols = len(art), len(art[0]); my = np.floor((lo + rows * q - Z) / q).astype(int); mx = np.floor(X / q + 1e-4).astype(int); inside = (my >= 0) & (my < rows); A = np.array([[PAL[k] for k in l] for l in art], 'f4')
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
    p = X % 1.5; m = (Z > .25) & (Z < top) & (((p < .115) | (p > 1.385)) if sides else False); m |= (Z > top - .05) & (Z < top); c[m] = rgb(.36, .41, .35) * (1 + .5 * (c[m][:, :1] - .8))
FRIEZE_L = ['kkkkkkkkkkkkkkkk', 'tttttttttttttttt', 'oooooooooooooooo', 'ottoggottoggotto', 'otkoggotkoggotko', 'oooooooooooooooo', 'ggottoggottoggot', 'ggotkoggotkoggot', 'oooooooooooooooo', 'tttttttttttttttt', 'kkkkkkkkkkkkkkkk']
FRIEZE_B = ['dddddddddddddddddd', 'gggggggggggggggggg', 'grrrggtttttttggrrr', 'grbrggtgggggtggrbr', 'grrrggtgbbbgtggrrr', 'ggggggtgbubgtggggg', 'grrrggtgbbbgtggrrr', 'grbrggtgggggtggrbr', 'grrrggtttttttggrrr', 'gggggggggggggggggg', 'dddddddddddddddddd']
def hexagon(d, w, h):
    d.rectangle((0, 0, w, h), fill=I8(OLIVE)); c = (w / 2, h / 2)
    for r, col in ((.50, DEEP), (.45, BUFF), (.39, BLUE)): d.polygon([(c[0] + r * w * math.cos(math.radians(a)), c[1] + r * h * 1.1 * math.sin(math.radians(a))) for a in range(0, 360, 60)], fill=I8(col))
    f = ImageFont.truetype(TIMES, int(h * .62)); d.text((c[0], c[1]), 'U', font=f, fill=I8(CREAM), anchor='mm')
def bowery(d, w, h):
    """Broadway and the Bowery Road, 1828: a fork in a country road, a few houses, trees and a wide sky."""
    d.rectangle((0, 0, w, h), fill=I8(BRICK)); b = w * .06; d.rectangle((b, b, w - b, h - b), fill=(150, 176, 178)); d.rectangle((b, h * .55, w - b, h - b), fill=(104, 118, 62)); d.polygon([(w * .30, h - b), (w * .72, h - b), (w * .56, h * .55), (w * .50, h * .55)], fill=(196, 172, 122)); d.polygon([(w * .52, h * .72), (w - b, h * .60), (w - b, h * .66), (w * .54, h * .80)], fill=(196, 172, 122))
    for x, s, k in ((.16, .20, (178, 74, 52)), (.36, .14, (214, 196, 158)), (.72, .16, (186, 92, 60))): d.rectangle((w * x, h * (.55 - s * .7), w * (x + s), h * .57), fill=k); d.polygon([(w * (x - .02), h * (.55 - s * .7)), (w * (x + s / 2), h * (.55 - s * 1.35)), (w * (x + s + .02), h * (.55 - s * .7))], fill=(72, 52, 46))
    for x in (.10, .60, .90): d.ellipse((w * (x - .07), h * .30, w * (x + .07), h * .54), fill=(48, 84, 50)); d.rectangle((w * (x - .01), h * .50, w * (x + .01), h * .60), fill=(70, 50, 36))
    d.ellipse((w * .74, h * .12, w * .84, h * .22), fill=(236, 210, 140))

if want('wall_l'):
    X, Z, c, g, t = tiles(.10, .10, 11, tone=.010); c *= rgb(1.20, 1.17, 1.10); panel_edges(c, X, Z, 2.24); mosaic(c, g, X, Z, 2.24, .03125, FRIEZE_L); picture(c, g, X, Z, 2.25 - .20, 2.24, .40, .344, hexagon); warning(c, g, X, Z); normal('wall_l', blur(g, 1.1) + t * .012 * g, 1.6); save('wall_l', age(c, g, X, Z, 11, .12))
def scene_1828(d, w, h):
    """Two roads that meet by some country houses, under big gold clouds."""
    d.rectangle((0, 0, w, h), fill=(142, 132, 110))
    for x, y, a in ((.30, .20, .20), (.52, .13, .19), (.70, .24, .17), (.16, .33, .13), (.90, .37, .12), (.44, .28, .20)): d.ellipse((w * (x - a), h * (y - a * .6), w * (x + a), h * (y + a * .6)), fill=(206, 164, 86), outline=(92, 72, 44), width=max(2, w // 70))
    d.polygon([(0, h * .56), (w * .38, h * .46), (w, h * .58), (w, h), (0, h)], fill=(96, 108, 88))
    for x, s, k in ((.16, .26, (170, 122, 92)), (.46, .32, (116, 124, 142)), (.72, .18, (150, 112, 88))): d.rectangle((w * x, h * .56, w * (x + s), h * .76), fill=k); d.polygon([(w * (x - .03), h * .57), (w * (x + s / 2), h * .40), (w * (x + s + .03), h * .57)], fill=(84, 82, 98)); d.rectangle((w * (x + s * .62), h * .40, w * (x + s * .74), h * .50), fill=(156, 74, 50))
    d.polygon([(w * .02, h * .98), (w * .42, h * .74), (w * .58, h * .74), (w * .30, h * .99)], fill=(196, 180, 148)); d.polygon([(w * .98, h * .95), (w * .58, h * .74), (w * .48, h * .76), (w * .76, h * .99)], fill=(176, 160, 130))
MINT, PALE, SAND, RUST, SLATE_ = rgb(.32, .41, .35), rgb(.52, .585, .50), rgb(.60, .475, .235), rgb(.50, .245, .115), rgb(.175, .205, .335)
def broadway(c, g, X, Z, x0=2.25, wide=9.):
    """The frieze over the white tiles, from 2.27 to 2.74 m: green trim, colored bars, gold panels, and a stepped frame with a scene in it at x0."""
    y0, q = 2.270, .0145; mx, mz = np.floor(X / q), np.floor((Z - y0) / q); r = lambda s: (1 + np.random.default_rng(s).normal(0, .085, (1009,))[(mx * 131 + mz * 17).astype(int) % 1009])[..., None]
    band = (Z > y0) & (Z < 2.665); half = np.abs((X - .375) % .75 - .375); at = np.abs((X + .375) % .75 - .375); d_ = lambda u, v, a, b: np.abs(u) / a + np.abs(v) / b < 1; box = lambda u, v, a, b: (np.abs(u) < a) & (np.abs(v) < b); up, dn = Z - 2.617, Z - 2.443
    art = np.where(((mx + mz) % 3 < 1)[..., None], MINT * 1.12, PALE); put = lambda m, col: art.__setitem__(m, col)
    put(box(half, up, .235, .036), SLATE_); put(box(at, up, .128, .046), RUST); put(d_(at, up, .062, .046), PALE * 1.12); put(d_(at, up, .030, .022), SAND)
    put(box(half, dn, .262, .080), SLATE_); put(box(half, dn, .249, .067), SAND); put(box(at, dn, .084, .094), SLATE_); put(box(at, dn, .071, .081), PALE); put(d_(at, dn, .066, .080), RUST * .8); put(d_(at, dn, .055, .068), SAND * 1.12)
    c[band] = (art * r(5))[band]; fx, fz = X / q % 1 * q, (Z - y0) / q % 1 * q; e = np.minimum(np.minimum(fx, q - fx), np.minimum(fz, q - fz)); g[band] = np.clip((e - .0007) / .0010, 0, 1)[band]
    tile = lambda m, u, v, k: (c.__setitem__(m, (MINT * (1 + np.random.default_rng(k).normal(0, .10, (211,))[(np.floor(u / .1524) * 37 + np.floor(v / .1524) * 11).astype(int) % 211])[..., None])[m]), g.__setitem__(m, np.clip((np.minimum(u % .1524, .1524 - u % .1524) - .0016) / .0016, 0, 1)[m]))
    p = X % 1.5; side = (Z > .25) & (Z < 2.20) & ((p < .115) | (p > 1.385)); tile(side, Z, p, 31); tile((Z > 2.665) & (Z < 2.735), X, Z, 32); tile((Z > 2.200) & (Z < y0), X, Z, 33)
    U, V_ = X - x0, Z; step = (np.abs(U) < .300) & (V_ > 2.045) & (V_ < 2.735); inner = ((np.abs(U) < .218) & (V_ > 2.118) & (V_ < 2.665)) | ((np.abs(U) < .235) & (V_ > 2.30) & (V_ < 2.665)); tile(step & (V_ < 2.27) & ~inner, U + .30, V_, 34); c[inner] = (PALE * r(9))[inner]; g[inner] = np.clip((e - .0007) / .0010, 0, 1)[inner]
    n, m = 380, 500; im = Image.new('RGB', (n, m)); scene_1828(ImageDraw.Draw(im), n, m); a = np.asarray(im).astype('f4') / 255; u, v = (U + .165) / .33, 1 - (V_ - 2.165) / .445; i = (np.abs(U) < .188) & (V_ > 2.142) & (V_ < 2.633); c[i] = (SLATE_ * r(11))[i]; i = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); c[i] = a[np.clip((v[i] * m).astype(int), 0, m - 1), np.clip((u[i] * n).astype(int), 0, n - 1)] * .82; g[i] = 1
if want('wall_bway'):
    X, Z, c, g, t = tiles(.1524, .1524, 23, tone=.008); c *= rgb(1.10, 1.075, 1.03); broadway(c, g, X, Z); warning(c, g, X, Z); save('wall_bway', age(c, g, X, Z, 23, .16))
if want('wall_lex'):   # narrow upright strips of white glass
    X, Z, c, g, t = tiles(.075, .76, 31, tone=.012); c *= rgb(.98, .96, .90); warning(c, g, X, Z); normal('wall_lex', blur(g, 1.1) + t * .010 * g, 1.6); save('wall_lex', age(c, g, X, Z, 31, .5))
BASE = .17
def brick(seed, grime, extra=None, name=None, bumps=False):
    """Cream tiles a foot long, laid like bricks, on a taupe base."""
    X, Z, c, g, t = tiles(.30, .1017, seed, True, .0012, .013); c *= rgb(1.05, 1.045, 1.075); extra and extra(c, g, X, Z); f = Z < BASE; c[f] = (rgb(.40, .375, .335) * (1 + .9 * (c[f][:, :1] - .8))); e = np.abs(Z - BASE) < .004; c[e] *= .55
    if bumps: normal(name, blur(g, 1.1) + t * .012 * g, 1.6)
    save(name, age(c, g, X, Z, seed, grime))
def raised(c, g, X, Z, lo=2.24, hi=2.56):
    """The molded border along the top of the mezzanine walls: the same cream, only the edges show."""
    u = X % .45; m = (Z > lo) & (Z < hi); z = (Z - lo) / (hi - lo); q = np.minimum.reduce([np.abs(u - v) for v in (0, .06, .195, .255, .39, .45)]); cross = ((np.abs(z - .5) < .035) | (np.abs(z - .16) < .02) | (np.abs(z - .84) < .02) | (q < .0045)); c[m & cross] *= rgb(.70, .69, .66); c[(np.abs(Z - lo) < .005) | (np.abs(Z - hi) < .005)] *= .6; g[m] = 1
def fourteen(d, w, h): d.rectangle((0, 0, w, h), fill=I8(DEEP)); d.rectangle((w * .05, h * .06, w * .95, h * .94), fill=(34, 74, 54)); d.text((w / 2, h / 2), '14', font=ImageFont.truetype(TIMES, int(h * .80)), fill=I8(CREAM), anchor='mm')
if want('wall_plain'): brick(43, .15, None, 'wall_plain', True)
if want('wall_mezz'): brick(57, .10, raised, 'wall_mezz')
if want('wall_red'):   # and by the 4 5 6, with wine colored bands
    def bands(c, g, X, Z):
        lo, hi = 1.58, 2.10; RED, STONE, GOLD_ = rgb(.52, .055, .135), rgb(.50, .53, .60), rgb(.72, .57, .33); u = np.abs(X % 2.25 - 1.125); odd = X % 4.5 < 2.25; shade = lambda m: (1 + .8 * (c[m][:, :1] - .8))
        for a, b, k in ((lo, hi, RED), (lo + .07, hi - .07, STONE), (lo + .115, hi - .115, CREAM), (lo + .123, hi - .123, GOLD_)): m = (Z > a) & (Z < b); c[m] = k * shade(m); g[m] = 1
        m = (Z > lo + .07) & (Z < hi - .07) & (u < np.where(odd, .16, .05)); c[m] = STONE * .62 * shade(m); r = np.hypot(u, Z - (lo + hi) / 2); m = odd & (r > .055) & (r < .10); c[m] = BUFF * shade(m)   # a ring in a square, and a narrow bar between one and the next
        raised(c, g, X, Z)
    brick(67, .12, bands, 'wall_red')
if want('wall_old'):
    X, Z, c, g, t = tiles(.15, .0755, 61, True, tone=.03); c *= rgb(.97, .95, .88); mosaic(c, g, X, Z, 2.10, .025, ['uuuuuuuuuu', 'ubbbbbbbbu', 'ububbbbubu', 'ubbuuuubbu', 'ubbuwwubbu', 'ubbuuuubbu', 'ububbbbubu', 'ubbbbbbbbu', 'uuuuuuuuuu'])
    m = Z > 2.62; k = Z[m] - 2.62; c[m] = rgb(.72, .52, .16)[None] * (.72 + .5 * np.abs(np.sin(k * 26)))[:, None] * (1 + .035 * np.sign(np.sin(X[m] * 2 * math.pi / .15)))[:, None]; f = Z < .22; c[f] = rgb(.30, .15, .10) * (1 + .8 * (c[f][:, :1] - .75)); normal('wall_old', blur(g, 1.1) + t * .014 * g, 1.6); save('wall_old', age(c, g, X, Z, 61, 1.5))

# ---- floors, 4.5 m each way, in foot-square tiles
def floor(name, base, seed, vary, odd=None, gum=90, across=15, even=False):
    S = 3072; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S / across; u, v = x % q, y % q; tid = (np.floor(y / q) * across + np.floor(x / q)).astype(int); r = np.random.default_rng(seed); t = r.normal(0, 1, across * across); e = np.minimum(np.minimum(u, q - u), np.minimum(v, q - v)); g = np.clip((e - 2.2) / 1.2, 0, 1); c = base * (1 + vary * t[tid])[..., None]
    if odd is not None: pale = np.zeros(across * across, bool); pale.reshape(across, across)[4:6, 8:12] = True; c = np.where(pale[tid][..., None], odd * (1 + .05 * t[tid])[..., None], c)
    c = c if even else c * np.where((r.random(across * across) < .07)[tid][..., None], 1.20, 1.0)  # one in fifteen replaced, clearly lighter
    n1 = noise(S, S, [(760, 1), (260, .7), (90, .4)], seed + 1); n2 = noise(S, S, [(34, 1), (12, .8), (5, .5)], seed + 2); sp = r.random((S, S)).astype('f4'); c = c + ((sp > .965) * .035 - (sp < .035) * .04)[..., None]; c = c * ((.90 + .14 * n1 + .05 * n2) if even else (.76 + .30 * n1 + .10 * n2))[..., None]; c = c * g[..., None] + base * .26 * (.7 + .6 * n2)[..., None] * (1 - g[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(gum): a, b = r.random(2) * S; s = r.uniform(4, 10); d.ellipse((a - s, b - s * r.uniform(.6, 1), a + s, b + s * r.uniform(.6, 1)), fill=(24, 22, 20, int(r.uniform(60, 170))))
    for _ in range(0): a, b = r.random(2) * S; d.rectangle((a, b, a + r.uniform(120, 420), b + r.uniform(80, 260)), fill=(70, 66, 60, int(r.uniform(25, 70))))
    for _ in range(6): a, b = r.random(2) * S; pts = [(a + i * r.uniform(20, 70), b + r.normal(0, 30)) for i in range(6)]; d.line(pts, fill=(40, 38, 34, 120), width=3)
    normal(name, blur(g, 1.2) * .9 + n2 * .25 + t[tid] * .05, 1.1); save(name, np.asarray(im).astype('f4') / 255)
if want('floor_tile'): floor('floor_tile', rgb(.195, .184, .148), 71, .012, even=True)
if want('floor_bway'): floor('floor_bway', rgb(.185, .174, .142), 79, .012, even=True)
if want('floor_lex'): floor('floor_lex', rgb(.285, .270, .235), 113, .016, rgb(.40, .38, .34), 80)
if want('floor_mezz'): floor('floor_mezz', rgb(.245, .228, .186), 83, .012, gum=150, across=10, even=True)
if want('floor_edge'): floor('floor_edge', rgb(.154, .143, .116), 83, .012, even=True)

# ---- ceilings, 3 m each way: painted over many times, with old leaks
if want('ceiling_us', 'ceiling_flat', 'ceiling_mezz'):
    S = 2048; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(700, 1), (240, .6), (80, .3)], 91); n2 = noise(S, S, [(40, 1), (13, .8), (5, .5)], 92); c = rgb(.86, .835, .765)[None, None] * (.90 + .10 * n1 + .015 * n2)[..., None]; leak = np.clip(noise(S, S, [(520, 1), (130, .5), (36, .3)], 93) * 1.7 - 1.12, 0, 1); c = c * (1 - leak[..., None] * rgb(.06, .08, .12)); edge = np.exp(-((leak - .10) / .05) ** 2) * .03; c = c * (1 - edge[..., None] * rgb(.5, .8, 1.)); chip = np.clip(noise(S, S, [(60, 1), (16, .8)], 94) * 3 - 2.45, 0, 1); c = c * (1 - .16 * chip)[..., None]
    for q in (0, S // 2): d = np.minimum(np.abs(y - q), S - np.abs(y - q)); c *= (1 - .20 * np.exp(-(d / 2.2) ** 2))[..., None]
    save('ceiling_us', c * rgb(.77, .73, .69)); save('ceiling_flat', c * rgb(.80, .765, .70)); save('ceiling_mezz', c * rgb(.79, .755, .70))

# ---- painted steel, from the green
if want('steel'):
    a = np.asarray(Image.open(O + 'green.png').convert('RGB')).astype('f4') / 255; l = a.mean(-1, keepdims=True); l = l / l.mean()
    for n, c, k in (('ochre', rgb(.72, .58, .14), .5), ('tan', rgb(.54, .40, .21), .16), ('slate', rgb(.150, .205, .235), .5), ('grass', rgb(.150, .305, .185), .5), ('navy', rgb(.125, .165, .275), .55), ('cream', rgb(.74, .71, .63), .40), ('tie', rgb(.135, .108, .082), .8), ('red_steel', rgb(.34, .055, .07), .6), ('iron', rgb(.062, .060, .060), .5), ('housing', rgb(.60, .60, .585), .10), ('white_paint', rgb(.86, .85, .82), .08), ('pipe_paint', rgb(.75, .71, .625), .10)): save(n, c * (1 - k + k * l))
if want('tread'): save('tread', np.asarray(Image.open(O + 'stair.png').convert('RGB')).astype('f4') / 255 * rgb(1.08, 1.04, .88))   # dirty concrete

# ---- riveted steel, 0.36 m wide and 0.72 m tall: two rows of round heads under a lot of paint
if want('rivets'):
    W2, H2 = 512, 1024; y, x = np.mgrid[0:H2, 0:W2].astype('f4'); X, Z = x / W2 * .36, y / H2 * .72; h = np.zeros((H2, W2), 'f4'); near = np.full((H2, W2), 9., 'f4'); lit = np.zeros((H2, W2), 'f4')
    for a in (.075, .285):
        for b in np.arange(.06, .72, .12): dx, dz = X - a, Z - b; r = np.hypot(dx, dz) / .021; h = np.maximum(h, np.sqrt(np.clip(1 - r ** 2, 0, 1))); near = np.minimum(near, r); lit += np.exp(-(((dx + .006) / .008) ** 2 + ((dz + .008) / .008) ** 2))
    lumps = noise(H2, W2, [(150, 1), (52, .8), (20, .5)], 201); chips = np.clip(noise(H2, W2, [(60, 1), (18, .8)], 202) * 3.2 - 2.55, 0, 1); runs = noise(6, W2, [(40, 1), (12, .7)], 203)[:1].repeat(H2, 0); normal('rivets', h * 9 + lumps * 2.2 + runs * .8, 1.0)
    shade = (1 - .42 * np.exp(-((near - 1.05) / .28) ** 2) * (near > .9)) * (1 - .16 * np.exp(-((near - 1.6) / .7) ** 2)); k = (.86 + .20 * lumps + .06 * runs) * shade; c = rgb(.665, .515, .085)[None, None] * k[..., None] + (lit * .10)[..., None]; c = c * (1 - chips[..., None] * rgb(.35, .5, .3)); save('rivets', c)

# ---- by the open cut: pebbles set in cement on the piers, 1.5 m each way, and the riveted girder over the fence, 2.6 m by 0.74 m, with something bright behind it
if want('speckle'):
    S = 1024; r = np.random.default_rng(601); im = Image.new('RGB', (S, S), (70, 64, 54)); up = Image.new('L', (S, S), 40); d, e = ImageDraw.Draw(im), ImageDraw.Draw(up); tones = [(52, 46, 40), (98, 86, 70), (132, 120, 102), (34, 31, 29), (156, 144, 124), (86, 64, 50), (112, 104, 92)]
    for _ in range(11000):
        a, b = r.random(2) * S; q = r.uniform(2.5, 8); k = tones[r.integers(0, len(tones))]; w = r.uniform(.6, 1.1, 6); z = int(r.uniform(110, 255))
        for ox in ((0, S) if a < 9 else (0, -S) if a > S - 9 else (0,)):
            for oy in ((0, S) if b < 9 else (0, -S) if b > S - 9 else (0,)): pts = [(a + ox + math.cos(i * 1.047) * q * v, b + oy + math.sin(i * 1.047) * q * v) for i, v in enumerate(w)]; d.polygon(pts, fill=k); e.polygon(pts, fill=z)
    h = blur(np.asarray(up).astype('f4') / 255, 1); n1 = noise(S, S, [(400, 1), (120, .6)], 602); normal('speckle', h * 3.2, 1.0); save('speckle', np.asarray(im).astype('f4') / 255 * (.55 + .6 * h)[..., None] * (.8 + .35 * n1)[..., None])
if want('girder'):   # riveted plates .65 m tall, eight kinds one above the other: dark pictures and plain ones, long and short.  Each row is 2.6 m of it
    W2, H2, ROWS = 2048, 512, 8; k = W2 / 2.6; y, x = np.mgrid[0:H2, 0:W2].astype('f4'); X, Z = x / k, (H2 - y) / H2 * .65; r = np.random.default_rng(611); C, N_ = [], []
    KINDS = [((.10, 2.02, 'art'), (2.18, 2.50, 'art')), ((.10, 1.02, 'art'), (1.18, 2.50, 'art')), ((.10, 1.62, 'art'), (1.78, 2.50, 'art')), ((.10, 2.50, 'art'),), ((.10, 2.50, (24, 40, 74)),), ((.10, 1.22, (24, 40, 74)), (1.38, 2.50, (40, 128, 132))), ((.10, 2.50, (40, 128, 132)),), ((.10, 2.50, None),)]
    for row, holes_ in enumerate(KINDS):
        near = np.full((H2, W2), 9., 'f4'); h = np.zeros((H2, W2), 'f4'); lit = np.zeros((H2, W2), 'f4'); edges = [v for a, b, _ in holes_ for v in (a - .05, b + .05)]; heads = [(a, b) for b in (.040, .610) for a in np.arange(.037, 2.6, .0743)] + [(a, b) for a in edges for b in np.arange(.115, .56, .0743)]
        for a, b in heads: i0, i1, j0, j1 = int((a - .04) * k), int((a + .04) * k), int(H2 - (b + .04) / .65 * H2), int(H2 - (b - .04) / .65 * H2); w = (slice(max(0, j0), j1), slice(max(0, i0), i1)); dx, dz = X[w] - a, Z[w] - b; q = np.hypot(dx, dz) / .0175; h[w] = np.maximum(h[w], np.sqrt(np.clip(1 - q ** 2, 0, 1))); near[w] = np.minimum(near[w], q); lit[w] += np.exp(-(((dx + .006) / .008) ** 2 + ((dz - .008) / .008) ** 2))
        hole = np.zeros((H2, W2), bool); rim = np.full((H2, W2), 9., 'f4')
        for a, b, kind in holes_: hole |= (X > a) & (X < b) & (Z > .105) & (Z < .545); rim = np.minimum(rim, np.where((Z > .09) & (Z < .56) & (X > a - .02) & (X < b + .02), np.minimum(np.minimum(np.abs(X - a), np.abs(X - b)), np.minimum(np.abs(Z - .105), np.abs(Z - .545))), 9))
        lumps = noise(H2, W2, [(200, 1), (60, .8), (20, .5)], 612 + row); runs = noise(4, W2, [(50, 1), (14, .7)], 713 + row)[:1].repeat(H2, 0); rust = np.clip(noise(H2, W2, [(90, 1), (24, .8)], 814 + row) * 3 - 2.35, 0, 1); shade = (1 - .40 * np.exp(-((near - 1.05) / .28) ** 2) * (near > .9)) * (1 - .14 * np.exp(-((near - 1.6) / .7) ** 2))
        c = rgb(.76, .735, .665)[None, None] * ((.86 + .16 * lumps + .06 * runs) * shade)[..., None] + (lit * .10)[..., None]; c = c * (1 - rust[..., None] * rgb(.20, .36, .45)); A = Image.new('RGB', (W2, H2), (16, 13, 11)); d = ImageDraw.Draw(A); hue = [(38, 104, 70), (44, 76, 128), (128, 62, 74), (178, 172, 160), (96, 84, 66), (62, 92, 60)]
        for a, b, kind in holes_:
            if kind == 'art':
                mids = [(r.uniform(a + .15, b - .15), r.uniform(.2, .42)) for _ in range(max(2, int((b - a) * 3)))]
                for _ in range(int((b - a) * 95)): (u, v), t_ = mids[r.integers(0, len(mids))], hue[r.integers(0, len(hue))]; u, v = (u + r.normal(0, .10)) * k, H2 - (v + r.normal(0, .055)) / .65 * H2; q = r.uniform(4, 22); t = r.uniform(0, 6.28); f = r.uniform(.40, .95); d.polygon([(u + math.cos(t + o) * q * w, v + math.sin(t + o) * q * w * .7) for o, w in ((0, 1), (1.5, .6), (3.0, 1), (4.5, .5))], fill=tuple(int(z * f) for z in t_))
            elif kind: d.rectangle((a * k, 0, b * k, H2), fill=kind)
        a = np.asarray(A).astype('f4') / 255 * (.80 + .20 * noise(H2, W2, [(60, 1), (14, .6)], 915 + row))[..., None]
        if holes_[0][2] is not None: c = np.where(hole[..., None], a, c)
        c = np.where((rim < .008)[..., None], c * .55, c); C.append(c); N_.append(np.where(hole & (holes_[0][2] is not None), -1.5, h * 8 + lumps * 1.6))
    normal('girder', np.vstack(N_), 1.0); save('girder', np.vstack(C))

# ---- the edge of the platform, 0.62 m by 1.24 m: yellow tiles with domes, some of them newer than others
if want('tactile'):
    W2, H2 = 1024, 2048; y, x = np.mgrid[0:H2, 0:W2].astype('f4'); q = 512; col, row = np.floor(x / q).astype(int), np.floor(y / q).astype(int); r = np.random.default_rng(301); tone = r.normal(0, 1, (4, 2))[row, col]; e = np.minimum(np.minimum(x % q, q - x % q), np.minimum(y % q, q - y % q)); p = q / 6; u, v = (x % p - p / 2) / p, (y % p - p / 2) / p; d = np.hypot(u, v) / .30; dome = np.sqrt(np.clip(1 - d ** 2, 0, 1)); n1, n2 = noise(H2, W2, [(420, 1), (130, .7), (40, .4)], 302), noise(H2, W2, [(22, 1), (8, .8)], 303)
    c = rgb(.78, .535, .075)[None, None] * (1 + .055 * tone)[..., None] * (.80 + .24 * n1)[..., None]; c = c * (1 - .20 * np.exp(-((d - 1.1) / .30) ** 2) * (.6 + .6 * n2))[..., None]; c = c + (np.exp(-(((u + .06) / .09) ** 2 + ((v + .06) / .09) ** 2)) * .06)[..., None]; c = c * (1 - .50 * np.clip(n1 * 1.5 - .95, 0, 1) * (1 - dome))[..., None]; c = np.where((e < 4)[..., None], rgb(.20, .16, .08) * (.7 + .5 * n2)[..., None], c); normal('tactile', dome * 6 + np.clip(e / 5, 0, 1) * 1.5, 1.0); save('tactile', c)

# ---- paper taped to the columns, four kinds
if want('notice'):
    S = Image.new('RGB', (1024, 384), (228, 226, 218)); d = ImageDraw.Draw(S); r = np.random.default_rng(501)
    for i, (head, who, col, body) in enumerate((('Planned Service Changes', ('L',), (16, 16, 17), 'No trains between 8 Av and Union Sq'), ('Weekend Changes', ('N', 'Q'), (16, 16, 17), 'Trains run on the R line'), ('Elevator out of service', (), (20, 56, 130), 'Use the ramp at 14 St'), ('Late Nights', ('4', '6'), (16, 16, 17), 'Uptown trains skip 23 St and 28 St'))):
        x = i * 256; d.rectangle((x + 8, 8, x + 248, 376), fill=(243, 242, 236)); d.rectangle((x + 8, 8, x + 248, 74), fill=col); words = head.split(' '); half = (len(words) + 1) // 2; [d.text((x + 20, 28 + 26 * k), ' '.join(t), font=font(24), fill='white', anchor='lm') for k, t in enumerate((words[:half], words[half:]))]; y = 104
        for k, l in enumerate(who): c = {'L': (124, 133, 140), 'N': (246, 188, 38), 'Q': (246, 188, 38), '4': (0, 153, 82), '6': (0, 153, 82)}[l]; d.ellipse((x + 20 + k * 52, y - 20, x + 62 + k * 52, y + 22), fill=c); d.text((x + 41 + k * 52, y + 1), l, font=font(31), fill='black' if l in 'NQ' else 'white', anchor='mm')
        y = 146 if who else 100; line = ''
        for w in body.split(' ') + ['']:
            if w and font(23).getlength(line + w) < 214: line += w + ' '
            else: d.text((x + 20, y), line, font=font(23), fill=(24, 24, 26), anchor='lm'); y += 28; line = w + ' '
        for k in range(int((352 - y) // 11)): d.rectangle((x + 20, y + 4 + k * 11, x + 20 + int(r.uniform(120, 212)), y + 8 + k * 11), fill=(120, 120, 120))
        for a, b in ((14, 6), (222, 6), (14, 362), (222, 362)): d.rectangle((x + a, b, x + a + 24, b + 14), fill=(206, 200, 176))
    a = np.asarray(S).astype('f4') / 255; save('notice', a * (.93 + .07 * noise(384, 1024, [(120, 1), (30, .6)], 502))[..., None])

# ---- between the rails, 3 m by 4.5 m: concrete black with steel dust, puddles, and what people drop
if want('bed', 'bed_bway'):
    W2, H2 = 1024, 1536; y, x = np.mgrid[0:H2, 0:W2].astype('f4'); n1, n2 = noise(H2, W2, [(300, 1), (110, .7), (36, .5)], 401), noise(H2, W2, [(14, 1), (5, .8)], 402)
    for name_, tone_ in (('bed', rgb(.068, .064, .058)), ('bed_bway', rgb(.175, .152, .122))):
        if not want(name_): continue
        c = tone_[None, None] * (.55 + .7 * n1 + .35 * n2)[..., None]; c *= (1 + .35 * np.exp(-((x / W2 - .5) / .10) ** 2) * n2)[..., None]; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.default_rng(403)
        for _ in range(26):
            a, b = r.random() * W2, r.random() * H2; s = r.uniform(8, 24); t = r.uniform(0, 6.28); k = [(214, 210, 198), (188, 178, 158), (150, 40, 34), (60, 92, 130), (222, 196, 60), (120, 116, 108)][r.integers(0, 6)]; pts = [(a + math.cos(t + v) * s * w, b + math.sin(t + v) * s * w * .7) for v, w in ((0, 1), (1.4, r.uniform(.5, 1)), (3.1, 1), (4.6, r.uniform(.5, 1)))]; d.polygon([(px + 3, py + 4) for px, py in pts], fill=(0, 0, 0, 120)); d.polygon(pts, fill=(*[int(v * r.uniform(.45, .85)) for v in k], 235))
        save(name_, np.asarray(im).astype('f4') / 255)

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
PLAN = [l.split() for l in open(WHERE + '/union_sq.plan')]; SERVICE = [dict(zip(('train', 'letter', 'color', 'ring', 'ink', 'toward', 'bound', 'row', 'cars'), l[1:])) for l in PLAN if l and l[0] == 'service']
FACE = {s['letter']: (s['color'], s['ink']) for s in SERVICE}
def bullet(d, x, y, r, letter, diamond=False):
    c, ink = FACE[letter]; d.polygon([(x, y - r * 1.2), (x + r * 1.2, y), (x, y + r * 1.2), (x - r * 1.2, y)], fill=c) if diamond else d.ellipse((x - r, y - r, x + r, y + r), fill=c); d.text((x, y + r * .02), letter, font=font(r * 1.42), fill=ink, anchor='mm')
def arrow(d, x, y, r, way):
    if way == 'uturn': d.arc((x - r * .72, y - r * .85, x + r * .72, y + r * .55), 0, 180, fill='white', width=int(r * .26)); d.line((x + r * .72, y - r * .15, x + r * .72, y + r * .75), fill='white', width=int(r * .26)); d.line((x - r * .72, y - r * .15, x - r * .72, y + r * .35), fill='white', width=int(r * .26)); d.polygon([(x + r * .72, y + r * .95), (x + r * .34, y + r * .52), (x + r * 1.10, y + r * .52)], fill='white'); return
    a = {'up': 0, 'right': 90, 'down': 180, 'left': 270, 'up right': 45, 'up left': -45, 'down right': 135, 'down left': 225}[way] * math.pi / 180; c, s = math.cos(a), math.sin(a); t = lambda px, py: (x + (px * c - py * s) * r, y + (px * s + py * c) * r); d.line([t(0, 1), t(0, -.8)], fill='white', width=int(r * .26)); d.line([t(-.72, -.18), t(0, -.92), t(.72, -.18)], fill='white', width=int(r * .26), joint='curve')
def write(d, x, y, words, s):
    """Words, with any Exit at the start in its red box.  Returns where they end."""
    if words.startswith('Exit'): w = font(s).getlength('Exit'); d.rectangle((x, y - s * .60, x + w + s * .34, y + s * .56), fill=(184, 28, 24)); d.text((x + s * .17, y), 'Exit', font=font(s), fill='white', anchor='lm'); x += w + s * .34 + s * .22; words = words[4:].lstrip()
    chair = words.endswith(' @'); words = words[:-2] if chair else words
    d.text((x, y), words, font=font(s), fill=(242, 242, 238), anchor='lm'); x += font(s).getlength(words)
    if chair:   # the blue wheelchair square
        x += s * .22; d.rectangle((x, y - s * .58, x + s * 1.02, y + s * .58), fill=(14, 82, 170)); c, r = x + s * .51, s * .10
        d.ellipse((c - r, y - s * .50, c + r, y - s * .30), fill='white'); d.line((c, y - s * .28, c - s * .06, y + s * .02), fill='white', width=max(3, int(s * .09))); d.line((c - s * .06, y + s * .02, c + s * .30, y + s * .02), fill='white', width=max(3, int(s * .09))); d.line((c + s * .30, y + s * .02, c + s * .36, y + s * .38), fill='white', width=max(3, int(s * .09)))
        d.arc((c - s * .38, y - s * .12, c + s * .18, y + s * .50), 300, 190, fill='white', width=max(3, int(s * .09))); x += s * 1.02
    return x
def width(words, s): return font(s).getlength(words.removesuffix(' @')) + (s * .5 if words.startswith('Exit') else 0) + (s * 1.3 if words.endswith(' @') else 0)
def board(letters, words, way, side, plats=None, letters2=(), words2=''):
    warn = words.startswith('!'); W2, H2 = 1024, 192; im = Image.new('RGB', (W2, H2), (150, 22, 16) if warn else (15, 15, 16)); d = ImageDraw.Draw(im); d.rectangle((0, 12, W2, 15), fill=(232, 232, 228)); y, x, end = 104, 26, W2 - 26
    if way == 'both':   # left edge | right edge
        arrow(d, x + 40, y, 40, 'left'); arrow(d, end - 40, y, 40, 'right'); room = W2 / 2 - 120
        for q, L, w in ((-1, letters, words), (1, letters2, words2)):
            r = 40; s = 60
            while font(s).getlength(w) + len(L) * 2.3 * r + 14 > room and s > 30: s -= 2
            x0 = x + 98 if q < 0 else end - 98 - font(s).getlength(w) - len(L) * 2.3 * r - 14
            for l in L: bullet(d, x0 + r, y, r, l); x0 += 2.3 * r
            d.text((x0 + 8, y - 2), w, font=font(s), fill=(242, 242, 238), anchor='lm')
        d.line((W2 / 2, 40, W2 / 2, 168), fill=(90, 90, 90), width=3); return im
    if way and side == 'left': arrow(d, x + 48, y, 46, way); x += 130
    if way and side == 'right': arrow(d, end - 48, y, 46, way); end -= 130
    lines = words.lstrip('!').split('\n'); s = 92 if len(lines) == 1 else 68; r = 50
    while letters and r > 30 and max(width(w, s) for w in lines) + len(letters) * (2.64 * r) > end - x - 10: r -= 2
    if side == 'right' and way: x = max(x, end - len(letters) * 2.64 * r - 20 - max(width(w, s) for w in lines))
    for l in letters: bullet(d, x + r + 6, y, r, l); x += 2.64 * r
    x += 6 if letters else 0
    while max(width(w, s) for w in lines) > end - x: s -= 2
    for i, w in enumerate(lines): write(d, x, y - 3 + (i - (len(lines) - 1) / 2) * s * 1.10, w, s)
    return im
def long_board(w, items):
    """Drawn at its real shape and then squeezed into its place on the sheet, so nothing on a long sign comes out stretched."""
    H2 = 192; W2 = round(w / .45 * H2); back = {'blue': (16, 78, 150), 'red': (150, 22, 20)}.get(items[0]); items = items[1:] if back else items; im = Image.new('RGB', (W2, H2), back or (15, 15, 16)); d = ImageDraw.Draw(im); y = 100; back or d.rectangle((0, 12, W2, 15), fill=(232, 232, 228)); SP = 22
    WAY = {'^': 'up', 'v': 'down', '<': 'left', '>': 'right', '<^': 'up left', '^>': 'up right', 'v<': 'down left', 'v>': 'down right', 'uturn': 'uturn'}
    def size(t, k):
        if t == '|': return 0
        if t in WAY: return 96 * k
        if t in '@#': return 74 * k
        if t == 'Exit': return font(84 * k).getlength('Exit') + 30 * k
        if t.startswith('(('): return math.ceil(len(t[2:-2]) / 2) * 76 * k
        if t.startswith('('): return len(t[1:-1]) * 94 * k
        n = t.split('\n'); return max(font({1: 84, 2: 64}.get(len(n), 48) * k).getlength(l) for l in n)
    k = 1.
    while k > .4 and sum(size(t, k) for t in items) + SP * k * len(items) > W2 - 30: k -= .02
    spare = W2 - 30 - sum(size(t, k) for t in items) - SP * k * (len(items) - 1); push = items.count('|'); x = 15.
    for t in items:
        s = size(t, k); c = x + s / 2
        if t in WAY: arrow(d, c, y, 44 * k, WAY[t])
        elif t == '@': q = 36 * k; d.rectangle((c - q, y - q, c + q, y + q), fill=(14, 82, 170)); r = q * .2; d.ellipse((c - r * .9, y - q * .82, c + r * .5, y - q * .52), fill='white'); d.line((c - r * .2, y - q * .4, c - r * .2, y + q * .1, c + q * .4, y + q * .1, c + q * .55, y + q * .6), fill='white', width=max(2, int(6 * k))); d.arc((c - q * .62, y - q * .2, c + q * .32, y + q * .76), 20, 270, fill='white', width=max(2, int(6 * k)))
        elif t == '#':   # an elevator: three people in a box, and an arrow each way
            q = 36 * k; d.rectangle((c - q, y - q, c + q, y + q), fill='white'); d.rectangle((c - q * .86, y - q * .30, c + q * .86, y + q * .86), fill=(15, 15, 16)); [d.polygon([(c + g * q * .34, y - q * (.86 if g < 0 else .40)), (c + g * q * .34 - q * .22, y - q * (.44 if g < 0 else .82)), (c + g * q * .34 + q * .22, y - q * (.44 if g < 0 else .82))], fill=(15, 15, 16)) for g in (-1, 1)]
            for g in (-.52, 0, .52): d.ellipse((c + q * (g - .11), y - q * .20, c + q * (g + .11), y + q * .02), fill='white'); d.rectangle((c + q * (g - .15), y + q * .06, c + q * (g + .15), y + q * .74), fill='white')
        elif t == 'Exit': d.rectangle((x, y - 62 * k, x + s, y + 62 * k), fill=(184, 28, 24)); d.text((c, y), 'Exit', font=font(84 * k), fill='white', anchor='mm')
        elif t.startswith('(('):
            L = t[2:-2]; n = math.ceil(len(L) / 2); [bullet(d, x + (i % n + .5) * 76 * k, y + (-38 if i < n else 38) * k, 34 * k, l) for i, l in enumerate(L)]
        elif t.startswith('('): [bullet(d, x + (i + .5) * 94 * k, y, 42 * k, l) for i, l in enumerate(t[1:-1])]
        elif t != '|': n = t.split('\n'); f = {1: 84, 2: 64}.get(len(n), 48) * k; [d.text((x, y - 2 + (i - (len(n) - 1) / 2) * f * 1.08), l, font=font(f), fill=(242, 242, 238), anchor='lm') for i, l in enumerate(n)]
        x += s + SP * k + (spare / push if t == '|' and push and spare > 0 else 0)
    return im.resize((1024, 192), Image.LANCZOS)
if want('sign_board'):
    B = json.load(open(WHERE + '/boards.json')); S = Image.new('RGB', (4096, 12288), (15, 15, 16)); assert len(B) <= 256, len(B)
    for i, b in enumerate(B): S.paste(long_board(b[1], b[2]) if b[0] == 'long' else board(*b), (1024 * (i % 4), 192 * (i // 4)))
    a = np.asarray(S).astype('f4') / 255; q = noise(12288, 4096, [(300, 1), (60, .6)], 5); save('sign_board', a * (.88 + .12 * q[..., None]) + .012 * q[..., None])

# ---- the wall map, and the plate over the gap
if want('small'):
    Image.open(HERE + '/../map/nyc/wall.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(O + 'map.png')
    G = Image.new('RGB', (512, 1024), (92, 92, 88)); d = ImageDraw.Draw(G)
    for j in range(64):
        for i in range(32): x, y = i * 16 + 8, j * 16 + 8; s = 5; d.line((x - s, y - s * (1 if (i + j) % 2 else -1), x + s, y + s * (1 if (i + j) % 2 else -1)), fill=(58, 58, 56), width=3)
    T = Image.new('L', (1024, 512), 0); td = ImageDraw.Draw(T); [td.text((512, 196 + i * 60), w, font=font(50), fill=255, anchor='mm') for i, w in enumerate(('STAND CLEAR', 'OF MOVING', 'PLATFORM'))]; G.paste((206, 170, 20), (0, 0), T.rotate(90, expand=True).point(lambda v: int(v * .86))); save('gap', np.asarray(G).astype('f4') / 255)

# ---- up on the street at five past seven in the evening: the sidewalk, the road, the far side of it, the sky, and the iron round the stairs
if want('sidewalk'):   # 4.5 m each way, in five foot squares, and forty years of gum
    S = 1536; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S / 3; e = np.minimum(np.minimum(x % q, q - x % q), np.minimum(y % q, q - y % q)); r = np.random.default_rng(611); t = r.normal(0, 1, 9)[(np.floor(y / q) * 3 + np.floor(x / q)).astype(int)]
    n1, n2 = noise(S, S, [(420, 1), (130, .6), (40, .3)], 612), noise(S, S, [(9, 1), (3, .8)], 613); c = rgb(.47, .46, .445)[None, None] * ((.74 + .26 * n1 + .16 * n2) * (1 + .05 * t))[..., None]; c *= (1 - .55 * np.exp(-(e / 3.2) ** 2))[..., None]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(230): a, b = r.random(2) * S; s = r.uniform(4, 11); d.ellipse((a - s, b - s * r.uniform(.6, 1), a + s, b + s * r.uniform(.6, 1)), fill=(26, 25, 25, int(r.uniform(70, 190))))
    save('sidewalk', np.asarray(im).astype('f4') / 255)
if want('lawn'):   # what is left of the park's grass in December
    n1, n2 = noise(1024, 1024, [(300, 1), (90, .7), (30, .4)], 631), noise(1024, 1024, [(7, 1), (3, .9)], 632); save('lawn', (rgb(.115, .135, .060)[None, None] * (1 - n1)[..., None] + rgb(.165, .140, .085)[None, None] * n1[..., None]) * (.55 + .9 * n2)[..., None])
if want('road'):
    n1, n2 = noise(512, 512, [(200, 1), (60, .6)], 621), noise(512, 512, [(4, 1), (2, .8)], 622); save('road', rgb(.135, .135, .145)[None, None] * (.70 + .35 * n1 + .35 * n2)[..., None])
if want('sky'):   # deep blue over your head, pale where the sun has just gone
    y = np.linspace(0, 1, 256)[:, None, None]; save('sky', (rgb(.23, .33, .53) * (1 - y) + rgb(.60, .66, .74) * y).repeat(64, 1))
if want('street_front'):   # four different corners, stacked: shops, brick, modern, park edge
  BANDS = []
  for which in range(4):
      W2, H2 = 2048, 768; K = W2 / 48; r = np.random.default_rng(631 + which * 17); m = lambda v: v * K; t = np.linspace(0, 1, H2)[:, None, None]; A = (rgb(.40, .49, .64) * (1 - t) + rgb(.70, .72, .75) * t).repeat(W2, 1); yy, xx = np.mgrid[0:H2, 0:W2]
      LOTS = [[(7.6, 15.5, (92, 50, 42)), (6.0, 12.4, (112, 96, 80)), (9.0, 17.4, (74, 46, 40)), (5.4, 10.6, (104, 100, 97)), (7.4, 14.2, (104, 58, 46)), (6.6, 16.6, (86, 75, 67)), (6.0, 11.8, (80, 44, 38))], [(16,14,(88,58,44)),(16,15,(94,62,46)),(16,13,(82,54,42))], [(12,17,(70,76,86)),(12,18,(96,100,104)),(12,16,(60,68,80)),(12,17,(110,108,102))], [(12,9,(76,70,64)),(12,10,(84,76,68)),(12,9,(70,66,62)),(12,10,(88,80,72))]][which]; x = 0
      for w, tall, base in LOTS:   # brick, darker toward the street
          x0, x1, y0 = int(m(x)), int(m(x + w)), int(H2 - m(tall)); q = np.array(base) / 255 * .80; row = (yy[y0:, x0:x1] // 3); col = (xx[y0:, x0:x1] + row % 2 * 4) // 8; tone = 1 + .10 * np.random.default_rng(int(x * 10)).normal(0, 1, 4096)[(row * 61 + col) % 4096]; A[y0:, x0:x1] = q * tone[..., None] * (1.08 - .30 * np.linspace(0, 1, H2 - y0))[:, None, None]; A[y0:y0 + 20, x0:x1] *= .55; A[y0 + 20:y0 + 23, x0:x1] *= 1.5; x += w
      im = Image.fromarray((np.clip(A, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA'); x = 0
      SHOPS = [[('PIZZA', (126, 28, 24)), ('BOOKS', (24, 58, 44)), ('DELI GROCERY', (142, 100, 26)), ('SHOES', (30, 30, 34)), ('BAGELS', (28, 48, 92)), ('FLOWERS', (52, 78, 40)), ('RECORDS', (88, 28, 62))], [('CAFE',(60,44,30)),('MARKET',(34,64,54)),('BAKERY',(120,82,40))], [('FITNESS',(30,34,44)),('BANK',(24,44,74)),('HOTEL',(54,50,46)),('CAFE',(70,52,36))], [('KIOSK',(44,66,48)),('COFFEE',(74,56,38)),('NEWS',(40,46,58)),('FRUIT',(96,64,30))]][which]
      for (w, tall, base), (name, col) in zip(LOTS, SHOPS):
          x0, x1 = m(x), m(x + w); n = int((w - .8) / 1.75); step = (w - .6) / n; floors = [f for f in range(int((tall - 5.0) / 3.1) + 1) if H2 - m(4.6 + 3.1 * f + 1.75) > H2 - m(tall) + m(.6)]
          for f in floors:
              for j in range(n):
                  a, b = m(x + .3 + step * (j + .5) - .5), H2 - m(4.6 + 3.1 * f + 1.75); lit = r.random(); c = (206, 162, 100) if lit < .16 else (184, 172, 148) if lit < .24 else (78, 92, 112) if lit < .62 else (38, 44, 54); e = b + m(1.75)
                  d.rectangle((a - 3, b - 5, a + m(1.0) + 3, b), fill=(150, 136, 118, 150)); d.rectangle((a - 4, e, a + m(1.0) + 4, e + 4), fill=(150, 140, 126, 190)); d.rectangle((a, b, a + m(1.0), e), fill=c)
                  for v in range(int(e - b)): d.line((a, b + v, a + m(1.0), b + v), fill=(0, 0, 0, int(70 * v / (e - b))))
                  if lit < .24: d.rectangle((a, b, a + m(1.0), b + m(r.uniform(.2, 1.1))), fill=(120, 96, 66, 150))
                  if r.random() < .22: d.rectangle((a + 6, e - 15, a + 36, e + 3), fill=(132, 132, 128)); d.rectangle((a + 8, e - 12, a + 34, e), fill=(70, 70, 70))    # an air conditioner
                  d.rectangle((a, b, a + m(1.0), e), outline=(30, 26, 26), width=2); d.line((a, (b + e) / 2, a + m(1.0), (b + e) / 2), fill=(30, 26, 26), width=2)
          if w > 6.2:   # a fire escape down the front
              a, b = m(x + .3 + step * (n // 2) - .7), m(x + .3 + step * (n // 2) + 1.7)
              for f in floors:
                  g = H2 - m(4.35 + 3.1 * f); d.rectangle((a, g, b, g + 3), fill=(16, 15, 15)); d.line((a, g - m(.95), b, g - m(.95)), fill=(16, 15, 15), width=2); [d.line((a + (b - a) * k / 14, g - m(.95), a + (b - a) * k / 14, g), fill=(16, 15, 15), width=1) for k in range(15)]
                  if f: up = H2 - m(4.35 + 3.1 * (f - 1)); s, e = (a + 14, b - 30) if f % 2 else (b - 14, a + 30); [d.line((s + o, g, e + o, up), fill=(16, 15, 15), width=2) for o in (0, 9)]
          a, b, g = x0 + m(.30), x1 - m(.30), H2; d.rectangle((a, g - m(3.0), b, g), fill=(46, 38, 32))
          for v in range(int(m(3.0))): k = v / m(3.0); d.line((a, g - m(3.0) + v, b, g - m(3.0) + v), fill=tuple(int(q * (1 - .80 * k ** .8)) for q in (236, 206, 150)))
          for _ in range(int((b - a) / 5)): u = r.uniform(a + 4, b - 18); v = g - m(r.uniform(.5, 2.1)); q = r.uniform(.2, .8) * np.array([(200, 120, 70), (90, 110, 130), (180, 170, 150), (120, 60, 50), (90, 110, 70)][r.integers(0, 5)]); d.rectangle((u, v, u + r.uniform(4, 15), v + r.uniform(5, 18)), fill=tuple(int(k) for k in q))
          for _ in range(int(w / 2)): u = r.uniform(a + 10, b - 16); d.ellipse((u - 5, g - m(1.75), u + 5, g - m(1.50)), fill=(24, 20, 20)); d.rounded_rectangle((u - 9, g - m(1.5), u + 9, g), 5, fill=(26, 24, 28))   # people inside and going by
          for j in range(5): u = a + (b - a) * j / 4; d.line((u, g - m(3.0), u, g), fill=(22, 20, 20), width=5)
          d.rectangle((a - 5, g - m(3.72), b + 5, g - m(2.95)), fill=col); d.rectangle((a - 5, g - m(3.02), b + 5, g - m(2.95)), fill=(0, 0, 0, 120)); s = 25
          while font(s).getlength(name) > (b - a) * .7: s -= 2
          d.text(((a + b) / 2, g - m(3.35)), name, font=font(s), fill=(236, 228, 206), anchor='mm'); [d.ellipse((a + (b - a) * k / 5 - 3, g - m(3.98), a + (b - a) * k / 5 + 3, g - m(3.84)), fill=(255, 236, 190)) for k in range(6)]; x += w
      for u, c in ((3.8, (30, 32, 36)), (10.0, (206, 150, 24)), (16.9, (122, 126, 132)), (22.8, (40, 46, 66)), (29.6, (206, 150, 24)), (36.0, (150, 150, 152)), (42.6, (84, 26, 26))):   # parked cars, and two cabs
          a, g = m(u), H2 - 3; body = tuple(int(v * .62) for v in c); d.rounded_rectangle((a, g - m(.92), a + m(4.7), g - m(.28)), 12, fill=body); d.polygon([(a + m(.95), g - m(.88)), (a + m(1.65), g - m(1.44)), (a + m(3.25), g - m(1.44)), (a + m(3.95), g - m(.88))], fill=body); d.polygon([(a + m(1.18), g - m(.92)), (a + m(1.75), g - m(1.36)), (a + m(3.16), g - m(1.36)), (a + m(3.72), g - m(.92))], fill=(30, 36, 44)); d.line((a + m(2.45), g - m(1.4), a + m(2.45), g - m(.9)), fill=body, width=4); d.line((a + 6, g - m(.80), a + m(4.6), g - m(.80)), fill=(255, 255, 255, 60), width=2)
          for v in (.95, 3.75): d.ellipse((a + m(v) - 14, g - 27, a + m(v) + 14, g + 1), fill=(10, 10, 11)); d.ellipse((a + m(v) - 7, g - 20, a + m(v) + 7, g - 6), fill=(96, 96, 98))
          d.rectangle((a, g - m(.72), a + 6, g - m(.56)), fill=(230, 50, 36)); d.rectangle((a + m(4.58), g - m(.74), a + m(4.7), g - m(.56)), fill=(255, 244, 210))
          if c[0] > 200: d.rectangle((a + m(2.2), g - m(1.58), a + m(2.75), g - m(1.44)), fill=(255, 240, 190))
      for u in (1.6, 8.8, 21.9, 34.9, 41.7):   # street trees, thin this time of year
          a, g = m(u), H2; d.line((a, g, a + 2, g - m(3.6)), fill=(34, 28, 24), width=7)
          for _ in range(420): q, z = r.normal(0, m(.95)), r.normal(0, m(.95)); d.ellipse((a + q - 4, g - m(5.0) + z - 3, a + q + 4, g - m(5.0) + z + 3), fill=(int(r.uniform(30, 74)), int(r.uniform(48, 88)), int(r.uniform(26, 44)), 150))
      a = np.asarray(im).astype('f4') / 255; a = np.stack([blur(a[..., k], 1) for k in range(3)], -1); BANDS.append(a * (.86 + .20 * noise(H2, W2, [(120, 1), (14, .6), (3, .5)], 632 + which))[..., None])
  save('street_front', np.vstack(BANDS))
if want('entrance'):   # paint, the boards on the railing, and what faces you at the head of the stairs
    n = noise(240, 1024, [(120, 1), (30, .6), (6, .5)], 641); runs = noise(4, 1024, [(18, 1), (6, .7)], 642)[:1]; E = np.zeros((1536, 1024, 3), 'f4'); E[:240] = rgb(.105, .315, .235)[None, None] * (.74 + .36 * n + .12 * runs)[..., None]; E[240:330] = rgb(.045, .045, .048); E[250:330, 764:] = rgb(.21, .20, .19) * (.7 + .5 * noise(80, 260, [(30, 1), (6, .6)], 643))[..., None]
    im = Image.fromarray((np.clip(E, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); d.text((506, 288), 'Subway', font=font(50), fill=(240, 240, 236), anchor='mm')
    d.rectangle((0, 330, 1024, 902), fill=(15, 15, 16)); d.rectangle((0, 346, 1024, 350), fill=(232, 232, 228)); [d.text((40, 414 + 88 * k), w, font=font(84), fill=(242, 242, 238), anchor='lm') for k, w in enumerate(('14 Street-', 'Union Sq Station'))]   # 1.7 by .95 m
    for k, l in enumerate('NQRW456L'): bullet(d, 86 + k * 98, 604, 43, l)
    d.rectangle((40, 690, 104, 754), fill=(14, 82, 170)); d.ellipse((64, 698, 78, 712), fill='white'); d.line((70, 712, 68, 730), fill='white', width=6); d.line((68, 730, 86, 730), fill='white', width=6); d.line((86, 730, 91, 746), fill='white', width=6); d.arc((50, 716, 82, 750), 20, 270, fill='white', width=6)
    d.text((122, 722), 'Elevator', font=font(56), fill=(242, 242, 238), anchor='lm'); x = 122 + font(56).getlength('Elevator') + 20
    for l in 'NQRWL': bullet(d, x + 27, 722, 27, l); x += 60
    d.text((x + 10, 722), 'at 14 St', font=font(56), fill=(242, 242, 238), anchor='lm'); d.text((122, 794), '& 4 Av', font=font(56), fill=(242, 242, 238), anchor='lm')
    d.rectangle((0, 920, 1024, 1190), fill=(17, 17, 18)); d.rectangle((0, 932, 1024, 937), fill=(232, 232, 228)); d.text((44, 1058), 'Subway', font=font(190), fill=(242, 242, 238), anchor='lm')   # 1.6 by .42 m, on the outside of the railing
    d.rectangle((0, 1210, 1024, 1536), fill=(12, 12, 13)); a = np.asarray(im).astype('f4') / 255; save('entrance', a * (.93 + .07 * noise(1536, 1024, [(200, 1), (40, .6)], 644))[..., None])

# ---- what the trains say, one row for each service.  Pieces are named in cars.py
from cars import SIGNS, SIGN_W, SIGN_H
NYC = json.load(open(HERE + '/../map/nyc/subway.json')); STOP = {p['stop_id']: p['name'] for st in NYC['stations'] for p in st['parts']}
def dots(d, box, text, color, letter=None, pitch=4.6, back=(9, 9, 8)):
    """An LED sign: text drawn small with no smoothing, then every lit pixel becomes a dot."""
    x0, y0, w, h = box; d.rectangle((x0, y0, x0 + w, y0 + h), fill=back); W, H = int(w / pitch) - 2, int(h / pitch) - 2; m = Image.new('1', (W, H), 0); q = ImageDraw.Draw(m); q.fontmode = '1'; at = 1
    if letter: f = ImageFont.truetype(HV, int(H * 1.02), index=1); q.text((1, H / 2), letter, font=f, fill=1, anchor='lm'); at = int(f.getlength(letter)) + 5
    s = int(H * (.64 if letter else .98)); face = lambda s: ImageFont.truetype(HV, s, index=4)
    while face(s).getlength(text) > W - at - 1 and s > 8: s -= 1
    q.text((at + (W - at - face(s).getlength(text)) / 2, H / 2), text, font=face(s), fill=1, anchor='lm'); a = np.asarray(m); r = pitch * .43
    for yy, xx in np.argwhere(a): cx, cy = x0 + (xx + 1.5) * pitch, y0 + (yy + 1.5) * pitch; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
def stops(s):
    """Where this train goes from here, from the real timetable."""
    end = s['toward'].replace('_', ' ').split('-')[0]; best = []
    for v in NYC['services']:
        if v['id'].strip('<>') != s['letter']: continue
        for way in v['directions']:
            L = [STOP.get(x, '') for x in way['stops']]
            if '14 St-Union Sq' not in L: continue
            i = L.index('14 St-Union Sq'); ahead = L[i + 1:]
            if any(n.startswith(end) for n in ahead) and (not best or (s['ring'] == 'diamond') == (v['id'][0] == '<')): best = ahead
    return best
if want('car_sign'):
    rows = max(int(s['row']) for s in SERVICE) + 2; S = Image.new('RGB', (768, SIGN_H * 3 // 4 * rows), (112, 110, 105))
    for s in SERVICE:
        A = Image.new('RGB', (SIGN_W, SIGN_H), (150, 146, 138)); d = ImageDraw.Draw(A); to = s['toward'].replace('_', ' '); kind = s['cars']; rnd = np.random.default_rng(int(s['row']) + 50); dia = s['ring'] == 'diamond'; at = lambda n: SIGNS[n]; L = s['letter']
        number = str({'r160': rnd.integers(8400, 9900) if L == 'R' else rnd.integers(8101, 8312), 'r68': rnd.integers(5001, 5200), 'r142': rnd.integers(6301, 7180), 'r46': rnd.integers(5482, 6208)}[kind])
        x, y, w, h = at('side')
        if kind == 'r68':   # a roll sign: white words on black, and the letter in its color
            d.rectangle((x, y, x + w, y + h), fill=(16, 16, 17)); f = 74
            while font(f).getlength(to) > w - 190: f -= 2
            d.text((x + (w - 160) / 2, y + h / 2), to, font=font(f), fill=(236, 235, 228), anchor='mm'); d.line((x + w - 164, y + 8, x + w - 164, y + h - 8), fill=(120, 118, 112), width=8); bullet(d, x + w - 80, y + h / 2, 60, L, dia)
        else: dots(d, at('side'), to.upper(), (240, 210, 40) if kind == 'r46' else (255, 178, 30) if kind == 'r160' else (214, 236, 40), L)
        x, y, w, h = at('num'); d.rectangle((x, y, x + w, y + h), fill=(14, 14, 15)); d.text((x + w / 2, y + h / 2 + 4), number, font=font(148), fill=(240, 240, 234), anchor='mm')
        for n, t in (('hold', 'Do not hold doors'), ('lean', 'Do not lean on door')): x, y, w, h = at(n); d.rectangle((x, y, x + w, y + h), fill=(16, 16, 17)); d.rectangle((x + 6, y + 8, x + 38, y + h - 8), fill=(176, 26, 22)); d.text((x + 48, y + h / 2), t, font=font(27 if n == 'hold' else 26), fill=(238, 238, 232), anchor='lm')
        x, y, w, h = at('flag'); [d.rectangle((x, y + h * i / 13, x + w, y + h * (i + 1) / 13), fill=(178, 28, 44) if i % 2 == 0 else (240, 240, 236)) for i in range(13)]; d.rectangle((x, y, x + w * .42, y + h * 7 / 13), fill=(38, 48, 104)); [d.ellipse((x + 5 + i * 8.2 - 1.6, y + 6 + j * 8 - 1.6, x + 5 + i * 8.2 + 1.6, y + 6 + j * 8 + 1.6), fill=(240, 240, 240)) for i in range(9) for j in range(7)]
        x, y, w, h = at('ring'); d.rectangle((x, y, x + w, y + h), fill=(12, 12, 13))
        if kind in ('r68', 'r46'): bullet(d, x + w / 2, y + h / 2, w * .46, L, dia)
        else:   # red lights: a ring and the letter
            c, r = (x + w / 2, y + h / 2), w * .43; pts = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]]; m = Image.new('1', (26, 26), 0); q = ImageDraw.Draw(m); q.fontmode = '1'; q.text((13, 13), L, font=ImageFont.truetype(HV, 22, index=1), fill=1, anchor='mm')
            for a, b in pts + [(c[0] + (xx - 12.5) * 4.6, c[1] + (yy - 12.5) * 4.6) for yy, xx in np.argwhere(np.asarray(m))]: d.ellipse((a - 3.4, b - 3.4, a + 3.4, b + 3.4), fill=(255, 40, 60))
        x, y, w, h = at('disc'); d.ellipse((x + 2, y + 2, x + w - 2, y + h - 2), fill=(214, 212, 204)); d.ellipse((x + 62, y + 24, x + 138, y + 100), fill=(34, 62, 128)); d.text((x + 100, y + 62), 'NYC', font=font(34), fill=(240, 240, 236), anchor='mm'); [d.text((x + 100, y + 122 + 30 * i), t, font=font(27), fill=(34, 62, 128), anchor='mm') for i, t in enumerate(('New York City', 'Subway'))]
        x, y, w, h = at('map'); d.rectangle((x, y, x + w, y + h), fill=(238, 236, 228)); m = Image.open(HERE + '/../map/nyc/wall.png').convert('RGB'); A.paste(m.crop((200, 500, 1700, 500 + int(1500 * (h - 14) / (w - 14)))).resize((w - 14, h - 14), Image.LANCZOS), (x + 7, y + 7))
        x, y, w, h = at('rules'); d.rectangle((x, y, x + w, y + h), fill=(240, 238, 230)); d.rectangle((x, y, x + w, y + 40), fill=(28, 28, 32)); d.text((x + 16, y + 6), 'Riding with us', font=font(27), fill='white'); [d.text((x + 18, y + 48 + i * 29), t, font=font(23, 0), fill=(34, 34, 38)) for i, t in enumerate(('Offer your seat', 'Keep bags off seats', 'No smoking', 'Hold the rail'))]
        x, y, w, h = at('call'); d.rectangle((x, y, x + w, y + h), fill=(176, 26, 22)); d.text((x + w / 2, y + h / 2), 'HELP', font=font(26), fill='white', anchor='mm')
        x, y, w, h = at('strip'); d.rectangle((x, y, x + w, y + h), fill=(9, 9, 10)); bullet(d, x + 40, y + h / 2, 28, L, dia); nxt = stops(s)[:4] or [to]; col = FACE[L][0]; n = len(nxt) + 1; a, b = x + 104, x + w - 90; gap = (b - a) / max(1, n - 1); d.line((a, y + 24, b, y + 24), fill=col, width=7)
        for i, t in enumerate(['14 St-Union Sq', *nxt]):
            cx = a + gap * i; r = 11 if i == 0 else 7; d.ellipse((cx - r, y + 24 - r, cx + r, y + 24 + r), fill=(255, 196, 40) if i == 0 else (236, 236, 230)); f = 22
            while font(f).getlength(t) > (gap * .62 if i == 0 else min(gap * .74, 2 * (x + w - 6 - cx))) and f > 11: f -= 1
            d.text((a - 16 if i == 0 else cx, y + 56), t, font=font(f), fill=(255, 196, 40) if i == 0 else (222, 222, 216), anchor='lm' if i == 0 else 'mm')
        dots(d, at('hang'), f'{L}  TO {to.upper()}', (255, 52, 40), None, 3.0)
        x, y, w, h = at('stripe'); d.rectangle((x, y, x + w, y + h), fill=(150, 146, 138)); g = np.linspace(0, 1, w)
        for xx in range(0, w, 6):
            for yy in range(0, h, 6): r = 4.4 * (1 - xx / w) ** .7; d.ellipse((x + xx + 3 - r, y + yy + 3 - r, x + xx + 3 + r, y + yy + 3 + r), fill=(108, 30, 34))
        S.paste(A.resize((768, SIGN_H * 3 // 4), Image.LANCZOS), (0, SIGN_H * 3 // 4 * int(s['row'])))
    save('car_sign', np.asarray(S).astype('f4') / 255); S.resize((64, 720)).save(O + 'car_led.png')  # the lit ones share its picture in the game
if want('frame_leaves'):
    S = Image.new('RGBA', (512, 512), (52, 74, 42, 0)); d = ImageDraw.Draw(S); r = np.random.default_rng(801)
    for _ in range(900):
        a, b = r.normal(256, 105), r.normal(256, 105); s = r.uniform(7, 20); c = (int(r.uniform(34, 86)), int(r.uniform(62, 112)), int(r.uniform(30, 58)), 255); d.ellipse((a-s,b-s*.45,a+s,b+s*.45), fill=c)
    S.save(O + 'frame_leaves.png')
if want('step_paint'):
    i=Image.new('RGB',(512,128),(196,148,26)); d=ImageDraw.Draw(i); r=np.random.default_rng(8)
    for _ in range(900): x,y=r.normal(256,75),r.random()*128; d.ellipse((x-8,y-3,x+8,y+3),fill=(105,95,82))
    save('step_paint',np.asarray(i).astype('f4')/255)

if want('step_edge'):
    i=Image.new('RGB',(512,128),(30,31,32)); d=ImageDraw.Draw(i); r=np.random.default_rng(9)
    for x in range(-20,540,10): d.line((x,128,x+24,0),fill=(52,54,56),width=3); d.line((x+4,128,x+28,0),fill=(34,34,36),width=3)
    for _ in range(260): x=r.choice([r.normal(170,45),r.normal(342,45)]); y=r.random()*128; d.line((x,y,x+8,y-42),fill=(92,95,98),width=2)
    save('step_edge',np.asarray(i).astype('f4')/255)
if ONLY - OFFERED: sys.exit('nothing here is called ' + ' '.join(sorted(ONLY - OFFERED)))
