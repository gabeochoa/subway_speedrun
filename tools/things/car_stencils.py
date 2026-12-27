# The small print on a car: warning plates by the couplings and shop stencils low on the sides.
CARS = {'r160': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10)), 'r68': (22.95, 1.50, (2.85, 8.48, 14.12, 19.75)), 'r142': (15.60, 1.33, (2.55, 7.625, 12.70))}
def car(kind):
    def build(m):
        pitch, half, doors = CARS[kind]; L = pitch - .35; x = half + .007
        sign = lambda s, d, w, h0, h1, i: m.side(s * x, d - w / 2, d + w / 2, h0, h1, 'decal_car_stencils', (i / 4, 0, (i + 1) / 4, 1), s)
        for s in (1, -1):
            for d in (.62, L - .62): sign(s, d, .58, 1.80, 2.04, 0)          # do not ride between the cars
            for d in (doors[0] + 2.2, doors[-1] - 2.2): sign(s, d, .78, .08, .34, 1)            # jacking and shop stencils, over the trucks
            sign(s, L / 2 + 1.6, .86, .10, .36, 2)                                  # test dates in the middle
            for d in (doors[0] - 1.15, doors[-1] + 1.15): sign(s, d, .34, .48, .68, 3)  # high voltage
        return []
    return build
PIECES = {f'car_stencils_{kind}': car(kind) for kind in CARS}
def paint():
    im = Image.new('RGBA', (1024, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    d.rounded_rectangle((8, 14, 248, 114), 8, fill=(238, 236, 230, 255))
    d.rectangle((8, 14, 248, 48), fill=(178, 30, 34, 255)); d.text((128, 31), 'DANGER', font=cond(34), fill='white', anchor='mm')
    d.text((128, 70), 'DO NOT RIDE', font=cond(38), fill=(28, 28, 32, 255), anchor='mm')
    d.text((128, 99), 'BETWEEN THE CARS', font=cond(27), fill=(28, 28, 32, 255), anchor='mm')
    for x, lines in ((256, ('JACK PAD', 'LIFT HERE ONLY', 'SHOP 4   11-25')), (512, ('AIR TESTED 09-25', 'BRAKES 03-26', 'DO NOT HUMP'))):
        for i, t in enumerate(lines): d.text((x + 18, 12 + i * 38), t, font=cond(38 if i == 0 else 30), fill=(38, 38, 42, 235))
    x = 768
    d.rounded_rectangle((x + 46, 8, x + 210, 120), 8, fill=(238, 196, 40, 255))
    d.polygon([(x + 128, 18), (x + 104, 68), (x + 126, 68), (x + 112, 96), (x + 152, 54), (x + 130, 54)], fill=(24, 24, 28, 255))
    d.text((x + 128, 108), '600 VOLTS', font=cond(25), fill=(24, 24, 28, 255), anchor='mm')
    a = np.asarray(im).astype('f4') / 255
    a[..., 3] *= .78 + .22 * noise(128, 1024, [(50, 1), (8, .6)], 6)
    a[..., :3] *= .82
    return {'decal_car_stencils': a}
