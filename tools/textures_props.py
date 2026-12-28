# Surfaces for the loose props: worn stainless, printed plastic, bagged trash, a kiosk full of made-up snacks.
#   python3 tools/textures_props.py OUT_DIR [name ...]
# Big faces get their own picture and small ones share rows of an atlas, the way tools/props.py names them.
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
O = sys.argv[1] + '/'; ONLY = sys.argv[2:]; os.makedirs(O, exist_ok=True); R = np.random.default_rng(7)
EN = '/System/Library/Fonts/HelveticaNeue.ttc'
F = lambda s, i=1: ImageFont.truetype(EN, int(s), index=i)     # 0 regular, 1 bold, 5 condensed bold

def noise(h, w, scales, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4')
    for s, a in scales:
        n = r.random((max(2, h // s), max(2, w // s))).astype('f4'); n = np.pad(n, ((0, 1), (0, 1)), 'wrap')
        o += a * np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
    o -= o.min(); return o / max(o.max(), 1e-6)
def blur(a, k):
    a = a.astype('f4')
    for ax in (0, 1):
        for _ in range(3): a = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
    return a
OFFERED = set()
def save(n, c):
    OFFERED.add(n)
    if ONLY and n not in ONLY: return
    c = np.asarray(c, 'f4')
    if c.ndim == 2: c = np.stack([c] * 3, -1)
    Image.fromarray((np.clip(c, 0, 1) * 255 + R.uniform(0, .99, c.shape)).clip(0, 255).astype('u1')).save(O + n + '.png', compress_level=1); print(n, c.shape[1], c.shape[0])
def im(c): return Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1'))
def ar(i): return np.asarray(i).astype('f4') / 255
def shade(c, k): return c * k[..., None] if np.asarray(k).ndim == 2 else c * k

def metal(w, h, base=(.585, .595, .60), seed=1, across=True, rough=1.0):
    """Brushed stainless. The brush runs across the picture unless you say otherwise, and nobody has cleaned it evenly."""
    n = noise(h, w, [(300, 1), (90, .55), (24, .28)], seed)
    st = noise(h, 8, [(3, 1), (2, .7)], seed + 50).repeat(max(1, -(-w // 8)), 1)[:, :w] if across else noise(8, w, [(3, 1), (2, .7)], seed + 50).repeat(max(1, -(-h // 8)), 0)[:h]
    wipe = noise(h, w, [(700, 1)], seed + 90)
    c = np.array(base, 'f4')[None, None] * (1 + rough * (.16 * (n - .5) + .10 * (blur(st, 1) - .5) + .07 * (wipe - .5)))[..., None]
    return np.clip(c, 0, 1)
def painted(w, h, base, seed=1, rough=1.0):
    n = noise(h, w, [(260, 1), (70, .5), (18, .25)], seed); sp = np.random.default_rng(seed + 3).random((h, w))
    c = np.array(base, 'f4')[None, None] * (1 + rough * (.13 * (n - .5)))[..., None]
    return np.clip(c + ((sp > .997) * .05 - (sp < .004) * .06)[..., None], 0, 1)
def scuffs(c, n, seed=0, dark=.35, lo=0., hi=1., pale=False, ln=(6, 90), slope=.35):
    H, W = c.shape[:2]; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); r = np.random.default_rng(seed)
    for _ in range(n):
        x, y = r.random() * W, (lo + (hi - lo) * r.random() ** 1.4) * H; a = r.normal(0, .55); L = r.uniform(*ln)
        d.line((x, y, x + L * math.cos(a), y + L * math.sin(a) * slope), fill=int(r.uniform(35, 200)), width=1 if r.random() < .82 else 2)
    k = np.asarray(m.filter(ImageFilter.GaussianBlur(.7))) / 255.
    return c * (1 + (dark if pale else -dark) * k)[..., None] + (k * .10)[..., None] * pale
def dirt(c, seed=0, k=.35, bottom=.35):
    H, W = c.shape[:2]; n = noise(H, W, [(180, 1), (46, .6), (12, .3)], seed); y = np.linspace(0, 1, H)[:, None]
    c = c * (1 - k * np.clip(n * 1.45 - .62, 0, 1))[..., None]
    c = c * (1 - bottom * np.clip((y - .72) / .28, 0, 1) ** 2 * (.45 + .55 * n))[..., None]
    return c * (1 - .12 * np.clip(noise(H, 24, [(4, 1)], seed + 9).repeat(max(1, -(-W // 24)), 1)[:, :W] * 1.6 - .8, 0, 1))[..., None]  # drips
def screws(d, pts, r=4, col=(92, 94, 97), hi=(176, 178, 180)):
    for x, y in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=col); d.ellipse((x - r + 1, y - r + 1, x + r - 1, y + r - 2), fill=hi)
        d.line((x - r + 2, y, x + r - 2, y - 1), fill=(70, 72, 75), width=2)
def seam(d, x0, y0, x1, y1, dark=(52, 54, 57), lite=(178, 180, 182)):
    d.line((x0, y0, x1, y1), fill=dark, width=3); d.line((x0 + (2 if x0 == x1 else 0), y0 + (0 if x0 == x1 else 2), x1 + (2 if x0 == x1 else 0), y1 + (0 if x0 == x1 else 2)), fill=lite, width=1)
def text(d, xy, s, size, col, i=1, anchor=None, spacing=0):
    if not spacing: return d.text(xy, s, font=F(size, i), fill=col, anchor=anchor)
    x, y = xy
    for ch in s: d.text((x, y), ch, font=F(size, i), fill=col); x += d.textlength(ch, font=F(size, i)) + spacing
def fit(d, s, w, size, i=1):
    while size > 8 and d.textlength(s, font=F(size, i)) > w: size -= 2
    return size
def gum(d, box, n, seed):
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); s = r.uniform(2, 7); c = int(r.uniform(18, 58))
        d.ellipse((x - s, y - s * .65, x + s, y + s * .65), fill=(c, c - 2, c - 4))
def wrap_seams(c):
    """Keep the left and right edges of a repeating picture from showing a step."""
    w = c.shape[1]; k = min(48, w // 4); a = np.linspace(0, 1, k)[None, :, None]
    c[:, :k] = c[:, :k] * a + c[:, -k:][:, ::-1] * 0 + (c[:, :1] * .5 + c[:, -1:] * .5) * (1 - a); return c

# ---- escalator stainless: 2.4 m of balustrade across the top, then deck, skirt, a landing plate and the small plates
W = 1024; E = np.zeros((1024, W, 3), 'f4')
p = metal(W, 360, (.59, .60, .61), 11, rough=.62); p = dirt(p, 12, .22, .34); p = scuffs(p, 150, 13, .16, .45, 1.0, ln=(5, 46)); p = scuffs(p, 60, 14, .08, 0, .55, pale=True, ln=(5, 40))
i = im(p); d = ImageDraw.Draw(i)
for x in (0, 341, 683, 1023): seam(d, x, 0, x, 360); screws(d, [(x + 14, y) for y in (22, 120, 238, 334)] + [(x - 14, y) for y in (22, 334)], 4)
seam(d, 0, 326, W, 326)                       # the lower cladding panel, where boots and suitcases land
d.rectangle((0, 0, W, 7), fill=(150, 152, 154)); d.rectangle((0, 7, W, 12), fill=(86, 88, 91))
r = np.random.default_rng(15)
for _ in range(14):                            # black rubber transfer from bags
    x, y = r.random() * W, r.uniform(190, 355); d.arc((x, y, x + r.uniform(30, 130), y + r.uniform(14, 60)), r.uniform(0, 180), r.uniform(180, 340), fill=(92, 92, 94), width=2)
for _ in range(4):                             # scratched initials, too worn to read
    x, y = r.random() * 940, r.uniform(70, 240)
    for j in range(7): d.line((x + j * 7, y + r.uniform(-8, 8), x + j * 7 + r.uniform(-5, 9), y + 22 + r.uniform(-7, 7)), fill=(168, 170, 172), width=1)
E[:360] = ar(i)
p = metal(W, 120, (.61, .615, .62), 21); p = dirt(p, 22, .18, .05); p = scuffs(p, 90, 23, .12, ln=(5, 44))
i = im(p); d = ImageDraw.Draw(i)
for x in (0, 512, 1023): seam(d, x, 0, x, 120); screws(d, [(x + 16, 18), (x + 16, 102), (x - 16, 18), (x - 16, 102)], 4)
d.rectangle((0, 0, W, 5), fill=(72, 74, 77)); d.rectangle((0, 115, W, 120), fill=(66, 68, 71)); d.rectangle((0, 5, W, 8), fill=(184, 186, 188))
E[360:480] = ar(i)
p = metal(W, 120, (.30, .30, .305), 31, rough=1.3); p = dirt(p, 32, .45, .5); p = scuffs(p, 300, 33, .3, pale=True)
i = im(p); d = ImageDraw.Draw(i)
d.rectangle((0, 0, W, 34), fill=(22, 22, 23))  # the brush that keeps shoes off the skirt
for x in range(0, W, 3): d.line((x, 2, x + 2, 34), fill=(38, 38, 40) if x % 9 else (12, 12, 13), width=1)
d.rectangle((0, 34, W, 40), fill=(96, 98, 100))
for x in (0, 341, 683, 1023): seam(d, x, 40, x, 120, (30, 30, 32), (110, 112, 114))
E[480:600] = ar(i)
# landing plate, 1.0 m wide by .62 deep: comb teeth at the top of the picture, access cover below them
p = metal(W, 256, (.52, .525, .52), 41, across=False); p = dirt(p, 42, .34, .12)
i = im(p); d = ImageDraw.Draw(i)
for x in range(0, W, 9):                       # grooves run the way you walk
    d.line((x, 58, x, 256), fill=(74, 75, 76), width=3); d.line((x + 3, 58, x + 3, 256), fill=(170, 171, 170), width=2)
d.rectangle((0, 0, W, 62), fill=(196, 148, 26))          # the yellow comb, chipped down to metal at the teeth
for x in range(4, W, 18):
    d.polygon([(x, 0), (x + 11, 0), (x + 9, 58), (x + 2, 58)], fill=(58, 56, 50))
    d.polygon([(x + 11, 0), (x + 18, 0), (x + 16, 30), (x + 13, 58), (x + 9, 58)], fill=(214, 166, 34))
r = np.random.default_rng(43)
for _ in range(260):
    x, y = r.random() * W, r.random() * 62; s = r.uniform(1, 6); d.ellipse((x - s, y - s, x + s, y + s), fill=(128, 128, 126) if r.random() < .6 else (44, 42, 38))
seam(d, 0, 66, W, 66); seam(d, 0, 150, W, 150); seam(d, 10, 66, 10, 256); seam(d, 1013, 66, 1013, 256)
screws(d, [(30, 86), (994, 86), (30, 138), (994, 138), (512, 86), (30, 232), (994, 232), (512, 232)], 6)
gum(d, (0, 70, W, 256), 45, 44)
E[600:856] = scuffs(ar(i), 100, 45, .14, .25, 1.0, ln=(5, 44))
p = painted(W, 168, (.10, .10, .11), 51); i = im(p); d = ImageDraw.Draw(i)
# the plates on the deck at each end, portrait way up in the atlas so they read as you walk up
for x0, head, lines, accent in ((8, 'HOLD\nTHE', ('HANDRAIL', ''), (240, 190, 30)), (264, 'STAND\nRIGHT', ('WALK LEFT', ''), (235, 235, 230)),
                                (520, 'KEEP\nFEET', ('INSIDE THE', 'YELLOW'), (240, 190, 30)), (776, 'EMERGENCY', ('STOP', ''), (214, 44, 34))):
    q = Image.new('RGB', (168, 240), (18, 18, 20)); e = ImageDraw.Draw(q)
    e.rounded_rectangle((3, 3, 165, 237), 9, outline=(150, 152, 154), width=3); e.rectangle((14, 14, 62, 23), fill=accent)
    y = 36
    for word in head.split('\n'):
        e.text((14, y), word, font=F(fit(e, word, 140, 40)), fill=(242, 242, 238)); y += 42
    for j, t in enumerate(lines):
        if t: e.text((14, y + 8 + j * 30), t, font=F(fit(e, t, 140, 28)), fill=accent if j == 0 else (220, 220, 214))
    screws(e, [(12, 12), (156, 12), (12, 228), (156, 228)], 4)
    i.paste(q.rotate(-90, expand=True), (x0, 0))
E[856:] = scuffs(ar(i), 120, 52, .2, pale=True)
save('esc_steel', np.asarray(E, 'f4') * .62)

# ---- one step: tread, riser, and the dark metal under it. Cleats run front to back, yellow at the edges.
S = np.zeros((512, 512, 3), 'f4')
for y0, y1, base, seed, yellow in ((0, 208, (.10, .105, .11), 61, True), (208, 368, (.15, .155, .16), 62, False)):
    h = y1 - y0; p = metal(512, h, base, seed, across=False); p = dirt(p, seed + 2, .38, .18); i = im(p); d = ImageDraw.Draw(i)
    for x in range(0, 512, 8):
        d.line((x, 0, x, h), fill=(52, 53, 55), width=3); d.line((x + 3, 0, x + 3, h), fill=(92, 95, 98), width=2); d.line((x + 5, 0, x + 5, h), fill=(62, 64, 66), width=1)
    if yellow:
        for x0 in (0, 512 - 12):                # demarcation cleats down both sides
            d.rectangle((x0, 0, x0 + 12, h), fill=(190, 145, 30))
            for x in range(x0 + 2, x0 + 26, 8): d.line((x, 0, x, h), fill=(92, 72, 18), width=3)
        d.rectangle((12, 0, 500, 8), fill=(190, 145, 30))   # and across the back, so you can see where the step ends
        for x in range(26, 486, 8): d.line((x, 0, x, 17), fill=(92, 72, 18), width=3)
        d.rectangle((0, h - 9, 512, h), fill=(66, 67, 69))
        r = np.random.default_rng(63)
        for _ in range(420):                    # paint worn off the yellow by shoes
            x = r.choice([r.uniform(0, 26), r.uniform(486, 512), r.uniform(26, 486)]); y = r.uniform(0, 17) if 26 < x < 486 else r.random() * h; s = r.uniform(1, 5)
            d.ellipse((x - s, y - s, x + s, y + s), fill=(126, 128, 129) if r.random() < .65 else (50, 48, 44))
    else:
        d.rectangle((0, 0, 512, 8), fill=(38, 39, 41)); d.rectangle((0, h - 26, 512, h), fill=(44, 45, 47))
    S[y0:y1] = scuffs(ar(i), 80, seed + 5, .14, pale=yellow, ln=(4, 36))
p = metal(512, 144, (.16, .16, .165), 71, rough=1.4); S[368:] = dirt(scuffs(p, 140, 72, .3, pale=True), 73, .4, .3)
save('esc_step', np.asarray(S, 'f4'))

# black rubber: handrails, bumpers, grips. Shiny from hands, grey where it is scuffed.
p = painted(256, 256, (.075, .075, .08), 81, 1.4)
n = noise(256, 256, [(120, 1), (30, .5)], 82); p[::] += (np.clip(n * 1.5 - .85, 0, 1) * .055)[..., None]
save('prop_rubber', scuffs(p, 240, 83, .5, pale=True, ln=(8, 70)))

# ---- painted and printed things: the zebra board, a wet floor sign, caution tape, clock housing
P = painted(1024, 1024, (.16, .16, .17), 91); i = im(P); d = ImageDraw.Draw(i)
# zebra board, 1.0 by .34. Diagonal black and white, chipped at the edges and greyed with tunnel dust.
d.rectangle((0, 0, 1024, 256), fill=(226, 224, 216))
for k in range(-2, 12):
    x = k * 128; d.polygon([(x, 256), (x + 64, 256), (x + 64 + 256, 0), (x + 256, 0)], fill=(24, 24, 26))
r = np.random.default_rng(92)
for _ in range(300):
    x, y = r.random() * 1024, r.choice([r.uniform(0, 18), r.uniform(238, 256), r.random() * 256]); s = r.uniform(1, 6)
    d.ellipse((x - s, y - s, x + s, y + s), fill=(128, 126, 118) if r.random() < .7 else (70, 68, 62))
d.rectangle((0, 0, 1024, 10), fill=(96, 97, 99)); d.rectangle((0, 246, 1024, 256), fill=(80, 81, 83))
P = ar(i); P[:256] = dirt(P[:256], 93, .20, .25); i = im(P); d = ImageDraw.Draw(i)
def wet(x0, head, sub, foot):
    d.rounded_rectangle((x0 + 6, 262, x0 + 378, 762), 26, fill=(232, 178, 24), outline=(150, 112, 16), width=5)
    d.rounded_rectangle((x0 + 24, 280, x0 + 360, 744), 18, outline=(40, 38, 34), width=4)
    d.polygon([(x0 + 192, 306), (x0 + 258, 408), (x0 + 126, 408)], fill=(30, 30, 32))
    d.polygon([(x0 + 192, 322), (x0 + 242, 398), (x0 + 142, 398)], fill=(232, 178, 24))
    # a person going over, drawn from a few strokes
    cx = x0 + 192
    d.ellipse((cx - 34, 336, cx - 14, 356), fill=(25, 25, 27))
    for a, b, w in (((cx - 20, 356), (cx - 2, 382), 9), ((cx - 2, 382), (cx + 34, 376), 8), ((cx - 2, 382), (cx + 12, 400), 8), ((cx - 14, 364), (cx + 18, 350), 7), ((cx - 14, 364), (cx - 34, 386), 7)):
        d.line((a, b), fill=(25, 25, 27), width=w)
    d.line((cx - 52, 404, cx + 52, 404), fill=(25, 25, 27), width=5)
    d.text((x0 + 192, 438), head, font=F(fit(d, head, 320, 66)), fill=(24, 24, 26), anchor='ma')
    for j, s in enumerate(sub): d.text((x0 + 192, 522 + j * 58), s, font=F(fit(d, s, 320, 54)), fill=(24, 24, 26), anchor='ma')
    d.text((x0 + 192, 690), foot, font=F(25, 0), fill=(70, 58, 20), anchor='ma')
wet(0, 'CAUTION', ('Wet', 'floor'), 'watch your step')
wet(384, 'CUIDADO', ('Piso', 'mojado'), 'tenga cuidado')
# caution tape, the whole 2 m of it, and the orange mesh colour below
d.rectangle((768, 256, 1024, 330), fill=(240, 196, 28))
for k in range(3): d.text((772 + k * 86, 272), 'CAUTION', font=F(24, 5), fill=(28, 26, 22))
d.rectangle((768, 330, 1024, 430), fill=(226, 96, 18))
for x in range(768, 1024, 12): d.line((x, 330, x, 430), fill=(196, 76, 12), width=3)
d.rectangle((768, 430, 1024, 768), fill=(54, 55, 58))       # galvanized post and base
for _ in range(240):
    x, y = r.uniform(768, 1024), r.uniform(430, 768); s = r.uniform(2, 14); d.ellipse((x - s, y - s, x + s, y + s), fill=(128, 132, 136) if r.random() < .6 else (66, 62, 56))
P = ar(i); P[256:768, :768] = dirt(scuffs(P[256:768, :768], 170, 94, .34, .55, 1.0, ln=(6, 70), slope=1.2), 95, .22, .5); i = im(P); d = ImageDraw.Draw(i)
# clock housing: black folded steel, vents along the bottom, a data label nobody reads
q = dirt(painted(1024, 256, (.085, .085, .09), 96, 1.3), 97, .3, .3); i.paste(im(q), (0, 768)); d = ImageDraw.Draw(i)
for x in range(40, 990, 18): d.rounded_rectangle((x, 946, x + 9, 1002), 4, fill=(10, 10, 11))
d.rectangle((0, 768, 1024, 778), fill=(58, 59, 62)); d.rectangle((0, 1012, 1024, 1024), fill=(40, 40, 43))
seam(d, 512, 768, 512, 1024, (8, 8, 9), (70, 71, 74)); screws(d, [(24, 792), (1000, 792), (24, 1000), (1000, 1000), (512, 792)], 5, (40, 41, 44), (110, 112, 115))
d.rectangle((820, 820, 972, 916), fill=(198, 196, 188))
d.text((832, 830), 'DISPLAY  2', font=F(20), fill=(30, 30, 34)); d.text((832, 858), '120V  ·  network', font=F(15, 0), fill=(60, 60, 64)); d.text((832, 882), 'service from the top', font=F(15, 0), fill=(60, 60, 64))
save('prop_paint', ar(i))

# ---- things that give off light: a dark LED face, the blue help light, a fare screen, kiosk tubes
G = np.zeros((512, 512, 3), 'f4'); i = im(G); d = ImageDraw.Draw(i)
d.rectangle((0, 0, 512, 128), fill=(7, 8, 11))
for y in range(6, 128, 7):                                      # unlit dots, barely there under the game's text
    for x in range(6, 512, 7): d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(22, 24, 30))
for k in range(9): d.line((k * 64, 0, k * 64, 128), fill=(13, 14, 18), width=2)
n = noise(128, 512, [(160, 1), (40, .5)], 101); G = ar(i); G[:128] += (np.clip(n * 1.4 - .7, 0, 1) * .035)[..., None] * np.array([.8, .9, 1.2]); i = im(G); d = ImageDraw.Draw(i)
# blue help light, brighter in the middle where the tube is
for x in range(256):
    k = 1 - abs(x - 128) / 150; d.line((x, 128, x, 256), fill=(int(18 + 40 * k), int(70 + 90 * k), int(190 + 65 * k)))
d.rectangle((0, 128, 256, 138), fill=(10, 30, 90)); d.rectangle((0, 246, 256, 256), fill=(10, 30, 90))
# fare machine screen, our own words and our own line colour
d.rectangle((256, 128, 512, 320), fill=(16, 24, 40)); d.rectangle((256, 128, 512, 168), fill=(0, 74, 160))
d.text((272, 138), 'Fares', font=F(26), fill='white'); d.text((430, 144), 'EN', font=F(17), fill=(190, 220, 255))
for j, (a, b, c) in enumerate((('Single ride', '$2.90', (30, 120, 200)), ('7 days', '$34', (24, 150, 110)), ('30 days', '$132', (240, 170, 30)), ('Check a card', '', (90, 100, 130)))):
    y = 182 + j * 34; d.rounded_rectangle((270, y, 498, y + 28), 6, fill=(28, 38, 58)); d.rectangle((270, y, 278, y + 28), fill=c)
    d.text((290, y + 4), a, font=F(17, 0), fill=(235, 242, 250)); d.text((488, y + 4), b, font=F(17), fill=(190, 220, 255), anchor='ra')
# warm tube for the kiosk, and a cold fridge light
for y in range(320, 512):
    k = 1 - abs(y - 370) / 90 if y < 430 else 1 - abs(y - 475) / 60
    d.line((0, y, 512, y), fill=(int(210 + 45 * max(k, 0)), int(190 + 45 * max(k, 0)), int(150 + 60 * max(k, 0))) if y < 430 else (int(180 + 60 * max(k, 0)), int(205 + 45 * max(k, 0)), 240))
save('prop_glow', ar(i))

# ---- trash bags: black ones with the folds painted in, clear ones with the rubbish showing through
B = np.zeros((512, 512, 3), 'f4')
for y0, base, seed in ((0, (.055, .055, .06), 111), (256, (.52, .55, .52), 112)):
    p = painted(512, 256, base, seed, 1.6)
    n = noise(256, 512, [(90, 1), (26, .7), (8, .4)], seed + 3)
    p += (np.clip(n * 1.7 - .95, 0, 1) * (.16 if y0 == 0 else .10))[..., None]
    p *= (1 - .45 * np.clip(.55 - n, 0, 1))[..., None]
    B[y0:y0 + 256] = p
i = im(B); d = ImageDraw.Draw(i, 'RGBA'); r = np.random.default_rng(113)
for _ in range(90):                                             # creases catch the light in thin lines
    x, y = r.random() * 512, r.random() * 256; a = r.random() * 6.28; L = r.uniform(18, 110)
    d.line((x, y, x + L * math.cos(a), y + L * math.sin(a) * .5), fill=(150, 155, 165, int(r.uniform(30, 110))), width=2)
cols = [(196, 60, 44), (40, 90, 170), (230, 225, 210), (240, 180, 40), (60, 140, 90), (150, 110, 80), (210, 210, 205), (30, 30, 34)]
for _ in range(150):                                            # cups, cans and paper inside the clear bags
    x, y = r.random() * 512, 256 + r.random() * 256; w, h = r.uniform(14, 54), r.uniform(10, 40); c = cols[int(r.random() * len(cols))]
    if r.random() < .45: d.rounded_rectangle((x, y, x + w, y + h), 5, fill=c + (int(r.uniform(120, 210)),))
    else: d.ellipse((x, y, x + w, y + h), fill=c + (int(r.uniform(110, 200)),))
for _ in range(80):
    x, y = r.random() * 512, 256 + r.random() * 256; a = r.random() * 6.28; L = r.uniform(16, 90)
    d.line((x, y, x + L * math.cos(a), y + L * math.sin(a) * .5), fill=(235, 240, 235, int(r.uniform(40, 120))), width=2)
q = ar(i.convert('RGB')); clear = q[256:]
clear = np.asarray(im(clear).filter(ImageFilter.GaussianBlur(2.2))).astype('f4') / 255
q[256:] = clear * .52 + np.array([.50, .53, .51]) * .48      # milky plastic over everything
save('prop_bags', q)

# ---- stainless with the details on it: a trash can all the way round, a fare machine, a help point, a booth
M = metal(1024, 1024, (.60, .605, .61), 121, rough=.7); i = im(M); d = ImageDraw.Draw(i)
# the real can: a black steel drum with a lid, small green bottles-and-cans decals, and no
# lettering at all. The picture wraps the drum, so the seam at each end is the same seam.
q = dirt(painted(1024, 360, (.055, .058, .06), 122, 1.5), 123, .35, .5); q = scuffs(q, 90, 124, .28, .25, 1.0, pale=True, ln=(5, 70))
i.paste(im(q), (0, 0)); d = ImageDraw.Draw(i)
for y, w in ((10, 10), (58, 6), (306, 6), (338, 12)):
    d.rectangle((0, y, 1024, y + w), fill=(18, 19, 20)); d.rectangle((0, y + w, 1024, y + w + 3), fill=(86, 90, 94))
for x in (0, 512, 1023): seam(d, x, 0, x, 360, (8, 8, 9), (82, 86, 90))
for cx in (256, 768):                                            # the green decal, worn
    for dx, c in ((-34, (42, 170, 84)), (2, (52, 190, 96)), (36, (36, 150, 76))):
        d.rounded_rectangle((cx + dx - 11, 150, cx + dx + 11, 226), 6, fill=c); d.rectangle((cx + dx - 5, 136, cx + dx + 5, 152), fill=c)
    d.rectangle((cx - 58, 238, cx + 58, 246), fill=(42, 170, 84))
r = np.random.default_rng(125)
for _ in range(34):
    x, y = r.random() * 1024, r.uniform(90, 355); s = r.uniform(10, 52)
    d.arc((x, y, x + s * 1.7, y + s), 20, 190, fill=(24, 25, 27), width=4); d.arc((x + 3, y + 4, x + s * 1.7, y + s), 200, 340, fill=(112, 118, 124), width=3)
for _ in range(36):                                             # paint chipped to bare steel
    x, y = r.random() * 1024, r.choice([r.uniform(300, 360), r.uniform(0, 70), r.random() * 360]); s = r.uniform(1, 5)
    d.ellipse((x - s, y - s, x + s, y + s), fill=(140, 146, 152))
# fare machine front, .90 by 1.78 at (0,360), after the machines in the mezzanine frames:
# stainless cabinet, big blue and yellow panels, a touchscreen, bill and card slots, a tray.
# The words are plain ones and there is no logo anywhere.
q = dirt(metal(420, 664, (.60, .605, .61), 131, across=False, rough=.6), 132, .20, .5); i.paste(im(q), (0, 360)); d = ImageDraw.Draw(i)
d.rectangle((0, 360, 420, 438), fill=(0, 54, 132))
d.text((22, 378), 'Fares', font=F(48), fill='white'); d.text((300, 392), 'cards', font=F(24, 0), fill=(170, 205, 245))
d.rectangle((0, 438, 420, 458), fill=(240, 190, 24))
d.rounded_rectangle((18, 478, 258, 650), 8, fill=(10, 11, 14))           # touchscreen recess
d.rectangle((274, 470, 404, 560), fill=(240, 190, 24))                    # the yellow card panel
d.text((286, 480), 'Card', font=F(22), fill=(30, 30, 34))
d.rounded_rectangle((286, 516, 392, 532), 4, fill=(16, 16, 18))
d.rectangle((274, 574, 404, 672), fill=(0, 74, 160))                       # bills, in blue
d.text((286, 584), 'Bills', font=F(22), fill='white')
d.rounded_rectangle((286, 622, 392, 648), 5, fill=(12, 14, 18)); d.rectangle((296, 633, 382, 639), fill=(50, 220, 130))
d.rectangle((274, 686, 404, 776), fill=(52, 56, 62))                       # coins and the tap target
d.text((286, 694), 'Coins', font=F(18, 0), fill=(220, 224, 230))
d.rounded_rectangle((292, 724, 316, 768), 5, fill=(24, 26, 30)); d.rectangle((301, 732, 307, 760), fill=(8, 8, 10))
d.ellipse((330, 724, 362, 756), fill=(140, 144, 150), outline=(70, 72, 76), width=3)
d.text((286, 786), 'Tap here', font=F(17, 0), fill=(60, 62, 66))
seam(d, 0, 820, 420, 820); seam(d, 12, 458, 12, 1024); seam(d, 408, 458, 408, 1024)
d.text((22, 838), 'Cards and receipts', font=F(19, 0), fill=(60, 62, 66))
d.rounded_rectangle((22, 866, 276, 950), 8, fill=(12, 13, 16)); d.rectangle((22, 866, 276, 880), fill=(76, 80, 86))
d.text((22, 968), 'Help at the booth', font=F(16, 0), fill=(100, 102, 108))
d.rectangle((0, 992, 420, 1024), fill=(40, 42, 46))
screws(d, [(24, 468), (396, 468), (24, 978), (396, 978)], 5)
# help point front at (420,360), .34 wide and 2.3 tall
q = dirt(metal(180, 664, (.62, .625, .63), 141, across=False, rough=.55), 142, .15, .4); i.paste(im(q), (420, 360)); d = ImageDraw.Draw(i)
d.rectangle((420, 360, 600, 520), fill=(0, 58, 150))
d.text((510, 386), 'Help', font=F(52), fill='white', anchor='ma'); d.text((510, 446), 'Point', font=F(52), fill='white', anchor='ma')
d.ellipse((492, 540, 528, 576), fill=(16, 17, 20)); d.ellipse((502, 550, 518, 566), fill=(40, 60, 90))   # camera
for y in range(600, 700, 10):
    for x in range(458, 566, 10): d.ellipse((x, y, x + 5, y + 5), fill=(52, 54, 58))                     # speaker
d.rounded_rectangle((444, 724, 576, 800), 10, fill=(30, 31, 35))
d.text((510, 736), 'EMERGENCY', font=F(19), fill=(255, 210, 200), anchor='ma')
d.rounded_rectangle((444, 826, 576, 902), 10, fill=(30, 31, 35))
d.text((510, 838), 'INFORMATION', font=F(17), fill=(200, 240, 215), anchor='ma')
d.text((510, 930), 'Press and wait', font=F(16, 0), fill=(80, 82, 86), anchor='ma')
d.text((510, 956), 'Flatiron · mezzanine', font=F(13, 0), fill=(120, 122, 126), anchor='ma')
d.rectangle((420, 990, 600, 1024), fill=(46, 47, 50))
# booth: the sign band, then vents and service panels for the sides and back
sign = Image.new('RGB', (880, 110), (18, 19, 22)); q2 = ImageDraw.Draw(sign)
q2.text((36, 18), 'Station agent', font=F(58), fill=(242, 242, 238)); q2.text((700, 34), 'Information', font=F(30, 0), fill=(190, 196, 208), anchor='ma')
i.paste(sign.resize((424, 110), Image.LANCZOS), (600, 360)); d = ImageDraw.Draw(i)
q = dirt(metal(424, 554, (.55, .555, .56), 151, across=False, rough=.8), 152, .3, .5); i.paste(im(q), (600, 470)); d = ImageDraw.Draw(i)
for y in range(510, 640, 16): d.rounded_rectangle((636, y, 900, y + 8), 4, fill=(42, 44, 47))
seam(d, 600, 700, 1024, 700); seam(d, 812, 470, 812, 1024)
d.rounded_rectangle((850, 760, 990, 940), 6, outline=(80, 82, 86), width=3)
d.ellipse((962, 836, 986, 860), fill=(60, 62, 66))
d.text((636, 740), 'AUTHORIZED', font=F(18), fill=(70, 72, 76)); d.text((636, 766), 'PERSONNEL ONLY', font=F(18), fill=(70, 72, 76))
screws(d, [(624, 494), (1000, 494), (624, 1000), (1000, 1000)], 5)
save('prop_metal', scuffs(ar(i), 160, 153, .12, .6, 1.0, ln=(5, 50)))

# ---- booth glass. The shader has no see-through, so the room behind the thick glass is painted
# into it: a desk, a monitor, papers, a chair, and the green edge real bullet glass has.
GL = np.zeros((256, 512, 3), 'f4'); GL[:] = np.array([.10, .13, .13])
n = noise(256, 512, [(200, 1), (60, .5)], 161); GL += (n * .05)[..., None] * np.array([.7, 1, 1])
i = im(GL); d = ImageDraw.Draw(i, 'RGBA')
d.rectangle((0, 0, 512, 60), fill=(52, 62, 62, 255))                    # lit ceiling inside
d.rectangle((60, 12, 300, 26), fill=(220, 228, 220, 255))
d.rectangle((0, 60, 512, 170), fill=(38, 48, 48, 255))
d.rectangle((330, 74, 430, 150), fill=(24, 34, 44, 255))                # monitor
d.rectangle((338, 82, 422, 142), fill=(70, 120, 160, 255))
for j in range(5): d.rectangle((346, 90 + j * 10, 414 - (j * 17) % 40, 95 + j * 10), fill=(180, 215, 235, 255))
d.rectangle((36, 78, 130, 148), fill=(150, 152, 144, 200))              # pinned notices
for j in range(8): d.rectangle((44, 86 + j * 8, 122 - (j * 23) % 50, 89 + j * 8), fill=(70, 74, 76, 220))
d.rectangle((150, 84, 220, 140), fill=(120, 90, 60, 180))
d.polygon([(0, 256), (512, 256), (512, 182), (0, 196)], fill=(26, 28, 28, 255))   # desk
d.polygon([(0, 196), (512, 182), (512, 172), (0, 186)], fill=(66, 70, 70, 255))
for x, y, w in ((80, 178, 70), (190, 172, 54), (300, 176, 80)):
    d.polygon([(x, y + 12), (x + w, y + 8), (x + w - 8, y), (x + 8, y + 3)], fill=(205, 205, 198, 235))
d.rounded_rectangle((238, 116, 304, 190), 16, fill=(16, 18, 20, 255))   # the chair, nobody in it
for k in range(7):                                                       # reflections and smears on the glass itself
    x = k * 83 - 40; d.polygon([(x, 256), (x + 34, 256), (x + 130, 0), (x + 96, 0)], fill=(190, 210, 210, 26))
r = np.random.default_rng(162)
for _ in range(120):
    x, y = r.random() * 512, r.random() * 256; s = r.uniform(2, 16); d.ellipse((x - s, y - s * .5, x + s, y + s * .5), fill=(200, 215, 210, int(r.uniform(8, 42))))
q = np.asarray(i.convert('RGB').filter(ImageFilter.GaussianBlur(1.6))).astype('f4') / 255
save('booth_glass', q * .72 + np.array([.03, .045, .045]))

# ---- painted construction plywood, 2.4 m of it, with posters pasted over posters
n = noise(1024, 1024, [(500, 1), (120, .6), (30, .3)], 171)
grain = noise(1024, 32, [(3, 1), (2, .6)], 172).repeat(32, 1); grain = blur(grain, 1)
WALL = np.array([.20, .25, .235])[None, None] * (.78 + .30 * n + .16 * grain)[..., None]
WALL += (np.clip(grain * 1.6 - 1.05, 0, 1) * .10)[..., None] * np.array([1.2, 1.0, .7])   # paint worn to wood
WALL = dirt(WALL, 173, .35, .55); i = im(WALL); d = ImageDraw.Draw(i)
for x in (0, 512, 1023): seam(d, x, 0, x, 1024, (18, 22, 20), (90, 105, 100))
seam(d, 0, 700, 1024, 700, (18, 22, 20), (90, 105, 100))
screws(d, [(x + dx, y) for x in (0, 512, 1023) for dx in (-18, 18) for y in range(40, 1024, 130)], 4, (40, 42, 40), (130, 132, 128))
r = np.random.default_rng(174)
for _ in range(40):                                             # boot and cart scuffs low down
    x, y = r.random() * 1024, r.uniform(760, 1010); d.arc((x, y, x + r.uniform(30, 140), y + r.uniform(12, 50)), 0, 180, fill=(30, 30, 28), width=3)
def poster(w, h, bg, fg, head, lines, accent=None, notice=False):
    q = Image.new('RGB', (w, h), bg); e = ImageDraw.Draw(q)
    if notice:
        e.rectangle((0, 0, w, 54), fill=(18, 18, 22)); e.text((16, 12), head, font=F(fit(e, head, w - 30, 30)), fill='white')
        e.ellipse((w - 58, 66, w - 14, 110), fill=(240, 170, 30)); e.text((w - 36, 76), 'F', font=F(30), fill=(20, 20, 24), anchor='ma')
        y = 76
        for s in lines:
            e.text((16, y), s, font=F(19, 0) if len(s) > 18 else F(22), fill=fg); y += 34
    else:
        if accent: e.ellipse((w * .45, h * .38, w * 1.05, h * .92), fill=accent)
        y = 18
        for s in head.split('\n'): e.text((16, y), s, font=F(fit(e, s, w - 28, 54)), fill=fg); y += 56
        for s in lines: e.text((17, y + 8), s, font=F(19, 0), fill=fg); y += 28
    q = im(dirt(scuffs(ar(q), 40, 175 + w, .2, .5, 1.0, ln=(4, 40)), 176, .18, .3))
    return q
def paste_poster(i, q, x, y, angle):
    sh = Image.new('RGBA', (q.width + 8, q.height + 8), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((4, 4, q.width + 4, q.height + 4), fill=(0, 0, 0, 130))
    for img, dx, dy in ((sh.filter(ImageFilter.GaussianBlur(3)), 3, 5), (q.convert('RGBA'), 0, 0)):
        rot = img.rotate(angle, expand=True, resample=Image.BICUBIC); i.paste(rot, (x + dx, y + dy), rot)
i = i.convert('RGB')
paste_poster(i, poster(300, 420, (238, 236, 228), (28, 28, 32), 'Weekend service', ['Sat 12:01 AM to Mon 5 AM', '', 'F trains run local', 'between 23 St and', 'Park Slope.', '', 'Allow extra travel time.', 'Free shuttle buses', 'make all stops.'], notice=True), 56, 120, -1.2)
paste_poster(i, poster(260, 380, (188, 42, 34), (250, 225, 190), 'HOT\nSLICE', ['open until', 'the last train', '23 St at 6 Av'], (250, 198, 70)), 400, 90, 2.0)
paste_poster(i, poster(240, 340, (24, 34, 70), (240, 240, 245), 'RADIO 9', ['music for corridors', 'live friday', 'the tunnel club'], (242, 74, 62)), 690, 150, -2.6)
paste_poster(i, poster(220, 300, (244, 242, 235), (30, 30, 34), 'LOST CAT', ['grey, very loud', 'answers to Soup', 'last seen 5 Av', 'please call the booth']), 150, 600, 3.2)
paste_poster(i, poster(280, 200, (240, 204, 34), (28, 28, 32), 'MIND THE\nGAP?', ['so is everyone']), 610, 560, 1.0)
paste_poster(i, poster(200, 280, (30, 110, 100), (240, 245, 240), 'NEW\nLEGS', ['shoes for tunnels']), 820, 650, -3.5)
d = ImageDraw.Draw(i)
for x, y in ((380, 560), (60, 930), (930, 470)):               # torn-off corners left behind
    d.polygon([(x, y), (x + 90, y + 12), (x + 70, y + 80), (x + 18, y + 66)], fill=(214, 210, 198))
save('plywood', dirt(ar(i), 177, .12, .35))

# ---- the newsstand: shelves, magazines, a drinks fridge, and every brand made up
NS = np.zeros((1024, 1024, 3), 'f4'); NS[:] = np.array([.16, .15, .14]); i = im(NS); d = ImageDraw.Draw(i)
r = np.random.default_rng(181)
BRANDS = [('PLUM', (118, 38, 116)), ('SOUP', (202, 60, 30)), ('MINT', (30, 150, 110)), ('GOLD', (230, 170, 30)), ('NOVA', (30, 80, 180)),
          ('PEKO', (240, 120, 30)), ('TUNL', (40, 40, 48)), ('BERRY', (180, 30, 70)), ('OAT', (200, 170, 120)), ('FIZZ', (20, 170, 190)),
          ('COCO', (90, 55, 35)), ('LIME', (140, 190, 40)), ('SALT', (225, 225, 220)), ('RUBY', (170, 25, 40)), ('KOLA', (60, 35, 30))]
def package(x, y, w, h):
    name, c = BRANDS[int(r.random() * len(BRANDS))]; c = tuple(int(v * r.uniform(.82, 1.08)) for v in c)
    d.rounded_rectangle((x, y, x + w, y + h), 3, fill=c)
    d.rectangle((x + 3, y + h * .30, x + w - 3, y + h * .62), fill=(242, 240, 235))
    if w > 30: d.text((x + w / 2, y + h * .34), name, font=F(min(17, w * .36), 5), fill=(28, 28, 32), anchor='ma')
    d.line((x + 2, y + 2, x + 2, y + h - 2), fill=tuple(min(255, int(v * 1.35 + 25)) for v in c), width=3)
def bottle(x, y, w, h, glass=True):
    name, c = BRANDS[int(r.random() * len(BRANDS))]
    body = tuple(int(v * .75) for v in c) if glass else c
    d.rounded_rectangle((x, y + h * .16, x + w, y + h), 6, fill=body)
    d.polygon([(x + w * .18, y + h * .18), (x + w * .38, y + 6), (x + w * .62, y + 6), (x + w * .82, y + h * .18)], fill=body)
    d.rectangle((x + w * .36, y, x + w * .64, y + 9), fill=(220, 220, 225))
    d.rectangle((x + 2, y + h * .48, x + w - 2, y + h * .78), fill=(240, 240, 235))
    if w > 26: d.text((x + w / 2, y + h * .53), name, font=F(13, 5), fill=(28, 28, 32), anchor='ma')
    d.line((x + 4, y + h * .2, x + 4, y + h - 4), fill=(230, 240, 245), width=3)
# back shelves, four rows of stock with gaps where things sold
d.rectangle((0, 0, 1024, 440), fill=(52, 48, 44))
for row, y1 in enumerate((104, 212, 324, 436)):
    x = 8
    while x < 990:
        if r.random() < .07: x += r.uniform(18, 60); continue
        w = r.uniform(30, 62); h = (96 if row < 2 else 84) * r.uniform(.82, 1.0)
        (bottle if row == 0 or r.random() < .18 else package)(x, y1 - h - 8, w * (.62 if row == 0 else 1), h); x += w * (.68 if row == 0 else 1) + 3
    d.rectangle((0, y1 - 8, 1024, y1), fill=(96, 92, 88)); d.rectangle((0, y1 - 10, 1024, y1 - 8), fill=(150, 146, 140))
# magazine rack
d.rectangle((0, 440, 512, 800), fill=(38, 38, 42))
TITLES = ['TUNNEL', 'CITY', 'SOUP', 'MOTE', 'FIELD', 'NIGHT', 'PLUM', 'RADIO', 'HARBOR', 'METRO', 'GARDEN', 'SIGNAL']
for row in range(3):
    for k in range(6):
        x, y = 10 + k * 84, 452 + row * 116; name, c = TITLES[(row * 6 + k) % 12], BRANDS[int(r.random() * len(BRANDS))][1]
        d.rectangle((x, y, x + 76, y + 108), fill=(238, 236, 230))
        d.rectangle((x, y + 30, x + 76, y + 108), fill=c)
        d.ellipse((x + 16, y + 44, x + 60, y + 92), fill=tuple(min(255, int(v * 1.4 + 40)) for v in c))
        d.text((x + 38, y + 5), name, font=F(fit(d, name, 70, 22, 5), 5), fill=(20, 20, 24), anchor='ma')
        for j in range(3): d.rectangle((x + 6, y + 88 + j * 7, x + 44 - j * 8, y + 92 + j * 7), fill=(240, 240, 235))
    d.rectangle((0, 548 + row * 116, 512, 560 + row * 116), fill=(120, 124, 128))
# drinks fridge
d.rectangle((512, 440, 768, 800), fill=(180, 205, 215))
for row, y1 in enumerate((530, 620, 710, 796)):
    x = 522
    while x < 730:
        w = r.uniform(24, 34)
        if r.random() < .5: bottle(x, y1 - 82, w, 78)
        else:
            name, c = BRANDS[int(r.random() * len(BRANDS))]; d.rounded_rectangle((x, y1 - 62, x + w, y1 - 4), 5, fill=c); d.ellipse((x + 2, y1 - 66, x + w - 2, y1 - 58), fill=(205, 208, 212)); d.rectangle((x + 2, y1 - 42, x + w - 2, y1 - 24), fill=(240, 240, 235))
        x += w + 4
    d.rectangle((512, y1 - 4, 768, y1 + 2), fill=(140, 150, 158))
for k in range(3): d.polygon([(560 + k * 80, 800), (570 + k * 80, 800), (650 + k * 80, 440), (640 + k * 80, 440)], fill=(205, 222, 230))
# candy by the till
d.rectangle((768, 440, 1024, 800), fill=(44, 42, 40))
for row in range(6):
    x = 776
    while x < 990:
        w = r.uniform(26, 46); package(x, 452 + row * 58, w, 46); x += w + 4
# counter front and the sign
q = dirt(metal(1024, 120, (.42, .43, .44), 182, rough=.8), 183, .3, .6); i.paste(im(q), (0, 800)); d = ImageDraw.Draw(i)
for x in range(0, 1024, 170): seam(d, x, 800, x, 920, (40, 42, 44), (150, 152, 154))
d.rectangle((0, 920, 1024, 1024), fill=(16, 26, 54))
d.text((28, 942), 'NEWS', font=F(62), fill='white'); d.text((250, 942), '· SNACKS ·', font=F(62), fill=(250, 200, 60)); d.text((640, 942), 'COLD DRINKS', font=F(fit(d, 'COLD DRINKS', 360, 62)), fill='white')
q = ar(i); grey = q.mean(-1, keepdims=True); q = grey + (q - grey) * .80
n = noise(1024, 1024, [(300, 1), (70, .5), (16, .3)], 185); q = q * (.88 + .18 * n)[..., None]
save('newsstand', dirt(q, 186, .16, .25))

# rat fur, and the blue seats and walls of the newer trains
n = noise(256, 256, [(120, 1), (36, .7), (10, .5)], 191)
fur = np.array([.30, .26, .22])[None, None] * (.65 + .65 * n)[..., None]
i = im(fur); d = ImageDraw.Draw(i); r = np.random.default_rng(192)
for _ in range(2600):
    x, y = r.random() * 256, r.random() * 256; L = r.uniform(4, 13); c = int(r.uniform(35, 135))
    d.line((x, y, x + L, y + r.uniform(-2, 2)), fill=(c, int(c * .9), int(c * .78)), width=1)
d.rectangle((0, 196, 256, 256), fill=(150, 118, 108))       # ears, feet and tail down here
save('rat', ar(i))

# ---- the blue bench seats of the newer trains, in exactly the layout car_seat uses, so the
# same car can wear either one. Two seats across the picture, back above cushion, and both of
# them blue because the new benches do not alternate. The second is a shade lighter, the way
# a replaced section never quite matches.
W, H = 1024, 512; px = np.zeros((H, W, 3), 'f4')
for i, col in enumerate((np.array([.21, .32, .52]), np.array([.24, .35, .54]))):
    for (y0, y1, deep) in ((0, 320, 1.0), (320, 512, .8)):
        h, w = y1 - y0, 512; yy, xx = np.mgrid[0:h, 0:w].astype('f4'); u, v = xx / w, yy / h
        bowl = np.exp(-(((u - .5) / .40) ** 2 + ((v - (.58 if deep == 1 else .45)) / .42) ** 2))   # a bench, barely dished
        edge = np.clip(np.minimum(u, 1 - u) / .045, 0, 1)
        seam_ = np.exp(-((np.minimum(u, 1 - u)) / .008) ** 2)                                     # the joint between seats
        lip = np.exp(-(v / .10) ** 2) if deep == 1 else np.exp(-((1 - v) / .13) ** 2)
        n = noise(h, w, [(160, 1), (42, .5), (10, .25)], 201 + i + int(y0)); sp = np.random.default_rng(210 + i + int(y0)).random((h, w))
        k = (.78 + .22 * edge) * (1 - .06 * deep * bowl - .35 * seam_ + .07 * lip) * (.93 + .11 * n)
        c = col * k[..., None]
        c += ((sp > .982) * .30 + (sp < .010) * .10)[..., None] * np.array([.8, .9, 1.0])          # pale speckle in the fibreglass
        c += (np.exp(-(((u - .32 - v * .22) / .15) ** 2)) * .045 * edge)[..., None]
        px[y0:y1, i * 512:(i + 1) * 512] = c
save('car_seat_blue', scuffs(px, 300, 220, .16, ln=(5, 60)))

# ---- and the cool white walls that go with them, same panels and kick plate as car_wall
S = 1024; y, x = np.mgrid[0:S, 0:S].astype('f4'); z = (1 - y / S) * 2.12; n = noise(S, S, [(500, 1), (130, .55), (34, .25)], 231); sp = np.random.default_rng(232).random((S, S))
c = np.stack([.70, .71, .715], -1)[None, None] * (.93 + .09 * n)[..., None]; c += ((sp > .988) * .04 - (sp < .010) * .06)[..., None]
c *= (1 - .26 * np.clip(.5 - z, 0, 1) * np.clip(n * 1.4 - .45, 0, 1))[..., None]
for u in (0., .25, .5, .75):
    e = np.minimum(np.abs(x / S - u), 1 - np.abs(x / S - u)) * S; c *= (1 - .36 * np.exp(-(e / 1.3) ** 2))[..., None]
for h in (.12, .855, 1.685): c *= (1 - .32 * np.exp(-((z - h) / .0035) ** 2))[..., None]
c = np.where(((z > 1.685) & (z < 1.76))[..., None], np.array([.50, .51, .52]) * (.9 + .15 * n)[..., None], c)   # a steel band over the windows
c = np.where((z < .12)[..., None], np.array([.20, .21, .23]) * (.8 + .3 * n)[..., None], c)
save('car_wall_blue', scuffs(c, 280, 233, .14, .55, 1.0, ln=(6, 70)))

# ---- round two screens: three lit ads, a platform kiosk, the Information post, a turnstile
# reader, and bench wood. Every ad and every word here is made up.
SC = np.zeros((1024, 1024, 3), 'f4'); i = im(SC); d = ImageDraw.Draw(i)
def sky(x0, top, bot, w=256, h=512, y0=0):
    for y in range(h):
        t = y / h; d.line((x0, y0 + y, x0 + w, y0 + y), fill=tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))
# ad 0: the pale blue one that is all over the corridor, a train and three words
sky(0, (168, 214, 240), (92, 160, 214))
r = np.random.default_rng(301)
for _ in range(26):
    x, y = r.uniform(-30, 256), r.uniform(180, 470); w = r.uniform(50, 150)
    d.ellipse((x, y, x + w, y + 20), fill=(225, 242, 250))
d.text((20, 34), 'Sooner', font=F(52), fill=(16, 34, 58)); d.text((20, 92), 'than', font=F(52), fill=(16, 34, 58)); d.text((20, 150), 'the stairs', font=F(44), fill=(16, 34, 58))
d.polygon([(34, 392), (196, 330), (238, 344), (92, 424), (40, 420)], fill=(38, 52, 76))       # a train, in a hurry
d.polygon([(196, 330), (238, 344), (220, 376), (176, 368)], fill=(220, 232, 242))
for k in range(6): d.polygon([(58 + k * 24, 382 - k * 8), (74 + k * 24, 376 - k * 8), (72 + k * 24, 392 - k * 8), (56 + k * 24, 398 - k * 8)], fill=(190, 225, 245))
d.rectangle((20, 452, 92, 488), fill=(16, 34, 58)); d.text((30, 460), 'NOVA', font=F(22), fill='white')
d.text((104, 464), 'the fast way down', font=F(15, 0), fill=(16, 34, 58))
# ad 1: a person on blue, the kind that fills the mezzanine wall
sky(256, (70, 170, 230), (30, 110, 190))
d.ellipse((330, 120, 470, 480), fill=(120, 205, 245))
d.ellipse((372, 150, 428, 214), fill=(122, 84, 66))                       # head
d.pieslice((366, 142, 434, 210), 180, 360, fill=(34, 30, 30))
d.polygon([(350, 430), (362, 230), (442, 230), (462, 430)], fill=(240, 200, 40))   # coat
d.polygon([(362, 250), (316, 340), (338, 352), (374, 292)], fill=(226, 184, 32))
d.polygon([(440, 250), (486, 322), (464, 336), (428, 292)], fill=(226, 184, 32))
d.rectangle((372, 426, 402, 512), fill=(30, 40, 80)); d.rectangle((410, 426, 440, 512), fill=(24, 32, 68))
d.text((278, 30), 'Warm', font=F(54), fill='white'); d.text((278, 88), 'all winter', font=F(38), fill='white')
d.rectangle((278, 458, 356, 492), fill=(200, 40, 40)); d.text((288, 465), 'PLUM', font=F(21), fill='white')
# ad 2: cream and orange, for variety
d.rectangle((512, 0, 768, 512), fill=(246, 238, 222))
d.ellipse((560, 210, 760, 410), fill=(232, 110, 36)); d.ellipse((584, 232, 736, 386), fill=(250, 246, 238)); d.ellipse((604, 250, 716, 368), fill=(214, 84, 30))
for _ in range(46):
    x, y = r.uniform(614, 706), r.uniform(262, 356); d.ellipse((x, y, x + 12, y + 8), fill=(240, 170, 60) if r.random() < .6 else (90, 140, 70))
for x in (626, 660, 694): d.arc((x - 14, 150, x + 14, 230), 270, 470, fill=(190, 180, 165), width=6)
d.text((536, 36), 'SOUP', font=F(64), fill=(40, 32, 28)); d.text((538, 112), 'floor three, all night', font=F(19, 0), fill=(90, 76, 66))
d.text((538, 462), 'two stops from here', font=F(17), fill=(190, 80, 30))
# kiosk screen: white head, blue body, icons along the bottom, as in the Broadway frames
d.rectangle((768, 0, 1024, 512), fill=(18, 90, 170))
d.rectangle((768, 0, 1024, 128), fill=(242, 246, 250))
d.text((788, 24), '14 St', font=F(42), fill=(20, 24, 32)); d.text((788, 78), 'Trains', font=F(24, 0), fill=(90, 100, 115))
for k, (a, b, c) in enumerate((('Downtown', '2 min', (250, 200, 40)), ('Uptown', '5 min', (250, 200, 40)), ('Crosstown', '8 min', (170, 180, 190)), ('Delays', '', (220, 70, 60)))):
    y = 150 + k * 62; d.ellipse((788, y, 832, y + 44), fill=c); d.text((848, y + 4), a, font=F(23), fill='white')
    if b: d.text((1004, y + 4), b, font=F(21), fill=(190, 225, 255), anchor='ra')
    d.line((788, y + 56, 1004, y + 56), fill=(60, 130, 200), width=2)
d.rectangle((768, 430, 1024, 512), fill=(12, 22, 40))
for cx in (820, 896, 972):
    d.ellipse((cx - 20, 448, cx + 20, 488), outline=(80, 220, 230), width=4)
d.polygon([(820, 458), (832, 478), (808, 478)], fill=(80, 220, 230)); d.text((972, 452), 'i', font=F(28), fill=(80, 220, 230), anchor='ma')
# Information map on dark glass, with the lines drawn as lines
d.rectangle((0, 512, 256, 1024), fill=(14, 18, 26))
d.text((18, 534), 'Subway map', font=F(24), fill='white'); d.text((18, 568), '14 St-Union Sq', font=F(15, 0), fill=(150, 175, 205))
LINES = [((230, 60, 55), [(30, 1000), (70, 840), (96, 760), (110, 650), (150, 610)]), ((50, 170, 90), [(190, 1010), (170, 880), (128, 770), (120, 640), (190, 606)]),
         ((250, 200, 40), [(54, 1010), (82, 900), (104, 780), (96, 660), (60, 612)]), ((170, 180, 190), [(8, 770), (80, 758), (150, 766), (248, 748)]),
         ((60, 110, 220), [(220, 1000), (196, 860), (150, 780), (170, 650), (226, 610)])]
for c, pts in LINES:
    d.line(pts, fill=c, width=7, joint='curve')
    for x, y in pts: d.ellipse((x - 6, y - 6, x + 6, y + 6), fill='white', outline=(20, 24, 32), width=2)
d.ellipse((112, 750, 146, 784), outline='white', width=4); d.text((150, 742), 'you are', font=F(14), fill='white'); d.text((150, 760), 'here', font=F(14), fill='white')
for k, s in enumerate(('23 St', '8 St', 'Canal St', 'Brooklyn')): d.text((18, 620 + k * 92), s, font=F(13, 0), fill=(140, 160, 190))
# the black spine, with the word up it and the coloured slashes at the foot
d.rectangle((256, 512, 352, 1024), fill=(16, 17, 20))
d.ellipse((280, 536, 328, 584), fill=(240, 242, 245)); d.text((304, 542), 'i', font=F(34), fill=(16, 17, 20), anchor='ma')
word = Image.new('RGBA', (300, 56), (0, 0, 0, 0)); ImageDraw.Draw(word).text((0, 4), 'Information', font=F(38), fill=(242, 244, 248, 255))
i.paste(word.rotate(90, expand=True), (276, 606), word.rotate(90, expand=True)); d = ImageDraw.Draw(i)
for k, c in enumerate(((40, 210, 110), (230, 40, 170), (250, 200, 30), (30, 170, 240), (240, 110, 30))):
    y = 884 + k * 28; d.polygon([(256, y + 26), (330, y), (352, y), (278, y + 26)], fill=c)
# tap reader: black, with the blue corners lit, and the tall end's entry panel
d.rounded_rectangle((352, 512, 512, 768), 18, fill=(10, 11, 16))
d.rounded_rectangle((372, 546, 492, 700), 10, fill=(14, 26, 52))
for x, y, a in ((366, 532, 0), (498, 532, 1), (366, 724, 2), (498, 724, 3)):
    d.arc((x - 22, y - 22, x + 22, y + 22), a * 90, a * 90 + 90, fill=(40, 150, 255), width=9)
d.text((432, 586), 'Tap', font=F(36), fill=(200, 230, 255), anchor='ma'); d.text((432, 630), 'here', font=F(30), fill=(200, 230, 255), anchor='ma')
for k in range(3): d.arc((404 - k * 8, 676 - k * 8, 460 + k * 8, 712 + k * 8), 200, 340, fill=(70, 180, 255), width=5)
q = dirt(metal(128, 384, (.72, .73, .74), 311, across=False, rough=.5), 312, .2, .3); i.paste(im(q), (512, 512)); d = ImageDraw.Draw(i)
d.rectangle((540, 532, 612, 576), fill=(16, 18, 22))
for y in (600, 668): d.ellipse((548, y, 604, y + 56), fill=(14, 15, 18)); d.ellipse((556, y + 8, 580, y + 28), fill=(70, 80, 96))
d.text((576, 742), 'Entry', font=F(24), fill=(30, 32, 38), anchor='ma')
d.ellipse((548, 782, 604, 838), fill=(20, 20, 24)); d.polygon([(576, 788), (596, 818), (556, 818)], fill=(220, 50, 45))
# bench wood, pale and worn shiny in the middle of each plank
n = noise(256, 384, [(200, 1), (60, .6)], 321); grain = blur(noise(256, 16, [(3, 1), (2, .6)], 322).repeat(24, 1), 1)
q = np.array([.72, .58, .36])[None, None] * (.76 + .28 * n + .18 * grain)[..., None]
i.paste(im(dirt(q, 323, .25, .3)), (640, 512)); d = ImageDraw.Draw(i)
for y in (512, 576, 640, 704, 768): d.line((640, y, 1024, y), fill=(74, 58, 38), width=5)
r = np.random.default_rng(324)
for _ in range(60):
    x, y = r.uniform(640, 1024), r.uniform(516, 764); d.line((x, y, x + r.uniform(20, 110), y + r.uniform(-3, 3)), fill=(120, 94, 60), width=2)
for _ in range(14):
    x, y = r.uniform(660, 1000), r.uniform(530, 750); d.ellipse((x - 9, y - 4, x + 9, y + 4), outline=(110, 84, 52), width=3)
save('bench_wood', ar(i.crop((640, 512, 1024, 768)).resize((512, 256))) * np.array([.74, .62, .46]))
# The wood has its own file now, so its corner of the sheet holds the wide corridor ads.
# They are mostly pale picture with a little dark type, which is how the row reads in pov 36s.
d.rectangle((640, 512, 1024, 1024), fill=(12, 14, 18))
for y in range(512, 720):
    t = (y - 512) / 208; d.line((640, y, 1024, y), fill=(int(196 - 42 * t), int(218 - 38 * t), int(232 - 30 * t)))
r = np.random.default_rng(331)
for _ in range(20):
    x, y, w = r.uniform(640, 990), r.uniform(530, 670), r.uniform(40, 110); d.ellipse((x, y, x + w, y + 13), fill=(232, 242, 246))
# a dark tunnel arch and the train coming out of it, down the left third
d.rectangle((640, 540, 766, 720), fill=(38, 46, 58)); d.pieslice((650, 522, 776, 648), 180, 360, fill=(38, 46, 58))
d.rectangle((666, 566, 748, 720), fill=(12, 16, 24)); d.pieslice((666, 540, 748, 622), 180, 360, fill=(12, 16, 24))
for k in range(9): d.arc((654 + k * 5, 530 + k * 3, 762 - k * 5, 640), 180, 360, fill=(72, 86, 100), width=2)
d.rounded_rectangle((682, 596, 738, 704), 9, fill=(196, 206, 214)); d.rectangle((682, 596, 738, 618), fill=(28, 36, 50))
for x in (690, 714): d.rounded_rectangle((x, 626, x + 17, 674), 5, fill=(34, 52, 74))
d.ellipse((686, 682, 700, 696), fill=(255, 226, 150)); d.ellipse((720, 682, 734, 696), fill=(255, 226, 150))
d.polygon([(640, 720), (690, 690), (736, 690), (800, 720)], fill=(54, 64, 76))
for x in (688, 730): d.line((x, 700, x - 38 if x < 710 else x + 52, 720), fill=(170, 180, 188), width=3)
d.text((806, 562), 'Get there', font=F(34), fill=(24, 38, 56)); d.text((806, 602), 'without', font=F(34), fill=(24, 38, 56)); d.text((806, 642), 'the traffic', font=F(28), fill=(24, 38, 56))
d.rectangle((920, 684, 1002, 710), fill=(24, 38, 56)); d.text((932, 690), 'NOVA', font=F(17), fill='white')
# and the near-black one at the end of a passage, a route line and not much else
d.rectangle((640, 768, 1024, 976), fill=(13, 17, 26))
for c, pts, w in (((48, 190, 220), [(640, 930), (740, 902), (806, 846), (902, 828), (1024, 782)], 7),
                  ((235, 190, 44), [(640, 812), (756, 844), (838, 892), (1024, 918)], 5),
                  ((70, 190, 120), [(690, 976), (742, 884), (820, 850), (880, 768)], 5)):
    d.line(pts, fill=c, width=w, joint='curve')
    for x, y in pts[1:-1]: d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(240, 244, 248), outline=(13, 17, 26), width=2)
d.text((672, 792), 'The city,', font=F(38), fill=(238, 242, 248)); d.text((672, 834), 'mapped', font=F(38), fill=(238, 242, 248))
d.text((674, 934), 'every line  ·  every stair', font=F(15, 0), fill=(150, 175, 205))
# a teal column wrap. The screens sheet glows in the game, so this is painted darker than it looks.
d.rectangle((352, 768, 512, 1024), fill=(8, 74, 72))
for y in range(768, 1024, 64): d.line((352, y, 512, y), fill=(6, 58, 58), width=2)
d.line((360, 768, 360, 1024), fill=(16, 92, 90), width=5); d.line((504, 768, 504, 1024), fill=(5, 48, 50), width=7)
d.ellipse((452, 792, 492, 832), outline=(190, 235, 230), width=4); d.ellipse((464, 804, 480, 820), fill=(225, 200, 90))
word = Image.new('RGBA', (190, 30), (0, 0, 0, 0)); ImageDraw.Draw(word).text((0, 4), 'WEEKENDS OUTSIDE', font=F(17), fill=(205, 240, 235, 255))
i.paste(word.rotate(90, expand=True), (394, 792), word.rotate(90, expand=True)); d = ImageDraw.Draw(i)
d.rectangle((352, 992, 512, 1024), fill=(10, 18, 18))
r = np.random.default_rng(337)
for _ in range(70):
    x, y = r.uniform(352, 512), r.uniform(950, 1024); d.line((x, y, x + r.uniform(4, 30), y + r.uniform(-4, 4)), fill=(24, 34, 34), width=2)
save('prop_screens', ar(i))

# ---- station hardware: an elevator's glass and mesh, a roller shutter, blue hoarding,
# grey service doors, and the small signs. props.py names the corners in HARD.
H = np.zeros((1024, 1024, 3), 'f4'); i = im(H); d = ImageDraw.Draw(i, 'RGBA'); r = np.random.default_rng(401)
# elevator sidelight at (0,0). Dark glass, the car and its rails barely behind it.
q = np.zeros((384, 256, 3), 'f4'); q[:] = np.array([.075, .095, .105])
n = noise(384, 256, [(220, 1), (70, .5)], 402); q += (n * .055)[..., None] * np.array([.7, 1, 1.1])
i.paste(im(q), (0, 0)); d = ImageDraw.Draw(i, 'RGBA')
d.rectangle((0, 18, 256, 52), fill=(92, 110, 112, 150))                 # lit car ceiling
d.rectangle((34, 26, 220, 38), fill=(225, 232, 226, 210))
for x in (42, 74, 178, 212): d.line((x, 40, x, 384), fill=(8, 10, 12, 230), width=7)
for x in (50, 186): d.line((x, 40, x, 384), fill=(130, 145, 148, 170), width=3)
d.rectangle((84, 72, 172, 384), fill=(24, 32, 38, 165)); d.line((128, 72, 128, 384), fill=(6, 8, 10, 220), width=4)
d.rectangle((96, 104, 116, 238), fill=(88, 118, 132, 150)); d.rectangle((140, 104, 160, 238), fill=(88, 118, 132, 150))
for k in range(6):
    x = k * 58 - 50; d.polygon([(x, 384), (x + 22, 384), (x + 108, 0), (x + 86, 0)], fill=(190, 215, 220, 30))
for _ in range(150):
    x, y, s = r.random() * 256, r.random() * 384, r.uniform(2, 15); d.ellipse((x - s, y - s * .5, x + s, y + s * .5), fill=(200, 218, 218, int(r.uniform(5, 20))))
# perforated shaft panels at (256,0), the mesh you see from the platform
q = dirt(metal(256, 384, (.50, .51, .52), 411, across=False, rough=.7), 412, .3, .45); i.paste(im(q), (256, 0)); d = ImageDraw.Draw(i, 'RGBA')
for y in range(8, 384, 11):
    for x in range(262 + (5 if y // 11 % 2 else 0), 512, 11):
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(22, 24, 27, 255)); d.arc((x - 3, y - 3, x + 3, y + 3), 20, 150, fill=(190, 194, 196, 255), width=1)
d.rectangle((256, 0, 512, 384), outline=(70, 73, 76, 255), width=5)
# roller shutter at (512,0), slats with their shadow and years of boots at the foot
q = dirt(metal(512, 384, (.47, .475, .48), 421, rough=.8), 422, .34, .55); i.paste(im(q), (512, 0)); d = ImageDraw.Draw(i, 'RGBA')
for y in range(0, 384, 17):
    d.rectangle((512, y, 1024, y + 4), fill=(160, 163, 166, 255)); d.rectangle((512, y + 13, 1024, y + 17), fill=(82, 85, 89, 255))
    d.line((512, y + 7, 1024, y + 7), fill=(112, 115, 118, 180), width=2)
for x in (512, 682, 853, 1020): d.rectangle((x, 0, x + 7, 384), fill=(58, 60, 64, 255)); d.rectangle((x + 7, 0, x + 10, 384), fill=(165, 168, 170, 255))
for _ in range(36):
    x, y = r.uniform(512, 1024), r.uniform(250, 384); d.arc((x, y, x + r.uniform(24, 90), y + r.uniform(8, 30)), 0, 190, fill=(52, 52, 54, 90), width=3)
d.rectangle((512, 358, 1024, 384), fill=(66, 68, 71, 255)); d.rectangle((742, 332, 794, 366), fill=(36, 38, 42, 255)); d.ellipse((758, 340, 778, 360), outline=(170, 174, 178, 255), width=4)
# black elevator header at (0,384). Words and a wheelchair, nothing borrowed.
d.rectangle((0, 384, 512, 464), fill=(10, 11, 13, 255))
d.rectangle((14, 396, 66, 452), fill=(14, 82, 170, 255))
d.ellipse((40, 401, 50, 411), fill='white'); d.line((42, 412, 40, 428), fill='white', width=5); d.line((40, 428, 56, 428), fill='white', width=5); d.line((56, 428, 58, 444), fill='white', width=5)
d.arc((24, 418, 52, 450), 300, 190, fill='white', width=5); d.line((42, 418, 54, 424), fill='white', width=4)
d.text((82, 400), 'Elevator', font=F(40), fill=(242, 244, 246, 255))
# blue construction hoarding at (0,464): panels, hazard strip, notices taped on
q = dirt(painted(512, 280, (.035, .20, .42), 431, 1.2), 432, .25, .5); i.paste(im(q), (0, 464)); d = ImageDraw.Draw(i, 'RGBA')
for x in range(0, 513, 128): d.line((x, 464, x, 744), fill=(5, 28, 62, 255), width=5); d.line((x + 5, 464, x + 5, 744), fill=(42, 104, 164, 255), width=2)
for x in range(-40, 540, 40): d.polygon([(x, 492), (x + 20, 492), (x + 48, 464), (x + 28, 464)], fill=(235, 190, 24, 255))
d.rectangle((0, 490, 512, 496), fill=(14, 16, 20, 255))
def notice(x, y, w, h, head, lines, tilt=0):
    q = Image.new('RGB', (w, h), (232, 230, 222)); e = ImageDraw.Draw(q); e.rectangle((0, 0, w, 30), fill=(18, 20, 26))
    e.text((9, 6), head, font=F(fit(e, head, w - 16, 17)), fill='white')
    for j, s in enumerate(lines): e.text((9, 42 + j * 19), s, font=F(13, 0), fill=(42, 44, 48))
    q = q.rotate(tilt, expand=True, resample=Image.BICUBIC); i.paste(q, (x, y))
notice(24, 524, 118, 132, 'Work notice', ['Tiles are being', 'repaired here.', '', 'Mind the rails', 'and the cables.'], -1.5)
notice(286, 518, 104, 118, 'No entry', ['Authorized', 'people only', '', 'Hard hats'], 1.8)
notice(408, 548, 82, 102, 'Detour', ['Stairs are', 'open at the', 'far end.'], -2.5)
d = ImageDraw.Draw(i, 'RGBA')
for x in (128, 384): d.rectangle((x - 5, 600, x + 5, 744), fill=(8, 34, 74, 255))
for x in (158, 414): d.rectangle((x, 612, x + 22, 640), fill=(30, 36, 46, 255)); d.ellipse((x + 5, 620, x + 17, 632), fill=(150, 156, 162, 255))
# grey service door at (512,384), and a plainer one beside it
for x0, label, sub in ((512, 'SIGNAL', 'ROOM 14-2'), (640, 'SPRINKLER', 'CONTROL VALVE')):
    q = dirt(metal(128, 320, (.46, .465, .47), 441 + x0, across=False, rough=.9), 442, .35, .55); i.paste(im(q), (x0, 384)); d = ImageDraw.Draw(i, 'RGBA')
    d.rectangle((x0, 384, x0 + 128, 704), outline=(62, 65, 69, 255), width=6); d.rectangle((x0 + 10, 394, x0 + 118, 694), outline=(150, 153, 156, 255), width=2)
    d.rectangle((x0 + 18, 430, x0 + 110, 486), fill=(226, 224, 216, 255)); d.text((x0 + 64, 438), label, font=F(16), fill=(30, 32, 38, 255), anchor='ma'); d.text((x0 + 64, 460), sub, font=F(11), fill=(30, 32, 38, 255), anchor='ma')
    for y in range(600, 680, 10): d.rounded_rectangle((x0 + 22, y, x0 + 106, y + 5), 2, fill=(38, 40, 44, 255))
    d.rectangle((x0 + 14, 404, x0 + 76, 418), fill=(90, 94, 98, 255))       # closer
    d.line((x0 + 70, 411, x0 + 110, 398), fill=(70, 74, 78, 255), width=5)
    d.ellipse((x0 + 100, 528, x0 + 120, 548), fill=(172, 176, 180, 255), outline=(70, 73, 76, 255), width=3)
    d.rectangle((x0 + 104, 500, x0 + 116, 530), fill=(58, 61, 65, 255))
    for y in (420, 540, 664): d.rectangle((x0, y, x0 + 10, y + 28), fill=(52, 55, 58, 255))
# dark shop glass at (768,384), with the shelves shut away behind it
q = np.zeros((320, 256, 3), 'f4'); q[:] = np.array([.055, .075, .085]); n = noise(320, 256, [(200, 1), (60, .5)], 451); q += (n * .04)[..., None]
i.paste(im(q), (768, 384)); d = ImageDraw.Draw(i, 'RGBA')
for y in (470, 548, 626):
    d.rectangle((782, y, 1012, y + 7), fill=(92, 104, 110, 190))
    x = 790
    while x < 985:
        w, h = r.uniform(14, 34), r.uniform(38, 68); c = [(96, 58, 42), (42, 76, 104), (116, 96, 54), (58, 96, 78), (130, 126, 118)][int(r.random() * 5)]
        d.rectangle((x, y - h, x + w, y), fill=c + (205,)); x += w + r.uniform(3, 14)
d.rectangle((768, 384, 1024, 424), fill=(160, 176, 178, 90))
for k in range(5):
    x = 740 + k * 76; d.polygon([(x, 704), (x + 26, 704), (x + 120, 384), (x + 94, 384)], fill=(190, 215, 220, 34))
d.rectangle((768, 384, 1024, 704), fill=(5, 10, 14, 150))
# small signs along the bottom: platform-end red, boarding blue, emergency yellow, a drain
d.rectangle((0, 744, 180, 1024), fill=(178, 24, 28, 255)); d.rectangle((8, 752, 172, 1016), outline=(240, 240, 238, 255), width=4)
d.ellipse((38, 770, 142, 874), outline='white', width=9); d.line((56, 856, 124, 788), fill='white', width=10)
d.ellipse((82, 786, 98, 802), fill='white'); d.line((90, 804, 88, 832), fill='white', width=8); d.line((88, 832, 72, 862), fill='white', width=7); d.line((88, 832, 106, 858), fill='white', width=7); d.line((89, 814, 68, 828), fill='white', width=6); d.line((89, 814, 112, 806), fill='white', width=6)
for j, s in enumerate(('Do not enter', 'or cross', 'tracks')): d.text((90, 890 + j * 38), s, font=F(22), fill='white', anchor='ma')
d.rectangle((180, 744, 512, 876), fill=(12, 70, 160, 255)); d.rectangle((188, 752, 504, 868), outline='white', width=3)
d.text((206, 776), 'Boarding Area', font=F(40), fill='white'); d.text((208, 826), 'elevator  ·  wide doors', font=F(18, 0), fill=(185, 215, 250, 255))
d.rectangle((180, 876, 330, 1024), fill=(232, 178, 20, 255)); d.rectangle((188, 884, 322, 1016), outline=(34, 32, 26, 255), width=4)
d.text((255, 892), 'EMERGENCY', font=F(20), fill=(26, 26, 28, 255), anchor='ma'); d.rectangle((214, 926, 296, 982), fill=(38, 40, 44, 255)); d.ellipse((240, 938, 270, 968), fill=(180, 36, 30, 255))
d.text((255, 988), 'telephone', font=F(15, 0), fill=(40, 38, 30, 255), anchor='ma')
q = dirt(metal(182, 148, (.20, .20, .21), 461, rough=1.4), 462, .5, .2); i.paste(im(q), (330, 876)); d = ImageDraw.Draw(i, 'RGBA')
d.rectangle((330, 876, 512, 1024), outline=(30, 31, 34, 255), width=8)
for x in range(348, 500, 18): d.rounded_rectangle((x, 892, x + 9, 1008), 4, fill=(6, 7, 8, 255))
# an electrical cabinet face, and a floor access cover
q = dirt(metal(256, 320, (.40, .41, .42), 471, across=False, rough=1.0), 472, .4, .5); i.paste(im(q), (512, 704)); d = ImageDraw.Draw(i, 'RGBA')
d.rectangle((512, 704, 768, 1024), outline=(52, 55, 58, 255), width=7); d.line((640, 704, 640, 1024), fill=(52, 55, 58, 255), width=5)
for x in (532, 660):
    for y in range(760, 850, 13): d.rounded_rectangle((x, y, x + 88, y + 6), 3, fill=(34, 36, 40, 255))
d.rectangle((566, 884, 714, 946), fill=(224, 196, 32, 255)); d.text((640, 894), 'HIGH VOLTAGE', font=F(19), fill=(24, 24, 26, 255), anchor='ma'); d.text((640, 920), 'keep out', font=F(15, 0), fill=(24, 24, 26, 255), anchor='ma')
for x in (612, 656): d.ellipse((x, 850, x + 18, 868), fill=(160, 164, 168, 255), outline=(60, 63, 66, 255), width=3)
q = dirt(metal(256, 320, (.34, .34, .35), 481, rough=1.3), 482, .5, .25); i.paste(im(q), (768, 704)); d = ImageDraw.Draw(i, 'RGBA')
d.rectangle((776, 712, 1016, 1016), outline=(34, 35, 38, 255), width=8); d.rectangle((792, 728, 1000, 1000), outline=(130, 133, 136, 255), width=3)
for y in range(752, 1000, 28):
    for x in range(812, 1000, 28): d.line((x, y, x + 14, y + 8), fill=(150, 153, 156, 255), width=5); d.line((x, y + 4, x + 14, y + 12), fill=(52, 54, 57, 255), width=3)
for x, y in ((804, 740), (988, 740), (804, 988), (988, 988)): d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(40, 42, 45, 255), outline=(150, 153, 156, 255), width=3)
save('prop_hardware', scuffs(ar(i.convert('RGB')), 140, 491, .12, .55, 1.0, ln=(4, 44)))

# ---- turnstiles, from the walk through Union Sq: brushed steel, the panel with the lamps, the back that says Exit, and the reader
def pointer(d, x, y, r, way, fill):
    """A fat arrow to the lower left or the lower right, on its green disc."""
    d.ellipse((x - r, y - r, x + r, y + r), fill=(26, 92, 58)); a = math.radians(135 if way == 'left' else 45); c, s = math.cos(a), math.sin(a)
    d.polygon([(x + (px * c - py * s) * r, y + (px * s + py * c) * r) for px, py in ((-.62, -.17), (.02, -.17), (.02, -.50), (.70, 0), (.02, .50), (.02, .17), (-.62, .17))], fill=fill)
def lens(d, x, y, r):
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(120, 121, 120)); d.ellipse((x - r, y - r, x + r, y + r), fill=(15, 16, 18))
    for a in range(-r, r, 6):
        for b in range(-r, r, 6): a * a + b * b < (r - 5) ** 2 and d.ellipse((x + a, y + b, x + a + 2, y + b + 2), fill=(40, 42, 46))
G = metal(1024, 1024, (.62, .61, .59), 901, rough=1.1) * (.62 + .76 * blur(noise(4, 1024, [(230, 1), (90, .7), (34, .3)], 903)[:1], 12))[..., None]   # the soft light and dark that steel picks up from a room
i = im(scuffs(G, 170, 902, .18, .1, 1.0, ln=(4, 40))); d = ImageDraw.Draw(i); ORANGE = (238, 92, 48)
d.rounded_rectangle((40, 438, 216, 792), 6, fill=(203, 202, 198), outline=(120, 120, 118), width=2)      # coming in
d.rectangle((70, 456, 186, 514), fill=(20, 21, 24)); lens(d, 128, 562, 34); lens(d, 128, 642, 34)
d.rectangle((62, 688, 194, 724), fill=(16, 16, 17)); d.text((128, 706), 'Entry', font=F(34), fill=(240, 240, 236), anchor='mm'); pointer(d, 128, 758, 29, 'left', ORANGE)
d.rectangle((324, 470, 472, 526), fill=(16, 16, 17)); d.text((398, 498), 'Exit', font=F(50), fill=(240, 240, 236), anchor='mm'); pointer(d, 398, 582, 42, 'right', ORANGE)   # and going out
d.rectangle((296, 650, 500, 930), outline=(96, 97, 96), width=3); screws(d, [(310, 664), (486, 664), (310, 916), (486, 916)], 5); d.ellipse((388, 762, 408, 782), fill=(60, 60, 60)); d.rectangle((396, 766, 400, 778), fill=(20, 20, 20))
seam(d, 548, 430, 548, 1010); seam(d, 712, 430, 712, 1010); d.ellipse((618, 470, 642, 494), fill=(150, 150, 148), outline=(70, 70, 70), width=3); d.rectangle((628, 475, 632, 489), fill=(30, 30, 30))
d.rectangle((740, 430, 800, 490), fill=(17, 17, 19))
save('gate', ar(i))
i = Image.new('RGB', (384, 512), (7, 8, 12)); d = ImageDraw.Draw(i); d.rounded_rectangle((36, 34, 348, 478), 30, fill=(10, 13, 26))
for w, c in ((26, (18, 46, 150)), (15, (52, 118, 255)), (6, (170, 208, 255))):
    for x, y, sx, sy in ((62, 62, 1, 1), (322, 62, -1, 1), (62, 450, 1, -1), (322, 450, -1, -1)): d.line([(x, y + 62 * sy), (x, y + 14 * sy), (x + 14 * sx, y), (x + 62 * sx, y)], fill=c, width=w, joint='curve')
for k, c in enumerate(((60, 120, 220), (228, 96, 40), (236, 236, 236), (70, 170, 120))): d.rounded_rectangle((106 + k * 46, 104, 140 + k * 46, 126), 5, fill=c); d.rounded_rectangle((106 + k * 46, 398, 140 + k * 46, 420), 5, fill=(190, 194, 204))
for k in range(4): r = 22 + k * 20; d.arc((160 - r, 226 - r, 160 + r, 226 + r), -48, 48, fill=(240, 244, 250), width=9)
d.text((192, 336), 'TAP HERE', font=F(46), fill=(244, 246, 250), anchor='mm')
save('gate_screen', ar(i))

# ---- a 1904 eagle plaque, drawn from the photographs: gold faience, a blue shield, mosaic behind
A = Image.new('RGB', (512, 640), (226, 218, 196)); d = ImageDraw.Draw(A, 'RGBA'); r = np.random.default_rng(601)
for y in range(0, 640, 16):
    for x in range(0, 512, 16):
        edge = x < 64 or x > 432 or y < 48 or y > 576
        c = [(196, 164, 92), (88, 104, 84), (228, 220, 198), (54, 74, 104)][int(r.random() * 4)] if edge else (226, 218, 196)
        d.rectangle((x + 1, y + 1, x + 15, y + 15), fill=tuple(int(v * r.uniform(.88, 1.08)) for v in c))
d.rectangle((58, 42, 454, 598), outline=(116, 92, 48), width=10); d.rectangle((76, 60, 436, 580), outline=(70, 88, 72), width=5)
gold, dark, lite = (164, 128, 62), (105, 82, 42), (205, 172, 96)
for s in (-1, 1):
    for k in range(9):          # layered wing feathers, longest at the outside
        x = 256 + s * (58 + k * 15); top = 128 + abs(k - 3) * 13; bot = 360 + k * 9 - abs(k - 5) * 12
        d.rounded_rectangle((min(x, x + s * 42), top, max(x, x + s * 42), bot), 20, fill=gold if k % 2 else lite, outline=dark, width=3)
        d.line((x + s * 20, top + 18, x + s * 20, bot - 14), fill=dark, width=3)
    d.ellipse((256 + s * 52 - 58, 96, 256 + s * 52 + 58, 238), fill=lite, outline=dark, width=4)
for k in range(7):              # tail
    x = 190 + k * 22; d.rounded_rectangle((x, 468, x + 30, 574 - abs(k - 3) * 9), 13, fill=gold if k % 2 else lite, outline=dark, width=3)
d.ellipse((222, 62, 300, 150), fill=lite, outline=dark, width=4)      # head, turned to its left
d.polygon([(292, 92), (338, 108), (294, 126)], fill=(224, 186, 92), outline=dark)
d.ellipse((278, 92, 290, 104), fill=(32, 28, 22))
for k in range(8): d.arc((228 + k * 4, 100 + k * 8, 292 + k * 2, 150 + k * 8), 20, 160, fill=dark, width=3)
shield = [(158, 176), (354, 176), (354, 350), (326, 452), (256, 506), (186, 452), (158, 350)]
d.polygon(shield, fill=(72, 104, 78), outline=(214, 184, 96), width=8)
d.polygon([(182, 200), (330, 200), (330, 344), (308, 428), (256, 472), (204, 428), (182, 344)], fill=(30, 50, 96), outline=(214, 184, 96), width=4)
d.text((264, 342), '14', font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 176), fill=(70, 62, 38), anchor='mm')
d.text((256, 334), '14', font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 176), fill=(238, 224, 180), anchor='mm')
for s in (-1, 1):
    for k in range(4): d.line((256 + s * 96, 330 + k * 14, 256 + s * 132, 338 + k * 14), fill=dark, width=7)   # talons
q = dirt(ar(A.convert('RGB')), 602, .20, .25); save('prop_art', q)

# ---- what people carry: nylon in white, to be dyed in the game, and a sheet of shopping bags
n = noise(512, 512, [(110, 1), (34, .5), (8, .3)], 951); y, x = np.mgrid[0:512, 0:512]; weave = .94 + .06 * ((x // 2 + y // 2) % 2); C = np.stack([(.80 + .28 * n) * weave] * 3, -1); i = im(C); d = ImageDraw.Draw(i)
def zip_(x0, y0, x1, y1): d.line((x0, y0, x1, y1), fill=(96, 96, 96), width=7); d.line((x0, y0, x1, y1), fill=(168, 168, 168), width=2)
d.arc((26, 18, 230, 236), 180, 360, fill=(120, 120, 120), width=6); d.line((26, 127, 26, 268), fill=(120, 120, 120), width=6); d.line((230, 127, 230, 268), fill=(120, 120, 120), width=6); zip_(40, 150, 216, 150); d.rectangle((104, 60, 152, 84), fill=(232, 232, 232)); d.rectangle((0, 280, 256, 300), fill=(130, 130, 130))
d.line((256, 40, 376, 40), fill=(130, 130, 130), width=5); d.line((256, 262, 376, 262), fill=(130, 130, 130), width=5); zip_(18, 322, 238, 322); d.rectangle((12, 334, 244, 470), outline=(140, 140, 140), width=4)
for k in range(400, 440, 8): d.line((k, 0, k, 400), fill=(150, 150, 150), width=2)
save('cloth', ar(i))
i = Image.new('RGB', (512, 512), (226, 226, 222)); d = ImageDraw.Draw(i); r = np.random.default_rng(952)
for k in range(4): d.text((128, 58 + k * 44), 'THANK YOU', font=F(38 - k), fill=(206, 34, 40), anchor='mm')
d.text((128, 238), 'Have a nice day', font=F(22, 0), fill=(206, 34, 40), anchor='mm')
for _ in range(60): a, b = r.uniform(0, 256), r.uniform(0, 300); d.line((a, b, a + r.uniform(-26, 26), b + r.uniform(10, 60)), fill=(204, 204, 202) if r.random() < .6 else (244, 244, 242), width=2)
d.rectangle((0, 304, 300, 512), fill=(176, 136, 92)); d.ellipse((60, 350, 140, 430), outline=(70, 48, 30), width=5); d.text((100, 390), 'B', font=F(50), fill=(70, 48, 30), anchor='mm'); d.text((100, 462), 'BREAD', font=F(24), fill=(70, 48, 30), anchor='mm')
d.rectangle((330, 0, 512, 160), fill=(92, 58, 36)); d.rectangle((300, 196, 512, 436), fill=(222, 214, 196)); d.text((400, 290), 'BOOKS', font=F(44), fill=(30, 40, 60), anchor='mm'); d.text((400, 334), 'for the train', font=F(20, 0), fill=(30, 40, 60), anchor='mm')
save('carried', ar(i) * (.88 + .20 * noise(512, 512, [(120, 1), (30, .6), (7, .3)], 953))[..., None])
i = Image.new('RGB', (128, 256), (8, 8, 9)); d = ImageDraw.Draw(i); d.rounded_rectangle((8, 8, 112, 240), 10, fill=(238, 240, 244)); d.rectangle((8, 26, 112, 44), fill=(250, 250, 252)); d.text((60, 35), 'Mom', font=F(12), fill=(30, 30, 34), anchor='mm')   # a phone, with a chat on it
for y, w, mine in ((54, 62, 0), (74, 48, 1), (94, 70, 0), (114, 34, 0), (134, 66, 1), (154, 40, 1), (174, 56, 0)): x = 106 - w if mine else 14; d.rounded_rectangle((x, y, x + w, y + 14), 6, fill=(38, 128, 250) if mine else (212, 214, 220))
d.rounded_rectangle((14, 214, 106, 230), 7, fill=(255, 255, 255), outline=(190, 192, 198)); save('phone', ar(i))
if not ONLY or 'police' in ONLY:
    i=Image.new('RGB',(1024,512),(20,28,52)); d=ImageDraw.Draw(i)
    for x in range(0,1024,64): d.rectangle((x,0,x+28,256),fill=(26,36,66))
    d.text((512,82),'POLICE',font=F(110),fill=(240,240,238),anchor='mm'); d.text((512,165),'TRANSIT DISTRICT',font=F(38),fill=(225,225,222),anchor='mm')
    d.rectangle((0,256,1024,512),fill=(196,192,178))
    for y in range(262,512,14): d.line((0,y,1024,y+3),fill=(120,118,108),width=4); d.line((0,y+7,1024,y+10),fill=(225,220,205),width=3)
    d.rectangle((640,380,1024,512),fill=(52,54,50))
    save('police',ar(i))
if not ONLY or 'info_totem' in ONLY:   # drawn at its real shape, .20 by 2.20 m, and then squeezed to fit
    i = Image.new('RGB', (200, 2200), (12, 12, 14)); d = ImageDraw.Draw(i); d.ellipse((38, 60, 162, 184), outline='white', width=9); d.text((100, 122), 'i', font=F(88), fill='white', anchor='mm')
    t = Image.new('L', (900, 150), 0); ImageDraw.Draw(t).text((0, 75), 'Information', font=F(112), fill=255, anchor='lm'); t = t.rotate(90, expand=True); i.paste((240, 240, 238), (24, 260), t)
    for k, c in enumerate([(230, 80, 150), (240, 200, 40), (50, 170, 90), (50, 100, 220), (230, 120, 30)]): d.polygon([(0, 1760 + k * 74), (200, 1640 + k * 74), (200, 1682 + k * 74), (0, 1802 + k * 74)], fill=c)
    save('info_totem', ar(i.resize((512, 1024), Image.LANCZOS)))
for n, m in (('stand_clear', lambda x: x), ('stand_clear_left', lambda x: 256 - x)):   # the arrow points down at the gap, so there is one for each side
    if ONLY and n not in ONLY: continue
    i = Image.new('RGB', (256, 384), (170, 28, 24)); d = ImageDraw.Draw(i); [d.text((128, y), w, font=F(k), fill='white', anchor='mm') for y, w, k in ((70, 'Stand clear', 38), (140, 'of moving', 34), (200, 'platform', 38))]
    d.line((m(92), 262, m(164), 334), fill='white', width=16); d.polygon([(m(186), 356), (m(182), 296), (m(126), 352)], fill='white'); save(n, ar(i))
if not ONLY or 'tablet14' in ONLY:   # a dark plate in the molded border, .31 by .27 m, with old white numerals
    i = Image.new('RGB', (276, 240), (50, 49, 42)); d = ImageDraw.Draw(i); d.rectangle((3, 3, 272, 236), outline=(34, 33, 29), width=5); d.text((138, 122), '14', font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 214), fill=(214, 209, 196), anchor='mm'); save('tablet14', ar(i.resize((256, 224), Image.LANCZOS)) * (.90 + .16 * noise(224, 256, [(50, 1), (10, .6)], 77))[..., None])
if not ONLY or 'old_exit' in ONLY:
    i=Image.new('RGB',(512,160),(48,58,72)); d=ImageDraw.Draw(i)
    for x in range(0,512,16): d.line((x,0,x,160),fill=(150,150,145),width=1)
    for y in range(0,160,16): d.line((0,y,512,y),fill=(150,150,145),width=1)
    d.text((256,48),'EXIT TO STREET',font=F(42),fill='white',anchor='mm'); d.line((40,118,450,118),fill='white',width=5); d.polygon([(450,100),(490,118),(450,136)],fill='white'); save('old_exit',ar(i))
if not ONLY or 'taxi' in ONLY:
    i=Image.new('RGB',(256,96),(245,240,210)); d=ImageDraw.Draw(i); d.text((128,48),'TAXI',font=F(58),fill='black',anchor='mm'); save('taxi',ar(i))
if not ONLY or 'lintel' in ONLY:
    i=Image.new('RGB',(512,160),(24,74,54)); d=ImageDraw.Draw(i)
    for x in range(0,512,32): d.polygon([(x+16,20),(x+32,80),(x+16,140),(x,80)],fill=(196,150,50)); d.ellipse((x+6,62,x+26,98),fill=(40,80,140))
    save('lintel',ar(i))
if not ONLY or 'pier_face' in ONLY:
    i=Image.new('RGB',(512,896),(225,218,196)); d=ImageDraw.Draw(i); d.rectangle((20,20,492,876),outline=(24,74,54),width=24); d.rectangle((176,80,336,830),fill=(190,145,55))
    for x in range(0,512,32): d.line((x,0,x,896),fill=(170,165,150))
    for y in range(0,896,32): d.line((0,y,512,y),fill=(170,165,150))
    save('pier_face',ar(i))
if not ONLY or 'steel_turnstile' in ONLY:
    # no pattern: one soft hall reflection per face. fin, tower, cabinet side, top
    a=np.zeros((512,512,3),'f4'); y,x=np.mgrid[0:256,0:256].astype('f4')/255
    quads=[105+125*np.exp(-(((x+y-1)/.42)**2)), 238-115*y, 112+52*(1-y)+48*np.exp(-(((x-.45)/.3)**2+((y-.35)/.3)**2)), 128+105*(1-x)]   # brushed steel as the walk measures it, not charcoal
    for i,q in enumerate(quads):
        q=np.clip(q,40,235)/255; c=np.stack([q*.96,q*.99,q*1.03],-1)
        c[128:]*=np.array([1.06,1.0,.90])  # floor beige low down
        c[:3]=.92; c[-3:]=.18; c[:,:3]=.85; c[:,-3:]=.2
        a[(i//2)*256:(i//2+1)*256,(i%2)*256:(i%2+1)*256]=c
    save('steel_turnstile',np.clip(a,0,1))

if set(ONLY) - OFFERED: sys.exit('nothing here is called ' + ' '.join(sorted(set(ONLY) - OFFERED)))
