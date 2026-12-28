import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'baskb': ('/System/Library/Fonts/Supplemental/Baskerville.ttc', 1),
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
ART={'flat_hotel_everywhere':(716,1024)}
def paint():
    c=C_(716,1024,(18,24,54)); c.grad(0,0,716,1024,(30,38,82),(11,15,40))
    brass=(196,158,92); bright=(232,198,128); dark=(74,58,38)
    cities=[("PARIS",(238,168,116),(122,82,88)),("NEW YORK",(96,146,196),(42,50,86)),("TOKYO",(52,116,140),(24,42,72))]
    # The canopy and the curved drum of a revolving door, straight on.
    c.ell(92,848,624,896,(5,8,24,150))
    c.rrect(72,232,644,282,10,brass); c.rect(72,266,644,282,dark)
    for x in range(118,630,64): c.circ(x,258,8,(255,226,160)); c.circ(x,258,15,(255,220,150,55))
    c.rect(84,282,632,862,dark)
    for x0,x1 in ((84,116),(600,632)):       # curved glass returns at the sides
        c.rect(x0,282,x1,862,(34,48,88))
        for k in range(4): c.line([(x0+5+k*7,282),(x0+5+k*7,862)],(90,112,158,120),3)
    r=np.random.default_rng(31)
    for i,(name,sky,stone) in enumerate(cities):
        x=124+i*164; c.rect(x,290,x+148,862,brass); c.rect(x+9,300,x+139,758,sky)
        # a skyline in the glass, built the way that city builds
        xx=x+9; tops=[]
        while xx<x+132:
            w=int(r.uniform(20,38)); h=int(r.uniform(*[(255,325),(285,355),(275,365)][i])); top=758-h; col=mix_(stone,sky,r.uniform(0,.28))
            c.rect(xx,top,xx+w,758,col); tops.append((xx,w,top,col))
            if i==0:      # mansard roofs, chimneys and dormers
                c.poly([(xx-2,top),(xx+w+2,top),(xx+w-7,top-30),(xx+7,top-30)],(66,66,88))
                c.rect(xx+w-12,top-48,xx+w-5,top-28,(96,70,74))
                for dx in (6,w-15): c.rrect(xx+dx,top-22,xx+dx+9,top-4,3,(240,210,170))
            elif i==1:    # setbacks, a water tower, antennas
                c.rect(xx+4,top-24,xx+w-4,top,col)
                if w>30:
                    c.line([(xx+8,top-24),(xx+11,top-42)],(30,34,60),4); c.line([(xx+w-8,top-24),(xx+w-11,top-42)],(30,34,60),4)
                    c.rrect(xx+7,top-72,xx+w-7,top-40,6,(104,78,70)); c.poly([(xx+5,top-70),(xx+w-5,top-70),(xx+w//2,top-90)],(72,56,58))
                else: c.line([(xx+w//2,top-24),(xx+w//2,top-72)],(30,34,60),4)
            else:         # rooftop boxes, antennas and blank vertical signs
                c.rect(xx+5,top-18,xx+w-8,top,col); c.line([(xx+w//2,top-18),(xx+w//2,top-66)],(18,28,54),4)
                if w>28: c.rrect(xx+w-11,top+28,xx+w-2,top+112,3,(232,120,110) if xx%2 else (120,220,210))
            for wy in range(top+16,742,26):
                for wx in range(xx+5,xx+w-6,12):
                    if r.random()>.38: c.rect(wx,wy,wx+6,wy+10,(255,224,158) if r.random()>.3 else (170,200,230))
            xx+=w+2
        c.poly([(x+22,758),(x+78,300),(x+108,300),(x+58,758)],(255,255,255,34))   # glass sheen, inside the panel only
        c.rect(x+9,604,x+139,620,bright)          # push bar
        c.rect(x+9,758,x+139,852,(58,46,34))      # kick plate
        c.rrect(x+10,782,x+138,828,5,(238,214,170))
        c.text(x+74,806,name,'hvb',20 if len(name)>6 else 23,(52,44,48),'mm')
        for dx in (16,132):
            for yy in (310,748): c.circ(x+dx,yy,4,dark)
    for x in (288,452): c.rect(x-6,282,x+6,862,bright)   # the mullions between wings
    c.textfit(358,70,"HOTEL",'baskb',88,520,(255,240,215),'mm',track=14)
    c.textfit(358,168,"EVERYWHERE",'baskb',70,660,(232,196,122),'mm',track=2)
    c.text(358,946,"CHECK IN ANYWHERE. WAKE UP SOMEWHERE ELSE.",'hvb',24,(214,224,248),'mm')
    c.grain(503,.03); c.printwear(503,amount=.35); return {'flat_hotel_everywhere':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.63          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_hotel_everywhere', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
