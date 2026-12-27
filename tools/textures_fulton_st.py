# Surfaces for Fulton St: four old stations that never agreed on anything, and the new concourse over them,
# every name starting fs_.
#   python3 tools/textures_fulton_st.py TEXTURE_DIR PLAN_DIR [names ...]
# PLAN_DIR holds fulton_st_boards.json, and fulton_st.plan when fulton_st.py has run for the plan. The signs
# and the car signs still come out when the plan is not there yet, because the boards alone say what they say
# and the services are the builder's own until a plan says better. The mosaic, the iridescent strip and the
# skylight are our own pictures in the manner of the place, never copies of the art that is really there.
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
O = os.path.abspath(sys.argv[1]) + '/'; WHERE = sys.argv[2]; ONLY = set(sys.argv[3:]); HERE = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(38)
os.makedirs(O, exist_ok=True)
HV = '/System/Library/Fonts/HelveticaNeue.ttc'; TIMES = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
font = lambda s, i=1: ImageFont.truetype(HV, int(s), index=i)
want = lambda *n: not ONLY or ONLY & set(n)
rgb = lambda *c: np.array(c, 'f4')
I8 = lambda c: tuple(int(v * 255) for v in c)
def blur(a, r):
    a = a.astype('f4'); k = max(1, int(round(r)))
    for ax in (0, 1):
        for _ in range(3): a = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
    return a
def noise(h, w, scales, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4')
    for s, a in scales:
        n = r.random((max(2, h // s), max(2, w // s))).astype('f4'); n = np.pad(n, ((0, 1), (0, 1)), 'wrap'); o += a * np.asarray(Image.fromarray(n, 'F').resize((w, h), Image.BICUBIC))
    o -= o.min(); return o / max(o.max(), 1e-6)
def save(n, c): Image.fromarray(np.clip(c * 255 + R.normal(0, .6, c.shape), 0, 255).astype('u1')).save(O + n + '.png', compress_level=1); print(n, flush=True)
def normal(n, h, k=1.0):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.stack([-gx, gy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype('u1')).save(O + n + '_n.png', compress_level=1)
def flat_normal(n, w=64, h=64): Image.new('RGB', (w, h), (128, 128, 255)).save(O + n + '_n.png', compress_level=1)

# ---- walls, 4.5 m by 3.05 m, the bay the kit's wall() and upright() expect. Heights are metres off the floor.
# The halls here get 2.7 to 3.4 m and the tall round hall is cut at 3.02 before a plain course takes over, so
# no band below sits where a ceiling would eat it.
W, H, ACROSS, TALL = 2048, 1388, 4.5, 3.05
PURPLE, SLATE, TEAL, GOLD, CREAM, GREEN, BROWN, NAVY = rgb(.23, .21, .27), rgb(.13, .22, .25), rgb(.10, .30, .31), rgb(.70, .54, .24), rgb(.84, .79, .66), rgb(.20, .32, .18), rgb(.30, .17, .10), rgb(.07, .13, .28)
def tiles(tw, th, base, seed, half=True, line=.0016, tone=.016):
    y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Z = x / W * ACROSS, TALL - y / H * TALL; row = np.floor(Z / th); xo = (X + (row % 2) * tw / 2 * half) % ACROSS; col = np.floor(xo / tw + 1e-4); e = np.minimum(np.minimum(xo - col * tw, tw - xo + col * tw), np.minimum(Z - row * th, th - Z + row * th))
    glaze = np.clip((e - line) / .0016, 0, 1); r = np.random.default_rng(seed); tid = (row * 47 + col).astype(int) % 2003; t = r.normal(0, 1, 2003)[tid]; c = base[None, None] * (1 + tone * t)[..., None]; c[r.random(2003)[tid] < .008] *= .90; return X, Z, c, glaze, t
def age(c, glaze, X, Z, seed, grime=.35):
    n1 = noise(H, W, [(700, 1), (240, .6), (70, .35), (20, .2)], seed + 1); n2 = noise(H, W, [(34, 1), (10, .7), (4, .4)], seed + 2); c = c * glaze[..., None] + rgb(.62, .60, .54) * (.72 + .42 * n2[..., None]) * (1 - glaze[..., None])
    run = blur(np.where(noise(4, W, [(60, 1), (14, .8)], seed + 5)[:1] > .72, 1., 0.).repeat(H, 0) * np.clip((TALL - .5 - Z) * .9, 0, 1) * np.clip((Z - .2) * .8, 0, 1), 5)
    dirt = np.clip(n1 * 1.25 - .48, 0, 1) * .36 + run * .28 * n1 + np.clip(.45 - Z, 0, 1) * .55 * (.4 + .7 * n2) + np.clip(Z - 2.75, 0, 1) * 1.3 * n1; return c * (1 - np.clip(dirt * grime, 0, .8)[..., None] * rgb(.60, .70, .88))
def px(x, z): return x / ACROSS * W, (TALL - z) / TALL * H
def keep(g, lo, hi, x0=0., x1=ACROSS):
    # What is painted over the tile is not tile, so the joints under it may not show through in age().
    a, b = px(x0, hi); e, f = px(x1, lo); g[max(0, int(b)):int(f) + 1, max(0, int(a)):int(e) + 1] = 1
def picture(im, x0, z0, wide, tall, paint, q=9, g=None):
    """A mosaic picture in the wall: paint draws it big, then it is cut into tiles."""
    a, b = px(x0, z0 + tall); e, f = px(x0 + wide, z0); w, h = int(e - a), int(f - b); t = Image.new('RGBA', (w, h)); paint(ImageDraw.Draw(t), w, h)
    t = np.asarray(t.resize((max(1, w // q), max(1, h // q)), Image.BOX).resize((w, h), Image.NEAREST)).copy(); t[..., 3] = np.where(t[..., 3] > 120, 255, 0)
    y, x = np.mgrid[0:h, 0:w]; t[((x % q == 0) | (y % q == 0)) & (t[..., 3] > 0)] = (96, 90, 78, 255)
    if g is not None: q2 = g[int(b):int(b) + h, int(a):int(a) + w]; q2[t[..., 3] > 0] = 1
    t = Image.fromarray(t, 'RGBA'); im.paste(t, (int(a), int(b)), t)
def warning(im, lo=0., hi=.28):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, lo + .04), *px(ACROSS, lo)), fill=(16, 15, 14))
    for i in range(-2, 30):
        x = i * .1875; d.polygon([px(x, lo + .04), px(x + .1875, lo + .04), px(x + .32, hi), px(x + .13, hi)], fill=(156, 30, 26) if i % 2 else (206, 202, 192))
    d.rectangle((*px(0, hi + .015), *px(ACROSS, hi)), fill=(30, 30, 30))
def baseboard(im, c=(52, 54, 56), top=.16):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, top), *px(ACROSS, 0)), fill=c); d.rectangle((*px(0, top + .008), *px(ACROSS, top)), fill=tuple(int(v * .55) for v in c))
def wall(name, tw, th, base, seed, dress, grime=.35, half=True):
    if not want(name): return
    X, Z, c, g, t = tiles(tw, th, base, seed, half); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); dress(im, g); normal(name, blur(g, 1.1) + t * .010 * g, 1.6); save(name, age(np.asarray(im).astype('f4') / 255, g, X, Z, seed, grime))
def key(d, w, y, h, ink, count=18):
    """A Greek key. Each spiral overlaps the next, which is what makes it a key and not a row of boxes."""
    step = w / count; u = step / .70; pts = [(0, .78), (.78, .78), (.78, .08), (.08, .08), (.08, .60), (.60, .60), (.60, .26), (.26, .26), (.26, .43), (.43, .43)]
    for i in range(-1, count + 1): d.line([(i * step + a * u, y + b * h) for a, b in pts], fill=ink, width=max(3, int(h * .11)), joint='curve')
def frame_f(d, cx, cy, w, h, back, edge=GOLD, ink=CREAM):
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=I8(edge)); d.rectangle((cx - w / 2 + 8, cy - h / 2 + 8, cx + w / 2 - 8, cy + h / 2 - 8), fill=I8(back))
    d.rectangle((cx - w / 2 + 18, cy - h / 2 + 18, cx + w / 2 - 18, cy + h / 2 - 18), outline=I8(ink), width=3)
    d.text((cx, cy), 'F', font=ImageFont.truetype(TIMES, int(h * .68)), fill=I8(ink), anchor='mm')
def diamonds(d, w, cy, h, cols, count=6):
    for i in range(count + 1):
        cx = i * w / count
        for s, c in ((1, cols[0]), (.66, cols[1]), (.34, cols[2])): d.polygon([(cx, cy - h * s / 2), (cx + h * .34 * s, cy), (cx, cy + h * s / 2), (cx - h * .34 * s, cy)], fill=I8(c))
def marble(w, h, seed, dark=1.):
    """Pink stone with the veins running through it, not painted on it."""
    n = noise(h, w, [(420, 1), (150, .65), (46, .35)], seed); m = noise(h, w, [(90, 1), (30, .6), (10, .35)], seed + 3)
    vein = np.exp(-((np.sin((n * 5.2 + m * 1.7) * math.pi)) / .10) ** 2); vein2 = np.exp(-((np.sin((n * 2.3 - m * 2.6 + .4) * math.pi)) / .07) ** 2)
    c = rgb(.76, .62, .56)[None, None] * dark * (.86 + .20 * n + .06 * m)[..., None]
    c = c * (1 - vein[..., None] * .52 * rgb(.72, .92, 1.)) + rgb(.36, .24, .20)[None, None] * vein[..., None] * .30
    return Image.fromarray((np.clip(c * (1 - vein2[..., None] * .34) + vein2[..., None] * .10, 0, 1) * 255).astype('u1'))
def vents(im, z=.18, top=.52):
    d = ImageDraw.Draw(im)
    for cx in (.75, 2.25, 3.75):
        a, b = px(cx - .27, top); e, f = px(cx + .27, z); d.rectangle((a - 6, b - 6, e + 6, f + 6), fill=(74, 56, 34)); d.rectangle((a, b, e, f), fill=(40, 30, 20))
        for y in np.linspace(b + 12, f - 12, 7): d.line((a + 10, y, e - 10, y), fill=(128, 100, 60), width=7); d.line((a + 10, y + 6, e - 10, y + 6), fill=(24, 18, 12), width=4)

# The A C is the plain one: square white tile, a purple band two tiles high with a dark course over and
# under it, and FULTON in black tile just below. No mosaic anywhere. It was built to be read at speed.
def dress_ac(im, g):
    d = ImageDraw.Draw(im); r = np.random.default_rng(13)
    for lo, hi, c in ((2.58, 2.62, (24, 24, 30)), (2.92, 2.96, (24, 24, 30))): d.rectangle((*px(0, hi), *px(ACROSS, lo)), fill=c)
    for i in range(30):
        for j in range(2):
            c = np.array(I8(PURPLE), 'f4') * r.normal(1, .09); a, b = px(i * .15, 2.62 + (j + 1) * .15); e, f = px((i + 1) * .15, 2.62 + j * .15)
            d.rectangle((a + 2, b + 2, e - 2, f - 2), fill=tuple(int(v) for v in np.clip(c, 0, 255)))
    for i, ch in enumerate('FULTON'):
        x = 2.25 + (i - 3) * .21; a, b = px(x, 2.50); e, f = px(x + .20, 2.28); d.rectangle((a, b, e, f), fill=(18, 18, 22))
        d.text(((a + e) / 2, (b + f) / 2), ch, font=font(76), fill=(236, 234, 226), anchor='mm')
    keep(g, 2.26, 2.98); warning(im, 0, .24); keep(g, 0, .26)
wall('fs_ac_wall', .15, .15, rgb(.86, .86, .83), 11, dress_ac, .40, False)
# The 2 3 keep their mosaic up behind the girders, where nobody quite sees it, and a hard red and white
# stripe along the track. The island is narrow, so the wall people look at is mostly this white and that stripe.
def dress_william(im, g):
    def frieze(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(rgb(.45, .36, .16))); d.rectangle((0, 0, w, 9), fill=I8(BROWN)); d.rectangle((0, h - 9, w, h), fill=I8(BROWN))
        key(d, w, 14, h - 28, I8(TEAL), 15); frame_f(d, w / 2, h / 2, h * 1.15, h * .86, SLATE)
    picture(im, 0, 2.58, ACROSS, .34, frieze); d = ImageDraw.Draw(im); d.rectangle((*px(0, 2.58), *px(ACROSS, 2.45)), fill=(26, 27, 30))
    keep(g, 2.43, 2.94); warning(im, 0, .38); keep(g, 0, .40)
wall('fs_william_wall', .15, .15, rgb(.85, .84, .80), 23, dress_william, .42, False)
# The 4 5 are the old ones and they look it: pink marble to waist height with bronze vents in it, white
# brick tile over that, a green Greek key frieze, and a marble pilaster with an F on it in every bay. The
# pilaster sits on the seam between bays, so it comes back together where the wall repeats and the name
# tablet the builder hangs in the middle of a bay never covers it.
def dress_lex(im, g):
    def frieze(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(GREEN)); d.rectangle((0, 0, w, 8), fill=I8(BROWN)); d.rectangle((0, h - 8, w, h), fill=I8(BROWN))
        key(d, w, 12, h - 24, I8(GOLD), 18)
    picture(im, 0, 2.66, ACROSS, .32, frieze)
    stone = marble(W, int(px(0, 0)[1] - px(0, 1.06)[1]), 31, .72); im.paste(stone, (0, int(px(0, 1.06)[1])))
    d = ImageDraw.Draw(im); d.rectangle((*px(0, 1.12), *px(ACROSS, 1.06)), fill=(96, 74, 62)); d.rectangle((*px(0, 1.06), *px(ACROSS, 1.03)), fill=(58, 44, 38))
    for x in np.arange(0, ACROSS + .1, .75): a, _ = px(x, 1); d.line((a, px(0, 1.03)[1], a, H), fill=(84, 66, 58), width=3)
    vents(im)
    for cx in (0., ACROSS):
        a, b = px(cx - .31, 2.14); e, f = px(cx + .31, 0); im.paste(marble(int(e - a), int(f - b), 37), (int(a), int(b))); d = ImageDraw.Draw(im)
        for x in (cx - .31, cx + .31): q, _ = px(x, 1); d.line((q, px(0, 2.14)[1], q, H), fill=(70, 54, 46), width=6)
        d.rectangle((*px(cx - .36, 2.14), *px(cx + .36, 2.06)), fill=(110, 88, 74))
        def plaque(dd, w, h): dd.rectangle((0, 0, w, h), fill=I8(GREEN)); frame_f(dd, w / 2, h / 2, w * .72, h * .82, NAVY, GOLD, CREAM)
        picture(im, cx - .38, 2.14, .76, .50, plaque)
    keep(g, 0, 1.14); keep(g, 2.12, 3.0); keep(g, 0, 2.16, 0, .34); keep(g, 0, 2.16, ACROSS - .34, ACROSS)
wall('fs_lex_wall', .30, .10, rgb(.87, .86, .82), 31, dress_lex, .34)
# The J Z wear the widest band in the station, slate and teal with diamonds and an F in it and a Greek key
# over the top, on white square tile that goes clean down to a dark base. No warning stripe: these are side
# platforms, and the wall across the track is white all the way down too.
def dress_jz(im, g):
    def band_(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(BROWN)); d.rectangle((0, 6, w, h * .38), fill=I8(rgb(.42, .34, .15)))
        key(d, w, 10, h * .38 - 16, I8(SLATE), 18); d.rectangle((0, h * .40, w, h - 6), fill=I8(SLATE))
        diamonds(d, w, h * .70, h * .52, (GOLD, TEAL, CREAM), 6); frame_f(d, w / 2, h * .70, h * .72, h * .54, rgb(.10, .20, .23))
    picture(im, 0, 2.14, ACROSS, .66, band_); keep(g, 2.12, 2.82); baseboard(im, (42, 46, 48), .18); keep(g, 0, .20)
wall('fs_jz_wall', .15, .15, rgb(.87, .87, .84), 41, dress_jz, .30, False)

def strip(im, lo, hi, seed, iridescent=True):
    """The long lit strip at hand height, in a stainless frame. Panels change color along it the way the
    glass does when you walk past it, so a bay never comes out one flat pastel."""
    d = ImageDraw.Draw(im); a, b = px(0, hi + .035); e, f = px(ACROSS, lo - .035); d.rectangle((a, b, e, f), fill=(128, 132, 136))
    w, h = W, int(px(0, lo)[1] - px(0, hi)[1]); x = np.linspace(0, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    stops = np.array([[.20, .42, .86], [.10, .72, .86], [.62, .86, .80], [.96, .86, .66], [.90, .58, .72], [.34, .40, .88]], 'f4') if iridescent else np.array([[.66, .74, .78], [.76, .82, .84], [.60, .70, .76], [.80, .84, .84]], 'f4')
    panel = np.minimum((x * 6).astype(int), 5); order = np.array([0, 1, 4, 2, 5, 3]) if iridescent else np.array([0, 1, 2, 3, 1, 0])
    c = stops[order[panel]] * (1 - (x * 6 % 1)[..., None] * .18) + stops[order[(panel + 1) % 6]] * (x * 6 % 1)[..., None] * .18
    c = c * (.82 + .20 * np.exp(-((y - .42) / .34) ** 2))[..., None] * (.94 + .08 * noise(h, w, [(180, 1), (44, .5)], seed))[..., None]
    im.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')), (0, int(px(0, hi)[1]))); d = ImageDraw.Draw(im)
    for q in np.arange(0, ACROSS + .1, .75): a, _ = px(q, 1); d.line((a, px(0, hi + .035)[1], a, px(0, lo - .035)[1]), fill=(96, 100, 104), width=5)
# The A C mezzanine is not old at all. It is white narrow brick, the iridescent strip running the length
# of it, and a dark ceiling. Painting it cream and grimy would lose the one place you can tell at a glance.
def dress_mezz(im, g): strip(im, 1.12, 1.48, 53); keep(g, 1.07, 1.53); baseboard(im, (48, 50, 54), .14); keep(g, 0, .16)
wall('fs_mezz_wall', .30, .075, rgb(.88, .88, .86), 53, dress_mezz, .13)
def dress_hall(im, g):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, 2.42), *px(ACROSS, 2.28)), fill=(34, 52, 56)); d.rectangle((*px(0, 2.46), *px(ACROSS, 2.42)), fill=(28, 30, 30)); d.rectangle((*px(0, 2.28), *px(ACROSS, 2.24)), fill=(28, 30, 30))
    keep(g, 2.22, 2.48); baseboard(im, (56, 54, 50), .20); keep(g, 0, .22)
wall('fs_hall_wall', .30, .10, rgb(.84, .82, .77), 59, dress_hall, .28)
def dress_jz_hall(im, g):
    def band_(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(BROWN)); d.rectangle((0, 6, w, h * .36), fill=I8(rgb(.42, .34, .15)))
        key(d, w, 10, h * .36 - 14, I8(SLATE), 18); d.rectangle((0, h * .38, w, h - 6), fill=I8(SLATE)); diamonds(d, w, h * .69, h * .50, (GOLD, TEAL, CREAM), 6)
    picture(im, 0, 2.22, ACROSS, .52, band_); keep(g, 2.20, 2.76); baseboard(im, (42, 46, 48), .18); keep(g, 0, .20)
wall('fs_jz_hall_wall', .15, .15, rgb(.87, .86, .83), 67, dress_jz_hall, .24, False)
def steamer(d, w, h):
    """Our own arched tile panel: a paddle steamer on the river with the city behind it, in a buff frame.
    The real walls have pictures like this and none of them is this one."""
    arch = lambda inset, c: (d.pieslice((inset, inset, w - inset, inset + (w - 2 * inset)), 180, 360, fill=c), d.rectangle((inset, inset + (w - 2 * inset) / 2, w - inset, h - inset), fill=c))
    arch(6, (146, 108, 62)); arch(30, (196, 162, 96)); arch(52, (122, 92, 54)); arch(72, (206, 196, 168))
    for a in range(180, 361, 10):
        cx, cy = w / 2 + (w / 2 - 42) * math.cos(math.radians(a)), 42 + (w - 84) / 2 + (w / 2 - 42) * math.sin(math.radians(a)); d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(84, 96, 84) if a % 20 else (150, 70, 52))
    x0, x1, top, bot = 72, w - 72, 72, h - 72; sea = bot - h * .20
    d.rectangle((x0, top + (x1 - x0) / 2, x1, bot), fill=(206, 196, 168))
    d.pieslice((x0, top, x1, top + (x1 - x0)), 180, 360, fill=(150, 178, 196)); d.rectangle((x0, top + (x1 - x0) / 2, x1, sea), fill=(196, 196, 178))
    for cx, cy, s in ((.24, .30, 1.), (.58, .20, .8), (.82, .34, .7)):
        for o, r in ((-46, 30), (0, 40), (48, 28)): d.ellipse((w * cx + o * s - r * s, h * cy - r * .62 * s, w * cx + o * s + r * s, h * cy + r * .62 * s), fill=(238, 232, 216))
    for i, (a, hh) in enumerate(zip(np.linspace(x0 + 8, x1 - 60, 11), (54, 86, 66, 108, 74, 92, 60, 100, 70, 84, 58))):
        d.rectangle((a, sea - hh, a + 42, sea), fill=(108, 104, 106) if i % 2 else (128, 116, 104)); d.polygon([(a, sea - hh), (a + 21, sea - hh - 18), (a + 42, sea - hh)], fill=(84, 78, 80))
    d.rectangle((x0, sea, x1, bot), fill=(54, 96, 112))
    for j in range(4):
        y = sea + 14 + j * (bot - sea) / 4
        for i in range(14): a = x0 + i * (x1 - x0) / 14 + (j % 2) * 22; d.arc((a, y - 10, a + 52, y + 12), 180, 360, fill=(190, 212, 208), width=5)
    cx, hull = w / 2, sea - 6
    d.polygon([(cx - w * .34, hull - 44), (cx + w * .30, hull - 44), (cx + w * .36, hull - 66), (cx + w * .24, hull), (cx - w * .26, hull)], fill=(38, 36, 42))
    d.rectangle((cx - w * .27, hull - 104, cx + w * .20, hull - 44), fill=(240, 234, 220)); d.rectangle((cx - w * .29, hull - 116, cx + w * .22, hull - 102), fill=(52, 50, 56))
    for a in np.linspace(cx - w * .24, cx + w * .15, 9): d.rectangle((a, hull - 92, a + 20, hull - 60), fill=(44, 62, 84)); d.rectangle((a, hull - 34, a + 16, hull - 18), fill=(226, 196, 120))
    for a in (cx - w * .10, cx + w * .04):
        d.rectangle((a - 15, hull - 208, a + 15, hull - 112), fill=(44, 42, 48)); d.rectangle((a - 19, hull - 222, a + 19, hull - 204), fill=(150, 58, 44))
        for j in range(5): d.ellipse((a - 12 - j * 30, hull - 238 - j * 17, a + 44 - j * 30, hull - 202 - j * 17), fill=(226, 222, 210))
    d.line((cx + w * .20, hull - 104, cx + w * .20, hull - 226), fill=(52, 46, 42), width=6); d.line((cx + w * .20, hull - 226, cx + w * .35, hull - 66), fill=(70, 64, 58), width=3); d.line((cx + w * .20, hull - 226, cx - w * .05, hull - 112), fill=(70, 64, 58), width=3)
    d.polygon([(cx + w * .20, hull - 226), (cx + w * .30, hull - 212), (cx + w * .20, hull - 198)], fill=(170, 52, 44))
    d.ellipse((cx - 8, hull - 104, cx + 112, hull + 16), fill=(128, 52, 42)); d.ellipse((cx + 8, hull - 88, cx + 96, hull), fill=(206, 196, 168))
    for a in range(0, 360, 30): d.line((cx + 52, hull - 44, cx + 52 + 54 * math.cos(math.radians(a)), hull - 44 + 54 * math.sin(math.radians(a))), fill=(128, 52, 42), width=7)
    d.rectangle((x0, bot - 8, x1, bot), fill=(122, 92, 54))
def brick_pier(im, cx, wide=.72):
    d = ImageDraw.Draw(im); r = np.random.default_rng(79); a, b = px(cx - wide / 2, 3.05); e, f = px(cx + wide / 2, 0); d.rectangle((a, b, e, f), fill=(112, 96, 84))
    for j in range(42):
        z = j * .075
        for i in range(4):
            x = cx - wide / 2 + ((i + (j % 2) * .5) * .22) % wide; c = np.array([128, 74, 62], 'f4') * r.normal(1, .13)
            q, t = px(x, z + .068); u, v = px(min(cx + wide / 2, x + .205), z + .006); d.rectangle((q, t, u, v), fill=tuple(int(v2) for v2 in np.clip(c, 0, 255)))
    for x in (cx - wide / 2, cx + wide / 2): q, _ = px(x, 1); d.line((q, 0, q, H), fill=(70, 52, 46), width=6)
# The William St end has to do two true things with one wall, because the builder gives the passage and
# the mezzanine the same name. Arched ship panels hang over the escalators there, and the mezzanine past
# them is low white tile with red brick piers. Both are in the bay, and a builder that splits the rooms
# later can split this too.
def dress_william_hall(im, g):
    picture(im, 1.15, .96, 2.20, 1.66, steamer, 13, g)
    for cx in (0., ACROSS): brick_pier(im, cx)
    keep(g, 0, 3.05, 0, .38); keep(g, 0, 3.05, ACROSS - .38, ACROSS); baseboard(im, (46, 48, 50), .16); keep(g, 0, .18)
wall('fs_william_hall_wall', .30, .075, rgb(.85, .86, .84), 61, dress_william_hall, .24)
def dress_lex_hall(im, g):
    def frieze(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(GREEN)); d.rectangle((0, 0, w, 8), fill=I8(BROWN)); d.rectangle((0, h - 8, w, h), fill=I8(BROWN)); key(d, w, 12, h - 24, I8(GOLD), 18)
    picture(im, 0, 2.48, ACROSS, .30, frieze)
    im.paste(marble(W, int(H - px(0, .86)[1]), 73, .76), (0, int(px(0, .86)[1]))); d = ImageDraw.Draw(im)
    d.rectangle((*px(0, .92), *px(ACROSS, .86)), fill=(96, 74, 62))
    for x in np.arange(0, ACROSS + .1, .75): a, _ = px(x, 1); d.line((a, px(0, .86)[1], a, H), fill=(84, 66, 58), width=3)
    vents(im, .16, .46); keep(g, 0, .94); keep(g, 2.46, 2.80)
wall('fs_lex_hall_wall', .30, .10, rgb(.86, .85, .81), 71, dress_lex_hall, .26)
def brushed(w, h, seed, base):
    """Stainless panels: the grain runs sideways, and it is clean because somebody is paid to keep it that way."""
    rows = np.random.default_rng(seed).normal(0, 1, (h, 1)).astype('f4'); rows = np.cumsum(rows, 0); rows = (rows - rows.min()) / max(rows.max() - rows.min(), 1e-6)
    n = noise(h, w, [(600, 1), (160, .5)], seed + 1); fine = np.random.default_rng(seed + 2).normal(0, 1, (h, 64)).astype('f4')
    fine = np.asarray(Image.fromarray(fine, 'F').resize((w, h), Image.BILINEAR))
    return base[None, None] * (.86 + .13 * rows + .10 * n + .035 * fine)[..., None]
def dress_center(im, g):
    c = brushed(W, H, 83, rgb(.56, .55, .54)); u = (np.arange(W)[None, :] / W * ACROSS % 1.5) / 1.5; c = c * (.90 + .16 * np.sin(math.pi * u))[..., None]
    im.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')), (0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((*px(0, 3.05), *px(ACROSS, 2.72)), fill=(54, 58, 64))   # the dark band the signs hang in front of
    for z in (1.02, 2.06, 2.72): d.line((*px(0, z), *px(ACROSS, z)), fill=(70, 74, 80), width=5); d.line((*px(0, z - .012), *px(ACROSS, z - .012)), fill=(196, 200, 204), width=2)
    for x in (0, 1.5, 3.0, 4.5):
        a, _ = px(x, 1); d.line((a, px(0, 2.72)[1], a, H), fill=(70, 74, 80), width=6); d.line((a + 5, px(0, 2.72)[1], a + 5, H), fill=(196, 200, 204), width=2)
    for x in (.75, 2.25, 3.75):   # a round light in the middle of each panel, low and small the way they are
        a, b = px(x, 2.38); d.ellipse((a - 17, b - 17, a + 17, b + 17), fill=(70, 74, 80)); d.ellipse((a - 12, b - 12, a + 12, b + 12), fill=(246, 242, 226))
    keep(g, 0, 3.05); baseboard(im, (36, 38, 42), .12)
wall('fs_center_wall', .30, .15, rgb(.62, .64, .67), 83, dress_center, .05, False)
def dress_dey(im, g):
    strip(im, 1.22, 1.50, 89, False); keep(g, 1.17, 1.55)
    im.paste(Image.fromarray((np.clip(brushed(W, int(H - px(0, .34)[1]), 91, rgb(.56, .58, .61)), 0, 1) * 255).astype('u1')), (0, int(px(0, .34)[1])))
    d = ImageDraw.Draw(im); d.rectangle((*px(0, .37), *px(ACROSS, .34)), fill=(72, 76, 82))
    for x in (0, 1.5, 3.0, 4.5): a, _ = px(x, 1); d.line((a, px(0, .34)[1], a, H), fill=(72, 76, 82), width=5)
    keep(g, 0, .39)
wall('fs_dey_wall', .30, .15, rgb(.62, .63, .64), 89, dress_dey, .08)

# ---- floors, 4.5 m each way, and ceilings, 3 m each way. The platforms are dark worn tile and the new
# concourse is dark granite in big slabs. Both are dark. The difference is the size of the pieces and how
# much has been ground into them, and that is enough to tell them apart under your feet.
def floor(name, base, seed, tile=.30, speck=.05, gum=90):
    if not want(name): return
    S = 1536; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S * tile / 4.5; u, v = x % q, y % q; n = int(round(S / q)); tid = (np.floor(y / q) * n + np.floor(x / q)).astype(int) % (n * n); r = np.random.default_rng(seed); t = r.normal(0, 1, n * n); e = np.minimum(np.minimum(u, q - u), np.minimum(v, q - v)); g = np.clip((e - 1.4) / 1.4, 0, 1); c = base * (1 + .035 * t[tid])[..., None]
    n1, n2 = noise(S, S, [(600, 1), (200, .7), (70, .4)], seed + 1), noise(S, S, [(28, 1), (9, .8), (4, .5)], seed + 2); sp = r.random((S, S)).astype('f4'); c = c + ((sp > .96) * speck - (sp < .06) * speck * 1.2)[..., None]; c = c * (.78 + .28 * n1 + .10 * n2)[..., None]; c = c * g[..., None] + base * .40 * (.7 + .6 * n2)[..., None] * (1 - g[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(gum): a, b = r.random(2) * S; s = r.uniform(3, 8); d.ellipse((a - s, b - s * .7, a + s, b + s * .7), fill=(24, 22, 20, int(r.uniform(60, 165))))
    for _ in range(7 if gum > 40 else 2): a, b = r.random(2) * S; d.line([(a + i * r.uniform(16, 55), b + r.normal(0, 24)) for i in range(6)], fill=(40, 38, 34, 110), width=2)
    normal(name, blur(g, 1.2) * .9 + n2 * .22 + t[tid] * .05, 1.1); save(name, np.asarray(im).astype('f4') / 255)
floor('fs_floor', rgb(.30, .30, .29), 101, speck=.06, gum=110)
floor('fs_hall_floor', rgb(.36, .35, .33), 103, speck=.06, gum=76)
floor('fs_granite', rgb(.20, .21, .23), 107, .90, .13, 16)
def ceiling(name, base, seed, panel=None, holes=False):
    if not want(name): return
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(560, 1), (200, .6), (64, .3)], seed); n2 = noise(S, S, [(34, 1), (11, .8), (4, .5)], seed + 1); c = base[None, None] * (.88 + .13 * n1 + .02 * n2)[..., None]
    leak = np.clip(noise(S, S, [(420, 1), (110, .5), (30, .3)], seed + 2) * 1.7 - 1.14, 0, 1); c = c * (1 - leak[..., None] * rgb(.10, .12, .16)); h = n2 * .3
    if panel:
        q = S * panel / 3; u, v = x % q, y % q; e = np.minimum(np.minimum(u, q - u), np.minimum(v, q - v)); seam = np.clip((e - 1.5) / 1.5, 0, 1)
        c *= (.30 + .70 * seam)[..., None]; h = seam + n2 * .15
        if holes:
            dot = ((x % 18 - 9) ** 2 + (y % 18 - 9) ** 2) < 9; c[dot & (seam > .5)] *= .42; h = h - dot * .35
    else:
        for q in (0, S // 2): d = np.minimum(np.abs(y - q), S - np.abs(y - q)); c *= (1 - .22 * np.exp(-(d / 2.2) ** 2))[..., None]
    normal(name, h, .8); save(name, c)
ceiling('fs_ceiling', rgb(.60, .58, .52), 109)
def dark_ceiling():
    # The A C mezzanine ceiling: dark perforated metal in triangles, every edge a fluorescent tube. It is
    # the room's landmark, and painted tubes are why the builder should not also put this over the A C
    # platform or the Jamaica J, which have plain ceilings with pipes and beams.
    if not want('fs_dark_ceiling'): return
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(420, 1), (110, .5)], 113)
    c = rgb(.17, .18, .20)[None, None] * (.84 + .24 * n1)[..., None]
    dot = ((x % 18 - 9) ** 2 + (y % 18 - 9) ** 2) < 9; c[dot] *= .45
    dist = lambda a, q: np.minimum(a % q, q - a % q)
    e = np.minimum(np.minimum(dist(x, 512), dist(x + y, 512) / math.sqrt(2)), dist(x - y, 512) / math.sqrt(2))
    c = c * (1 - np.exp(-(e / 13) ** 2)[..., None] * .72) + rgb(.84, .85, .82)[None, None] * np.exp(-(e / 5.5) ** 2)[..., None]
    normal('fs_dark_ceiling', 1 - dot * .5 - np.exp(-(e / 9) ** 2), .8); save('fs_dark_ceiling', c)
dark_ceiling()
ceiling('fs_ceiling_old', rgb(.55, .52, .46), 127)
ceiling('fs_ceiling_new', rgb(.62, .64, .66), 131, 1.5, True)
if want('fs_center_ceiling'):
    # The mirror cone at five past seven in December. There is no daylight to throw, so this is dark glass
    # in a diamond grid with the hall's own lights glinting off a few of the mirrors. A pale sunny grid
    # here would fight every lamp in the room and look like a render, not an evening.
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4')
    dist = lambda a: np.minimum(a % 256, 256 - a % 256) / math.sqrt(5)
    d1, d2 = dist(x * 2 + y), dist(x * 2 - y); e = np.minimum(d1, d2); n1 = noise(S, S, [(500, 1), (140, .5)], 137)
    cell = (np.floor((x * 2 + y) / 256) * 7 + np.floor((x * 2 - y) / 256)).astype(int) % 61; r = np.random.default_rng(139); tone = r.normal(0, 1, 61)[cell]; glint = (r.random(61)[cell] > .80) * np.clip((e - 20) / 10, 0, 1) ** 2
    sky = rgb(.10, .14, .22)[None, None] * (1 + .22 * tone + .18 * n1)[..., None] + rgb(.72, .58, .38)[None, None] * glint[..., None] * .70
    frame = np.clip((e - 4) / 2.5, 0, 1); c = sky * frame[..., None] + rgb(.38, .40, .44)[None, None] * (.75 + .35 * n1)[..., None] * (1 - frame[..., None])
    normal('fs_center_ceiling', 1 - frame, 1.2); save('fs_center_ceiling', c)
# ---- painted steel. Blue is the A C's, red is the J Z's, and the cream also has to pass for a plain course
# over the tall hall's tile and for beams everywhere, so it stays pale and quiet rather than chipped.
def steel(name, base, seed, chips=.5):
    if not want(name): return
    S = 512; n1 = noise(S, S, [(180, 1), (56, .8), (18, .5)], seed); runs = noise(6, S, [(36, 1), (10, .7)], seed + 1)[:1].repeat(S, 0); chip = np.clip(noise(S, S, [(52, 1), (15, .8)], seed + 2) * 3.2 - 2.58, 0, 1)
    c = base[None, None] * ((.84 + .20 * n1 + .07 * runs))[..., None]; c = c * (1 - chip[..., None] * chips * rgb(.3, .35, .3)); normal(name, n1 * 1.6 + runs * .6 + chip, 1.0); save(name, c)
steel('fs_blue', rgb(.06, .11, .25), 201)
steel('fs_green', rgb(.07, .19, .13), 207)
steel('fs_red', rgb(.38, .13, .10), 211)
steel('fs_cream', rgb(.76, .74, .68), 213, .18)
steel('fs_charcoal', rgb(.15, .16, .18), 217, .22)

# ---- signs. The service colors come from the plan when there is one, so a sign can never disagree with a
# train. Without one they are the colors those services always wear.
PLAN = [l.split() for l in open(WHERE + '/fulton_st.plan')] if os.path.exists(WHERE + '/fulton_st.plan') else []
SERVICE = [dict(zip(('train', 'letter', 'color', 'ring', 'ink', 'toward', 'bound', 'row', 'cars'), l[1:])) for l in PLAN if l and l[0] == 'service']
FACE = {l: (c, '#FFFFFF') for l, c in (('A', '#0039A6'), ('C', '#0039A6'), ('E', '#0039A6'), ('2', '#EE352E'), ('3', '#EE352E'), ('4', '#009952'), ('5', '#009952'), ('J', '#8E5C33'), ('Z', '#8E5C33'), ('R', '#FCCC0A'), ('1', '#EE352E'), ('6', '#009952'))}
FACE.update({s['letter']: (s['color'], s['ink']) for s in SERVICE})
def bullet(d, x, y, r, letter):
    c, ink = FACE[letter]; d.ellipse((x - r, y - r, x + r, y + r), fill=c); d.text((x, y + r * .02), letter, font=font(r * 1.42), fill=ink, anchor='mm')
def arrow(d, x, y, r, way):
    if way == 'uturn': d.arc((x - r * .72, y - r * .85, x + r * .72, y + r * .55), 0, 180, fill='white', width=int(r * .26)); d.line((x + r * .72, y - r * .15, x + r * .72, y + r * .75), fill='white', width=int(r * .26)); d.line((x - r * .72, y - r * .15, x - r * .72, y + r * .35), fill='white', width=int(r * .26)); d.polygon([(x + r * .72, y + r * .95), (x + r * .34, y + r * .52), (x + r * 1.10, y + r * .52)], fill='white'); return
    a = {'up': 0, 'right': 90, 'down': 180, 'left': 270, 'up right': 45, 'up left': -45, 'down right': 135, 'down left': 225}[way] * math.pi / 180; c, s = math.cos(a), math.sin(a); t = lambda px, py: (x + (px * c - py * s) * r, y + (px * s + py * c) * r); d.line([t(0, 1), t(0, -.8)], fill='white', width=int(r * .26)); d.line([t(-.72, -.18), t(0, -.92), t(.72, -.18)], fill='white', width=int(r * .26), joint='curve')
def long_board(w, items):
    """Drawn at its real shape and squeezed into its place on the sheet, so a long sign never comes out stretched.
    Two lines get nearly the size of one here. The board is .45 m tall whatever is on it, and the boards that
    matter in this station are the two-line ones over the A C stairs, so shrinking those to fit a tidy margin
    would be exactly the wrong trade."""
    H2 = 192; W2 = round(w / .45 * H2); back = {'blue': (16, 78, 150), 'red': (150, 22, 20)}.get(items[0]) if items else None; items = items[1:] if back else items
    im = Image.new('RGB', (W2, H2), back or (15, 15, 16)); d = ImageDraw.Draw(im); y = 102; back or d.rectangle((0, 10, W2, 13), fill=(232, 232, 228)); SP = 22
    WAY = {'^': 'up', 'v': 'down', '<': 'left', '>': 'right', '<^': 'up left', '^>': 'up right', 'v<': 'down left', 'v>': 'down right', 'uturn': 'uturn'}
    def size(t, k):
        if t == '|': return 0
        if t in WAY: return 92 * k
        if t in '@#': return 74 * k
        if t == 'Exit': return font(86 * k).getlength('Exit') + 30 * k
        if t.startswith('(('): return math.ceil(len(t[2:-2]) / 2) * 76 * k
        if t.startswith('('): return len(t[1:-1]) * 94 * k
        n = t.split('\n'); return max(font({1: 86, 2: 70}.get(len(n), 50) * k).getlength(l) for l in n)
    k = 1.
    while k > .4 and sum(size(t, k) for t in items) + SP * k * len(items) > W2 - 28: k -= .02
    if k < .82: print('small board', round(k, 2), w, items, flush=True)   # a board that has to shrink this far wants fewer words or more width, not smaller letters
    spare = W2 - 28 - sum(size(t, k) for t in items) - SP * k * (len(items) - 1); push = items.count('|'); x = 14.
    for t in items:
        s = size(t, k); c = x + s / 2
        if t in WAY: arrow(d, c, y, 46 * k, WAY[t])
        elif t == '@': q = 38 * k; d.rectangle((c - q, y - q, c + q, y + q), fill=(14, 82, 170)); r = q * .2; d.ellipse((c - r * .9, y - q * .82, c + r * .5, y - q * .52), fill='white'); d.line((c - r * .2, y - q * .4, c - r * .2, y + q * .1, c + q * .4, y + q * .1, c + q * .55, y + q * .6), fill='white', width=max(2, int(6 * k))); d.arc((c - q * .62, y - q * .2, c + q * .32, y + q * .76), 20, 270, fill='white', width=max(2, int(6 * k)))
        elif t == '#':
            q = 38 * k; d.rectangle((c - q, y - q, c + q, y + q), fill='white'); d.rectangle((c - q * .86, y - q * .30, c + q * .86, y + q * .86), fill=(15, 15, 16)); [d.polygon([(c + g2 * q * .34, y - q * (.86 if g2 < 0 else .40)), (c + g2 * q * .34 - q * .22, y - q * (.44 if g2 < 0 else .82)), (c + g2 * q * .34 + q * .22, y - q * (.44 if g2 < 0 else .82))], fill=(15, 15, 16)) for g2 in (-1, 1)]
            for g2 in (-.52, 0, .52): d.ellipse((c + q * (g2 - .11), y - q * .20, c + q * (g2 + .11), y + q * .02), fill='white'); d.rectangle((c + q * (g2 - .15), y + q * .06, c + q * (g2 + .15), y + q * .74), fill='white')
        elif t == 'Exit': d.rectangle((x, y - 66 * k, x + s, y + 66 * k), fill=(184, 28, 24)); d.text((c, y), 'Exit', font=font(86 * k), fill='white', anchor='mm')
        elif t.startswith('(('):
            L = t[2:-2]; n = math.ceil(len(L) / 2); [bullet(d, x + (i % n + .5) * 76 * k, y + (-40 if i < n else 40) * k, 36 * k, l) for i, l in enumerate(L)]
        elif t.startswith('('): [bullet(d, x + (i + .5) * 94 * k, y, 44 * k, l) for i, l in enumerate(t[1:-1])]
        elif t != '|': n = t.split('\n'); f = {1: 86, 2: 70}.get(len(n), 50) * k; [d.text((x, y - 2 + (i - (len(n) - 1) / 2) * f * 1.10), l, font=font(f), fill=(244, 244, 240), anchor='lm') for i, l in enumerate(n)]
        x += s + SP * k + (spare / push if t == '|' and push and spare > 0 else 0)
    return im.resize((1024, 192), Image.LANCZOS)
if want('fs_signs'):
    B = json.load(open(WHERE + '/fulton_st_boards.json')); S = Image.new('RGB', (2048, 6144), (15, 15, 16)); assert len(B) <= 64, len(B)
    for i, b in enumerate(B): S.paste(long_board(b[1], b[2]), (1024 * (i % 2), 192 * (i // 2)))
    a = np.asarray(S).astype('f4') / 255; q = noise(6144, 2048, [(300, 1), (60, .6)], 5); flat_normal('fs_signs'); save('fs_signs', a * (.90 + .10 * q[..., None]) + .008 * q[..., None])
if want('fs_tablets'):
    # One row per station, in the builder's order: the A C, William St, Broadway, Nassau St. Only the A C
    # gets a black enamel sign, because only the A C never had a mosaic tablet to begin with.
    S = Image.new('RGB', (1536, 1840))
    for i in range(4):
        if i == 0:
            T = Image.new('RGB', (1536, 460), (17, 17, 18)); d = ImageDraw.Draw(T); d.rectangle((0, 26, 1536, 34), fill=(214, 214, 208))
            d.text((90, 240), 'Fulton St', font=font(190), fill=(240, 240, 234), anchor='lm')
            for j, l in enumerate('AC'): bullet(d, 1230 + j * 180, 240, 78, l)
        else:
            back, edge = ((SLATE, rgb(.55, .44, .22)), (NAVY, rgb(.48, .40, .18)), (rgb(.10, .20, .23), BROWN))[i - 1]
            T = Image.new('RGB', (1536, 460), I8(BROWN)); d = ImageDraw.Draw(T); d.rectangle((16, 16, 1520, 444), fill=I8(edge)); d.rectangle((44, 44, 1492, 416), fill=I8(back))
            if i == 2: key(d, 1448, 58, 52, I8(GOLD), 18); d.rectangle((44, 118, 1492, 126), fill=I8(GOLD))
            else: diamonds(d, 1536, 82, 62, (GOLD, TEAL, CREAM), 8); diamonds(d, 1536, 380, 62, (GOLD, TEAL, CREAM), 8)
            d.rectangle((68, 68, 1468, 392), outline=I8(CREAM), width=5); s = 240
            while ImageFont.truetype(TIMES, s).getlength('FULTON ST') > 1240: s -= 6
            d.text((768, 238 if i == 2 else 232), 'FULTON ST', font=ImageFont.truetype(TIMES, s), fill=I8(CREAM), anchor='mm')
            T = T.resize((140, 42), Image.BOX).resize((1540, 462), Image.NEAREST).crop((0, 0, 1536, 460)); d = ImageDraw.Draw(T)
            for x in range(0, 1536, 11): d.line((x, 0, x, 460), fill=(92, 88, 78))
            for y in range(0, 460, 11): d.line((0, y, 1536, y), fill=(92, 88, 78))
        S.paste(T, (0, 460 * i))
    flat_normal('fs_tablets'); save('fs_tablets', np.asarray(S).astype('f4') / 255)
if want('fs_plates'):
    P = Image.new('RGB', (512, 2048))
    for i in range(4):
        T = Image.new('RGB', (600, 840), (17, 17, 18)); d = ImageDraw.Draw(T); d.rectangle((0, 40, 600, 52), fill=(214, 214, 208))
        d.text((42, 300), 'Fulton', font=font(168), fill=(238, 238, 232), anchor='ls'); d.text((42, 472), 'Street', font=font(168), fill=(238, 238, 232), anchor='ls')
        for j, l in enumerate(('ACJZ2345' if i % 2 else 'AC2345JZ')): bullet(d, 66 + j * 66, 610, 29, l)
        [d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(70, 70, 70)) for x in (28, 572) for y in (84, 800)]; P.paste(T.resize((512, 512), Image.LANCZOS), (0, 512 * i))
    flat_normal('fs_plates'); save('fs_plates', np.asarray(P).astype('f4') / 255)
if want('fs_notice'):
    S = Image.new('RGB', (1024, 384), (228, 226, 218)); d = ImageDraw.Draw(S); r = np.random.default_rng(501)
    for i, (head, who, col, body) in enumerate((('Planned Service Changes', ('J', 'Z'), (16, 16, 17), 'J trains run local in Brooklyn this weekend'), ('Weekend Changes', ('4', '5'), (16, 16, 17), 'Downtown trains run on the uptown track at Brooklyn Bridge'), ('Elevator out of service', (), (20, 56, 130), 'Use the entrance at Broadway and John St'), ('Dey St passage', ('A', 'C'), (16, 16, 17), 'The passage closes at midnight. Use Broadway'))):
        x = i * 256; d.rectangle((x + 8, 8, x + 248, 376), fill=(243, 242, 236)); d.rectangle((x + 8, 8, x + 248, 74), fill=col); words = head.split(' '); half = (len(words) + 1) // 2; [d.text((x + 20, 28 + 26 * k), ' '.join(t), font=font(23), fill='white', anchor='lm') for k, t in enumerate((words[:half], words[half:])) if t]; y = 104
        for k, l in enumerate(who): bullet(d, x + 41 + k * 52, y + 1, 21, l)
        y = 146 if who else 100; line = ''
        for w in body.split(' ') + ['']:
            if w and font(22).getlength(line + w) < 214: line += w + ' '
            else: d.text((x + 20, y), line, font=font(22), fill=(24, 24, 26), anchor='lm'); y += 27; line = w + ' '
        for k in range(int((352 - y) // 11)): d.rectangle((x + 20, y + 4 + k * 11, x + 20 + int(r.uniform(120, 212)), y + 8 + k * 11), fill=(120, 120, 120))
        for a, b in ((14, 6), (222, 6), (14, 362), (222, 362)): d.rectangle((x + a, b, x + a + 24, b + 14), fill=(206, 200, 176))
    flat_normal('fs_notice'); save('fs_notice', np.asarray(S).astype('f4') / 255 * (.93 + .07 * noise(384, 1024, [(120, 1), (30, .6)], 502))[..., None])

# ---- up on the street. These are narrow streets with banks right on top of them, so the towers are
# limestone and dark glass and the shopfronts under them are lobbies, coffee and a deli. No theatres.
def packets(d, x0, x1, y, tall, r, cols, w=(18, 42)):
    x = x0
    while x < x1 - 12:
        if r.random() < .05: x += int(r.uniform(14, 44)); continue
        ww = int(r.uniform(*w)); c = np.array(cols[int(r.integers(0, len(cols)))], 'f4') * r.uniform(.72, 1.0); c = tuple(int(v) for v in c); h = tall * r.uniform(.78, 1)
        d.rounded_rectangle((x, y - h, min(x1, x + ww), y), 3, fill=c)
        d.rectangle((x + 3, y - h * .72, min(x1 - 3, x + ww - 3), y - h * .40), fill=(238, 234, 224))
        for j in range(3): d.rectangle((x + 7, y - h * .66 + j * 7, min(x1 - 7, x + ww - int(r.uniform(7, max(8, ww * .4)))), y - h * .66 + j * 7 + 3), fill=(52, 52, 58))
        x += ww + 4
if want('fs_shopfront'):
    S = Image.new('RGB', (1024, 1920))
    shade = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in c)
    def window(d, x0, x1, back, frame, top=92, bottom=360, floor=(112, 96, 82)):
        d.rectangle((x0 - 7, top - 7, x1 + 7, bottom + 7), fill=frame); d.rectangle((x0, top, x1, bottom), fill=back); d.rectangle((x0, top, x1, top + 30), fill=shade(back, .72))
        for x in range(x0 + 26, x1 - 54, 96): d.rounded_rectangle((x, top + 11, x + 62, top + 19), 4, fill=(255, 247, 222))
        d.rectangle((x0, bottom - 30, x1, bottom), fill=floor); d.rectangle((x0, bottom - 30, x1, bottom - 24), fill=shade(floor, 1.35))
    def posts(d, xs, frame, top=85, bottom=367):
        for x in xs: d.rectangle((x - 5, top, x + 5, bottom), fill=frame)
    def doors(d, x0, x1, frame, glass, top=112):
        d.rectangle((x0 - 8, top - 8, x1 + 8, 384), fill=frame); mid = (x0 + x1) // 2
        for a, b in ((x0, mid - 5), (mid + 5, x1)):
            d.rectangle((a, top, b, 384), fill=shade(frame, .82)); d.rectangle((a + 9, top + 12, b - 9, 318), fill=glass); d.rectangle((a + 9, top + 12, b - 9, top + 42), fill=shade(glass, .78))
            d.rectangle((a + 9, 252, b - 9, 262), fill=shade(frame, .82)); d.rectangle((a, 326, b, 384), fill=shade(frame, 1.18))
        for x in (mid - 22, mid + 22): d.rectangle((x - 3, 232, x + 3, 296), fill=(226, 222, 206))
    def shelves(d, x0, x1, r, cols, board, ys=(184, 246, 308, 356)):
        for y in ys: packets(d, x0, x1, y, 52, r, cols, (22, 42)); d.rectangle((x0 - 8, y, x1 + 8, y + 7), fill=board)
    def sign(d, back, band, words, ink, at=512, size=54, anchor='mm'):
        d.rectangle((0, 0, 1024, 78), fill=back); d.rectangle((0, 72, 1024, 80), fill=band); d.text((at, 40), words, font=font(size), fill=ink, anchor=anchor)
    for kind in range(5):
        im = Image.new('RGB', (1024, 384)); d = ImageDraw.Draw(im); r = np.random.default_rng(700 + kind)
        if kind == 0:      # a limestone bank: tall windows between pilasters, brass doors, nobody inside at this hour
            d.rectangle((0, 0, 1024, 384), fill=(178, 168, 148))
            for y in range(0, 384, 32): d.line((0, y, 1024, y), fill=(150, 140, 122), width=3)
            sign(d, (150, 140, 122), (120, 110, 94), 'H A R B O R   T R U S T', (74, 66, 54), size=44)
            for x0 in (52, 292, 652, 832):
                window(d, x0, x0 + 140, (226, 206, 170), (120, 110, 94), top=104, bottom=352, floor=(96, 84, 70))
                d.line((x0 + 70, 104, x0 + 70, 352), fill=(120, 110, 94), width=7); d.line((x0, 176, x0 + 140, 176), fill=(120, 110, 94), width=6)
                d.rectangle((x0 + 18, 292, x0 + 122, 322), fill=(86, 74, 62))
                for x in range(x0 + 30, x0 + 120, 24): d.line((x, 292, x, 322), fill=(196, 170, 110), width=4)
            for x in (24, 250, 462, 610, 800, 1000): d.rectangle((x - 17, 80, x + 17, 384), fill=(192, 182, 162)); d.rectangle((x - 21, 80, x + 21, 104), fill=(164, 154, 136)); d.rectangle((x - 21, 350, x + 21, 384), fill=(146, 136, 118))
            doors(d, 478, 606, (150, 122, 74), (210, 186, 146), top=140); d.rectangle((462, 104, 622, 136), fill=(120, 110, 94)); d.text((542, 120), '100', font=font(26), fill=(240, 228, 200), anchor='mm')
        elif kind == 1:    # a dark glass office lobby, which is most of what stands over this station now
            d.rectangle((0, 0, 1024, 384), fill=(30, 36, 44)); sign(d, (24, 28, 34), (70, 82, 96), '110   W I L L I A M', (206, 220, 232), size=40)
            window(d, 36, 988, (150, 168, 182), (22, 26, 32), top=92, bottom=368, floor=(56, 60, 66))
            for x in range(120, 960, 120): d.line((x, 122, x + 70, 122), fill=(255, 248, 230), width=6)
            d.rectangle((90, 150, 380, 330), fill=(96, 108, 120))   # the stone wall behind the desk
            for y in range(150, 330, 30): d.line((90, y, 380, y), fill=(78, 90, 102), width=3)
            d.rectangle((130, 286, 360, 338), fill=(40, 44, 50)); d.rectangle((130, 286, 360, 296), fill=(190, 196, 200))
            for x in (680, 790, 900): d.rectangle((x, 170, x + 74, 330), fill=(66, 76, 88)); d.line((x + 37, 170, x + 37, 330), fill=(40, 48, 58), width=5); d.rectangle((x + 24, 152, x + 50, 164), fill=(240, 210, 140))
            posts(d, (180, 360, 640, 830), (22, 26, 32)); doors(d, 438, 586, (22, 26, 32), (178, 196, 208), top=120)
        elif kind == 2:    # coffee for people who are already late
            d.rectangle((0, 0, 1024, 384), fill=(64, 48, 40)); sign(d, (38, 30, 28), (206, 158, 92), 'CORNER COFFEE', (250, 230, 200), at=58, size=52, anchor='lm')
            d.text((966, 40), 'ESPRESSO  ·  TEA', font=font(24), fill=(240, 206, 160), anchor='rm')
            window(d, 38, 700, (238, 216, 184), (48, 38, 34), top=104, bottom=362, floor=(104, 82, 66))
            for x in (66, 300, 524):
                d.rectangle((x, 140, x + 196, 198), fill=(36, 34, 36))
                for j in range(4): d.rectangle((x + 16, 152 + j * 11, x + int(r.uniform(110, 152)), 157 + j * 11), fill=(220, 214, 196)); d.rectangle((x + 164, 152 + j * 11, x + 182, 157 + j * 11), fill=(250, 214, 150))
            d.rectangle((52, 282, 686, 296), fill=(210, 196, 178)); d.rectangle((52, 296, 686, 356), fill=(84, 64, 52))
            d.rectangle((380, 222, 660, 282), fill=(196, 214, 216))
            for y in (252, 280):
                for x in range(398, 640, 42): d.ellipse((x, y - 26, x + 34, y), fill=(214, 164, 104) if (x // 42) % 2 else (150, 96, 62))
            for x in range(84, 360, 46): d.rectangle((x, 238, x + 28, 282), fill=(52, 50, 54)); d.rectangle((x + 4, 226, x + 24, 240), fill=(180, 184, 188))
            posts(d, (260, 480), (48, 38, 34), top=97, bottom=369); doors(d, 742, 960, (48, 38, 34), (222, 198, 168), top=104)
        elif kind == 3:    # a deli with everything in the window
            d.rectangle((0, 0, 1024, 384), fill=(36, 58, 62)); sign(d, (240, 190, 52), (36, 58, 62), 'FULTON DELI & GROCERY', (28, 50, 54), size=50)
            window(d, 34, 430, (238, 240, 232), (28, 50, 54), floor=(150, 154, 150)); window(d, 614, 990, (238, 240, 232), (28, 50, 54), floor=(150, 154, 150))
            cols = [(214, 54, 48), (240, 176, 40), (36, 116, 170), (38, 150, 110), (238, 232, 214), (232, 116, 54)]
            shelves(d, 52, 412, r, cols, (52, 78, 82)); shelves(d, 632, 972, r, cols, (52, 78, 82))
            for x, words in ((232, 'SANDWICHES'), (802, 'HOT FOOD')): d.rectangle((x - 92, 112, x + 92, 146), fill=(250, 246, 236)); d.text((x, 129), words, font=font(22), fill=(28, 50, 54), anchor='mm')
            d.rectangle((444, 86, 600, 384), fill=(44, 52, 56)); doors(d, 464, 580, (28, 50, 54), (210, 222, 220), top=104); posts(d, (232, 802), (28, 50, 54))
            d.rectangle((466, 126, 578, 162), fill=(240, 190, 52)); d.text((522, 144), 'OPEN', font=font(24), fill=(28, 50, 54), anchor='mm')
        else:              # the pharmacy that never shuts
            d.rectangle((0, 0, 1024, 384), fill=(226, 232, 230)); sign(d, (238, 242, 240), (28, 132, 92), 'ALL NIGHT', (24, 92, 72), at=150, size=58, anchor='lm')
            d.rectangle((58, 18, 78, 62), fill=(28, 160, 104)); d.rectangle((46, 30, 90, 50), fill=(28, 160, 104)); d.text((966, 40), 'PHARMACY', font=font(30), fill=(24, 92, 72), anchor='rm')
            window(d, 34, 622, (228, 238, 240), (52, 96, 92), floor=(168, 182, 184))
            shelves(d, 54, 330, r, [(240, 244, 244), (64, 140, 180), (38, 150, 110), (240, 190, 70), (214, 90, 80)], (190, 202, 204)); shelves(d, 360, 602, r, [(240, 244, 244), (64, 140, 180), (38, 150, 110), (240, 190, 70)], (190, 202, 204))
            posts(d, (230, 426), (52, 96, 92)); doors(d, 652, 812, (52, 96, 92), (198, 222, 226), top=104)
            window(d, 842, 990, (176, 214, 228), (52, 96, 92), top=104, bottom=362, floor=(140, 170, 182)); shelves(d, 856, 978, r, [(214, 54, 48), (240, 176, 40), (36, 150, 130)], (210, 228, 236), ys=(196, 258, 320))
        d.rectangle((0, 374, 1024, 384), fill=(34, 34, 40)); S.paste(im, (0, kind * 384))
    a = np.asarray(S).astype('f4') / 255; flat_normal('fs_shopfront'); save('fs_shopfront', a * (.94 + .08 * noise(1920, 1024, [(360, 1), (90, .5), (22, .3)], 711))[..., None])
if want('fs_tower', 'fs_far_tower'):
    # Four faces, each 48 m of it. The builder's towers run well past 48 m, so a face has to repeat up its
    # own length: floors all the way, no base and no cornice, or a stone base would turn up halfway to the
    # sky. The shopfront in front of the bottom is its own geometry and sheet, above.
    S = Image.new('RGB', (2048, 2048)); d = ImageDraw.Draw(S); r = np.random.default_rng(601)
    faces = [((176, 166, 146), (54, 62, 76), 6, 'limestone'), ((34, 42, 54), (120, 156, 190), 8, 'glass'), ((150, 148, 142), (48, 54, 68), 7, 'stone'), ((116, 92, 78), (44, 48, 62), 6, 'brown')]
    for i, (wall_c, glass, cols, kind) in enumerate(faces):
        x0 = i * 512; d.rectangle((x0, 0, x0 + 512, 2048), fill=wall_c)
        if kind == 'glass':
            for x in range(x0, x0 + 513, 512 // cols): d.rectangle((x - 5, 0, x + 5, 2048), fill=(58, 70, 86))
        elif kind == 'limestone':
            for x in range(x0, x0 + 513, 512 // cols): d.rectangle((x - 13, 0, x + 13, 2048), fill=tuple(int(v * 1.09) for v in wall_c)); d.line((x - 13, 0, x - 13, 2048), fill=tuple(int(v * .78) for v in wall_c), width=3)
        for row in range(16):
            y = row * 128
            d.rectangle((x0, y + 104, x0 + 512, y + 112), fill=tuple(int(v * .80) for v in wall_c))   # the spandrel under every floor
            if kind != 'glass':
                for yy in (y + 32, y + 68): d.line((x0, yy, x0 + 512, yy), fill=tuple(int(v * .92) for v in wall_c), width=2)
            for k in range(cols):
                x = x0 + 16 + k * (480 // cols); w = 480 // cols - 20; lit = r.random() < .40
                c = (232, 204, 164) if lit and r.random() < .72 else (172, 192, 208) if lit else glass; c = tuple(int(v * r.uniform(.66, .98)) for v in c)
                d.rectangle((x - 4, y + 20, x + w + 4, y + 104), fill=tuple(int(v * .58) for v in wall_c)); d.rectangle((x, y + 24, x + w, y + 100), fill=c)
                d.line((x + w / 2, y + 24, x + w / 2, y + 100), fill=tuple(int(v * .6) for v in wall_c), width=4)
                if kind == 'limestone': d.line((x, y + 44, x + w, y + 44), fill=tuple(int(v * .6) for v in wall_c), width=4)
                if r.random() < .5: d.rectangle((x, y + 24, x + w, y + 24 + int(r.uniform(10, 38))), fill=tuple(int(v * .72) for v in c))
    a = np.asarray(S).astype('f4') / 255; flat_normal('fs_tower'); save('fs_tower', a * (.88 + .16 * noise(2048, 2048, [(500, 1), (120, .5), (28, .3)], 603))[..., None])

# ---- where the streets go. A street that stops at a shopfront is a box, so each road carries on past the
# towers and loses itself in the evening, with downtown behind it and its lights on.
HAZE = rgb(.26, .34, .50)
def shared(name):
    """The shared pavement, or our own when the shared assets are not in this folder yet."""
    if os.path.exists(O + name + '.png'): return np.asarray(Image.open(O + name + '.png').convert('RGB')).astype('f4') / 255
    S = 512; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(200, 1), (50, .6), (14, .4)], 811 if name == 'road' else 813)
    c = (rgb(.16, .16, .17) if name == 'road' else rgb(.42, .42, .41))[None, None] * (.80 + .30 * n1)[..., None]
    if name != 'road': c[(x % 171 < 3) | (y % 171 < 3)] *= .55
    return c
for name, from_, much in (('fs_far_tower', None, .56), ('fs_far_walk', 'sidewalk', .50), ('fs_far_road', 'road', .54)):
    if want(name):
        a = shared(from_) if from_ else np.asarray(Image.open(O + 'fs_tower.png').convert('RGB')).astype('f4') / 255
        flat_normal(name); save(name, a * (1 - much) + HAZE[None, None] * much)
if want('fs_haze'):
    W2, H2 = 1024, 512; y = np.linspace(0, 1, H2)[:, None, None]
    a = (rgb(.10, .16, .30) * (1 - y) + rgb(.40, .44, .56) * y).repeat(W2, 1).astype('f4')
    a += rgb(.13, .07, .01)[None, None] * np.clip(y - .55, 0, 1)   # the last of the day, low and even. There is no square down here to light it
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.default_rng(821)
    for base, tall, ink in ((H2, 360, (52, 66, 96, 175)), (H2, 470, (32, 44, 72, 215))):
        x = -20
        while x < W2:
            w = int(r.uniform(38, 96)); h = int(tall * r.uniform(.42, 1.)); d.rectangle((x, base - h, x + w, base), fill=ink)
            if r.random() < .45: d.rectangle((x + w * .18, base - h - 26, x + w * .82, base - h), fill=ink)   # a setback, then another
            if r.random() < .22: d.polygon([(x + w * .3, base - h - 26), (x + w / 2, base - h - 72), (x + w * .7, base - h - 26)], fill=ink)
            for wy in range(int(base - h + 12), base - 10, 15):
                for wx in range(int(x + 7), int(x + w - 7), 11):
                    if r.random() < .42: d.rectangle((wx, wy, wx + 4, wy + 6), fill=(240, 212, 168, 210) if r.random() < .76 else (190, 212, 232, 190))
            x += w + int(r.uniform(3, 18))
    flat_normal('fs_haze'); save('fs_haze', np.asarray(im.convert('RGB')).astype('f4') / 255)

# ---- what the trains say, eighteen rows so the engine's 18-row split still works when the game points at
# this sheet. The plan names the services. These are the builder's own, for a folder with only boards in it.
from cars import SIGNS, SIGN_W, SIGN_H
if not SERVICE:
    rows = [('A', 'Inwood-207_St', 'Uptown', 'r160'), ('C', '168_St', 'Uptown', 'r160'), ('A', 'Far_Rockaway-Mott_Av', 'Brooklyn', 'r160'), ('C', 'Euclid_Av', 'Brooklyn', 'r160'),
        ('2', 'Wakefield-241_St', 'Uptown', 'r142'), ('3', 'Harlem-148_St', 'Uptown', 'r62'), ('2', 'Flatbush_Av', 'Brooklyn', 'r142'), ('3', 'New_Lots_Av', 'Brooklyn', 'r62'),
        ('4', 'Crown_Hts-Utica_Av', 'Downtown', 'r142'), ('5', 'Flatbush_Av', 'Downtown', 'r142'), ('4', 'Woodlawn', 'Uptown', 'r142'), ('5', 'Eastchester-Dyre_Av', 'Uptown', 'r142'),
        ('J', 'Broad_St', 'Downtown', 'r160'), ('J', 'Jamaica_Center', 'Brooklyn_&_Queens', 'r160'), ('Z', 'Jamaica_Center', 'Brooklyn_&_Queens', 'r160')]
    SERVICE = [dict(train='', letter=l, color=FACE[l][0], ring='circle', ink='#FFFFFF', toward=t, bound=b, row=str(i), cars=c) for i, (l, t, b, c) in enumerate(rows)]
NYC = json.load(open(HERE + '/../map/nyc/subway.json')); STOP = {p['stop_id']: p['name'] for st in NYC['stations'] for p in st['parts']}
def led(d, box, text, color, letter=None, pitch=4.6):
    x0, y0, w, h = box; d.rectangle((x0, y0, x0 + w, y0 + h), fill=(9, 9, 8)); W2, H2 = int(w / pitch) - 2, int(h / pitch) - 2; m = Image.new('1', (W2, H2), 0); q = ImageDraw.Draw(m); q.fontmode = '1'; at = 1
    if letter: f = ImageFont.truetype(HV, int(H2 * 1.02), index=1); q.text((1, H2 / 2), letter, font=f, fill=1, anchor='lm'); at = int(f.getlength(letter)) + 5
    s = int(H2 * (.64 if letter else .98)); face = lambda s: ImageFont.truetype(HV, s, index=4)
    while face(s).getlength(text) > W2 - at - 1 and s > 8: s -= 1
    q.text((at + (W2 - at - face(s).getlength(text)) / 2, H2 / 2), text, font=face(s), fill=1, anchor='lm'); r = pitch * .43
    for yy, xx in np.argwhere(np.asarray(m)): cx, cy = x0 + (xx + 1.5) * pitch, y0 + (yy + 1.5) * pitch; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
def stops(s):
    end = s['toward'].replace('_', ' ').split('-')[0]
    for v in NYC['services']:
        if v['id'].strip('<>') != s['letter']: continue
        for way in v['directions']:
            L = [STOP.get(x, '') for x in way['stops']]
            if 'Fulton St' not in L: continue
            ahead = L[L.index('Fulton St') + 1:]
            if any(n.startswith(end) or end.startswith(n.split('-')[0]) for n in ahead): return ahead
    return []
if want('fs_car_sign'):
    S = Image.new('RGB', (768, SIGN_H * 3 // 4 * 18), (112, 110, 105)); wall_map = Image.open(HERE + '/../map/nyc/wall.png').convert('RGB')
    for s in SERVICE:
        if int(s['row']) and any(q['row'] == s['row'] and q is not s for q in SERVICE[:SERVICE.index(s)]): continue
        A = Image.new('RGB', (SIGN_W, SIGN_H), (150, 146, 138)); d = ImageDraw.Draw(A); to = s['toward'].replace('_', ' '); kind = s['cars']; rnd = np.random.default_rng(int(s['row']) + 50); L = s['letter']
        lo, hi = {'r160': (8400, 9900), 'r68': (5001, 5200), 'r142': (6301, 7180), 'r62': (1301, 2466), 'r46': (5482, 6207), 'r179': (3010, 3329), 'r211': (4060, 4499)}.get(kind, (8400, 9900)); number = str(rnd.integers(lo, hi)); x, y, w, h = SIGNS['side']
        if kind in ('r68', 'r62', 'r62s', 'r46'):
            d.rectangle((x, y, x + w, y + h), fill=(16, 16, 17)); f = 74
            while font(f).getlength(to) > w - 190: f -= 2
            d.text((x + (w - 160) / 2, y + h / 2), to, font=font(f), fill=(236, 235, 228), anchor='mm'); d.line((x + w - 164, y + 8, x + w - 164, y + h - 8), fill=(120, 118, 112), width=8); bullet(d, x + w - 80, y + h / 2, 60, L)
        else: led(d, SIGNS['side'], to.upper(), (214, 236, 40) if kind == 'r142' else (255, 178, 30), L)
        x, y, w, h = SIGNS['num']; d.rectangle((x, y, x + w, y + h), fill=(14, 14, 15)); d.text((x + w / 2, y + h / 2 + 4), number, font=font(148), fill=(240, 240, 234), anchor='mm')
        for n, t in (('hold', 'Do not hold doors'), ('lean', 'Do not lean on door')): x, y, w, h = SIGNS[n]; d.rectangle((x, y, x + w, y + h), fill=(16, 16, 17)); d.rectangle((x + 6, y + 8, x + 38, y + h - 8), fill=(176, 26, 22)); d.text((x + 48, y + h / 2), t, font=font(27 if n == 'hold' else 26), fill=(238, 238, 232), anchor='lm')
        x, y, w, h = SIGNS['flag']; [d.rectangle((x, y + h * i / 13, x + w, y + h * (i + 1) / 13), fill=(178, 28, 44) if i % 2 == 0 else (240, 240, 236)) for i in range(13)]; d.rectangle((x, y, x + w * .42, y + h * 7 / 13), fill=(38, 48, 104))
        x, y, w, h = SIGNS['ring']; d.rectangle((x, y, x + w, y + h), fill=(12, 12, 13))
        if kind in ('r68', 'r62', 'r62s', 'r46'): bullet(d, x + w / 2, y + h / 2, w * .46, L)
        else:
            c, r = (x + w / 2, y + h / 2), w * .43; m = Image.new('1', (26, 26), 0); q = ImageDraw.Draw(m); q.fontmode = '1'; q.text((13, 13), L, font=ImageFont.truetype(HV, 22, index=1), fill=1, anchor='mm')
            for a, b in [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]] + [(c[0] + (xx - 12.5) * 4.6, c[1] + (yy - 12.5) * 4.6) for yy, xx in np.argwhere(np.asarray(m))]: d.ellipse((a - 3.4, b - 3.4, a + 3.4, b + 3.4), fill=(255, 40, 60))
        x, y, w, h = SIGNS['disc']; d.ellipse((x + 2, y + 2, x + w - 2, y + h - 2), fill=(214, 212, 204)); d.ellipse((x + 62, y + 24, x + 138, y + 100), fill=(34, 62, 128)); d.text((x + 100, y + 62), 'NYC', font=font(34), fill=(240, 240, 236), anchor='mm'); [d.text((x + 100, y + 122 + 30 * i), t, font=font(27), fill=(34, 62, 128), anchor='mm') for i, t in enumerate(('New York City', 'Subway'))]
        x, y, w, h = SIGNS['map']; d.rectangle((x, y, x + w, y + h), fill=(238, 236, 228)); A.paste(wall_map.crop((200, 500, 1700, 500 + int(1500 * (h - 14) / (w - 14)))).resize((w - 14, h - 14), Image.LANCZOS), (x + 7, y + 7))
        x, y, w, h = SIGNS['rules']; d.rectangle((x, y, x + w, y + h), fill=(240, 238, 230)); d.rectangle((x, y, x + w, y + 40), fill=(28, 28, 32)); d.text((x + 16, y + 6), 'Riding with us', font=font(27), fill='white'); [d.text((x + 18, y + 48 + i * 29), t, font=font(23, 0), fill=(34, 34, 38)) for i, t in enumerate(('Offer your seat', 'Keep bags off seats', 'No smoking', 'Hold the rail'))]
        x, y, w, h = SIGNS['call']; d.rectangle((x, y, x + w, y + h), fill=(176, 26, 22)); d.text((x + w / 2, y + h / 2), 'HELP', font=font(26), fill='white', anchor='mm')
        x, y, w, h = SIGNS['strip']; d.rectangle((x, y, x + w, y + h), fill=(9, 9, 10)); bullet(d, x + 40, y + h / 2, 28, L); nxt = stops(s)[:4] or [to]; a2, b2 = x + 150, x + w - 90; gap = (b2 - a2) / max(1, len(nxt)); d.line((a2, y + 24, b2, y + 24), fill=FACE[L][0], width=7)
        for i, t in enumerate(['Fulton St', *nxt]):
            cx = a2 + gap * i; r = 11 if i == 0 else 7; d.ellipse((cx - r, y + 24 - r, cx + r, y + 24 + r), fill=(255, 196, 40) if i == 0 else (236, 236, 230)); f = 22
            while font(f).getlength(t) > min(gap * .8, 2 * (x + w - 6 - cx)) and f > 11: f -= 1
            d.text((cx, y + 56), t, font=font(f), fill=(255, 196, 40) if i == 0 else (222, 222, 216), anchor='mm')
        led(d, SIGNS['hang'], f'{L}  TO {to.upper()}', (255, 52, 40), None, 3.0)
        x, y, w, h = SIGNS['stripe']; d.rectangle((x, y, x + w, y + h), fill=(150, 146, 138))
        for xx in range(0, w, 6):
            for yy in range(0, h, 6): r = 4.4 * (1 - xx / w) ** .7; d.ellipse((x + xx + 3 - r, y + yy + 3 - r, x + xx + 3 + r, y + yy + 3 + r), fill=(30, 52, 110) if L in 'AC' else (108, 30, 34))
        S.paste(A.resize((768, SIGN_H * 3 // 4), Image.LANCZOS), (0, SIGN_H * 3 // 4 * int(s['row'])))
    flat_normal('fs_car_sign'); save('fs_car_sign', np.asarray(S).astype('f4') / 255)
print('ok')
