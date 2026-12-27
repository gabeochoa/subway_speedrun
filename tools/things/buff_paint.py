# Graffiti gets a roller of paint in a color that was never going to match. The
# rectangle has roller edges, the grout still shows through it, and whatever was
# underneath ghosts through on a good day.
FLOOR = False
LO, HI, WIDE = .30, 1.80, 1.5
def piece(i, j):
    def build(m):
        m.front(-.004, -WIDE / 2, WIDE / 2, LO, HI, 'decal_buff_paint', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'buff_paint_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, tone, rect, second):
        r = np.random.default_rng(seed)
        z = HI - (np.arange(S) + .5) / S * (HI - LO); x = ((np.arange(S) + .5) / S - .5) * WIDE
        Z, X = z[:, None], x[None, :]
        img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        for (a, b, c, e), k in ((rect, 1.), (second, .9)) if second else ((rect, 1.),):
            # a,b across, c,e up: straight, but the roller wobbled and ran dry at the edges
            n1 = noise(S, S, [(90, 1), (30, .7), (10, .5)], seed + int(k * 10))
            stip = noise(S, S, [(7, 1), (4, .8)], seed + 3)
            edge = np.minimum(np.minimum(X - a, b - X), np.minimum(Z - c, e - Z))
            mask = np.clip((edge + .018 * (n1 - .5)) / .012, 0, 1)
            lap = .94 + .10 * np.sin((X - a) / .23 * 6.28 + seed) * np.clip(n1, 0, 1)   # roller laps
            col = np.array(tone)[None, None] * lap[..., None] * (.94 + .10 * stip)[..., None]
            row = np.floor(Z / .1017); dh = np.abs(Z / .1017 - np.round(Z / .1017)) * .1017
            jo = np.where(row % 2, .15, 0.); dv = np.abs((X - jo) / .30 - np.round((X - jo) / .30)) * .30
            grout = np.clip(np.exp(-(dh / .004) ** 2) + np.exp(-(dv / .004) ** 2), 0, 1)
            col *= (1 - .20 * grout)[..., None]                    # the wall is still under there
            a_ = mask * (.80 + .08 * stip) * k
            p = Image.fromarray((np.clip(np.dstack([col, a_]), 0, 1) * 255).astype('u1'))
            img.paste(p, (0, 0), p)
            # what it is covering, just barely: marker strokes of nobody's in particular
            ghost = Image.new('RGBA', (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(ghost)
            def px(v): return (v / WIDE + .5) * S
            def py(v): return (HI - v) / (HI - LO) * S
            for _ in range(7):
                cx, cy = px(float(r.uniform(a + .08, b - .08))), py(float(r.uniform(c + .1, e - .1)))
                pts = [(cx + t * float(r.uniform(18, 55)), cy + 13 * np.sin(t * 6 + float(r.random() * 6)) + float(r.normal(0, 2))) for t in np.linspace(0, 1, 16)]
                g.line(pts, fill=(40, 42, 48, 16), width=4)
            ghost = ghost.filter(ImageFilter.GaussianBlur(2.0))
            arr = np.asarray(ghost).astype('f4'); arr[..., 3] *= mask
            ghost = Image.fromarray(arr.astype('u1')); img.paste(ghost, (0, 0), ghost)
            d = ImageDraw.Draw(img)
            for _ in range(3):                                     # drips off the bottom edge
                cx = px(float(r.uniform(a + .05, b - .05))); ln = float(r.uniform(4, 14))
                d.line([(cx, py(c)), (cx + float(r.normal(0, 1)), py(c) + ln)], fill=(*[int(v * 255) for v in tone], 190), width=2)
                d.ellipse((cx - 2, py(c) + ln - 2, cx + 2, py(c) + ln + 3), fill=(*[int(v * 255) for v in tone], 200))
        return np.asarray(img).astype('f4') / 255
    q = [one(11, (.84, .81, .74), (-.48, .34, .62, 1.28), None),
         one(23, (.78, .80, .74), (-.30, .52, .78, 1.42), (-.52, -.05, .55, .92)),
         one(37, (.88, .87, .83), (-.56, .22, .50, 1.10), None),
         one(51, (.82, .79, .71), (-.18, .58, .86, 1.52), None)]
    return {'decal_buff_paint': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}
