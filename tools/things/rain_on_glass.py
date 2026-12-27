# Rain still on the glass when the train comes down from outside, running sideways as it brakes.
CARS = {'r160': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10)), 'r68': (22.95, 1.50, (2.85, 8.48, 14.12, 19.75)), 'r142': (15.60, 1.33, (2.55, 7.625, 12.70))}
def windows(kind):
    doors = CARS[kind][2]; gaps = [(a + .65, b - .65) for a, b in zip(doors, doors[1:])]
    return [(a + 1.40, a + 3.02) for a, b in gaps] if kind == 'r68' else [((a + b) / 2 - .87, (a + b) / 2 + .87) for a, b in gaps]
def car(kind):
    def build(m):
        half = CARS[kind][1]
        for side in (1, -1):
            for a, b in windows(kind):
                m.side(side * (half - .004), a + .02, b - .02, .86, 1.68, 'decal_rain_on_glass', (0, 0, 1, 1), -side)
                m.side(side * (half - .004), a + .02, b - .02, .86, 1.68, 'decal_rain_on_glass', (0, 0, 1, 1), side)
        return []
    return build
PIECES = {f'rain_on_glass_{kind}': car(kind) for kind in CARS}
def paint():
    W, H = 1024, 512; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(77)
    for _ in range(2600):
        x, y = r.uniform(0, W), r.uniform(0, H); s = r.uniform(1.2, 4.2)
        d.ellipse((x - s, y - s, x + s, y + s * 1.25), fill=(196, 214, 228, int(r.uniform(50, 150))))
        d.ellipse((x - s * .45, y - s * .55, x + s * .1, y), fill=(240, 248, 255, 210))
    for _ in range(150):  # drops that ran, leaving a trail
        x, y = r.uniform(0, W), r.uniform(0, H * .6); long = r.uniform(30, 220); drift = r.normal(18, 14)
        pts = [(x + drift * t / 12 + r.normal(0, 2), y + long * t / 12) for t in range(13)]
        d.line(pts, fill=(205, 224, 238, int(r.uniform(60, 150))), width=3)
        d.ellipse((pts[-1][0] - 5, pts[-1][1] - 5, pts[-1][0] + 5, pts[-1][1] + 7), fill=(225, 240, 252, 220))
    return {'decal_rain_on_glass': np.asarray(im).astype('f4') / 255}
