# Names and lines scratched into the window film, and a corner of it peeling here and there.
CARS = {'r160': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10)), 'r68': (22.95, 1.50, (2.85, 8.48, 14.12, 19.75)), 'r142': (15.60, 1.33, (2.55, 7.625, 12.70))}
def windows(kind):
    doors = CARS[kind][2]; gaps = [(a + .65, b - .65) for a, b in zip(doors, doors[1:])]
    return [(a + 1.40, a + 3.02) for a, b in gaps] if kind == 'r68' else [((a + b) / 2 - .87, (a + b) / 2 + .87) for a, b in gaps]
def car(kind, which):
    def build(m):
        half = CARS[kind][1]
        for side in (1, -1):
            for i, (a, b) in enumerate(windows(kind)):
                k = (which + i + (0 if side > 0 else 2)) % 4; u, v = (k % 2) / 2, (k // 2) / 2
                for out, face in ((.020, -side), (.013, side)):
                    m.side(side * (half - out), a + .03, b - .03, .87, 1.67, 'decal_scratched_windows', (u, v, u + .5, v + .5), face)
        return []
    return build
def door(k):
    def build(m):
        u, v = (k % 2) / 2 + .06, (k // 2) / 2
        for face in (1, -1): m.side(face * .004, -.19, .19, .93, 1.67, 'decal_scratched_windows', (u, v, u + .18, v + .5), face)
        return []
    return build
PIECES = {f'scratched_windows_{kind}_{i}': car(kind, i) for kind in CARS for i in range(3)}
PIECES.update({f'scratched_windows_door_{i}': door(i) for i in range(4)})
def paint():
    W, H = 512, 256; out = np.zeros((512, 1024, 4), 'f4')
    tags = [('VELA', 'rsk'), ('MIVO', 'tane'), ('JUNO', 'k'), ('SARO', 'debt')]
    for which in range(4):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(700 + which)
        # the film itself, hazed where hands and bags have rubbed it
        haze = np.clip(noise(H, W, [(120, 1), (26, .6)], 40 + which) - .42, 0, 1) * .035
        base = np.zeros((H, W, 4), 'f4'); base[..., :3] = .82; base[..., 3] = haze
        im = Image.fromarray((base * 255).astype('u1')); d = ImageDraw.Draw(im)
        hand = lambda s: ImageFont.truetype('/System/Library/Fonts/MarkerFelt.ttc', int(s))
        for j, text in enumerate(tags[which][:1] if which == 0 else []):
            x, y = 36 + j * 250 + (which * 31) % 60, 58 + ((which + j * 2) % 3) * 52
            for k in range(2):  # gone over again and again with something hard
                d.text((x + r.normal(0, 1.6), y + r.normal(0, 1.6)), text, font=hand(46 - j * 10), fill=(225, 232, 236, 18))
        for _ in range(38):  # fine scratches, mostly low where people sit against it
            x, y = r.uniform(0, W), H * (0.35 + 0.65 * r.random()); a = r.normal(0, .35); long = r.uniform(8, 130)
            d.line((x, y, x + long * np.cos(a), y + long * np.sin(a)), fill=(228, 234, 238, int(r.uniform(7, 26))), width=1)
        for _ in range(4):
            x, y = r.uniform(0, W), r.uniform(H * .4, H); d.arc((x - 30, y - 18, x + 30, y + 18), r.uniform(0, 180), r.uniform(200, 360), fill=(228, 234, 238, 18), width=1)
        if which == 9:  # a peeling corner
            d.polygon([(W, H), (W - 92, H), (W, H - 64)], fill=(206, 214, 218, 95))
            d.polygon([(W, H), (W - 92, H), (W - 30, H - 22)], fill=(238, 242, 244, 125))
            d.line((W - 92, H, W, H - 64), fill=(120, 128, 134, 180), width=2)
        for _ in range(180):
            x, y = r.integers(0, W), r.integers(0, H); d.point((x, y), fill=(230, 236, 240, int(r.uniform(8, 35))))
        out[(which // 2) * H:(which // 2 + 1) * H, (which % 2) * W:(which % 2 + 1) * W] = np.asarray(im).astype('f4') / 255
    return {'decal_scratched_windows': out}
