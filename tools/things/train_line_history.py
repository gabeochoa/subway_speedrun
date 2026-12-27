import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0),
 'timesb': ('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 0),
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
ART={'flat_line_history':(1024,700)}
def photo_(c,x0,y0,w,h,kind):
    q=C_(w,h,(190,184,172)); r=np.random.default_rng(kind*13+5)
    q.grad(0,0,w,h,(214,208,196),(150,144,134))
    if kind==0: # cut and cover, 1902
        q.rect(0,h*.42,w,h,(116,104,92))
        q.poly([(0,h),(w*.32,h*.46),(w*.72,h*.46),(w,h)],(74,68,64))
        for x in range(20,w,52): q.line([(x,h*.9),(x+30,h*.48)],(96,84,70),9)  # shoring
        for x in range(0,w,64): q.line([(x,h*.46),(x,h*.18)],(90,80,72),7)
        q.line([(0,h*.20),(w,h*.20)],(90,80,72),8)
        q.line([(w*.72,h*.20),(w*.52,h*.62)],(60,58,60),5); q.rrect(w*.44,h*.60,w*.60,h*.74,6,(70,66,66))
        x=0
        while x<w:
            bw=r.uniform(36,74); bh=r.uniform(50,130); q.rect(x,h*.42-bh,x+bw,h*.42,(150,140,132))
            for wx in np.arange(x+8,x+bw-6,16):
                for wy in np.arange(h*.46-bh,h*.38,22): q.rect(wx,wy,wx+7,wy+11,(90,88,92))
            x+=bw+5
    elif kind==1: # iron columns and vaults going up
        q.rect(0,h*.72,w,h,(100,94,90))
        for k in range(5):
            x=30+k*(w-60)/4; q.rect(x-11,h*.24,x+11,h*.86,(56,60,66))
            for y in np.arange(h*.3,h*.84,34): q.circ(x,y,5,(140,146,154))
            q.arc(x-w*.14,h*.08,x+w*.14,h*.42,180,360,(120,116,112),14)
        q.line([(0,h*.24),(w,h*.24)],(56,60,66),14)
        for _ in range(26): q.line([(r.uniform(0,w),h*.86),(r.uniform(0,w),h*.3)],(120,108,94,140),5)
    else: # opening day, bunting and a train
        q.rect(0,h*.78,w,h,(96,92,90))
        for k in range(6):
            x=20+k*w/5; q.rect(x-8,h*.16,x+8,h*.82,(70,76,82))
        q.line([(0,h*.16),(w,h*.16)],(70,76,82),10)
        q.rrect(w*.16,h*.40,w*.96,h*.80,14,(128,126,128)); q.rect(w*.16,h*.40,w*.96,h*.50,(90,90,96))
        for x in np.arange(w*.22,w*.92,42): q.rrect(x,h*.54,x+28,h*.70,6,(226,216,190))
        for x in range(0,w,34):
            y=h*.16+22*math.sin(x/90); q.poly([(x,y),(x+30,y),(x+15,y+42)],(170,170,172) if (x//34)%2 else (90,90,100))
    # men with hats, in every one
    for _ in range(24):
        x,y=r.uniform(16,w-16),r.uniform(h*.66,h*.96); s=r.uniform(.7,1.3)
        q.circ(x,y-44*s,8*s,(60,58,60)); q.rect(x-13*s,y-56*s,x+13*s,y-48*s,(44,42,46))
        q.line([(x,y-36*s),(x,y)],(56,54,58),13*s); q.line([(x,y),(x-10*s,y+30*s)],(48,46,50),7*s); q.line([(x,y),(x+10*s,y+30*s)],(48,46,50),7*s)
    img=np.asarray(q.i).astype('f4'); sep=img.mean(2,keepdims=True)
    img=sep*np.array([1.06,.98,.84])*(0.82+0.3*noise(img.shape[0]//2,img.shape[1]//2,[(80,1),(16,.5)],kind+7).repeat(2,0).repeat(2,1)[:img.shape[0],:img.shape[1]][...,None])
    q.i=Image.fromarray(np.clip(img,0,255).astype('u1'))
    im=q.finish(); c.i.paste(im.resize((w*2,h*2),Image.LANCZOS),(x0*2,y0*2)); c.d=ImageDraw.Draw(c.i,'RGBA')
def paint():
    c=C_(1024,700,(44,48,56))
    c.text(512,52,"BUILDING UNION SQUARE",'copper',26,(240,236,226),'mm',track=3)
    caps=[("1902","Cut and cover, under Fourth Avenue.\nThe street went back on top of it."),
          ("1903","Iron columns and tile vaults.\nMost of them are still the ones you pass."),
          ("1904","Opening day. Bunting, a new train,\nand everybody in a hat.")]
    for k,(year,cap) in enumerate(caps):
        x=42+k*326; c.rect(x-8,94,x+310,520,(240,236,228))
        photo_(c,x,102,302,360,k)
        c.text(x+151,500,year,'timesb',34,(50,48,52),'mm')
        c.text(x+151,566,cap,'hv',16.5,(200,206,220),'mm',spacing=24)
    c.text(512,664,"Drawn from the station's own records. The columns have not moved.",'hv',15,(150,158,176),'mm')
    c.grain(227,.035); c.printwear(227,amount=.8)
    return {'flat_line_history':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.7, 1.16, 1.02          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_line_history', uv_(1024, 700), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'car_dark',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
