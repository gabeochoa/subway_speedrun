import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0), 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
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
ART={'flat_courtesy_doors':(808,1024),'flat_courtesy_seat':(808,1024),'flat_courtesy_pack':(808,1024)}
NAVY=(22,44,86); PAPER=(248,246,240); YEL=(246,190,34); RED=(200,52,42); SKY=(96,150,200)
def person_(c,x,y,s,col,legs=(),arms=(),head=None):
    # y is the feet. A pictogram person with shoulders and hips, and no face.
    for dx,dy in legs: c.line([(x+(16*s if dx>0 else -16*s),y-126*s),(x+dx*s,y+dy*s)],(38,42,58),30*s)
    for dx,dy in legs: c.ell(x+dx*s-26*s,y+dy*s-8*s,x+dx*s+30*s,y+dy*s+10*s,(28,28,34))
    c.poly([(x-40*s,y-224*s),(x+40*s,y-224*s),(x+32*s,y-112*s),(x-32*s,y-112*s)],col)
    for dx,dy in arms: c.line([(x+(34*s if dx>0 else -34*s),y-212*s),(x+dx*s,y-212*s+dy*s)],col,27*s)
    for dx,dy in arms: c.circ(x+dx*s,y-212*s+dy*s,15*s,(222,188,160))
    c.circ(x,y-258*s,32*s,head or (222,188,160))
    c.arc(x-32*s,y-290*s,x+32*s,y-226*s,180,360,(38,34,36),20*s)
def base_(head,sub):
    c=C_(808,1024,PAPER)
    c.rect(0,0,808,86,NAVY); c.text(404,44,"A LITTLE ROOM FOR EVERYONE",'hvb',19,PAPER,'mm',track=3.4)
    c.text(404,830,head,'hvb',62,NAVY,'mm')
    c.text(404,908,sub,'hv',24,(92,98,112),'mm')
    c.line([(240,962),(568,962)],YEL,7)
    return c
def doors_():
    c=base_("Let people off first.","The train isn't going anywhere without you.")
    # the side of a train, doors open in the middle
    c.rrect(44,168,764,590,26,(176,186,198)); c.rect(44,168,764,214,(120,134,152)); c.rect(44,540,764,590,(90,104,124))
    c.line([(44,500),(764,500)],(120,134,152),5)
    for x in (84,196,548,660): c.rrect(x,244,x+92,382,18,(30,48,76)); c.rrect(x+8,252,x+84,330,12,(64,96,140))
    c.rect(322,190,486,586,(252,220,156))            # the lit doorway
    c.rect(308,180,330,596,(90,104,124)); c.rect(478,180,500,596,(90,104,124))
    c.line([(404,190),(404,586)],(214,178,112),4)
    c.circ(404,158,30,(167,169,172)); c.text(404,160,"L",'hvb',34,PAPER,'mm')
    c.rect(0,646,808,700,(226,224,216)); c.rect(0,646,808,664,YEL)  # platform edge
    # one person getting off, two waiting well clear of the doors
    person_(c,404,700,1.06,RED,legs=((-52,0),(58,-6)),arms=((-78,86),(84,66)))
    person_(c,150,700,.96,NAVY,legs=((-34,0),(34,0)),arms=((-58,96),(58,96)))
    person_(c,664,700,.96,(24,110,96),legs=((-34,0),(34,0)),arms=((-58,96),(58,96)))
    c.poly([(370,716),(438,716),(404,762)],RED)
    return c
def seat_():
    c=base_("One seat each.","Your bag is not tired. Somebody standing is.")
    # a bench of four seats, three taken properly
    for k in range(4):
        x=84+k*168
        c.rrect(x,300,x+150,540,22,SKY if k!=2 else (196,216,234))
        c.rrect(x+12,318,x+138,430,16,(120,172,216) if k!=2 else (214,230,242))
        c.rrect(x-4,522,x+154,576,18,(70,118,170))
    c.rect(60,576,748,600,(60,74,96))
    for x in (120,688): c.rect(x,600,x+26,700,(60,74,96))
    c.rect(0,700,808,724,(226,224,216))
    def seated(x,col,skin):
        c.poly([(x-44,322),(x+44,322),(x+36,510),(x-36,510)],col); c.circ(x,286,34,skin); c.arc(x-34,252,x+34,320,180,360,(38,34,36),20)
        c.line([(x-20,506),(x-42,556)],(40,42,54),36); c.line([(x+20,506),(x+42,556)],(40,42,54),36)
        c.line([(x-42,556),(x-44,700)],(40,42,54),30); c.line([(x+42,556),(x+44,700)],(40,42,54),30)
        c.line([(x-40,350),(x-34,500)],col,28); c.line([(x+40,350),(x+34,500)],col,28); c.circ(x-34,506,14,skin); c.circ(x+34,506,14,skin)
        c.ell(x-72,690,x-18,714,(30,30,36)); c.ell(x+18,690,x+72,714,(30,30,36))
    seated(158,RED,(150,104,78)); seated(326,NAVY,(232,196,170)); seated(662,(24,110,96),(96,66,50))
    # the empty seat, and a bag that has sensibly gone on the floor
    c.rrect(452,626,536,706,18,(238,160,44)); c.arc(470,588,518,650,180,360,(180,114,28),9)
    c.line([(452,660),(536,660)],(198,124,32),6)
    c.circ(494,392,42,None,(24,110,96),7); c.line([(472,392),(488,410),(520,368)],(24,110,96),9)
    return c
def pack_():
    c=base_("Take off your backpack.","Down by your feet, it takes up half a person.")
    c.rect(0,690,808,724,(226,224,216))
    # a crowded car: straps to hold, people close, the pack on the floor
    c.line([(40,150),(768,150)],(120,134,152),10)
    for x in (150,330,510,690):
        c.line([(x,150),(x,206)],(90,104,124),7); c.circ(x,232,27,None,(90,104,124),8)
    person_(c,150,700,1.18,NAVY,legs=((-40,0),(40,0)),arms=((6,-118),(-66,92)))
    person_(c,650,700,1.18,(24,110,96),legs=((-40,0),(40,0)),arms=((52,-118),(66,92)))
    person_(c,404,700,1.30,RED,legs=((-56,0),(56,0)),arms=((-82,-132),(86,-132)))
    # the backpack between their feet, drawn like a real one
    c.rrect(336,548,472,706,44,(38,84,120))
    c.rrect(362,600,446,692,28,(28,66,98)); c.line([(362,626),(446,626)],(160,190,220),5)
    c.arc(376,516,432,572,180,360,(38,84,120),11)
    for s in (-1,1): c.arc(404+s*46-30,548,404+s*46+30,650,90 if s>0 else 270,270 if s>0 else 90,(24,58,88),10)
    c.rrect(384,566,424,592,8,YEL)
    return c
def paint():
    out={}
    for name,fn,seed in (('flat_courtesy_doors',doors_,51),('flat_courtesy_seat',seat_,53),('flat_courtesy_pack',pack_,57)):
        c=fn(); c.grain(seed,.028); c.printwear(seed); out[name]=sheet_(c.finish())
    return out

FLOOR=False
def frame_(mat):
    def build(m):
        w,h,b,r=.56,.71,1.03,.04
        m.box(-w/2-r,w/2+r,-.05,0,b-r,b+h+r,'car_dark',scale=.7)
        m.front(-.058,-w/2,w/2,b,b+h,mat,uv_(808,1024),-1)
        for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
            m.box(x0,x1,-.07,-.045,h0,h1,'car_dark',scale=.35)
        for x in (-w/2-r/2,w/2+r/2):
            for hh in (b-r/2,b+h+r/2): tube(m,(x,-.072,hh),'d',.008,.005,'steel',10)
    return build
def build(m): frame_('flat_courtesy_doors')(m)
PIECES={'courtesy_seat':frame_('flat_courtesy_seat'),'courtesy_pack':frame_('flat_courtesy_pack')}
