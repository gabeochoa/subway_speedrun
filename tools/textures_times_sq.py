# Surfaces for Times Sq-42 St: its own tiles, ceilings, columns, signs and art, every name starting ts_.
#   python3 tools/textures_times_sq.py TEXTURE_DIR PLAN_DIR [names ...]
# PLAN_DIR holds times_sq.plan and times_sq_boards.json, so run times_sq.py for the plan alone first. Nothing here
# writes a Union Sq name. The mural, the lit glass and the mosaic rounds are our own pictures in the manner of the
# place, never copies of the art that is really there.
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
O = os.path.abspath(sys.argv[1]) + '/'; WHERE = sys.argv[2]; ONLY = set(sys.argv[3:]); HERE = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(42)
os.makedirs(O, exist_ok=True)
HV = '/System/Library/Fonts/HelveticaNeue.ttc'; TIMES = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
font = lambda s, i=1: ImageFont.truetype(HV, int(s), index=i)
OFFERED = set()
def want(*n): OFFERED.update(n); return not ONLY or ONLY & set(n)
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
W, H, ACROSS, TALL = 2048, 1388, 4.5, 3.05
TEAL, DEEPTEAL, PURPLE, GOLD, CREAM, SLATE, WINE, GREEN = rgb(.13, .36, .36), rgb(.05, .18, .20), rgb(.25, .13, .38), rgb(.72, .54, .18), rgb(.82, .78, .65), rgb(.16, .20, .28), rgb(.42, .08, .12), rgb(.07, .24, .16)
def tiles(tw, th, base, seed, half=True, line=.0016, tone=.016, upright=1.):
    y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Z = x / W * ACROSS, TALL - y / H * TALL; row = np.floor(Z / th); xo = (X + (row % 2) * tw / 2 * half) % ACROSS; col = np.floor(xo / tw + 1e-4); ex = np.minimum(xo - col * tw, tw - xo + col * tw); ez = np.minimum(Z - row * th, th - Z + row * th)
    glaze = np.minimum(np.clip((ez - line) / .0016, 0, 1), 1 - upright * (1 - np.clip((ex - line) / .0012, 0, 1))); r = np.random.default_rng(seed); tid = (row * 47 + col).astype(int) % 2003; t = r.normal(0, 1, 2003)[tid]; c = base[None, None] * (1 + tone * t)[..., None]; c[r.random(2003)[tid] < .008] *= .90; return X, Z, c, glaze, t
def age(c, glaze, X, Z, seed, grime=.35):
    n1 = noise(H, W, [(700, 1), (240, .6), (70, .35), (20, .2)], seed + 1); n2 = noise(H, W, [(34, 1), (10, .7), (4, .4)], seed + 2); c = c * glaze[..., None] + rgb(.62, .60, .54) * (.72 + .42 * n2[..., None]) * (1 - glaze[..., None])
    run = blur(np.where(noise(4, W, [(60, 1), (14, .8)], seed + 5)[:1] > .72, 1., 0.).repeat(H, 0) * np.clip((TALL - .5 - Z) * .9, 0, 1) * np.clip((Z - .2) * .8, 0, 1), 5)
    dirt = np.clip(n1 * 1.25 - .48, 0, 1) * .36 + run * .28 * n1 + np.clip(.45 - Z, 0, 1) * .55 * (.4 + .7 * n2) + np.clip(Z - 2.75, 0, 1) * 1.3 * n1; return c * (1 - np.clip(dirt * grime, 0, .8)[..., None] * rgb(.60, .70, .88))
def px(x, z): return x / ACROSS * W, (TALL - z) / TALL * H
def band(im, glaze, lo, hi, paint, q=.025):
    """A mosaic band from lo to hi: paint(x, z) names the color of the little tile whose middle is there."""
    d = ImageDraw.Draw(im); r = np.random.default_rng(7); d.rectangle((*px(0, hi), *px(ACROSS, lo)), fill=(92, 88, 78))
    for i in range(int(ACROSS / q)):
        for j in range(max(1, int((hi - lo) / q))):
            x, z = (i + .5) * q, lo + (j + .5) * q; c = paint(x, z) * r.normal(1, .07); a, b = px(i * q, lo + (j + 1) * q); e, f = px((i + 1) * q, lo + j * q); d.rectangle((a + 1, b + 1, e - 1, f - 1), fill=I8(np.clip(c, 0, 1)))
    y, x = np.mgrid[0:H, 0:W].astype('f4'); X, Z = x / W * ACROSS, TALL - y / H * TALL; m = (Z >= lo) & (Z < hi); fx, fz = X % q, (Z - lo) % q; e = np.minimum(np.minimum(fx, q - fx), np.minimum(fz, q - fz)); glaze[m] = np.clip((e - .0009) / .0012, 0, 1)[m]
def picture(im, x0, z0, wide, tall, paint, q=11):
    """A mosaic picture in the wall: paint draws it big, then it is cut into tiles."""
    a, b = px(x0, z0 + tall); e, f = px(x0 + wide, z0); w, h = int(e - a), int(f - b); t = Image.new('RGB', (w, h)); paint(ImageDraw.Draw(t), w, h)
    t = t.resize((max(1, w // q), max(1, h // q)), Image.BOX).resize((w, h), Image.NEAREST); d = ImageDraw.Draw(t)
    for x in range(0, w, q): d.line((x, 0, x, h), fill=(96, 92, 82), width=1)
    for y in range(0, h, q): d.line((0, y, w, y), fill=(96, 92, 82), width=1)
    im.paste(t, (int(a), int(b)))
def warning(im):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, .05), *px(ACROSS, 0)), fill=(16, 15, 14))
    for i in range(-2, 30):
        x = i * .1875; d.polygon([px(x, .05), px(x + .1875, .05), px(x + .3875, .25), px(x + .20, .25)], fill=(150, 28, 24) if i % 2 else (202, 198, 188))
def baseboard(im, c=(104, 97, 86), top=.17):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, top), *px(ACROSS, 0)), fill=c); d.rectangle((*px(0, top + .008), *px(ACROSS, top)), fill=tuple(int(v * .55) for v in c))
    for i in range(16): a, _ = px(i * .30, top); d.line((a, px(0, top)[1], a, H), fill=tuple(int(v * .72) for v in c), width=2)
def wall(name, tw, th, base, seed, dress, grime=.35, half=True, upright=1., tone=.016):
    if not want(name): return
    X, Z, c, g, t = tiles(tw, th, base, seed, half, tone=tone, upright=upright); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); dress(im, g); normal(name, blur(g, 1.1) + t * .010 * g, 1.6); save(name, age(np.asarray(im).astype('f4') / 255, g, X, Z, seed, grime))
def tee(d, w, h):
    d.rectangle((0, 0, w, h), fill=I8(DEEPTEAL)); c = (w / 2, h / 2)
    for r, col in ((.52, GOLD), (.46, PURPLE), (.39, TEAL)): d.polygon([(c[0] + r * w * math.cos(math.radians(a + 30)), c[1] + r * h * math.sin(math.radians(a + 30))) for a in range(0, 360, 60)], fill=I8(col))
    d.text(c, 'T', font=ImageFont.truetype(TIMES, int(h * .66)), fill=I8(CREAM), anchor='mm')
def number(words, back, ink=CREAM):
    def paint(d, w, h):
        d.rectangle((0, 0, w, h), fill=I8(SLATE)); d.rectangle((w * .04, h * .06, w * .96, h * .94), fill=I8(GOLD)); d.rectangle((w * .08, h * .12, w * .92, h * .88), fill=I8(back)); d.text((w / 2, h / 2), words, font=ImageFont.truetype(TIMES, int(h * .72)), fill=I8(ink), anchor='mm')
    return paint
def frieze(colors, lo=2.16, hi=2.60):
    a, b, c = colors
    def paint(x, z):
        u = abs(x % .75 - .375); v = abs(z - (lo + hi) / 2)
        if z < lo + .05 or z > hi - .05: return SLATE
        if z < lo + .10 or z > hi - .10: return GOLD
        if u / .16 + v / .15 < 1: return c
        if u / .24 + v / .18 < 1: return GOLD
        if abs((x + .375) % .75 - .375) < .035: return b
        return a
    return paint
# The 1 2 3 keep the old IRT work: white brick tile, a teal and purple frieze, and a T in every bay.
def dress_irt(im, g): band(im, g, 2.16, 2.60, frieze((TEAL, DEEPTEAL, PURPLE))); picture(im, 2.25 - .24, 2.13, .48, .50, tee); warning(im)
wall('ts_irt_wall', .1524, .0762, rgb(.78, .75, .68), 11, dress_irt, .62)
TEALS = ((18, 82, 82), (28, 112, 104), (16, 66, 92), (42, 128, 110))
def checker_base(im, top=.24, colors=TEALS, q=.15):
    d = ImageDraw.Draw(im); r = np.random.default_rng(19); d.rectangle((*px(0, top), *px(ACROSS, 0)), fill=(34, 36, 34))
    for i in range(int(ACROSS / q)):
        for j in range(max(1, int(top / q + .4))):
            c = np.array(colors[(i + 2 * j + (i // 5)) % len(colors)], 'f4') * r.normal(1, .06); a, b = px(i * q, min(top, (j + 1) * q)); e, f = px((i + 1) * q, j * q); d.rectangle((a + 2, b + 2, e - 2, f - 2), fill=tuple(int(v) for v in np.clip(c, 0, 255)))
    d.rectangle((*px(0, top + .018), *px(ACROSS, top)), fill=(30, 34, 34))
def stripes(im, *rows):
    d = ImageDraw.Draw(im)
    for lo, hi, c in rows:
        d.rectangle((*px(0, hi), *px(ACROSS, lo)), fill=c)
        for i in range(31):
            a, _ = px(i * .15, lo); d.line((a, px(0, hi)[1], a, px(0, lo)[1]), fill=tuple(int(v * .68) for v in c), width=2)
def rosettes(lo, hi, ground=TEAL, petal=CREAM, heart=rgb(.58, .16, .12)):
    def paint(x, z):
        u, v = abs(x % .75 - .375), abs(z - (lo + hi) / 2)
        if z < lo + .035 or z > hi - .035: return DEEPTEAL
        if z < lo + .065 or z > hi - .065: return GOLD
        if u * u / .006 + v * v / .006 < 1: return heart
        if u / .17 + v / .13 < 1: return petal
        if u / .23 + v / .16 < 1: return GOLD
        if abs((x + .375) % .75 - .375) < .03: return DEEPTEAL
        return ground * (1.08 if int(x / .125 + z / .09) % 3 == 0 else .94)
    return paint
# Broadway keeps its teal work over the track: rosettes in a mosaic frieze and a 42 in every bay.
def dress_bmt(im, g): band(im, g, 2.18, 2.62, rosettes(2.18, 2.62)); picture(im, 2.25 - .30, 2.10, .60, .55, number('42', DEEPTEAL)); warning(im)
wall('ts_bmt_wall', .15, .15, rgb(.79, .79, .75), 23, dress_bmt, .52, False)
# The 7 is low, white and green, and it has been down there a long time.
def dress_seven(im, g): band(im, g, 2.24, 2.56, frieze((GREEN, DEEPTEAL, CREAM), 2.24, 2.56)); picture(im, 2.25 - .26, 2.20, .52, .40, number('42', GREEN)); warning(im)
wall('ts_seven_wall', .15, .075, rgb(.80, .80, .76), 31, dress_seven, .55)
# The shuttle was rebuilt, so it gets big clean tile and one charcoal and blue stripe instead of a frieze.
def dress_shuttle(im, g):
    d = ImageDraw.Draw(im); d.rectangle((*px(0, 2.50), *px(ACROSS, 2.40)), fill=(38, 42, 50)); d.rectangle((*px(0, 2.40), *px(ACROSS, 2.35)), fill=(36, 84, 150))
    for i in range(4):
        a, _ = px(i * 1.5 + .75, 3); d.rectangle((a - 3, px(0, 2.35)[1], a + 3, px(0, .25)[1]), fill=(150, 152, 150))
    warning(im)
wall('ts_shuttle_wall', .20, .10, rgb(.88, .88, .86), 37, dress_shuttle, .16)
# Halls: cream tiles a foot long under a molded border.
def dress_hall(im, g):
    d = ImageDraw.Draw(im); lo, hi = 2.28, 2.62
    for i in range(10):
        a, b = px(i * .45 + .035, hi - .035); e, f = px((i + 1) * .45 - .035, lo + .035); d.rectangle((a, b, e, f), outline=(150, 142, 124), width=5); d.rectangle((a + 18, b + 14, e - 18, f - 14), outline=(172, 164, 146), width=3)
    for z in (lo, hi): d.rectangle((*px(0, z + .012), *px(ACROSS, z - .012)), fill=(128, 120, 104))
    g[(np.mgrid[0:H, 0:W][0] > px(0, hi)[1]) & (np.mgrid[0:H, 0:W][0] < px(0, lo)[1])] = 1; baseboard(im)
wall('ts_hall_wall', .30, .1017, rgb(.84, .815, .74), 43, dress_hall, .26)
# The lower rooms are one flat tile everywhere, a foot long and three inches high: the level
# joints carry through walls, piers and the white column, and the uprights are barely there.
# A green mosaic band runs over the figures' heads, and the foot is light blue and green tile,
# not the black brick a dark baseboard under brick grout used to make.
LOWER_TILE = dict(upright=.22, tone=.007)
def dress_passage(im, g):
    lo, hi = 2.02, 2.20
    def paint(x, z):
        if z < lo + .018 or z > hi - .018: return rgb(.13, .17, .15)
        if z < lo + .036 or z > hi - .036: return GOLD * .82
        u, v = abs(x % 1.5 - .75), abs(z - (lo + hi) / 2)
        if u / .10 + v / .052 < 1: return rgb(.62, .25, .12)
        if u / .19 + v / .072 < 1: return CREAM
        if abs(x % .375 - .1875) < .011: return rgb(.04, .22, .20)
        return rgb(.07, .36, .28) * (1.12 if int(x / .09 + z / .06) % 3 == 0 else .92)
    band(im, g, lo, hi, paint, .018); checker_base(im, .15, ((92, 150, 148), (128, 178, 168), (72, 128, 142), (152, 192, 180), (104, 164, 142)), .15)
    y = np.mgrid[0:H, 0:W][0]; g[y > px(0, .17)[1]] = 1   # no brick grout through the foot tiles
wall('ts_passage_wall', .30, .07625, rgb(.88, .88, .85), 53, dress_passage, .16, **LOWER_TILE)
wall('ts_plain_wall', .30, .07625, rgb(.88, .88, .85), 57, lambda im, g: None, .16, **LOWER_TILE)   # the same tile with no band, for stair shafts where the joints still run level

# ---- one face per hall. The bands sit just under the ceiling that hall really gets in times_sq.py, so a low hall
# does not lose its frieze and a high one does not wear it at chest height.
def dress_main(im, g):
    # the old west end of the 42 St hall: warm tile, a wine and gold mosaic, dark stone at the floor
    band(im, g, 2.24, 2.62, rosettes(2.24, 2.62, WINE, CREAM, GOLD)); stripes(im, (2.16, 2.20, (52, 44, 36))); baseboard(im, (56, 50, 44), .24)
wall('ts_main_wall', .20, .10, rgb(.83, .79, .70), 59, dress_main, .30)
def dress_new(im, g):
    # the rebuilt end where it is plain: big pale tile, panel seams and a dark stone foot.
    # The mosaic is the room's colour, so no stripe or frieze is invented under the ceiling.
    d = ImageDraw.Draw(im)
    for i in range(4):
        a, _ = px(i * 1.5, 3); d.rectangle((a - 3, 0, a + 3, px(0, .22)[1]), fill=(150, 152, 148))
    baseboard(im, (42, 44, 48), .22)
wall('ts_new_wall', .30, .15, rgb(.87, .87, .85), 61, dress_new, .07, False)
def dress_entry(im, g):
    # the tall north entrance: plain cream tile and a dark foot, with mosaic down its west wall
    d = ImageDraw.Draw(im)
    for i in range(4):
        a, _ = px(i * 1.5, 3); d.rectangle((a - 3, 0, a + 3, px(0, .22)[1]), fill=(156, 152, 142))
    baseboard(im, (42, 44, 48), .22)
wall('ts_entry_wall', .20, .10, rgb(.86, .85, .80), 67, dress_entry, .09)
def dress_bway_hall(im, g): band(im, g, 2.28, 2.66, rosettes(2.28, 2.66)); stripes(im, (2.20, 2.24, (34, 38, 38))); checker_base(im)
wall('ts_bway_hall', .15, .075, rgb(.86, .86, .83), 71, dress_bway_hall, .30)
def dress_41(im, g):
    # The glass walls in the walks are full-height pale green panels, not glass block.
    # Four panels fill the 4.5 m repeat, so the dark profiles stay evenly spaced in the
    # room. Their wide, low tiles have almost no joint contrast; one dark line at
    # 2.2 m carries a darker glass band above it, and the foot is only a thin strip.
    d = ImageDraw.Draw(im); r = np.random.default_rng(73); g[:] = 1
    d.rectangle((0, 0, W, H), fill=(142, 168, 156))
    for lo, hi, base, joint in ((.05, 2.20, np.array([158, 184, 168], 'f4'), (132, 158, 145)),
                                (2.235, TALL, np.array([104, 126, 114], 'f4'), (88, 109, 100))):
        d.rectangle((*px(0, hi), *px(ACROSS, lo)), fill=joint)
        rows = max(1, round((hi - lo) / .1075))
        for i in range(20):       # 22.5 cm wide, five to a panel
            for j in range(rows):
                z0, z1 = lo + j * (hi - lo) / rows, lo + (j + 1) * (hi - lo) / rows
                c = base * r.normal(1, .026); a, b = px(i * .225, z1); e, f = px((i + 1) * .225, z0)
                d.rectangle((a + 1, b + 1, e - 1, f - 1), fill=tuple(int(v) for v in np.clip(c, 0, 255)))
                d.line((a + 5, b + 4, e - 5, b + 4), fill=tuple(int(v) for v in np.clip(c * 1.045, 0, 255)), width=2)
    for i in range(5):            # 3 cm dark profiles, floor to ceiling
        a, _ = px(i * 1.125, 3); w = .03 / ACROSS * W / 2
        d.rectangle((a - w, 0, a + w, H), fill=(35, 40, 41))
    d.rectangle((*px(0, 2.235), *px(ACROSS, 2.20)), fill=(35, 40, 41))
    d.rectangle((*px(0, .05), *px(ACROSS, 0)), fill=(35, 38, 38))
    for i in (0, 2):              # lit orange plates, 20 cm, every second panel
        x = (i + .5) * 1.125; a, b = px(x - .095, 1.695); e, f = px(x + .095, 1.505)
        d.rectangle((a, b, e, f), fill=(28, 30, 31))
        a, b = px(x - .08, 1.68); e, f = px(x + .08, 1.52)
        d.rectangle((a, b, e, f), fill=(205, 76, 14))
        d.rectangle((a + 10, b + 10, e - 10, f - 10), fill=(226, 103, 24))
        d.ellipse(((a + e) / 2 - 18, (b + f) / 2 - 18, (a + e) / 2 + 18, (b + f) / 2 + 18), fill=(244, 151, 58))
wall('ts_41_wall', .225, .1075, rgb(.62, .72, .66), 73, dress_41, .07, False)
def dress_irt_hall(im, g): band(im, g, 2.18, 2.56, frieze((TEAL, DEEPTEAL, PURPLE), 2.18, 2.56)); checker_base(im, .22)
wall('ts_irt_hall', .1524, .0762, rgb(.84, .82, .77), 79, dress_irt_hall, .34)
# 40 St is white glazed tile in the walk, not the weathered halls over it: the same mosaic
# bands, almost no grime, and a plain dark foot instead of a teal checker.
def dress_40(band_):
    def dress(im, g): band_(im, g); baseboard(im, (52, 52, 50), .20)
    return dress
wall('ts_bmt_40_wall', .15, .075, rgb(.925, .918, .895), 131, dress_40(lambda im, g: (band(im, g, 2.28, 2.66, rosettes(2.28, 2.66)), stripes(im, (2.20, 2.24, (34, 38, 38))))), .055)
wall('ts_irt_40_wall', .1524, .0762, rgb(.92, .912, .888), 137, dress_40(lambda im, g: band(im, g, 2.18, 2.56, frieze((TEAL, DEEPTEAL, PURPLE), 2.18, 2.56))), .055)
# The ramp and the long passage wear the lower rooms' tile and band too, column included.
wall('ts_pa_wall', .30, .07625, rgb(.88, .88, .85), 83, dress_passage, .18, **LOWER_TILE)
def dress_bryant(im, g):
    # white square tile with thin colored lines let into it, a few to a bay and never quite evenly spaced
    d = ImageDraw.Draw(im); cols = ((196, 42, 44), (30, 110, 160), (240, 180, 36), (28, 140, 96), (128, 58, 150), (232, 106, 40))
    for i, x in enumerate((.12,.32,.39,.61,.88,1.18,1.42,1.88,1.95,2.02,2.31,2.72,3.05,3.44,3.51,3.82,4.16,4.38)):
        a, _ = px(x, 3); d.rectangle((a - 3, px(0, 2.82)[1], a + 3, px(0, .22)[1]), fill=cols[i % len(cols)])
    baseboard(im, (36, 38, 42), .22)
wall('ts_bryant_wall', .075, .075, rgb(.84, .84, .81), 89, dress_bryant, .30, False)

# ---- floors, 4.5 m each way, and ceilings, 3 m each way
def floor(name, base, seed, tile=.30, speck=.05, gum=90, vary=.075, joint=.40, even=False):
    if not want(name): return
    S = 1536; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S * tile / 4.5; u, v = x % q, y % q; n = int(round(S / q)); tid = (np.floor(y / q) * n + np.floor(x / q)).astype(int) % (n * n); r = np.random.default_rng(seed); t = r.normal(0, 1, n * n); e = np.minimum(np.minimum(u, q - u), np.minimum(v, q - v)); g = np.clip((e - (.7 if even else 1.4)) / (.8 if even else 1.4), 0, 1); c = base * (1 + vary * t[tid])[..., None]; c = c if even else c * np.where((r.random(n * n) < .07)[tid][..., None], 1.18, 1.0)
    n1, n2 = noise(S, S, [(600, 1), (200, .7), (70, .4)], seed + 1), noise(S, S, [(28, 1), (9, .8), (4, .5)], seed + 2); sp = r.random((S, S)).astype('f4'); c = c + ((sp > .96) * speck - (sp < .06) * speck * 1.2)[..., None]; c = c * ((.90 + .14 * n1 + .05 * n2) if even else (.78 + .28 * n1 + .10 * n2))[..., None]; c = c * g[..., None] + base * joint * (.7 + .6 * n2)[..., None] * (1 - g[..., None])
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(gum): a, b = r.random(2) * S; s = r.uniform(3, 8); d.ellipse((a - s, b - s * .7, a + s, b + s * .7), fill=(24, 22, 20, int(r.uniform(60, 165))))
    for _ in range(7): a, b = r.random(2) * S; d.line([(a + i * r.uniform(16, 55), b + r.normal(0, 24)) for i in range(6)], fill=(40, 38, 34, 110), width=2)
    normal(name, blur(g, 1.2) * .9 + n2 * .22 + t[tid] * .05, 1.1); save(name, np.asarray(im).astype('f4') / 255)
floor('ts_floor', rgb(.105, .100, .092), 71, .30, .045, 180, vary=.055, joint=.62)
floor('ts_hall_floor', rgb(.150, .132, .108), 83, .30, speck=.10, gum=140, vary=.060, joint=.64)
# About twice the old lower floor in linear light, against the walks' floor over wall: dark
# gray square tile that still gives the lamps something to shine in, not a black slab.
floor('ts_lower_floor', rgb(.135, .130, .122), 71, .30, .040, 160, vary=.060, joint=.62)
floor('ts_passage_floor', rgb(.125, .110, .096), 97, .15, .080, 200, vary=.07, joint=.60)
# The rebuilt room's floor, measured against the walks: even large warm gray tiles,
# thin joints and almost no tile-to-tile change, so the polish in the shader does the
# work. Under the mural the cream room begins, in light beige gray small tiles, and
# 40 St is light gray small tile again, not the brown hall floor.
floor('ts_42_floor', rgb(.145, .136, .116), 111, .45, .028, 110, vary=.04, joint=.66)
floor('ts_bway_floor', rgb(.195, .172, .138), 113, .30, .012, 55, vary=.025, joint=.34, even=True)
floor('ts_40_floor', rgb(.260, .254, .240), 127, .15, .030, 120, vary=.05, joint=.68)
floor('ts_shuttle_floor', rgb(.190, .170, .142), 103, .30, .035, 120, vary=.045, joint=.66)
def ceiling(name, base, seed, panel=None, tint=None):
    if not want(name): return
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); n1 = noise(S, S, [(560, 1), (200, .6), (64, .3)], seed); n2 = noise(S, S, [(34, 1), (11, .8), (4, .5)], seed + 1); c = base[None, None] * (.88 + .13 * n1 + .02 * n2)[..., None]
    leak = np.clip(noise(S, S, [(420, 1), (110, .5), (30, .3)], seed + 2) * 1.7 - 1.14, 0, 1); c = c * (1 - leak[..., None] * rgb(.10, .12, .16)); c = c * (1 - (np.exp(-((leak - .10) / .05) ** 2) * .05)[..., None] * rgb(.5, .8, 1.)); h = n2 * .3
    if panel:
        q = S * panel / 3; u, v = x % q, y % q; e = np.minimum(np.minimum(u, q - u), np.minimum(v, q - v)); seam = np.clip((e - 1.5) / 1.5, 0, 1); n = int(round(S / q)); tid = (np.floor(y / q) * n + np.floor(x / q)).astype(int) % (n * n); r = np.random.default_rng(seed + 3); k = r.random(n * n)[tid]
        if tint is not None: c = c * (1 - k[..., None] * .55) + tint[None, None] * (.82 + .2 * n1)[..., None] * k[..., None] * .55
        c *= (.28 + .72 * seam)[..., None]; h = seam + n2 * .15
        im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
        for i in range(n + 1):
            for j in range(n + 1):
                for a, b in ((14, 14), (-14, 14), (14, -14), (-14, -14)): d.ellipse((i * q + a - 3, j * q + b - 3, i * q + a + 3, j * q + b + 3), fill=(24, 24, 28))
        c = np.asarray(im).astype('f4') / 255
    else:
        for q in (0, S // 2): d = np.minimum(np.abs(y - q), S - np.abs(y - q)); c *= (1 - .22 * np.exp(-(d / 2.2) ** 2))[..., None]
    normal(name, h, .8); save(name, c)
ceiling('ts_ceiling', rgb(.36, .34, .30), 91)
ceiling('ts_dark_ceiling', rgb(.25, .26, .26), 97, .75)   # dark concrete, not a black lid: the 7 and the lower mezzanine still show their panels
# The shuttle hall's low ceiling is blue and purple panels, which is how you know where you are before you see a sign.
ceiling('ts_shuttle_ceiling', rgb(.48, .46, .41), 101, .75)  # cream panels in the walks, not a black lid
ceiling('ts_ceiling_old', rgb(.30, .285, .25), 107)          # weathered cream concrete, for the old mezzanines
ceiling('ts_ceiling_new', rgb(.68, .69, .70), 109, 1.5)    # big clean gray panels, for the rebuilt end
ceiling('ts_40_ceiling', rgb(.68, .67, .64), 139)          # 40 St's white paint, near neutral in the walk, not brown concrete

# ---- painted steel for the columns, and the escalator steps
def steel(name, base, seed, chips=.5, tone=1.):
    if not want(name): return
    S = 512; n1 = noise(S, S, [(180, 1), (56, .8), (18, .5)], seed); runs = noise(6, S, [(36, 1), (10, .7)], seed + 1)[:1].repeat(S, 0); chip = np.clip(noise(S, S, [(52, 1), (15, .8)], seed + 2) * 3.2 - 2.58, 0, 1)
    c = base[None, None] * (1 + tone * ((.84 + .20 * n1 + .07 * runs) - 1))[..., None]; c = c * (1 - chip[..., None] * chips * rgb(.3, .35, .3)); normal(name, (n1 * 1.6 + runs * .6 + chip) * tone, 1.0); save(name, c)
steel('ts_green', rgb(.075, .20, .13), 201)
steel('ts_blue', rgb(.07, .15, .30), 203)
steel('ts_gray', rgb(.30, .31, .33), 207, .3)
steel('ts_cream', rgb(.87, .845, .79), 213, .03, .18)
steel('ts_white', rgb(.90, .895, .87), 215, .22)
steel('ts_slate', rgb(.13, .16, .20), 219)
steel('ts_charcoal', rgb(.16, .17, .19), 223, .25)
def rivet_face(name, base, seed):
    if not want(name): return
    W2, H2 = 256, 1024; n1 = noise(H2, W2, [(180, 1), (52, .8), (18, .5)], seed); chip = np.clip(noise(H2, W2, [(60, 1), (18, .8)], seed + 2) * 3.2 - 2.58, 0, 1)
    c = base[None, None] * (.84 + .20 * n1)[..., None]; c = c * (1 - chip[..., None] * .5 * rgb(.35, .3, .25)); h = n1 * .4
    for cx in (64, 192):
        for cy in range(42, H2, 84):
            y, x = np.mgrid[0:H2, 0:W2]; q = np.exp(-(((x - cx) / 15.) ** 2 + ((y - cy) / 15.) ** 2)); h = h + q * 3; c = c * (1 + q[..., None] * .22 - np.exp(-(((x - cx - 8) / 15.) ** 2 + ((y - cy - 8) / 15.) ** 2))[..., None] * .22)
    normal(name, h, 1.2); save(name, c)
rivet_face('ts_rivets_cream', rgb(.87, .845, .79), 227); rivet_face('ts_rivets_green', rgb(.075, .20, .13), 229); rivet_face('ts_rivets_dark', rgb(.20, .22, .25), 231); rivet_face('ts_rivets_blue', rgb(.07, .15, .30), 235)
if want('ts_block'):
    S = 512; im = Image.new('RGB', (S, S), (52, 58, 58)); d = ImageDraw.Draw(im); r = np.random.default_rng(233)
    for i in range(4):
        for j in range(4):
            c = np.array([116, 122, 104], 'f4') * r.normal(1, .055); a, b, e, f = i * 128, j * 128, (i + 1) * 128, (j + 1) * 128
            d.rectangle((a + 4, b + 4, e - 4, f - 4), fill=tuple(int(v) for v in c)); d.line((a + 12, f - 12, e - 24, b + 12), fill=(142, 148, 132), width=6); d.rectangle((a + 22, b + 22, e - 22, f - 22), outline=tuple(int(v * .86) for v in c), width=4)
    flat_normal('ts_block'); save('ts_block', np.asarray(im).astype('f4') / 255)
if want('ts_step'):
    S = 512; y, x = np.mgrid[0:S, 0:S].astype('f4'); groove = .72 + .28 * np.abs(((x / 13) % 1) - .5) * 2; n1 = noise(S, S, [(160, 1), (40, .6)], 301); c = rgb(.46, .47, .48)[None, None] * (groove * (.82 + .2 * n1))[..., None]
    edge = (x < 34) | (x > S - 34); c[edge] = (rgb(.72, .50, .07) * (.75 + .3 * n1[edge][:, None])); c[y < 22] *= .55; normal('ts_step', groove, 2.0); save('ts_step', c)


# ---- shops and mosaic plaques, all of them our own. The shop sheet is four back walls, two by two; geometry in
# times_sq.py puts a counter, shelves and a real recess in front of them, so none of this has to fake the depth.
def packets(d, x0, x1, y, tall, r, cols, w=(18, 42)):
    x = x0
    while x < x1 - 12:
        if r.random() < .05: x += int(r.uniform(14, 44)); continue
        ww = int(r.uniform(*w)); c = np.array(cols[int(r.integers(0, len(cols)))], 'f4') * r.uniform(.72, 1.0); c = tuple(int(v) for v in c); h = tall * r.uniform(.78, 1)
        d.rounded_rectangle((x, y - h, min(x1, x + ww), y), 3, fill=c)
        d.rectangle((x + 3, y - h * .72, min(x1 - 3, x + ww - 3), y - h * .40), fill=(238, 234, 224))
        for j in range(3): d.rectangle((x + 7, y - h * .66 + j * 7, min(x1 - 7, x + ww - int(r.uniform(7, max(8, ww * .4)))), y - h * .66 + j * 7 + 3), fill=(52, 52, 58))
        d.line((x + 2, y - h + 3, x + 2, y - 3), fill=tuple(min(255, int(v * 1.3 + 22)) for v in c), width=3)
        d.line((min(x1, x + ww) - 2, y - h + 3, min(x1, x + ww) - 2, y - 3), fill=tuple(int(v * .55) for v in c), width=3)
        x += ww + 4
def shelf_rows(d, r, cols, board=(52, 48, 44), x0=28, x1=760):
    for y in (150, 238, 326, 424):
        packets(d, x0, x1, y, 72, r, cols); d.rectangle((x0 - 10, y, x1 + 10, y + 10), fill=board); d.rectangle((x0 - 10, y + 10, x1 + 10, y + 15), fill=tuple(int(v * .55) for v in board))
if want('ts_shop'):
    S = Image.new('RGB', (2048, 1024)); cols = [(214, 54, 48), (240, 176, 40), (36, 116, 170), (38, 150, 110), (238, 232, 214), (128, 62, 150), (232, 116, 54), (52, 62, 120)]
    for kind in range(4):
        im = Image.new('RGB', (1024, 512), (38, 36, 38) if kind < 2 else (92, 70, 52) if kind == 2 else (54, 50, 58)); d = ImageDraw.Draw(im); r = np.random.default_rng(400 + kind)
        d.rectangle((0, 0, 1024, 42), fill=(24, 24, 28))
        for x in range(70, 1024, 150): d.rectangle((x, 14, x + 104, 26), fill=(255, 244, 210))   # tubes over the stock
        if kind == 0:      # newsstand: magazines up top, packets and bottles, a lit drinks fridge on the right
            packets(d, 24, 770, 132, 82, r, cols, (46, 72)); shelf_rows(d, r, cols)
            d.rectangle((792, 58, 1000, 500), fill=(30, 38, 52)); d.rectangle((806, 96, 986, 486), fill=(150, 196, 220)); d.rectangle((806, 66, 986, 92), fill=(220, 240, 250))
            for y in (170, 250, 330, 410, 482):
                packets(d, 814, 978, y, 58, r, cols, (16, 28)); d.rectangle((806, y, 986, y + 6), fill=(210, 226, 236))
            d.line((896, 96, 896, 486), fill=(30, 38, 52), width=8)
        elif kind == 1:    # records: square sleeves in bins, posters over them
            for x, c in zip((40, 300, 560, 800), (cols[0], cols[2], cols[1], cols[5])):
                d.rectangle((x, 52, x + 190, 176), fill=c); d.ellipse((x + 42, 66, x + 148, 172), fill=(22, 22, 26)); d.ellipse((x + 80, 104, x + 110, 134), fill=(240, 210, 120))
            for y in (282, 392, 492):
                packets(d, 30, 994, y, 88, r, cols, (76, 96)); d.rectangle((20, y, 1004, y + 12), fill=(24, 24, 28))
            for x in range(20, 1024, 250): d.rectangle((x, 188, x + 12, 500), fill=(24, 24, 28))
        elif kind == 2:    # coffee: menu boards nobody can quite read, cups, jars and a pastry case
            for x in (40, 360, 680):
                d.rectangle((x, 54, x + 290, 180), fill=(30, 32, 34)); d.rectangle((x + 22, 78, x + 150, 94), fill=(240, 226, 200))
                for j in range(5): d.rectangle((x + 22, 112 + j * 13, x + int(r.uniform(150, 245)), 118 + j * 13), fill=(190, 186, 176)); d.rectangle((x + 252, 112 + j * 13, x + 272, 118 + j * 13), fill=(240, 226, 200))
            for y in (286, 380, 478):
                packets(d, 34, 620, y, 76, r, [(238, 232, 220), (196, 150, 104), (120, 84, 58), (52, 92, 84)]); d.rectangle((24, y, 630, y + 10), fill=(70, 52, 38))
            d.rectangle((656, 218, 990, 492), fill=(44, 40, 38)); d.rectangle((670, 238, 976, 430), fill=(196, 214, 216))
            for y in (300, 364, 426):
                for x in range(690, 950, 44): d.ellipse((x, y - 30, x + 36, y), fill=(214, 164, 104) if (x // 44) % 2 else (150, 96, 62))
                d.rectangle((670, y, 976, y + 7), fill=(230, 236, 238))
        else:              # books and cards: spines, boxed gifts, a rack of pale cards
            for y in (150, 238, 326, 424, 496):
                x = 30
                while x < 700:
                    ww = int(r.uniform(10, 26)); c = cols[int(r.integers(0, len(cols)))]; d.rectangle((x, y - int(r.uniform(58, 76)), x + ww, y), fill=c); d.line((x + 3, y - 52, x + 3, y - 10), fill=(240, 232, 210), width=2); x += ww + 3
                d.rectangle((20, y, 712, y + 10), fill=(38, 34, 40))
            d.rectangle((740, 60, 994, 500), fill=(226, 222, 212))
            for j in range(6):
                for i in range(4): d.rectangle((758 + i * 58, 82 + j * 68, 802 + i * 58, 138 + j * 68), fill=cols[(i + j) % len(cols)]); d.rectangle((766 + i * 58, 92 + j * 68, 794 + i * 58, 118 + j * 68), fill=(246, 242, 232))
        d.rectangle((0, 500, 1024, 512), fill=(22, 22, 24)); S.paste(im, (1024 * (kind % 2), 512 * (kind // 2)))
    a = np.asarray(S).astype('f4') / 255; grey = a.mean(-1, keepdims=True); a = grey + (a - grey) * .82
    flat_normal('ts_shop'); save('ts_shop', a * (.86 + .18 * noise(1024, 2048, [(300, 1), (70, .5), (16, .3)], 441))[..., None])
if want('ts_shop_sign'):
    S = Image.new('RGB', (2048, 512)); d = ImageDraw.Draw(S)
    for i, (words, back, ink, at) in enumerate((('NEWS & SNACKS', (18, 18, 22), (250, 214, 90), 90), ('RECORDS', (16, 16, 20), (246, 242, 236), 90), ('COFFEE', (54, 34, 26), (250, 230, 200), 90), ('BOOKS & CARDS', (28, 44, 58), (240, 238, 228), 90))):
        y = 128 * i; d.rectangle((0, y, 2048, y + 128), fill=back); d.rectangle((0, y + 116, 2048, y + 128), fill=(240, 190, 70) if i == 0 else (150, 150, 154))
        d.text((at, y + 64), words, font=font(82), fill=ink, anchor='lm')
        if i == 1: d.ellipse((1780, y + 14, 1880, y + 114), fill=(246, 242, 236)); d.ellipse((1794, y + 28, 1866, y + 100), fill=back); d.ellipse((1820, y + 54, 1840, y + 74), fill=(214, 54, 48))
        if i == 2: d.rounded_rectangle((1800, y + 38, 1884, y + 104), 10, fill=(246, 242, 236)); d.arc((1868, y + 48, 1924, y + 96), -80, 80, fill=(246, 242, 236), width=9)
    flat_normal('ts_shop_sign'); save('ts_shop_sign', np.asarray(S).astype('f4') / 255)
if want('ts_shutter'):
    W2, H2 = 1024, 512; y, x = np.mgrid[0:H2, 0:W2].astype('f4'); slat = .68 + .32 * np.abs(((y / 26) % 1) - .5) * 2; n1 = noise(H2, W2, [(220, 1), (60, .7), (20, .4)], 431)
    c = rgb(.42, .43, .45)[None, None] * (slat * (.80 + .26 * n1))[..., None]; c[np.abs(x - 512) < 5] *= .45; c[y > H2 - 34] *= .55
    normal('ts_shutter', slat * 2 + n1 * .3, 1.4); save('ts_shutter', c)
if want('ts_mosaics'):
    # Four plaques to let into a frieze: the IRT T, Broadway's 42, the 40 St halls, and a 7 for the lower level
    S = Image.new('RGB', (2048, 512), I8(DEEPTEAL))
    for i, paint in enumerate((tee, number('42', DEEPTEAL), number('40', PURPLE), number('7', PURPLE))):
        t = Image.new('RGB', (512, 512)); paint(ImageDraw.Draw(t), 512, 512); d = ImageDraw.Draw(t); d.rectangle((0, 0, 512, 512), outline=I8(GOLD), width=14); d.rectangle((22, 22, 490, 490), outline=I8(CREAM), width=5)
        t = t.resize((46, 46), Image.BOX).resize((512, 512), Image.NEAREST); d = ImageDraw.Draw(t)
        for q in range(0, 513, 11): d.line((q, 0, q, 512), fill=(92, 88, 78)); d.line((0, q, 512, q), fill=(92, 88, 78))
        S.paste(t, (512 * i, 0))
    flat_normal('ts_mosaics'); save('ts_mosaics', np.asarray(S).astype('f4') / 255 * (.92 + .08 * noise(512, 2048, [(240, 1), (50, .6)], 437))[..., None])


# ---- up on the street: tower faces with room left for screens, and the plaza pavers Broadway runs over.
if want('ts_screen'):
    # The same made-up ads the lit cases use, under this station's own name. Only the name is new, and it is
    # what lets the bake run a billboard many times brighter than a case in a passage.
    Image.open(O + 'ads.png').convert('RGB').save(O + 'ts_screen.png', compress_level=1); flat_normal('ts_screen'); print('ts_screen', flush=True)
if want('ts_shopfront'):
    # Five street shopfronts on one sheet, a theatre, a diner, gifts, coats and an all-night pharmacy. Each one
    # is lit from inside and carries its own sign, windows, doors and goods, so a tower's face never decides what
    # shop is under it. The glass has no painted reflection: the old white slash across every window read as a
    # diagonal stripe on the building, and real light comes from the bake now.
    S = Image.new('RGB', (1024, 1920))
    def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
    def window(d, x0, x1, back, frame, top=92, bottom=360, floor=(112, 96, 82)):
        d.rectangle((x0 - 7, top - 7, x1 + 7, bottom + 7), fill=frame); d.rectangle((x0, top, x1, bottom), fill=back)
        d.rectangle((x0, top, x1, top + 30), fill=shade(back, .72))
        for x in range(x0 + 26, x1 - 54, 96): d.rounded_rectangle((x, top + 11, x + 62, top + 19), 4, fill=(255, 247, 222))
        d.rectangle((x0, bottom - 30, x1, bottom), fill=floor); d.rectangle((x0, bottom - 30, x1, bottom - 24), fill=shade(floor, 1.35))
        for x in range(x0 + 54, x1, 108): d.line((x, bottom - 24, x, bottom), fill=shade(floor, .76), width=3)
    def posts(d, xs, frame, top=85, bottom=367):
        for x in xs: d.rectangle((x - 5, top, x + 5, bottom), fill=frame)
    def doors(d, x0, x1, frame, glass, top=112):
        d.rectangle((x0 - 8, top - 8, x1 + 8, 384), fill=frame); mid = (x0 + x1) // 2
        for a, b in ((x0, mid - 5), (mid + 5, x1)):
            d.rectangle((a, top, b, 384), fill=shade(frame, .82)); d.rectangle((a + 9, top + 12, b - 9, 318), fill=glass)
            d.rectangle((a + 9, top + 12, b - 9, top + 42), fill=shade(glass, .78))
            for x in range(a + 30, b - 18, 42): d.rounded_rectangle((x, top + 22, x + 24, top + 29), 3, fill=(255, 247, 222))
            d.rectangle((a + 9, 252, b - 9, 262), fill=shade(frame, .82)); d.rectangle((a + 9, 262, b - 9, 318), fill=shade(glass, .88))
            d.rectangle((a, 326, b, 384), fill=shade(frame, 1.18))
        for x in (mid - 22, mid + 22): d.rectangle((x - 3, 232, x + 3, 296), fill=(226, 222, 206))
    def shelves(d, x0, x1, r, cols, board, ys=(184, 246, 308, 356)):
        for y in ys:
            packets(d, x0, x1, y, 52, r, cols, (22, 42)); d.rectangle((x0 - 8, y, x1 + 8, y + 7), fill=board)
            for x in range(x0 + 18, x1 - 10, 74): d.rectangle((x, y + 9, x + 24, y + 17), fill=(246, 242, 228))
    def sign(d, back, band, words, ink, at=512, size=54, anchor='mm'):
        d.rectangle((0, 0, 1024, 78), fill=back); d.rectangle((0, 72, 1024, 80), fill=band)
        d.text((at, 40), words, font=font(size), fill=ink, anchor=anchor)
    for kind in range(5):
        im = Image.new('RGB', (1024, 384)); d = ImageDraw.Draw(im); r = np.random.default_rng(700 + kind)
        if kind == 0:      # a theatre: bulbs round the sign, two poster cases, and a warm lobby behind brass doors
            d.rectangle((0, 0, 1024, 384), fill=(62, 34, 38)); sign(d, (108, 24, 34), (206, 158, 72), 'L A N T E R N', (255, 224, 150), size=58)
            for x in range(18, 1010, 34):
                for y in (8, 70): d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 238, 190)); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 252, 235))
            d.text((512, 96), 'THEATRE', font=font(20), fill=(226, 188, 110), anchor='mm')
            for x0, title, back, sun in ((48, ('THE', 'NIGHT', 'TRAIN'), (36, 58, 104), (246, 198, 84)), (792, ('SUMMER', 'IN THE', 'CITY'), (176, 74, 62), (250, 226, 170))):
                d.rectangle((x0 - 8, 104, x0 + 192, 368), fill=(150, 116, 62)); d.rectangle((x0, 112, x0 + 184, 360), fill=back)
                d.ellipse((x0 + 116, 128, x0 + 170, 182), fill=sun)
                for i, h in enumerate((92, 138, 76, 118, 64, 104)):
                    x = x0 + 8 + i * 30; d.rectangle((x, 360 - h, x + 24, 360), fill=(28, 30, 48))
                    for y in range(360 - h + 12, 348, 22): d.rectangle((x + 5, y, x + 11, y + 9), fill=(255, 220, 150)); d.rectangle((x + 14, y, x + 20, y + 9), fill=(190, 210, 230))
                for i, words in enumerate(title): d.text((x0 + 92, 142 + i * 38), words, font=font(34), fill=(250, 242, 224), anchor='mm')
            window(d, 276, 748, (232, 196, 150), (150, 116, 62), top=112, bottom=360, floor=(126, 54, 48))
            for x in range(330, 730, 80):
                d.line((x, 112, x, 150), fill=(110, 78, 48), width=3); d.ellipse((x - 17, 148, x + 17, 176), fill=(255, 238, 190))
            d.rectangle((292, 238, 732, 252), fill=(150, 70, 58))
            for x in range(312, 720, 68): d.rectangle((x, 196, x + 38, 238), fill=(108, 44, 48)); d.rectangle((x + 5, 202, x + 33, 232), fill=(240, 214, 170))
            doors(d, 384, 504, (150, 116, 62), (206, 160, 108), top=176); doors(d, 520, 640, (150, 116, 62), (206, 160, 108), top=176)
            for x0 in (282, 662): d.rectangle((x0, 282, x0 + 80, 368), fill=(86, 40, 42)); d.rectangle((x0 + 8, 292, x0 + 72, 330), fill=(246, 220, 178)); d.text((x0 + 40, 350), 'TICKETS', font=font(15), fill=(240, 214, 160), anchor='mm')
        elif kind == 1:    # a diner: stainless, red booths, a counter with stools, and menus over the grill
            d.rectangle((0, 0, 1024, 384), fill=(38, 92, 100)); sign(d, (22, 76, 88), (198, 64, 56), 'MOON DINER', (250, 240, 214), at=58, size=56, anchor='lm')
            d.text((966, 40), 'COFFEE  ·  GRILL', font=font(25), fill=(250, 214, 150), anchor='rm'); d.rectangle((0, 80, 1024, 90), fill=(188, 196, 198))
            window(d, 38, 742, (238, 214, 178), (150, 162, 166), top=104, bottom=362, floor=(92, 104, 106))
            for x in (66, 306, 546):
                d.rectangle((x, 142, x + 206, 196), fill=(44, 48, 52))
                for j in range(4): d.rectangle((x + 16, 154 + j * 10, x + int(r.uniform(120, 166)), 159 + j * 10), fill=(220, 216, 198)); d.rectangle((x + 176, 154 + j * 10, x + 192, 159 + j * 10), fill=(250, 214, 150))
            d.rectangle((52, 252, 728, 266), fill=(206, 212, 214)); d.rectangle((52, 266, 728, 326), fill=(64, 112, 118))
            for x in range(76, 720, 64): d.rectangle((x, 276, x + 34, 316), fill=(48, 92, 100))
            for x in range(92, 730, 76):
                d.ellipse((x - 23, 244, x + 23, 264), fill=(178, 48, 48)); d.rectangle((x - 4, 264, x + 4, 338), fill=(170, 178, 182)); d.ellipse((x - 18, 334, x + 18, 344), fill=(130, 140, 144))
                d.line((x + 28, 104, x + 28, 136), fill=(70, 76, 80), width=3); d.polygon([(x + 10, 158), (x + 46, 158), (x + 28, 134)], fill=(198, 64, 56))
            for x in (70, 250, 430, 610): d.rectangle((x, 330, x + 128, 362), fill=(150, 44, 46)); d.rectangle((x + 12, 318, x + 116, 334), fill=(240, 232, 214))
            posts(d, (216, 390, 564), (150, 162, 166), top=97, bottom=369); doors(d, 778, 972, (150, 162, 166), (222, 198, 164), top=104)
            d.rectangle((786, 128, 964, 170), fill=(198, 64, 56)); d.text((875, 149), 'OPEN', font=font(28), fill=(255, 240, 220), anchor='mm')
        elif kind == 2:    # gifts and news, bright as a fridge, with cards and shelves right up to the door
            d.rectangle((0, 0, 1024, 384), fill=(36, 48, 82)); sign(d, (242, 184, 42), (36, 48, 82), 'GIFTS & NEWS', (30, 42, 76), size=58)
            window(d, 34, 408, (238, 240, 236), (30, 42, 76), floor=(150, 154, 158)); window(d, 616, 990, (238, 240, 236), (30, 42, 76), floor=(150, 154, 158))
            cols = [(214, 54, 48), (240, 176, 40), (36, 116, 170), (38, 150, 110), (128, 62, 150), (232, 116, 54), (52, 62, 120)]
            shelves(d, 52, 390, r, cols, (52, 62, 92)); shelves(d, 634, 972, r, cols, (52, 62, 92))
            for x0 in (52, 634):
                for i in range(6):
                    x = x0 + i * 56; d.rectangle((x, 126, x + 44, 172), fill=cols[(i + kind) % 7]); d.rectangle((x + 6, 134, x + 38, 156), fill=(246, 242, 232)); d.ellipse((x + 16, 138, x + 30, 152), fill=cols[(i + 3) % 7])
            d.rectangle((424, 86, 600, 384), fill=(54, 58, 70)); doors(d, 444, 580, (30, 42, 76), (210, 220, 224), top=104); posts(d, (220, 802), (30, 42, 76))
            d.rectangle((452, 128, 572, 164), fill=(242, 184, 42)); d.text((512, 146), 'OPEN', font=font(24), fill=(30, 42, 76), anchor='mm')
            for x, words in ((124, 'POSTCARDS'), (900, 'PAPERS')): d.rectangle((x - 76, 318, x + 76, 352), fill=(250, 246, 236)); d.text((x, 335), words, font=font(21), fill=(30, 42, 76), anchor='mm')
        elif kind == 3:    # coats, quieter than the rest: two displays, rails of clothes, and a dark recess
            d.rectangle((0, 0, 1024, 384), fill=(42, 44, 50)); sign(d, (34, 36, 42), (150, 142, 124), 'COATS & SUITS', (232, 224, 204), size=50)
            for x0, x1 in ((42, 430), (594, 982)):
                window(d, x0, x1, (204, 202, 188), (28, 30, 36), floor=(96, 88, 78))
                d.rectangle((x0 + 18, 330, x1 - 18, 360), fill=(176, 168, 150))
                for x in range(x0 + 44, x1 - 20, 82): d.ellipse((x - 26, 116, x + 26, 136), fill=(255, 244, 214))
            coats = [(72, 82, 96), (126, 92, 70), (62, 92, 82), (150, 132, 112), (88, 64, 78), (44, 52, 72)]
            for x0 in (70, 622):
                d.line((x0, 190, x0 + 190, 190), fill=(70, 72, 78), width=6)
                for i in range(7):
                    x = x0 + 8 + i * 26; c = coats[(i + x0 // 100) % 6]; d.line((x + 10, 190, x + 10, 204), fill=(70, 72, 78), width=3)
                    d.polygon([(x + 10, 202), (x + 26, 214), (x + 22, 306), (x - 2, 306), (x - 6, 214)], fill=c); d.line((x + 10, 214, x + 10, 300), fill=shade(c, .68), width=3)
            for x, c in ((344, (62, 92, 82)), (896, (126, 80, 64))):
                d.ellipse((x - 15, 146, x + 15, 184), fill=(178, 164, 148)); d.rectangle((x - 5, 182, x + 5, 196), fill=(196, 184, 168))
                d.polygon([(x, 194), (x + 42, 210), (x + 34, 318), (x - 34, 318), (x - 42, 210)], fill=c); d.polygon([(x, 198), (x + 16, 232), (x, 262), (x - 16, 232)], fill=(238, 232, 220))
                d.rectangle((x - 4, 318, x + 4, 350), fill=(60, 62, 68)); d.ellipse((x - 34, 346, x + 34, 358), fill=(60, 62, 68))
            for x0 in (84, 636):
                d.rectangle((x0, 322, x0 + 150, 332), fill=(70, 72, 78))
                for i, c in enumerate(coats): d.rectangle((x0 + 10 + (i % 3) * 48, 306 - (i // 3) * 15, x0 + 48 + (i % 3) * 48, 320 - (i // 3) * 15), fill=c)
            d.rectangle((446, 86, 578, 384), fill=(24, 26, 32)); doors(d, 466, 558, (150, 142, 124), (84, 92, 98), top=122)
            for x in (140, 884): d.rectangle((x - 58, 104, x + 58, 132), fill=(42, 44, 50)); d.text((x, 118), 'NEW IN', font=font(19), fill=(232, 224, 204), anchor='mm')
        else:              # the pharmacy that never shuts, in cool white with a green cross and drinks at the end
            d.rectangle((0, 0, 1024, 384), fill=(226, 232, 230)); sign(d, (238, 242, 240), (28, 132, 92), 'ALL NIGHT', (24, 92, 72), at=150, size=58, anchor='lm')
            d.rectangle((58, 18, 78, 62), fill=(28, 160, 104)); d.rectangle((46, 30, 90, 50), fill=(28, 160, 104))
            d.text((966, 40), 'PHARMACY', font=font(30), fill=(24, 92, 72), anchor='rm')
            window(d, 34, 622, (228, 238, 240), (52, 96, 92), floor=(168, 182, 184))
            cols = [(240, 244, 244), (64, 140, 180), (38, 150, 110), (240, 190, 70), (214, 90, 80), (150, 190, 210)]
            shelves(d, 54, 330, r, cols, (190, 202, 204)); shelves(d, 360, 602, r, cols, (190, 202, 204))
            for x in (140, 330, 520): d.line((x, 92, x, 128), fill=(120, 140, 140), width=3); d.rectangle((x - 42, 128, x + 42, 152), fill=(28, 132, 92)); d.rectangle((x - 28, 137, x + 28, 144), fill=(240, 248, 246))
            posts(d, (230, 426), (52, 96, 92)); doors(d, 652, 812, (52, 96, 92), (198, 222, 226), top=104)
            window(d, 842, 990, (176, 214, 228), (52, 96, 92), top=104, bottom=362, floor=(140, 170, 182))
            shelves(d, 856, 978, r, [(214, 54, 48), (240, 176, 40), (36, 150, 130), (52, 92, 170)], (210, 228, 236), ys=(196, 258, 320))
            posts(d, (916,), (52, 96, 92), top=97, bottom=369)
        for x in (0, 994): d.rectangle((x, 80, x + 30, 384), fill=(48, 48, 54) if kind != 4 else (178, 190, 190))
        d.rectangle((0, 374, 1024, 384), fill=(34, 34, 40))
        S.paste(im, (0, kind * 384))
    a = np.asarray(S).astype('f4') / 255; flat_normal('ts_shopfront')
    save('ts_shopfront', a * (.94 + .08 * noise(1920, 1024, [(360, 1), (90, .5), (22, .3)], 711))[..., None])
# The tower sheet is four faces side by side, each forty metres tall, with lit windows over a stone base.
# The shopfront in front of that base is its own geometry and sheet, above. Nothing on them is a real building or a real brand.
if want('ts_tower'):
    S = Image.new('RGB', (2048, 2048)); d = ImageDraw.Draw(S); r = np.random.default_rng(601)
    faces = [((52, 62, 78), (150, 190, 220), 8), ((168, 158, 142), (54, 62, 76), 7), ((116, 78, 66), (48, 52, 66), 7), ((38, 42, 52), (170, 205, 230), 10)]
    for i, (wall_c, glass, cols) in enumerate(faces):
        x0 = i * 512; d.rectangle((x0, 0, x0 + 512, 2048), fill=wall_c)
        if i == 2:   # brick courses
            for y in range(0, 2048, 14): d.line((x0, y, x0 + 512, y), fill=tuple(int(v * .78) for v in wall_c), width=2)
        if i in (0, 3):   # curtain-wall fins
            for x in range(x0, x0 + 513, 512 // cols): d.rectangle((x - 5, 0, x + 5, 1790), fill=tuple(int(v * 1.5) for v in wall_c))
        for row in range(18):
            y = 36 + row * 97
            if i == 1: d.rectangle((x0, y + 78, x0 + 512, y + 90), fill=tuple(int(v * .82) for v in wall_c))   # stone spandrels
            for k in range(cols):
                x = x0 + 18 + k * (476 // cols); w = 476 // cols - 18
                lit = r.random() < .42; c = (255, 220, 160) if lit and r.random() < .6 else (205, 230, 245) if lit else glass
                k_ = r.uniform(.72, 1.05); c = tuple(int(v * k_) for v in c)
                d.rectangle((x - 4, y - 4, x + w + 4, y + 76), fill=tuple(int(v * .55) for v in wall_c)); d.rectangle((x, y, x + w, y + 72), fill=c)
                d.line((x + w / 2, y, x + w / 2, y + 72), fill=tuple(int(v * .6) for v in wall_c), width=4)
                if r.random() < .5: d.rectangle((x, y, x + w, y + int(r.uniform(12, 40))), fill=tuple(int(v * .72) for v in c))   # a blind, part way down
        # a stone base, mostly behind whichever shopfront stands in front of it
        d.rectangle((x0, 1790, x0 + 512, 2048), fill=(44, 44, 50)); d.rectangle((x0, 1790, x0 + 512, 1806), fill=(92, 90, 88))
        for x in range(x0 + 64, x0 + 512, 64): d.line((x, 1806, x, 2048), fill=(34, 34, 40), width=4)
        for y in (1886, 1966): d.line((x0, y, x0 + 512, y), fill=(34, 34, 40), width=4)
    a = np.asarray(S).astype('f4') / 255; flat_normal('ts_tower')
    save('ts_tower', a * (.88 + .16 * noise(2048, 2048, [(500, 1), (120, .5), (28, .3)], 603))[..., None])
if want('ts_plaza'):
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); q = S / 6
    tid = (np.floor(y / (q / 2)) * 12 + np.floor((x + (np.floor(y / (q / 2)) % 2) * q / 2) / q)).astype(int) % 144
    r = np.random.default_rng(607); t = r.normal(0, 1, 144); n1 = noise(S, S, [(300, 1), (80, .6), (20, .4)], 609)
    e = np.minimum(np.minimum(x % q, q - x % q), np.minimum(y % (q / 2), q / 2 - y % (q / 2))); g = np.clip((e - 1.5) / 1.5, 0, 1)
    c = rgb(.34, .30, .30)[None, None] * (1 + .10 * t[tid])[..., None] * (.82 + .26 * n1)[..., None]
    c = c * g[..., None] + rgb(.13, .12, .12) * (1 - g[..., None]); normal('ts_plaza', blur(g, 1.2) + n1 * .2, 1.0); save('ts_plaza', c)

# ---- where the streets go. A street that stops at a shopfront is a box, so each road carries on past
# the towers and loses itself: the same pavement and towers, most of the way to the color of the sky
# over the square, and a backdrop that is only that color with the next blocks and their lights in it.
HAZE = rgb(.34, .42, .58)
for name, from_, much in (('ts_far_tower', 'ts_tower', .58), ('ts_far_walk', 'sidewalk', .52), ('ts_far_road', 'road', .56), ('ts_far_plaza', 'ts_plaza', .54)):
    if want(name):
        a = np.asarray(Image.open(O + from_ + '.png').convert('RGB')).astype('f4') / 255
        flat_normal(name); save(name, a * (1 - much) + HAZE[None, None] * much)
if want('ts_haze'):
    W2, H2 = 1024, 512; y = np.linspace(0, 1, H2)[:, None, None]
    a = (rgb(.14, .20, .36) * (1 - y) + rgb(.46, .50, .62) * y).repeat(W2, 1).astype('f4')
    x = np.linspace(-1, 1, W2)[None, :, None]; a += rgb(.16, .09, .01)[None, None] * np.exp(-(x / .38) ** 2) * np.clip(y - .35, 0, 1)   # the square's own light, down the middle
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.default_rng(811)
    for layer, (base, tall, ink) in enumerate(((H2, 330, (58, 72, 104, 170)), (H2, 430, (38, 50, 80, 205)))):
        x = -20
        while x < W2:
            w = int(r.uniform(46, 118)); h = int(tall * r.uniform(.45, 1.)); d.rectangle((x, base - h, x + w, base), fill=ink)
            if r.random() < .4: d.rectangle((x + w * .3, base - h - 22, x + w * .7, base - h), fill=ink)
            for _ in range(int(w * h / 900)):
                wx, wy = x + r.uniform(6, w - 8), base - r.uniform(12, h - 8); warm = r.random() < .7
                d.rectangle((wx, wy, wx + 4, wy + 6), fill=(255, 220, 160, 210) if warm else (205, 228, 248, 190))
            x += w + int(r.uniform(4, 26))
    for _ in range(46):   # lamps and screens too far off to be anything but light
        wx = 512 + r.normal(0, 190); wy = H2 - abs(r.normal(0, 70)) - 8; rr = r.uniform(1.5, 4); c = [(255, 214, 150), (190, 225, 250), (250, 150, 170), (150, 235, 220)][int(r.integers(0, 4))]
        d.ellipse((wx - rr * 3, wy - rr * 3, wx + rr * 3, wy + rr * 3), fill=(*c, 42)); d.ellipse((wx - rr, wy - rr, wx + rr, wy + rr), fill=(*c, 225))
    flat_normal('ts_haze'); save('ts_haze', np.asarray(im.convert('RGB')).astype('f4') / 255)

# ---- art, all of it drawn here
def dots(d, box, c, step=26, r=5, phase=0):
    x0, y0, x1, y1 = box
    for y in np.arange(y0, y1, step):
        for x in np.arange(x0 + (phase if int((y - y0) / step) % 2 else 0), x1, step): d.ellipse((x - r, y - r, x + r, y + r), fill=c)
if want('ts_mural'):
    # A city that has not happened yet: enamel panels, ink outlines, pink dots for a sky, towers with too many
    # windows and a train on a loop over the river. Sixteen metres of it go over the main hall.
    W2, H2 = 3072, 224; im = Image.new('RGB', (W2, H2), (250, 226, 196)); d = ImageDraw.Draw(im, 'RGBA'); r = np.random.default_rng(12); ink = (24, 24, 42)
    d.rectangle((0, 0, W2, H2), fill=(252, 214, 190)); dots(d, (0, 4, W2, 132), (240, 120, 160), 24, 5, 12); dots(d, (0, 96, W2, H2), (64, 120, 190), 24, 4)
    for cx, cy, rr, c in ((360, 62, 48, (250, 190, 40)), (1620, 48, 38, (246, 140, 170)), (2720, 66, 54, (250, 200, 60))):
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c, outline=ink, width=5); d.ellipse((cx - rr * .62, cy - rr * .62, cx + rr * .62, cy + rr * .62), outline=ink, width=3)
    towers = []
    x = -30
    while x < W2 + 60:
        w = int(r.uniform(86, 190)); h = int(r.uniform(58, 158)); c = [(34, 96, 130), (22, 130, 128), (96, 54, 150), (240, 170, 50), (226, 92, 120), (44, 62, 140)][int(r.integers(0, 6))]; towers.append((x, w, h, c)); x += w + int(r.uniform(8, 46))
    for x, w, h, c in towers:
        shape = int((x // 97) % 4); top = H2 - 34 - h
        if shape == 0: d.rectangle((x, top, x + w, H2), fill=c, outline=ink, width=5); d.polygon([(x, top), (x + w / 2, top - 34), (x + w, top)], fill=c, outline=ink)
        elif shape == 1: d.rounded_rectangle((x, top, x + w, H2 + 20), w // 2, fill=c, outline=ink, width=5)
        elif shape == 2: d.polygon([(x + w * .12, H2), (x + w * .30, top + 18), (x + w * .70, top + 18), (x + w * .88, H2)], fill=c, outline=ink); d.ellipse((x + w * .20, top - 12, x + w * .80, top + 34), fill=(250, 220, 120), outline=ink, width=4)
        else: d.rectangle((x, top + 24, x + w, H2), fill=c, outline=ink, width=5); d.rectangle((x + w * .22, top, x + w * .78, top + 28), fill=c, outline=ink, width=5)
        d.line((x + w / 2, top - 34, x + w / 2, top - 58), fill=ink, width=4); d.ellipse((x + w / 2 - 6, top - 66, x + w / 2 + 6, top - 54), fill=(230, 50, 60), outline=ink, width=3)
        for wy in range(top + 16, H2 - 12, 21):
            for wx in range(x + 13, x + w - 16, 24):
                if r.random() < .78: d.rectangle((wx, wy, wx + 11, wy + 9), fill=(255, 226, 130) if r.random() < .62 else (170, 230, 240))
    # the loop line in front of the towers, with capsules on it and pylons down to the street
    pts = [(x, 150 + 34 * math.sin(x / 470) + 10 * math.sin(x / 131)) for x in range(-20, W2 + 30, 18)]
    for x, y in pts[::7]: d.line((x, y + 8, x - 12, H2), fill=ink, width=6); d.line((x, y + 8, x + 12, H2), fill=ink, width=6)
    d.line(pts, fill=ink, width=13, joint='curve'); d.line([(x, y - 6) for x, y in pts], fill=(240, 240, 246), width=4, joint='curve')
    for cx, c in ((420, (226, 54, 64)), (1180, (20, 150, 150)), (1900, (250, 180, 40)), (2580, (226, 54, 64))):
        y = 150 + 34 * math.sin(cx / 470) + 10 * math.sin(cx / 131)
        for k in range(3):
            a = cx + k * 132; d.rounded_rectangle((a, y - 52, a + 118, y - 8), 22, fill=c, outline=ink, width=5); d.rectangle((a + 10, y - 44, a + 108, y - 28), fill=(190, 236, 250), outline=ink, width=3)
            for wx in range(a + 28, a + 104, 20): d.line((wx, y - 44, wx, y - 28), fill=ink, width=3)
            d.ellipse((a + 18, y - 12, a + 36, y + 6), fill=ink); d.ellipse((a + 82, y - 12, a + 100, y + 6), fill=ink)
    for cx, cy in ((760, 54), (2050, 40), (2920, 44)):   # little airships
        d.ellipse((cx - 86, cy - 20, cx + 86, cy + 20), fill=(250, 246, 236), outline=ink, width=5); d.polygon([(cx + 70, cy - 6), (cx + 112, cy - 30), (cx + 112, cy + 22)], fill=(226, 92, 120), outline=ink); d.rectangle((cx - 28, cy + 18, cx + 30, cy + 34), fill=(34, 96, 130), outline=ink, width=4)
    d.rectangle((0, H2 - 18, W2, H2), fill=(24, 24, 42))
    for x in range(0, W2 + 1, 256): d.line((x, 0, x, H2), fill=(70, 66, 70), width=3)
    for x in range(10, W2, 256):
        for y in (10, H2 - 10): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(90, 90, 96))
    a = np.asarray(im.convert('RGB')).astype('f4') / 255; flat_normal('ts_mural'); save('ts_mural', a * (.94 + .06 * noise(H2, W2, [(200, 1), (44, .6)], 13))[..., None])
if want('ts_glass'):
    # Two and a half metres of the shuttle approach: pale green glass block with lit pictures set into it.
    W2, H2 = 1024, 880; im = Image.new('RGB', (W2, H2), (128, 150, 142)); d = ImageDraw.Draw(im); r = np.random.default_rng(21); q = W2 // 12
    for j in range(11):
        for i in range(12):
            c = np.array([168, 196, 186]) * r.normal(1, .055); d.rectangle((i * q + 3, j * 80 + 3, (i + 1) * q - 3, (j + 1) * 80 - 3), fill=tuple(int(v) for v in c)); d.line((i * q + 8, (j + 1) * 80 - 8, (i + 1) * q - 18, j * 80 + 8), fill=(206, 226, 216), width=5)
    for k, (cx, cy) in enumerate(((256, 300), (768, 560))):
        w, h = 330, 330; d.rectangle((cx - w / 2 - 14, cy - h / 2 - 14, cx + w / 2 + 14, cy + h / 2 + 14), fill=(44, 46, 50)); t = Image.new('RGB', (w, h), (250, 178, 54)); e = ImageDraw.Draw(t)
        e.rectangle((0, 0, w, h), fill=(246, 166, 44) if k == 0 else (232, 96, 54)); dots(e, (0, 0, w, h), (255, 206, 96), 22, 4, 11); e.ellipse((w * .58, h * .08, w * .90, h * .40), fill=(255, 230, 150), outline=(90, 30, 20), width=5)
        x = 8
        while x < w:
            ww = int(r.uniform(34, 74)); hh = int(r.uniform(90, 230)); c = [(70, 24, 54), (24, 52, 96), (128, 30, 44), (20, 84, 88)][int(r.integers(0, 4))]; e.rectangle((x, h - hh, x + ww, h), fill=c, outline=(60, 20, 18), width=4)
            for wy in range(h - hh + 14, h - 12, 24):
                for wx in range(x + 8, x + ww - 10, 18):
                    if r.random() < .7: e.rectangle((wx, wy, wx + 8, wy + 11), fill=(255, 226, 150))
            x += ww + 6
        e.arc((-40, h * .42, w + 40, h * 1.05), 180, 360, fill=(60, 20, 18), width=8)
        for a in range(0, 360, 30): e.line((w / 2, h * .74, w / 2 + 190 * math.cos(math.radians(a)), h * .74 + 104 * math.sin(math.radians(a))), fill=(255, 220, 140, ), width=3)
        im.paste(t, (int(cx - w / 2), int(cy - h / 2)))
    flat_normal('ts_glass'); save('ts_glass', np.asarray(im).astype('f4') / 255)
if want('ts_mosaic'):
    # Five furry figures in plain cream, drawn as hair-like glass strokes. No tile grid:
    # mosaic joints are millimetres wide and vanish at the distance a player stands.
    W2, H2 = 4096, 2475; im = Image.new('RGB', (W2, H2), (224, 220, 208)); d = ImageDraw.Draw(im)
    pals = ((210,60,50),(240,180,40),(20,120,110),(30,80,170),(130,50,160),(240,110,40),(20,150,80))
    r=np.random.default_rng(31)
    for k,(cx,cy) in enumerate(((460,1250),(1250,1040),(2050,1360),(2880,1020),(3720,1300))):
        for i in range(70000):
            a=r.uniform(0,6.283); q=math.sqrt(r.uniform(0,1))*(1+.18*math.sin(a*5+k*2)); x=cx+math.cos(a)*q*330; y=cy+math.sin(a)*q*820
            c=pals[(k+(i//14000))%len(pals)]; ln=r.uniform(14,24)
            d.line((x,y,x+math.cos(a)*ln,y+math.sin(a)*ln),fill=c,width=3)
    flat_normal('ts_mosaic'); save('ts_mosaic', np.asarray(im).astype('f4') / 255 * (.96 + .04 * noise(H2, W2, [(240, 1), (50, .6)], 33))[..., None])
if want('ts_42_mosaic_east', 'ts_42_mosaic_ne', 'ts_42_mosaic_north'):
    # The rebuilt room's art, all of it ours: musicians, a dancer, a courier, a dog and the rest,
    # each in a pale arch between flat city blocks, cut into uneven tesserae. No figure, pose or
    # ground is taken from the station's own mosaic. The panels run floor to ceiling, so the
    # people stand about two and a half metres high, the scale the walks meet them at.
    def shade(c,k):
        return tuple(max(0,min(255,int(v*k))) for v in c)
    def mix(a,b,k): return tuple(int(a[i]*(1-k)+b[i]*k) for i in range(3))

    class Fig:
        def __init__(self,w=0.92,h=1.94,s=700):
            self.w,self.h,self.s=w,h,s
            self.im=Image.new('RGBA',(round(w*s),round(h*s)),(0,0,0,0)); self.d=ImageDraw.Draw(self.im,'RGBA')
        def p(self,q): return (q[0]*self.s,(self.h-q[1])*self.s)
        def pts(self,qq): return [self.p(q) for q in qq]
        def smooth(self,qq,closed=True,n=8):
            q=list(qq)
            if closed: q=[q[-1]]+q+[q[0],q[1]]
            else: q=[q[0]]+q+[q[-1]]
            out=[]
            for i in range(len(q)-3):
                a,b,c,e=q[i:i+4]
                for j in range(n):
                    t=j/n
                    out.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(-a[k]+3*b[k]-3*c[k]+e[k])*t**3) for k in range(2)))
            if not closed: out.append(qq[-1])
            return out
        def poly(self,qq,c,smooth=True):
            self.d.polygon(self.pts(self.smooth(qq) if smooth else qq),fill=(*c,255))
        def line(self,qq,c,w=.012,alpha=255):
            self.d.line(self.pts(self.smooth(qq,False) if len(qq)>2 else qq),fill=(*c,alpha),width=max(1,round(w*self.s)),joint='curve')
        def limb(self,qq,w0,w1,c):
            # tapered segments with round joints; widths are diameters in metres
            ws=np.linspace(w0,w1,len(qq))
            for (a,b,wa,wb) in zip(qq,qq[1:],ws,ws[1:]):
                v=np.array(b)-np.array(a); v=v/max(np.linalg.norm(v),1e-9); n=np.array([-v[1],v[0]])
                self.poly([tuple(np.array(a)+n*wa/2),tuple(np.array(b)+n*wb/2),tuple(np.array(b)-n*wb/2),tuple(np.array(a)-n*wa/2)],c,False)
            for q,w in zip(qq,ws): self.disc(q,w/2,w/2,c)
        def disc(self,q,rx,ry,c,alpha=255):
            x,y=self.p(q); self.d.ellipse((x-rx*self.s,y-ry*self.s,x+rx*self.s,y+ry*self.s),fill=(*c,alpha))
        def rect(self,a,b,c,r=.01):
            x0,y0=self.p((a[0],b[1])); x1,y1=self.p((b[0],a[1])); self.d.rounded_rectangle((x0,y0,x1,y1),round(r*self.s),fill=(*c,255))
        def shoe(self,q,c=(42,34,30),way=1,heel=0):
            x,y=q
            self.poly([(x-.065*way,y+.012),(x-.062*way,y+.078),(x-.018*way,y+.090),(x+.035*way,y+.058),(x+.105*way,y+.038),(x+.122*way,y+.014),(x+.04*way,y+.004)],c)
            if heel: self.poly([(x-.075*way,y),(x-.045*way,y),(x-.04*way,y+.05),(x-.07*way,y+.05)],shade(c,.75),False)
        def shadow(self,cx,w=.34):
            self.disc((cx,.025),w,.035,(154,178,190))
            self.disc((cx+.05,.028),w*.72,.026,(178,198,205))
        def head(self,cx,top,skin,hair,style='short',way=1):
            # a profile, chin about .24 below the crown
            q=lambda x,y:(cx+way*x,top+y)
            self.poly([q(-.055,0),q(.035,-.012),q(.075,-.055),q(.082,-.105),q(.105,-.135),q(.080,-.152),q(.088,-.175),q(.070,-.190),q(.078,-.215),q(.035,-.245),q(-.015,-.252),q(-.045,-.225),q(-.052,-.175),q(-.075,-.120),q(-.078,-.055)],skin)
            self.disc(q(-.018,-.145),.018,.024,shade(skin,.92)) # ear
            self.disc(q(.052,-.118),.008,.006,(38,28,24))
            self.line([q(.035,-.098),q(.068,-.094)],shade(hair,.8),.008)
            self.line([q(.062,-.190),q(.080,-.188)],mix(skin,(130,55,45),.55),.007)
            if style=='short':
                self.poly([q(-.085,-.035),q(-.055,.008),q(.025,.014),q(.082,-.025),q(.088,-.070),q(.040,-.058),q(.018,-.085),q(-.010,-.065),q(-.038,-.105),q(-.052,-.165),q(-.082,-.150),q(-.090,-.090)],hair)
            elif style=='bob':
                self.poly([q(-.095,-.020),q(-.055,.018),q(.035,.018),q(.090,-.030),q(.092,-.085),q(.045,-.075),q(.020,-.105),q(-.005,-.080),q(-.020,-.210),q(-.035,-.300),q(-.105,-.285),q(-.112,-.150)],hair)
                self.line([q(-.075,-.040),q(-.085,-.170),q(-.080,-.270)],shade(hair,1.35),.012)
            elif style=='bun':
                self.disc(q(-.095,-.035),.052,.052,hair)
                self.poly([q(-.088,-.030),q(-.040,.014),q(.045,.010),q(.088,-.040),q(.085,-.082),q(.035,-.070),q(.005,-.095),q(-.025,-.075),q(-.045,-.160),q(-.080,-.145),q(-.092,-.085)],hair)
            elif style=='curls':
                for x,y,r in [(-.07,-.04,.055),(-.035,0,.06),(.015,.005,.058),(.06,-.025,.052),(-.085,-.10,.05),(-.05,-.07,.058),(0,-.055,.055),(.055,-.075,.045),(-.075,-.16,.042)]:
                    self.disc(q(x,y),r,r,hair)
            elif style=='long':
                self.poly([q(-.095,-.015),q(-.045,.018),q(.045,.012),q(.092,-.040),q(.088,-.085),q(.040,-.075),q(.010,-.105),q(-.010,-.080),q(-.018,-.240),q(-.005,-.430),q(-.070,-.470),q(-.125,-.400),q(-.112,-.180)],hair)
                for o in (-.085,-.055,-.028): self.line([q(o,-.05),q(o-.012,-.24),q(o+.008,-.42)],shade(hair,1.3),.009)
        def sleeve(self,qq,w0,w1,c):
            self.limb(qq,w0+.020,w1+.018,shade(c,.52)); self.limb(qq,w0,w1,c)
            self.line(qq,shade(c,1.16),.010,170)
        def hand(self,q,skin,way=1):
            self.disc(q,.032,.045,skin); self.line([(q[0]+way*.015,q[1]-.035),(q[0]+way*.025,q[1]-.075)],skin,.018)

    def base_figure(coat,pants,skin,hair,style='short',dress=False,accent=(240,180,40)):
        f=Fig(1.0,2.0); f.shadow(.5,.36); dark=shade(coat,.68)
        if dress:
            f.limb([(.45,.95),(.34,.55),(.21,.10)],.145,.092,shade(skin,.9)); f.shoe((.19,.015),(40,32,34),heel=1)
            f.limb([(.52,.95),(.65,.58),(.75,.14)],.15,.095,skin); f.shoe((.76,.05),(40,32,34),heel=1)
        else:
            f.limb([(.45,.98),(.34,.58),(.20,.10)],.19,.12,shade(pants,.8)); f.shoe((.18,.015),(38,32,30))
            f.limb([(.51,.98),(.63,.60),(.76,.14)],.195,.125,pants); f.shoe((.77,.055),(52,40,34))
        f.sleeve([(.42,1.43),(.29,1.15),(.23,.93)],.13,.084,dark); f.hand((.23,.89),skin)
        if dress:
            f.poly([(.36,1.51),(.48,1.58),(.60,1.50),(.62,1.20),(.56,1.04),(.74,.58),(.64,.50),(.46,.58),(.24,.50),(.24,.66),(.38,1.04),(.32,1.26)],coat)
            f.poly([(.36,1.51),(.47,1.58),(.47,.58),(.24,.50),(.24,.66),(.38,1.04),(.32,1.26)],dark)
            for x in (.34,.43,.55,.65): f.line([(x,1.02),(x-.03,.78),(x+.02,.56)],shade(coat,.72),.010)
        else:
            f.poly([(.34,1.51),(.47,1.58),(.60,1.50),(.64,1.24),(.59,1.00),(.66,.70),(.57,.63),(.45,.69),(.28,.62),(.26,.79),(.34,1.05),(.30,1.29)],coat)
            f.poly([(.34,1.51),(.46,1.58),(.46,.69),(.28,.62),(.26,.79),(.34,1.05),(.30,1.29)],dark)
            f.line([(.48,1.42),(.47,1.00),(.49,.70)],shade(coat,.55),.010)
        f.poly([(.42,1.57),(.53,1.58),(.59,1.50),(.50,1.43),(.40,1.49)],accent)
        f.head(.50,1.83,skin,hair,style)
        return f

    def sax():
        f=base_figure((0,105,120),(34,42,74),(128,82,58),(28,22,20),'short',accent=(244,190,50))
        f.sleeve([(.58,1.44),(.70,1.28),(.72,1.10)],.13,.084,shade((0,105,120),.92))
        # sax: neck, body, bell
        f.line([(.60,1.62),(.70,1.52),(.72,1.34)],(190,132,28),.025)
        f.limb([(.72,1.36),(.76,1.08),(.72,.86)],.075,.065,(226,164,38))
        f.disc((.79,.82),.105,.085,(242,188,58)); f.disc((.80,.82),.072,.056,(150,98,22))
        for y in (1.26,1.16,1.06,.96): f.disc((.755,y),.016,.016,(255,226,140))
        f.hand((.72,1.08),(128,82,58))
        return f.im
    def dancer():
        f=base_figure((198,30,58),None,(226,178,142),(52,32,24),'bun',True,(255,210,80))
        f.sleeve([(.58,1.44),(.74,1.58),(.84,1.78)],.115,.075,shade((198,30,58),.94)); f.hand((.86,1.82),(226,178,142))
        # long gold scarf streaming behind
        f.poly([(.46,1.54),(.28,1.50),(.08,1.62),(.02,1.54),(.16,1.40),(.34,1.42),(.46,1.46)],(244,178,32))
        f.poly([(.46,1.46),(.24,1.36),(.06,1.28),(.20,1.20),(.40,1.30)],(220,140,24))
        return f.im
    def photographer():
        f=base_figure((224,154,28),(52,58,66),(104,66,48),(24,20,18),'curls',accent=(0,120,130))
        f.sleeve([(.58,1.44),(.70,1.34),(.74,1.48)],.13,.084,shade((224,154,28),.94))
        f.rect((.68,1.46),(.86,1.62),(34,36,44),.012); f.disc((.80,1.54),.055,.055,(20,24,34)); f.disc((.80,1.54),.034,.034,(70,170,210)); f.disc((.815,1.565),.010,.010,(230,250,255))
        f.rect((.72,1.62),(.80,1.67),(50,54,66),.006)
        f.line([(.50,1.52),(.68,1.58)],(60,44,30),.012)
        return f.im.transpose(Image.FLIP_LEFT_RIGHT)
    def courier():
        f=base_figure((38,150,82),(30,42,62),(188,130,96),(64,40,26),'short',accent=(240,100,34))
        # big square backpack
        f.poly([(.16,1.48),(.36,1.52),(.38,1.02),(.30,.94),(.15,1.00)],(240,100,34))
        f.poly([(.16,1.48),(.26,1.50),(.26,.97),(.15,1.00)],(198,76,26))
        f.rect((.19,1.18),(.34,1.34),(250,220,170),.008)
        f.sleeve([(.58,1.44),(.69,1.17),(.67,.95)],.13,.084,shade((38,150,82),.94)); f.hand((.67,.91),(188,130,96))
        f.poly([(.38,1.78),(.44,1.87),(.56,1.88),(.66,1.80),(.72,1.77),(.58,1.74),(.43,1.74)],(24,70,130)) # cap
        return f.im
    def singer():
        f=base_figure((104,44,150),None,(120,78,56),(28,20,18),'long',True,(70,210,200))
        f.sleeve([(.58,1.44),(.72,1.32),(.78,1.46)],.115,.075,shade((104,44,150),.96)); f.hand((.79,1.49),(120,78,56))
        f.line([(.79,1.48),(.84,1.62)],(40,40,48),.014); f.disc((.855,1.665),.045,.045,(54,58,70)); f.disc((.845,1.68),.018,.018,(170,180,195))
        for x,y in [(.36,.72),(.48,.62),(.60,.74),(.42,.92),(.56,.96)]: f.disc((x,y),.018,.018,(250,220,130))
        return f.im.transpose(Image.FLIP_LEFT_RIGHT)
    def vendor():
        f=base_figure((24,74,150),(64,52,86),(214,164,126),(92,58,34),'bob',accent=(230,60,50))
        f.sleeve([(.58,1.44),(.70,1.18),(.78,1.02)],.13,.084,shade((24,74,150),.94)); f.hand((.79,1.00),(214,164,126))
        # tray of flowers
        f.poly([(.62,1.02),(.96,1.02),(.92,.94),(.66,.94)],(90,64,42),False)
        for x,c in [(.68,(230,60,70)),(.76,(250,190,40)),(.84,(240,110,160)),(.91,(120,200,110)),(.72,(250,240,220)),(.82,(230,80,40))]:
            f.line([(x,1.00),(x,1.12)],(34,120,70),.010); f.disc((x,1.17),.045,.045,c); f.disc((x,1.17),.016,.016,(255,230,150))
        return f.im
    def skater():
        f=base_figure((230,92,30),(24,54,110),(151,98,70),(35,25,22),'curls',accent=(250,220,80))
        f.sleeve([(.58,1.44),(.74,1.30),(.84,1.36)],.125,.08,shade((230,92,30),.96)); f.hand((.86,1.37),(151,98,70))
        # skateboard under the front foot, helmet
        f.poly([(.58,.10),(.94,.16),(.97,.12),(.92,.07),(.62,.04),(.56,.07)],(0,140,150))
        for x in (.66,.88): f.disc((x,.035),.028,.028,(240,240,235))
        f.poly([(.39,1.74),(.42,1.86),(.52,1.91),(.62,1.84),(.64,1.74),(.52,1.71)],(240,190,36))
        f.line([(.40,1.745),(.63,1.745)],(180,130,20),.018)
        return f.im
    def cellist():
        f=Fig(1.05,2.0); f.shadow(.52,.40); coat=(150,36,44); skin=(226,178,142)
        f.limb([(.42,.98),(.31,.58),(.18,.10)],.19,.12,(42,40,58)); f.shoe((.16,.015),(38,32,30))
        f.limb([(.48,.98),(.59,.60),(.70,.14)],.195,.125,(55,52,74)); f.shoe((.71,.055),(52,40,34))
        f.poly([(.31,1.51),(.44,1.58),(.57,1.50),(.61,1.24),(.56,1.00),(.62,.70),(.53,.63),(.42,.69),(.25,.62),(.23,.79),(.31,1.05),(.27,1.29)],coat)
        f.poly([(.31,1.51),(.43,1.58),(.43,.69),(.25,.62),(.23,.79),(.31,1.05),(.27,1.29)],shade(coat,.7))
        f.head(.47,1.83,skin,(64,40,26),'long')
        # cello case upright beside her
        f.poly([(.72,1.62),(.82,1.66),(.88,1.30),(.84,1.08),(.92,.78),(.88,.34),(.76,.22),(.64,.36),(.66,.80),(.60,1.08),(.66,1.32)],(34,54,96))
        f.poly([(.72,1.62),(.77,1.65),(.77,.24),(.64,.36),(.66,.80),(.60,1.08),(.66,1.32)],(24,40,74))
        f.line([(.77,1.62),(.77,.26)],(210,180,100),.008)
        f.sleeve([(.55,1.44),(.68,1.30),(.74,1.18)],.125,.08,shade(coat,.96)); f.hand((.75,1.16),skin)
        return f.im.transpose(Image.FLIP_LEFT_RIGHT)

    def trumpet():
        f=base_figure((178,36,48),(36,44,70),(226,178,142),(52,36,28),'short',accent=(250,220,120))
        f.sleeve([(.58,1.44),(.72,1.42),(.80,1.54)],.125,.08,shade((178,36,48),.96)); f.hand((.81,1.56),(226,178,142))
        f.line([(.60,1.63),(.94,1.66)],(226,164,38),.022); f.line([(.66,1.58),(.88,1.60)],(198,140,30),.016)
        f.poly([(.88,1.60),(.99,1.52),(.99,1.80),(.88,1.72)],(242,188,58),False); f.disc((.99,1.66),.018,.14,(150,98,22))
        for x in (.74,.79,.84): f.rect((x,1.58),(x+.025,1.72),(250,220,140),.004)
        return f.im
    def dog_walker():
        f=base_figure((36,120,92),(92,64,44),(188,130,96),(35,25,22),'curls',accent=(240,190,50))
        f.sleeve([(.58,1.44),(.70,1.18),(.76,1.02)],.125,.08,shade((36,120,92),.96)); f.hand((.77,1.00),(188,130,96))
        f.line([(.77,1.00),(.86,.72),(.88,.52)],(190,40,44),.010)
        # a small rust dog, tail up
        f.poly([(.68,.38),(.78,.46),(.92,.45),(.97,.36),(.92,.28),(.74,.27),(.66,.31)],(176,96,48))
        f.disc((.95,.46),.075,.07,(190,106,54)); f.poly([(.98,.44),(1.06,.40),(.99,.36)],(176,96,48))
        f.poly([(.90,.52),(.94,.62),(.98,.50)],(130,70,36)); f.disc((.97,.47),.010,.010,(30,24,20))
        f.line([(.68,.42),(.60,.56),(.62,.66)],(176,96,48),.030)
        for x in (.72,.79,.88,.94): f.limb([(x,.30),(x+.02,.15),(x,.03)],.045,.035,(150,82,42))
        f.rect((.87,.43),(.93,.49),(190,40,44),.005)
        return f.im
    def reader():
        f=base_figure((64,58,140),(44,48,58),(214,164,126),(92,58,34),'bob',accent=(230,120,50))
        f.sleeve([(.58,1.44),(.70,1.30),(.74,1.18)],.125,.08,shade((64,58,140),.96))
        f.poly([(.66,1.34),(.80,1.40),(.80,1.12),(.66,1.06)],(246,240,220),False)
        f.poly([(.80,1.40),(.94,1.34),(.94,1.06),(.80,1.12)],(232,226,204),False)
        f.line([(.80,1.40),(.80,1.12)],(120,90,70),.010)
        for y in (1.30,1.24,1.18):
            f.line([(.69,y),(.77,y+.015)],(90,96,110),.007); f.line([(.83,y+.015),(.91,y)],(90,96,110),.007)
        f.hand((.74,1.12),(214,164,126))
        return f.im.transpose(Image.FLIP_LEFT_RIGHT)
    def umbrella():
        f=base_figure((240,170,30),None,(128,82,58),(28,22,20),'long',True,(0,120,140))
        f.sleeve([(.58,1.44),(.70,1.32),(.72,1.48)],.115,.075,shade((240,170,30),.96)); f.hand((.72,1.50),(128,82,58))
        f.line([(.72,1.48),(.66,1.92)],(54,58,66),.012)
        f.poly([(.18,1.78),(.30,1.92),(.50,1.99),(.72,1.97),(.90,1.86),(.98,1.74),(.84,1.79),(.70,1.74),(.54,1.80),(.38,1.75),(.26,1.81)],(0,120,140))
        for x in (.30,.46,.62,.78): f.line([(.66,1.96),(x,1.80)],(0,88,104),.009)
        return f.im

    FIGS42=[sax,dancer,photographer,courier,singer,vendor,skater,cellist,trumpet,dog_walker,reader,umbrella]

    def panel_art(figs,seed=4,W=3072,H=768):
        r=np.random.default_rng(seed); im=Image.new('RGB',(W,H),(212,202,180)); d=ImageDraw.Draw(im,'RGBA')
        # city blocks in flat mosaic colour, windows as gold tesserae
        cols=[(82,96,116),(70,116,112),(128,92,104),(178,138,92),(92,110,140),(76,112,104),(156,104,92)]
        x=-40
        while x<W+60:
            w=int(r.uniform(150,300)); h=int(r.uniform(220,430)); c=cols[int(r.integers(0,len(cols)))]
            d.rectangle((x,H-54-h,x+w,H-54),fill=c)
            if r.random()<.6: d.polygon([(x,H-54-h),(x+w/2,H-110-h),(x+w,H-54-h)],fill=shade(c,.82))
            for wy in range(H-54-h+22,H-80,34):
                for wx in range(x+18,x+w-18,30):
                    if r.random()<.72: d.rectangle((wx,wy,wx+10,wy+13),fill=(250,214,130) if r.random()<.65 else (170,220,225))
            x+=w+int(r.uniform(18,70))
        # pale arches behind the people, so each figure has its own place
        n=len(figs)
        for i in range(n):
            cx=(i+.5)*W/n; w=W/n*.78
            for k,c in ((0,(236,228,204)),(18,(202,216,212))):
                d.rectangle((cx-w/2+k,54+w/2,cx+w/2-k,H-46),fill=c)
                d.pieslice((cx-w/2+k,54+k,cx+w/2-k,54+w-k),180,360,fill=c)
        d.rectangle((0,H-54,W,H),fill=(36,40,48))
        for x in range(0,W,128): d.line((x,H-54,x,H),fill=(70,76,86),width=3)
        # figures, about 2.35 m on a 2.75 m panel
        for i,fn in enumerate(figs):
            fig=fn(); h=int(H*.90); w=int(fig.width*h/fig.height); fig=fig.resize((w,h),Image.LANCZOS)
            im.paste(fig,(int((i+.5)*W/n-w/2),H-42-h),fig)
        # cut the whole panel into uneven tesserae
        a=np.asarray(im).astype('f4'); out=Image.new('RGB',(W,H),(150,144,132)); d=ImageDraw.Draw(out); y=0
        while y<H:
            hh=int(r.integers(4,7)); x=-int(r.integers(0,4))
            while x<W:
                w=int(r.integers(4,9)); x0,x1,y0,y1=max(0,x),min(W,x+w),y,min(H,y+hh)
                if x1>x0 and y1>y0:
                    c=np.median(a[y0:y1,x0:x1].reshape(-1,3),axis=0)*r.normal(1,.06,3)
                    d.rectangle((x+.4,y+.4,x+w-.4,y+hh-.4),fill=tuple(int(v) for v in np.clip(c,0,255)))
                x+=w
            y+=hh
        return out
    for name, figs, seed in (('ts_42_mosaic_east', [sax, dancer, photographer, courier, singer, vendor, skater, trumpet, reader, dog_walker], 4),
            ('ts_42_mosaic_ne', [cellist, trumpet, dog_walker, reader, umbrella, photographer, courier, singer, dancer, vendor], 9),
            ('ts_42_mosaic_north', [vendor, umbrella, cellist, dancer, reader, singer, trumpet, dog_walker, sax, courier], 14)):
        if want(name): flat_normal(name); save(name, np.asarray(panel_art(figs, seed)).astype('f4') / 255)
if want('ts_poem'):
    # Eight small signs for the beams of the long passage. Ours, and nobody in them is having a good morning.
    lines = ('The doors were open.', 'I ran the long way.', 'Everybody knew the turn.', 'My coffee stayed warm.', 'The ramp took my breath.', 'A train sighed below.', 'I made the last car.', 'Morning, again.')
    S = Image.new('RGB', (1024, 1024), (20, 20, 22)); d = ImageDraw.Draw(S)
    for i, t in enumerate(lines):
        y = 128 * i; d.rectangle((0, y, 1024, y + 128), fill=(236, 234, 226)); d.rectangle((0, y, 1024, y + 7), fill=(24, 24, 26)); d.rectangle((0, y + 121, 1024, y + 128), fill=(24, 24, 26)); s = 78
        while font(s, 0).getlength(t.upper()) > 920: s -= 2
        d.text((512, y + 66), t.upper(), font=font(s, 0), fill=(26, 26, 30), anchor='mm')
    flat_normal('ts_poem'); save('ts_poem', np.asarray(S).astype('f4') / 255)

# ---- signs. The service colors come from the plan, so a sign can never disagree with a train.
PLAN = [l.split() for l in open(WHERE + '/times_sq.plan')]; SERVICE = [dict(zip(('train', 'letter', 'color', 'ring', 'ink', 'toward', 'bound', 'row', 'cars'), l[1:])) for l in PLAN if l and l[0] == 'service']
FACE = {s['letter']: (s['color'], s['ink']) for s in SERVICE}; import sign_faces
FACE = {**sign_faces.ROUTES, **FACE}   # the plan wins where this station runs the route
def bullet(d, x, y, r, letter, diamond=False):
    c, ink = FACE[letter]; d.polygon([(x, y - r * 1.2), (x + r * 1.2, y), (x, y + r * 1.2), (x - r * 1.2, y)], fill=c) if diamond else d.ellipse((x - r, y - r, x + r, y + r), fill=c); d.text((x, y + r * .02), letter, font=font(r * 1.42), fill=ink, anchor='mm')
def arrow(d, x, y, r, way):
    a = {'up': 0, 'right': 90, 'down': 180, 'left': 270, 'up right': 45, 'up left': -45, 'down right': 135, 'down left': 225}[way] * math.pi / 180; c, s = math.cos(a), math.sin(a); t = lambda px, py: (x + (px * c - py * s) * r, y + (px * s + py * c) * r); d.line([t(0, 1), t(0, -.8)], fill='white', width=int(r * .26)); d.line([t(-.72, -.18), t(0, -.92), t(.72, -.18)], fill='white', width=int(r * .26), joint='curve')
def long_board(w, items):
    """Drawn at its real shape and squeezed into its place on the sheet, so a long sign never comes out stretched."""
    H2 = 192; W2 = round(w / .45 * H2); im = Image.new('RGB', (W2, H2), (15, 15, 16)); d = ImageDraw.Draw(im); y = 100; d.rectangle((0, 12, W2, 15), fill=(232, 232, 228)); SP = 22
    WAY = {'^': 'up', 'v': 'down', '<': 'left', '>': 'right', '<^': 'up left', '^>': 'up right', 'v<': 'down left', 'v>': 'down right'}
    def size(t, k):
        if t == '|': return 0
        if t in WAY: return 96 * k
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
        elif t == 'Exit': d.rectangle((x, y - 62 * k, x + s, y + 62 * k), fill=(184, 28, 24)); d.text((c, y), 'Exit', font=font(84 * k), fill='white', anchor='mm')
        elif t.startswith('(('):
            L = t[2:-2]; n = math.ceil(len(L) / 2); [bullet(d, x + (i % n + .5) * 76 * k, y + (-38 if i < n else 38) * k, 34 * k, l) for i, l in enumerate(L)]
        elif t.startswith('('): [bullet(d, x + (i + .5) * 94 * k, y, 42 * k, l) for i, l in enumerate(t[1:-1])]
        elif t != '|': n = t.split('\n'); f = {1: 84, 2: 64}.get(len(n), 48) * k; [d.text((x, y - 2 + (i - (len(n) - 1) / 2) * f * 1.08), l, font=font(f), fill=(242, 242, 238), anchor='lm') for i, l in enumerate(n)]
        x += s + SP * k + (spare / push if t == '|' and push and spare > 0 else 0)
    return im.resize((1024, 192), Image.LANCZOS)
if want('ts_signs'):
    # Thirty-two rows of two, which is half the sheet Union Sq needs; times_sq.py doubles the kit's v to match.
    B = json.load(open(WHERE + '/times_sq_boards.json')); S = Image.new('RGB', (2048, 6144), (15, 15, 16)); assert len(B) <= 64, len(B)
    for i, b in enumerate(B): S.paste(long_board(b[1], b[2]), (1024 * (i % 2), 192 * (i // 2)))
    a = np.asarray(S).astype('f4') / 255; q = noise(6144, 2048, [(300, 1), (60, .6)], 5); flat_normal('ts_signs'); save('ts_signs', a * (.88 + .12 * q[..., None]) + .012 * q[..., None])
if want('ts_tablets'):
    S = Image.new('RGB', (1536, 1840))
    for i in range(4):
        if i == 0:
            T = Image.new('RGB', (1536, 460), (17, 17, 18)); d = ImageDraw.Draw(T); d.rectangle((0, 26, 1536, 34), fill=(214, 214, 208)); s = 190; w = 'Times Sq-42 St'; s = min(s, s * 1420 / font(s).getlength(w)); d.text((768, 262), w, font=font(s), fill=(238, 238, 232), anchor='mm')
        else:
            w, back = (('TIMES SQUARE', SLATE), ('DOWNTOWN TRAINS', DEEPTEAL), ('UPTOWN TRAINS', DEEPTEAL))[i - 1]
            T = Image.new('RGB', (1536, 460), I8(SLATE)); d = ImageDraw.Draw(T); d.rectangle((22, 22, 1514, 438), fill=I8(GOLD)); d.rectangle((42, 42, 1494, 418), fill=I8(back)); d.rectangle((68, 68, 1468, 392), outline=I8(CREAM), width=8); s = 270
            while ImageFont.truetype(TIMES, s).getlength(w) > 1300: s -= 6
            d.text((768, 234), w, font=ImageFont.truetype(TIMES, s), fill=I8(CREAM), anchor='mm')
            T = T.resize((140, 42), Image.BOX).resize((1540, 462), Image.NEAREST).crop((0, 0, 1536, 460)); d = ImageDraw.Draw(T)
            for x in range(0, 1536, 11): d.line((x, 0, x, 460), fill=(92, 88, 78))
            for y in range(0, 460, 11): d.line((0, y, 1536, y), fill=(92, 88, 78))
        S.paste(T, (0, 460 * i))
    flat_normal('ts_tablets'); save('ts_tablets', np.asarray(S).astype('f4') / 255)
if want('ts_plates'):
    P = Image.new('RGB', (512, 2048))
    for i, (a, b) in enumerate((('Times', 'Square'), ('42', 'Street'), ('Times', 'Square'), ('42', 'Street'))):
        T = Image.new('RGB', (600, 840), (17, 17, 18)); d = ImageDraw.Draw(T); d.rectangle((0, 40, 600, 52), fill=(214, 214, 208)); d.text((42, 296), a, font=font(172), fill=(236, 236, 230), anchor='ls'); d.text((42, 474), b, font=font(158 if b == 'Square' else 172), fill=(236, 236, 230), anchor='ls'); [d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(70, 70, 70)) for x in (28, 572) for y in (84, 812)]; P.paste(T.resize((512, 512), Image.LANCZOS), (0, 512 * i))
    flat_normal('ts_plates'); save('ts_plates', np.asarray(P).astype('f4') / 255)
if want('ts_notice'):
    S = Image.new('RGB', (1024, 384), (228, 226, 218)); d = ImageDraw.Draw(S); r = np.random.default_rng(501)
    for i, (head, who, col, body) in enumerate((('Planned Service Changes', ('7',), (16, 16, 17), 'No 7 trains between Queensboro Plaza and Hudson Yards'), ('Weekend Changes', ('N', 'Q'), (16, 16, 17), 'Trains run on the R line in Manhattan'), ('Elevator out of service', (), (20, 56, 130), 'Use a staffed entrance'), ('Late Nights', ('1',), (16, 16, 17), 'Trains make local stops'))):
        x = i * 256; d.rectangle((x + 8, 8, x + 248, 376), fill=(243, 242, 236)); d.rectangle((x + 8, 8, x + 248, 74), fill=col); words = head.split(' '); half = (len(words) + 1) // 2; [d.text((x + 20, 28 + 26 * k), ' '.join(t), font=font(23), fill='white', anchor='lm') for k, t in enumerate((words[:half], words[half:]))]; y = 104
        for k, l in enumerate(who): bullet(d, x + 41 + k * 52, y + 1, 21, l)
        y = 146 if who else 100; line = ''
        for w in body.split(' ') + ['']:
            if w and font(22).getlength(line + w) < 214: line += w + ' '
            else: d.text((x + 20, y), line, font=font(22), fill=(24, 24, 26), anchor='lm'); y += 27; line = w + ' '
        for k in range(int((352 - y) // 11)): d.rectangle((x + 20, y + 4 + k * 11, x + 20 + int(r.uniform(120, 212)), y + 8 + k * 11), fill=(120, 120, 120))
        for a, b in ((14, 6), (222, 6), (14, 362), (222, 362)): d.rectangle((x + a, b, x + a + 24, b + 14), fill=(206, 200, 176))
    flat_normal('ts_notice'); save('ts_notice', np.asarray(S).astype('f4') / 255 * (.93 + .07 * noise(384, 1024, [(120, 1), (30, .6)], 502))[..., None])

# ---- what the trains say, eighteen rows so the engine's 18-row split still works when the game points at this sheet
from cars import SIGNS, SIGN_W, SIGN_H
NYC = json.load(open(HERE + '/../map/nyc/subway.json')); STOP = {p['stop_id']: p['name'] for st in NYC['stations'] for p in st['parts']}
def led(d, box, text, color, letter=None, pitch=4.6, blank=False):  # blank keeps the letter's room without drawing it, for a diamond
    x0, y0, w, h = box; d.rectangle((x0, y0, x0 + w, y0 + h), fill=(9, 9, 8)); W2, H2 = int(w / pitch) - 2, int(h / pitch) - 2; m = Image.new('1', (W2, H2), 0); q = ImageDraw.Draw(m); q.fontmode = '1'; at = 1
    if letter: f = ImageFont.truetype(HV, int(H2 * 1.02), index=1); blank or q.text((1, H2 / 2), letter, font=f, fill=1, anchor='lm'); at = int(f.getlength(letter)) + 5
    s = int(H2 * (.64 if letter else .98)); face = lambda s: ImageFont.truetype(HV, s, index=4)
    while face(s).getlength(text) > W2 - at - 1 and s > 8: s -= 1
    q.text((at + (W2 - at - face(s).getlength(text)) / 2, H2 / 2), text, font=face(s), fill=1, anchor='lm'); r = pitch * .43
    for yy, xx in np.argwhere(np.asarray(m)): cx, cy = x0 + (xx + 1.5) * pitch, y0 + (yy + 1.5) * pitch; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
def stops(s):
    end = s['toward'].replace('_', ' ').split('-')[0]; want_id = {'S': 'GS'}.get(s['letter'], s['letter'])
    for v in NYC['services']:
        if v['id'].strip('<>') != want_id: continue
        for way in v['directions']:
            L = [STOP.get(x, '') for x in way['stops']]
            if 'Times Sq-42 St' not in L: continue
            ahead = L[L.index('Times Sq-42 St') + 1:]
            if any(n.startswith(end) or end.startswith(n.split('-')[0]) for n in ahead): return ahead
    return []
if want('ts_car_sign'):
    S = Image.new('RGB', (768, SIGN_H * 3 // 4 * 18), (112, 110, 105)); wall_map = Image.open(HERE + '/../map/nyc/wall.png').convert('RGB')
    for s in SERVICE:
        if int(s['row']) and any(q['row'] == s['row'] and q is not s for q in SERVICE[:SERVICE.index(s)]): continue
        A = Image.new('RGB', (SIGN_W, SIGN_H), (150, 146, 138)); d = ImageDraw.Draw(A); to = s['toward'].replace('_', ' '); kind = s['cars']; rnd = np.random.default_rng(int(s['row']) + 50); L = s['letter']
        number = str(rnd.integers(7211, 7937)) if L == '7' else str({'r160': rnd.integers(8400, 9900), 'r68': rnd.integers(5001, 5200), 'r142': rnd.integers(6301, 7180), 'r62': rnd.integers(1301, 2466), 'r62s': rnd.integers(1301, 2466), 'r46': rnd.integers(5482, 6208)}[kind]); x, y, w, h = SIGNS['side']
        if kind in ('r68', 'r62', 'r62s'):
            d.rectangle((x, y, x + w, y + h), fill=(16, 16, 17)); f = 74
            while font(f).getlength(to) > w - 190: f -= 2
            d.text((x + (w - 160) / 2, y + h / 2), to, font=font(f), fill=(236, 235, 228), anchor='mm'); d.line((x + w - 164, y + 8, x + w - 164, y + h - 8), fill=(120, 118, 112), width=8); bullet(d, x + w - 80, y + h / 2, 60, L)
        else: led(d, SIGNS['side'], to.upper(), (240, 210, 40) if kind == 'r46' else (255, 178, 30) if kind == 'r160' else (214, 236, 40), L, blank=s['ring'] == 'diamond')
        if s['ring'] == 'diamond':  # a purple diamond where the circle would be
            x, y, w, h = SIGNS['side']; d.polygon([(x + 62, y + 8), (x + 124, y + h / 2), (x + 62, y + h - 8), (x + 4, y + h / 2)], fill=(150, 40, 145)); d.text((x + 64, y + h / 2), '7', font=font(92), fill='white', anchor='mm')
        x, y, w, h = SIGNS['num']; d.rectangle((x, y, x + w, y + h), fill=(14, 14, 15)); d.text((x + w / 2, y + h / 2 + 4), number, font=font(148), fill=(240, 240, 234), anchor='mm')
        for n, t in (('hold', 'Do not hold doors'), ('lean', 'Do not lean on door')): x, y, w, h = SIGNS[n]; d.rectangle((x, y, x + w, y + h), fill=(16, 16, 17)); d.rectangle((x + 6, y + 8, x + 38, y + h - 8), fill=(176, 26, 22)); d.text((x + 48, y + h / 2), t, font=font(27 if n == 'hold' else 26), fill=(238, 238, 232), anchor='lm')
        x, y, w, h = SIGNS['flag']; [d.rectangle((x, y + h * i / 13, x + w, y + h * (i + 1) / 13), fill=(178, 28, 44) if i % 2 == 0 else (240, 240, 236)) for i in range(13)]; d.rectangle((x, y, x + w * .42, y + h * 7 / 13), fill=(38, 48, 104))
        x, y, w, h = SIGNS['ring']; d.rectangle((x, y, x + w, y + h), fill=(12, 12, 13))
        if kind in ('r68', 'r62', 'r62s', 'r46'):
            bullet(d, x + w / 2, y + h / 2, w * .46, L)
            if kind == 'r62': A.paste(Image.blend(A.crop((x, y, x + w, y + h)), Image.new('RGB', (w, h), (120, 10, 8)), .18) if L in '13' else A.crop((x, y, x + w, y + h)), (x, y))  # the real bullet is a deep red, not pink in the light
        else:
            c, r = (x + w / 2, y + h / 2), w * .43; m = Image.new('1', (26, 26), 0); q = ImageDraw.Draw(m); q.fontmode = '1'; q.text((13, 13), L, font=ImageFont.truetype(HV, 22, index=1), fill=1, anchor='mm')
            for a, b in ([(c[0] + r * math.cos(a) / max(abs(math.cos(a)) + abs(math.sin(a)), .001), c[1] + r * math.sin(a) / max(abs(math.cos(a)) + abs(math.sin(a)), .001)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]] if s['ring'] == 'diamond' else [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]]) + [(c[0] + (xx - 12.5) * 4.6, c[1] + (yy - 12.5) * 4.6) for yy, xx in np.argwhere(np.asarray(m))]: d.ellipse((a - 3.4, b - 3.4, a + 3.4, b + 3.4), fill=(196, 60, 190) if L == '7' else (255, 40, 60))
        x, y, w, h = SIGNS['disc']; d.ellipse((x + 2, y + 2, x + w - 2, y + h - 2), fill=(214, 212, 204)); d.ellipse((x + 62, y + 24, x + 138, y + 100), fill=(34, 62, 128)); d.text((x + 100, y + 62), 'NYC', font=font(34), fill=(240, 240, 236), anchor='mm'); [d.text((x + 100, y + 122 + 30 * i), t, font=font(27), fill=(34, 62, 128), anchor='mm') for i, t in enumerate(('New York City', 'Subway'))]
        x, y, w, h = SIGNS['map']; d.rectangle((x, y, x + w, y + h), fill=(238, 236, 228)); A.paste(wall_map.crop((200, 500, 1700, 500 + int(1500 * (h - 14) / (w - 14)))).resize((w - 14, h - 14), Image.LANCZOS), (x + 7, y + 7))
        x, y, w, h = SIGNS['rules']; d.rectangle((x, y, x + w, y + h), fill=(240, 238, 230)); d.rectangle((x, y, x + w, y + 40), fill=(28, 28, 32)); d.text((x + 16, y + 6), 'Riding with us', font=font(27), fill='white'); [d.text((x + 18, y + 48 + i * 29), t, font=font(23, 0), fill=(34, 34, 38)) for i, t in enumerate(('Offer your seat', 'Keep bags off seats', 'No smoking', 'Hold the rail'))]
        x, y, w, h = SIGNS['call']; d.rectangle((x, y, x + w, y + h), fill=(176, 26, 22)); d.text((x + w / 2, y + h / 2), 'HELP', font=font(26), fill='white', anchor='mm')
        x, y, w, h = SIGNS['strip']; d.rectangle((x, y, x + w, y + h), fill=(9, 9, 10)); bullet(d, x + 40, y + h / 2, 28, L, s['ring'] == 'diamond'); nxt = stops(s)[:4] or [to]; a, b = x + 150, x + w - 90; gap = (b - a) / max(1, len(nxt)); d.line((a, y + 24, b, y + 24), fill=FACE[L][0], width=7)
        for i, t in enumerate(['Times Sq-42 St', *nxt]):
            cx = a + gap * i; r = 11 if i == 0 else 7; d.ellipse((cx - r, y + 24 - r, cx + r, y + 24 + r), fill=(255, 196, 40) if i == 0 else (236, 236, 230)); f = 22
            while font(f).getlength(t) > min(gap * .8, 2 * (x + w - 6 - cx)) and f > 11: f -= 1
            d.text((cx, y + 56), t, font=font(f), fill=(255, 196, 40) if i == 0 else (222, 222, 216), anchor='mm')
        led(d, SIGNS['hang'], f"{'<7>' if s['ring'] == 'diamond' else L}  TO {to.upper()}", (214, 80, 205) if L == '7' else (255, 52, 40), None, 3.0)
        x, y, w, h = SIGNS['stripe']; d.rectangle((x, y, x + w, y + h), fill=(150, 146, 138))
        for xx in range(0, w, 6):
            for yy in range(0, h, 6): r = 4.4 * (1 - xx / w) ** .7; d.ellipse((x + xx + 3 - r, y + yy + 3 - r, x + xx + 3 + r, y + yy + 3 + r), fill=(128, 34, 122) if L == '7' else (108, 30, 34))
        S.paste(A.resize((768, SIGN_H * 3 // 4), Image.LANCZOS), (0, SIGN_H * 3 // 4 * int(s['row'])))
    flat_normal('ts_car_sign'); save('ts_car_sign', np.asarray(S).astype('f4') / 255)
print('ok')

if want('ts_sign_faces'):
    # Every board with a face of its own, at its real size and one scale. The kit's old sheet stays as it was,
    # which is also what keeps the shuttle rooms untouched while they are being rebuilt.
    B = [['face', q] for q in json.load(open(WHERE + '/times_sq_faces.json'))]; W2, H2, rects = sign_faces.atlas(B)
    S = Image.new('RGB', (W2, H2), (15, 15, 16))
    for b, (x, y, w, h) in zip(B, rects): S.paste(sign_faces.draw(b[1], (w, h), FACE, HV), (x, y))
    a = np.asarray(S).astype('f4') / 255; q = noise(H2, W2, [(300, 1), (60, .6)], 5); flat_normal('ts_sign_faces'); save('ts_sign_faces', a * (.92 + .08 * q[..., None]) + .006 * q[..., None])
if ONLY - OFFERED: sys.exit('nothing here is called ' + ' '.join(sorted(ONLY - OFFERED)))
