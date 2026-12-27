import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0),
 'hvm': ('/System/Library/Fonts/HelveticaNeue.ttc', 10), 'hvl': ('/System/Library/Fonts/HelveticaNeue.ttc', 7),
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
ART={'flat_nocturne_mattress':(716,1024)}
def paint():
    c=C_(716,1024,(18,32,74)); CREAM=(238,240,248)
    c.grad(0,0,716,1024,(12,24,64),(52,84,136))
    r=np.random.default_rng(3)
    for _ in range(320):
        x,y=r.uniform(0,716),r.uniform(0,700); s=r.uniform(.7,2.6)
        c.circ(x,y,s,(230,238,255,int(r.uniform(50,230))))
        if r.random()<.06: c.line([(x-9,y),(x+9,y)],(220,232,255,120),1.5); c.line([(x,y-9),(x,y+9)],(220,232,255,120),1.5)
    def glow(q): q.circ(556,168,96,(230,236,255,90))
    c.layer(glow,blur=18)
    c.circ(556,168,62,(238,240,246))
    for x,y,rad in ((530,142,14),(578,190,18),(548,196,9),(586,140,8)): c.circ(x,y,rad,(214,218,232))
    # far hills, then the city very far away and very quiet
    for y,col,amp in ((560,(30,54,102),36),(624,(24,44,88),28)):
        pts=[(x,y+amp*math.sin(x/130+y)+12*math.sin(x/47)) for x in range(-10,730,10)]; c.poly(pts+[(716,1024),(0,1024)],col)
    r=np.random.default_rng(6); x=18
    while x<300:
        w=r.uniform(14,34); h=r.uniform(22,74); c.rect(x,642-h,x+w,644,(16,32,70))
        for _ in range(7):
            if r.random()<.7: c.rect(x+r.uniform(3,w-6),642-h+r.uniform(5,h-8),x+r.uniform(6,w),0,(1,2,3)) if False else None
        for wx in np.arange(x+5,x+w-4,9):
            for wy in np.arange(650-h,636,12):
                if r.random()<.34: c.rect(wx,wy,wx+3,wy+5,(250,214,150))
        x+=w+3
    # the mattress is the landscape
    c.poly([(0,760),(120,716),(330,700),(560,712),(716,742),(716,1024),(0,1024)],(226,232,244))
    c.poly([(0,820),(180,786),(430,780),(716,812),(716,1024),(0,1024)],(196,208,232))
    for y in (856,916,978): # quilting
        for x in range(40,720,92):
            c.arc(x-46,y-22,x+46,y+26,8,172,(150,168,204,170),3)
            c.circ(x,y,5,(140,160,198))
    c.line([(0,820),(180,786),(430,780),(716,812)],(150,170,208),5)
    # a sleeper under a duvet, on a pillow, facing away
    c.rrect(392,650,546,716,30,(248,249,252))
    c.rrect(404,662,534,706,24,None,(206,216,236),3)
    c.circ(470,668,34,(46,38,44))      # hair on the pillow
    c.ell(428,646,512,700,(58,46,52))
    pts=[(470,700),(540,668),(640,676),(716,720),(716,806),(560,788),(470,776)]
    c.poly(pts,(70,104,168))
    c.poly([(470,700),(540,668),(600,674),(540,716),(480,736)],(96,132,196))
    for x in range(520,730,52): c.line([(x,690+18*math.sin(x/80)),(x-16,790)],(48,78,140,160),5)
    c.text(64,112,"Sleep like the",'hvl',58,CREAM,'lm')
    c.text(64,178,"city isn't there.",'hvl',58,CREAM,'lm')
    c.text(64,958,"NOCTURNE",'hvm',26,(24,44,88),'lm',track=6)
    c.text(652,958,"A hundred nights to change your mind.",'hv',17,(70,92,140),'rm')
    c.grain(29,.035); c.printwear(29)
    return {'flat_nocturne_mattress':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.63          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_nocturne_mattress', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
