import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0), 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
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
ART={'flat_red_panda_zoo':(716,1024)}
def paint():
    c=C_(716,1024,(22,54,44)); CREAM=(242,232,210); RUST=(172,76,38); DARK=(70,34,24)
    c.grad(0,0,716,1024,(30,72,56),(14,40,34))
    r=np.random.default_rng(5)
    # bamboo, back then front, and leaves in a few greens
    for depth,(col,w,alpha) in enumerate((((24,64,50),16,255),((38,92,66),22,255))):
        for x in ([30,110,620,690,540] if depth==0 else [64,660]):
            lean=r.uniform(-26,26)
            c.line([(x,1024),(x+lean,0)],col,w)
            c.line([(x-w*.28,1024),(x+lean-w*.28,0)],mix_(col,(180,220,180),.30),4)
            for y in range(70,1024,148): c.line([(x+lean*(1024-y)/1024-w/2,y),(x+lean*(1024-y)/1024+w/2,y)],mix_(col,(8,30,26),.4),6)
            for y in range(110,980,120):
                for s in (-1,1):
                    for k in range(4):
                        a=r.uniform(-.5,.9); ln=r.uniform(46,104); bx=x+lean*(1024-y)/1024
                        ex,ey=bx+s*ln*math.cos(a*.6),y-ln*math.sin(a)*.55-k*8
                        c.poly([(bx,y),(bx+(ex-bx)*.45,y+(ey-y)*.45-10),(ex,ey),(bx+(ex-bx)*.5,y+(ey-y)*.5+8)],mix_((34,88,60),(110,160,104),r.random()*.7))
    # the branch
    c.line([(-20,646),(240,600),(500,612),(736,560)],(74,56,42),46)
    c.line([(-20,632),(240,588),(500,600),(736,548)],(116,92,66),18)
    for _ in range(70):
        x=r.uniform(0,716); y=622-42*math.sin(x/240)+r.uniform(-16,16); c.line([(x,y),(x+r.uniform(18,70),y+r.uniform(-5,5))],(52,40,30,150),3)
    c.line([(530,606),(660,500)],(74,56,42),18); c.line([(140,618),(70,530)],(74,56,42),14)
    # tail first: a thick striped curl round the branch
    path=[]
    for k in range(90):
        t=k/89; a=math.radians(200-t*300); rad=150-44*t
        path.append((470+rad*math.cos(a)*1.12,612+rad*math.sin(a)*.74))
    for k,(x,y) in enumerate(path):
        w=52-26*(k/len(path)); col=CREAM if (k//7)%2 else RUST
        c.circ(x,y,w,mix_(col,DARK,.18))
    for k,(x,y) in enumerate(path):
        w=52-26*(k/len(path)); col=CREAM if (k//7)%2 else RUST
        c.circ(x-w*.18,y-w*.24,w*.82,col)
    # body, curled, with fur laid over the flat shapes
    c.ell(150,404,580,650,DARK)
    c.ell(142,386,574,638,RUST)
    c.ell(190,404,540,560,mix_(RUST,(226,140,80),.55))
    r=np.random.default_rng(15)
    for _ in range(1500):
        a=r.uniform(0,6.28); q=math.sqrt(r.random()); x=358+205*q*math.cos(a); y=512+118*q*math.sin(a); ln=r.uniform(8,24)
        col=mix_((226,150,92),(120,52,28),r.random())
        c.line([(x,y),(x+ln,y+r.uniform(2,9))],(*col,int(r.uniform(70,190))),2.4)
    # legs tucked under, dark paws over the branch
    for x in (238,452):
        c.rrect(x,566,x+74,664,34,DARK); c.ell(x-6,632,x+86,682,(46,28,24))
        for k in range(4): c.line([(x+14+k*18,640),(x+14+k*18,668)],(20,14,12),3)
    # head resting on the body, facing us, fast asleep
    hx,hy=246,452
    for s in (-1,1): # ears, white-rimmed
        c.ell(hx+s*88-52,hy-128,hx+s*88+52,hy-24,CREAM); c.ell(hx+s*88-36,hy-112,hx+s*88+36,hy-38,DARK)
    c.ell(hx-124,hy-104,hx+124,hy+112,RUST)
    c.ell(hx-104,hy-58,hx+104,hy+112,(246,236,218))       # pale face
    c.poly([(hx-104,hy-40),(hx-38,hy-86),(hx,hy-58),(hx+38,hy-86),(hx+104,hy-40),(hx+70,hy-96),(hx-70,hy-96)],RUST)
    for s in (-1,1): # tear marks and closed eyes
        c.poly([(hx+s*34,hy+6),(hx+s*66,hy+2),(hx+s*76,hy+96),(hx+s*44,hy+104)],(128,62,36))
        c.arc(hx+s*50-34,hy-16,hx+s*50+34,hy+26,15,165,(40,24,20),6)
        c.ell(hx+s*50-30,hy-58,hx+s*50+30,hy-34,(250,242,228))  # pale brow spots
    c.ell(hx-46,hy+44,hx+46,hy+104,(250,244,230))
    c.ell(hx-20,hy+48,hx+20,hy+76,(38,26,26)); c.circ(hx-6,hy+56,5,(220,200,190))
    c.arc(hx-26,hy+66,hx+2,hy+98,20,150,(70,44,38),4); c.arc(hx-2,hy+66,hx+26,hy+98,30,160,(70,44,38),4)
    r=np.random.default_rng(21)
    for _ in range(420): # fur on the head too
        a=r.uniform(0,6.28); q=math.sqrt(r.random()); x=hx+118*q*math.cos(a); y=hy+100*q*math.sin(a)
        c.line([(x,y),(x+r.uniform(5,15),y+r.uniform(1,6))],(120,66,40,int(r.uniform(24,80))),2)
    c.text(358,116,"Naps, daily.",'baskb',82,CREAM,'mm')
    c.text(358,182,"The red pandas are asleep by two. Come anyway.",'hv',22,(206,222,204),'mm')
    c.line([(120,892),(596,892)],(242,232,210,110),1.5)
    c.text(358,938,"THE BOROUGH ZOO",'hvb',24,CREAM,'mm',track=5)
    c.text(358,982,"Open every day but Monday  ·  Free on Wednesdays for children",'hv',16,(190,208,192),'mm')
    c.grain(33,.05); c.printwear(33)
    return {'flat_red_panda_zoo':sheet_(c.finish())}

FLOOR = False
# A framed poster flat on the wall: its back is at d 0, the paper sits behind a metal
# rail all the way round, and the whole thing is 0.07 m deep, like the frames already here.
def build(m):
    w, h, b = 1.05, 1.5, 0.63          # the paper, and how high its bottom edge is
    r = 0.045                               # how much rail shows round it
    m.box(-w/2-r, w/2+r, -0.07+.02, 0, b-r, b+h+r, 'car_dark', scale=.7)
    m.front(-0.07+.012, -w/2, w/2, b, b+h, 'flat_red_panda_zoo', uv_(716, 1024), -1)
    for x0,x1,h0,h1 in ((-w/2-r,w/2+r,b+h,b+h+r),(-w/2-r,w/2+r,b-r,b),(-w/2-r,-w/2,b,b+h),(w/2,w/2+r,b,b+h)):
        m.box(x0,x1,-0.07,-0.07+.025,h0,h1,'brushed',scale=.35)
    for x in (-w/2-r/2, w/2+r/2):
        for hh in (b-r/2, b+h+r/2): tube(m,(x,-0.07-.002,hh),'d',.008,.005,'steel',10)
