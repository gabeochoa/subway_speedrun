# Tiles came off, and somebody filled the hole with cement and meant to come back.
# The patch follows the tile courses, because that is the shape of what fell off, and
# it sits a little behind the glaze, so its top edge holds a shadow.
FLOOR = False
# The sheet runs from four courses up to sixteen, and placements sit on a tile joint.
LO, HI, WIDE = .4068, 1.6272, 1.2
def piece(i, j):
    def build(m):
        m.front(-.004, -WIDE / 2, WIDE / 2, LO, HI, 'decal_cement_patch', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'cement_patch_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    H = W = 256
    def one(seed, courses, tone):
        r = np.random.default_rng(seed)
        z = HI - (np.arange(H) + .5) / H * (HI - LO); x = ((np.arange(W) + .5) / W - .5) * WIDE
        Z, X = z[:, None], x[None, :]
        mask = np.zeros((H, W), 'f4')
        for row, a, b in courses:        # a and b are tile joints in that course
            mask[(Z >= row * .1017) & (Z < (row + 1) * .1017) & (X >= a) & (X < b)] = 1
        # the mortar behind is ragged where it met the tiles that stayed
        rag = noise(H, W, [(26, 1), (9, .7), (4, .5)], seed + 1)
        soft = np.asarray(Image.fromarray((mask * 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.0))).astype('f4') / 255
        inside = np.clip((soft - .42 - .22 * (rag - .5)) / .12, 0, 1)
        n1 = noise(H, W, [(120, 1), (44, .7), (14, .5)], seed + 2)
        n2 = noise(H, W, [(12, 1), (5, .8)], seed + 3)
        sweep = np.asarray(Image.fromarray(r.random((14, 60)).astype('f4')).resize((W, H), Image.BICUBIC))
        c = np.array(tone)[None, None] * (.86 + .18 * n1 + .09 * n2 + .07 * sweep)[..., None]
        c *= (1 - .22 * np.clip(n2 * 2.2 - 1.35, 0, 1))[..., None]        # sand pockets
        c += .10 * np.clip(noise(H, W, [(4, 1)], seed + 4) * 3 - 2.4, 0, 1)[..., None]   # aggregate
        damp = np.clip(noise(H, W, [(90, 1), (30, .6)], seed + 5) * 1.7 - .85, 0, 1)
        c *= (1 - .17 * damp)[..., None]
        # recessed: dark along the top and left of the hole, a pale lip at the bottom
        up = np.roll(inside, 3, 0); down = np.roll(inside, -3, 0); left = np.roll(inside, 3, 1)
        c *= (1 - .48 * np.clip(inside - up, 0, 1) - .26 * np.clip(inside - left, 0, 1))[..., None]
        c *= (1 + .16 * np.clip(inside - down, 0, 1))[..., None]
        img = Image.fromarray((np.clip(np.dstack([c, inside]), 0, 1) * 255).astype('u1'))
        d = ImageDraw.Draw(img)
        for _ in range(3):               # shrinkage cracks, wandering and thin
            ys = np.where(inside.any(1))[0]
            if len(ys) == 0: break
            y = float(r.choice(ys)); xs = np.where(inside[int(y)] > .5)[0]
            if len(xs) == 0: continue
            px = float(r.choice(xs)); pts = []
            for k in range(16):
                pts.append((px, y)); px += float(r.normal(3, 5)); y += float(r.normal(2, 4))
            d.line(pts, fill=(52, 48, 42, 150), width=1)
        a = np.asarray(img).astype('f4') / 255; a[..., 3] *= inside
        return a
    kinds = [
        (11, [(7, -.30, .30), (8, -.45, .15), (9, -.30, .30), (10, -.45, .15)], (.62, .59, .54)),
        (23, [(5, -.15, .45), (6, -.30, .30), (7, -.15, .45)], (.55, .53, .49)),
        (37, [(9, -.45, .15), (10, -.30, .30), (11, -.45, .15), (12, -.30, .30)], (.65, .61, .55)),
        (51, [(6, 0., .30), (7, -.15, .15), (8, 0., .30)], (.58, .56, .52)),
    ]
    q = [one(*k) for k in kinds]
    return {'decal_cement_patch': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}
