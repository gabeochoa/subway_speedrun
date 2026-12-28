import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'black': ('/System/Library/Fonts/Supplemental/Arial Black.ttf', 0),
 'georgiai': ('/System/Library/Fonts/Supplemental/Georgia Italic.ttf', 0),
 'rockb': ('/System/Library/Fonts/Supplemental/Rockwell.ttc', 1),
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
ART={'flat_suitcase':(716,1024)}
def paint():
    c=C_(716,1024,(248,231,206)); c.grad(0,0,716,1024,(252,238,216),(238,216,182))
    # A leather suitcase with everything it really has: handle and mounts,
    # latches, a lock, straps and buckles, corner caps and stitching.
    c.ell(92,822,628,872,(120,88,70,120))
    for x in (288,394):      # handle mounts first, behind the case top
        c.rrect(x,338,x+34,388,6,(92,66,52)); c.circ(x+17,356,7,(206,170,104))
    c.rrect(292,292,424,368,30,None,(92,66,52),20)
    c.line([(312,300),(404,300)],(140,104,80),13)   # wrapped grip
    c.rrect(102,368,614,848,34,(128,72,58))
    c.rrect(102,368,614,402,30,(158,94,72))           # the lid catching the light
    c.rrect(102,368,614,848,34,None,(88,52,46),9)
    c.line([(112,414),(604,414)],(88,52,46),7)         # where the lid meets the body
    for x in range(128,600,18):                        # stitching
        c.line([(x,434),(x+9,434)],(226,196,150),4); c.line([(x,820),(x+9,820)],(226,196,150),4)
    for y in range(450,810,18):
        c.line([(128,y),(128,y+9)],(226,196,150),4); c.line([(588,y),(588,y+9)],(226,196,150),4)
    for x,y,sx,sy in ((102,368,1,1),(614,368,-1,1),(102,848,1,-1),(614,848,-1,-1)):   # metal corner caps
        c.poly([(x,y+sy*58),(x,y+sy*18),(x+sx*18,y),(x+sx*58,y),(x+sx*46,y+sy*46)],(176,164,150))
        c.circ(x+sx*24,y+sy*24,6,(92,88,84))
    for x in (196,486):      # straps, over the lid, with buckles and keepers
        c.rect(x,366,x+38,850,(76,54,50)); c.rect(x,366,x+8,850,(104,78,70))
        for y in range(390,840,20):
            c.line([(x+5,y),(x+5,y+10)],(214,182,138),3); c.line([(x+33,y),(x+33,y+10)],(214,182,138),3)
        c.rrect(x-7,452,x+45,516,8,None,(206,170,104),10)
        c.line([(x+19,484),(x+42,484)],(206,170,104),7)
        c.rect(x-4,532,x+42,552,(64,46,44))
        for y in (590,630,670): c.circ(x+19,y,6,(48,36,36))
    for x in (252,430):      # draw latches either side of the handle
        c.rrect(x,382,x+38,438,6,(196,162,102)); c.rrect(x+6,398,x+32,432,5,(150,118,76)); c.circ(x+19,392,5,(92,72,52))
    c.rrect(340,386,376,436,7,(196,162,102)); c.circ(358,408,9,(70,56,44)); c.rect(355,408,361,424,(70,56,44))  # the lock
    r=np.random.default_rng(7)
    for _ in range(26):      # scuffs in the leather
        x,y=r.uniform(140,580),r.uniform(450,810); c.arc(x-22,y-7,x+22,y+7,r.uniform(0,180),r.uniform(190,340),(104,62,52,110),4)
    stickers=[("PARIS",(238,146,122),270,520,-7),("OHIO",(132,196,228),452,560,6),("AGAIN",(226,170,220),356,650,-3),("HOME",(248,212,126),272,748,5),("LATE",(168,226,186),478,766,-8)]
    for s,col,x,y,ang in stickers:
        a=math.radians(ang); u,v=(math.cos(a),math.sin(a)),(-math.sin(a),math.cos(a))
        def P(dx,dy): return (x+dx*u[0]+dy*v[0],y+dx*u[1]+dy*v[1])
        c.poly([P(-68,-36),P(68,-36),P(68,36),P(-68,36)],(252,248,238))
        c.poly([P(-60,-29),P(60,-29),P(60,29),P(-60,29)],col)
        c.poly([P(38,29),P(60,29),P(60,8)],(252,248,238,220))   # a corner lifting
        c.rotated(x,y,s,'black',29,(58,54,76),-ang)
    c.textfit(358,96,"ONE SUITCASE",'rockb',84,680,(80,60,76),'mm')
    c.text(358,196,"She packed for a weekend and stayed a decade",'georgiai',31,(146,104,96),'mm')
    c.text(358,948,"MARLOWE THEATRE  ·  WEST 45TH STREET",'black',23,(96,78,76),'mm')
    c.grain(761,.04); c.printwear(761,amount=.4); return {'flat_suitcase':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.63          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_suitcase', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
