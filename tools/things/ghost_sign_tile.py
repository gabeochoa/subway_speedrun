import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'timesb': ('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', 0),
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
ART={'decal_ghost_sign':(1024,700)}
def paint():
    # transparent around the uncovered patch, so the station's own tile frames it
    c=C_(1024,700,alpha=True); r=np.random.default_rng(14)
    # an irregular patch where the newer tile has come away
    pts=[]
    for k in range(28):
        a=k/28*2*math.pi; rad=1+r.uniform(-.09,.07)
        pts.append((512+470*rad*math.cos(a),350+310*rad*math.sin(a)))
    c.poly(pts,(214,198,172,255))
    # the old wall under it: plaster, stains, the ghost of the tile grid
    def stains(q):
        for _ in range(60):
            x,y=r.uniform(40,990),r.uniform(30,680); rad=r.uniform(16,90)
            q.ell(x-rad,y-rad*.6,x+rad,y+rad*.6,(150,126,96,int(r.uniform(24,90))))
    c.layer(stains,blur=10)
    for x in range(0,1024,86): c.line([(x,0),(x,700)],(180,164,140,90),3)
    for y in range(0,700,58): c.line([(0,y),(1024,y)],(180,164,140,90),3)
    # the painted sign itself, a century old and still selling
    RED=(146,52,42,235); NAVY=(38,52,86,235); CREAM=(240,226,196,255)
    c.rect(112,96,912,604,None,NAVY,7); c.rect(132,116,892,584,None,RED,3)
    c.text(512,204,"HARTMANN'S",'timesb',104,NAVY,'mm',track=1)
    c.line([(220,272),(804,272)],RED,5)
    c.text(512,356,"OYSTER HOUSE",'timesb',76,RED,'mm',track=6)
    c.text(512,446,"Chops  ·  Steaks  ·  Oysters in every style",'georgiai',34,NAVY,'mm')
    c.text(512,536,"14TH STREET, UP THE STAIRS      15 CENTS",'hvb',24,NAVY,'mm',track=2.4)
    # wear it back: plaster lost, paint gone in patches, a crack
    img=np.asarray(c.i).astype('f4'); h,w=img.shape[:2]
    n=noise(h//2,w//2,[(60,1),(14,.7),(5,.5)],19).repeat(2,0).repeat(2,1)[:h,:w]
    gone=np.clip((n-.52)*4,0,1)[...,None]
    img[...,:3]=img[...,:3]*(1-gone*.82)+np.array([208,192,166])*gone*.82
    c.i=Image.fromarray(np.clip(img,0,255).astype('u1'),'RGBA'); c.d=ImageDraw.Draw(c.i,'RGBA')
    pts=[(180,60),(300,180),(276,300),(390,430),(360,660)]; c.line(pts,(110,94,76,170),4)
    # broken tile edges round the patch, still stuck on in places
    for k in range(70):
        a=r.uniform(0,6.28); x=512+468*math.cos(a); y=350+308*math.sin(a); s=r.uniform(8,24)
        if r.random()<.72:
            c.poly([(x-s,y),(x,y-s*.7),(x+s,y-s*.2),(x+s*.5,y+s*.7),(x-s*.6,y+s*.6)],(238,240,238,255))
            c.poly([(x-s,y),(x,y-s*.7),(x+s,y-s*.2),(x+s*.5,y+s*.7),(x-s*.6,y+s*.6)],None,(170,174,172,255),2)
    c.grain(127,.06)
    return {'decal_ghost_sign':sheet_(c.finish())}

FLOOR = False
# Paper taped straight to the wall. The sheet is in three strips so the bottom can curl
# away a little, the way a flyer does after a day down here.
def build(m):
    w, h, b = 1.9, 1.3, 0.92
    rows = [(0.0, .55, -.004, -.004), (.55, .86, -.004, -.012), (.86, 1.0, -.012, -.035)]
    for t0,t1,d0,d1 in rows:
        u = uv_(1024, 700)
        pts = [(-w/2,d1,b+h*(1-t1)),(w/2,d1,b+h*(1-t1)),(w/2,d0,b+h*(1-t0)),(-w/2,d0,b+h*(1-t0))]
        m.poly(pts, 'decal_ghost_sign', [(0,u[3]*t1),(u[2],u[3]*t1),(u[2],u[3]*t0),(0,u[3]*t0)])
