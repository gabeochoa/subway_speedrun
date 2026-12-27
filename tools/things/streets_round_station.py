import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0), 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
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
ART={'flat_streets_map':(1024,820)}
def paint():
    c=C_(1024,820,(238,236,230)); INK=(40,42,48); PARK=(150,190,140)
    # our own street map: Broadway cuts the grid, the park sits in the middle,
    # and the station entrances are the point of the whole thing
    c.rect(0,0,1024,820,(232,230,224))
    r=np.random.default_rng(4)
    # blocks
    for x in range(20,1024,128):
        for y in range(16,820,92):
            c.rrect(x,y,x+104,y+70,6,(220,214,202) if r.random()<.6 else (212,206,198))
            for _ in range(7):
                bx,by=r.uniform(x+6,x+86),r.uniform(y+6,y+50); c.rect(bx,by,bx+r.uniform(10,24),by+r.uniform(8,16),(198,190,178))
    # streets over the blocks
    streets_y=[(120,"17TH ST"),(212,"16TH ST"),(304,"15TH ST"),(536,"14TH ST"),(648,"13TH ST"),(740,"12TH ST")]
    for y,name in streets_y:
        c.line([(0,y),(1024,y)],(252,252,250),30); c.line([(0,y),(1024,y)],(206,206,204),2)
        c.text(86,y,name,'hvb',16,(110,112,118),'mm',track=1.5)
    for x,name in ((150,"6TH AV"),(330,"5TH AV"),(790,"4TH AV / PARK AV S"),(940,"3RD AV")):
        c.line([(x,0),(x,820)],(252,252,250),32); c.line([(x,0),(x,820)],(206,206,204),2)
        c.rotated(x,700,name,'hvb',16,(110,112,118),90,track=1.5)
    # the park
    c.poly([(430,520),(772,520),(772,176),(700,176)],PARK)
    c.poly([(452,500),(752,500),(752,198),(692,198)],(164,202,152))
    for pts in ([(470,500),(620,380),(752,260)],[(620,500),(620,300)],[(520,420),(752,420)],[(752,500),(620,380)]):
        c.line(pts,(238,232,216),13)
    c.ell(560,330,680,430,(238,232,216)); c.circ(620,380,16,(120,130,140))
    for _ in range(90):
        x,y=r.uniform(420,750),r.uniform(210,500)
        if x < 720-(y-176)*0.79: continue
        c.circ(x,y,r.uniform(7,17),(104,160,104) if r.random()<.7 else (226,160,80))
    c.text(650,286,"UNION SQUARE",'hvb',24,(56,86,60),'mm',track=2)
    c.text(630,478,"greenmarket, Mon Wed Fri Sat",'hv',15,(80,110,84),'mm')
    # Broadway, diagonal and unbothered by any of it
    c.line([(300,820),(430,520),(700,176),(790,0)],(252,252,250),40)
    c.line([(300,820),(430,520),(700,176),(790,0)],(240,200,90),4)
    c.rotated(352,690,"B R O A D W A Y",'hvb',18,(140,120,70),50)
    # the station under it, and every way in
    def tube(pts,col):
        c.line(pts,(*col,86),34); c.line(pts,(*col,190),7)
    tube([(320,820),(445,540),(700,190),(790,0)],(252,204,10))
    tube([(790,820),(790,0)],(0,147,60)); tube([(0,536),(1024,536)],(150,152,158))
    entrances=[(386,548),(470,524),(560,548),(700,524),(782,548),(800,430),(782,300),(800,196),(760,120),(330,600),(575,196),(402,430)]
    for x,y in entrances:
        c.rrect(x-17,y-11,x+17,y+11,4,(24,70,56)); c.text(x,y+1,"S",'hvb',15,(255,255,255),'mm')
    c.rrect(36,36,470,132,10,(24,26,34))
    c.text(66,72,"14 St-Union Sq",'hvb',32,(255,255,255),'lm')
    c.text(66,110,"Streets and entrances. Not to scale, but close.",'hv',15,(180,186,200),'lm')
    for k,(s,col) in enumerate((("L",(167,169,172)),("N",(252,204,10)),("Q",(252,204,10)),("R",(252,204,10)),("W",(252,204,10)),("4",(0,147,60)),("5",(0,147,60)),("6",(0,147,60)))):
        x=560+k*54; c.circ(x,72,23,col); c.text(x,73,s,'hvb',26,(20,20,24) if col[0]>200 else (255,255,255),'mm')
    # north arrow and a scale nobody will use
    c.circ(962,120,38,(252,252,250)); c.poly([(962,90),(978,132),(962,122),(946,132)],INK); c.text(962,146,"N",'hvb',16,INK,'mm')
    c.rect(760,770,860,780,INK); c.rect(860,770,960,780,(252,252,250)); c.rect(760,770,960,780,None,INK,2)
    c.text(760,800,"0",'hv',13,INK,'mm'); c.text(960,800,"200 m",'hv',13,INK,'mm')
    c.rrect(36,700,300,790,8,(252,252,250))
    c.rrect(58,720,92,742,4,(24,70,56)); c.text(75,732,"S",'hvb',15,(255,255,255),'mm')
    c.text(108,732,"station entrance",'hv',16,INK,'lm'); c.text(108,766,"lines run under the streets shown",'hv',13,(130,132,138),'lm')
    c.grain(137,.025); c.printwear(137,amount=.8)
    return {'flat_streets_map':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.35, 1.08, 0.80          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_streets_map', uv_(1024, 820), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'car_dark',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
