# Condensation on the windows of a crowded car, with a hand wiped through it here and there.
CARS = {'r160': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10)), 'r68': (22.95, 1.50, (2.85, 8.48, 14.12, 19.75)), 'r142': (15.60, 1.33, (2.55, 7.625, 12.70))}
def windows(kind):
    doors = CARS[kind][2]; gaps = [(a + .65, b - .65) for a, b in zip(doors, doors[1:])]
    return [(a + 1.40, a + 3.02) for a, b in gaps] if kind == 'r68' else [((a + b) / 2 - .87, (a + b) / 2 + .87) for a, b in gaps]
def car(kind, which):
    def build(m):
        half = CARS[kind][1]
        for side in (1, -1):
            for i, (a, b) in enumerate(windows(kind)):
                k = (which + i + (0 if side > 0 else 1)) % 2
                m.side(side * (half - .024), a + .02, b - .02, .86, 1.68, 'decal_fogged_windows', (k / 2, 0, (k + 1) / 2, 1), -side)
            for d in CARS[kind][2]:
                pass
        return []
    return build
def door(kind, side):
    def build(m):
        half = CARS[kind][1]
        for c in CARS[kind][2]:
            for a, b in ((c - .55, c - .10), (c + .10, c + .55)):
                m.side(side * (half - .045), a, b, .90, 1.70, 'decal_fogged_windows', (0, 0, .5, 1), -side)
        return []
    return build
PIECES = {f'fogged_windows_{kind}_{i}': car(kind, i) for kind in CARS for i in range(2)} | {f'fogged_door_{kind}_{i}': door(kind, 1 if i else -1) for kind in CARS for i in range(2)}
def paint():
    W, H = 512, 256; halves = []
    for which in range(2):
        y, x = np.mgrid[0:H, 0:W].astype('f4')
        edge = np.minimum(np.minimum(x, W - x) / 90, np.minimum(y * 1.4, (H - y) / 55))
        a = np.clip(1.15 - edge, 0, 1) ** 1.6 * .30 + np.clip(((H - y) / H - .28) / .72, 0, 1) ** 1.5 * .75
        a *= .55 + .65 * noise(H, W, [(90, 1), (22, .7), (5, .5)], 30 + which)
        im = np.zeros((H, W, 4), 'f4'); im[..., :3] = np.array((.90, .94, .97)); im[..., 3] = np.clip(a, 0, .88)
        pic = Image.fromarray((im * 255).astype('u1')); d = ImageDraw.Draw(pic); r = np.random.default_rng(60 + which)
        for _ in range(450):  # droplets running down
            px, py = r.uniform(0, W), r.uniform(H * .25, H); long = r.uniform(3, 42)
            d.line((px, py, px + r.normal(0, 2), py + long), fill=(220, 230, 236, int(r.uniform(10, 38))), width=2)
            d.ellipse((px - 2, py + long - 2, px + 2, py + long + 3), fill=(228, 238, 244, 55))
        # where somebody wiped it to see the station
        wipe = Image.new('L', (W, H), 0); q = ImageDraw.Draw(wipe)
        cx = 150 + which * 210
        q.pieslice((cx - 150, 30, cx + 150, 330), 190, 330, fill=235)
        q.pieslice((cx - 110, 70, cx + 190, 370), 200, 320, fill=200)
        wipe = wipe.filter(ImageFilter.GaussianBlur(7))
        a = np.asarray(pic).astype('f4') / 255; a[..., 3] *= 1 - np.asarray(wipe).astype('f4') / 255 * .80
        pic = Image.fromarray((a * 255).astype('u1')); d = ImageDraw.Draw(pic)  # streaks left in the wiped patch
        for i in range(26):
            r0 = 45 + i * 4.5; d.arc((cx - r0, 76 - r0, cx + r0, 76 + r0), 195, 335, fill=(225, 235, 240, 70), width=2)
        a = np.asarray(pic).astype('f4') / 255
        halves.append(a)
    return {'decal_fogged_windows': np.hstack(halves)}
