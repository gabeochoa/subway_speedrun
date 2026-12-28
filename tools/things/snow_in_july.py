import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'futurab': ('/System/Library/Fonts/Supplemental/Futura.ttc', 2),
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
ART={'flat_snow_july':(716,1024)}
def paint():
    sky=(92,174,224); c=C_(716,1024,sky); c.grad(0,0,716,1024,(116,196,240),(74,152,214))
    c.circ(626,118,58,(255,222,104)); c.circ(626,118,72,(255,226,130,45))
    # The umbrella goes up first: striped panels, scalloped edge, ribs, tip.
    c.line([(548,858),(462,372)],(110,82,64),10); c.arc(524,836,572,884,300,140,(110,82,64),9)
    for k in range(8):
        c.pie(232,252,694,492,180+k*22.5,180+(k+1)*22.5,(224,72,76) if k%2 else (252,244,230))
    for k in range(9):
        a=math.radians(180+k*22.5); c.line([(463,372),(463+231*math.cos(a),372+120*math.sin(a))],(150,92,80),5)
    for k in range(8):       # scallops cut back into the canopy edge
        x=261+k*58; c.circ(x,376,29,(96,178,228))
    c.line([(463,252),(463,214)],(110,82,64),8); c.circ(463,208,9,(224,72,76))
    c.poly([(0,1024),(0,868),(190,826),(430,876),(716,832),(716,1024)],(250,250,248))
    c.ell(150,842,500,892,(150,184,222,130))
    for x,y,w in ((60,902,150),(500,896,170),(180,930,120)): c.arc(x,y-16,x+w,y+16,190,340,(178,206,234),6)
    # Stick arms behind the body, branching the way twigs do.
    for sgn in (-1,1):
        c.line([(318+sgn*58,628),(318+sgn*168,548)],(96,70,54),11)
        for t,ln,up in ((.55,58,52),(.82,48,62),(1.0,42,30)):
            x=318+sgn*(58+110*t); y=628-80*t; c.line([(x,y),(x+sgn*ln*.5,y-up)],(96,70,54),7)
    for x,y,rr in ((318,788,126),(318,626,92),(318,488,66)):   # shaded snow, not flat discs
        c.circ(x+13,y+10,rr,(176,206,236)); c.circ(x,y,rr,(255,255,255))
        c.arc(x-rr+14,y-rr+20,x+rr-30,y+rr-44,120,250,(214,232,248),10)
    c.poly([(262,548),(374,548),(360,592),(318,578),(276,592)],(206,64,72))   # scarf, knot and fringe
    c.poly([(348,578),(388,588),(378,690),(342,680)],(190,56,68))
    for x in range(346,382,8): c.line([(x,684),(x-3,716)],(190,56,68),5)
    c.circ(356,572,20,(220,78,86))
    for sgn in (-1,1):       # sunglasses, temples running to the sides of the head
        c.line([(318+sgn*52,478),(318+sgn*70,466)],(25,28,40),8)
        x0,x1=sorted((318+sgn*54,318+sgn*8)); c.rrect(x0,462,x1,502,15,(25,28,40))
        c.poly([(318+sgn*44,500),(318+sgn*24,464),(318+sgn*12,464),(318+sgn*30,500)],(120,170,220,120))
    c.line([(310,478),(326,478)],(25,28,40),8)
    c.poly([(320,506),(414,522),(320,532)],(242,134,52))       # the carrot, ridged
    for x in (348,372,394): c.line([(x,510+(x-320)*.14),(x,530-(x-320)*.07)],(198,100,42),5)
    for k in range(5):       # coal smile and buttons
        a=math.radians(35+k*28); c.circ(318+38*math.cos(a)-8,518+30*math.sin(a),6,(40,45,65))
    for y in (622,668,714): c.circ(310,y,11,(40,45,65)); c.circ(306,y-4,4,(110,120,150))
    c.rrect(548,796,632,872,8,(70,150,190)); c.rect(540,784,640,802,(52,122,164))   # a beach pail
    c.arc(548,742,632,812,180,360,(52,122,164),7)
    r=np.random.default_rng(12)
    for _ in range(340):     # snow over the picture only, never over the words
        c.circ(r.uniform(0,716),r.uniform(292,872),r.uniform(2,5.5),(255,255,255,225))
    c.textfit(58,84,"SNOW IN",'futurab',84,470,(255,255,255),'lm')
    c.textfit(54,190,"JULY",'futurab',142,470,(255,255,255),'lm',track=2)
    c.text(358,972,"THE SUMMER MUSICAL  ·  WEST 42ND STREET",'hvb',24,(64,112,168),'mm')
    c.grain(581,.025); c.printwear(581,amount=.3); return {'flat_snow_july':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.535          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_snow_july', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
