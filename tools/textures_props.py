# Surfaces for the loose props: worn stainless, printed plastic, bagged trash, a kiosk full of made-up snacks.
#   python3 tools/textures_props.py OUT_DIR
# Big faces get their own picture and small ones share rows of an atlas, the way tools/props.py names them.
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
O = sys.argv[1] + '/'; os.makedirs(O, exist_ok=True); R = np.random.default_rng(7)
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
def save(n, c):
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
for y0, y1, base, seed, yellow in ((0, 208, (.40, .41, .415), 61, True), (208, 368, (.375, .38, .385), 62, False)):
    h = y1 - y0; p = metal(512, h, base, seed, across=False); p = dirt(p, seed + 2, .38, .18); i = im(p); d = ImageDraw.Draw(i)
    for x in range(0, 512, 8):
        d.line((x, 0, x, h), fill=(52, 53, 55), width=3); d.line((x + 3, 0, x + 3, h), fill=(172, 176, 178), width=2); d.line((x + 5, 0, x + 5, h), fill=(112, 115, 117), width=1)
    if yellow:
        for x0 in (0, 512 - 26):                # demarcation cleats down both sides
            d.rectangle((x0, 0, x0 + 26, h), fill=(198, 150, 24))
            for x in range(x0 + 2, x0 + 26, 8): d.line((x, 0, x, h), fill=(92, 72, 18), width=3)
        d.rectangle((26, 0, 486, 17), fill=(198, 150, 24))   # and across the back, so you can see where the step ends
        for x in range(26, 486, 8): d.line((x, 0, x, 17), fill=(92, 72, 18), width=3)
        d.rectangle((0, h - 9, 512, h), fill=(66, 67, 69))
        r = np.random.default_rng(63)
        for _ in range(420):                    # paint worn off the yellow by shoes
            x = r.choice([r.uniform(0, 26), r.uniform(486, 512), r.uniform(26, 486)]); y = r.uniform(0, 17) if 26 < x < 486 else r.random() * h; s = r.uniform(1, 5)
            d.ellipse((x - s, y - s, x + s, y + s), fill=(126, 128, 129) if r.random() < .65 else (50, 48, 44))
        gum(d, (30, 20, 482, h), 26, 64)
    else:
        d.rectangle((0, 0, 512, 8), fill=(38, 39, 41)); d.rectangle((0, h - 26, 512, h), fill=(44, 45, 47))
        for x0 in (0, 486): d.rectangle((x0, 0, x0 + 26, h), fill=(150, 114, 22))
    S[y0:y1] = scuffs(ar(i), 80, seed + 5, .14, pale=yellow, ln=(4, 36))
p = metal(512, 144, (.16, .16, .165), 71, rough=1.4); S[368:] = dirt(scuffs(p, 140, 72, .3, pale=True), 73, .4, .3)
save('esc_step', np.asarray(S, 'f4') * .40)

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
# the can. The picture wraps the drum, so the seam at each end is the same seam.
q = dirt(metal(1024, 360, (.585, .59, .595), 122, rough=.8), 123, .26, .55); q = scuffs(q, 180, 124, .20, .35, 1.0, ln=(5, 60))
i.paste(im(q), (0, 0)); d = ImageDraw.Draw(i)
for y, w in ((16, 8), (44, 5), (300, 6), (336, 10)):
    d.rectangle((0, y, 1024, y + w), fill=(92, 94, 97)); d.rectangle((0, y + w, 1024, y + w + 3), fill=(188, 190, 192))
for x in (0, 512, 1023): seam(d, x, 0, x, 360)
for cx in (256, 768):
    d.text((cx, 96), 'TRASH', font=F(58), fill=(34, 35, 38), anchor='ma')
    d.text((cx, 168), 'no household waste', font=F(21, 0), fill=(70, 72, 76), anchor='ma')
    d.rounded_rectangle((cx - 92, 214, cx + 92, 262), 8, outline=(60, 62, 66), width=3)
    d.text((cx, 224), 'cans · bottles', font=F(20), fill=(50, 70, 60), anchor='ma')
r = np.random.default_rng(125)
for _ in range(26):                                             # dents, drawn as a dark crescent with a bright lip
    x, y = r.random() * 1024, r.uniform(120, 350); s = r.uniform(14, 58)
    d.arc((x, y, x + s * 1.7, y + s), 20, 190, fill=(88, 90, 93), width=4); d.arc((x + 3, y + 4, x + s * 1.7, y + s), 200, 340, fill=(192, 194, 196), width=3)
# fare machine front, .90 by 1.65 at (0,360). Our own design: blue header, screen hole left dark for
# a lit plane of its own, slots and a tray. The geometry adds the parts that stand proud.
q = dirt(metal(420, 664, (.61, .615, .62), 131, across=False, rough=.6), 132, .18, .45); i.paste(im(q), (0, 360)); d = ImageDraw.Draw(i)
d.rectangle((0, 360, 420, 452), fill=(0, 62, 140))
d.text((24, 378), 'Fares', font=F(52), fill='white'); d.text((26, 428), '', font=F(20), fill='white')
d.ellipse((338, 376, 396, 434), fill=(240, 170, 30)); d.text((367, 390), 'F', font=F(36), fill=(20, 20, 24), anchor='ma')
d.rounded_rectangle((22, 478, 252, 640), 8, fill=(12, 13, 16))          # screen recess
d.text((272, 472), 'Tap card', font=F(19, 0), fill=(60, 62, 66))
d.rounded_rectangle((272, 498, 398, 596), 12, fill=(26, 28, 34))
for k in range(4): d.arc((300 + k * 2, 516 + k * 7, 370 - k * 2, 580 - k * 7), -70, 70, fill=(90, 180, 250), width=5)
d.text((272, 612), 'Bills', font=F(18, 0), fill=(60, 62, 66))
d.rounded_rectangle((272, 636, 398, 664), 5, fill=(18, 19, 22)); d.rectangle((282, 647, 388, 653), fill=(40, 200, 120))
d.text((272, 680), 'Coins', font=F(18, 0), fill=(60, 62, 66))
d.rounded_rectangle((330, 676, 378, 726), 6, fill=(40, 42, 46)); d.rectangle((350, 686, 357, 716), fill=(10, 10, 12))
d.ellipse((282, 690, 316, 724), fill=(130, 133, 137), outline=(70, 72, 76), width=3)
seam(d, 0, 760, 420, 760); seam(d, 14, 452, 14, 1024); seam(d, 406, 452, 406, 1024)
d.text((24, 778), 'Cards and receipts', font=F(19, 0), fill=(60, 62, 66))
d.rounded_rectangle((24, 806, 270, 902), 8, fill=(14, 15, 18)); d.rectangle((24, 806, 270, 818), fill=(70, 72, 76))
d.text((24, 922), 'Help and refunds at the booth', font=F(17, 0), fill=(90, 92, 96))
d.text((24, 950), 'Machine 14 · Flatiron', font=F(15, 0), fill=(120, 122, 126))
d.rectangle((0, 986, 420, 1024), fill=(46, 47, 50))
screws(d, [(24, 468), (396, 468), (24, 970), (396, 970)], 5)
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
d.rectangle((600, 360, 1024, 470), fill=(18, 19, 22))
d.text((624, 388), 'Station agent', font=F(46), fill=(242, 242, 238))
d.text((626, 438), 'Flatiron', font=F(20, 0), fill=(170, 176, 190))
d.ellipse((946, 382, 1000, 436), fill=(240, 170, 30)); d.text((973, 394), 'F', font=F(34), fill=(20, 20, 24), anchor='ma')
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
