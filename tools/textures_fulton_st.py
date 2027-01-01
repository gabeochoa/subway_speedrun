# Surfaces for Fulton St: four old stations that never agreed on anything, and the new concourse over them,
# every name starting fs_.
#   python3 tools/textures_fulton_st.py TEXTURE_DIR PLAN_DIR [names ...]
# PLAN_DIR holds fulton_st_boards.json, and fulton_st.plan when fulton_st.py has run for the plan. The signs
# and the car signs still come out when the plan is not there yet, because the boards alone say what they say
# and the services are the builder's own until a plan says better. The mosaic, the iridescent strip and the
# skylight are our own pictures in the manner of the place, never copies of the art that is really there.
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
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
# These carry real saturation, not the shaded values in the photos: the bake shades them once, and a
# purple or teal that starts grey comes back black. They still have to read in flat .52 light.
PURPLE, SLATE, TEAL, GOLD, CREAM, GREEN, BROWN, NAVY = rgb(.32, .26, .43), rgb(.15, .31, .35), rgb(.12, .38, .39), rgb(.80, .64, .29), rgb(.87, .82, .68), rgb(.22, .36, .20), rgb(.34, .20, .12), rgb(.09, .16, .34)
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
def wall(name, tw, th, base, seed, dress, grime=.35, half=True, line=.0016, tone=.016):
    if not want(name): return
    X, Z, c, g, t = tiles(tw, th, base, seed, half, line, tone); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); dress(im, g); normal(name, blur(g, 1.1) + t * .010 * g, 1.6); save(name, age(np.asarray(im).astype('f4') / 255, g, X, Z, seed, grime))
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
    c = rgb(.85, .67, .63)[None, None] * dark * (.86 + .20 * n + .06 * m)[..., None]
    c = c * (1 - vein[..., None] * .52 * rgb(.72, .92, 1.)) + rgb(.45, .28, .24)[None, None] * vein[..., None] * .30
    return Image.fromarray((np.clip(c * (1 - vein2[..., None] * .34) + vein2[..., None] * .10, 0, 1) * 255).astype('u1'))
def vents(im, z=.18, top=.52):
    d = ImageDraw.Draw(im)
    for cx in (.75, 2.25, 3.75):
        a, b = px(cx - .27, top); e, f = px(cx + .27, z); d.rectangle((a - 8, b - 8, e + 8, f + 8), fill=(150, 116, 72)); d.rectangle((a - 3, b - 3, e + 3, f + 3), fill=(92, 70, 42)); d.rectangle((a, b, e, f), fill=(38, 30, 22))
        for y in np.linspace(b + 12, f - 12, 7): d.line((a + 10, y, e - 10, y), fill=(196, 160, 102), width=8); d.line((a + 10, y + 7, e - 10, y + 7), fill=(20, 16, 12), width=5)

# The A C track wall: dark worn wall below, white square tile over it, and a purple band
# two tiles high near the cove. The name does not repeat in this sheet, because the real
# black tablets are small and far apart, so the builder hangs those itself. No red and
# white stripes here either. Those belong to the 2 3.
def dress_ac(im, g):
    d = ImageDraw.Draw(im); r = np.random.default_rng(13)
    a, b = px(0, .88); e, f = px(ACROSS, 0)
    dark = np.zeros((int(f - b), W, 3), 'f4') + rgb(.30, .25, .19)
    dark = dark * (.78 + .34 * noise(dark.shape[0], W, [(500, 1), (120, .6), (28, .3)], 14))[..., None]
    im.paste(Image.fromarray((np.clip(dark, 0, 1) * 255).astype('u1')), (0, int(b))); d = ImageDraw.Draw(im)
    d.rectangle((*px(0, .92), *px(ACROSS, .88)), fill=(52, 46, 38))
    for x in np.arange(0, ACROSS + .1, .75): a, _ = px(x, 1); d.line((a, px(0, .88)[1], a, H), fill=(30, 26, 22), width=4)
    for lo, hi, c in ((2.26, 2.30, (24, 24, 30)), (2.60, 2.64, (24, 24, 30))): d.rectangle((*px(0, hi), *px(ACROSS, lo)), fill=c)
    for i in range(30):
        for j in range(2):
            c = np.array(I8(rgb(.30, .22, .46)), 'f4') * r.normal(1, .08); a, b = px(i * .15, 2.30 + (j + 1) * .15); e, f = px((i + 1) * .15, 2.30 + j * .15)
            d.rectangle((a + 2, b + 2, e - 2, f - 2), fill=tuple(int(v) for v in np.clip(c, 0, 255)))
    keep(g, 0, .94); keep(g, 2.24, 2.66)
wall('fs_ac_wall', .15, .15, rgb(.86, .86, .83), 11, dress_ac, .34, False)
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
    stone = marble(W, int(px(0, 0)[1] - px(0, 1.06)[1]), 31, .88); im.paste(stone, (0, int(px(0, 1.06)[1])))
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
    # White square tile, then the dark teal and gold mosaic a player actually navigates by:
    # a Greek key over a band of diamonds and F plaques, with a thin gold line under it.
    def band_(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(CREAM))
        key(d, w, 6, h * .30, I8(rgb(.45, .32, .12)), 22)
        d.rectangle((0, h * .34, w, h * .38), fill=I8(BROWN))
        d.rectangle((w*.12, h*.42, w*.88, h*.98), fill=I8(rgb(.42,.28,.14))); d.rectangle((w*.14, h*.45, w*.86, h*.95), fill=I8(rgb(.07,.25,.27)))
        d.text((w/2,h*.70),'FULTON ST',font=ImageFont.truetype(TIMES,int(h*.42)),fill=I8(CREAM),anchor='mm')
    picture(im, 0, 1.78, ACROSS, .86, band_); keep(g, 1.76, 2.66); baseboard(im, (116, 112, 104), .08); keep(g, 0, .10)
wall('fs_jz_wall', .10, .10, rgb(.90, .88, .80), 41, dress_jz, .22, False, .0012, .006)
def dress_jz_track(im, g):
    # Across the track the band goes away. White tile sits in black steel bays the builder
    # draws, with one gold Greek key high up and darkness at the foot of the wall.
    def key_(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(rgb(.62, .50, .23))); key(d, w, 8, h - 16, I8(rgb(.09, .22, .24)), 18)
        d.rectangle((0, h - 8, w, h), fill=I8(BROWN))
    picture(im, 0, 2.52, ACROSS, .30, key_); keep(g, 2.50, 2.84)
    pass
wall('fs_jz_track_wall', .10, .10, rgb(.89, .87, .79), 43, dress_jz_track, .25, False, .0012, .006)
def dress_jz_brick(im, g):
    # Cream glazed brick at the John St end of the long passage. It is plainer and warmer
    # than the white platform tile, which is how the end of the walk announces itself.
    d = ImageDraw.Draw(im); r = np.random.default_rng(47); d.rectangle((0, 0, W, H), fill=(126, 112, 92))
    for j in range(41):
        for i in range(22):
            x = (i + (j % 2) * .5) * .22 - .1; c = np.array([196, 176, 142], 'f4') * r.normal(1, .07)
            a, b = px(x, (j + 1) * .075); e, f = px(x + .21, j * .075); d.rectangle((a + 2, b + 2, e - 2, f - 2), fill=tuple(int(v) for v in np.clip(c, 0, 255)))
    keep(g, 0, 3.05); baseboard(im, (62, 58, 52), .16)
wall('fs_jz_brick_wall', .22, .075, rgb(.76, .68, .55), 47, dress_jz_brick, .18)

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
# The A C mezzanine is not old at all. Long thin cool white tile runs both walls. The lit
# colour band is geometry on the north wall only, and digital screens take the south, so
# painting a pastel band into this sheet put it on every wall at once and lost the room.
def dress_mezz(im, g): baseboard(im, (48, 50, 54), .14); keep(g, 0, .16)
wall('fs_mezz_wall', 1.50, .075, rgb(.32, .38, .46), 53, dress_mezz, .05, False)   # light blue gray in the walks, never white; pale paint blew out beside the tubes
def dress_hall(im, g):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, 2.42), *px(ACROSS, 2.28)), fill=(34, 52, 56)); d.rectangle((*px(0, 2.46), *px(ACROSS, 2.42)), fill=(28, 30, 30)); d.rectangle((*px(0, 2.28), *px(ACROSS, 2.24)), fill=(28, 30, 30))
    keep(g, 2.22, 2.48); baseboard(im, (56, 54, 50), .20); keep(g, 0, .22)
wall('fs_hall_wall', .30, .10, rgb(.84, .82, .77), 59, dress_hall, .28)
def dress_jz_hall(im, g):
    def band_(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(BROWN)); d.rectangle((0, 6, w, h * .36), fill=I8(rgb(.62, .50, .22)))
        key(d, w, 10, h * .36 - 14, I8(SLATE), 18); d.rectangle((0, h * .38, w, h - 6), fill=I8(SLATE)); diamonds(d, w, h * .69, h * .50, (GOLD, TEAL, CREAM), 6)
    picture(im, 0, 2.22, ACROSS, .52, band_); keep(g, 2.20, 2.76); baseboard(im, (116, 112, 104), .08); keep(g, 0, .10)
wall('fs_jz_hall_wall', .10, .10, rgb(.87, .86, .83), 67, dress_jz_hall, .18, False, .0012, .006)
def brick_pier(im, cx, wide=.72):
    d = ImageDraw.Draw(im); r = np.random.default_rng(79); a, b = px(cx - wide / 2, 3.05); e, f = px(cx + wide / 2, 0); d.rectangle((a, b, e, f), fill=(112, 96, 84))
    for j in range(42):
        z = j * .075
        for i in range(4):
            x = cx - wide / 2 + ((i + (j % 2) * .5) * .22) % wide; c = np.array([128, 74, 62], 'f4') * r.normal(1, .13)
            q, t = px(x, z + .068); u, v = px(min(cx + wide / 2, x + .205), z + .006); d.rectangle((q, t, u, v), fill=tuple(int(v2) for v2 in np.clip(c, 0, 255)))
    for x in (cx - wide / 2, cx + wide / 2): q, _ = px(x, 1); d.line((q, 0, q, H), fill=(70, 52, 46), width=6)
# The William St mezzanine is worn white tile between real brick piers, and the piers are geometry
# in the builder now. Painting them into this bay made brick wallpaper that repeated down distant
# walls and never turned a corner. What stays here is the tile, a dark base, and the grime of a
# low room that has carried the rush for a century.
def dress_william_hall(im, g):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, 2.46), *px(ACROSS, 2.40)), fill=(52, 54, 56))
    keep(g, 2.38, 2.48); baseboard(im, (38, 40, 42), .18); keep(g, 0, .20)
wall('fs_william_hall_wall', .15, .15, rgb(.82, .82, .79), 61, dress_william_hall, .42, False)
# The escalator well is newer work in an old station: pale blue grey tile in long courses, plain
# enough that the ship lunettes carry the whole wall.
def dress_william_well(im, g): baseboard(im, (44, 48, 52), .14); keep(g, 0, .16)
wall('fs_william_well_wall', .30, .075, rgb(.56, .65, .71), 63, dress_william_well, .14)
def dress_lex_hall(im, g):
    def frieze(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(GREEN)); d.rectangle((0, 0, w, 8), fill=I8(BROWN)); d.rectangle((0, h - 8, w, h), fill=I8(BROWN)); key(d, w, 12, h - 24, I8(GOLD), 18)
    picture(im, 0, 2.48, ACROSS, .30, frieze)
    im.paste(marble(W, int(H - px(0, .86)[1]), 73, .90), (0, int(px(0, .86)[1]))); d = ImageDraw.Draw(im)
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
    c = brushed(W, H, 83, rgb(.74, .73, .71)); u = (np.arange(W)[None, :] / W * ACROSS % 1.5) / 1.5; c = c * (.85 + .21 * np.sin(math.pi * u))[..., None]
    im.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')), (0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((*px(0, 3.05), *px(ACROSS, 2.72)), fill=(46, 50, 58))   # the dark band the signs hang in front of
    for z in (1.02, 2.06, 2.72): d.line((*px(0, z), *px(ACROSS, z)), fill=(70, 74, 80), width=5); d.line((*px(0, z - .012), *px(ACROSS, z - .012)), fill=(196, 200, 204), width=2)
    for x in (0, 1.5, 3.0, 4.5):
        a, _ = px(x, 1); d.line((a, px(0, 2.72)[1], a, H), fill=(70, 74, 80), width=6); d.line((a + 5, px(0, 2.72)[1], a + 5, H), fill=(196, 200, 204), width=2)
    for x in (.75, 2.25, 3.75):   # a round light in the middle of each panel, low and small the way they are
        a, b = px(x, 2.38); d.ellipse((a - 17, b - 17, a + 17, b + 17), fill=(70, 74, 80)); d.ellipse((a - 12, b - 12, a + 12, b + 12), fill=(246, 242, 226))
    keep(g, 0, 3.05); baseboard(im, (36, 38, 42), .12)
wall('fs_center_wall', .30, .15, rgb(.62, .64, .67), 83, dress_center, .05, False)
def dress_dey(im, g):
    # Gray-green metal panels, 1.125 m on this bay, floor to ceiling. The only joints
    # are the dark upright ones. A pale concrete tile with a bright band across it at
    # one height was the quickest thing to recognize as wrong in the pairs.
    r = np.random.default_rng(89); tones = r.uniform(.94, 1.05, 4)
    streaks = np.random.default_rng(90).normal(0, 1, W).astype('f4'); streaks = np.convolve(np.pad(streaks, 8, mode='wrap'), np.ones(17) / 17, 'valid')[:W]
    c = np.zeros((H, W, 3), 'f4') + rgb(.56, .61, .58)
    for i in range(4): c[:, i * W // 4:(i + 1) * W // 4] *= tones[i]
    u = (np.arange(W)[None, :] / W * 4) % 1
    c = c * (.93 + .09 * np.sin(math.pi * u))[..., None] * (1 + .035 * streaks[None, :, None] / max(np.abs(streaks).max(), 1e-6))
    c = c * (.97 + .05 * noise(H, W, [(600, 1), (160, .5)], 91))[..., None]
    im.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')), (0, 0)); d = ImageDraw.Draw(im)
    for x in (0, 1.125, 2.25, 3.375, 4.5):
        a, _ = px(x, 1); d.line((a, 0, a, H), fill=(30, 36, 35), width=7); d.line((a + 5, 0, a + 5, H), fill=(126, 138, 132), width=2)
    keep(g, 0, 3.05); baseboard(im, (28, 32, 31), .12)
wall('fs_dey_wall', 1.125, 3.05, rgb(.56, .61, .58), 89, dress_dey, .04, False)
# Four entrances, four materials. Corbin is tan stone courses, Maiden Lane is cream tile
# between brick piers the builder draws, and the William St building passage is pale
# marble panels. Sharing the stair tile is exactly what made them one entrance before.
def dress_corbin(im, g):
    d = ImageDraw.Draw(im); r = np.random.default_rng(401)
    for j in range(10):
        for i in range(4):
            c = np.array([176, 154, 124], 'f4') * r.normal(1, .07); a, b = px(i * 1.125, (j + 1) * .305); e, f = px((i + 1) * 1.125, j * .305)
            d.rectangle((a + 3, b + 3, e - 3, f - 3), fill=tuple(int(v) for v in np.clip(c, 0, 255)))
    keep(g, 0, 3.05); baseboard(im, (74, 66, 56), .14)
wall('fs_corbin_wall', 1.125, .305, rgb(.68, .60, .48), 401, dress_corbin, .10, False)
def dress_maiden(im, g): baseboard(im, (104, 96, 84), .10); keep(g, 0, .12)
wall('fs_maiden_wall', .15, .075, rgb(.82, .76, .64), 403, dress_maiden, .08, False)
def dress_marble(im, g):
    d = ImageDraw.Draw(im)
    for i in range(4):
        a, b = px(i * 1.125, 3.05); e, f = px((i + 1) * 1.125, 0)
        im.paste(marble(int(e - a) - 6, int(f - b) - 6, 407 + i, 1.12), (int(a) + 3, int(b) + 3))
    d = ImageDraw.Draw(im)
    for z in (1.02, 2.04): d.line((*px(0, z), *px(ACROSS, z)), fill=(96, 92, 88), width=5)
    a = np.asarray(im).astype('f4'); im.paste(Image.fromarray(np.clip(a.mean(2, keepdims=True) * np.array([1.02, 1.0, .96]), 0, 255).astype('uint8')), (0, 0))   # pale gray marble, not the pink platform stone
    keep(g, 0, 3.05); baseboard(im, (62, 60, 58), .12)
wall('fs_marble_wall', 1.125, 1.02, rgb(.78, .76, .72), 407, dress_marble, .05, False)
# Plain tile for stair cheeks and the other short returns, on the same 4.5 m by 3.05 m bay as every wall
# here. Small white squares, a little grime, a dark base, and nothing else at all: the cheeks used to
# borrow the platform wall, so the station name and the warning stripes repeated up the stairs.
def dress_stair(im, g): baseboard(im, (44, 46, 48), .18); keep(g, 0, .20)
wall('fs_stair_tile', .15, .15, rgb(.87, .86, .83), 97, dress_stair, .17, False)
# The long Broad St passage keeps its white tile nearly to the floor. Borrowing the stair
# sheet put an 18 cm near-black base along both walls, where the walks show a narrow gray
# one. The builder adds the shallow segmented base itself, so this is only its shadow line.
def dress_jz_passage(im, g):
    def k(d,w,h):
        d.rectangle((0,0,w,h),fill=I8(CREAM)); key(d,w,6,h-12,I8(rgb(.45,.32,.12)),22)
    picture(im,0,2.05,ACROSS,.32,k); keep(g,2.03,2.39)
wall('fs_jz_passage_wall', .10, .10, rgb(.87, .86, .83), 99, dress_jz_passage, .14, False, .0012, .006)
# The underpass is plain long tile and nothing else. No colour band, no advertisements and
# no name tablet: the red pipe and the slope are how a player knows where they are.
def dress_underpass(im, g): baseboard(im, (34, 36, 38), .18); keep(g, 0, .20)
wall('fs_underpass_wall', 2.25, .075, rgb(.84, .87, .89), 98, dress_underpass, .03, False)   # long courses, a vertical joint every 2.25 m, cool white and clean

# ---- floors, 4.5 m each way, and ceilings, 3 m each way. The platforms are dark worn tile and the new
# concourse is dark granite in big slabs. Both are dark. The difference is the size of the pieces and how
# much has been ground into them, and that is enough to tell them apart under your feet.
def floor(name, base, seed, tile=.30, speck=.05, gum=90, joint=None, vary=.035):
    if not want(name): return
    S = 1536; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S * tile / 4.5; u, v = x % q, y % q; n = int(round(S / q)); tid = (np.floor(y / q) * n + np.floor(x / q)).astype(int) % (n * n); r = np.random.default_rng(seed); t = r.normal(0, 1, n * n); e = np.minimum(np.minimum(u, q - u), np.minimum(v, q - v)); g = np.clip((e - 1.4) / 1.4, 0, 1); c = base * (1 + vary * t[tid])[..., None]
    n1, n2 = noise(S, S, [(600, 1), (200, .7), (70, .4)], seed + 1), noise(S, S, [(28, 1), (9, .8), (4, .5)], seed + 2); sp = r.random((S, S)).astype('f4'); c = c + ((sp > .96) * speck - (sp < .06) * speck * 1.2)[..., None]; c = c * (.93 + .09 * n1 + .035 * n2)[..., None]   # even stone; the light pools do the variation, not black blotches in the paint
    c = c * g[..., None] + (base * .40 if joint is None else joint) * (.7 + .6 * n2)[..., None] * (1 - g[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(gum): a, b = r.random(2) * S; s = r.uniform(3, 8); d.ellipse((a - s, b - s * .7, a + s, b + s * .7), fill=(24, 22, 20, int(r.uniform(28, 80))))
    for _ in range(7 if gum > 40 else 2): a, b = r.random(2) * S; d.line([(a + i * r.uniform(16, 55), b + r.normal(0, 24)) for i in range(6)], fill=(40, 38, 34, 110), width=2)
    normal(name, blur(g, 1.2) * .9 + n2 * .22 + t[tid] * .05, 1.1); save(name, np.asarray(im).astype('f4') / 255)
# Measured on even floor in the walks, the Center reads #2b2e2d to #545b66 and the lower
# concourse #47433d, with a narrow spread once people and reflections are left out. Camera
# exposure moves a lot between walks, so these keep the dark gray brown and the order of the
# rooms rather than chasing one frame's brightness.
floor('fs_floor', rgb(.175, .160, .140), 101, speck=.018, gum=70)
floor('fs_ac_floor', rgb(.150, .136, .118), 105, tile=.30, speck=.016, gum=80)   # dark gray stone, the darkest thing under the lamps
# The mezzanine strip itself is not the underpass. Even floor in the two named walk frames
# measures about a quarter of the lit wall in linear light, so the strip gets browner stone
# and the wider tubes in the builder put their soft pools on it.
floor('fs_mezz_floor', rgb(.195, .172, .150), 106, tile=.30, speck=.014, gum=35)
# Both J levels are the exception to Fulton's dark floors. Even tile in the walks runs
# about a third to three quarters of the lit white wall in linear light, warm tan where
# the lamps are warm and gray where they are not, and long lamp reflections lie on it.
# The soft in the name is the surface. The renderer gives fs_ names ending in floor
# cloth roughness, which killed those reflections however pale the paint got, and a
# plainer floor surface washed the far end white. This one keeps soft lamp pools.
# The colours are laid out, not mixed: one even warm tan field, with darker gray tile
# along the walls and across the platforms at every column. Joints are dark and thin.
# Ten tan tiles run across the passage between its borders, which makes them 30 cm.
floor('fs_soft_jz', rgb(.35, .31, .24), 102, tile=.30, speck=.012, gum=45, joint=rgb(.13, .12, .11), vary=.010)
floor('fs_soft_jz_gray', rgb(.19, .19, .18), 114, tile=.30, speck=.010, gum=35, joint=rgb(.09, .09, .085), vary=.010)
floor('fs_hall_floor', rgb(.185, .170, .150), 103, speck=.018, gum=50)
floor('fs_william_floor', rgb(.160, .145, .125), 104, tile=.30, speck=.020, gum=90)   # dark and worn, the oldest floor on the route
floor('fs_granite', rgb(.075, .072, .069), 107, .90, .09, 8)
# Enough paint for about four times the old rendered floor, and a surface of its own so the tubes can actually lie on it.
# The old near-black floor had cloth roughness, so its light could not come from the
# lamps however many there were. This one takes a broad sheen in the middle distance
# and still falls away toward the feet of the walls.
def dey_floor():
    # Long brown-gray tiles laid like bricks across the passage, .30 m along the walk
    # and .60 m across it, with alternate rows offset by half a tile. Near the feet the
    # walk measures about 87, 78, 66, so this is browner and a little darker than the
    # neutral gray square grid that came before it.
    if not want('fs_soft_dey'): return
    S = 1536; y, x = np.mgrid[0:S, 0:S].astype('f4'); qx, qy = S * .30 / 4.5, S * .60 / 4.5
    col = np.floor(x / qx); yo = (y + (col % 2) * qy / 2) % S; row = np.floor(yo / qy)
    u, v = x % qx, yo % qy; r = np.random.default_rng(411); tid = (row * 15 + col).astype(int) % 2003; t = r.normal(0, 1, 2003)[tid]
    e = np.minimum(np.minimum(u, qx - u), np.minimum(v, qy - v)); g = np.clip((e - 1.2) / 1.4, 0, 1)
    base = rgb(.135, .118, .098); c = base * (1 + .035 * t)[..., None]
    n1, n2 = noise(S, S, [(600, 1), (200, .7), (70, .4)], 412), noise(S, S, [(28, 1), (9, .8), (4, .5)], 413)
    sp = r.random((S, S)).astype('f4'); c = c + ((sp > .96) * .010 - (sp < .06) * .012)[..., None]
    c = c * (.93 + .09 * n1 + .035 * n2)[..., None]
    c = c * g[..., None] + rgb(.065, .058, .050) * (.7 + .6 * n2)[..., None] * (1 - g[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(25):
        a, b = r.random(2) * S; q = r.uniform(3, 8); d.ellipse((a - q, b - q * .7, a + q, b + q * .7), fill=(24, 22, 20, int(r.uniform(28, 80))))
    normal('fs_soft_dey', blur(g, 1.2) * .9 + n2 * .22 + t * .05, 1.1); save('fs_soft_dey', np.asarray(im).astype('f4') / 255)
dey_floor()
def checked():
    # Maiden Lane's checked stone: small tan and brown squares laid on the diagonal.
    # The light tile in the walk measures about 136, 113, 81. Big black and white
    # squares square to the walls read as a diner, not as this entry.
    if not want('fs_checked'): return
    S = 1536; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S / 8; u, v = x + y, x - y
    dark = ((np.floor(u / q) + np.floor(v / q)) % 2)[..., None]
    n1, n2 = noise(S, S, [(500, 1), (120, .6), (28, .35)], 413), noise(S, S, [(30, 1), (8, .6)], 414)
    c = rgb(.44, .37, .27)[None, None] * (1 - dark) + rgb(.20, .17, .15)[None, None] * dark
    c = c * (.90 + .13 * n1 + .035 * n2)[..., None]
    e = np.minimum(np.minimum(u % q, q - u % q), np.minimum(v % q, q - v % q)) / math.sqrt(2); g = np.clip((e - 1.2) / 1.6, 0, 1)
    c = c * g[..., None] + rgb(.13, .11, .10)[None, None] * (1 - g[..., None])
    normal('fs_checked', blur(g, 1.0) + n2 * .15, .8); save('fs_checked', c)
checked()
# The concourse floor is plain dark slate in large stones. The walks show thin joints and
# stones that differ by a hair, not speckled tile and not a pattern of pale spots. The
# shader adds only a faint streak from the real lamp strips at a low angle.
def slate():
    if not want('wet_fs_slate'): return
    S = 1536; y, x = np.mgrid[0:S, 0:S].astype('f4')
    # 1.5 by .75 m stones on the 4.5 m sheet, alternate rows offset by half a stone
    row = np.floor(y / (S / 6)).astype(int); xo = (x + (row % 2) * S / 6) % S
    col = np.floor(xo / (S / 3)).astype(int); r = np.random.default_rng(108)
    tone = r.uniform(-1, 1, (6, 3))[row, col]; warm = r.uniform(-1, 1, (6, 3))[row, col]
    u, v = xo % (S / 3), y % (S / 6); e = np.minimum(np.minimum(u, S / 3 - u), np.minimum(v, S / 6 - v))
    joint = np.clip((e - 1.2) / 1.6, 0, 1)
    base = rgb(.090, .078, .069)[None, None] * (1 + .055 * tone)[..., None]
    base = base * np.stack([1 + .025 * warm, np.ones_like(warm), 1 - .025 * warm], -1)
    c = base * (.97 + .045 * noise(S, S, [(500, 1), (140, .5)], 109) + .018 * noise(S, S, [(24, 1)], 110))[..., None]
    c = c * (.42 + .58 * joint)[..., None]
    normal('wet_fs_slate', blur(joint, 1.0) + tone * .015, .7); save('wet_fs_slate', c)
slate()
floor('fs_underpass_floor', rgb(.155, .140, .120), 111, .30, .012, 6)   # 30 cm brown gray tile; the old paint was near black and shine was doing all the work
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
ceiling('fs_ceiling', rgb(.78, .76, .70), 109)
def dark_ceiling():
    # The A C mezzanine ceiling is dark perforated metal. Its triangular fluorescent tubes
    # are real lamp geometry in the builder, because painted tubes neither glow nor light
    # the floor, and the general hall lamps hanging under them erased the pattern anyway.
    if not want('fs_dark_ceiling'): return
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(420, 1), (110, .5)], 113)
    c = rgb(.34, .37, .42)[None, None] * (.86 + .22 * n1)[..., None]   # dark perforated metal you can still read behind the tubes
    dot = ((x % 18 - 9) ** 2 + (y % 18 - 9) ** 2) < 9; c[dot] *= .38
    for q in (0, S // 2):
        for a in (x, y): d = np.minimum(np.abs(a - q), S - np.abs(a - q)); c *= (1 - .45 * np.exp(-(d / 2.0) ** 2))[..., None]
    normal('fs_dark_ceiling', 1 - dot * .5, .8); save('fs_dark_ceiling', c)
dark_ceiling()
ceiling('fs_ceiling_old', rgb(.74, .71, .65), 127)
ceiling('fs_william_ceiling', rgb(.72, .69, .62), 128)   # pale cream in every walk frame, with the pipes dark against it
ceiling('fs_ceiling_new', rgb(.80, .81, .82), 131, 1.5, True)
ceiling('fs_concourse_ceiling', rgb(.23, .215, .195), 132, 1.5, True)   # the concourse exception: dark warm panels, with the lamp lines doing the work
ceiling('fs_underpass_ceiling', rgb(.16, .165, .175), 133, 1.5, False)   # glossy dark paint, nearly black between the coves
ceiling('fs_jz_ceiling', rgb(.78, .72, .60), 134, 1.5, False)   # pale taupe over the J platforms; the darkness belongs over the tracks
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
steel('fs_blue', rgb(.055, .125, .35), 201)   # clearly blue in the light, which is where people see it
steel('fs_green', rgb(.07, .19, .13), 207)
steel('fs_red', rgb(.34, .125, .095), 211)   # brick red, not the near black the shaded photos sample
steel('fs_cream', rgb(.76, .74, .68), 213, .18)
steel('fs_charcoal', rgb(.25, .26, .29), 217, .22)
if want('fs_column_steel'):
    # Concourse columns are dark brushed steel, darker than the walls, with the grain running
    # up the column and a seam where the cladding sheets meet. Shared pale brushed steel made
    # them white drums, because the renderer's room reflection multiplies a pale colour. The
    # name avoids steel_ as well: that metal mirror put a sharp horizon line round each column.
    S = 512; r = np.random.default_rng(219); x = np.arange(S, dtype='f4')
    grain = sum(a * np.sin(2 * np.pi * (k * x / S + r.random())) for k, a in ((3, .035), (17, .045), (61, .035), (173, .025)))
    c = rgb(.21, .21, .215)[None, None] * (1 + grain[None, :, None]) * np.ones((S, 1, 1), 'f4')
    c = c * (.985 + .03 * noise(S, S, [(300, 1)], 220))[..., None]
    c[:, [0, 1, S // 2, S // 2 + 1]] *= .45; c[:, [2, S // 2 + 2]] *= 1.35
    flat_normal('fs_column_steel'); save('fs_column_steel', c)
if want('frame_mesh'):
    # Perforated steel you look through, with real holes in the picture. The frame_ name is
    # what puts it in the renderer's holes layer, the same way the window frames work; as
    # fs_mesh it was an opaque plate, which is why every railing read as a solid black board.
    # About half the sheet is open and the steel that remains is mid gray. The holes were
    # three times this size once, and standing next to a rail showed big round dots.
    S = 2048; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(440, 1), (140, .6), (44, .35)], 231)
    dx = ((x + (np.floor(y / 4) % 2) * 2) % 4) - 2; dy = (y % 4) - 2; e = np.sqrt(dx * dx + dy * dy)
    alpha = np.clip((e - 1.33) / .4, 0, 1)   # holes a third of the old ones, so the sheet reads as a gray veil up close
    c = rgb(.34, .36, .38)[None, None] * (.84 + .24 * n1)[..., None]
    c = np.concatenate([c, alpha[..., None]], -1)
    normal('frame_mesh', n1 * .1, .4); save('frame_mesh', c)
if want('fs_shiny_mirror'):
    # The cone is a net of diamond shaped metal panels. Each panel is a plain gray a little
    # different from the next, with dark seams between them and no weather in it. The builder
    # wraps this sheet about eight times round the cone, so a panel stays large enough to
    # count. Warm glints and noise streaks used to turn the same sheet into rain at night.
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4')
    dist = lambda a: np.minimum(a % 256, 256 - a % 256) / math.sqrt(5)
    e = np.minimum(dist(x * 2 + y), dist(x * 2 - y))
    cell = ((np.floor((x * 2 + y) / 256).astype(int) * 17 + np.floor((x * 2 - y) / 256).astype(int) * 31) % 113)
    r = np.random.default_rng(239); tone = r.uniform(-1, 1, 113)[cell]; cool = r.uniform(-1, 1, 113)[cell]
    base = .46 + .13 * tone
    c = np.stack([base * (1 - .05 * cool), base, base * (1 + .10 * cool)], -1).astype('f4')
    c *= (.97 + .05 * noise(S, S, [(500, 1)], 237))[..., None]
    seam = np.clip((e - 3.0) / 2.0, 0, 1)
    c = c * seam[..., None] + rgb(.07, .075, .085)[None, None] * (1 - seam[..., None])
    normal('fs_shiny_mirror', seam * 1.4, 1.1); save('fs_shiny_mirror', c)
if want('fs_bronze'):
    # The old 4 5 end: aged bronze on the same 4.5 m by 3.05 m bay as the walls, three bays to a sheet and
    # tileable sideways, because the pilaster on each edge is half of one pilaster. Mullioned dark glass
    # over a mid rail, a plain raised panel under it, and a louvered air vent low in every bay.
    n1 = noise(H, W, [(620, 1), (190, .65), (58, .35)], 241); runs = noise(6, W, [(90, 1), (26, .7)], 242)[:1].repeat(H, 0)
    patina = np.clip(noise(H, W, [(420, 1), (130, .6), (40, .3)], 243) * 1.7 - .84, 0, 1)
    c = rgb(.34, .33, .32)[None, None] * (.72 + .34 * n1 + .07 * runs)[..., None]   # grey granite carries the wall; the bronze is only its gates and window
    c = c * (1 - patina[..., None] * .38) + rgb(.23, .37, .33)[None, None] * patina[..., None] * .38
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    box = lambda x0, z1, x1, z0, f: d.rectangle((*px(x0, z1), *px(x1, z0)), fill=f)
    hi, mid, low, dark = (164, 136, 92), (116, 92, 60), (78, 62, 40), (48, 38, 26)
    box(0, 3.05, ACROSS, 2.90, (72, 58, 38)); box(0, 2.90, ACROSS, 2.865, hi); box(0, 1.63, ACROSS, 1.545, (80, 64, 40)); box(0, 1.63, ACROSS, 1.61, hi)
    box(0, .20, ACROSS, 0, (54, 46, 36)); box(0, .20, ACROSS, .175, (130, 108, 74))
    r = np.random.default_rng(247)
    for cx in (.75, 2.25, 3.75):
        box(cx - .65, 2.865, cx + .65, 1.63, dark); box(cx - .615, 2.83, cx + .615, 1.665, (30, 33, 38))
        for j in range(9):   # a dim room behind the glass, not a mirror and not a black hole
            z = 1.78 + j * .115; box(cx - .58, z + .045, cx + .58, z, (86, 72, 52, int(r.uniform(16, 46))))
        for a in (cx - .48, cx + .06): d.polygon([px(a, 2.83), px(a + .16, 2.83), px(a - .10, 1.665), px(a - .22, 1.665)], fill=(206, 214, 220, 30))
        for x in np.arange(cx - .615, cx + .62, .3075): box(x - .023, 2.85, x + .023, 1.645, mid); box(x - .023, 2.85, x - .014, 1.645, hi); box(x + .014, 2.85, x + .023, 1.645, dark)
        for z in (2.47, 2.05): box(cx - .63, z + .024, cx + .63, z - .024, mid); box(cx - .63, z + .024, cx + .63, z + .013, hi)
        box(cx - .65, 1.545, cx + .65, .20, (66, 54, 38))
        for q in (cx - .285, cx + .285):
            box(q - .26, 1.46, q + .26, 1.00, low); box(q - .215, 1.405, q + .215, 1.055, (128, 102, 66)); box(q - .215, 1.405, q + .215, 1.38, hi); box(q - .215, 1.08, q + .215, 1.055, dark)
            for a2, b in (px(q - .18, 1.37), px(q + .18, 1.37), px(q - .18, 1.09), px(q + .18, 1.09)): d.ellipse((a2 - 5, b - 5, a2 + 5, b + 5), fill=(70, 56, 36))
        box(cx - .46, .92, cx + .46, .30, dark); box(cx - .425, .885, cx + .425, .335, (30, 26, 20))
        for z in np.linspace(.39, .85, 10): box(cx - .40, z + .026, cx + .40, z, (178, 146, 96)); box(cx - .40, z, cx + .40, z - .014, (16, 13, 10))
        box(cx - .018, .92, cx + .018, .30, mid)
    for x in (0, 1.5, 3.0, 4.5):   # pilasters, half of one on each edge so the sheet repeats
        box(x - .085, 3.05, x + .085, 0, (118, 94, 60)); box(x - .085, 3.05, x - .062, 0, dark); box(x + .062, 3.05, x + .085, 0, hi); box(x - .045, 3.05, x + .045, 2.90, (86, 68, 42))
        for z in np.arange(.32, 2.95, .30):
            a, b = px(x, z); d.ellipse((a - 6, b - 6, a + 6, b + 6), fill=(70, 56, 36)); d.ellipse((a - 5, b - 6, a + 3, b + 2), fill=(196, 166, 112))
    a = np.asarray(im).astype('f4') / 255
    a = a * (.82 + .26 * n1 + .08 * noise(H, W, [(90, 1), (26, .7), (8, .4)], 244) + .06 * runs)[..., None]   # age over the panels too, or they read as flat paint
    aged = np.clip((a[..., 0] - a[..., 2] - .02) * 6, 0, 1) * patina; a = a * (1 - aged[..., None] * .42) + rgb(.23, .37, .33)[None, None] * aged[..., None] * .42
    grime = np.clip(n1 * 1.3 - .62, 0, 1) * .18 + np.clip((.35 - (TALL - np.arange(H)[:, None] / H * TALL)), 0, 1) * .25
    normal('fs_bronze', n1 * .35 + patina * .2, .7); save('fs_bronze', a * (1 - grime[..., None] * rgb(.7, .8, .9)))

if want('fs_william_brick'):
    # Red brick for the mezzanine piers and bays. One sheet is about 1.8 m, with lime mortar,
    # fired colours that run from orange to almost purple, and a dark wash low down.
    S = 1024; r = np.random.default_rng(271); im = Image.new('RGB', (S, S), (150, 136, 118)); d = ImageDraw.Draw(im)
    for j in range(24):
        y = j * S / 24
        for i in range(-1, 9):
            x = (i + (j % 2) * .5) * S / 8; c = np.array([142, 78, 62], 'f4') * r.normal(1, .16)
            if r.random() < .12: c = np.array([104, 64, 66], 'f4') * r.normal(1, .1)
            if r.random() < .10: c = np.array([168, 96, 68], 'f4') * r.normal(1, .1)
            d.rectangle((x + 3, y + 3, x + S / 8 - 3, y + S / 24 - 3), fill=tuple(int(v) for v in np.clip(c, 0, 255)))
            for _ in range(14):
                a, b = x + r.uniform(6, S / 8 - 6), y + r.uniform(5, S / 24 - 5); d.ellipse((a - r.uniform(2, 9), b - 2, a + r.uniform(2, 9), b + 2), fill=tuple(int(v) for v in np.clip(c * r.uniform(.72, 1.14), 0, 255)))
    a = np.asarray(im).astype('f4') / 255; n1 = noise(S, S, [(420, 1), (130, .6), (36, .35)], 272)
    a = a * (.78 + .30 * n1)[..., None]; normal('fs_william_brick', n1 * .5, 1.0); save('fs_william_brick', a)
if want('fs_william_map'):
    # Our own wall map in a case: a downtown street grid, a river, and coloured lines with stops.
    # It is a drawing of the idea of the thing, not a copy of anybody's map, and it reads at the
    # distance a player passes it from.
    r = np.random.default_rng(279); im = Image.new('RGB', (1024, 768), (226, 224, 212)); d = ImageDraw.Draw(im)
    d.polygon([(760, 0), (1024, 0), (1024, 768), (860, 768), (800, 520), (830, 300), (780, 120)], fill=(146, 184, 206))
    d.polygon([(0, 640), (300, 600), (560, 700), (700, 768), (0, 768)], fill=(158, 192, 210))
    for x in np.arange(-100, 900, 34): d.line([(x, 0), (x + 180, 768)], fill=(198, 196, 186), width=5)
    for y in np.arange(0, 800, 30): d.line([(0, y), (860, y - 70)], fill=(202, 200, 190), width=5)
    for _ in range(240):
        x, y = r.uniform(10, 780), r.uniform(10, 700); d.rectangle((x, y, x + r.uniform(8, 26), y + r.uniform(6, 16)), fill=(214, 210, 196))
    for pts, c in ((((120, 0), (220, 240), (300, 430), (430, 768)), (200, 40, 36)),
            (((330, 0), (360, 260), (420, 470), (560, 768)), (16, 130, 76)),
            (((0, 330), (260, 350), (520, 330), (820, 390)), (20, 60, 150)),
            (((520, 0), (500, 240), (470, 470), (520, 700)), (140, 92, 50)),
            (((0, 520), (300, 480), (620, 520), (900, 600)), (230, 180, 20))):
        d.line(pts, fill=c, width=13, joint='curve')
        for a, b in zip(pts, pts[1:]):
            for t in np.linspace(0, 1, 6):
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill='white', outline=(30, 30, 30), width=3)
    d.rectangle((0, 0, 1024, 58), fill=(24, 24, 26)); d.text((28, 29), 'Downtown', font=font(38), fill='white', anchor='lm')
    for i, c in enumerate(((200, 40, 36), (200, 40, 36), (20, 60, 150), (20, 60, 150))):
        x = 820 + i * 48; d.ellipse((x - 18, 11, x + 18, 47), fill=c)
    flat_normal('fs_william_map'); save('fs_william_map', np.asarray(im).astype('f4') / 255 * (.94 + .08 * noise(768, 1024, [(300, 1), (70, .5)], 281))[..., None])

# ---- signs. The service colors come from the plan when there is one, so a sign can never disagree with a
# train. Without one they are the colors those services always wear.
PLAN = [l.split() for l in open(WHERE + '/fulton_st.plan')] if os.path.exists(WHERE + '/fulton_st.plan') else []
SERVICE = [dict(zip(('train', 'letter', 'color', 'ring', 'ink', 'toward', 'bound', 'row', 'cars'), l[1:])) for l in PLAN if l and l[0] == 'service']
FACE = {l: (c, '#FFFFFF') for l, c in (('A', '#0039A6'), ('C', '#0039A6'), ('E', '#0039A6'), ('2', '#EE352E'), ('3', '#EE352E'), ('4', '#009952'), ('5', '#009952'), ('J', '#8E5C33'), ('Z', '#8E5C33'), ('R', '#FCCC0A'), ('W', '#FCCC0A'), ('1', '#EE352E'), ('6', '#009952'))}
FACE.update({s['letter']: (s['color'], s['ink']) for s in SERVICE}); FACE['R'] = FACE['W'] = ('#FCCC0A', '#111111')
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

if want('fs_circles'):
    # The row of lit route circles over the entrance, in our own drawing
    im = Image.new('RGB', (2048, 128), (18, 19, 22)); d = ImageDraw.Draw(im)
    letters = 'ACJZRW12345'
    for i, l in enumerate(letters): bullet(d, 110 + i * 184, 64, 52, l if l in FACE else 'A')
    flat_normal('fs_circles'); save('fs_circles', np.asarray(im).astype('f4') / 255)
if want('fs_totem'):
    im = Image.new('RGB', (256, 1024), (16, 17, 19)); d = ImageDraw.Draw(im)
    for i, l in enumerate('ACJZ2345'): bullet(d, 128, 84 + i * 118, 48, l)
    flat_normal('fs_totem'); save('fs_totem', np.asarray(im).astype('f4') / 255)
if want('fs_center_name'):
    im = Image.new('RGB', (1024, 96), (22, 24, 28)); d = ImageDraw.Draw(im)
    d.text((512, 50), 'Fulton Center', font=font(62), fill=(238, 240, 244), anchor='mm')
    flat_normal('fs_center_name'); save('fs_center_name', np.asarray(im).astype('f4') / 255)
if want('fs_directory'):
    # A level directory with no real tenant names on it
    r = np.random.default_rng(293); im = Image.new('RGB', (768, 1024), (214, 220, 224)); d = ImageDraw.Draw(im)
    for i in range(90): d.line([(0, i * 12), (768, i * 12 - 40)], fill=(198, 206, 212), width=2)
    rows = (('LEVEL 3', 'Coffee   Books', (22, 130, 116)), ('LEVEL 2', 'Market   News', (28, 90, 160)),
        ('STREET LEVEL', 'Doors to Broadway and Fulton St', (24, 24, 28)), ('CONCOURSE', 'Entry   4 5   Shops', (130, 40, 90)),
        ('LOWER CONCOURSE', 'A C   J Z   2 3   Dey St', (30, 60, 130)))
    for i, (a, b, col) in enumerate(rows):
        y = 90 + i * 182; d.text((52, y), a, font=font(44), fill=col, anchor='lm'); d.line([(52, y + 42), (716, y + 42)], fill=col, width=4)
        d.text((52, y + 88), b, font=font(30, 0), fill=(52, 58, 66), anchor='lm')
    flat_normal('fs_directory'); save('fs_directory', np.asarray(im).astype('f4') / 255)
if want('fs_ads'):
    # One bright ribbon of screens round the balcony rim: our own slow pictures in blue,
    # violet and white, with no brands and no words. The pictures are large and soft,
    # because a player reads the colour and its light on the floor, not tiny text.
    W2, H2 = 2048, 192; y, x = np.mgrid[0:H2, 0:W2].astype('f4'); u = x / W2; v = y / H2
    stops = np.array([[.02, .22, .95], [.10, .55, 1.0], [.38, .18, .92], [.75, .82, 1.0],
        [.08, .35, 1.0], [.55, .22, .95], [.90, .94, 1.0], [.03, .28, .90]], 'f4')
    q = (u * len(stops)) % len(stops); i = np.floor(q).astype(int); f = (q - i)[..., None]
    f = f * f * (3 - 2 * f); c = stops[i] * (1 - f) + stops[(i + 1) % len(stops)] * f
    for cx, cy, sx, sy, col, k in ((.12, .45, .07, .30, (1, 1, 1), .85), (.31, .62, .05, .22, (.4, .8, 1), .7),
            (.47, .38, .08, .34, (1, .95, 1), .9), (.66, .58, .06, .26, (.65, .4, 1), .75),
            (.82, .42, .07, .30, (1, 1, 1), .9), (.94, .66, .04, .20, (.3, .7, 1), .7)):
        dx = np.minimum(np.abs(u - cx), 1 - np.abs(u - cx))
        c += np.array(col, 'f4') * (k * np.exp(-(dx / sx) ** 2 - ((v - cy) / sy) ** 2))[..., None]
    c *= (1.15 - .35 * np.abs(v - .5))[..., None]
    c[:5] *= .25; c[-5:] *= .25
    flat_normal('fs_ads'); save('fs_ads', np.clip(c, 0, 1))
if want('fs_skylight'):
    # Dark December glass. The mullions themselves are geometry over this.
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(420, 1), (130, .5)], 301)
    c = rgb(.045, .065, .10)[None, None] * (.75 + .55 * n1)[..., None]
    r = np.random.default_rng(303)
    for _ in range(90):
        a, b = r.random(2) * S; c += rgb(.35, .30, .20)[None, None] * np.exp(-(((x - a) / 5) ** 2 + ((y - b) / 5) ** 2))[..., None] * .35
    normal('fs_skylight', n1 * .2, .5); save('fs_skylight', c)

if want('fs_dey_signs'):
    # Exact boards for Dey St and the four entrances, on their own sheet because the
    # hanging sheet is nearly full. Arrows here point along the route a reader is on.
    rows = [
        (5.2, ['Entry', '(ACJZ2345)']),
        (4.6, ['Exit', 'Dey St & Broadway']),
        (4.6, ['Exit', 'John St']),
        (5.6, ['v', '(ACJZ2345)', 'Fulton Center']),
        (4.2, ['Entry', '(45)', 'Maiden Lane']),
        (5.0, ['Exit', 'Maiden Lane & Broadway']),
        (4.6, ['Entry', '(23)', 'William St']),
        (5.0, ['Exit', 'William St & John St']),
        (4.6, ['@', 'Elevator to', '(ACJZ2345)']),
        (5.4, ['^', 'Fulton Center', '(ACJZ2345)']),
        (4.6, ['Exit', 'Nassau St & Fulton St']),
        (4.6, ['v', '(JZ)', 'Nassau St']),
        (5.0, ['Dey St passage', '|', 'closed']),
        (5.4, ['^', 'Dey St & Broadway', '@']),
        (4.6, ['Fulton Street', '(45)']),
        (4.6, ['24 hour booth']),
    ]
    S = Image.new('RGB', (1024, 192 * len(rows)), (15, 15, 16))
    for i, (w, items) in enumerate(rows): S.paste(long_board(w, items), (0, 192 * i))
    flat_normal('fs_dey_signs'); save('fs_dey_signs', np.asarray(S).astype('f4') / 255)
if want('fs_plaque'):
    # A dark historic plaque in a bronze frame, with ruled lines rather than copied words
    im = Image.new('RGB', (512, 384), (38, 32, 24)); d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 498, 370), outline=(176, 142, 88), width=6); d.rectangle((34, 34, 478, 350), outline=(120, 96, 60), width=2)
    d.text((256, 82), 'CORBIN BUILDING', font=font(38), fill=(204, 172, 112), anchor='mm')
    r = np.random.default_rng(421)
    for i in range(8):
        y = 140 + i * 24; w = r.uniform(300, 400); d.line([(256 - w / 2, y), (256 + w / 2, y)], fill=(166, 142, 100), width=4)
    flat_normal('fs_plaque'); save('fs_plaque', np.asarray(im).astype('f4') / 255)
if want('fs_downtown_signs'):
    # The exact secondary boards round the downtown escalator, the glass doors and the fare
    # area. The hanging sign sheet only has a few places left, and later steps need them, so
    # these flat boards live on their own sheet in the same drawing style. Rows run top to
    # bottom in the order the builder asks for them.
    rows = [
        (6.4, ['^', '(ACJZ23)', 'Uptown &\nDowntown', 'Downtown &\nBrooklyn', '(45)']),
        (4.6, ['^', 'Exit', 'Downtown &\nBrooklyn', '(45)']),
        (4.2, ['^', '#', 'Escalator to\nDowntown & Brooklyn', '(45)']),
        (4.2, ['^', '@', 'Elevator to\nDowntown & Brooklyn', '(45)']),
        (7.4, ['^', 'Cortlandt St & Broadway\n9/11 Memorial', 'Exit', '@', 'Elevator to\nDey St & Broadway', '^']),
        (2.6, ['blue', '@', 'Boarding Area']),
        (6.2, ['^', 'Exit', 'Fulton St, Church St & Broadway\n9/11 Memorial']),
        (5.6, ['^', 'Exit', 'Cortlandt St & Broadway\n9/11 Memorial']),
        (8.2, ['^', 'Exit', '@', 'Elevator to', '(ACJZ23)', '& Uptown & The Bronx\nFulton St & Broadway', '(45)', '24 hour\nbooth']),
        (8.6, ['Downtown & Brooklyn\nvia Express', '(4)', 'to Crown Hts-Utica Av\nLate nights to New Lots via Local', '(5)', 'to Flatbush Av\nWeekends to Bowling Green']),
        (4.2, ['Uptown &\nThe Bronx', '(45)', '>']),
        (5.4, ['@', 'Elevator to', '(ACJZ23)', 'Upper Concourse']),
        (5.0, ['Exit', 'John Street   Dey Street\nBroadway']),
        (5.6, ['(AC)', 'one level down', '|', '(23)', '& to Broad St\nvia A C platform']),
        (5.2, ['^', 'Downtown', '(45)', '|', 'Dey St passage']),
        (2.2, ['24 hour booth']),
    ]
    S = Image.new('RGB', (1024, 192 * len(rows)), (15, 15, 16))
    for i, (w, items) in enumerate(rows): S.paste(long_board(w, items), (0, 192 * i))
    flat_normal('fs_downtown_signs'); save('fs_downtown_signs', np.asarray(S).astype('f4') / 255)
if want('fs_underpass_panel'):
    # The wall panel just inside the mezzanine join, in the words the walks let me read.
    # Every arrow finds the platform it names: downtown back west, Jamaica straight east,
    # and Broad St down through the A C because there is no other way to it from here.
    im = Image.new('RGB', (1024, 768), (14, 14, 15)); d = ImageDraw.Draw(im)
    rows = [(96, 'left'), (288, 'right'), (480, 'down right'), (672, 'down right')]
    for y, _ in rows[1:]: d.line([(18, y - 96), (1006, y - 96)], fill=(220, 220, 216), width=3)
    arrow(d, 76, 96, 58, 'left'); d.text((158, 96), 'Downtown & Brooklyn', font=font(58), fill='white', anchor='lm')
    for i, l in enumerate('45'): bullet(d, 790 + i * 112, 96, 50, l)
    for i, l in enumerate('JZ'): bullet(d, 76 + i * 112, 288, 50, l)
    d.text((258, 252), 'To Jamaica Center', font=font(56), fill='white', anchor='lm')
    d.text((258, 326), 'straight ahead', font=font(50, 0), fill='white', anchor='lm'); arrow(d, 928, 288, 58, 'right')
    for i, l in enumerate('JZ'): bullet(d, 76 + i * 112, 480, 50, l)
    d.text((258, 440), 'To Broad Street', font=font(56), fill='white', anchor='lm')
    d.text((258, 518), 'Via', font=font(48, 0), fill='white', anchor='lm')
    for i, l in enumerate('AC'): bullet(d, 386 + i * 74, 518, 32, l)
    d.text((540, 518), 'platform', font=font(48, 0), fill='white', anchor='lm'); arrow(d, 928, 480, 58, 'down right')
    for i, l in enumerate('AC23'): bullet(d, 76 + i * 112, 672, 50, l)
    d.text((548, 672), '1 level down', font=font(54), fill='white', anchor='lm'); arrow(d, 928, 672, 58, 'down right')
    flat_normal('fs_underpass_panel'); save('fs_underpass_panel', np.asarray(im).astype('f4') / 255)
if want('fs_screens'):
    # Blue service screens and a pale information panel, drawn from scratch with no real
    # departures or words anyone could act on
    r = np.random.default_rng(311); im = Image.new('RGB', (1024, 512), (8, 18, 42)); d = ImageDraw.Draw(im)
    for x0 in (24, 356):
        d.rectangle((x0, 24, x0 + 308, 488), fill=(10, 34, 86), outline=(70, 130, 200), width=3)
        d.rectangle((x0, 24, x0 + 308, 76), fill=(16, 58, 130))
        for i in range(9):
            y = 104 + i * 42; bullet(d, x0 + 34, y, 15, '45'[i % 2])
            d.rectangle((x0 + 66, y - 7, x0 + r.uniform(170, 238), y + 7), fill=(205, 225, 250))
            d.rectangle((x0 + 252, y - 7, x0 + 288, y + 7), fill=(120, 220, 160))
    d.rectangle((690, 24, 1000, 488), fill=(218, 226, 230), outline=(90, 100, 110), width=3)
    d.rectangle((690, 24, 1000, 82), fill=(24, 70, 130))
    for i in range(11):
        y = 118 + i * 33; d.rectangle((722, y, 722 + r.uniform(110, 240), y + 10), fill=(90, 104, 120))
    flat_normal('fs_screens'); save('fs_screens', np.asarray(im).astype('f4') / 255)
if want('fs_shutter'):
    S = 512; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(300, 1), (70, .5), (18, .3)], 313)
    slat = .72 + .28 * np.sin(y / S * 24 * 2 * math.pi); c = rgb(.42, .44, .46)[None, None] * (slat * (.86 + .18 * n1))[..., None]
    c *= (1 - .35 * np.clip((y / S - .86) / .14, 0, 1))[..., None]
    normal('fs_shutter', slat * 2 + n1 * .2, 1.0); save('fs_shutter', c)

if want('fs_signs'):
    B = json.load(open(WHERE + '/fulton_st_boards.json')); S = Image.new('RGB', (2048, 6144), (15, 15, 16)); assert len(B) <= 64, len(B)
    for i, b in enumerate(B): S.paste(long_board(b[1], b[2]), (1024 * (i % 2), 192 * (i // 2)))
    a = np.asarray(S).astype('f4') / 255; q = noise(6144, 2048, [(300, 1), (60, .6)], 5); flat_normal('fs_signs'); save('fs_signs', a * (.90 + .10 * q[..., None]) + .008 * q[..., None])
if want('fs_glow_band'):
    # The lit band on the north mezzanine wall: saturated blue, cyan and magenta panels
    # in our own drawing, one sheet for a long run so the colours change along the walk.
    W2, H2 = 2048, 96; y, x = np.mgrid[0:H2, 0:W2].astype('f4'); u = x / W2; v = y / H2
    stops = np.array([[0, .25, 1.0], [0, .80, 1.0], [.05, .95, .85], [.75, .10, .95], [1.0, .15, .75],
        [.10, .20, 1.0], [0, .75, 1.0], [.55, .20, 1.0], [0, .30, 1.0]], 'f4')
    panel = np.minimum((u * 24).astype(int), 23); order = np.array([0,1,2,1,3,4,3,5,6,1,0,7,4,3,1,2,6,5,0,1,3,7,1,0])
    c = stops[order[panel]] * (1.12 - .38 * np.abs(v - .5))[..., None]
    c = c * (.94 + .10 * np.sin(u * 240) * np.sin(v * 9))[..., None]
    c[:, ::85] *= .18; c[:4] *= .25; c[-4:] *= .25
    flat_normal('fs_glow_band'); save('fs_glow_band', np.clip(c, 0, 1))
if want('fs_glow_ads'):
    # Six original digital screens with no brands or sales words: a river, a skyline, a
    # train window, fruit, a map of invented lines, and weather over a bridge.
    im = Image.new('RGB', (1536, 512), (10, 12, 18)); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.default_rng(317)
    pals = [((8,70,120),(30,180,200),(240,200,90)), ((12,18,55),(90,70,180),(240,180,80)),
        ((20,35,50),(210,225,230),(240,120,50)), ((45,90,35),(240,170,40),(210,50,45)),
        ((225,230,228),(20,90,160),(210,50,50)), ((35,55,90),(150,190,220),(250,210,130))]
    for i, (a, b, e) in enumerate(pals):
        x = i * 256
        for yy in range(512): d.line([(x, yy), (x + 256, yy)], fill=tuple(int(a[k] + (b[k] - a[k]) * yy / 512) for k in range(3)))
        if i == 0:
            d.ellipse((x+150,55,x+225,130), fill=e)
            for k in range(9): d.arc((x-40,250+k*28,x+300,420+k*28), 15, 160, fill=(230,250,250,190), width=5)
            d.polygon([(x,512),(x+90,330),(x+160,512)], fill=(10,45,55)); d.polygon([(x+130,512),(x+205,360),(x+256,512)], fill=(8,35,48))
        elif i == 1:
            for k in range(12):
                w = int(r.uniform(18,38)); xx = x + k*22; h = int(r.uniform(150,390)); d.rectangle((xx,512-h,xx+w,512), fill=(8,10,28))
                for yy in range(512-h+18,490,24):
                    for qq in range(xx+5,xx+w-4,10): r.random() < .55 and d.rectangle((qq,yy,qq+5,yy+9), fill=e)
            d.ellipse((x+178,38,x+232,92), fill=(235,235,220))
        elif i == 2:
            d.rounded_rectangle((x+22,55,x+234,360), 42, fill=(15,25,35)); d.rounded_rectangle((x+38,72,x+218,343), 34, fill=(170,205,220))
            d.ellipse((x+150,90,x+205,145), fill=e); d.polygon([(x+38,343),(x+95,210),(x+150,343)], fill=(55,90,80)); d.polygon([(x+120,343),(x+180,235),(x+218,343)], fill=(40,75,72))
            d.rectangle((x,405,x+256,438), fill=e)
        elif i == 3:
            for cx,cy,rr,col in ((70,180,62,e),(165,145,72,(240,170,40)),(125,300,82,(225,90,35)),(205,330,55,(245,205,70))):
                d.ellipse((x+cx-rr,cy-rr,x+cx+rr,cy+rr), fill=col); d.ellipse((x+cx-rr//2,cy-rr//2,x+cx-rr//6,cy-rr//5), fill=(255,235,190,150))
            for k in range(7): d.ellipse((x+35+k*30,55+(k%3)*18,x+75+k*30,82+(k%3)*18), fill=(35,105,45))
        elif i == 4:
            for col,pts in ((e,[(15,430),(70,330),(85,180),(150,90),(235,70)]),((20,90,160),[(10,120),(90,150),(130,260),(240,300)]),((30,150,80),[(35,480),(80,300),(170,250),(205,60)]),((140,90,40),[(0,300),(110,285),(160,170),(256,150)])):
                d.line([(x+u,v) for u,v in pts], fill=col, width=11, joint='curve')
                for u,v in pts: d.ellipse((x+u-10,v-10,x+u+10,v+10), fill='white', outline=(30,30,30), width=3)
            d.rectangle((x+105,0,x+132,512), fill=(170,205,225,120))
        else:
            d.ellipse((x+35,45,x+105,115), fill=e)
            for yy in (330,380,430,480): d.line([(x,yy),(x+256,yy-25)], fill=(25,35,50), width=7)
            for xx in (45,205): d.rectangle((x+xx,150,x+xx+14,470), fill=(25,35,50))
            d.arc((x+20,80,x+235,430), 180, 360, fill=(25,35,50), width=6)
            for k in range(25): xx=x+int(r.uniform(0,256)); yy=int(r.uniform(0,260)); d.line([(xx,yy),(xx-8,yy+28)], fill=(210,230,245,150), width=3)
        d.rectangle((x,0,x+256,512), outline=(5,5,8), width=8)
    flat_normal('fs_glow_ads'); save('fs_glow_ads', np.asarray(im).astype('f4') / 255)
if want('fs_ac_signs'):
    # Flat boards the A C rooms need, in the words the walks let me read. The hanging
    # sheet is nearly full, and these live on columns, elevator boxes and wall returns.
    rows = [
        (1.2, ['Fulton St']),
        (4.6, ['Exit', '@', 'Elevator to Broad St', '(JZ)', 'Nassau St & Fulton St']),
        (3.4, ['@', 'Elevator to Mezz for', '(23)']),
        (5.2, ['^', 'Exit', 'Nassau St &\nFulton St', '& Bklyn & Qns', '(JZ)']),
        (5.2, ['Exit', 'Broadway\n24 hour booth', '(45)', '>']),
        (3.4, ['@', 'Elevator to', '(AC)', 'platform']),
        (4.6, ['Brooklyn & Queens\nvia Fulton St', '(A)', 'to Far Rockaway\nlate nights local', '(C)', 'to Euclid Av']),
        (4.6, ['Uptown\nvia Fulton St', '(A)', 'to Inwood-207 St', '(C)', 'to 168 St']),
        (2.2, ['FULTON']),
        (3.4, ['^', '(23)', 'Downtown & Broad St', '(JZ)']),
    ] + [(2.0, ['Fulton St'])] * 6
    S = Image.new('RGB', (1024, 192 * len(rows)), (15, 15, 16))
    for i, (w, items) in enumerate(rows): S.paste(long_board(w, items), (0, 192 * i))
    flat_normal('fs_ac_signs'); save('fs_ac_signs', np.asarray(S).astype('f4') / 255)
if want('fs_jz_signs'):
    # Nassau St boards in the words the walks let me read. The hanging sheet is nearly full,
    # so the service, exit and elevator boards live here and the tested transfer arrows stay
    # on the shared sheet where the trip test can see them.
    rows = [
        (4.8, ['Downtown', '(JZ)', 'Next and\nlast stop Broad St']),
        (4.8, ['Brooklyn & Queens', '(JZ)', 'To Jamaica Center']),
        (4.4, ['No Exit', 'Exit at\nmiddle of platform']),
        (4.4, ['^', 'Exit', 'John St & Nassau St']),
        (5.2, ['Exit', '@', 'Elevator to', '(AC2345)', '& Brooklyn & Queens', '(JZ)', 'Nassau St & Fulton St']),
        (5.2, ['Exit', '@', '(AC2345)', '& Brooklyn & Queens', '(JZ)', 'Church & Fulton Sts']),
        (4.8, ['@', 'Elevator to', '(AC2345)', '& Brooklyn & Queens', '(JZ)']),
        (3.6, ['^', 'To Broad St', '(JZ)', 'this platform']),
        (3.6, ['^', 'To Jamaica Center', '(JZ)', 'this platform']),
        (2.0, ['FULTON ST']),
        (4.4, ['^', 'Exit', 'Nassau St & Fulton St']),
        (3.4, ['Entry', '(JZ)', 'Fulton St']),
        (3.4, ['Boarding Area']),
        (4.8, ['Exit', '@', 'Elevator to', '(AC)', 'to Broad St', '(JZ)', '& Exit via A C platform']),
        (2.0, ['F']),
        (2.0, ['Fulton Street']),
    ]
    S = Image.new('RGB', (1024, 192 * len(rows)), (15, 15, 16))
    for i, (w, items) in enumerate(rows): S.paste(long_board(w, items), (0, 192 * i))
    flat_normal('fs_jz_signs'); save('fs_jz_signs', np.asarray(S).astype('f4') / 255)
if want('fs_ac_panel'):
    # The western mezzanine wall panel, every arrow the same way. It is hard mode in one
    # sign, and the elevator it names stands in the strip beside it.
    im = Image.new('RGB', (1024, 768), (14, 14, 15)); d = ImageDraw.Draw(im)
    def chair(x, y, s=58):
        d.rounded_rectangle((x-s, y-s, x+s, y+s), 10, fill=(14,82,170)); q=s
        d.ellipse((x-q*.18,y-q*.82,x+q*.22,y-q*.52), fill='white')
        d.line((x-q*.05,y-q*.4,x-q*.05,y+q*.1,x+q*.45,y+q*.1,x+q*.6,y+q*.62), fill='white', width=9)
        d.arc((x-q*.62,y-q*.18,x+q*.30,y+q*.78), 20, 270, fill='white', width=9)
    for i,y in enumerate((96,288,480,672)):
        if i: d.line([(18,y-96),(1006,y-96)], fill=(220,220,216), width=3)
        arrow(d,76,y,58,'left'); chair(190,y,54)
    for i,l in enumerate('45'): bullet(d,302+i*104,96,48,l)
    d.text((520,96),'at end of mezzanine',font=font(52),fill='white',anchor='lm')
    d.rectangle((262,222,470,354),fill=(184,28,24)); d.text((366,288),'Exit',font=font(86),fill='white',anchor='mm')
    d.text((500,252),'Broadway &',font=font(54),fill='white',anchor='lm'); d.text((500,326),'Fulton Street',font=font(54),fill='white',anchor='lm')
    for i,l in enumerate('AC'): bullet(d,302+i*104,480,48,l)
    d.text((520,480),'one level down',font=font(54),fill='white',anchor='lm')
    for i,l in enumerate('23'): bullet(d,302+i*104,640,48,l)
    d.text((520,640),'& to Broad St',font=font(52),fill='white',anchor='lm')
    for i,l in enumerate('JZ'): bullet(d,852+i*92,640,42,l)
    d.text((300,724),'via',font=font(42,0),fill='white',anchor='lm')
    for i,l in enumerate('AC'): bullet(d,390+i*66,724,29,l)
    d.text((512,724),'platform',font=font(42,0),fill='white',anchor='lm')
    flat_normal('fs_ac_panel'); save('fs_ac_panel', np.asarray(im).astype('f4') / 255)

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

def packets(d, x0, x1, y, tall, r, cols, w=(18, 42)):
    x = x0
    while x < x1 - 12:
        if r.random() < .05: x += int(r.uniform(14, 44)); continue
        ww = int(r.uniform(*w)); c = np.array(cols[int(r.integers(0, len(cols)))], 'f4') * r.uniform(.72, 1.0); c = tuple(int(v) for v in c); h = tall * r.uniform(.78, 1)
        d.rounded_rectangle((x, y - h, min(x1, x + ww), y), 3, fill=c)
        d.rectangle((x + 3, y - h * .72, min(x1 - 3, x + ww - 3), y - h * .40), fill=(238, 234, 224))
        for j in range(3): d.rectangle((x + 7, y - h * .66 + j * 7, min(x1 - 7, x + ww - int(r.uniform(7, max(8, ww * .4)))), y - h * .66 + j * 7 + 3), fill=(52, 52, 58))
        x += ww + 4
# ---- the shops inside the Center, and the ship panels. The shop sheet keeps the Times Sq convention
# exactly, so the same geometry code works here: fs_shop is 2048 by 1024, kind 0 top left (coffee),
# 1 top right (news and snacks), 2 bottom left (market), 3 bottom right (books and gifts), picked with
# ((kind % 2 / 2, (kind // 2 + 1) / 2), (.5, 0), (0, -.5)). fs_shop_sign is four rows top to bottom in
# the same kind order, Coffee, News, Market, Books, picked with ((0, (kind + 1) / 4), (1, 0), (0, -.25)).
# Nothing here carries a brand or a readable word except those four fascia words, and nobody is inside.
if want('fs_glow_shop'):
    S = Image.new('RGB', (2048, 1024)); cols = [(178, 74, 62), (210, 158, 74), (70, 116, 146), (74, 138, 108), (226, 218, 198), (126, 88, 128), (198, 116, 72), (74, 84, 120)]
    shade = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in c)
    def room(d, wall_c):
        d.rectangle((0, 0, 1024, 512), fill=wall_c)
        for x in range(0, 1025, 64): d.line((x, 44, x, 512), fill=shade(wall_c, .92), width=2)
        for y in range(44, 513, 32): d.line((0, y, 1024, y), fill=shade(wall_c, .94), width=2)
        d.rectangle((0, 0, 1024, 46), fill=(46, 42, 40))
        for x in range(40, 1024, 128): d.rectangle((x, 0, x + 10, 46), fill=(34, 32, 32))
        d.rectangle((0, 496, 1024, 512), fill=(38, 36, 34))
    def pendants(d, lamps, c):
        for x in lamps:   # drawn after the stock, because they hang in front of it
            d.line((x, 38, x, 74), fill=(30, 28, 28), width=3); d.polygon([(x - 36, 102), (x + 36, 102), (x + 14, 72), (x - 14, 72)], fill=c)
            d.rectangle((x - 36, 100, x + 36, 106), fill=(240, 206, 150)); d.ellipse((x - 13, 100, x + 13, 120), fill=(255, 228, 178))
    def shelf(d, x0, x1, y, c=(92, 70, 52)):
        d.rectangle((x0, y, x1, y + 9), fill=c); d.rectangle((x0, y + 9, x1, y + 15), fill=shade(c, .55))
    def jars(d, x0, x1, y, r, tall=54):
        x = x0
        while x < x1 - 20:
            w = int(r.uniform(22, 38)); h = tall * r.uniform(.78, 1); c = cols[int(r.integers(0, len(cols)))]
            d.rounded_rectangle((x, y - h, x + w, y), 5, fill=shade(c, .82)); d.rectangle((x + 3, y - h - 7, x + w - 3, y - h + 2), fill=(58, 54, 50))
            d.rectangle((x + 4, y - h * .68, x + w - 4, y - h * .28), fill=(238, 232, 216)); d.line((x + 5, y - h + 6, x + 5, y - 6), fill=(246, 244, 232), width=4); x += w + 7
    def cups(d, x, y, n=4):
        for j in range(n): d.polygon([(x, y - j * 13), (x + 30, y - j * 13), (x + 26, y - j * 13 - 15), (x + 4, y - j * 13 - 15)], fill=(242, 238, 228) if j % 2 else (226, 220, 208))
    def books(d, x0, x1, y, r, tall=76):
        deep = [(122, 54, 48), (44, 76, 96), (52, 96, 76), (178, 132, 66), (84, 64, 104), (210, 196, 170), (58, 58, 70), (160, 92, 62)]; x = x0
        while x < x1 - 14:
            if r.random() < .07:   # a pile lying down, and the gap a shelf always has somewhere
                w = int(r.uniform(54, 78))
                for j in range(int(r.integers(2, 5))): d.rectangle((x + r.uniform(-4, 4), y - 13 - j * 13, x + w, y - 2 - j * 13), fill=deep[int(r.integers(0, len(deep)))])
                x += w + 14; continue
            w = int(r.uniform(11, 26)); h = tall * r.uniform(.80, 1); c = deep[int(r.integers(0, len(deep)))]
            d.rectangle((x, y - h, x + w, y), fill=shade(c, r.uniform(.78, 1.05))); d.line((x + 3, y - h + 8, x + 3, y - 8), fill=(232, 222, 198), width=2)
            if r.random() < .6: d.rectangle((x + 2, y - h + 12, x + w - 2, y - h + 17), fill=(232, 222, 198))
            x += w + 3
    for kind in range(4):
        im = Image.new('RGB', (1024, 512)); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.default_rng(440 + kind); lamps = (150, 400, 650, 890)
        if kind == 0:      # coffee: menus, jars and cups over a back counter with the machine and pastry case
            room(d, (220, 204, 178))
            for x in range(696, 1024, 26): d.rectangle((x, 46, x + 15, 320), fill=(150, 116, 82))   # wood slats behind the case
            for x in (42, 262, 482):
                d.rectangle((x + 6, 68, x + 206, 182), fill=(90, 76, 62)); d.rectangle((x, 62, x + 200, 176), fill=(38, 40, 42)); d.rectangle((x + 18, 78, x + 104, 92), fill=(240, 224, 192))
                for j in range(5):
                    d.rectangle((x + 18, 106 + j * 14, x + int(r.uniform(110, 158)), 112 + j * 14), fill=(202, 198, 188)); d.rectangle((x + 168, 106 + j * 14, x + 186, 112 + j * 14), fill=(240, 224, 192))
            jars(d, 712, 992, 150, r, 62); shelf(d, 700, 1000, 150)
            for x in range(726, 980, 62): cups(d, x, 222, int(r.integers(3, 6)))
            shelf(d, 700, 1000, 222); jars(d, 56, 660, 232, r, 46); shelf(d, 42, 682, 232, (110, 86, 62))
            d.rectangle((28, 306, 996, 322), fill=(236, 228, 212)); d.rectangle((28, 322, 996, 330), fill=(150, 136, 118))   # the stone counter top
            d.rectangle((40, 330, 984, 496), fill=(116, 88, 64))
            for x in range(52, 984, 24): d.rectangle((x, 334, x + 9, 492), fill=(92, 68, 48))
            for x in (40, 356, 672, 978): d.rectangle((x, 330, x + 10, 496), fill=(70, 52, 38))
            d.line((52, 466, 972, 466), fill=(206, 172, 108), width=6)
            d.rectangle((76, 224, 372, 306), fill=(176, 180, 184)); d.rectangle((76, 224, 372, 244), fill=(72, 74, 80)); d.rectangle((88, 282, 360, 306), fill=(96, 100, 106))   # the espresso machine
            for x in range(96, 350, 42): cups(d, x, 224, 2)
            for x in (132, 224, 316):
                d.rectangle((x - 26, 248, x + 26, 272), fill=(52, 54, 58)); d.line((x, 272, x + 34, 288), fill=(52, 54, 58), width=8); d.ellipse((x - 15, 286, x + 15, 302), fill=(246, 242, 234))
                d.ellipse((x - 8, 230, x + 8, 242), fill=(214, 84, 62))
            d.line((372, 252, 404, 298), fill=(120, 124, 128), width=6)
            d.polygon([(428, 196), (488, 196), (476, 252), (440, 252)], fill=(96, 74, 58, 230)); d.rectangle((420, 252, 496, 306), fill=(62, 62, 68)); d.rectangle((444, 268, 472, 292), fill=(170, 174, 178))
            for x in (522, 566): cups(d, x, 306, 6)
            d.polygon([(614, 306), (626, 246), (662, 246), (660, 306)], fill=(52, 54, 58)); d.rectangle((622, 252, 656, 286), fill=(150, 190, 200))   # the till screen
            d.rectangle((692, 196, 984, 310), fill=(70, 66, 62)); d.rectangle((704, 208, 972, 300), fill=(238, 226, 202))   # the pastry case, lit from inside
            for y in (252, 298):
                for x in range(718, 950, 46):
                    d.ellipse((x, y - 24, x + 38, y - 2), fill=(206, 152, 92) if (x // 46) % 2 else (164, 108, 70)); d.arc((x + 6, y - 26, x + 32, y - 4), 200, 340, fill=(232, 192, 132), width=5)
                d.rectangle((704, y, 972, y + 6), fill=(250, 246, 236))
            d.polygon([(730, 208), (790, 208), (730, 300), (704, 300)], fill=(220, 236, 240, 66)); d.line((838, 208, 838, 300), fill=(70, 66, 62), width=6)
        elif kind == 1:    # news and snacks: magazine tiers, packets, papers, and a lit drinks fridge
            room(d, (208, 198, 180))
            d.rectangle((26, 54, 478, 368), fill=(74, 70, 72))
            for row, y in enumerate((146, 224, 302, 366)):
                x = 40
                while x < 452:
                    w = int(r.uniform(48, 66)); c = cols[int(r.integers(0, len(cols)))]
                    d.rectangle((x, y - 76, x + w, y), fill=(240, 238, 230)); d.rectangle((x, y - 76, x + w, y - 58), fill=c)
                    d.rectangle((x + 6, y - 52, x + w - 6, y - 16), fill=shade(cols[int(r.integers(0, len(cols)))], .8))
                    q = r.random()
                    if q < .34: d.ellipse((x + w * .28, y - 48, x + w * .74, y - 20), fill=(238, 226, 204))
                    elif q < .67: d.polygon([(x + 6, y - 16), (x + w - 6, y - 52), (x + w - 6, y - 16)], fill=(238, 226, 204))
                    else: d.rectangle((x + w * .38, y - 52, x + w * .62, y - 16), fill=(238, 226, 204))
                    for j in range(3): d.rectangle((x + 6, y - 12 + j * 4, x + int(w * r.uniform(.5, .9)), y - 10 + j * 4), fill=(90, 90, 94))
                    x += w + 6
                d.rectangle((30, y, 474, y + 10), fill=(52, 50, 54))
            for y in (140, 218, 296, 368): packets(d, 500, 770, y, 68, r, cols, (24, 46)); shelf(d, 492, 778, y, (70, 68, 72))
            d.rectangle((792, 50, 998, 498), fill=(44, 52, 66)); d.rectangle((806, 92, 984, 486), fill=(196, 224, 228)); d.rectangle((806, 60, 984, 88), fill=(238, 248, 248))
            for y in (176, 256, 336, 416, 482):
                x = 814
                while x < 970:
                    w = 13; c = cols[int(r.integers(0, len(cols)))]
                    if r.random() < .55: d.rounded_rectangle((x, y - 58, x + w, y), 6, fill=c); d.rectangle((x + 5, y - 70, x + 12, y - 56), fill=shade(c, .7)); d.rectangle((x + 2, y - 38, x + w - 2, y - 16), fill=(240, 238, 230))
                    else: d.rectangle((x, y - 46, x + w, y), fill=c); d.rectangle((x, y - 46, x + w, y - 38), fill=(210, 214, 218))
                    x += w + 6
                d.rectangle((806, y, 984, y + 7), fill=(232, 242, 244))
            d.line((895, 92, 895, 486), fill=(44, 52, 66), width=9); d.polygon([(824, 92), (884, 92), (820, 486), (806, 486)], fill=(240, 250, 252, 70))
            d.rectangle((26, 376, 778, 392), fill=(128, 108, 86)); d.rectangle((38, 392, 766, 496), fill=(66, 72, 76))
            for y in (442, 490): packets(d, 58, 748, y, 38, r, cols, (24, 42)); d.rectangle((50, y, 758, y + 6), fill=(44, 48, 52))   # candy on the face of the counter
            for x in (38, 282, 526, 758): d.rectangle((x, 392, x + 10, 496), fill=(44, 48, 52))
            for x in range(56, 740, 116):   # the day's papers in piles on top of it
                for j in range(5): d.rectangle((x + r.uniform(-3, 3), 376 - j * 6 - 8, x + 96, 376 - j * 6), fill=(238, 236, 230) if j % 2 else (214, 212, 204))
                d.rectangle((x + 8, 340, x + 56, 362), fill=(120, 128, 140)); d.rectangle((x + 8, 330, x + 82, 337), fill=(52, 52, 58))
        elif kind == 2:    # market: tins and jars and bread behind, produce crates in front
            room(d, (214, 214, 196))
            d.rectangle((24, 54, 624, 316), fill=(66, 84, 78))
            for y in (138, 214, 292):
                jars(d, 40, 330, y, r, 64); packets(d, 344, 606, y, 66, r, cols, (26, 48)); shelf(d, 32, 616, y, (120, 98, 72))
            d.rectangle((642, 54, 1000, 316), fill=(120, 96, 70))
            for y in (138, 214, 292):
                for x in range(662, 970, 58):
                    d.ellipse((x, y - 42, x + 52, y - 4), fill=(206, 158, 96) if (x // 58 + y) % 2 else (180, 128, 78))
                    for o in (-14, 0, 14): d.line((x + 26 + o - 6, y - 38, x + 26 + o + 6, y - 26), fill=(146, 102, 62), width=4)
                d.rectangle((656, y - 8, 988, y), fill=(84, 68, 52)); shelf(d, 650, 992, y, (92, 72, 50))
            produce = (((226, 142, 54), (196, 112, 42)), ((178, 62, 52), (146, 46, 42)), ((92, 150, 82), (66, 118, 66)), ((232, 196, 82), (204, 166, 62)), ((196, 84, 66), (120, 150, 84)))
            for i, (c1, c2) in enumerate(produce):
                x0 = 30 + i * 196; d.polygon([(x0 + 14, 322), (x0 + 168, 322), (x0 + 186, 392), (x0 - 4, 392)], fill=(86, 78, 70))
                for _ in range(46):
                    x, y = r.uniform(x0 + 8, x0 + 166), r.uniform(322, 382); q = r.uniform(13, 21)
                    if i == 2: d.ellipse((x - q, y - q * .55, x + q, y + q * .55), fill=c1 if r.random() < .5 else c2)
                    else: d.ellipse((x - q * .7, y - q * .7, x + q * .7, y + q * .7), fill=c1 if r.random() < .55 else c2); d.ellipse((x - q * .35, y - q * .45, x - q * .05, y - q * .18), fill=(246, 232, 206, 150))
                d.rectangle((x0, 392, x0 + 182, 496), fill=(150, 116, 80))
                for y in (408, 442, 476): d.rectangle((x0, y, x0 + 182, y + 8), fill=(108, 82, 56))
                for x in (x0, x0 + 86, x0 + 172): d.rectangle((x, 392, x + 10, 496), fill=(120, 92, 62))
                d.rectangle((x0 + 62, 300, x0 + 122, 336), fill=(246, 242, 230)); d.rectangle((x0 + 72, 310, x0 + 112, 316), fill=(70, 70, 72)); d.rectangle((x0 + 80, 322, x0 + 104, 328), fill=(150, 70, 56))
        else:              # books and gifts: tall wood shelves, a card rack, boxed gifts, a display table
            room(d, (72, 92, 96))
            d.rectangle((24, 50, 744, 496), fill=(96, 74, 56))
            for y in (150, 240, 330, 420, 492): books(d, 42, 724, y, r, 80); shelf(d, 34, 734, y, (76, 58, 42))
            for x in (24, 262, 500, 732): d.rectangle((x, 50, x + 14, 496), fill=(76, 58, 42))
            for x, y in ((150, 240), (392, 330), (610, 150)):   # a few books turned face out
                c = cols[int(r.integers(0, len(cols)))]; d.rectangle((x, y - 84, x + 62, y), fill=c); d.rectangle((x + 8, y - 74, x + 54, y - 58), fill=(242, 238, 226)); d.ellipse((x + 14, y - 50, x + 48, y - 16), fill=(242, 238, 226))
            d.rectangle((764, 54, 1000, 344), fill=(232, 226, 212))
            for j in range(4):
                for i in range(5):
                    x, y = 776 + i * 45, 72 + j * 68; c = cols[(i + j * 2) % len(cols)]
                    d.rectangle((x, y, x + 38, y + 56), fill=(248, 246, 240)); d.rectangle((x + 5, y + 7, x + 33, y + (30 if (i + j) % 3 else 42)), fill=shade(c, 1.08))
                    if (i + j) % 2: d.ellipse((x + 11, y + 13, x + 27, y + 29), fill=(248, 244, 232))
                    else: d.polygon([(x + 19, y + 12), (x + 29, y + 32), (x + 9, y + 32)], fill=(248, 244, 232))
                d.rectangle((770, 128 + j * 68, 994, 136 + j * 68), fill=(178, 170, 156))
            for y in (420, 492):
                x = 772
                while x < 950:   # gift boxes with ribbon, no two the same size
                    w, h = int(r.uniform(46, 78)), int(r.uniform(42, 64)); c = cols[int(r.integers(0, len(cols)))]
                    d.rectangle((x, y - h, x + w, y), fill=shade(c, .9)); d.rectangle((x - 3, y - h - 8, x + w + 3, y - h + 4), fill=shade(c, .72))
                    d.rectangle((x + w / 2 - 5, y - h - 8, x + w / 2 + 5, y), fill=(232, 210, 170)); x += w + 12
                shelf(d, 764, 1000, y, (76, 58, 42))
            d.rectangle((164, 398, 640, 414), fill=(84, 64, 48)); d.rectangle((180, 414, 624, 496), fill=(70, 56, 44))
            for x in range(196, 610, 34): d.rectangle((x, 418, x + 8, 492), fill=(58, 46, 36))
            for x in range(196, 590, 92):
                for j in range(int(r.integers(2, 5))): d.rectangle((x + r.uniform(-5, 5), 398 - 14 - j * 14, x + 72, 396 - j * 14), fill=cols[int(r.integers(0, len(cols)))])
        pendants(d, lamps, (38, 74, 66) if kind == 2 else (42, 40, 40))
        glow = Image.new('RGBA', (1024, 512)); gd = ImageDraw.Draw(glow)
        for x in lamps: gd.ellipse((x - 170, 60, x + 170, 340), fill=(255, 196, 120, 58))
        im = Image.alpha_composite(im.convert('RGBA'), glow.filter(ImageFilter.GaussianBlur(42))).convert('RGB')
        S.paste(im, (1024 * (kind % 2), 512 * (kind // 2)))
    a = np.asarray(S).astype('f4') / 255; grey = a.mean(-1, keepdims=True); a = grey + (a - grey) * 1.08; a = a * rgb(1.22, .96, .72)   # warm shop light, about 3000 K, against the cold hall
    flat_normal('fs_glow_shop'); save('fs_glow_shop', a * (.94 + .10 * noise(1024, 2048, [(320, 1), (80, .5), (18, .3)], 449))[..., None])
if want('fs_glow_shop_sign'):
    S = Image.new('RGB', (2048, 512)); d = ImageDraw.Draw(S)
    for i, (words, back, ink) in enumerate((('Coffee', (48, 36, 30), (255, 228, 184)), ('News', (30, 34, 46), (255, 222, 168)), ('Market', (30, 56, 50), (240, 238, 200)), ('Books', (36, 50, 62), (246, 232, 206)))):
        y = 128 * i; d.rectangle((0, y, 2048, y + 128), fill=back); d.rectangle((0, y + 8, 2048, y + 112), fill=tuple(min(255, int(v * 1.16)) for v in back))
        for x in range(0, 2049, 512): d.line((x, y + 8, x, y + 112), fill=tuple(int(v * .62) for v in back), width=4)
        d.rectangle((0, y + 112, 2048, y + 118), fill=(196, 160, 96)); d.rectangle((0, y + 118, 2048, y + 128), fill=(24, 22, 22))
        f = font(88); gap = 30; wide = sum(f.getlength(ch) for ch in words) + gap * (len(words) - 1); x = (2048 - wide) / 2
        layer = Image.new('RGBA', (2048, 128)); ld = ImageDraw.Draw(layer)
        for ch in words: ld.text((x, 52), ch, font=f, fill=ink + (255,), anchor='lm'); x += f.getlength(ch) + gap
        S.paste(Image.alpha_composite(S.crop((0, y, 2048, y + 128)).convert('RGBA'), layer.filter(ImageFilter.GaussianBlur(7))).convert('RGB'), (0, y))
        S.paste(layer, (0, y), layer)
    a = np.asarray(S).astype('f4') / 255; flat_normal('fs_glow_shop_sign'); save('fs_glow_shop_sign', a * rgb(1.18, .97, .76) * (.96 + .06 * noise(512, 2048, [(300, 1), (70, .5)], 451))[..., None])
if want('fs_mural'):
    # Two arched ship panels side by side, 2048 by 768, each half its own picture so the builder can put
    # one panel on one quad with ((i / 2, 1), (.5, 0), (0, -1)) for i in 0, 1. Left is a paddle steamer in
    # fair weather, right is a brig under sail in a squall. Both are our own drawing, in small tile, with
    # pale blue-grey tile in the corners outside the arch so the rectangle sits on a wall cleanly.
    def arch_shape(d, i, f):
        d.pieslice((i, i, 1024 - i, i + 1024 - 2 * i), 180, 360, fill=f); d.rectangle((i, 512, 1024 - i, 768 - i), fill=f)
    def clouds(d, r, cols, n=7):
        for _ in range(n):
            cx, cy, w = r.uniform(90, 934), r.uniform(115, 320), r.uniform(110, 220)
            for k, c in enumerate(cols):
                for o, q in ((-w * .32, .34), (0, .46), (w * .34, .30)):
                    d.ellipse((cx + o - w * q, cy + k * 16 - w * q * .46, cx + o + w * q, cy + k * 16 + w * q * .46), fill=c)
    def water(d, r, top, base, dark, foam, rough=1.):
        d.rectangle((0, top, 1024, 768), fill=base)
        for j in range(12):
            y = top + 14 + j * (700 - top) / 11; d.rectangle((0, y, 1024, y + 5 + j), fill=dark if j % 2 else base)
            for _ in range(int(9 * rough) + 5):
                x, w = r.uniform(20, 980), r.uniform(26, 78) * (0.7 + j / 12)
                d.arc((x, y - 8 * rough, x + w, y + 10 * rough), 185, 355, fill=foam, width=4 if rough < 1.2 else 6)
    def rig(d, pts, c=(62, 58, 52)):
        for a, b in pts: d.line((a, b), fill=c, width=3)
    def scene(kind):
        r = np.random.default_rng(251 + kind); top_c, low_c = ((208, 210, 190), (242, 230, 198)) if kind == 0 else ((154, 168, 170), (218, 212, 190))
        a = np.zeros((768, 1024, 3))
        for j in range(768): a[j] = np.array(top_c) + (np.array(low_c) - np.array(top_c)) * min(1, j / 520)
        im = Image.fromarray(a.astype('u1')); d = ImageDraw.Draw(im, 'RGBA'); sea = 514 if kind == 0 else 526
        if kind == 0:
            d.ellipse((742, 104, 842, 204), fill=(238, 206, 140)); d.ellipse((760, 122, 824, 186), fill=(246, 224, 170))
            clouds(d, r, ((196, 202, 196), (240, 236, 218)), 6)
            for x, w, h, c in ((36, 300, 42, (128, 142, 146)), (700, 330, 30, (142, 152, 148))):   # low shores, each end of the river
                d.polygon([(x, sea), (x + w * .2, sea - h), (x + w * .55, sea - h * .72), (x + w, sea)], fill=c)
            for i in range(13):   # a distant town, small enough that it is only roofs and chimneys
                x = 58 + i * 19; h = r.uniform(18, 46); d.rectangle((x, sea - h, x + 15, sea), fill=(112, 118, 124) if i % 2 else (138, 128, 118)); d.polygon([(x - 2, sea - h), (x + 7, sea - h - 9), (x + 17, sea - h)], fill=(84, 82, 88))
            water(d, r, sea, (62, 116, 122), (48, 94, 104), (196, 220, 208), .8)
            for j in range(7):   # the wake, spreading behind her to the left
                d.arc((44 + j * 16, 528 + j * 15, 330 - j * 8, 566 + j * 15), 190, 340, fill=(220, 232, 220), width=5)
            for a2, b in ((452, 232), (584, 232)):   # smoke first, so it drifts behind the masts and funnels
                for j in range(8): d.ellipse((a2 - 26 - j * 34, b - 22 - j * 9 - j * 2, a2 + 44 - j * 30, b + 16 - j * 9 + j * 2), fill=(176, 182, 184, 235) if j % 2 else (202, 202, 196, 235))
            rig(d, [((238, 206), (196, 466)), ((238, 206), (452, 342)), ((796, 188), (884, 448)), ((796, 188), (584, 336)), ((238, 206), (796, 188)), ((796, 188), (700, 466))])
            for x in (238, 796): d.line((x, 470, x, 196 if x < 400 else 178), fill=(74, 62, 50), width=7); d.line((x - 34, 252, x + 34, 252), fill=(74, 62, 50), width=5)
            d.polygon([(796, 178), (864, 192), (796, 212)], fill=(154, 62, 48)); d.polygon([(238, 196), (292, 208), (238, 224)], fill=(52, 84, 96))
            for x in (452, 584):
                d.rectangle((x - 22, 236, x + 22, 368), fill=(46, 44, 48)); d.rectangle((x - 26, 226, x + 26, 250), fill=(146, 66, 50)); d.rectangle((x - 22, 268, x + 22, 282), fill=(232, 220, 196))
            d.rectangle((252, 402, 776, 478), fill=(240, 234, 218)); d.rectangle((240, 388, 788, 406), fill=(58, 56, 60))   # the decks, white with dark roofs
            d.rectangle((322, 346, 704, 394), fill=(236, 230, 214)); d.rectangle((310, 332, 716, 350), fill=(58, 56, 60))
            d.rectangle((684, 302, 772, 352), fill=(240, 234, 218)); d.rectangle((676, 290, 780, 306), fill=(58, 56, 60))
            for x in range(696, 764, 22): d.rectangle((x, 312, x + 14, 342), fill=(42, 64, 84))
            for x in np.arange(340, 700, 34): d.rectangle((x, 358, x + 19, 386), fill=(42, 64, 84)); d.rectangle((x, 358, x + 19, 365), fill=(210, 190, 140))
            for x in np.arange(272, 772, 38): d.rectangle((x, 420, x + 21, 462), fill=(42, 64, 84)); d.line((x + 10, 420, x + 10, 462), fill=(240, 234, 218), width=3)
            d.polygon([(182, 486), (206, 460), (300, 472), (716, 472), (836, 456), (892, 436), (850, 500), (742, 542), (306, 546), (214, 528)], fill=(40, 40, 46))
            d.line([(206, 466), (300, 478), (716, 478), (836, 462), (888, 442)], fill=(226, 198, 132), width=7)
            for x in np.arange(262, 820, 46): d.ellipse((x, 496, x + 17, 513), fill=(226, 198, 132))
            d.pieslice((408, 394, 592, 578), 180, 360, fill=(146, 92, 58)); d.pieslice((426, 412, 574, 560), 180, 360, fill=(232, 222, 198))   # the paddle box
            for t in range(180, 361, 18): d.line((500, 486, 500 + 70 * math.cos(math.radians(t)), 486 + 70 * math.sin(math.radians(t))), fill=(146, 92, 58), width=6)
            d.ellipse((472, 458, 528, 514), fill=(92, 66, 44)); d.ellipse((488, 474, 512, 498), fill=(226, 198, 132))
            for _ in range(26): x, y = r.uniform(390, 610), r.uniform(522, 572); d.ellipse((x, y, x + r.uniform(12, 34), y + 7), fill=(228, 236, 224))
        else:
            clouds(d, r, ((104, 118, 124), (146, 156, 156), (190, 192, 182)), 9)
            for _ in range(90):   # rain over the far shore, not over the whole picture
                x, y = r.uniform(30, 990), r.uniform(120, 470); d.line((x, y, x - 14, y + 34), fill=(150, 166, 170, 170), width=3)
            d.polygon([(0, sea), (120, sea - 58), (300, sea - 34), (430, sea)], fill=(104, 120, 122)); d.polygon([(760, sea), (880, sea - 38), (1024, sea - 20), (1024, sea)], fill=(116, 128, 126))
            water(d, r, sea, (44, 92, 98), (32, 72, 82), (214, 232, 222), 1.7)
            def sail(x, y, w, h, c):
                pts = [(x - w / 2, y), (x + w / 2, y)]
                pts += [(x + w / 2 + 22 * math.sin(math.pi * t), y + h * t) for t in (.25, .5, .78)]
                pts += [(x + w * .38, y + h), (x, y + h - 18), (x - w * .38, y + h)]
                pts += [(x - w / 2 + 14 * math.sin(math.pi * t), y + h * t) for t in (.78, .5, .25)]
                d.polygon(pts, fill=c); d.polygon([(x + w * .10, y + 6), (x + w / 2, y + 2), (x + w / 2 + 18, y + h * .5), (x + w * .38, y + h - 2), (x + w * .08, y + h - 14)], fill=tuple(int(v * .84) for v in c))
                d.line(pts + [pts[0]], fill=(96, 92, 84), width=5, joint='curve'); d.line((x - w / 2 - 12, y, x + w / 2 + 12, y), fill=(70, 58, 46), width=7)
                for t in np.linspace(-.36, .36, 5): d.line((x + w * t, y + 8, x + w * t + 12, y + h - 12), fill=(150, 146, 136), width=4)
                d.line([(x - w * .38, y + h), (x, y + h - 18), (x + w * .38, y + h)], fill=(150, 146, 132), width=4)
            d.line((640, 470, 902, 404), fill=(70, 58, 46), width=8)   # the bowsprit and its jibs
            for pts, c in ((((650, 196), (894, 408), (668, 458)), (206, 200, 180)), (((644, 286), (826, 424), (660, 464)), (188, 186, 170))): d.polygon(pts, fill=c); d.line(list(pts) + [pts[0]], fill=(96, 92, 84), width=5, joint='curve')
            d.polygon([(382, 240), (252, 462), (382, 470)], fill=(196, 192, 174)); d.line([(382, 240), (252, 462), (382, 470), (382, 240)], fill=(96, 92, 84), width=5, joint='curve')   # the spanker, aft
            rig(d, [((386, 166), (240, 482)), ((386, 166), (520, 486)), ((646, 148), (500, 486)), ((646, 148), (902, 404)), ((386, 166), (646, 148)), ((646, 148), (810, 480))])
            for x, top in ((386, 158), (646, 140)):
                d.line((x, 500, x, top), fill=(70, 58, 46), width=8)
                for a2 in (-58, -30, 30, 58): d.line((x, top + 128, x + a2, 486), fill=(72, 70, 64), width=3)
                sail(x, top + 18, 150, 74, (212, 206, 186)); sail(x, top + 104, 196, 92, (200, 196, 178)); sail(x, top + 208, 222, 104, (220, 214, 192)); d.line((x, 500, x, top), fill=(70, 58, 46), width=7)
            d.polygon([(646, 140), (706, 152), (646, 170)], fill=(154, 62, 48))
            d.polygon([(214, 452), (260, 478), (700, 486), (828, 462), (868, 430), (822, 522), (706, 562), (320, 566), (238, 532), (206, 490)], fill=(56, 44, 38))
            d.line([(226, 470), (300, 492), (700, 498), (830, 474)], fill=(228, 214, 184), width=16)
            for x in np.arange(292, 790, 52): d.rectangle((x, 488, x + 22, 508), fill=(40, 34, 30))
            d.rectangle((238, 430, 318, 478), fill=(74, 58, 44))
            for x in range(252, 306, 20): d.rectangle((x, 442, x + 12, 466), fill=(226, 198, 132))
            for _ in range(40):   # spray at the bow and along the weather side
                x, y = r.uniform(720, 920), r.uniform(512, 590); d.ellipse((x, y, x + r.uniform(14, 44), y + 8), fill=(232, 240, 232))
        return im
    S = Image.new('RGB', (2048, 768))
    for kind in range(2):
        r = np.random.default_rng(257 + kind); im = Image.new('RGB', (1024, 768), (176, 188, 196)); d = ImageDraw.Draw(im)
        for yy in range(0, 768, 32):
            for xx in range(0, 1024, 32):
                c = np.array([178, 190, 198], 'f4') * r.normal(1, .035); d.rectangle((xx + 2, yy + 2, xx + 30, yy + 30), fill=tuple(int(v) for v in c))
        arch_shape(d, 20, (92, 68, 42)); arch_shape(d, 34, (176, 140, 78)); arch_shape(d, 54, (204, 172, 104)); arch_shape(d, 68, (104, 80, 48))
        mask = Image.new('L', (1024, 768), 0); arch_shape(ImageDraw.Draw(mask), 80, 255); im.paste(scene(kind), (0, 0), mask); d = ImageDraw.Draw(im)
        for t in range(184, 360, 11):   # roundels in the gold frame, over the arch and down both sides
            x, y = 512 + 448 * math.cos(math.radians(t)), 512 + 448 * math.sin(math.radians(t)); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(72, 104, 106) if (t // 11) % 2 else (150, 84, 58)); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(236, 224, 192))
        for y in range(548, 724, 44):
            for x in (64, 960): d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(72, 104, 106)); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(236, 224, 192))
        small = np.asarray(im.resize((128, 96), Image.BOX)).astype('f4') * r.normal(1, .045, (96, 128, 1)) + r.normal(0, 4, (96, 128, 3))
        im = Image.fromarray(np.clip(small, 0, 255).astype('u1')).resize((1024, 768), Image.NEAREST); d = ImageDraw.Draw(im)
        for q in range(0, 1025, 8): d.line((q, 0, q, 768), fill=(108, 102, 90))
        for q in range(0, 769, 8): d.line((0, q, 1024, q), fill=(108, 102, 90))
        S.paste(im, (1024 * kind, 0))
    flat_normal('fs_mural'); save('fs_mural', np.asarray(S).astype('f4') / 255)

# ---- up on the street. These are narrow streets with banks right on top of them, so the towers are
# limestone and dark glass and the shopfronts under them are lobbies, coffee and a deli. No theatres.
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
                window(d, x0, x0 + 140, (240, 222, 188), (120, 110, 94), top=104, bottom=352, floor=(96, 84, 70))
                d.line((x0 + 70, 104, x0 + 70, 352), fill=(120, 110, 94), width=7); d.line((x0, 176, x0 + 140, 176), fill=(120, 110, 94), width=6)
                d.rectangle((x0 + 18, 292, x0 + 122, 322), fill=(86, 74, 62))
                for x in range(x0 + 30, x0 + 120, 24): d.line((x, 292, x, 322), fill=(196, 170, 110), width=4)
            for x in (24, 250, 462, 610, 800, 1000): d.rectangle((x - 17, 80, x + 17, 384), fill=(192, 182, 162)); d.rectangle((x - 21, 80, x + 21, 104), fill=(164, 154, 136)); d.rectangle((x - 21, 350, x + 21, 384), fill=(146, 136, 118))
            doors(d, 478, 606, (150, 122, 74), (210, 186, 146), top=140); d.rectangle((462, 104, 622, 136), fill=(120, 110, 94)); d.text((542, 120), '100', font=font(26), fill=(240, 228, 200), anchor='mm')
        elif kind == 1:    # a dark glass office lobby, which is most of what stands over this station now
            d.rectangle((0, 0, 1024, 384), fill=(30, 36, 44)); sign(d, (24, 28, 34), (70, 82, 96), '110   W I L L I A M', (206, 220, 232), size=40)
            window(d, 36, 988, (184, 198, 208), (22, 26, 32), top=92, bottom=368, floor=(72, 76, 82))
            for x in range(120, 960, 120): d.line((x, 122, x + 70, 122), fill=(255, 248, 230), width=6)
            d.rectangle((90, 150, 380, 330), fill=(122, 134, 146))   # the stone wall behind the desk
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
                x = x0 + 16 + k * (480 // cols); w = 480 // cols - 20; lit = r.random() < .48
                c = (248, 220, 176) if lit and r.random() < .72 else (188, 208, 224) if lit else glass; k2 = r.uniform(.80, 1.0) if lit else r.uniform(.72, 1.0); c = tuple(int(v * k2) for v in c)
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

# The mezzanine mouth is newer work: the same long courses in blue gray, under the dark
# perforated mezzanine ceiling.
wall('fs_mouth_wall', 2.25, .075, rgb(.55, .63, .71), 99, dress_underpass, .03, False)
