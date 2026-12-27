import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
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
ART={'shiny_square_fall':(614,1024)}
def tiles_(c,tile=13,seed=4):
    """Turn a painting into mosaic: one color a tile, each tile a little different,
    grout between them, and the occasional tile that has taken a knock."""
    img=c.finish(); w,h=img.size; gw,gh=w//tile,h//tile
    small=np.asarray(img.resize((gw,gh),Image.BOX)).astype('f4')
    r=np.random.default_rng(seed); small*=r.normal(1,.07,(gh,gw,1))
    out=np.full((h,w,3),96,'f4')
    for j in range(gh):
        for i in range(gw):
            y,x=j*tile,i*tile; out[y+1:y+tile-1,x+1:x+tile-1]=small[j,i]
            out[y+1:y+3,x+1:x+tile-1]*=1.12; out[y+tile-3:y+tile-1,x+1:x+tile-1]*=.86
    return Image.fromarray(np.clip(out,0,255).astype('u1'))
def paint():
    c=C_(614,1024,(150,178,196))
    c.grad(0,0,614,300,(236,196,150),(196,180,168))  # late afternoon
    # buildings round the square
    r=np.random.default_rng(2); x=-10
    while x<640:
        w=r.uniform(56,110); h=r.uniform(120,260); col=r.choice([(150,104,86),(128,110,104),(172,128,98),(110,104,116)])
        c.rect(x,300-h,x+w,310,tuple(col)); c.rect(x,300-h,x+w,312-h,mix_(tuple(col),(60,50,50),.35))
        for wx in np.arange(x+12,x+w-10,20):
            for wy in np.arange(330-h,290,30): c.rect(wx,wy,wx+10,wy+16,(252,214,150) if r.random()<.45 else (70,76,92))
        x+=w+6
    c.rect(0,300,614,1024,(96,116,72))
    # paths meeting in the middle
    c.poly([(260,1024),(354,1024),(330,560),(284,560)],(214,200,178))
    c.poly([(0,760),(614,660),(614,730),(0,850)],(206,190,168))
    c.poly([(40,1024),(280,600),(322,626),(170,1024)],(200,184,162))
    c.poly([(614,980),(360,600),(322,626),(500,1024)],(200,184,162))
    c.ell(196,512,418,664,(222,208,186))
    # trees: a lot of them, and every one a different part of October
    cols=[(206,96,36),(226,140,44),(178,62,38),(240,180,70),(150,120,52),(96,116,64),(196,76,52)]
    r=np.random.default_rng(11); trees=[]
    for _ in range(46):
        x,y=r.uniform(-10,624),r.uniform(330,1010)
        if (150<x<470 and 460<y<730) or x<170 and y<760 or 220<x<400 and y>620: continue
        trees.append((y,x,r.uniform(30,74)*(0.6+y/1100),tuple(r.choice(cols))))
    for y,x,rad,col in sorted(trees):
        c.line([(x,y+rad*.6),(x,y+rad*1.25)],(84,64,50),max(4,rad*.14))
        for _ in range(26):
            a=r.uniform(0,6.28); q=math.sqrt(r.random()); cx=x+rad*q*math.cos(a); cy=y+rad*.78*q*math.sin(a)
            c.circ(cx,cy,r.uniform(rad*.2,rad*.42),mix_(col,(250,210,140),r.random()*.45) if r.random()<.5 else mix_(col,(70,40,30),r.random()*.35))
    # market tents down one side
    for k in range(5):
        x=24+k*8; y=352+k*72; w=118-k*4
        c.poly([(x,y+44),(x+w/2,y),(x+w,y+44)],(246,242,232))
        for s in range(4): c.poly([(x+s*w/4,y+44),(x+w/2,y),(x+(s+1)*w/4-14,y+44)],(178,60,48) if s%2 else (246,242,232))
        c.rect(x+8,y+44,x+w-8,y+74,(120,86,64))
        for gx in range(int(x+14),int(x+w-12),14): c.circ(gx,y+56,7,tuple(r.choice([(226,140,50),(170,60,44),(120,150,80),(240,196,90)])))
    # the statue in the middle, seen from behind and above
    c.rrect(272,500,342,620,6,(150,148,146)); c.rrect(258,600,356,640,6,(128,126,124))
    c.poly([(288,500),(326,500),(318,420),(296,420)],(58,70,72))
    c.circ(307,406,17,(58,70,72)); c.line([(318,440),(372,402)],(58,70,72),15)
    c.line([(296,444),(252,486)],(58,70,72),14)
    # fallen leaves where the paths are not
    for _ in range(500):
        x,y=r.uniform(0,614),r.uniform(560,1024); c.circ(x,y,r.uniform(2,6),tuple(r.choice(cols)))
    # people, small and busy
    for _ in range(46):
        x,y=r.uniform(30,590),r.uniform(420,1000); s=.5+y/900; col=r.choice([(40,42,70),(150,50,50),(50,90,90),(220,200,180),(70,60,90)])
        c.circ(x,y-16*s,6*s,(222,188,160)); c.line([(x,y-10*s),(x,y+16*s)],tuple(col),11*s)
        c.line([(x,y+16*s),(x-9*s,y+38*s)],(40,42,54),6*s); c.line([(x,y+16*s),(x+9*s,y+38*s)],(40,42,54),6*s)
    c.rect(0,0,614,1024,None,(58,74,70),26)
    return {'shiny_square_fall':sheet_(tiles_(c,10,4))}

FLOOR = False
# Tile set into the wall, a little proud of it, with a stone edge round it.
def build(m):
    w, h, b = 1.02, 1.7, 0.58
    m.box(-w/2-.05,w/2+.05,-.035,0,b-.05,b+h+.05,'cream',scale=.6)
    m.front(-.042,-w/2,w/2,b,b+h,'shiny_square_fall',uv_(614,1024),-1)
