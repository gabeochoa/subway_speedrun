# One corner of a pasted poster letting go, with last summer showing underneath.
import math
S_ = 2   # everything is drawn at twice size and shrunk, so diagonals stay clean
FONTS_ = {
 'hv': ('/System/Library/Fonts/HelveticaNeue.ttc', 0), 'hvb': ('/System/Library/Fonts/HelveticaNeue.ttc', 1),
 'hvck': ('/System/Library/Fonts/HelveticaNeue.ttc', 9),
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
W, H, BOTTOM = .86, 1.22, .68     # the sheet, and where its bottom sits. Change this line and the board follows
# The artwork is 716 by 1024, so a sheet this shape stretches it by under a percent.
PEEL = (.36, .47)                  # how much of the bottom and right edges has let go, in metres
ART = (716, 1024)

def peel_line_():
    """The hinge, in sheet metres from the top left: its two ends, the direction
    along it, and the direction across it toward the corner."""
    a = (W - PEEL[0], H); b = (W, H - PEEL[1])
    e = (b[0] - a[0], b[1] - a[1]); ln = math.hypot(*e); e = (e[0] / ln, e[1] / ln)
    return a, b, e, (-e[1], e[0]), ln

def older_():
    # last summer's soda, still there underneath
    old = C_(716, 1024, (250, 196, 64))
    old.grad(0, 0, 716, 1024, (252, 214, 92), (240, 150, 54))
    old.circ(520, 300, 190, (252, 232, 170))
    old.text(70, 150, "PLUM.", 'black', 130, (96, 32, 96), 'lm')
    old.text(74, 246, "fizzy, cold, loud", 'hvb', 36, (96, 32, 96), 'lm')
    for x, tilt in ((180, -8), (380, 5), (624, -4)):
        q = C_(180, 520, alpha=True)
        q.rrect(40, 60, 140, 500, 26, (118, 38, 116, 255)); q.rrect(58, 20, 122, 76, 12, (90, 28, 92, 255)); q.rect(70, 4, 110, 28, (210, 212, 216, 255))
        q.text(90, 270, "PLUM", 'black', 40, (250, 220, 240), 'mm')
        r = np.random.default_rng(x)
        for _ in range(50): q.circ(r.uniform(50, 130), r.uniform(80, 480), r.uniform(2, 7), (255, 230, 250, 180))
        rr = q.i.rotate(tilt, expand=True, resample=Image.BICUBIC); old.i.paste(rr, (int(x * 2 - rr.width / 2), int(620 * 2 - rr.height / 2)), rr); old.d = ImageDraw.Draw(old.i, 'RGBA')
    old.text(716 - 70, 964, "SUMMER IS SHORT", 'hvb', 22, (96, 32, 96), 'rm', track=3)
    # a season under another sheet dulls it, and the paste that held the new one left its marks
    def dull(q):
        q.rect(0, 0, 716, 1024, (226, 216, 196, 62))
        q.rect(0, 930, 716, 1024, (96, 80, 62, 70))
    old.layer(dull, blur=4)
    paste_scabs_(old, (330, 540, 716, 1024), 70, 9, 200)
    paste_scabs_(old, (0, 0, 716, 1024), 26, 10, 90)
    old.grain(163, .06)
    return old

def newest_():
    c = C_(716, 1024, (24, 28, 38))
    c.grad(0, 0, 716, 1024, (32, 38, 56), (16, 20, 32))
    r = np.random.default_rng(6)
    for _ in range(90): # speed lines
        y = r.uniform(240, 760); x = r.uniform(-40, 500); c.line([(x, y), (x + r.uniform(80, 340), y - r.uniform(10, 60))], (90, 200, 220, int(r.uniform(30, 150))), r.uniform(2, 6))
    def shoe(q):
        q.poly([(96, 640), (104, 520), (150, 452), (226, 420), (292, 438), (360, 500), (470, 556), (600, 592), (662, 626), (656, 676), (150, 676)], (226, 64, 48, 255))
        q.poly([(90, 620), (662, 640), (664, 692), (96, 692)], (250, 248, 242, 255))
        q.line([(96, 692), (664, 692)], (60, 70, 90, 255), 12)
        q.poly([(226, 420), (292, 438), (366, 512), (292, 548), (238, 500)], (250, 248, 242, 255))
        for k in range(6): q.line([(268 + k * 22, 452 + k * 14), (318 + k * 22, 430 + k * 14)], (30, 36, 52, 255), 9)
        q.poly([(104, 520), (150, 452), (226, 420), (210, 580), (120, 640)], (178, 42, 38, 255))
        q.line([(180, 676), (340, 540), (560, 600)], (250, 206, 80, 255), 16)
    c.layer(shoe)
    c.text(70, 128, "RUN THE", 'hvck', 92, (250, 248, 242), 'lm')
    c.text(70, 220, "TRANSFER.", 'hvck', 92, (90, 200, 220), 'lm')
    c.text(70, 820, "NEW LEGS", 'black', 44, (250, 248, 242), 'lm')
    c.text(70, 882, "Shoes for the stairs at Union Square.", 'hv', 22, (180, 190, 212), 'lm')
    c.text(70, 962, "newlegs.example", 'hv', 17, (130, 142, 170), 'lm')
    c.grain(157, .04)
    return c

def shadow_rect_():
    return (W - .62, H - .78, W + .055, H + .055)   # sheet metres the shadow picture covers, past the edges onto the board

def shadow_paint_():
    """Contact shadow along the hinge, with the softer smudge the ceiling light
    throws downward. The baked occlusion only samples polygon corners, so a
    broad flat poster behind a curl gets none of this by itself."""
    x0, y0, x1, y1 = shadow_rect_(); c = C_(256, 256, alpha=True)
    P = lambda x, y: ((x - x0) / (x1 - x0) * 256, (y - y0) / (y1 - y0) * 256)
    a, b, e, n, ln = peel_line_()
    hinge = [P(a[0] + e[0] * ln * t - n[0] * .030 * math.sin(math.pi * t),
               a[1] + e[1] * ln * t - n[1] * .030 * math.sin(math.pi * t)) for t in [i / 16 for i in range(17)]]
    corner = [P(W + .04, H - PEEL[1] + .02), P(W + .04, H + .04), P(W - PEEL[0] + .02, H + .04)]
    def broad(q): q.poly(hinge + corner, (38, 30, 26, 104))
    c.layer(broad, blur=13)                                  # the whole lifted triangle shades what is under it
    def down(q):                                             # and the light pushes the rest downward
        q.poly([(x - 4, y + 16) for x, y in hinge] + corner, (38, 30, 26, 66))
    c.layer(down, blur=17)
    def contact(q):
        q.line(hinge, (26, 20, 18, 205), 13)
        q.line([(x + 7, y + 7) for x, y in hinge], (26, 20, 18, 130), 17)
    c.layer(contact, blur=5)
    return c.finish()

def paint():
    return {'flat_peeling_poster': sheet_(newest_().finish()), 'flat_peeling_older': sheet_(older_().finish()),
            'soft_peeling_back': paper_back_(5), 'decal_peeling_shadow': shadow_paint_(),
            'flat_peeling_board': board_paint_(3)}

FLOOR = False
def build(m):
    board_(m, 'flat_peeling_board')
    uv = uv_(*ART)
    # the older poster, a centimetre out of register, because nobody pastes two sheets exactly on top of each other
    m.front(OLDER_D, -W / 2 - .009, W / 2 - .009, BOTTOM - .011, BOTTOM + H - .011, 'flat_peeling_older', uv, -1)
    x0, y0, x1, y1 = shadow_rect_()
    m.front(OLDER_D - .0014, -W / 2 + x0, -W / 2 + x1, BOTTOM + H - y1, BOTTOM + H - y0, 'decal_peeling_shadow', (0, 0, 1, 1), -1)
    a, b, e, n, ln = peel_line_()
    spots = [(.24, .30, .17, .0042), (.62, .18, .13, .0032), (.36, .78, .19, .0050), (.10, 1.02, .12, .0036), (.70, .52, .10, .0028)]
    def pt(u, v):
        x, y = u * W, v * H
        along = (x - a[0]) * e[0] + (y - a[1]) * e[1]; t = min(1.0, max(0.0, along / ln))
        # the failure front bows into the sheet, so the middle has let go further than the edges
        q = (x - a[0]) * n[0] + (y - a[1]) * n[1] + .030 * math.sin(math.pi * t) * (1 if 0 < along < ln else 0)
        lift = bubbles_(x, y, spots) + .003 * sm_((y - H + .09) / .09) * (1 - u) + .006 * math.exp(-abs(q) / .028)
        if q <= 0:
            return (-W / 2 + x, SHEET_D - lift, BOTTOM + H - y)
        bx, by = x - n[0] * q, y - n[1] * q
        # A clear hinge, then a curve that tightens toward the tip. The right
        # side has lifted further than the bottom, so the flap twists instead
        # of rolling like a tube, and ripples run out from the hinge.
        hinge = math.radians(19 + 17 * t); turn = .88 + .30 * t
        got, out = arc_(q, lambda s: hinge * (1 - math.exp(-s / .018)) + turn * (1.8 * s + 20 * s * s))
        out += .007 * math.sin(t * 17 + q * 20) * sm_(q / .07) * max(0.0, 1 - q / .42)
        return (-W / 2 + bx + n[0] * got, SHEET_D - lift * (1 - sm_(q / .06)) - .006 * math.exp(-abs(q) / .028) * sm_(q / .06) - out,
                BOTTOM + H - (by + n[1] * got))
    sheet_mesh_(m, pt, 30, 38, 'flat_peeling_poster', 'soft_peeling_back', uv, biasx=.55, biasy=.55)

# A paste board, not a glazed ad frame. Glazed frames hold a loose sheet behind
# glass and never meet a paste bucket; pasted paper lives on a shallow steel
# tray with a flat pale backer and a margin of stained board round the sheet.
MARGIN = .028          # board showing round the sheet
RAIL = .042
BOARD_D, OLDER_D, SHEET_D = -.023, -.0255, -.028

def sm_(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)
def arc_(q, ang):
    """Walk q metres along paper whose tangent has turned ang(s) radians from
    where it started. Gives how far the paper got along its old direction and
    how far it stands off the wall. Real curls come out of the angle turning
    faster as you go, so the radius tightens toward the tip by itself."""
    if q <= 0: return q, 0.0
    n = max(6, int(q / .006) + 1); a = o = 0.0
    for i in range(n):
        t = ang(q * (i + .5) / n); a += math.cos(t) * q / n; o += math.sin(t) * q / n
    return a, o
def bubbles_(x, y, spots):
    """Broad low paste bubbles, a few millimetres. Nothing pasted is flat."""
    return sum(h * math.exp(-(((x - cx) / r) ** 2 + ((y - cy) / (r * .8)) ** 2)) for cx, cy, r, h in spots)

def sheet_mesh_(m, pt, nx, ny, front, back, uvf=(0, 0, 1, 1), uvb=(0, 0, 1, 1), thick=.0022, biasx=0.0, biasy=0.0):
    """Real paper: a grid following pt(u, v), with the printed front, the pale
    back, and edge strips joining them. u runs left to right and v top to
    bottom, the way the artwork does. A bias crowds the grid toward one end,
    which is where a curl needs the polygons. Shading is smooth, from the
    shape itself, so a curve does not break into facets."""
    def spread(n, k): return [1 - (1 - i / n) ** (1 + k) if k >= 0 else (i / n) ** (1 - k) for i in range(n + 1)]
    us, vs = spread(nx, biasx), spread(ny, biasy)
    def sub(a, b): return tuple(a[i] - b[i] for i in range(3))
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    F, N = [], []
    for v in vs:
        row, nrow = [], []
        for u in us:
            p = pt(u, v); e = .004
            u0, u1 = max(0.0, u - e), min(1.0, u + e); v0, v1 = max(0.0, v - e), min(1.0, v + e)
            tu, tv = sub(pt(u1, v), pt(u0, v)), sub(pt(u, v1), pt(u, v0))
            n = cross(tv, tu); ln = math.sqrt(sum(c * c for c in n)) or 1.0
            row.append(p); nrow.append(tuple(c / ln for c in n))
        F.append(row); N.append(nrow)
    B = [[tuple(F[j][i][k] - N[j][i][k] * thick for k in range(3)) for i in range(nx + 1)] for j in range(ny + 1)]
    def UV(r, u, v): return (r[0] + u * (r[2] - r[0]), r[1] + v * (r[3] - r[1]))
    for j in range(ny):
        for i in range(nx):
            c = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
            m.poly([F[b][a] for a, b in c], front, [UV(uvf, us[a], vs[b]) for a, b in c], [N[b][a] for a, b in c])
            c = c[::-1]
            m.poly([B[b][a] for a, b in c], back, [UV(uvb, us[a], vs[b]) for a, b in c],
                   [tuple(-x for x in N[b][a]) for a, b in c])
    def edge(p, q, flip):
        pts = [F[p[1]][p[0]], F[q[1]][q[0]], B[q[1]][q[0]], B[p[1]][p[0]]]
        uv = [UV(uvb, us[p[0]], .5), UV(uvb, us[q[0]], .5), UV(uvb, us[q[0]], .54), UV(uvb, us[p[0]], .54)]
        m.poly(pts[::-1] if flip else pts, back, uv[::-1] if flip else uv)
    for i in range(nx):
        edge((i, 0), (i + 1, 0), False); edge((i, ny), (i + 1, ny), True)
    for j in range(ny):
        edge((0, j), (0, j + 1), True); edge((nx, j), (nx, j + 1), False)

def board_(m, mat):
    x, b, t = W / 2 + MARGIN, BOTTOM - MARGIN, BOTTOM + H + MARGIN
    m.box(-x - RAIL, x + RAIL, -.022, 0, b - RAIL, t + RAIL, 'car_dark', scale=.6)   # the tray, against the wall
    m.front(BOARD_D, -x, x, b, t, mat, (0, 0, 1, 1), -1)                            # its pale backer
    rails = [(-x - RAIL, -x, b, t), (x, x + RAIL, b, t), (-x - RAIL, x + RAIL, t, t + RAIL), (-x - RAIL, x + RAIL, b - RAIL, b)]
    for x0, x1, h0, h1 in rails: m.box(x0, x1, -.045, -.018, h0, h1, 'car_dark', scale=.35)
    for x0, x1, h0, h1 in ((-x - .007, -x, b, t), (x, x + .007, b, t), (-x, x, t, t + .007), (-x, x, b - .007, b)):
        m.box(x0, x1, -.047, -.040, h0, h1, 'brushed', scale=.2)                    # the worn inner lip
    for sx, sh in ((-x - RAIL / 2, b + .08), (-x - RAIL / 2, t - .08), (x + RAIL / 2, b + .08), (x + RAIL / 2, t - .08),
                   (0, b - RAIL / 2), (0, t + RAIL / 2), (-x + .06, b - RAIL / 2), (x - .06, t + RAIL / 2)):
        tube(m, (sx, -.049, sh), 'd', .006, .005, 'brushed', 8, cap=('brushed', (0, 0, 1, 1)))

def paper_back_(seed=5):
    """The back of a pasted sheet: pale warm grey, dried paste in brush ridges,
    darker where the paste was thick. Never clean white."""
    c = C_(256, 512, (221, 215, 200)); c.grad(0, 0, 256, 512, (228, 222, 208), (206, 198, 180))
    r = np.random.default_rng(seed)
    def soft(q):
        for _ in range(26):      # translucent patches of thick paste
            x, y, rad = r.uniform(0, 256), r.uniform(0, 512), r.uniform(18, 74)
            q.ell(x - rad, y - rad * .55, x + rad, y + rad * .55, (178, 168, 146, int(r.uniform(22, 62))))
        for _ in range(16):
            x, y, rad = r.uniform(0, 256), r.uniform(0, 512), r.uniform(10, 40)
            q.ell(x - rad, y - rad * .5, x + rad, y + rad * .5, (240, 236, 224, int(r.uniform(30, 80))))
    c.layer(soft, blur=6)
    for _ in range(120):         # brush ridges, mostly downward, never straight
        x, y, ln = r.uniform(-10, 266), r.uniform(-30, 470), r.uniform(40, 190)
        pts = [(x + r.uniform(-5, 5) + 7 * math.sin(k / 2 + x), y + ln * k / 6) for k in range(7)]
        c.line(pts, (240, 236, 226, int(r.uniform(40, 120))), r.uniform(1.5, 4.5))
        c.line([(a + 3, b) for a, b in pts], (186, 176, 154, int(r.uniform(30, 80))), r.uniform(1, 3))
    for _ in range(46):          # scabs and fibres
        x, y = r.uniform(0, 256), r.uniform(0, 512)
        c.circ(x, y, r.uniform(1.5, 6), (244, 240, 230, int(r.uniform(90, 190))))
    c.rect(0, 500, 256, 512, (160, 148, 126, 90)); c.grain(seed + 1, .07)
    return c.finish()

def board_paint_(seed=3):
    """A backer that has carried years of paper: ghost rectangles where sheets
    sat, paste scabs, scrapes, and grime along the bottom."""
    c = C_(512, 512, (198, 192, 178)); c.grad(0, 0, 512, 512, (206, 200, 186), (182, 174, 158))
    r = np.random.default_rng(seed)
    def soft(q):
        for _ in range(30):
            x, y, rad = r.uniform(0, 512), r.uniform(0, 512), r.uniform(24, 110)
            q.ell(x - rad, y - rad * .6, x + rad, y + rad * .6, ((226, 220, 204) if r.random() < .5 else (168, 160, 144)) + (int(r.uniform(18, 55)),))
        q.rect(0, 452, 512, 512, (96, 88, 76, 80))
    c.layer(soft, blur=8)
    for inset, col in ((16, (150, 142, 126, 130)), (27, (232, 226, 212, 110)), (10, (160, 150, 132, 90))):
        c.rect(inset, inset, 512 - inset + r.uniform(-8, 8), 512 - inset, outline=col, width=4)
    for _ in range(150):         # scabs of dried paste
        x, y = r.uniform(0, 512), r.uniform(0, 512); s = r.uniform(3, 20)
        c.poly([(x - s, y), (x - s * .3, y - s * .6), (x + s, y - s * .2), (x + s * .5, y + s * .7), (x - s * .6, y + s * .5)],
               (234, 228, 214, int(r.uniform(50, 160))))
    for _ in range(60):          # scraper marks
        x, y, a = r.uniform(0, 512), r.uniform(0, 512), r.uniform(0, 6.3); ln = r.uniform(16, 90)
        c.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], (158, 150, 134, int(r.uniform(50, 130))), r.uniform(1, 3))
    for _ in range(22):          # drips that ran down and stopped
        x, y, ln = r.uniform(0, 512), r.uniform(0, 380), r.uniform(30, 140)
        c.line([(x, y), (x + r.uniform(-4, 4), y + ln)], (238, 232, 218, int(r.uniform(60, 140))), r.uniform(2, 5))
        c.circ(x, y + ln, r.uniform(3, 6), (238, 232, 218, 150))
    c.grain(seed + 2, .08)
    return c.finish()

def paste_scabs_(c, box, n, seed, alpha=170):
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); s = r.uniform(3, 17)
        c.poly([(x - s, y), (x, y - s * .7), (x + s, y - s * .2), (x + s * .4, y + s * .8), (x - s * .6, y + s * .6)],
               (240, 234, 220, int(r.uniform(alpha * .35, alpha))))
    for _ in range(n // 2):
        x, y, ln = r.uniform(x0, x1), r.uniform(y0, y1 - 40), r.uniform(24, 110)
        c.line([(x, y), (x + r.uniform(-6, 6), y + ln)], (244, 240, 230, int(r.uniform(50, 130))), r.uniform(2, 6))
