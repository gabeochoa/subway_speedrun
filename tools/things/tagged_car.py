# A tag low on one car, mostly washed off. What is left is the outline and the clean patch round it.
def build(m):
    m.side(0, -1.55, 1.55, .02, .86, 'decal_tagged_car', (0, 0, 1, 1), 1)
    return []
def paint():
    W, H = 1024, 256
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(41)
    # the buffed patch is cleaner and flatter than the steel round it
    d.rounded_rectangle((24, 18, W - 24, H - 14), 36, fill=(188, 190, 188, 92))
    hand = lambda s: ImageFont.truetype('/System/Library/Fonts/MarkerFelt.ttc', int(s))
    text = 'VELA'
    for k, (off, col) in enumerate(((10, (18, 26, 60, 225)), (5, (30, 76, 150, 205)), (0, (170, 196, 224, 175)))):
        d.text((120 + off, 28 + off), text, font=hand(190), fill=col, stroke_width=10 if k == 0 else 3, stroke_fill=col)
    d.text((790, 150), 'rsk', font=hand(72), fill=(30, 40, 76, 170))
    for _ in range(90):  # drips
        x = r.uniform(80, 900); d.line((x, r.uniform(120, 190), x + r.normal(0, 3), r.uniform(200, 252)), fill=(40, 70, 130, int(r.uniform(30, 100))), width=3)
    a = np.asarray(im).astype('f4') / 255
    # washing takes the middle first and leaves edges, runs and the low places
    wash = np.clip(noise(H, W, [(150, 1), (34, .8), (7, .6)], 17) * 1.25 - .18, 0, 1)
    a[..., 3] *= .38 + .62 * wash
    a[::3, :, 3] *= .82  # brush lines
    return {'decal_tagged_car': a}
