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
ART={f'shiny_birds_{k}':(420,h) for k,h in enumerate((640,760,1024,820,680))}
def tiles_(c,tile=10,seed=4):
    img=c.finish(); w,h=img.size; gw,gh=w//tile,h//tile
    small=np.asarray(img.resize((gw,gh),Image.BOX)).astype('f4')
    r=np.random.default_rng(seed); small*=r.normal(1,.07,(gh,gw,1))
    out=np.full((h,w,3),92,'f4')
    for j in range(gh):
        for i in range(gw):
            y,x=j*tile,i*tile; out[y+1:y+tile-1,x+1:x+tile-1]=small[j,i]
            out[y+1:y+3,x+1:x+tile-1]*=1.12; out[y+tile-3:y+tile-1,x+1:x+tile-1]*=.86
    return Image.fromarray(np.clip(out,0,255).astype('u1'))
def bird_(c,x,y,s,col,flap):
    # a pigeon in flight, one wing up and one down
    c.ell(x-46*s,y-14*s,x+46*s,y+18*s,col)
    c.circ(x+44*s,y-14*s,17*s,mix_(col,(40,60,90),.45))
    c.poly([(x+58*s,y-18*s),(x+82*s,y-10*s),(x+57*s,y-4*s)],(226,150,70))
    c.circ(x+48*s,y-18*s,4*s,(16,16,20))
    c.poly([(x-40*s,y),(x-96*s,y-26*s),(x-92*s,y+8*s),(x-96*s,y+30*s)],mix_(col,(30,34,50),.4))
    a=math.radians(flap)
    for sgn,shade in ((1,.15),(-1,.45)):
        tip=(x-10*s+sgn*24*s,y-sgn*118*s*math.cos(a)-30*s)
        c.poly([(x-26*s,y-6*s),(x+22*s,y-10*s),tip,(tip[0]-42*s,tip[1]+sgn*22*s)],mix_(col,(24,30,52),shade))
        for k in range(5): c.line([(x-8*s,y-8*s),(tip[0]-k*9*s,tip[1]+sgn*k*5*s)],mix_(col,(230,236,244),.35),3)
    c.ell(x+16*s,y-22*s,x+48*s,y+8*s,(70,140,130))   # the green on the neck
def panel_(k,h):
    c=C_(420,h,(190,210,224))
    skies=[((238,206,170),(170,190,210)),((232,200,176),(150,182,210)),((240,214,182),(140,178,212)),((228,204,190),(160,190,216)),((238,220,200),(180,200,222))]
    c.grad(0,0,420,h,*skies[k])
    r=np.random.default_rng(20+k)
    for _ in range(14): # clouds, in mosaic lumps
        x,y=r.uniform(-30,450),r.uniform(30,h*.8)
        for _ in range(9): c.circ(x+r.uniform(-50,50),y+r.uniform(-12,12),r.uniform(14,34),(246,240,230,190))
    # rooftops along the bottom, lower in each panel as the birds get higher
    top=h-90+k*16
    x=-10
    while x<440:
        w=r.uniform(50,100); bh=r.uniform(30,110)-k*8; col=tuple(r.choice([(120,96,90),(96,100,118),(150,116,96)]))
        c.rect(x,top-bh,x+w,h,col)
        for wx in np.arange(x+10,x+w-8,18):
            for wy in np.arange(top-bh+14,h-12,26): c.rect(wx,wy,wx+8,wy+12,(250,216,160) if r.random()<.4 else (66,76,98))
        x+=w+5
    cols=[(128,134,156),(96,104,136),(160,150,170),(80,90,120)]
    n=[2,4,7,5,3][k]
    for j in range(n):
        x=70+ (j*97+k*53)%300; y=h*.72-j*(h*.085)-k*18; s=.62+((j*37)%40)/80
        bird_(c,x,y,s,cols[j%4],(j*53+k*30)%80-20)
    c.rect(0,0,420,h,None,(52,74,86),22)
    return tiles_(c,10,20+k)
def paint(): return {f'shiny_birds_{k}':sheet_(panel_(k,h)) for k,h in enumerate((640,760,1024,820,680))}

FLOOR=False
def panel_mesh_(k,ht,art_h):
    def build(m):
        w,b=.46,2.34-ht
        m.box(-w/2-.04,w/2+.04,-.035,0,b-.04,b+ht+.04,'cream',scale=.6)
        m.front(-.042,-w/2,w/2,b,b+ht,f'shiny_birds_{k}',uv_(420,art_h),-1)
    return build
# physical heights follow the art, so the row rises and falls like the birds
def build(m): panel_mesh_(0,.70,640)(m)
PIECES={f'birds_panel_{k}':panel_mesh_(k,ht,ah) for k,(ht,ah) in enumerate(((.70,640),(.83,760),(1.12,1024),(.90,820),(.75,680))) if k}
