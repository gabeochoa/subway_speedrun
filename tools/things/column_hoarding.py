# A column boxed in plywood while something happens to it, caution tape and an old notice.
def build(m):
    # four painted boards round the column, screwed to battens, not quite meeting at one corner
    A, B = .42, .40
    m.box(-A, A, -B - .02, -B, 0, 2.05, 'wood_column_hoarding', r=(0, 0, .5, 1))
    m.front(-B - .024, -A, A, 0, 2.05, 'wood_column_hoarding', (0, 0, .5, 1), -1)
    m.box(-A, A, B, B + .02, 0, 2.05, 'wood_column_hoarding', r=(.5, 0, 1, 1))
    for s in (-1, 1):
        m.box(s * A - .01, s * A + .01, -B, B, 0, 2.05, 'wood_column_hoarding', r=(.5, 0, 1, 1))
        m.box(s * A - .035, s * A + .035, -B - .03, -B + .02, 0, 2.05, 'wood', scale=.5)   # corner battens
    m.box(-A - .03, A + .03, -B - .05, B + .05, 2.05, 2.10, 'wood', scale=.6)               # cap, dust and a coffee cup
    tube(m, (.24, -.18, 2.10), 'h', .042, .11, 'flat_column_hoarding', 12, rr=(0, .5, .25, 1), r2=.050)
    tube(m, (.24, -.18, 2.44), 'h', .052, .014, 'cream', 12)
    # the notice, taped at three corners because the fourth gave up
    m.front(-B - .032, -.20, .12, 1.28, 1.72, 'flat_column_hoarding', (0, 0, .5, .5), -1)
    slab(m, V3((.12, -B - .032, 1.28)), (-.09, 0, 0), (0, -.045, .07), (0, -.004, 0), 'flat_column_hoarding', r=(.42, .42, .5, .5))
    m.front(-B - .030, .16, .34, .92, 1.16, 'flat_column_hoarding', (.5, 0, .75, .25), -1)
    # conduit that used to go somewhere, bent out of the top
    rod(m, (-.30, .10, 2.10), (-.30, .10, 2.42), .013, 'steel', 7); rod(m, (-.30, .10, 2.42), (-.16, .16, 2.62), .013, 'steel', 7)
    # caution tape sagging between two screws, all the way round
    corners = [(-A - .05, -B - .07), (A + .05, -B - .07), (A + .07, B + .05), (-A - .07, B + .05)]
    for j in range(4):
        a, b = corners[j], corners[(j + 1) % 4]
        for i in range(10):
            t0, t1 = i / 10, (i + 1) / 10
            def at(t, h): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - (0.035 * math.sin(math.pi * t) if j % 2 == 0 else 0), h - .13 * math.sin(math.pi * t))
            pts = [at(t0, 1.02), at(t1, 1.02), at(t1, 1.095), at(t0, 1.095)]
            uv = [(t0 * 3 + j, .5), (t1 * 3 + j, .5), (t1 * 3 + j, .25), (t0 * 3 + j, .25)]
            m.poly(pts, 'flat_column_hoarding', [(u % 1 * .25 + .5, v) for u, v in uv])
            m.poly(pts[::-1], 'flat_column_hoarding', [(u % 1 * .25 + .5, v) for u, v in uv][::-1])
    # a bucket of tile offcuts at the foot
    tube(m, (.58, -.30, 0), 'h', .14, .30, 'car_dark', 14, r2=.165)
    for i in range(6):
        yaw = i * 1.1; slab(m, V3((.58 + math.cos(yaw) * .05, -.30 + math.sin(yaw) * .05, .26)), (.14 * math.cos(yaw), .14 * math.sin(yaw), 0), (0, .02, .13), (-.012 * math.sin(yaw), .012 * math.cos(yaw), 0), 'cream', r=(0, 0, .4, .4))
def paint():
    rng = np.random.default_rng(19); pic = Image.new('RGB', (512, 512), (112, 118, 112)); q = ImageDraw.Draw(pic)
    for side in (0, 256):
        for i in range(240):   # painted plywood: grain showing through, scuffs low down
            x = side + rng.random() * 256; q.line((x, 0, x + rng.normal(0, 6), 512), fill=(104, 110, 104) if rng.random() < .5 else (122, 128, 120), width=2)
        for x in (side + 6, side + 128, side + 250): q.line((x, 0, x, 512), fill=(62, 74, 70), width=4)
        for y in range(24, 512, 64):
            for x in (side + 16, side + 118, side + 140, side + 240): q.ellipse((x-4, y-4, x+4, y+4), fill=(58, 60, 62))
        for i in range(260):
            x, y = side + rng.random() * 256, 300 + rng.random() ** .6 * 212; q.line((x, y, x + rng.normal(0, 30), y + rng.normal(0, 5)), fill=(70, 80, 76) if rng.random() < .7 else (150, 142, 122), width=3)
        q.rectangle((side, 486, side + 256, 512), fill=(66, 72, 70))
    a = np.asarray(pic, 'f4') / 255; a *= (.84 + .16 * noise(512, 512, [(90, 1), (12, .4)], 8))[..., None]
    s = Image.new('RGB', (512, 256), (238, 236, 230)); q = ImageDraw.Draw(s)
    q.rectangle((0, 0, 256, 44), fill=(24, 48, 86)); q.text((128, 8), 'WORK NOTICE', font=font(28), fill=(244, 244, 242), anchor='ma')
    q.text((128, 56), 'Column repair', font=font(26), fill=(28, 28, 32), anchor='ma')
    q.text((128, 92), 'March through June', font=font(19), fill=(60, 60, 66), anchor='ma')
    for r in range(4): q.rectangle((22, 126 + r * 13, 230 - (r * 29) % 60, 131 + r * 13), fill=(140, 140, 138))
    for x, y in ((0, 0), (206, 0), (0, 112)): q.rectangle((x, y, x + 50, y + 18), fill=(224, 214, 190))
    q.rectangle((256, 0, 384, 64), fill=(240, 196, 30))
    for i in range(6): q.polygon([(256 + i * 24, 64), (268 + i * 24, 64), (292 + i * 24, 0), (280 + i * 24, 0)], fill=(28, 28, 30))
    q.rectangle((256, 64, 384, 128), fill=(240, 196, 30)); q.text((320, 80), 'CAUTION', font=font(26), fill=(28, 28, 30), anchor='ma')
    q.rectangle((384, 64, 512, 128), fill=(232, 230, 224)); q.rectangle((384, 64, 512, 88), fill=(180, 44, 36))
    q.text((448, 68), 'NO', font=font(20), fill=(246, 244, 240), anchor='ma')
    q.rectangle((0, 128, 128, 256), fill=(240, 238, 234)); q.rectangle((0, 170, 128, 212), fill=(150, 104, 70))
    b = np.asarray(s, 'f4') / 255; b *= (.86 + .14 * noise(256, 512, [(70, 1), (10, .4)], 5))[..., None]
    return {'wood_column_hoarding': a, 'flat_column_hoarding': b}
