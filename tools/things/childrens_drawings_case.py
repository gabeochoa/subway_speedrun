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
ART={'flat_childrens_case':(1024,760)}
def crayon_(q,fn,col,w=6):
    fn(q,col,w)
def kid_(kind):
    q=C_(300,220,(250,248,240)); r=np.random.default_rng(kind*7+3)
    def scribble(x0,y0,x1,y1,col,n=40):
        for _ in range(n):
            y=r.uniform(y0,y1); q.line([(r.uniform(x0,x0+20),y),(r.uniform(x1-30,x1),y+r.uniform(-8,8))],(*col,150),5)
    if kind==0: # the train, very long
        scribble(10,10,290,70,(120,180,230),24)
        q.rrect(18,92,282,176,10,None,(60,60,80),7)
        for x in range(38,270,42): q.rrect(x,108,x+30,142,5,(250,220,130)); q.circ(x+15,132,9,(222,188,160))
        q.circ(262,82,22,(167,169,172)); q.text(262,83,"L",'hvb',26,(255,255,255),'mm')
        for x in (60,120,210,258): q.circ(x,186,15,(40,40,50))
        q.line([(0,204),(300,200)],(90,80,70),7)
    elif kind==1: # my family at the station
        scribble(0,170,300,220,(180,180,186),20)
        for x,h,col in ((70,130,(200,60,60)),(140,150,(50,90,180)),(205,92,(240,180,50)),(252,70,(70,170,110))):
            q.circ(x,190-h,20,(255,226,196)); q.arc(x-20,170-h,x+20,210-h,180,360,(70,50,40),9)
            q.line([(x,212-h),(x,190-h+56)],col,12); q.line([(x,190-h+56),(x-24,202)],(50,50,90),9); q.line([(x,190-h+56),(x+24,202)],(50,50,90),9)
            q.line([(x,222-h),(x-36,246-h)],col,8); q.line([(x,222-h),(x+36,246-h)],col,8)
            q.circ(x-7,188-h,3,(30,30,36)); q.circ(x+7,188-h,3,(30,30,36)); q.arc(x-10,184-h,x+10,202-h,20,160,(30,30,36),3)
        q.circ(268,36,26,(250,206,60))
    elif kind==2: # a rat, heroic
        q.ell(60,96,240,190,(150,150,160)); q.poly([(220,110),(292,140),(224,178)],(170,168,178))
        q.circ(218,96,26,(150,150,160)); q.circ(218,96,14,(240,190,190)); q.circ(248,132,7,(20,20,26)); q.circ(288,142,7,(230,130,140))
        q.line([(64,160),(6,120),(16,72)],(230,170,170),9)
        for x in (100,190): q.line([(x,186),(x,214)],(120,120,130),10)
        q.poly([(196,58),(238,20),(250,66)],(240,206,60)) # crown
        scribble(10,196,290,220,(120,116,110),16)
    elif kind==3: # the park upstairs
        scribble(0,0,300,80,(140,200,240),30); scribble(0,150,300,220,(90,170,90),34)
        for x in (56,150,246):
            q.line([(x,190),(x,110)],(120,84,54),12)
            for _ in range(12): q.circ(x+r.uniform(-42,42),82+r.uniform(-34,30),r.uniform(18,34),(230,140,50) if x==150 else (70,160,80))
        q.circ(264,34,24,(250,206,60))
        for k in range(8): q.line([(264+30*math.cos(k*.8),34+30*math.sin(k*.8)),(264+46*math.cos(k*.8),34+46*math.sin(k*.8))],(250,180,50),6)
    elif kind==4: # signs, all of them
        q.rect(0,0,300,220,(52,58,76))
        for (x,y,s,col) in ((56,58,"L",(167,169,172)),(150,52,"6",(0,147,60)),(240,62,"Q",(252,204,10)),(96,150,"4",(0,147,60)),(206,156,"N",(252,204,10))):
            q.circ(x,y,40,col); q.text(x,y,s,'hvb',52,(20,20,24) if col[0]>200 else (255,255,255),'mm')
        q.line([(20,206),(282,198)],(240,240,240),6)
    else: # snow on the stairs
        scribble(0,0,300,220,(196,216,240),26)
        for k in range(6):
            x=20+k*46; y=196-k*26; q.line([(x,y),(x+46,y)],(90,100,130),12); q.line([(x+46,y),(x+46,y-26)],(90,100,130),12)
            q.line([(x,y-8),(x+46,y-8)],(255,255,255),10)
        q.circ(220,72,18,(255,226,196)); q.line([(220,92),(216,140)],(200,60,60),14)
        q.line([(216,140),(196,182)],(50,50,90),9); q.line([(216,140),(240,176)],(50,50,90),9)
        for _ in range(60): q.circ(r.uniform(0,300),r.uniform(0,210),r.uniform(2,6),(255,255,255))
    q.grain(kind+31,.05)
    return q.finish()
def paint():
    c=C_(1024,760,(64,72,84))
    c.grad(0,0,1024,760,(76,86,100),(52,60,74))  # the felt backing of the case
    c.text(512,52,"OUR STATION  ·  THIRD GRADE, FOURTEENTH STREET SCHOOL",'hvb',20,(240,238,230),'mm',track=2.6)
    names=["the train, by June","my family","the king rat","upstairs in fall","all the signs","snow day"]
    for k in range(6):
        x=54+(k%3)*322; y=96+(k//3)*326; a=[-2,1.5,-1,2,-2.5,1][k]
        img=kid_(k).convert('RGBA')
        card=Image.new('RGBA',(312,286),(0,0,0,0)); d=ImageDraw.Draw(card)
        d.rectangle((2,2,310,284),fill=(252,250,246,255)); card.paste(img,(6,6))
        ImageDraw.Draw(card).text((156,258),names[k],font=ImageFont.truetype('/System/Library/Fonts/Noteworthy.ttc',22,index=1),fill=(70,70,90),anchor='mm')
        sh=Image.new('RGBA',card.size,(16,18,24,150))
        for im,dx,dy in ((sh.filter(ImageFilter.GaussianBlur(6)),5,8),(card,0,0)):
            rr=im.resize((im.width*2,im.height*2),Image.LANCZOS).rotate(a,expand=True,resample=Image.BICUBIC)
            c.i.paste(rr,(int((x+dx)*2),int((y+dy)*2)),rr)
        c.d=ImageDraw.Draw(c.i,'RGBA'); c.circ(x+156,y+8,8,(206,60,50))
    c.grain(113,.035); c.printwear(113,amount=1.3)   # glass over the whole case
    return {'flat_childrens_case':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.5, 1.11, 0.83          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_childrens_case', uv_(1024, 760), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'car_dark',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
