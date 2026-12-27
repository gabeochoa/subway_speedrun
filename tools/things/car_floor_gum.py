# Gum, coffee rings and scuffs on the car floor, heaviest in the doorways.
CARS = {'r160': (18.75, 1.50), 'r68': (22.95, 1.50), 'r142': (15.60, 1.33)}
def car(kind, which):
    def build(m):
        pitch, half = CARS[kind]; length = pitch - .35; inn = half - .09
        m.top(.007, -inn + .08, inn - .08, .1, length - .1, 'decal_car_floor_gum', (which / 4, 0, (which + 1) / 4, 1))
        return []
    return build
PIECES = {f'car_floor_gum_{kind}_{i}': car(kind, i) for kind in CARS for i in range(3)}
def paint():
    # the picture runs along the car across the top, and across the aisle down the side
    W, H = 1024, 256; rows = []
    for which in range(4):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(900 + which)
        doors = [130, 380, 630, 880]
        for _ in range(950):
            near = r.random() < .62
            x = r.normal(r.choice(doors), 70) if near else r.uniform(0, W)
            y = H / 2 + r.normal(0, H * .30)
            s = r.uniform(.7, 2.0)
            d.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=(18, 16, 15, int(r.uniform(50, 135))))
        for _ in range(35):  # pale gum, the newer stuff
            x, y = r.uniform(0, W), H / 2 + r.normal(0, H * .32); s = r.uniform(.6, 1.3)
            d.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=(104, 100, 92, int(r.uniform(28, 68))))
        for _ in range(8):  # coffee rings and spills by the doors
            x, y = r.normal(r.choice(doors), 90), H / 2 + r.normal(0, H * .28); s = r.uniform(4, 7)
            d.ellipse((x - s, y - s * .72, x + s, y + s * .72), outline=(52, 34, 20, int(r.uniform(35, 80))), width=3)
            if r.random() < .5: d.ellipse((x - s * 1.8, y - s, x + s * 1.8, y + s), fill=(40, 28, 18, 42))
        for _ in range(180):  # scuffs from shoes turning in the doorway
            x = r.normal(r.choice(doors), 100); y = H / 2 + r.normal(0, H * .34); a = r.uniform(0, 6.28); long = r.uniform(5, 24)
            d.line((x, y, x + long * np.cos(a), y + long * np.sin(a) * .5), fill=(12, 12, 13, int(r.uniform(12, 45))), width=2)
        rows.append(np.asarray(im).astype('f4') / 255)
    return {'decal_car_floor_gum': np.hstack([np.transpose(r, (1, 0, 2)) for r in rows])}  # across the aisle one way, along the car the other
