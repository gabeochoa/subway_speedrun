import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'hvck': ('/System/Library/Fonts/HelveticaNeue.ttc', 9),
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
ART={'flat_under_river_film':(716,1024)}
def paint():
    c=C_(716,1024,(8,34,38)); CREAM=(232,226,204); RED=(214,64,40); INK=(6,20,24)
    # dusk over the river, a very small city
    c.grad(0,0,716,150,(38,52,74),(196,118,78))
    c.circ(566,128,42,(240,178,110))
    r=np.random.default_rng(4); x=-10
    while x<740:
        w=r.uniform(22,58); h=r.uniform(34,112); c.rect(x,150-h,x+w,152,(20,30,46))
        for _ in range(int(w*h/420)): c.rect(x+r.uniform(4,w-8),150-h+r.uniform(6,h-10),x+r.uniform(8,w-2),0,(250,205,120)) if False else None
        for wx in np.arange(x+7,x+w-5,11):
            for wy in np.arange(150-h+9,142,14):
                if r.random()<.42: c.rect(wx,wy,wx+4,wy+6,(252,208,126))
        x+=w+4
    c.rect(0,148,716,176,(30,62,72))
    for x in range(0,740,46): c.arc(x,150,x+38,170,180,350,(150,200,196,170),3)
    # water, darker as it goes down, with light falling through it
    c.grad(0,176,716,1024,(18,70,78),(4,20,28))
    def rays(q):
        for x,w in ((60,90),(250,60),(470,120),(630,54)): q.poly([(x,170),(x+w,170),(x+w+150,760),(x+40,760)],(170,225,210,26))
    c.layer(rays,blur=12)
    r=np.random.default_rng(8)
    for _ in range(240):
        x,y=r.uniform(0,716),r.uniform(190,900); s=r.uniform(.8,3.2); c.circ(x,y,s,(190,225,215,int(r.uniform(30,130))))
    for x,y,s in ((110,300,.8),(170,262,.6),(620,280,.7),(660,330,.5),(80,620,.6)): # fish, unbothered
        c.ell(x-22*s,y-8*s,x+22*s,y+8*s,(10,44,52)); c.poly([(x+18*s,y),(x+36*s,y-12*s),(x+36*s,y+12*s)],(10,44,52)); c.circ(x-12*s,y-2*s,2.4*s,(170,220,210))
    def tentacle(pts,w0,col=(92,38,52),suck=True):
        # a tapered chain of circles, then a lit edge and the suckers
        for _ in range(4):  # round the corners off the path
            pts=[pts[0]]+[q for a,b in zip(pts,pts[1:]) for q in ((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[pts[-1]]
        path=[]
        for a,b in zip(pts,pts[1:]):
            n=max(2,int(math.dist(a,b)/7)); path += [(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
        path.append(pts[-1])
        for k,(x,y) in enumerate(path):
            t=k/(len(path)-1); w=w0*(1-t*.82)+3; c.circ(x,y,w,col)
        for k,(x,y) in enumerate(path):
            t=k/(len(path)-1); w=w0*(1-t*.82)+3; c.circ(x-w*.34,y-w*.40,w*.72,mix_(col,(190,110,105),.42))
        if suck:
            for k in range(3,len(path)-2,4):
                x,y=path[k]; t=k/(len(path)-1); w=w0*(1-t*.82)+3
                c.circ(x+w*.30,y+w*.36,max(2.5,w*.34),(226,194,172)); c.circ(x+w*.30,y+w*.36,max(1.2,w*.17),(120,72,72))
    # tentacles behind the tube
    tentacle([(120,1024),(130,850),(90,720),(150,610),(128,520)],42)
    tentacle([(650,1024),(610,880),(680,740),(628,640),(676,560)],38)
    # the tunnel tube, cut open so you can see the train
    c.rect(0,402,716,586,(58,74,78))
    c.line([(0,405),(716,405)],(16,32,38),6); c.line([(0,583),(716,583)],(16,32,38),6)
    for x in range(24,740,72): c.line([(x,404),(x,584)],(24,42,48,170),5)  # rings of the tube
    for x in range(24,740,72):
        for y in (420,568): c.circ(x,y,4,(150,170,168))
    c.rect(0,430,716,560,(8,16,22))
    c.rect(0,536,716,560,(22,30,34))
    for x in range(30,700,34): c.rect(x,540,x+20,548,(52,58,60)) # ties
    c.line([(0,538),(716,538)],(170,180,182),4)
    # the train, lit, with everybody reading
    c.rrect(66,452,652,538,18,(176,184,188))
    c.rrect(66,452,652,478,14,(128,140,148))
    c.rect(66,522,652,538,(70,80,88))
    c.line([(66,486),(652,486)],(90,102,110),3)
    x=88; r=np.random.default_rng(12)
    while x<600:
        if (x//10)%17<3: # doors
            c.rrect(x,466,x+42,532,6,(150,160,166)); c.line([(x+21,466),(x+21,532)],(70,80,88),3)
            c.rrect(x+5,474,x+17,510,4,(250,216,150)); c.rrect(x+25,474,x+37,510,4,(250,216,150)); x+=54; continue
        c.rrect(x,470,x+46,512,7,(252,220,158))
        for hx in (x+13,x+33):
            if r.random()<.82:
                c.circ(hx,494,8,(36,34,40)); c.rrect(hx-11,500,hx+11,514,7,r.choice([(52,64,92),(96,52,52),(40,70,66),(70,66,60)]).tolist() if False else (52,64,92))
        x+=58
    c.circ(640,500,9,(255,232,170)); c.rect(618,462,646,474,(20,26,34))
    # tentacles over the tube: this is the whole poster
    tentacle([(250,1024),(270,880),(220,760),(286,660),(252,566),(306,500),(268,438),(318,398),(372,402)],40)
    tentacle([(520,1024),(496,900),(552,780),(500,676),(556,584),(520,510),(574,452)],34)
    tentacle([(40,1024),(90,930),(60,820),(132,760),(196,786),(214,856)],28)
    tentacle([(716,900),(640,830),(662,740),(596,700),(548,736)],24)
    # the eye, low and to the left, looking up at the train
    def eye(q): q.ell(28,650,330,850,(4,16,22,190))
    c.layer(eye,blur=10)
    c.ell(58,676,300,824,(222,214,184))
    c.circ(196,738,66,(168,96,34)); c.circ(196,738,52,(116,58,22))
    for k in range(36):
        a=math.radians(k*10); c.line([(196+18*math.cos(a),738+18*math.sin(a)),(196+60*math.cos(a),738+60*math.sin(a))],(60,30,14,140),2)
    c.ell(182,690,212,790,(5,8,10)); c.circ(178,716,9,(255,246,220))
    c.arc(58,676,300,824,180,360,(6,24,30),8)
    def shade(q):
        for k in range(60): q.rect(0,800+k*4,716,804+k*4,(3,14,20,int(k*3.4)))
    c.layer(shade)
    # type
    c.text(358,866,"UNDER",'hvck',92,CREAM,'mm',track=10)
    c.text(358,940,"THE RIVER",'hvck',92,CREAM,'mm',track=6)
    c.text(358,1000,"IT HEARS THE TRAINS   ·   MARCH 13",'hvb',16,RED,'mm',track=3.4)
    c.grain(41,.055); c.printwear(41)
    return {'flat_under_river_film':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.63          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_under_river_film', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
