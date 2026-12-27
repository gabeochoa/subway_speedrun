# Cracks that have been walked on long enough to hold dirt, and the odd spall where a
# corner of tile finally gave up. The crack is a dark line with pale dust ground in
# beside it, because that is what a hundred thousand shoes do to a break.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.005, -1.1, 1.1, -1.1, 1.1, 'decal_floor_crack', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'floor_crack_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, starts, spall):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        def path(x, y, ang, steps, wob=0.13):
            pts = [(x, y)]
            for _ in range(steps):
                ang += float(r.normal(0, wob))
                x += np.cos(ang) * float(r.uniform(7, 16)); y += np.sin(ang) * float(r.uniform(7, 16))
                pts.append((x, y))
            return pts, ang
        dust = Image.new('RGBA', (S, S), (0, 0, 0, 0)); dd = ImageDraw.Draw(dust)
        dark = Image.new('RGBA', (S, S), (0, 0, 0, 0)); dk = ImageDraw.Draw(dark)
        for x, y, ang, steps in starts:
            pts, _ = path(x * S, y * S, ang, steps)
            dd.line(pts, fill=(196, 186, 166, 90), width=5)
            dk.line(pts, fill=(28, 25, 22, 235), width=2)
            for k in range(2, len(pts) - 2, 4):          # branches, shorter and thinner
                if r.random() < .55:
                    b, _ = path(*pts[k], ang + float(r.choice([-1, 1])) * float(r.uniform(.7, 1.5)), int(r.uniform(2, 6)), .5)
                    dd.line(b, fill=(196, 186, 166, 60), width=3); dk.line(b, fill=(30, 27, 24, 180), width=1)
            for _ in range(40):                           # grit shaken loose along it
                px, py = pts[int(r.integers(0, len(pts)))]
                px += float(r.normal(0, 5)); py += float(r.normal(0, 5))
                dd.ellipse((px - 1, py - 1, px + 1.5, py + 1.5), fill=(180, 168, 148, int(r.uniform(80, 190))))
        img.paste(dust.filter(ImageFilter.GaussianBlur(1.4)), (0, 0), dust.filter(ImageFilter.GaussianBlur(1.4)))
        img.paste(dark, (0, 0), dark)
        if spall:
            cx, cy, rad = spall[0] * S, spall[1] * S, spall[2] * S
            yy, xx = np.mgrid[0:S, 0:S].astype('f4')
            wob = noise(S, S, [(40, 1), (13, .7), (5, .5)], seed + 2)
            dist = np.hypot(xx - cx, (yy - cy) * 1.25) / rad + .55 * (wob - .5)
            hole = np.clip((1 - dist) / .10, 0, 1)
            n2 = noise(S, S, [(8, 1), (4, .8)], seed + 3)
            c = np.array((.24, .22, .19)) * (.7 + .55 * n2)[..., None]          # the bed underneath
            rim = np.exp(-((dist - 1.02) / .07) ** 2)
            c = c * (1 - rim[..., None] * .8) + np.array((.55, .51, .44)) * rim[..., None] * .6
            a = np.clip(hole + rim * .9, 0, 1)
            p = Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype('u1'))
            img.paste(p, (0, 0), p)
        return np.asarray(img).astype('f4') / 255
    kinds = [
        (11, [(.08, .55, .1, 26)], (.58, .52, .038)),
        (23, [(.5, .05, 1.4, 22), (.15, .8, -.3, 12)], None),
        (37, [(.1, .3, .45, 24)], (.34, .38, .032)),
        (51, [(.85, .1, 2.2, 20), (.3, .9, -.9, 10)], (.68, .66, .035)),
    ]
    q = [one(*k) for k in kinds]
    return {'decal_floor_crack': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}
