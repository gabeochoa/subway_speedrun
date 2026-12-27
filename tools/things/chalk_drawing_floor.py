import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hand': ('/System/Library/Fonts/Noteworthy.ttc', 1),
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
ART={'decal_chalk_art':(1024,1024)}
def paint():
    c=C_(1024,1024,alpha=True); r=np.random.default_rng(31)
    # chalk on concrete: every stroke is a lot of small marks, never a solid fill
    def chalk(fn,col,n=1):
        for _ in range(n): fn(r.uniform(-7,7),r.uniform(-7,7),(*col,int(r.uniform(50,150))))
    def disc(cx,cy,rad,col,dense=900):
        for _ in range(dense):
            a=r.uniform(0,6.28); q=math.sqrt(r.random()); x=cx+rad*q*math.cos(a); y=cy+rad*.82*q*math.sin(a)
            c.line([(x,y),(x+r.uniform(8,30),y+r.uniform(-6,6))],(*col,int(r.uniform(110,240))),4)
    def outline(pts,col,w=10):
        for _ in range(7): c.line([(x+r.uniform(-5,5),y+r.uniform(-5,5)) for x,y in pts],(*col,110),w)
    # a whole train coming out of a tunnel, drawn big on the mezzanine floor
    disc(512,470,390,(44,66,150),700)
    for k in range(7):
        t=k/6; c.arc(150+t*150,130+t*110,880-t*130,800-t*70,180,360,(230,236,250,170),9)
    disc(512,500,250,(30,36,70),800)
    # train front
    disc(512,540,190,(150,170,220),1000)
    outline([(360,360),(664,360),(690,720),(334,720),(360,360)],(250,250,252),10)
    disc(430,500,62,(40,60,100),350); disc(594,500,62,(40,60,100),350)
    disc(386,680,34,(250,220,140),260); disc(638,680,34,(250,220,140),260)
    outline([(470,390),(554,390),(554,680),(470,680),(470,390)],(120,140,170),8)
    for x in (300,724): outline([(512,720),(x,1010)],(240,240,246),12)
    for k in range(7):
        y=740+k*40; w=190+k*26; outline([(512-w,y),(512+w,y)],(190,170,150),9)
    # stars / sparks and the artist's sign
    for _ in range(160):
        x,y=r.uniform(30,990),r.uniform(20,500); s=r.uniform(5,18)
        c.line([(x-s,y),(x+s,y)],(250,240,210,170),4); c.line([(x,y-s),(x,y+s)],(250,240,210,170),4)
    c.rotated(830,910,"thanks!",'hand',54,(250,250,252,220),-5)
    c.rotated(830,968,"M.  Dec 27",'hand',30,(230,230,240,200),-5)
    # half trodden away: shoeprints and worn patches take the chalk back off
    img=np.asarray(c.i).astype('f4'); h,w=img.shape[:2]
    n=noise(h//2,w//2,[(90,1),(22,.7)],37).repeat(2,0).repeat(2,1)[:h,:w]
    img[...,3]*=np.clip(1.35-n*.75,.25,1)
    c.i=Image.fromarray(np.clip(img,0,255).astype('u1'),'RGBA'); c.d=ImageDraw.Draw(c.i,'RGBA')
    for _ in range(50):
        x,y=r.uniform(60,960),r.uniform(300,1000); a=r.uniform(0,3.14)
        q=C_(60,110,alpha=True); q.ell(8,6,52,76,(0,0,0,150)); q.ell(12,80,48,106,(0,0,0,130))
        rr=q.i.rotate(math.degrees(a),expand=True,resample=Image.BICUBIC)
        # erase with the footprint
        base=c.i; mask=Image.new('L',base.size,255); mask.paste(Image.new('L',rr.size,70),(int(x*2-rr.width/2),int(y*2-rr.height/2)),rr.split()[3])
        c.i.putalpha(np.minimum(np.asarray(base.split()[3]),np.asarray(mask)).astype('u1') if False else Image.fromarray(np.minimum(np.asarray(base.split()[3]).astype(int),np.asarray(mask).astype(int)).astype('u1')))
        c.d=ImageDraw.Draw(c.i,'RGBA')
    return {'decal_chalk_art':sheet_(c.finish())}

def build(m):
    m.top(.008,-1.6,1.6,-1.6,1.6,'decal_chalk_art',uv_(1024,1024))
