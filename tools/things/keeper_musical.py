import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'didotb': ('/System/Library/Fonts/Supplemental/Didot.ttc', 2),
 'baski': ('/System/Library/Fonts/Supplemental/Baskerville.ttc', 2),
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
ART = {'flat_keeper_musical': (716, 1024)}
def paint():
    c = C_(716, 1024, (10, 31, 49)); INK=(7,20,34); CREAM=(246,232,200); RED=(197,55,42); TEAL=(17,74,86)
    c.grad(0,0,716,720,(16,48,71),(8,28,45))
    r=np.random.default_rng(42)
    for _ in range(180):
        x,y=r.uniform(0,716),r.uniform(0,640); s=r.uniform(.7,2.4); c.circ(x,y,s,(230,238,230,int(r.uniform(60,210))))
    # the beam: sheet music coming out of the lamp
    lamp=(566,252)
    def beam(q): q.poly([lamp,(-30,64),(-30,468)],(250,220,145,225))
    c.layer(beam,blur=2)
    # staff lines converge on the lamp
    for k in range(5):
        y=150+k*56
        c.line([(0,y),(566,232+k*10)],(84,72,48,165),2)
    notes=[(82,205,1.15),(150,292,.9),(205,188,1.0),(250,338,.8),(312,242,.72),(362,315,.62),(415,265,.52),(122,386,.95),(468,292,.42),(52,318,1.2)]
    for x,y,s in notes:
        c.ell(x-15*s,y-10*s,x+15*s,y+11*s,(22,29,42))
        c.line([(x+13*s,y-4*s),(x+13*s,y-62*s)],(22,29,42),4*s)
        c.poly([(x+13*s,y-62*s),(x+34*s,y-56*s),(x+40*s,y-42*s),(x+32*s,y-34*s),(x+13*s,y-40*s)],(197,55,42))
    for x,y,s in ((176,126,1),(446,108,.7),(640,150,.8)): # gulls
        c.arc(x-24*s,y-10*s,x,y+14*s,200,345,(8,24,38),4); c.arc(x,y-10*s,x+24*s,y+14*s,195,340,(8,24,38),4)
    # sea
    c.rect(0,648,716,1024,(7,35,52))
    for row,(y,col,amp) in enumerate(((648,(13,66,80),16),(706,(10,54,70),20),(780,(8,43,60),18),(870,(6,32,49),22))):
        pts=[(x,y+amp*math.sin(x/58+row*1.7)+7*math.sin(x/23+row)) for x in range(-10,730,10)]
        c.poly(pts+[(716,1024),(0,1024)],col)
        for x in range(10,720,74):
            yy=y+amp*math.sin(x/58+row*1.7)+7*math.sin(x/23+row)
            c.arc(x-25,yy-8,x+25,yy+15,180,345,(196,224,214,150),3)
    # reflection of the lamp
    r=np.random.default_rng(9)
    for y in range(680,762,14):
        w=18+(y-680)*.18+r.uniform(-8,18); c.line([(566-w/2+r.uniform(-10,10),y),(566+w/2,y)],(246,205,120,int(150-(y-680)*.32)),5)
    # rock
    c.poly([(430,700),(478,646),(528,626),(612,620),(672,652),(716,690),(716,740),(640,724),(560,738),(470,728)],(10,22,32))
    c.poly([(478,646),(528,626),(560,642),(520,680),(470,686)],(24,42,54))
    c.poly([(612,620),(672,652),(640,690),(596,666)],(19,36,48))
    for x,y in ((452,706),(540,728),(650,714),(702,694)): c.arc(x-34,y-9,x+34,y+16,180,350,(220,236,228,190),4)
    # lighthouse, tapered, bands following the taper
    def edge(y): t=(y-306)/(632-306); return 526-24*t,606+24*t
    bands=[(306,366,CREAM),(366,438,RED),(438,510,CREAM),(510,580,RED),(580,632,CREAM)]
    for y0,y1,col in bands:
        a,b=edge(y0); d,e=edge(y1); c.poly([(a,y0),(b,y0),(e,y1),(d,y1)],col)
        c.poly([(566,y0),(b,y0),(e,y1),(566,y1)],(0,0,0,52))  # turned away from us
        c.line([(a,y0),(b,y0)],(0,0,0,70),2)
    for y in (392,472,552): # windows, one lit
        c.rrect(553,y,580,y+38,12,(10,24,38)); c.rrect(557,y+4,576,y+34,9,(250,199,96) if y==472 else (35,66,84))
        c.line([(566,y+4),(566,y+34)],(10,24,38),3)
    c.rrect(548,588,586,632,15,(10,24,38)) # door
    c.rect(508,292,624,310,(10,24,38))     # gallery
    for x in range(514,624,13): c.line([(x,262),(x,296)],(10,24,38),4)
    c.line([(508,264),(624,264)],(10,24,38),5)
    c.rect(532,218,600,300,(12,27,42))
    c.rect(540,226,592,292,(255,214,122))
    def glow(q): q.circ(566,259,58,(255,218,140,150))
    c.layer(glow,blur=16)
    c.circ(566,259,24,(255,240,190))
    for x in (540,553,566,579,592): c.line([(x,226),(x,292)],(12,27,42),4)
    c.line([(540,259),(592,259)],(12,27,42),4)
    c.poly([(524,220),(608,220),(578,176),(554,176)],RED); c.rect(562,146,570,180,(10,24,38)); c.circ(566,142,8,RED)
    # type
    c.text(358,48,"THE NEW MUSICAL",'hvb',20,CREAM,'mm',track=7)
    c.text(356,834,"KEEPER",'didotb',154,(0,0,0,90),'mm',track=2)
    c.text(358,828,"KEEPER",'didotb',154,CREAM,'mm',track=2)
    c.text(358,918,"He keeps the light. The light keeps him.",'baski',28,(226,220,200),'mm')
    c.line([(96,962),(620,962)],(246,232,200,120),1.5)
    c.text(358,990,"THE HARBOR THEATRE   ·   PREVIEWS MARCH 3",'hvb',17,CREAM,'mm',track=3)
    c.grain(31,.045); c.printwear(31)
    return {'flat_keeper_musical': sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.63          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_keeper_musical', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
