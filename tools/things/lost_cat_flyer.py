import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0), 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'black': ('/System/Library/Fonts/Supplemental/Arial Black.ttf', 0),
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
ART={'decal_lost_cat':(792,1024)}
def paint():
    c=C_(792,1024,alpha=True); INK=(30,30,34); PAPER=(250,248,240,255)
    # the sheet, with the bottom strips somebody has already taken
    c.rect(26,30,766,884,PAPER)
    strips=[1,1,0,1,0,0,1,0,1,1]
    for k,there in enumerate(strips):
        x=26+k*74
        if there:
            c.rect(x+3,884,x+71,1006,PAPER)
            c.rotated(x+37,946,"212-555-0119",'hvb',17,INK,90)
        else:
            c.poly([(x+3,884),(x+71,884),(x+60,906),(x+38,896),(x+14,910)],PAPER)
    c.line([(26,884),(766,884)],(190,186,176),2)
    for k in range(11): c.line([(26+k*74,884),(26+k*74,1006)],(205,200,190),1.5)
    # tape
    for x,y,a in ((120,34,-24),(680,30,18)):
        q=C_(160,54,alpha=True); q.rect(4,6,156,48,(232,220,178,190))
        for k in range(18): q.line([(8+k*8,8),(14+k*8,46)],(210,196,150,90),2)
        r=q.i.rotate(a,expand=True,resample=Image.BICUBIC); c.i.paste(r,(int(x*2-r.width/2),int(y*2-r.height/2)),r); c.d=ImageDraw.Draw(c.i,'RGBA')
    c.text(396,116,"LOST CAT",'black',92,INK,'mm')
    c.line([(90,178),(702,178)],INK,5)
    # Biscuit, drawn from a photograph by somebody who misses him
    GREY=(128,128,136); DARK=(74,74,84); LIGHT=(198,198,202)
    c.line([(520,610),(620,626),(678,596),(672,540)],GREY,52)  # tail round his feet
    for x,y in ((596,622),(646,606),(676,566)): c.line([(x-8,y+22),(x+14,y-20)],DARK,12)
    c.ell(252,386,560,636,GREY)                                          # body
    c.ell(322,430,492,636,LIGHT)                                         # chest
    for k in range(7): # tabby stripes down the back
        x=268+k*18; c.line([(x,410+k*6),(x+34,470+k*8)],DARK,9)
        x=544-k*18; c.line([(x,410+k*6),(x-34,470+k*8)],DARK,9)
    for s in (-1,1):
        c.rrect(406+s*54-25,520,406+s*54+25,632,22,GREY)
        c.ell(406+s*54-38,606,406+s*54+38,646,LIGHT)
        for k in (-14,0,14): c.line([(406+s*54+k,618),(406+s*54+k,640)],DARK,3)
    for s in (-1,1): # ears
        c.poly([(406+s*58,330),(406+s*112,226),(406+s*132,348)],GREY)
        c.poly([(406+s*78,322),(406+s*104,262),(406+s*114,334)],(224,170,164))
    c.ell(282,282,530,486,GREY)
    c.ell(330,366,482,486,LIGHT)
    for k in range(-2,3): c.line([(406+k*24,292),(406+k*18,344)],DARK,8) # forehead M
    for s in (-1,1):
        c.ell(406+s*58-36,356,406+s*58+36,408,(232,176,64))
        c.ell(406+s*58-9,362,406+s*58+9,402,(18,18,22)); c.circ(406+s*58-10,374,6,(255,250,235))
        c.line([(406+s*96,420),(406+s*150,404)],(150,150,158),3); c.line([(406+s*96,436),(406+s*154,436)],(150,150,158),3); c.line([(406+s*96,452),(406+s*148,468)],(150,150,158),3)
    c.poly([(388,428),(424,428),(406,450)],(206,120,118))
    c.arc(372,434,408,474,20,140,DARK,4); c.arc(404,434,440,474,40,160,DARK,4)
    c.arc(316,430,496,530,20,160,(196,44,40),14)                          # red collar
    c.circ(406,508,17,(238,196,80)); c.line([(392,514),(420,514)],(170,130,40),3)
    c.text(396,700,"BISCUIT",'hvb',44,INK,'mm',track=4)
    c.text(396,756,"Grey tabby, red collar, very loud. Last seen on 15th St\nby the park, Tuesday night. He is friendly and he is lost.",'hv',22,(70,68,72),'mm',spacing=31)
    c.text(396,842,"REWARD  ·  212-555-0119",'hvb',26,(196,44,40),'mm',track=1.5)
    c.grain(67,.025)
    return {'decal_lost_cat':sheet_(c.finish())}

FLOOR = False
# Paper taped straight to the wall. The sheet is in three strips so the bottom can curl
# away a little, the way a flyer does after a day down here.
def build(m):
    w, h, b = 0.24, 0.31, 1.34
    rows = [(0.0, .55, -.004, -.004), (.55, .86, -.004, -.012), (.86, 1.0, -.012, -.035)]
    for t0,t1,d0,d1 in rows:
        u = uv_(792, 1024)
        pts = [(-w/2,d1,b+h*(1-t1)),(w/2,d1,b+h*(1-t1)),(w/2,d0,b+h*(1-t0)),(-w/2,d0,b+h*(1-t0))]
        m.poly(pts, 'decal_lost_cat', [(0,u[3]*t1),(u[2],u[3]*t1),(u[2],u[3]*t0),(0,u[3]*t0)])
