import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0), 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'hvm': ('/System/Library/Fonts/HelveticaNeue.ttc', 10),
 'black': ('/System/Library/Fonts/Supplemental/Arial Black.ttf', 0),
 'timesb': ('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 0),
 'georgiai': ('/System/Library/Fonts/Supplemental/Georgia Italic.ttf', 0),
 'bradley': ('/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf', 0),
 'copper': ('/System/Library/Fonts/Supplemental/Copperplate.ttc', 1),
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
ART={f'flat_ads70_{k}':(640,1024) for k in range(3)}
def old_(c,seed):
    r=np.random.default_rng(seed)
    img=np.asarray(c.i).astype('f4'); h,w=img.shape[:2]
    img=img*.78+np.array([214,196,158])*.22
    n=noise(h//2,w//2,[(70,1),(15,.6)],seed).repeat(2,0).repeat(2,1)[:h,:w]
    img*=(0.82+0.28*n)[...,None]
    c.i=Image.fromarray(np.clip(img,0,255).astype('u1')); c.d=ImageDraw.Draw(c.i,'RGBA')
    for _ in range(26): # water stains and tape ghosts
        x,y=r.uniform(0,640),r.uniform(0,1024); rad=r.uniform(12,80)
        c.ell(x-rad,y-rad*.5,x+rad,y+rad*.5,(150,122,86,int(r.uniform(18,70))))
    c.poly([(0,1024),(150,1024),(0,880)],(232,224,204))  # a corner gone
    c.grain(seed,.07)
def paint():
    out={}
    c=C_(640,1024,(232,120,44))
    for k in range(7): c.circ(320,560,330-k*44,(246,190,70) if k%2 else (206,74,44))
    c.text(320,150,"FLY",'black',150,(250,240,220),'mm')
    c.text(320,252,"to somewhere warm",'bradley',46,(90,36,30),'mm')
    # a jet, very 1972
    c.poly([(70,610),(300,520),(520,500),(586,528),(520,566),(250,646),(96,664)],(250,248,244))
    c.poly([(96,664),(150,540),(210,540),(190,640)],(206,74,44))
    c.poly([(300,600),(410,690),(470,684),(380,576)],(226,226,232))
    for x in range(220,540,26): c.circ(x,552-(x-220)*.08,7,(50,80,120))
    c.text(320,880,"HARBOR AIR",'hvb',38,(250,240,220),'mm',track=5)
    c.text(320,940,"Daily from the big airport  ·  $79 each way",'hv',19,(120,50,36),'mm')
    old_(c,231); out['flat_ads70_0']=sheet_(c.finish())
    c=C_(640,1024,(36,84,72))
    c.text(70,140,"A cigarette",'georgiai',58,(240,232,208),'lm')
    c.text(70,212,"is a pause.",'georgiai',58,(240,232,208),'lm')
    c.rrect(180,360,470,820,10,(240,232,208)); c.rect(180,360,470,470,(178,52,44))
    c.text(325,416,"HARBOR",'copper',38,(240,232,208),'mm',track=3)
    c.circ(325,610,86,None,(178,52,44),7); c.text(325,610,"H",'timesb',110,(178,52,44),'mm')
    c.text(325,778,"FILTER  ·  20",'hvm',17,(120,110,100),'mm',track=2)
    for k in range(4):
        x=470+k*24; c.line([(x,820),(x+70,330)],(250,248,242),17); c.line([(x+56,430),(x+70,330)],(226,190,140),17)
    c.text(320,950,"Twenty fine cigarettes, in the soft pack.",'hv',14,(190,210,200),'mm')
    old_(c,233); out['flat_ads70_1']=sheet_(c.finish())
    c=C_(640,1024,(240,228,200))
    c.text(320,130,"COLOR TV!",'black',86,(40,50,90),'mm')
    c.rrect(70,260,570,700,36,(96,74,60))
    c.rrect(100,292,470,668,60,(60,120,150))
    for k,col in enumerate(((250,210,80),(220,90,70),(90,180,120),(80,140,220))): c.rect(100+k*93,292,193+k*93,668,col)
    c.circ(285,480,92,(250,244,230)); c.text(285,480,"25\"",'black',64,(40,50,90),'mm')
    for y in (350,450,550): c.circ(522,y,26,(220,206,190)); c.line([(522,y),(540,y-16)],(90,80,76),7)
    c.line([(180,260),(90,120)],(90,90,100),7); c.line([(180,260),(300,110)],(90,90,100),7)
    c.text(320,800,"$399.95",'black',76,(196,64,48),'mm')
    c.text(320,888,"No money down. Delivered in a week.",'hv',21,(110,100,92),'mm')
    c.text(320,956,"FOURTEENTH STREET APPLIANCE",'hvb',18,(40,50,90),'mm',track=2)
    old_(c,239); out['flat_ads70_2']=sheet_(c.finish())
    return out
FLOOR=False
def frame_(k):
    def build(m):
        w,h,b,r=.72,1.15,.78,.035
        m.box(-w/2-r,w/2+r,-.045,0,b-r,b+h+r,'dark',scale=.5)
        m.front(-.052,-w/2,w/2,b,b+h,f'flat_ads70_{k}',uv_(640,1024),-1)
        for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
            m.box(x0,x1,-.064,-.04,h0,h1,'steel',scale=.3)
    return build
def build(m): frame_(0)(m)
PIECES={'ads70_smokes':frame_(1),'ads70_television':frame_(2)}
