# The puddle in the corridor down to the L that never quite dries. A dark ring shows
# where it gets to on a wet week, the middle stays wet enough to catch the lights, and
# wet prints walk away from it in both directions.
FLOOR = False
def build(m):
    m.top(.005, -1.3, 1.3, -.95, .95, 'decal_corridor_puddle', (0, 0, 1, 1))
    m.top(.007, -1.3, 1.3, -.95, .95, 'wet_corridor_puddle', (0, 0, 1, 1))
    return []
def small(m):
    m.top(.005, -.55, .55, -.4, .4, 'decal_corridor_puddle', (0, 0, 1, 1))
    m.top(.007, -.55, .55, -.4, .4, 'wet_corridor_puddle', (0, 0, 1, 1))
    return []
PIECES = {'corridor_puddle_small': small}

def paint():
    W, H = 512, 256
    r = np.random.default_rng(9)
    yy, xx = np.mgrid[0:H, 0:W].astype('f4')
    wob = noise(H, W, [(150, 1), (55, .7), (18, .45)], 9)
    # two lobes, because the floor is not flat and the water knows it
    d1 = np.hypot((xx / W - .42) * 1.35, yy / H - .52) / .34
    d2 = np.hypot((xx / W - .68) * 1.5, yy / H - .40) / .22
    dist = np.minimum(d1, d2) + .55 * (wob - .5)
    n2 = noise(H, W, [(22, 1), (8, .7)], 10)
    damp = np.clip((1.22 - dist) / .22, 0, 1) * (.34 + .2 * n2)
    ring = np.exp(-((dist - 1.08) / .045) ** 2) * np.clip(wob * 1.7 - .2, 0, 1)
    ring2 = np.exp(-((dist - .9) / .035) ** 2) * .55
    a = np.clip(damp * .45 + ring * .25 + ring2 * .15, 0, .38)  # a thin film, tile shows through
    c = np.array((.16, .14, .11))[None, None] * (.85 + .3 * n2)[..., None]
    img = Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype('u1'))
    d = ImageDraw.Draw(img)
    for _ in range(60):
        ang = float(r.random() * 6.28); far = float(r.uniform(.30, .52))
        px, py = (.48 + np.cos(ang) * far * .8) * W, (.48 + np.sin(ang) * far) * H
        q = float(r.uniform(1.5, 5))
        d.ellipse((px - q, py - q * .7, px + q, py + q * .7), fill=(40, 36, 30, int(r.uniform(70, 170))))
    for way, sx in ((0.15, .62), (3.0, .34)):           # wet prints, both ways
        px, py = sx * W, .52 * H
        for k in range(5):
            px += np.cos(way) * 46; py += np.sin(way) * 46 + (13 if k % 2 else -13)
            sole = Image.new('RGBA', (26, 48), (0, 0, 0, 0)); sd = ImageDraw.Draw(sole)
            strength = int(165 * .66 ** k)
            sd.ellipse((2, 1, 24, 31), fill=(36, 32, 27, strength)); sd.ellipse((5, 35, 21, 47), fill=(36, 32, 27, strength))
            arr = np.asarray(sole).astype('f4')
            for t in range(4, 48, 5): arr[t:t + 2, :, 3] *= .3
            sole = Image.fromarray(arr.astype('u1')).filter(ImageFilter.GaussianBlur(1.0))
            sole = sole.rotate(-np.degrees(way) - 90, expand=True, resample=Image.BICUBIC)
            img.paste(sole, (int(px - sole.width / 2), int(py - sole.height / 2)), sole)
    wet = np.zeros((H, W, 4), 'f4'); wet[..., :3] = (.07, .07, .075)
    wet[..., 3] = np.clip((.96 - dist) / .10, 0, 1) * .30
    return {'decal_corridor_puddle': np.asarray(img).astype('f4') / 255, 'wet_corridor_puddle': wet}
