# A seat taped off with a sign on it. The tape follows the cushion up the back.
PROFILE = [(-.17, .38), (-.15, .455), (-.02, .448), (.12, .455), (.20, .50), (.26, .64), (.30, .80), (.325, .905)]
def build(m):
    for sign in (1, -1):
        pts = []
        for i, (d, h) in enumerate(PROFILE):
            t = i / (len(PROFILE) - 1); x = sign * (-.20 + .40 * t)
            pts.append((x, d - .012 if h > .5 else d, h + (.012 if h <= .5 else 0)))
        for (x0, d0, h0), (x1, d1, h1) in zip(pts, pts[1:]):
            # a strip of tape, wide across the seat
            q = [(x0 - .038, d0, h0), (x0 + .038, d0, h0), (x1 + .038, d1, h1), (x1 - .038, d1, h1)]
            m.poly(q, 'flat_broken_seat', [(0, .55), (.45, .55), (.45, 0), (0, 0)])
            m.poly(q[::-1], 'flat_broken_seat', [(0, .55), (.45, .55), (.45, 0), (0, 0)][::-1])
    # the sign, taped to the back and curling at the bottom
    n = 5
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        def at(t):
            return (.255 - .035 * (1 - t) ** 2, .58 + .30 * t)  # d, h
        d0, h0 = at(t0); d1, h1 = at(t1)
        q = [(-.14, d0, h0), (.14, d0, h0), (.14, d1, h1), (-.14, d1, h1)]
        m.poly(q, 'flat_broken_seat', [(.5, 1 - t0 * .95), (1, 1 - t0 * .95), (1, 1 - t1 * .95), (.5, 1 - t1 * .95)])
        m.poly(q[::-1], 'flat_broken_seat', [(0, .96), (.2, .96), (.2, .8), (0, .8)])
def paint():
    im = Image.new('RGB', (512, 512), (150, 150, 148)); d = ImageDraw.Draw(im)
    a = np.asarray(im).astype('f4') / 255; a[:, :256] = (.52 + .22 * noise(512, 256, [(60, 1), (7, .7), (2, .5)], 5))[..., None] * np.array((1, 1, .98))
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
    for i in range(40): d.line((0, i * 13, 256, i * 13 + 20), fill=(176, 176, 172), width=2)
    d.rectangle((256, 0, 512, 512), fill=(240, 238, 230)); d.rectangle((256, 0, 512, 92), fill=(178, 30, 34))
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    d.text((384, 46), 'DO NOT USE', font=cond(58), fill='white', anchor='mm')
    d.text((384, 150), 'BROKEN', font=cond(76), fill=(28, 28, 32), anchor='mm'); d.text((384, 222), 'SEAT', font=cond(76), fill=(28, 28, 32), anchor='mm')
    d.line((292, 282, 476, 282), fill=(180, 178, 170), width=3)
    d.text((384, 326), 'Reported for repair', font=font(20, 0), fill=(100, 100, 104), anchor='mm')
    d.text((384, 372), 'Car  ______    Date  ______', font=font(17, 0), fill=(130, 130, 134), anchor='mm')
    a = np.asarray(im).astype('f4') / 255; return {'flat_broken_seat': a ** 1.1 * .82}
