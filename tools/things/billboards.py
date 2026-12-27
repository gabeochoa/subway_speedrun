# Walls of screens up to the sky. Three pictures for every screen, and the game changes them the way the real ones do.
SCREENS = [(-15.5, 4.8, 7.2, 20.8, 0), (-8.0, 4.8, 6.4, 11.6, 1), (-8.2, 12.0, 7.0, 21.5, 2), (-1.2, 5.2, 6.8, 15.2, 3),
           (-1.0, 15.6, 6.2, 22.0, 4), (5.8, 4.8, 5.6, 10.4, 5), (6.0, 10.8, 6.4, 20.6, 6), (12.6, 5.0, 5.8, 21.0, 7)]

def _wall(frame):
    def f(m):
        T = 'glow_billboards_%d' % frame
        m.box(-16.2, 16.2, .25, .75, 4.55, 22.2, 'dark', scale=2.0)       # what's behind the screens
        for i, (x, lo, w, hi, ad) in enumerate(SCREENS):
            deep = -.18 - (i % 3) * .22
            lean = .55 if hi > 13 else .12                                # the tall ones lean over you
            m.box(x - .12, x + w + .12, deep, .30, lo - .12, hi + .12, 'car_dark', scale=.8)
            # the screen itself, tilted down a little at the top
            m.poly([(x, deep - .04, lo), (x + w, deep - .04, lo), (x + w, deep - .04 - lean, hi), (x, deep - .04 - lean, hi)], T,
                   [(ad % 4 / 4, (ad // 4 + 1) / 2), ((ad % 4 + 1) / 4, (ad // 4 + 1) / 2), ((ad % 4 + 1) / 4, ad // 4 / 2), (ad % 4 / 4, ad // 4 / 2)])
        for x in range(-15, 17, 4): tube(m, (float(x), .1, 17.2), 'h', .07, .5, 'dark', 8)
        return []
    return f
def build(m): return _wall(0)(m)
PIECES = {'billboards_b': _wall(1), 'billboards_c': _wall(2)}
FLOOR = False

def _ad(d, x, y, w, h, kind, frame, rng):
    pals = [((210, 24, 40), (255, 240, 230)), ((18, 40, 120), (120, 230, 255)), ((255, 170, 20), (50, 30, 90)), ((20, 160, 140), (250, 250, 240)),
            ((130, 30, 170), (255, 200, 240)), ((250, 90, 30), (255, 245, 220)), ((16, 18, 30), (255, 210, 90)), ((240, 240, 246), (220, 30, 60))]
    bg, fg = pals[(kind + frame * 3) % 8]
    for j in range(h): d.line((x, y + j, x + w, y + j), fill=tuple(int(bg[k] * (1 - j / h * .25) + (40 if k == 2 else 0) * j / h) for k in range(3)))
    kind = (kind + frame) % 8
    if kind == 0:      # a soda, enormous and sweating
        cx = x + w * .62
        d.rounded_rectangle((cx - w * .16, y + h * .10, cx + w * .16, y + h * .94), 26, fill=(225, 30, 46))
        d.ellipse((cx - w * .16, y + h * .06, cx + w * .16, y + h * .15), fill=(215, 220, 226))
        d.polygon([(cx - w * .16, y + h * .52), (cx + w * .16, y + h * .38), (cx + w * .16, y + h * .58), (cx - w * .16, y + h * .72)], fill=(250, 250, 252))
        for i in range(70):
            px, py = cx + (rng.random() - .5) * w * .3, y + rng.random() * h; d.ellipse((px, py, px + 6, py + 9), fill=(255, 210, 210))
        d.text((x + 18, y + h * .22), 'ICE', font=font(int(h * .30)), fill=fg); d.text((x + 18, y + h * .55), 'COLD', font=font(int(h * .22)), fill=fg)
    elif kind == 1:    # a sneaker, flying
        for i in range(9): d.line((x, y + h * i / 8, x + w * .5, y + h * i / 8 - 30), fill=fg, width=7)
        cx, cy = x + w * .52, y + h * .55
        d.polygon([(cx - w * .34, cy + h * .12), (cx - w * .20, cy - h * .16), (cx + w * .02, cy - h * .10), (cx + w * .30, cy + h * .04), (cx + w * .38, cy + h * .16), (cx - w * .30, cy + h * .20)], fill=(250, 250, 252))
        d.polygon([(cx - w * .34, cy + h * .16), (cx + w * .38, cy + h * .16), (cx + w * .36, cy + h * .25), (cx - w * .30, cy + h * .25)], fill=(230, 40, 50))
        for i in range(5): d.line((cx - w * .10 + i * 26, cy - h * .12 + i * 8, cx - w * .02 + i * 26, cy - h * .02 + i * 8), fill=(40, 60, 140), width=7)
        d.text((x + 20, y + h * .08), 'RUN', font=font(int(h * .20)), fill=fg)
    elif kind == 2:    # a show
        for i in range(26):
            a = i * .25; d.line((x + w / 2, y + h / 2, x + w / 2 + w * np.cos(a), y + h / 2 + h * np.sin(a)), fill=tuple(min(255, int(c * 1.25)) for c in bg), width=16)
        d.text((x + w * .14, y + h * .16), 'THE', font=font(int(h * .20)), fill=fg)
        d.text((x + w * .08, y + h * .36), 'SHUTTLE', font=font(int(h * .20)), fill=fg)
        d.text((x + w * .16, y + h * .74), 'A MUSICAL', font=font(int(h * .13)), fill=fg)
    elif kind == 3:    # a face with huge eyes
        d.ellipse((x + w * .18, y - h * .18, x + w * .88, y + h * 1.12), fill=(232, 196, 170))
        for cx in (x + w * .38, x + w * .68):
            d.ellipse((cx - w * .11, y + h * .30, cx + w * .11, y + h * .52), fill=(252, 252, 252))
            d.ellipse((cx - w * .055, y + h * .34, cx + w * .055, y + h * .49), fill=(50, 90, 140))
            d.ellipse((cx - w * .026, y + h * .37, cx + w * .026, y + h * .46), fill=(12, 12, 16))
            d.arc((cx - w * .12, y + h * .20, cx + w * .12, y + h * .40), 180, 360, fill=(70, 50, 40), width=9)
        d.polygon([(x + w * .40, y + h * .82), (x + w * .66, y + h * .82), (x + w * .53, y + h * .92)], fill=(198, 70, 80))
        d.text((x + 16, y + h * .06), 'LOOK', font=font(int(h * .24)), fill=fg)
    elif kind == 4:    # a train coming at you
        d.rectangle((x + w * .18, y + h * .18, x + w * .82, y + h * .86), fill=(205, 212, 220))
        d.rectangle((x + w * .24, y + h * .26, x + w * .76, y + h * .50), fill=(24, 34, 52))
        d.ellipse((x + w * .42, y + h * .04, x + w * .60, y + h * .20), fill=(240, 190, 40)); d.text((x + w * .47, y + h * .07), 'Q', font=font(int(h * .13)), fill=(20, 20, 24))
        for cx in (x + w * .28, x + w * .72): d.ellipse((cx - 26, y + h * .66, cx + 26, y + h * .78), fill=(255, 246, 200))
        for i in range(7): d.line((x + w / 2, y + h * .86, x + i * w / 6, y + h), fill=(160, 170, 180), width=6)
        d.text((x + 18, y + h * .06), 'EVERY 4 MIN', font=font(int(h * .11)), fill=fg)
    elif kind == 5:    # a phone
        d.rounded_rectangle((x + w * .36, y + h * .06, x + w * .66, y + h * .96), 30, fill=(18, 20, 28))
        for j in range(int(h * .84)):
            d.line((x + w * .39, y + h * .10 + j, x + w * .63, y + h * .10 + j), fill=(int(60 + j * .4), int(180 - j * .2), 230))
        d.ellipse((x + w * .44, y + h * .30, x + w * .58, y + h * .44), fill=(255, 230, 160))
        d.text((x + 16, y + h * .30), 'NEW', font=font(int(h * .24)), fill=fg); d.text((x + w * .70, y + h * .55), 'NOW', font=font(int(h * .20)), fill=fg)
    elif kind == 6:    # the city itself
        for i in range(22):
            bx = x + i * w / 22; bh = h * (.3 + ((i * 37) % 10) / 14)
            d.rectangle((bx, y + h - bh, bx + w / 24, y + h), fill=(22, 28, 52))
            for k in range(16): d.rectangle((bx + 4 + (k % 3) * 10, y + h - bh + 8 + (k // 3) * 22, bx + 10 + (k % 3) * 10, y + h - bh + 18 + (k // 3) * 22), fill=(255, 220, 150))
        d.ellipse((x + w * .72, y + h * .06, x + w * .92, y + h * .26), fill=(250, 246, 226))
        d.text((x + 18, y + h * .08), 'NEW YORK', font=font(int(h * .15)), fill=fg)
    else:              # burgers, bigger than the building
        cx, cy = x + w * .55, y + h * .55
        d.ellipse((cx - w * .32, cy - h * .34, cx + w * .32, cy + h * .02), fill=(238, 190, 120))
        for i in range(24):
            px = cx - w * .28 + rng.random() * w * .56; py = cy - h * .30 + rng.random() * h * .18; d.ellipse((px, py, px + 12, py + 7), fill=(255, 236, 190))
        d.rectangle((cx - w * .34, cy, cx + w * .34, cy + h * .08), fill=(90, 190, 90)); d.rectangle((cx - w * .32, cy + h * .08, cx + w * .32, cy + h * .20), fill=(120, 72, 44))
        d.polygon([(cx - w * .32, cy + h * .06), (cx + w * .32, cy + h * .06), (cx + w * .18, cy + h * .22), (cx, cy + h * .12), (cx - w * .20, cy + h * .22)], fill=(255, 190, 50))
        d.ellipse((cx - w * .32, cy + h * .16, cx + w * .32, cy + h * .38), fill=(230, 178, 110))
        d.text((x + 16, y + h * .10), 'OPEN', font=font(int(h * .22)), fill=fg); d.text((x + 16, y + h * .72), 'ALL NIGHT', font=font(int(h * .16)), fill=fg)

def paint():
    out = {}
    for frame in range(3):
        pic = Image.new('RGB', (1024, 512), (10, 10, 16)); d = ImageDraw.Draw(pic); rng = np.random.default_rng(20 + frame)
        for ad in range(8): _ad(d, ad % 4 * 256, ad // 4 * 256, 256, 256, ad, frame, rng)
        a = np.asarray(pic).astype('f4')
        a[::3] *= .82          # the rows of diodes
        a[:, ::3] *= .90
        out['glow_billboards_%d' % frame] = Image.fromarray(np.clip(a, 0, 255).astype('u1'))
    return out
