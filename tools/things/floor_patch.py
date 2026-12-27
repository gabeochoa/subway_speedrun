# Saw-cut patches in the platform floors, in three grays that do not agree with each
# other or with the tile. Somebody cut a rectangle out, poured, troweled it off and
# left, and the cut still shows as a dark line all the way round.
FLOOR = False
SIZES = [(1.25, .82), (.88, .88), (1.45, .66), (.74, 1.05)]
def piece(i, j):
    def build(m):
        w, d = SIZES[j * 2 + i]
        m.top(.005, -w / 2, w / 2, -d / 2, d / 2, 'decal_floor_patch', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'floor_patch_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, tone):
        r = np.random.default_rng(seed)
        n1 = noise(S, S, [(130, 1), (48, .7), (15, .5)], seed)
        n2 = noise(S, S, [(11, 1), (5, .8)], seed + 1)
        arcs = np.asarray(Image.fromarray(r.random((18, 70)).astype('f4')).resize((S, S), Image.BICUBIC))
        c = np.array(tone)[None, None] * (.82 + .22 * n1 + .10 * n2 + .09 * arcs)[..., None]
        c *= (1 - .20 * np.clip(noise(S, S, [(80, 1), (26, .6)], seed + 2) * 1.8 - 1.0, 0, 1))[..., None]
        c += .08 * np.clip(noise(S, S, [(4, 1)], seed + 3) * 3 - 2.4, 0, 1)[..., None]
        a = np.ones((S, S), 'f4')
        img = Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype('u1'))
        d = ImageDraw.Draw(img)
        d.rectangle((2, 2, S - 3, S - 3), outline=(38, 35, 31, 255), width=4)      # the saw cut
        for _ in range(16):                                                          # gum finds it too
            px, py = r.uniform(14, S - 14, 2); q = float(r.uniform(1.0, 2.4))
            d.ellipse((px - q, py - q * .8, px + q, py + q * .8), fill=(30, 28, 26, int(r.uniform(120, 220))))
        for _ in range(1):                                                           # it cracked anyway
            px, py = float(r.uniform(30, S - 30)), 8.; pts = []
            for k in range(18):
                pts.append((px, py)); px += float(r.normal(0, 4)); py += S / 17
            d.line(pts, fill=(60, 56, 50, 160), width=1)
        for _ in range(9):                                                           # chips off the cut
            side = int(r.integers(0, 4)); t = float(r.uniform(10, S - 10)); q = float(r.uniform(3, 9))
            px, py = [(t, 4), (t, S - 4), (4, t), (S - 4, t)][side]
            d.ellipse((px - q, py - q * .7, px + q, py + q * .7), fill=(96, 90, 80, 200))
        return np.asarray(img).astype('f4') / 255
    q = [one(11, (.34, .33, .31)), one(23, (.27, .27, .26)), one(37, (.40, .38, .34)), one(51, (.31, .30, .29))]
    return {'decal_floor_patch': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}
