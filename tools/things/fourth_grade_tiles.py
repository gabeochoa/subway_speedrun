import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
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
ART={'shiny_kid_tiles':(1024,1024)}
def paint():
    c=C_(1024,1024,(150,150,146)); r=np.random.default_rng(23)
    # a hundred hand painted tiles, no two alike, a few of them very good
    pals=[(206,64,54),(44,96,170),(246,190,60),(62,150,96),(240,130,60),(130,80,170),(70,170,190)]
    for gy in range(10):
        for gx in range(10):
            x,y=gx*102.4,gy*102.4; s=102.4
            bg=tuple(r.choice([(250,248,240),(240,246,250),(252,244,226),(238,250,238)]))
            c.rect(x+3,y+3,x+s-3,y+s-3,bg)
            col=tuple(pals[r.integers(0,len(pals))]); col2=tuple(pals[r.integers(0,len(pals))]); k=int(r.integers(0,10))
            cx,cy=x+s/2,y+s/2
            if k==0: # train
                c.rrect(x+10,y+36,x+92,y+74,7,col); 
                for wx in range(4): c.rect(x+18+wx*19,y+44,x+32+wx*19,y+60,(250,230,170))
                c.circ(x+28,y+80,8,(40,40,50)); c.circ(x+76,y+80,8,(40,40,50)); c.line([(x+4,y+90),(x+98,y+90)],(90,90,100),4)
            elif k==1: # sun and house
                c.circ(x+80,y+24,15,(250,206,60)); c.rect(x+22,y+52,x+72,y+92,col); c.poly([(x+16,y+54),(x+47,y+28),(x+78,y+54)],col2); c.rect(x+40,y+68,x+54,y+92,(90,70,60))
            elif k==2: # flower
                c.line([(cx,y+96),(cx,cy+12)],(62,150,96),6)
                for a in range(0,360,51): c.circ(cx+24*math.cos(math.radians(a)),cy-8+24*math.sin(math.radians(a)),15,col)
                c.circ(cx,cy-8,14,(250,206,60))
            elif k==3: # cat or dog
                c.ell(x+18,y+48,x+78,y+88,col); c.circ(x+76,y+46,19,col)
                c.poly([(x+62,y+36),(x+66,y+14),(x+78,y+30)],col); c.poly([(x+80,y+30),(x+92,y+14),(x+94,y+38)],col)
                c.line([(x+20,y+56),(x+6,y+32)],col,8); c.circ(x+82,y+44,3,(20,20,26))
            elif k==4: # handprint
                c.ell(cx-24,cy-6,cx+24,cy+42,col)
                for a,ln in ((-60,42),(-30,54),(0,58),(30,52),(62,38)):
                    c.line([(cx,cy+8),(cx+ln*math.sin(math.radians(a)),cy+8-ln*math.cos(math.radians(a)))],col,15)
            elif k==5: # skyline
                bx=x+6
                while bx<x+92:
                    w=r.uniform(14,26); h=r.uniform(34,78); c.rect(bx,y+96-h,bx+w,y+96,col if r.random()<.6 else col2)
                    for _ in range(5): c.rect(r.uniform(bx+3,bx+w-8),r.uniform(y+100-h,y+86),r.uniform(bx+8,bx+w-3),0,(1,2,3)) if False else None
                    bx+=w+3
                c.circ(x+84,y+20,11,(250,206,60))
            elif k==6: # rainbow
                for j,col3 in enumerate(pals[:5]): c.arc(x+8+j*9,y+18+j*9,x+96-j*9,y+116-j*4,180,360,col3,9)
                c.circ(x+20,y+82,14,(240,244,250)); c.circ(x+84,y+82,14,(240,244,250))
            elif k==7: # a letter of their name
                c.text(cx,cy,chr(65+(gx*3+gy*7)%26),'black',76,col,'mm')
                for _ in range(8): c.circ(r.uniform(x+8,x+96),r.uniform(y+8,y+96),4,col2)
            elif k==8: # fish
                c.rect(x+3,y+3,x+s-3,y+s-3,(150,200,232)); c.ell(x+16,y+38,x+78,y+74,col); c.poly([(x+74,y+56),(x+96,y+34),(x+96,y+78)],col2); c.circ(x+30,y+52,4,(20,20,26))
                for _ in range(9): c.circ(r.uniform(x+8,x+96),r.uniform(y+8,y+96),3,(240,250,255))
            else: # stars and a rocket, or just stars
                c.rect(x+3,y+3,x+s-3,y+s-3,(34,40,80))
                for _ in range(22): c.circ(r.uniform(x+6,x+98),r.uniform(y+6,y+98),r.uniform(1.5,4),(250,230,170))
                c.poly([(cx-13,y+78),(cx,y+12),(cx+13,y+78)],(240,240,246)); c.circ(cx,y+46,8,col); c.poly([(cx-10,y+78),(cx,y+98),(cx+10,y+78)],(240,140,50))
            c.rect(x+3,y+3,x+s-3,y+s-3,None,(120,122,118),2)
    c.grain(211,.05)
    return {'shiny_kid_tiles':sheet_(c.finish())}

FLOOR = False
# Tile set into the wall, a little proud of it, with a stone edge round it.
def build(m):
    w, h, b = 1.6, 1.6, 0.68
    m.box(-w/2-.05,w/2+.05,-.035,0,b-.05,b+h+.05,'cream',scale=.6)
    m.front(-.042,-w/2,w/2,b,b+h,'shiny_kid_tiles',uv_(1024,1024),-1)
