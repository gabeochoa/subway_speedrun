import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'hvck': ('/System/Library/Fonts/HelveticaNeue.ttc', 9),
 'black': ('/System/Library/Fonts/Supplemental/Arial Black.ttf', 0),
 'georgiai': ('/System/Library/Fonts/Supplemental/Georgia Italic.ttf', 0),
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
ART={'flat_pigeons_revue':(716,1024)}
def paint():
    c=C_(716,1024,(250,224,180)); c.grad(0,0,716,1024,(255,236,198),(242,200,150))
    def shape(cx,cy,rx,ry,deg,powr=1.0):
        a=math.radians(deg); pts=[]
        for k in range(40):
            t=2*math.pi*k/40; x=rx*math.cos(t); y=ry*math.sin(t)*(1-.22*math.cos(t) if powr else 1)
            pts.append((cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a)))
        return pts
    def pigeon(x,y,s,col,hat=False,raise_=1):
        dark=mix_(col,(44,48,78),.48); mid=mix_(col,(70,74,104),.28); pale=mix_(col,(240,238,244),.42)
        # tail fan first, long feathers with dark tips
        for k in range(5):
            dy=(k-2)*11*s
            c.poly([(x-34*s,y+6*s+dy*.35),(x-132*s,y+30*s+dy),(x-136*s,y+44*s+dy),(x-36*s,y+30*s+dy*.35)],mix_(col,(52,56,86),.30+k*.06))
            c.poly([(x-112*s,y+27*s+dy),(x-132*s,y+30*s+dy),(x-136*s,y+44*s+dy),(x-114*s,y+42*s+dy)],(48,52,80))
        # legs and feet: one planted, one kicked up in the line
        for dx,kick in ((-6,0),(26,raise_)):
            fx,fy=(x+(dx+34)*s,y+92*s) if kick else (x+dx*s,y+128*s)
            c.line([(x+dx*s,y+72*s),((x+dx*s+fx)/2,(y+72*s+fy)/2+8*s),(fx,fy)],(206,82,76),7*s)
            for a in (-38,-8,24,168):
                aa=math.radians(a if not kick else a+52)
                c.line([(fx,fy),(fx+24*s*math.cos(aa),fy+10*s*math.sin(aa)+(4*s if not kick else 12*s))],(206,82,76),6*s)
        c.poly(shape(x,y+22*s,82*s,58*s,-16),col)                    # body, chest high
        c.poly(shape(x+30*s,y+34*s,52*s,48*s,-24),pale)              # pale breast
        c.poly(shape(x-8*s,y+16*s,74*s,42*s,-13),mid)                # folded wing
        for k in range(5):                                            # flight feathers
            c.line([(x+(30-k*8)*s,y+(4+k*7)*s),(x-(48+k*3)*s,y+(30+k*7)*s)],dark,5*s)
        c.poly(shape(x+18*s,y-2*s,44*s,30*s,-18),mix_(col,(210,208,222),.25))  # coverts over the shoulder
        for k in range(4): c.arc(x-(6+k*16)*s,y-(18-k*3)*s,x+(30+k*10)*s,y+(24+k*4)*s,20,150,mid,4*s)
        for off in (0,28):                                            # the two dark wing bars, inside the wing
            c.line([(x+(16-off)*s,y+2*s),(x+(2-off)*s,y+42*s)],(42,46,74,150),9*s)
        # iridescent neck, head, cere, beak and a real orange eye
        c.poly([(x+42*s,y+34*s),(x+58*s,y-34*s),(x+96*s,y-38*s),(x+88*s,y+38*s)],(64,138,118))
        c.poly([(x+62*s,y+36*s),(x+76*s,y-36*s),(x+96*s,y-38*s),(x+88*s,y+38*s)],(108,92,158))
        c.circ(x+86*s,y-52*s,34*s,mix_(col,(54,64,100),.5))
        c.circ(x+116*s,y-48*s,10*s,(240,236,228))                     # cere
        c.poly([(x+112*s,y-56*s),(x+148*s,y-44*s),(x+112*s,y-36*s)],(58,52,66))
        c.line([(x+114*s,y-46*s),(x+146*s,y-44*s)],(30,28,40),4*s)
        c.circ(x+94*s,y-60*s,11*s,(232,128,52)); c.circ(x+94*s,y-60*s,6*s,(18,18,26)); c.circ(x+97*s,y-64*s,2.5*s,(255,255,255))
        if hat:
            c.ell(x+30*s,y-104*s,x+150*s,y-76*s,(30,30,44))
            c.rrect(x+56*s,y-176*s,x+124*s,y-88*s,7,(36,36,52)); c.rect(x+56*s,y-116*s,x+124*s,y-94*s,(196,64,72))
            c.poly([(x+72*s,y-6*s),(x+50*s,y-20*s),(x+50*s,y+8*s)],(196,64,72))
            c.poly([(x+82*s,y-6*s),(x+104*s,y-18*s),(x+102*s,y+8*s)],(196,64,72)); c.circ(x+77*s,y-6*s,8*s,(170,50,62))
    # pale rooftops behind them, below the words
    for x,w,h in ((0,120,170),(112,86,230),(196,130,150),(318,92,205),(402,140,165),(534,90,225),(616,100,180)):
        c.rect(x,688-h,x+w,688,(232,202,168)); c.rect(x+10,688-h-16,x+34,688-h,(232,202,168))
        for wy in range(688-h+24,672,36):
            for wx in range(x+14,x+w-12,28): c.rect(wx,wy,wx+11,wy+17,(242,218,188))
    # the stone ledge they are dancing on, cornice and all
    c.rect(0,714,716,1024,(226,202,178))
    c.rect(0,688,716,714,(150,126,112)); c.rect(0,714,716,736,(176,150,132)); c.rect(0,736,716,752,(132,110,100))
    for x in range(30,716,118): c.line([(x,752),(x,800)],(196,172,150),5)
    c.line([(0,800),(716,800)],(196,172,150),5)
    cols=[(142,152,178),(112,122,156),(184,172,186),(126,140,172)]
    for k,(x,s) in list(enumerate(((124,1.0),(280,1.12),(436,1.12),(568,1.0))))[::-1]:
        c.ell(x-78*s,676,x+72*s,700,(150,118,100,110))
        pigeon(x,690-128*s,s,cols[k],hat=(k==2),raise_=1 if k%2==0 else 0)
    c.textfit(358,98,"PIGEONS!",'black',116,680,(46,50,94),'mm')
    c.text(358,204,"THE CHORUS LINE YOU ALREADY KNOW",'hvck',30,(178,68,60),'mm')
    c.text(358,884,"“They never miss a cue. Or a crumb.”",'georgiai',31,(92,72,68),'mm')
    c.text(358,962,"LEDGE THEATRE  ·  WEST 47TH STREET",'hvb',24,(110,88,80),'mm')
    c.grain(523,.035); c.printwear(523,amount=.35); return {'flat_pigeons_revue':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.535          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_pigeons_revue', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
