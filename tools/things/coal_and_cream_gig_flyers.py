import math
# Gig flyers taped and pasted to a column, one over the other.
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0), 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'hvck': ('/System/Library/Fonts/HelveticaNeue.ttc', 9),
 'black': ('/System/Library/Fonts/Supplemental/Arial Black.ttf', 0),
 'impact': ('/System/Library/Fonts/Supplemental/Impact.ttf', 0),
 'din': ('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', 0),
 'type': ('/System/Library/Fonts/Supplemental/AmericanTypewriter.ttc', 2),
 'courier': ('/System/Library/Fonts/Supplemental/Courier New Bold.ttf', 0),
 'marker': ('/System/Library/Fonts/MarkerFelt.ttc', 1),
 'hand': ('/System/Library/Fonts/Noteworthy.ttc', 1),
 'bask': ('/System/Library/Fonts/Supplemental/Baskerville.ttc', 1),
 'baski': ('/System/Library/Fonts/Supplemental/Baskerville.ttc', 3),
 'futura': ('/System/Library/Fonts/Supplemental/Futura.ttc', 4),
 'copper': ('/System/Library/Fonts/Supplemental/Copperplate.ttc', 2),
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


# The flyers are one black pass on cheap coloured paper. That is the whole look:
# the paper is the colour, the printing is a photocopy a generation or two old,
# and the lines were cut out and stuck down by somebody in the band.
INK = (30, 26, 24, 255)
MAIN_ART, LETTER_ART, MINT_ART = (640, 992), (512, 662), (640, 518)

def inky(w, h):
    q = C_(w, h, alpha=True); q.d = ImageDraw.Draw(q.i); return q   # plain, so reversed type can knock out

def stretched(q, cx, y, s, kind, size, w, h=None, rot=0.0, fill=INK, track=0):
    """A line pulled to the width it has to fill, the way a copier enlarger does it."""
    back = len(fill) > 3 and fill[3] == 0
    t = C_(900, 260, alpha=True); t.text(450, 130, s, kind, size, (255, 255, 255, 255) if back else fill, 'mm', track=track)
    im = t.i.crop(t.i.getbbox())
    im = im.resize((int(w * S_), int((h or w * im.height / im.width / S_) * S_)), Image.LANCZOS)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    at = (int(cx * S_ - im.width / 2), int(y * S_ - im.height / 2))
    if back:   # reversed type knocks the toner out of the bar it sits in
        a = np.asarray(q.i).copy(); m = np.asarray(im)[..., 3].astype('f4') / 255
        y0, x0 = max(0, at[1]), max(0, at[0]); y1, x1 = min(a.shape[0], at[1] + im.height), min(a.shape[1], at[0] + im.width)
        a[y0:y1, x0:x1, 3] = (a[y0:y1, x0:x1, 3] * (1 - m[y0 - at[1]:y1 - at[1], x0 - at[0]:x1 - at[0]])).astype('u1')
        q.i = Image.fromarray(a, 'RGBA')
    else: q.i.paste(im, at, im)
    q.d = ImageDraw.Draw(q.i)

def rough_poly(q, pts, fill=INK, wob=2.0, seed=3):
    r = np.random.default_rng(seed); out = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]; n = max(2, int(math.dist(a, b) / 26))
        for k in range(n): out.append((a[0] + (b[0] - a[0]) * k / n + r.uniform(-wob, wob), a[1] + (b[1] - a[1]) * k / n + r.uniform(-wob, wob)))
    q.poly(out, fill)

def cut_letters(q, cx, y, s, size, seed=4, kinds=('impact', 'bask', 'din', 'courier', 'futura', 'type')):
    r = np.random.default_rng(seed); widths = []
    for i, ch in enumerate(s): widths.append(q.wide(ch if ch != ' ' else 'n', kinds[i % len(kinds)], size * r.uniform(.88, 1.08)) + 3)
    x = cx - sum(widths) / 2
    for i, (ch, w) in enumerate(zip(s, widths)):
        if ch != ' ': q.rotated(x + w / 2, y + r.uniform(-4, 4), ch, kinds[i % len(kinds)], size * r.uniform(.88, 1.1), INK, r.uniform(-5, 5))
        x += w
    q.d = ImageDraw.Draw(q.i)

def halftone(q, box, draw, cell=7):
    """A photograph after the copier has had it: dots, blown highlights, solids that fill in."""
    x0, y0, x1, y1 = box; t = C_(int(x1 - x0), int(y1 - y0), (238, 238, 238)); draw(t)
    a = np.asarray(t.finish().convert('L')).astype('f4')
    for j in range(0, a.shape[0], cell):
        for i in range(0, a.shape[1], cell):
            v = 1 - a[j:j + cell, i:i + cell].mean() / 255; v = min(1.0, max(0.0, (v - .10) * 1.35))
            if v > .04: q.circ(x0 + i + cell / 2 + (cell / 2 if (j // cell) % 2 else 0), y0 + j + cell / 2, cell * .62 * math.sqrt(v), INK)

def coloured(w, h, col, seed, age=0.0):
    c = C_(w, h, col)
    c.grad(0, 0, w, h, mix_(col, (255, 250, 238), .10 + age * .12), mix_(col, (120, 96, 76), .10 + age * .16))
    r = np.random.default_rng(seed)
    def soft(q):
        for _ in range(34):   # dye that never took evenly, and damp
            x, y, rad = r.uniform(0, w), r.uniform(0, h), r.uniform(24, 130)
            q.ell(x - rad, y - rad * .6, x + rad, y + rad * .6, ((255, 248, 230) if r.random() < .5 else (104, 86, 70)) + (int(r.uniform(10, 34 + age * 40)),))
        for _ in range(int(4 + age * 9)):   # thumb grime and station dust, worst low down
            x, y, rad = r.uniform(0, w), r.uniform(h * .45, h), r.uniform(12, 60)
            q.ell(x - rad, y - rad * .4, x + rad, y + rad * .4, (72, 60, 48, int(r.uniform(14, 46))))
        q.rect(0, h - 16, w, h, (80, 68, 54, int(34 + age * 60)))
    c.layer(soft, blur=7)
    for _ in range(500):   # fibres
        x, y, ln = r.uniform(0, w), r.uniform(0, h), r.uniform(3, 10)
        c.line([(x, y), (x + ln * r.uniform(-1, 1), y + ln * r.uniform(-.3, .3))], (255, 250, 240, int(r.uniform(18, 55))), 1)
    c.rect(0, 0, w, h, outline=(90, 74, 58, 90), width=3)
    return c

def photocopy(c, ink, seed, strength=1.0, rot=0.4, dx=0, dy=0):
    """Toner, not ink. Solids drop out in patches, fine lines break, and the blank
    paper picks up speckle. The whole sheet of art also sits a fraction of a degree
    crooked on the paper, because it did on the glass."""
    im = ink.i.rotate(rot, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.1))
    a = np.asarray(im).astype('f4'); h, w = a.shape[:2]; r = np.random.default_rng(seed)
    toner = noise(h // 4, w // 4, [(70, 1), (18, .7), (6, .5)], seed).repeat(4, 0).repeat(4, 1)[:h, :w]
    fine = r.random((h // 2, w // 2)).repeat(2, 0).repeat(2, 1)[:h, :w]
    keep = (.66 + .44 * toner) * strength
    keep = np.where(fine > .965, keep * .25, keep)          # pinholes in the solids
    a[..., 3] = np.clip(a[..., 3] * keep + (fine > .9986) * 190 * strength + (toner > .93) * (fine > .985) * 120, 0, 255)
    a[..., :3] = (32, 28, 26)
    im = Image.fromarray(a.astype('u1'), 'RGBA')
    c.i.paste(im, (int(dx * S_), int(dy * S_)), im); c.d = ImageDraw.Draw(c.i, 'RGBA')

def creases(c, lines, seed=2):
    r = np.random.default_rng(seed)
    for x0, y0, x1, y1, deep in lines:
        pts = [(x0 + (x1 - x0) * k / 14 + r.uniform(-3, 3), y0 + (y1 - y0) * k / 14 + r.uniform(-3, 3)) for k in range(15)]
        c.line(pts, (255, 250, 238, int(120 * deep)), 3)
        c.line([(x + 4, y + 2) for x, y in pts], (86, 70, 54, int(105 * deep)), 3)

def coal_():
    c = coloured(*MAIN_ART, (224, 156, 34), 21, .15); q = inky(*MAIN_ART)
    rough_poly(q, [(20, 18), (622, 24), (618, 974), (16, 968)], INK, 2.5, 5)
    q.rect(32, 30, 610, 962, (0, 0, 0, 0))   # knock the middle out of the pasted border
    q.text(320, 58, "SUNDAY AFTERNOON  ·  UNION SQUARE", 'type', 21, INK, 'mm')
    stretched(q, 318, 145, "COAL", 'impact', 170, 548, 136, rot=.7)
    q.circ(104, 282, 42, INK); q.text(104, 284, "&", 'baski', 58, (0, 0, 0, 0), 'mm')
    stretched(q, 368, 288, "CREAM", 'impact', 170, 456, 134, rot=-.5)
    # a record, cut out of black paper, with the skyline copied into it
    def disco(t):
        t.grad(0, 0, 360, 300, (226, 226, 226), (168, 168, 168)); r = np.random.default_rng(8)
        t.circ(72, 58, 40, (250, 250, 250))
        for _ in range(40): t.circ(r.uniform(0, 360), r.uniform(0, 150), r.uniform(2, 9), (205, 205, 205))
        x = -8
        while x < 370:
            w, h = r.uniform(18, 46), r.uniform(70, 190); t.rect(x, 300 - h, x + w, 300, (26, 26, 26))
            for _ in range(int(w * h / 260)):
                wx, wy = x + r.uniform(3, max(4, w - 9)), 300 - h + r.uniform(7, max(8, h - 16)); t.rect(wx, wy, wx + 5, wy + 7, (225, 225, 225))
            if r.random() < .4: t.rect(x + w / 2 - 2, 300 - h - 26, x + w / 2 + 2, 300 - h, (8, 8, 8))
            x += w + r.uniform(1, 7)
        
    halftone(q, (140, 368, 500, 668), disco, 6)
    q.rect(132, 360, 508, 676, outline=INK, width=7)
    q.circ(492, 650, 38, INK); q.text(492, 650, "LIVE", 'din', 26, (0, 0, 0, 0), 'mm')
    q.text(122, 724, "with", 'baski', 30, INK, 'mm')
    cut_letters(q, 356, 720, "SOFT STATIC", 48, 7)
    rough_poly(q, [(44, 762), (598, 756), (602, 836), (40, 842)], INK, 2, 9)
    stretched(q, 322, 798, "SUN JAN 18", 'din', 80, 430, 66, fill=(0, 0, 0, 0))
    q.text(320, 878, "THE LOW ROOM - ENTER ON 15TH", 'type', 25, INK, 'mm')
    q.text(320, 912, "doors at noon · brunch till 3 · $10 · cash only", 'courier', 20, INK, 'mm')
    q.text(320, 946, "ALL AGES   NO COVER BEFORE NOON   BRING YOUR OWN CHAIR", 'din', 19, INK, 'mm', track=1)
    photocopy(c, q, 31, .96, .35, 2, -2)
    # the date changed after the copies were made, so somebody fixed it in marker
    c.line([(438, 824), (548, 776)], (38, 34, 74, 215), 9); c.line([(440, 776), (546, 822)], (38, 34, 74, 190), 8)
    c.rotated(548, 744, "25th!", 'marker', 40, (38, 34, 74, 235), -7)
    creases(c, [(62, 0, 54, 992, .9), (578, 0, 586, 992, .9), (90, 880, 300, 992, .5), (500, 40, 610, 210, .35)], 6)
    c.grain(41, .045); return c.finish()

def tear_b(u):
    """How much of the blue sheet is left, in metres from its top, across its width.
    The tear runs down to the left and takes the date with it."""
    base = .240 - .078 * u
    return base + .006 * math.sin(u * 17 + 1) + .0035 * math.sin(u * 43 + 2) + .0016 * math.sin(u * 113)

def pigeons_():
    c = coloured(*LETTER_ART, (94, 136, 172), 23, .55); q = inky(*LETTER_ART)
    rough_poly(q, [(16, 14), (498, 20), (494, 74), (14, 68)], INK, 2, 11)
    stretched(q, 256, 44, "FRIDAY NIGHT", 'din', 50, 380, 44, fill=(0, 0, 0, 0))
    q.text(256, 112, "the", 'baski', 40, INK, 'mm')
    stretched(q, 252, 178, "FERAL", 'impact', 130, 452, 112, rot=-.8)
    stretched(q, 258, 276, "PIGEONS", 'impact', 130, 472, 110, rot=.6)
    def roof(t):
        t.grad(0, 0, 452, 190, (232, 232, 232), (178, 178, 178)); r = np.random.default_rng(14)
        t.rect(0, 148, 452, 190, (35, 35, 35)); t.line([(0, 128), (452, 112)], (25, 25, 25), 5)
        for i in range(7):   # pigeons on a wire, all of them looking at you
            x, y, s = 48 + i * 60 + r.uniform(-7, 7), 126 - i * 2 + r.uniform(-3, 3), r.uniform(1.15, 1.6)
            t.ell(x - 17 * s, y - 34 * s, x + 19 * s, y - 4 * s, (28, 28, 28)); t.circ(x + 16 * s, y - 40 * s, 10 * s, (20, 20, 20))
            t.poly([(x + 24 * s, y - 42 * s), (x + 36 * s, y - 38 * s), (x + 24 * s, y - 34 * s)], (20, 20, 20))
            t.poly([(x - 14 * s, y - 16 * s), (x - 40 * s, y - 26 * s), (x - 36 * s, y - 4 * s)], (40, 40, 40))
            t.line([(x, y - 6 * s), (x, y + 4)], (20, 20, 20), 3)
    halftone(q, (30, 342, 482, 532), roof, 6)
    q.text(256, 566, "with MOON RENTAL", 'type', 26, INK, 'mm')
    stretched(q, 256, 618, "FRI DEC 12", 'din', 80, 400, 70)
    q.text(256, 650, "the tunnel club · 3rd av · $12", 'courier', 18, INK, 'mm')
    photocopy(c, q, 37, .78, -.5, -3, 3)
    # the feathered white rim a fresh tear leaves in cheap paper
    pts, back = [], []
    for k in range(81):
        u = k / 80; y = tear_b(u) / .279 * LETTER_ART[1]
        pts.append((u * LETTER_ART[0], y)); back.append((u * LETTER_ART[0], y - 5 - 3 * abs(math.sin(u * 39))))
    c.poly(back + pts[::-1], (236, 233, 224, 238))
    r = np.random.default_rng(19)
    for _ in range(160):
        u = r.random(); y = tear_b(u) / .279 * LETTER_ART[1]
        c.line([(u * 512, y - r.uniform(0, 9)), (u * 512 + r.uniform(-5, 5), y + r.uniform(0, 4))], (244, 242, 236, 220), 1.5)
    creases(c, [(40, 300, 190, 470, .55), (430, 90, 360, 280, .4)], 8)
    c.grain(43, .055); return c.finish()

def moon_():
    c = coloured(*LETTER_ART, (212, 108, 82), 27, .8); q = inky(*LETTER_ART)
    q.text(256, 44, "·  ONE NIGHT  ·", 'copper', 20, INK, 'mm', track=3)
    stretched(q, 250, 122, "MOON", 'bask', 120, 400, 104, rot=.5)
    stretched(q, 262, 212, "RENTAL", 'bask', 120, 438, 100, rot=-.4)
    def sky(t):
        t.rect(0, 0, 420, 238, (24, 24, 24)); r = np.random.default_rng(17)
        for _ in range(220): t.circ(r.uniform(0, 420), r.uniform(0, 238), r.uniform(1, 3.4), (240, 240, 240))
        t.circ(252, 108, 82, (238, 238, 238)); t.circ(214, 88, 76, (24, 24, 24))
        for _ in range(26): t.circ(r.uniform(262, 330), r.uniform(40, 180), r.uniform(2, 7), (190, 190, 190))
        t.poly([(0, 238), (0, 196), (90, 182), (180, 204), (290, 178), (420, 200), (420, 238)], (8, 8, 8))
        for i in range(7):
            x = 30 + i * 56; t.line([(x, 202), (x, 168)], (235, 235, 235), 3); t.circ(x, 164, 6, (240, 240, 240))
    halftone(q, (46, 272, 466, 510), sky, 6)
    q.text(256, 540, "songs for the ride home", 'baski', 27, INK, 'mm')
    rough_poly(q, [(38, 572), (476, 566), (478, 622), (36, 628)], INK, 2, 13)
    stretched(q, 256, 598, "SAT DEC 20", 'din', 56, 330, 46, fill=(0, 0, 0, 0))
    q.text(256, 646, "harper hall · doors 8 · $8", 'courier', 18, INK, 'mm')
    photocopy(c, q, 39, .66, .6, 3, 2)
    def dull(t): t.rect(0, 0, 512, 662, (226, 214, 196, 52))
    c.layer(dull)
    creases(c, [(70, 0, 130, 662, .5), (470, 420, 350, 662, .6), (0, 520, 180, 600, .35)], 10)
    c.grain(47, .06); return c.finish()

def drummer_():
    c = coloured(*MINT_ART, (108, 174, 130), 29, .25); q = inky(*MINT_ART)
    q.text(320, 62, "DRUMMER WANTED", 'hvck', 58, INK, 'mm')
    q.line([(70, 104), (574, 98)], INK, 5); q.line([(74, 114), (570, 110)], INK, 2)
    q.text(320, 152, "we practice two stops from here,", 'courier', 24, INK, 'mm')
    q.text(320, 192, "tuesdays and thursdays. loud is fine.", 'courier', 24, INK, 'mm')
    q.text(320, 232, "late is not. we have a kit and songs.", 'courier', 24, INK, 'mm')
    q.text(320, 282, "- the coal & cream people, ask for Mara", 'hand', 27, INK, 'mm')
    for i in range(9):   # the tabs, cut by hand so none of them match
        x = 8 + i * 70
        q.line([(x, 400), (x + (3 if i % 2 else -2), 518)], INK, 2)
        t = C_(240, 60, alpha=True); t.text(120, 30, "555-0147", 'courier', 24, INK, 'mm')
        im = t.i.crop(t.i.getbbox()).rotate(-90, expand=True, resample=Image.BICUBIC)
        q.i.paste(im, (int((x + 35) * S_ - im.width / 2), int(458 * S_ - im.height / 2)), im); q.d = ImageDraw.Draw(q.i, 'RGBA')
    photocopy(c, q, 53, .9, -.3, 0, 2)
    c.rotated(528, 330, "please!", 'marker', 34, (40, 36, 76, 225), -6)
    c.grain(59, .05); return c.finish()

def scraps_():
    """What older sheets leave behind: a corner still taped up, a strip of somebody's
    date, paste where a sheet was pulled off."""
    c = coloured(256, 256, (226, 218, 198), 61, .9); q = inky(256, 256)
    rough_poly(q, [(0, 0), (256, 6), (250, 70), (4, 64)], INK, 3, 15)
    q.text(128, 36, "SAT", 'impact', 54, (0, 0, 0, 0), 'mm')
    q.text(120, 120, "doors 8", 'courier', 26, INK, 'mm'); q.text(140, 178, "$5", 'impact', 64, INK, 'mm')
    q.text(128, 232, "· all ages ·", 'type', 18, INK, 'mm')
    photocopy(c, q, 67, .6, 2)
    c.grain(71, .07); return c.finish()

def tape_():
    """Clear packing tape. It is mostly the wrinkles and the dirt along its edges."""
    c = C_(256, 128, alpha=True); r = np.random.default_rng(73)
    c.rect(0, 4, 256, 124, (219, 211, 190, 40))
    def soft(q):
        for _ in range(26):
            x, y, rad = r.uniform(0, 256), r.uniform(0, 128), r.uniform(10, 52)
            q.ell(x - rad, y - rad * .35, x + rad, y + rad * .35, ((246, 242, 228) if r.random() < .6 else (150, 134, 108)) + (int(r.uniform(12, 38)),))
    c.layer(soft, blur=4)
    for _ in range(34):   # wrinkles run across a strip, and a few run its length
        x = r.uniform(0, 256); a = r.uniform(-16, 16)
        c.line([(x, 2), (x + a, 126)], (250, 247, 236, int(r.uniform(35, 80))), r.uniform(1, 3))
        c.line([(x + 3, 2), (x + a + 3, 126)], (140, 126, 102, int(r.uniform(18, 48))), 1.5)
    for _ in range(16):
        y = r.uniform(6, 122); c.line([(0, y), (256, y + r.uniform(-8, 8))], (248, 245, 234, int(r.uniform(30, 90))), 2)
    for _ in range(110):   # grit stuck to the exposed edges
        x = r.uniform(0, 256); y = r.choice([r.uniform(0, 12), r.uniform(116, 128), r.uniform(0, 128)])
        c.circ(x, y, r.uniform(.6, 2.4), (72, 62, 50, int(r.uniform(60, 190))))
    c.rect(0, 0, 256, 5, (250, 247, 238, 85)); c.rect(0, 123, 256, 128, (120, 106, 86, 70))
    return c.finish()

def shadow_():
    c = C_(128, 128, alpha=True)
    def soft(q): q.rect(10, 10, 118, 118, (34, 28, 24, 185))
    c.layer(soft, blur=7); return c.finish()

def paint():
    return {'soft_gig_coal': sheet_(coal_()), 'soft_gig_pigeons': sheet_(pigeons_()),
            'soft_gig_moon': sheet_(moon_()), 'soft_gig_drummer': sheet_(drummer_()),
            'soft_gig_scrap': scraps_(), 'soft_gig_back': paper_back_(5),
            'decal_gig_tape': tape_(), 'decal_gig_shadow': shadow_()}

FLOOR = False
# The column is a steel I column turned in plan, and its flange face is only 0.24 m
# wide with a seam down the middle. The placement sits on that face and looks the
# way it looks. A letter sheet fits it with a centimetre to spare. The tabloid in
# the middle does not, so its edges crease at the edge of the flange and fold back
# round it, which is what a sheet that is too big for a pole does.
FLANGE = .119

def sm_(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
def arc_(q, ang):
    if q <= 0: return q, 0.0
    n = max(6, int(q / .005) + 1); a = o = 0.0
    for i in range(n):
        t = ang(q * (i + .5) / n); a += math.cos(t) * q / n; o += math.sin(t) * q / n
    return a, o

def sheet_mesh_(m, pt, uvpt, nx, ny, front, back='soft_gig_back', thick=.0012):
    """Real paper: a grid following pt(u, v), the printed front, the pale back, and
    edge strips joining them. Shading is smooth, from the shape itself."""
    def sub(a, b): return tuple(a[i] - b[i] for i in range(3))
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    us = [i / nx for i in range(nx + 1)]; vs = [j / ny for j in range(ny + 1)]
    F, N = [], []
    for v in vs:
        row, nrow = [], []
        for u in us:
            p = pt(u, v); e = .006
            u0, u1 = max(0.0, u - e), min(1.0, u + e); v0, v1 = max(0.0, v - e), min(1.0, v + e)
            tu, tv = sub(pt(u1, v), pt(u0, v)), sub(pt(u, v1), pt(u, v0))
            n = cross(tv, tu); ln = math.sqrt(sum(c * c for c in n)) or 1.0
            row.append(p); nrow.append(tuple(c / ln for c in n))
        F.append(row); N.append(nrow)
    B = [[tuple(F[j][i][k] - N[j][i][k] * thick for k in range(3)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            c = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
            m.poly([F[b][a] for a, b in c], front, [uvpt(us[a], vs[b]) for a, b in c], [N[b][a] for a, b in c])
            c = c[::-1]
            m.poly([B[b][a] for a, b in c], back, [(us[a], vs[b]) for a, b in c], [tuple(-x for x in N[b][a]) for a, b in c])
    def edge(p, q, flip):
        pts = [F[p[1]][p[0]], F[q[1]][q[0]], B[q[1]][q[0]], B[p[1]][p[0]]]
        uv = [(us[p[0]], .5), (us[q[0]], .5), (us[q[0]], .54), (us[p[0]], .54)]
        m.poly(pts[::-1] if flip else pts, back, uv[::-1] if flip else uv)
    for i in range(nx): edge((i, 0), (i + 1, 0), False); edge((i, ny), (i + 1, ny), True)
    for j in range(ny): edge((0, j), (0, j + 1), True); edge((nx, j), (nx, j + 1), False)

def S(w, h, cx, top, tilt, off, mat, art, **kw):
    d = dict(w=w, h=h, cx=cx, top=top, tilt=tilt, off=off, mat=mat, art=art, spots=(), lifts=(), curls=(), belly=.004, extra=None, uvr=(0, 0, 1, 1))
    d.update(kw); return d

def point(s, a, b, steel=0.0, steel_off=.0013):
    """Paper coordinates to the column. a runs across the sheet from its middle, b
    runs down from its top, and the sheet is only flat where something holds it."""
    w, h = s['w'], s['h']; u, v = a / w + .5, b / h
    off = s['off'] + s['belly'] * (max(0.0, math.sin(math.pi * min(1, max(0, u)))) * max(0.0, math.sin(math.pi * min(1, max(0, v))))) ** .7
    off += sum(amp * math.exp(-(((a - x) / r) ** 2 + ((b - y) / (r * .75)) ** 2)) for x, y, r, amp in s['spots'])
    off += .0016 * math.sin(a * 91 + b * 37) * math.sin(b * 63)      # it was in a bag, then in the rain
    if s['extra']: off += s['extra'](a, b, w, h)
    for edge, amp, reach, lean in s['curls']:
        t = sm_((b - (h - reach)) / reach) if edge == 'b' else sm_((reach - b) / reach) if edge == 't' else sm_((abs(a) - (w / 2 - reach)) / reach)
        off += amp * t * t * (1 - lean / 2 + lean * (u if edge in 'bt' else v))
        if edge == 'b': b -= amp * .45 * t * t
    for sa, cb, la, lb, deg, turn in s['lifts']:
        C = (sa * w / 2, cb); A = (C[0] - sa * la, cb); B = (C[0], cb + (lb if cb == 0 else -lb))
        e = (B[0] - A[0], B[1] - A[1]); ln = math.hypot(*e); e = (e[0] / ln, e[1] / ln); n = (-e[1], e[0])
        if (C[0] - A[0]) * n[0] + (C[1] - A[1]) * n[1] < 0: n = (-n[0], -n[1])
        q = (a - A[0]) * n[0] + (b - A[1]) * n[1]; along = (a - A[0]) * e[0] + (b - A[1]) * e[1]; t = min(1.0, max(0.0, along / ln))
        if q > 0:
            # A diagonal hinge, then a curve that tightens toward the tip. One side has
            # always lifted further than the other, so the corner twists a little.
            got, out = arc_(q, lambda z: math.radians(deg + 14 * t) * (1 - math.exp(-z / .012)) + turn * (2.2 * z + 26 * z * z))
            out += .004 * math.sin(t * 13 + q * 24) * sm_(q / .04)
            a, b = a - n[0] * (q - got), b - n[1] * (q - got); off += out
    off = off * (1 - steel) + steel_off * steel
    t = math.radians(s['tilt']); down = b - h / 2
    x = s['cx'] + a * math.cos(t) - down * math.sin(t)
    up = s['top'] - h / 2 - a * math.sin(t) - down * math.cos(t)
    d = -off
    if abs(x) > FLANGE:   # too wide for the flange, so it creases there and folds back round the steel
        ex = abs(x) - FLANGE; k = min(1.0, max(0.0, 1 - (off - .014) / .030))
        got, back = arc_(ex, lambda z: math.radians(80) * (1 - math.exp(-z / .007)))
        x = math.copysign(FLANGE + ex * (1 - k) + got * k, x); d += back * k
    return (x, d, up)

def sheet(m, s, nx=32, ny=40, a0=None, a1=None, b0=0.0, b1=None, bmax=None, thick=.0012):
    w, h = s['w'], s['h']; a0 = -w / 2 if a0 is None else a0; a1 = w / 2 if a1 is None else a1; b1 = h if b1 is None else b1
    def ab(u, v):
        a = a0 + (a1 - a0) * u
        return a, b0 + ((bmax(a / w + .5) if bmax else b1) - b0) * v
    r = uv_(*s['art']); z = s['uvr']
    def uvpt(u, v):
        a, b = ab(u, v); uu, vv = a / w + .5, b / h
        return (r[2] * (z[0] + uu * (z[2] - z[0])), r[3] * (z[1] + vv * (z[3] - z[1])))
    sheet_mesh_(m, lambda u, v: point(s, *ab(u, v)), uvpt, nx, ny, s['mat'], thick=thick)

def shadow(m, s, off, down=.009, grow=.010, b1=None, bmax=None):
    """The contact shadow under a sheet. The baked light only samples polygon corners,
    so paper a centimetre off the steel gets none of this by itself."""
    t = dict(s, off=off, spots=(), lifts=(), curls=(), belly=0, extra=None, top=s['top'] - down + grow, cx=s['cx'] + .004,
             w=s['w'] + 2 * grow, h=s['h'] + 2 * grow)
    nx, ny = 10, 12
    def pt(u, v):
        a = -t['w'] / 2 + t['w'] * u
        top = bmax(u) + 2 * grow if bmax else (b1 + grow if b1 else t['h'])
        return point(t, a, top * v)
    for j in range(ny):
        for i in range(nx):
            c = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
            m.poly([pt(a / nx, b / ny) for a, b in c], 'decal_gig_shadow', [(a / nx, b / ny) for a, b in c])

def tape(m, s, p0, p1, width=.037, loose=0.0, steel_off=.0013, seed=0):
    """One strip of clear tape, in the sheet's own coordinates, so it follows the paper
    where it is on paper and flattens onto the steel where it runs off the edge."""
    e = (p1[0] - p0[0], p1[1] - p0[1]); ln = math.hypot(*e); e = (e[0] / ln, e[1] / ln); n = (-e[1], e[0])
    def pt(u, v):
        a = p0[0] + (p1[0] - p0[0]) * u + n[0] * (v - .5) * width + .002 * math.sin(u * 19 + seed)
        b = p0[1] + (p1[1] - p0[1]) * u + n[1] * (v - .5) * width
        out = max(0.0, abs(a) - s['w'] / 2, -b, b - s['h'])
        x, d, up = point(s, a, b, steel=sm_(out / .018), steel_off=steel_off)
        d -= .0018 + loose * sm_((u - .68) / .32) ** 2 + .0012 * math.sin(u * 43 + seed * 3 + v * 5)
        return (x, d, up - loose * .35 * sm_((u - .68) / .32) ** 2)
    for j in range(4):
        for i in range(16):
            c = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
            m.poly([pt(a / 16, b / 4) for a, b in c], 'decal_gig_tape', [(a / 16, b / 4) for a, b in c])

def build(m):
    moon = S(.216, .279, .014, 1.372, -2.6, .0035, 'soft_gig_moon', LETTER_ART, belly=.005,
             spots=((-0.05, .09, .07, .005), (.06, .19, .06, .006), (-0.02, .25, .036, .004)),
             lifts=((1, .279, .070, .080, 15, .7),), curls=(('b', .010, .06, -.4), ('s', .008, .035, .3)))
    coal = S(.279, .432, -.004, 1.778, 1.8, .008, 'soft_gig_coal', MAIN_ART, belly=.009,
             spots=((-0.07, .12, .08, .006), (.07, .24, .07, .007), (-0.03, .34, .09, .005), (.09, .06, .036, .004)),
             lifts=((-1, .432, .082, .095, 17, .75),), curls=(('b', .008, .07, -.7), ('t', .005, .04, .4)))
    pigeons = S(.216, .279, -.015, 1.992, -1.7, .004, 'soft_gig_pigeons', LETTER_ART, belly=.004,
                spots=((-0.05, .07, .06, .004), (.05, .15, .055, .005)),
                lifts=((1, 0, .060, .070, 18, .7),),
                extra=lambda a, b, w, h: .030 * sm_((b - .085) / .11) ** 2 * (1.15 - (a / w + .5) * .5) + .006 * sm_((b - .15) / .06) * math.sin(a * 55))
    drummer = S(.216, .175, -.010, 1.158, 2.4, .010, 'soft_gig_drummer', MINT_ART, belly=.006,
                spots=((-0.05, .06, .06, .005), (.06, .10, .036, .004)), curls=(('t', .006, .035, -.3),))
    scrap_b = S(.098, .036, .058, .972, -5, .0025, 'soft_gig_scrap', (256, 256), belly=.002, uvr=(.08, .48, .96, .86),
                lifts=((-1, .036, .04, .035, 18, .8),))

    shadow(m, moon, .0012); sheet(m, moon, 24, 30)
    sheet(m, scrap_b, 14, 8)
    shadow(m, coal, .0052); sheet(m, coal, 32, 40)
    shadow(m, pigeons, .010, down=.012, bmax=tear_b); sheet(m, pigeons, 28, 26, bmax=tear_b)
    shadow(m, drummer, .006, b1=.138); sheet(m, drummer, 26, 18, b1=.137)
    # the tear off tabs. Three went, and the rest curl at their own angles.
    for i in range(8):
        a0 = -.216 / 2 + .004 + i * .0262
        if i in (2, 5, 6):
            sheet(m, drummer, 4, 2, a0=a0, a1=a0 + .023, b0=.137, b1=.143 + .004 * (i % 3), thick=.001); continue
        t = dict(drummer, curls=(('b', .016 + .014 * ((i * 37) % 5) / 4, .045, .2),),
                 extra=lambda a, b, w, h, i=i: (.006 + .010 * ((i * 53) % 4) / 3) * sm_((b - .137) / .038) ** 2 + .004 * sm_((b - .137) / .038) * math.sin(a * 210 + i))
        sheet(m, t, 5, 8, a0=a0, a1=a0 + .0235, b0=.137, b1=.175, thick=.001)

    tape(m, moon, (.082, .13), (.145, .165), .036, seed=1)                    # the strip that is still holding it
    tape(m, coal, (-.172, .062), (-.078, -.034), .036, seed=3)
    tape(m, coal, (.082, -.036), (.174, .058), .036, seed=4)
    tape(m, coal, (-.178, .205), (-.102, .228), .036, loose=.018, seed=5)     # this one has given up at the outer end
    tape(m, coal, (.098, .378), (.122, .472), .036, steel_off=.0052, seed=6)
    tape(m, pigeons, (-.028, -.040), (.004, .052), .036, seed=8)
    tape(m, pigeons, (-.140, .048), (-.062, -.026), .036, seed=9)
    tape(m, drummer, (-.082, -.032), (-.068, .045), .036, steel_off=.0052, seed=11)
    tape(m, drummer, (.070, -.030), (.088, .042), .036, steel_off=.0052, seed=12)
