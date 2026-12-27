import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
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
ART={'shiny_no_smoking':(700,1024)}
def paint():
    c=C_(700,1024,(238,234,222)); INK=(28,34,64); RED=(178,40,36)
    c.rrect(18,18,682,1006,40,None,INK,9); c.rrect(42,42,658,982,28,None,INK,2.5)
    c.text(350,128,"NO",'hvb',86,INK,'mm',track=8)
    rows=[("SMOKING",'cig'),("LITTERING",'litter'),("RADIO PLAYING",'radio')]
    y=280
    for label,kind in rows:
        cx=190
        if kind=='cig':
            c.line([(92,y+26),(258,y-34)],(250,250,248),26); c.line([(234,y-26),(272,y-40)],(226,120,50),26)
            for k in range(3):
                pts=[(268+k*16+10*math.sin(yy/16+k),yy) for yy in range(y-50,y-132,-8)]; c.line(pts,(150,150,156,180),6)
        elif kind=='litter':
            c.poly([(130,y-70),(210,y-70),(196,y+46),(144,y+46)],(90,100,120))
            c.poly([(226,y+30),(272,y+6),(292,y+52),(240,y+74)],(200,190,170))
            c.circ(112,y+60,24,(200,190,170)); c.circ(150,y+78,16,(170,160,144))
        else:
            c.rrect(96,y-46,282,y+56,16,(44,48,70)); c.circ(150,y+6,36,(210,214,228)); c.circ(150,y+6,20,(90,100,140))
            c.rect(204,y-26,262,y-4,(240,206,140))
            for hx in (216,246): c.circ(hx,y+30,13,(210,214,228))
            c.line([(250,y-46),(330,y-122)],INK,6); c.circ(334,y-126,8,INK)
            for k in range(3): c.arc(282+k*20,y-70-k*8,330+k*20,y+10+k*8,300,60,RED,6)
        c.circ(cx+10,y,104,None,RED,20); c.line([(cx-64,y+74),(cx+84,y-74)],RED,20)
        c.textfit(500,y,label,'hvb',42,330,INK,'mm')
        y+=264
    c.text(350,950,"IN THE STATION OR ON THE TRAIN",'hvb',16,INK,'mm',track=2.4)
    # enamel chips and rust bleeding from the screws
    r=np.random.default_rng(5)
    for x,y in ((52,52),(648,52),(52,972),(648,972)):
        def rust(q,x=x,y=y):
            q.circ(x,y,26,(140,84,44,150)); q.poly([(x-9,y),(x+11,y),(x+4,y+110 if y<500 else y+30),(x-4,y+110 if y<500 else y+30)],(150,92,50,80))
        c.layer(rust,blur=5); c.circ(x,y,15,(120,116,112)); c.line([(x-9,y-7),(x+9,y+7)],(70,66,62),5)
    for _ in range(46):
        x,y=r.uniform(20,680),r.choice([r.uniform(14,60),r.uniform(960,1010),r.uniform(14,1010)])
        if 60<y<960: x=r.choice([r.uniform(14,54),r.uniform(646,686)])
        s=r.uniform(3,13); c.poly([(x+s*math.cos(a),y+s*.7*math.sin(a)) for a in (0,1.2,2.4,3.6,4.8,5.8)],(96,92,88))
    c.grain(103,.055)
    return {'shiny_no_smoking':sheet_(c.finish())}

FLOOR = False
# An enamel plate screwed to the wall, with a rolled edge and four screws.
def build(m):
    w, h, b = 0.42, 0.61, 1.28
    m.box(-w/2,w/2,-.018,0,b,b+h,'car_dark',scale=.4)
    m.front(-.021,-w/2+.006,w/2-.006,b+.006,b+h-.006,'shiny_no_smoking',uv_(700,1024),-1)
    for x in (-w/2+.028,w/2-.028):
        for hh in (b+.028,b+h-.028): tube(m,(x,-.026,hh),'d',.009,.006,'steel',10)
