# What the floor looks like round a trash can: a dark ring where the bag leaks, coffee
# rings from cups that nearly made it, and drips on the side people actually use.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.005, -.62, .62, -.62, .62, 'decal_bin_stains', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'bin_stains_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, much):
        r = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:S, 0:S].astype('f4')
        dist = np.hypot(xx - S / 2, yy - S / 2) / S * 1.24       # metres from the can
        n1 = noise(S, S, [(90, 1), (32, .7), (11, .5)], seed)
        # the can itself is about .58 across, so the ring starts just outside it
        ring = np.exp(-((dist - .33) / .075) ** 2) * np.clip(n1 * 1.6 - .25, 0, 1)
        damp = np.clip((.58 - dist) / .25, 0, 1) * np.clip(n1 * 1.4 - .35, 0, 1)
        a = np.clip((ring * .72 + damp * .30) * much, 0, .88) * (dist > .27)
        c = np.array((.13, .12, .10))[None, None] * (.85 + .3 * n1)[..., None]
        img = Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype('u1'))
        d = ImageDraw.Draw(img)
        for _ in range(int(11 * much)):                 # coffee rings
            ang = float(r.normal(2.2, .9)); far = float(r.uniform(.36, .58)) / 1.24 * S
            px, py = S / 2 + np.cos(ang) * far + float(r.normal(0, 10)), S / 2 + np.sin(ang) * far
            q = float(r.uniform(9, 15))
            for k in range(46):
                if r.random() < .22: continue           # rings are never whole
                t = k / 46 * 6.28
                d.ellipse((px + np.cos(t) * q - 2, py + np.sin(t) * q - 2, px + np.cos(t) * q + 2, py + np.sin(t) * q + 2),
                          fill=(72, 46, 26, int(r.uniform(90, 200))))
        for _ in range(int(50 * much)):
            ang = float(r.random() * 6.28); far = float(r.uniform(.30, .62)) / 1.24 * S
            px, py = S / 2 + np.cos(ang) * far, S / 2 + np.sin(ang) * far; q = float(r.uniform(1, 4))
            d.ellipse((px - q, py - q * .8, px + q, py + q * .8), fill=(46, 38, 28, int(r.uniform(70, 190))))
        return np.asarray(img.filter(ImageFilter.GaussianBlur(.8))).astype('f4') / 255
    q = [one(11, 1.15), one(23, .8), one(37, 1.0), one(51, .62)]
    return {'decal_bin_stains': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}
