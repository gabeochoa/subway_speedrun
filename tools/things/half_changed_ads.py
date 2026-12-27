# Three paste boards in the middle of being changed, with the kit on the floor.
import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'black': ('/System/Library/Fonts/Supplemental/Arial Black.ttf', 0),
}
def F_(kind, size):
    p, i = FONTS_[kind]; return ImageFont.truetype(p, int(round(size * S_)), index=i)
def mix_(a, b, t): return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))

class C_:
    """A poster canvas. Coordinates are the finished picture's, in dots."""
    def __init__(self, w, h, bg=(255, 255, 255), alpha=False):
        self.w, self.h, self.alpha = w, h, alpha
        self.i = Image.new('RGBA' if alpha else 'RGB', (w * S_, h * S_), (0, 0, 0, 0) if alpha else bg)
        self.d = ImageDraw.Draw(self.i, 'RGBA')
    def B(self, b): return tuple(v * S_ for v in b)
    def P(self, pts): return [(x * S_, y * S_) for x, y in pts]
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1): self.d.rectangle(self.B((x0, y0, x1, y1)), fill=fill, outline=outline, width=int(width * S_))
    def rrect(self, x0, y0, x1, y1, r, fill=None, outline=None, width=1): self.d.rounded_rectangle(self.B((x0, y0, x1, y1)), r * S_, fill=fill, outline=outline, width=int(width * S_))
    def ell(self, x0, y0, x1, y1, fill=None, outline=None, width=1): self.d.ellipse(self.B((x0, y0, x1, y1)), fill=fill, outline=outline, width=int(width * S_))
    def circ(self, x, y, r, fill=None, outline=None, width=1): self.ell(x - r, y - r, x + r, y + r, fill, outline, width)
    def poly(self, pts, fill=None, outline=None, width=1): self.d.polygon(self.P(pts), fill=fill, outline=outline, width=int(width * S_))
    def line(self, pts, fill, width=1, joint='curve'): self.d.line(self.P(pts), fill=fill, width=max(1, int(round(width * S_))), joint=joint)
    def arc(self, x0, y0, x1, y1, a, b, fill, width=1): self.d.arc(self.B((x0, y0, x1, y1)), a, b, fill=fill, width=max(1, int(round(width * S_))))
    def pie(self, x0, y0, x1, y1, a, b, fill): self.d.pieslice(self.B((x0, y0, x1, y1)), a, b, fill=fill)
    def chord(self, x0, y0, x1, y1, a, b, fill): self.d.chord(self.B((x0, y0, x1, y1)), a, b, fill=fill)
    def wide(self, s, kind, size, track=0):
        f = F_(kind, size); return (f.getlength(s) / S_ + track * max(0, len(s) - 1)) if not track else sum(f.getlength(ch) / S_ for ch in s) + track * max(0, len(s) - 1)
    def fit(self, s, kind, size, most, track=0):
        while size > 6 and self.wide(s, kind, size, track) > most: size -= 1
        return size
    def text(self, x, y, s, kind='hvb', size=30, fill=(0, 0, 0), anchor='la', track=0, spacing=None):
        """anchor like Pillow's: l/m/r then a/m/d. track is extra dots between letters."""
        f = F_(kind, size)
        if '\n' in s:
            lines = s.split('\n'); step = spacing or size * 1.16
            total = step * (len(lines) - 1)
            y0 = y - (total / 2 if anchor[1] == 'm' else total if anchor[1] == 'd' else 0)
            for k, ln in enumerate(lines): self.text(x, y0 + k * step, ln, kind, size, fill, anchor[0] + anchor[1], track)
            return
        if not track:
            self.d.text((x * S_, y * S_), s, font=f, fill=fill, anchor=anchor); return
        w = self.wide(s, kind, size, track)
        cx = x - (w / 2 if anchor[0] == 'm' else w if anchor[0] == 'r' else 0)
        for ch in s:
            self.d.text((cx * S_, y * S_), ch, font=f, fill=fill, anchor='l' + anchor[1]); cx += f.getlength(ch) / S_ + track
    def textfit(self, x, y, s, kind, size, most, fill=(0, 0, 0), anchor='ma', track=0):
        size = self.fit(s, kind, size, most, track); self.text(x, y, s, kind, size, fill, anchor, track); return size
    def rotated(self, x, y, s, kind, size, fill, angle, track=0):
        w = int(self.wide(s, kind, size, track) + size); q = C_(w, int(size * 2.2), alpha=True)
        q.text(w / 2, size * 1.1, s, kind, size, fill, 'mm', track)
        r = q.i.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.i.paste(r, (int(x * S_ - r.width / 2), int(y * S_ - r.height / 2)), r); self.d = ImageDraw.Draw(self.i, 'RGBA')
    def grad(self, x0, y0, x1, y1, top, bot, down=True):
        n = max(2, int((y1 - y0) if down else (x1 - x0)))
        for k in range(n):
            t = k / (n - 1); col = mix_(top, bot, t)
            if down: self.rect(x0, y0 + (y1 - y0) * k / n, x1, y0 + (y1 - y0) * (k + 1) / n + 1, col)
            else: self.rect(x0 + (x1 - x0) * k / n, y0, x0 + (x1 - x0) * (k + 1) / n + 1, y1, col)
    def layer(self, fn, blur=0):
        q = C_(self.w, self.h, alpha=True); fn(q); img = q.i
        if blur: img = img.filter(ImageFilter.GaussianBlur(blur * S_))
        self.i.paste(img, (0, 0), img); self.d = ImageDraw.Draw(self.i, 'RGBA')
    def grain(self, seed=7, amount=.05, scale=90):
        a = np.asarray(self.i).astype('f4'); h, w = a.shape[:2]
        r = np.random.default_rng(seed); fine = r.normal(0, 1, (h // 2, w // 2)).repeat(2, 0).repeat(2, 1)[:h, :w]
        blotch = noise(h // 4, w // 4, [(max(4, scale // 4), 1), (18, .45)], seed + 3).repeat(4, 0).repeat(4, 1)[:h, :w]
        m = 1 + fine * amount * .55 + (blotch - .5) * amount * 1.5
        a[..., :3] = np.clip(a[..., :3] * m[..., None], 0, 255)
        self.i = Image.fromarray(a.astype('u1'), 'RGBA' if self.alpha else 'RGB'); self.d = ImageDraw.Draw(self.i, 'RGBA')
    def printwear(self, seed=11, glass=True, amount=1.0):
        """What a printed poster picks up down here: a bubble or two, a soft reflection,
        grime along the bottom edge. Kept faint, because the design has to carry it."""
        r = np.random.default_rng(seed)
        def soft(q):
            if glass:
                q.poly([(self.w * .58, -20), (self.w * .86, -20), (self.w * .38, self.h + 20), (self.w * .10, self.h + 20)], (255, 252, 240, int(20 * amount)))
                q.poly([(self.w * .90, -20), (self.w * .97, -20), (self.w * .49, self.h + 20), (self.w * .42, self.h + 20)], (255, 252, 240, int(13 * amount)))
            for _ in range(7):
                x, y, rad = r.uniform(0, self.w), r.uniform(self.h * .55, self.h), r.uniform(8, 46)
                q.ell(x - rad, y - rad * .45, x + rad, y + rad * .45, (58, 48, 38, int(r.uniform(5, 17) * amount)))
            q.rect(0, self.h - 14, self.w, self.h, (44, 38, 30, int(26 * amount)))
        self.layer(soft, blur=7)
        for _ in range(3):
            x, y, rad = r.uniform(self.w * .1, self.w * .9), r.uniform(self.h * .15, self.h * .9), r.uniform(9, 26)
            self.arc(x - rad, y - rad * .7, x + rad, y + rad * .7, 150, 330, (255, 255, 255, int(44 * amount)), 2)
            self.arc(x - rad, y - rad * .7, x + rad, y + rad * .7, 330, 150, (30, 26, 20, int(30 * amount)), 2)
    def finish(self):
        return self.i.resize((self.w, self.h), Image.LANCZOS)
def sheet_(img):
    """Pictures the game packs have sides of 128 to 1024. The art keeps its real
    proportions in the top left and the mesh only ever reads that part."""
    def pot(n): return min(1024, max(128, 2 ** math.ceil(math.log2(max(n, 128)))))
    q = Image.new(img.mode, (pot(img.width), pot(img.height)), (0, 0, 0, 0) if img.mode == 'RGBA' else (20, 20, 20))
    q.paste(img, (0, 0)); return q
def uv_(w, h):
    def pot(n): return min(1024, max(128, 2 ** math.ceil(math.log2(max(n, 128)))))
    return (0, 0, w / pot(w), h / pot(h))
H, BOTTOM = 1.22, .68
W = H * 640 / 1024       # the artwork is 640 by 1024. Forcing it to .86 m wide would stretch the type by about 13 percent
ART = (640, 1024)
# Shreds still hanging on the torn board, in fractions of the sheet:
# where they are attached, which way the free part points, how long and wide, and how far it has curled.
SHREDS = [(.30, .16, .2, 1, .105, .065, 1.1), (.74, .10, -.3, 1, .085, .05, 1.5), (.88, .42, -.7, .7, .11, .07, .85),
          (.12, .55, .8, .6, .09, .055, 1.25), (.55, .66, .1, 1, .10, .08, .7), (.38, .88, .6, -.8, .095, .06, 1.8),
          (.82, .80, -.5, -1, .08, .045, 1.05)]

def poster_(bg, head, col, sub):
    c = C_(640, 1024, bg); c.grad(0, 0, 640, 1024, mix_(bg, (255, 255, 255), .14), bg)
    c.circ(470, 300, 170, col); c.text(64, 150, head, 'black', 72, (250, 248, 242), 'la', spacing=78)
    c.text(64, 920, sub, 'hvb', 22, (250, 248, 242), 'lm', track=2)
    return c

def newest_():
    c = poster_((30, 60, 130), "SPRING\nIS A\nTRAIN\nRIDE.", (250, 200, 70), "GARDEN SHOW  ·  MARCH")
    for k in range(9):
        x = 120 + k * 54; c.line([(x, 1024), (x + 30, 760)], (60, 150, 90), 9)
        for a in range(0, 360, 60): c.circ(x + 30 + 30 * math.cos(math.radians(a)), 730 + 30 * math.sin(math.radians(a)), 22, (240, 120, 150) if k % 2 else (250, 200, 70))
    c.grain(251, .03)
    return c

def older_():
    c = poster_((170, 60, 50), "WINTER\nSALE\nENDS\nSOON.", (250, 230, 200), "FOURTEENTH STREET APPLIANCE")
    def dull(q):
        q.rect(0, 0, 640, 1024, (224, 212, 194, 46)); q.rect(0, 940, 640, 1024, (92, 76, 62, 66))
    c.layer(dull, blur=4); c.grain(257, .06)
    return c

def paste_line_(u):
    """How far down the brush got, as a fraction of the sheet. Wavy, and
    further down on the side brushed first. The paint and the geometry both
    read this, so the wet paste sits where the sheet actually leaves."""
    return .545 - .105 * u + .016 * math.sin(u * 9.0 + .6)

def wet_paint_():
    """Wet paste on the older poster, and the hanging sheet's shadow. The baked
    occlusion only samples polygon corners, so a flat poster behind a hanging
    sheet gets none of this by itself."""
    c = C_(256, 512, alpha=True); r = np.random.default_rng(14)
    def shadow(q):
        # darkest just under the paste line, softer and lower as the sheet stands off the wall
        for k in range(26):
            t = k / 25
            pts = [(u * 256, (paste_line_(u) + .015 + t * .30) * 512 + 7 * math.sin(u * 7 + t * 3)) for u in [i / 20 for i in range(21)]]
            q.line(pts, (34, 28, 24, int(118 * (1 - t) ** 1.4)), 15)
        q.rect(228, 190, 256, 512, (34, 28, 24, 62))     # the right side stands off furthest
    c.layer(shadow, blur=7)
    for _ in range(150):          # brush streaks of wet paste, downward, stopping where they stop
        u = r.uniform(0, 1); y = (paste_line_(u) - r.uniform(0, .05)) * 512; ln = r.uniform(40, 300)
        x = u * 256 + r.uniform(-4, 4)
        pts = [(x + r.uniform(-3, 3), y + ln * k / 5) for k in range(6)]
        c.line(pts, (246, 242, 232, int(r.uniform(36, 130))), r.uniform(2, 9))
    for _ in range(38):           # drips
        u = r.uniform(0, 1); x = u * 256; y = paste_line_(u) * 512 + r.uniform(0, 90); ln = r.uniform(26, 150)
        c.line([(x, y), (x + r.uniform(-2, 2), y + ln)], (248, 244, 236, int(r.uniform(90, 190))), r.uniform(1.5, 3.5))
        c.circ(x, y + ln, r.uniform(2.5, 5), (248, 244, 236, 190))
    pts = [(u * 256, paste_line_(u) * 512) for u in [i / 32 for i in range(33)]]
    def squeeze(q): q.line(pts, (250, 246, 238, 215), 7)   # paste squeezed out where the brush stopped
    c.layer(squeeze, blur=2)
    return c.finish()

def ragged_(pts, r, amt=16):
    """A tear line through these points. Scraper tears run in short straight
    bites with sudden jogs, so the walk keeps both."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        ln = math.hypot(x1 - x0, y1 - y0); n = max(2, int(ln / 26))
        px, py = (-(y1 - y0) / max(ln, 1), (x1 - x0) / max(ln, 1)); off = 0.0
        for i in range(n):
            t = i / n; off = off * .45 + r.uniform(-amt, amt) * (2.2 if r.random() < .16 else 1)
            out.append((x0 + (x1 - x0) * t + px * off, y0 + (y1 - y0) * t + py * off))
    return out + [pts[-1]]

def torn_paint_():
    """Years of paper, mostly scraped off. Every layer keeps straight outer
    edges, because they were all pasted in the same place. Only the tears are
    ragged, and the middle is bare board where the scraper reached easily."""
    c = C_(640, 1024, (203, 196, 180)); c.grad(0, 0, 640, 1024, (210, 203, 188), (186, 177, 160))
    r = np.random.default_rng(9)
    paste_scabs_(c, (0, 0, 640, 1024), 90, 21, 150)
    for _ in range(90):           # scraper gouges in the bare board
        x, y, a = r.uniform(0, 640), r.uniform(0, 1024), r.uniform(-.5, .5) + (1.57 if r.random() < .6 else 0); ln = r.uniform(20, 130)
        c.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], (166, 157, 140, int(r.uniform(60, 150))), r.uniform(1, 4))
    # name, colour, ink, inset, and where the tear left this layer standing
    layers = [
        ("SOUP\nIS\nBACK", (230, 180, 70), (90, 52, 30), 6,
         [[(6, 700), (180, 650), (340, 716), (500, 664), (634, 724), (634, 1018), (6, 1018)],
          [(6, 6), (240, 6), (220, 130), (90, 96), (6, 170)]]),
        ("NOVA\nRINSE", (60, 90, 160), (240, 244, 250), 18,
         [[(18, 18), (400, 18), (372, 210), (250, 160), (190, 300), (70, 262), (18, 340)],
          [(430, 820), (622, 780), (622, 1006), (470, 1006), (452, 910)]]),
        ("SALE\nENDS\nSOON", (190, 70, 60), (252, 240, 228), 11,
         [[(420, 11), (629, 11), (629, 560), (530, 520), (560, 380), (452, 330), (490, 170)],
          [(11, 470), (150, 430), (180, 600), (60, 660), (11, 640)]]),
        ("TRAIN\nTO THE\nBEACH", (240, 236, 226), (34, 60, 96), 24,
         [[(24, 780), (220, 740), (300, 830), (240, 1000), (24, 1000)],
          [(300, 24), (470, 24), (440, 140), (330, 110)]]),
        ("MINT\nFRESH", (70, 140, 110), (244, 250, 244), 15,
         [[(15, 160), (170, 120), (210, 280), (110, 360), (15, 320)],
          [(360, 600), (540, 560), (590, 720), (430, 780), (380, 700)],
          [(500, 900), (625, 870), (625, 1009), (520, 1009)]]),
    ]
    img = c.finish()
    for k, (word, col, ink, inset, patches) in enumerate(layers):
        q = C_(640, 1024, col); q.grad(0, 0, 640, 1024, mix_(col, (255, 255, 255), .13), col)
        q.circ(470 - k * 40, 320 + k * 60, 165, mix_(col, ink, .22))
        q.text(58, 130 + k * 22, word, 'black', 82, ink, 'la', spacing=88)
        q.text(58, 950, "FOURTEENTH STREET", 'hvb', 22, ink, 'lm', track=3)
        for j in range(7): q.rect(58, 700 + j * 26, 58 + (300 - (j * 37) % 170), 712 + j * 26, (*ink, 130))
        q.grain(263 + k, .07)
        art = q.finish()
        mask = Image.new('L', (640, 1024), 0); d = ImageDraw.Draw(mask)
        for patch in patches:
            # outer edges stay straight; only the stretches inside the sheet get torn
            pts = []
            ring = patch + [patch[0]]
            for p0, p1 in zip(ring, ring[1:]):
                on_edge = (abs(p0[0] - p1[0]) < 2 or abs(p0[1] - p1[1]) < 2) and min(p0[0], p1[0], p0[1], p1[1]) < 40 or max(p0[0], p1[0]) > 610 or max(p0[1], p1[1]) > 990
                pts += [p0] if on_edge else ragged_([p0, p1], r, 15)[:-1]
            d.polygon(pts, fill=255)
        for _ in range(26):       # holes the scraper punched through
            x, y, s = r.uniform(0, 640), r.uniform(0, 1024), r.uniform(6, 42)
            d.polygon(ragged_([(x - s, y), (x, y - s * .8), (x + s, y), (x + s * .3, y + s), (x - s * .7, y + s * .7), (x - s, y)], r, 7), fill=0)
        # the white feather a tear leaves, fresher on the layers that went on last
        feather = mask.filter(ImageFilter.MaxFilter(9 if k > 2 else 7))
        rim = Image.new('RGB', (640, 1024), (246, 242, 234) if k > 2 else (226, 219, 206))
        img.paste(rim, (0, 0), feather)
        img.paste(art, (0, 0), mask)
    c.i = img.resize((1280, 2048), Image.LANCZOS); c.d = ImageDraw.Draw(c.i, 'RGBA')
    paste_scabs_(c, (0, 0, 640, 1024), 54, 33, 190)
    def contact(q):               # shadow under the shreds the geometry lifts
        for fx, fy, dx, dy, ln, wd, _ in SHREDS:
            x, y = fx * 640, fy * 1024
            q.ell(x - wd * 420, y - 6, x + wd * 420, y + ln * 620, (40, 34, 28, 120))
    c.layer(contact, blur=6)
    c.grain(271, .06)
    return c.finish()

def bucket_paint_():
    """Outside on the left, inside on the right. A plain working bucket, with
    paste dried down it from where the brush gets wiped."""
    c = C_(512, 256, (196, 198, 196)); r = np.random.default_rng(41)
    c.grad(0, 0, 256, 256, (214, 215, 212), (158, 156, 148))
    c.grad(256, 0, 512, 256, (150, 148, 142), (196, 192, 182))
    c.rect(0, 0, 256, 26, (226, 227, 224)); c.rect(0, 24, 256, 34, (140, 140, 136, 170))
    c.rect(0, 218, 256, 256, (84, 80, 72, 190))
    c.rrect(66, 92, 190, 168, 8, (58, 84, 118))          # a plain stencil, no brand on it
    c.text(128, 120, "PASTE", 'black', 34, (238, 240, 242), 'mm', track=4)
    c.text(128, 152, "WALL SIZE", 'hvb', 13, (206, 216, 228), 'mm', track=3)
    for _ in range(90):
        x = r.uniform(0, 256); ln = r.uniform(20, 220)
        c.line([(x, 6), (x + r.uniform(-5, 5), ln)], (242, 238, 228, int(r.uniform(60, 215))), r.uniform(2, 9))
        if r.random() < .6: c.circ(x, ln, r.uniform(3, 7), (242, 238, 228, 200))
    for _ in range(70):
        x, y = r.uniform(256, 512), r.uniform(0, 256); s = r.uniform(4, 26)
        c.poly([(x - s, y), (x, y - s * .6), (x + s, y), (x, y + s)], (238, 233, 220, int(r.uniform(70, 220))))
    c.grain(43, .09)
    return c.finish()

def paste_surface_():
    c = C_(256, 256, (232, 228, 216)); r = np.random.default_rng(47)
    def soft(q):
        for _ in range(30):
            x, y, rad = r.uniform(0, 256), r.uniform(0, 256), r.uniform(16, 70)
            q.ell(x - rad, y - rad * .5, x + rad, y + rad * .5, ((246, 243, 234) if r.random() < .5 else (202, 196, 182)) + (110,))
    c.layer(soft, blur=6)
    for k in range(26):           # where the brush has been dragged through it
        a = k / 26 * 6.3; rad = 28 + k * 4
        c.arc(128 - rad, 128 - rad * .86, 128 + rad, 128 + rad * .86, math.degrees(a), math.degrees(a) + r.uniform(50, 170),
              (250, 247, 240, 150), r.uniform(3, 9))
    c.grain(49, .04)
    return c.finish()

def roll_paint_():
    """The pale back of the outermost sheet, its straight seam edge running the
    length of the roll, and paste handled into it."""
    c = C_(512, 256, (222, 216, 202)); c.grad(0, 0, 512, 256, (216, 210, 195), (230, 224, 210), down=False)
    r = np.random.default_rng(53)
    c.rect(466, 0, 512, 256, (30, 60, 130))               # printed face showing past the seam
    c.circ(512, 70, 46, (250, 200, 70))
    c.rect(458, 0, 468, 256, (150, 142, 126, 200)); c.rect(466, 0, 472, 256, (246, 242, 234))
    for _ in range(30):
        x, y = r.uniform(0, 466), r.uniform(0, 256)
        c.line([(x, y), (x + r.uniform(-8, 8), y + r.uniform(18, 60))], (196, 188, 170, int(r.uniform(25, 70))), r.uniform(1.5, 4))
    paste_scabs_(c, (0, 0, 512, 256), 22, 55, 130)
    c.rect(0, 238, 512, 256, (130, 120, 104, 130)); c.grain(57, .07)
    return c.finish()

def roll_end_():
    c = C_(256, 256, (214, 207, 192)); r = np.random.default_rng(59)
    for k in range(46, 0, -1):    # sheet edges, wound round a core
        rad = 22 + k * 2.3; wob = r.uniform(-3, 3)
        c.ell(128 - rad + wob, 128 - rad, 128 + rad + wob, 128 + rad,
              outline=((168, 160, 144) if k % 3 else (238, 233, 220)), width=2.4)
    c.circ(128, 128, 25, (96, 88, 76)); c.circ(128, 128, 18, (48, 44, 40))
    c.grain(61, .07)
    return c.finish()

def bristle_paint_():
    c = C_(128, 128, (150, 128, 96)); r = np.random.default_rng(67)
    for x in range(0, 128, 3):
        c.line([(x + r.uniform(-2, 2), 0), (x + r.uniform(-4, 4), 128)], (110 + int(r.uniform(0, 70)), 92, 64, 220), 2.4)
    for _ in range(40):           # paste worked into the ends
        x = r.uniform(0, 128); c.line([(x, r.uniform(58, 100)), (x + r.uniform(-3, 3), 128)], (242, 238, 228, int(r.uniform(120, 240))), r.uniform(2, 6))
    return c.finish()

def paint():
    return {'flat_half_new': sheet_(newest_().finish()), 'flat_half_older': sheet_(older_().finish()),
            'flat_torn_layers': sheet_(torn_paint_()), 'soft_half_back': paper_back_(7),
            'decal_half_wet': wet_paint_(), 'flat_half_board': board_paint_(5),
            'flat_half_bucket': bucket_paint_(), 'shiny_half_paste': paste_surface_(),
            'soft_half_roll': roll_paint_(), 'soft_half_roll_end': roll_end_(), 'soft_half_bristle': bristle_paint_()}

FLOOR = False
SPOTS = [(.20, .26, .15, .0040), (.56, .16, .12, .0030), (.32, .72, .17, .0048), (.08, 1.04, .11, .0034), (.64, .48, .09, .0026)]

def build(m):
    """The finished one. Fresh paper, but still bubbles and an edge that wanders."""
    board_(m, 'flat_half_board')
    def pt(u, v):
        x, y = u * W, v * H
        lift = bubbles_(x, y, SPOTS) + .0025 * sm_((y - H + .07) / .07) * (1 - u * .6) + .0018 * math.sin(u * 21) * sm_((y - H + .12) / .12)
        return (-W / 2 + x, SHEET_D - lift, BOTTOM + H - y)
    sheet_mesh_(m, pt, 16, 22, 'flat_half_new', 'soft_half_back', uv_(*ART), biasy=.3)

def half_up(m):
    board_(m, 'flat_half_board'); uv = uv_(*ART)
    m.front(OLDER_D, -W / 2 + .008, W / 2 + .008, BOTTOM - .009, BOTTOM + H - .009, 'flat_half_older', uv, -1)
    m.front(OLDER_D - .0014, -W / 2, W / 2, BOTTOM, BOTTOM + H, 'decal_half_wet', (0, 0, 1, 1), -1)
    def pt(u, v):
        x, y = u * W, v * H; yb = paste_line_(u) * H; q = y - yb
        lift = bubbles_(x, y, SPOTS) + .005 * math.exp(-abs(q) / .030)
        if q <= 0:
            return (-W / 2 + x, SHEET_D - lift, BOTTOM + H - y)
        loose = H - yb
        # Gravity keeps the loose half close to vertical. Roll memory bows it
        # off the wall, further on the right, and the last stretch still holds
        # the curl from the roll, which lifts the bottom edge well above
        # where it will finally sit.
        def ang(s):
            bow = math.radians(24 + 13 * u) * math.sin(math.pi * min(s / .40, 1.0)) ** .8
            rolled = .12 + .15 * u + .025 * math.sin(u * 7)   # the right corner kept the roll, the left hangs lower
            c = max(0.0, s - (loose - rolled))
            return bow + (1.45 + 1.95 * u) * (c / rolled) ** 1.65
        got, out = arc_(q, ang)
        out += .014 * math.sin(u * 15 + 1.3 + q * 5) * sm_(q / .12) * max(0.0, 1 - q / (loose * .9))
        return (-W / 2 + x - .012 * sm_(q / loose) * math.sin(u * 3.1), SHEET_D - lift * (1 - sm_(q / .07)) - out,
                BOTTOM + H - yb - got)
    sheet_mesh_(m, pt, 26, 42, 'flat_half_new', 'soft_half_back', uv, biasy=.45)

def torn(m):
    board_(m, 'flat_half_board'); uv = uv_(*ART)
    m.front(OLDER_D, -W / 2, W / 2, BOTTOM, BOTTOM + H, 'flat_torn_layers', uv, -1)
    for fx, fy, dx, dy, ln, wd, turn in SHREDS:
        x0, y0 = fx * W, fy * H; s = math.hypot(dx, dy); dx, dy = dx / s, dy / s
        def pt(u, v, x0=x0, y0=y0, dx=dx, dy=dy, ln=ln, wd=wd, turn=turn):
            q = v * ln
            got, out = arc_(q, lambda t: turn * (t / ln) ** 1.5 + .35 * sm_(t / .025))
            across = (u - .5) * wd * (1 - .68 * v) + .012 * math.sin(v * 5) * v
            x = x0 + dx * got + dy * across; y = y0 + dy * got - dx * across
            return (-W / 2 + x, OLDER_D - .002 - out - .006 * math.sin(u * 3.14) * sm_(q / .04), BOTTOM + H - y)
        sub = (uv[2] * max(0, fx - .07), max(0, fy - .05), uv[2] * min(1, fx + .07), min(1, fy + .09))
        sheet_mesh_(m, pt, 5, 10, 'flat_torn_layers', 'soft_half_back', sub, thick=.0018, biasy=.4)

def slab_along_(m, at, along, wide, length, width, thick, mat, r=(0, 0, 1, 1)):
    """A flat part lying along a direction, for the brush."""
    a = np.array(along, 'f8'); a = a / np.linalg.norm(a)
    w = np.array(wide, 'f8'); w = w - a * np.dot(w, a); w = w / np.linalg.norm(w)
    t = np.cross(w, a); p = np.array(at, 'f8') - w * width / 2 - t * thick / 2
    slab(m, tuple(p), tuple(a * length), tuple(w * width), tuple(t * thick), mat, r)

def roll(m):
    """The kit, against the wall under the work. The origin is the wall line
    below the half-up board, so this piece shares that board's wall coords
    and nothing in it stands more than .4 m out. No ladder: the top of the
    sheet is a reach, and the brush handle covers it."""
    bx, bd, n = .335, -.262, 26
    prof = [(0.0, .126), (.018, .131), (.295, .144), (.312, .151), (.332, .149), (.356, .154), (.366, .151)]
    rings = [ring((bx, bd, h), rad, n) for h, rad in prof]
    S = [[rings[k][j] for k in range(len(prof))] for j in range(n)] + [[rings[k][0] for k in range(len(prof))]]
    edges = [('flat_half_bucket', (0, 1 - prof[k + 1][0] / .366, .5, 1 - prof[k][0] / .366), None) for k in range(len(prof) - 1)]
    loft(m, S, edges, [j / n for j in range(n + 1)], closed=False)
    inner = [ring((bx, bd, h), rad, n) for h, rad in ((.366, .144), (.30, .140), (.05, .128))]
    S = [[inner[k][j] for k in range(3)] for j in range(n)] + [[inner[k][0] for k in range(3)]]
    loft(m, S, [('flat_half_bucket', (.5, 0, 1, .55), None), ('flat_half_bucket', (.5, .55, 1, 1), None)],
         [j / n for j in range(n + 1)], closed=False, away=False)
    for i in range(n):
        m.poly([rings[-1][i], rings[-1][(i + 1) % n], inner[0][(i + 1) % n], inner[0][i]], 'flat_half_bucket',
               [(.1, .02), (.2, .02), (.2, .06), (.1, .06)])
    disc(m, (bx, bd, .258), .137, 'shiny_half_paste', (0, 0, 1, 1), n)
    disc(m, (bx, bd, .004), .124, 'car_dark', (0, 0, 1, 1), n, up=False)
    # wire handle, fallen against the front of the bucket, grip and all
    pts = [(bx - .158 * math.cos(t), bd - .150 * math.sin(t) ** 1.2, .338 - .150 * math.sin(t)) for t in [i / 14 * math.pi for i in range(15)]]
    for p, q in zip(pts, pts[1:]): rod(m, p, q, .0035, 'steel', 6)
    rod(m, pts[5], pts[9], .011, 'prop_rubber', 8)
    for s in (-1, 1): tube(m, (bx + s * .150, bd, .338), 'x', .013, .012 * s, 'flat_half_bucket', 8)
    # a wide flat paste brush across the rim, paste still in the bristles
    at = np.array((bx - .105, bd + .085, .386)); along = (.90, -.40, -.08)
    a = np.array(along, 'f8'); a = a / np.linalg.norm(a)
    slab_along_(m, tuple(at), along, (.42, .90, 0), .062, .152, .013, 'soft_half_bristle')
    slab_along_(m, tuple(at + a * .062), along, (.42, .90, 0), .042, .156, .017, 'brushed')
    slab_along_(m, tuple(at + a * .104), along, (.42, .90, 0), .235, .052, .014, 'wood')
    slab_along_(m, tuple(at + a * .339), along, (.42, .90, 0), .035, .062, .013, 'wood')
    # the roll, leaning in the gap. Pale back outside, seam down its length, spiral at the top
    lo, hi = np.array((.720, -.315, .072)), np.array((.510, -.078, .770))
    rings = rod(m, tuple(lo), tuple(hi), .072, 'soft_half_roll', 22)
    m.capped(rings[1], 'soft_half_roll_end', (0, 0, 1, 1), True)
    m.capped(rings[0], 'soft_half_roll_end', (0, 0, 1, 1), False)
    axis = (hi - lo) / np.linalg.norm(hi - lo)
    f = np.array((0.0, -1, 0)); f = f - axis * np.dot(f, axis); f = f / np.linalg.norm(f)
    tang = np.cross(axis, f)
    def flap(u, v):
        c = lo + (hi - lo) * (.06 + .34 * u); q = v * .085
        got, out = arc_(q, lambda s: .5 + 2.2 * (s / .085) ** 1.6)
        p = c + f * (.071 + out * .55) + tang * (-.036 - got * .86) + np.array((0.0, 0, -.012 * v * v))
        return tuple(p)
    sheet_mesh_(m, flap, 12, 8, 'soft_half_back', 'soft_half_back', (0, 0, 1, 1), (0, .6, 1, .8), thick=.0018, biasy=.4)
    # what came off the torn board, trodden flat against the wall
    scraps = [(-.32, -.225, .50, .32, .10, 3), (.00, -.275, .42, .27, -.07, 7), (-.58, -.25, .30, .22, .22, 11), (.12, -.16, .24, .16, .05, 13)]
    for cx, cd, sw, sd, yaw, seed in scraps:
        r = np.random.default_rng(seed); bumps = [(r.uniform(.15, .85), r.uniform(.15, .85), r.uniform(.12, .26), r.uniform(.008, .026)) for _ in range(6)]
        def pt(u, v, cx=cx, cd=cd, sw=sw, sd=sd, yaw=yaw, bumps=bumps):
            x, d = (u - .5) * sw * (1 - .18 * v), (.5 - v) * sd
            h = .004 + sum(a * math.exp(-(((u - a0) / rr) ** 2 + ((v - b0) / rr) ** 2)) for a0, b0, rr, a in bumps)
            h += .030 * sm_((v - .86) / .14) ** 2 + .018 * sm_((.10 - u) / .10) ** 2      # edges that never lay down
            return (cx + x * math.cos(yaw) - d * math.sin(yaw), cd + x * math.sin(yaw) + d * math.cos(yaw), h)
        sheet_mesh_(m, pt, 12, 9, 'soft_half_back', 'flat_torn_layers', (0, 0, 1, 1),
                    (seed % 5 / 8, seed % 3 / 4, seed % 5 / 8 + .34, seed % 3 / 4 + .30), thick=.0018)
    return [(-1.4, 1.4, -1.2, .05, 0.0)]     # its own floor: the file says FLOOR = False for the boards

PIECES = {'half_up_poster': half_up, 'torn_layers_poster': torn, 'poster_roll': roll}

# A paste board, not a glazed ad frame. Glazed frames hold a loose sheet behind
# glass and never meet a paste bucket; pasted paper lives on a shallow steel
# tray with a flat pale backer and a margin of stained board round the sheet.
MARGIN = .028          # board showing round the sheet
RAIL = .042
BOARD_D, OLDER_D, SHEET_D = -.023, -.0255, -.028

def sm_(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
def arc_(q, ang):
    """Walk q metres along paper whose tangent has turned ang(s) radians from
    where it started. Gives how far the paper got along its old direction and
    how far it stands off the wall. Real curls come out of the angle turning
    faster as you go, so the radius tightens toward the tip by itself."""
    if q <= 0: return q, 0.0
    n = max(6, int(q / .006) + 1); a = o = 0.0
    for i in range(n):
        t = ang(q * (i + .5) / n); a += math.cos(t) * q / n; o += math.sin(t) * q / n
    return a, o
def bubbles_(x, y, spots):
    """Broad low paste bubbles, a few millimetres. Nothing pasted is flat."""
    return sum(h * math.exp(-(((x - cx) / r) ** 2 + ((y - cy) / (r * .8)) ** 2)) for cx, cy, r, h in spots)

def sheet_mesh_(m, pt, nx, ny, front, back, uvf=(0, 0, 1, 1), uvb=(0, 0, 1, 1), thick=.0022, biasx=0.0, biasy=0.0):
    """Real paper: a grid following pt(u, v), with the printed front, the pale
    back, and edge strips joining them. u runs left to right and v top to
    bottom, the way the artwork does. A bias crowds the grid toward one end,
    which is where a curl needs the polygons. Shading is smooth, from the
    shape itself, so a curve does not break into facets."""
    def spread(n, k): return [1 - (1 - i / n) ** (1 + k) if k >= 0 else (i / n) ** (1 - k) for i in range(n + 1)]
    us, vs = spread(nx, biasx), spread(ny, biasy)
    def sub(a, b): return tuple(a[i] - b[i] for i in range(3))
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    F, N = [], []
    for v in vs:
        row, nrow = [], []
        for u in us:
            p = pt(u, v); e = .004
            u0, u1 = max(0.0, u - e), min(1.0, u + e); v0, v1 = max(0.0, v - e), min(1.0, v + e)
            tu, tv = sub(pt(u1, v), pt(u0, v)), sub(pt(u, v1), pt(u, v0))
            n = cross(tv, tu); ln = math.sqrt(sum(c * c for c in n)) or 1.0
            row.append(p); nrow.append(tuple(c / ln for c in n))
        F.append(row); N.append(nrow)
    B = [[tuple(F[j][i][k] - N[j][i][k] * thick for k in range(3)) for i in range(nx + 1)] for j in range(ny + 1)]
    def UV(r, u, v): return (r[0] + u * (r[2] - r[0]), r[1] + v * (r[3] - r[1]))
    for j in range(ny):
        for i in range(nx):
            c = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
            m.poly([F[b][a] for a, b in c], front, [UV(uvf, us[a], vs[b]) for a, b in c], [N[b][a] for a, b in c])
            c = c[::-1]
            m.poly([B[b][a] for a, b in c], back, [UV(uvb, us[a], vs[b]) for a, b in c],
                   [tuple(-x for x in N[b][a]) for a, b in c])
    def edge(p, q, flip):
        pts = [F[p[1]][p[0]], F[q[1]][q[0]], B[q[1]][q[0]], B[p[1]][p[0]]]
        uv = [UV(uvb, us[p[0]], .5), UV(uvb, us[q[0]], .5), UV(uvb, us[q[0]], .54), UV(uvb, us[p[0]], .54)]
        m.poly(pts[::-1] if flip else pts, back, uv[::-1] if flip else uv)
    for i in range(nx):
        edge((i, 0), (i + 1, 0), False); edge((i, ny), (i + 1, ny), True)
    for j in range(ny):
        edge((0, j), (0, j + 1), True); edge((nx, j), (nx, j + 1), False)

def board_(m, mat):
    x, b, t = W / 2 + MARGIN, BOTTOM - MARGIN, BOTTOM + H + MARGIN
    m.box(-x - RAIL, x + RAIL, -.022, 0, b - RAIL, t + RAIL, 'car_dark', scale=.6)   # the tray, against the wall
    m.front(BOARD_D, -x, x, b, t, mat, (0, 0, 1, 1), -1)                            # its pale backer
    rails = [(-x - RAIL, -x, b, t), (x, x + RAIL, b, t), (-x - RAIL, x + RAIL, t, t + RAIL), (-x - RAIL, x + RAIL, b - RAIL, b)]
    for x0, x1, h0, h1 in rails: m.box(x0, x1, -.045, -.018, h0, h1, 'car_dark', scale=.35)
    for x0, x1, h0, h1 in ((-x - .007, -x, b, t), (x, x + .007, b, t), (-x, x, t, t + .007), (-x, x, b - .007, b)):
        m.box(x0, x1, -.047, -.040, h0, h1, 'brushed', scale=.2)                    # the worn inner lip
    for sx, sh in ((-x - RAIL / 2, b + .08), (-x - RAIL / 2, t - .08), (x + RAIL / 2, b + .08), (x + RAIL / 2, t - .08),
                   (0, b - RAIL / 2), (0, t + RAIL / 2), (-x + .06, b - RAIL / 2), (x - .06, t + RAIL / 2)):
        tube(m, (sx, -.049, sh), 'd', .006, .005, 'brushed', 8, cap=('brushed', (0, 0, 1, 1)))

def paper_back_(seed=5):
    """The back of a pasted sheet: pale warm grey, dried paste in brush ridges,
    darker where the paste was thick. Never clean white."""
    c = C_(256, 512, (221, 215, 200)); c.grad(0, 0, 256, 512, (228, 222, 208), (206, 198, 180))
    r = np.random.default_rng(seed)
    def soft(q):
        for _ in range(26):      # translucent patches of thick paste
            x, y, rad = r.uniform(0, 256), r.uniform(0, 512), r.uniform(18, 74)
            q.ell(x - rad, y - rad * .55, x + rad, y + rad * .55, (178, 168, 146, int(r.uniform(22, 62))))
        for _ in range(16):
            x, y, rad = r.uniform(0, 256), r.uniform(0, 512), r.uniform(10, 40)
            q.ell(x - rad, y - rad * .5, x + rad, y + rad * .5, (240, 236, 224, int(r.uniform(30, 80))))
    c.layer(soft, blur=6)
    for _ in range(120):         # brush ridges, mostly downward, never straight
        x, y, ln = r.uniform(-10, 266), r.uniform(-30, 470), r.uniform(40, 190)
        pts = [(x + r.uniform(-5, 5) + 7 * math.sin(k / 2 + x), y + ln * k / 6) for k in range(7)]
        c.line(pts, (240, 236, 226, int(r.uniform(40, 120))), r.uniform(1.5, 4.5))
        c.line([(a + 3, b) for a, b in pts], (186, 176, 154, int(r.uniform(30, 80))), r.uniform(1, 3))
    for _ in range(46):          # scabs and fibres
        x, y = r.uniform(0, 256), r.uniform(0, 512)
        c.circ(x, y, r.uniform(1.5, 6), (244, 240, 230, int(r.uniform(90, 190))))
    c.rect(0, 500, 256, 512, (160, 148, 126, 90)); c.grain(seed + 1, .07)
    return c.finish()

def board_paint_(seed=3):
    """A backer that has carried years of paper: ghost rectangles where sheets
    sat, paste scabs, scrapes, and grime along the bottom."""
    c = C_(512, 512, (198, 192, 178)); c.grad(0, 0, 512, 512, (206, 200, 186), (182, 174, 158))
    r = np.random.default_rng(seed)
    def soft(q):
        for _ in range(30):
            x, y, rad = r.uniform(0, 512), r.uniform(0, 512), r.uniform(24, 110)
            q.ell(x - rad, y - rad * .6, x + rad, y + rad * .6, ((226, 220, 204) if r.random() < .5 else (168, 160, 144)) + (int(r.uniform(18, 55)),))
        q.rect(0, 452, 512, 512, (96, 88, 76, 80))
    c.layer(soft, blur=8)
    for inset, col in ((16, (150, 142, 126, 130)), (27, (232, 226, 212, 110)), (10, (160, 150, 132, 90))):
        c.rect(inset, inset, 512 - inset + r.uniform(-8, 8), 512 - inset, outline=col, width=4)
    for _ in range(150):         # scabs of dried paste
        x, y = r.uniform(0, 512), r.uniform(0, 512); s = r.uniform(3, 20)
        c.poly([(x - s, y), (x - s * .3, y - s * .6), (x + s, y - s * .2), (x + s * .5, y + s * .7), (x - s * .6, y + s * .5)],
               (234, 228, 214, int(r.uniform(50, 160))))
    for _ in range(60):          # scraper marks
        x, y, a = r.uniform(0, 512), r.uniform(0, 512), r.uniform(0, 6.3); ln = r.uniform(16, 90)
        c.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], (158, 150, 134, int(r.uniform(50, 130))), r.uniform(1, 3))
    for _ in range(22):          # drips that ran down and stopped
        x, y, ln = r.uniform(0, 512), r.uniform(0, 380), r.uniform(30, 140)
        c.line([(x, y), (x + r.uniform(-4, 4), y + ln)], (238, 232, 218, int(r.uniform(60, 140))), r.uniform(2, 5))
        c.circ(x, y + ln, r.uniform(3, 6), (238, 232, 218, 150))
    c.grain(seed + 2, .08)
    return c.finish()

def paste_scabs_(c, box, n, seed, alpha=170):
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); s = r.uniform(3, 17)
        c.poly([(x - s, y), (x, y - s * .7), (x + s, y - s * .2), (x + s * .4, y + s * .8), (x - s * .6, y + s * .6)],
               (240, 234, 220, int(r.uniform(alpha * .35, alpha))))
    for _ in range(n // 2):
        x, y, ln = r.uniform(x0, x1), r.uniform(y0, y1 - 40), r.uniform(24, 110)
        c.line([(x, y), (x + r.uniform(-6, 6), y + ln)], (244, 240, 230, int(r.uniform(50, 130))), r.uniform(2, 6))
