# A yellow ladder chained to a column, which is where ladders live down here.
def build(m):
    Y = (0, 0, .5, 1)
    # fibreglass rails leaning on the column, aluminium rungs, feet worn flat
    tilt = .10
    for s in (-1, 1):
        slab(m, V3((s * .21 - .028, -.055, 0)), (.056, 0, 0), (0, tilt, 2.42), (0, .075, -.006), 'flat_ladder_chain', r=Y)
        m.box(s * .21 - .030, s * .21 + .030, -.10, .015, 0, .045, 'prop_rubber', scale=.12)
        tube(m, (s * .21, -.02 + tilt, 2.42), 'h', .026, .035, 'car_dark', 8)
    for i in range(8):
        h = .28 + i * .285; d = -.018 + tilt * h / 2.42
        rod(m, (-.21, d, h), (.21, d, h), .016, 'brushed', 8)
        m.box(-.19, .19, d - .028, d + .028, h + .008, h + .020, 'brushed', scale=.3)   # flat tread
    # the top shelf with a paint can still on it, because of course
    m.box(-.14, .14, -.02, .16, 2.30, 2.325, 'brushed', scale=.3)
    tube(m, (.06, .07, 2.325), 'h', .075, .13, 'flat_ladder_chain', 14, rr=(.5, 0, 1, .5))
    disc(m, (.06, .07, 2.458), .072, 'flat_ladder_chain', (.5, .5, .75, .75), 14)
    # chain round the column and through a rung, padlock hanging at the front
    def chain(pts):
        for a, b in zip(pts, pts[1:]):
            n = max(2, int(math.dist(a, b) / .028))
            for k in range(n):
                t = k / n; c = tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
                ball(m, c, (.011, .006, .016) if k % 2 else (.006, .011, .016), 'steel', (0, 0, 1, 1), 6, 4)
    pts = []
    for i in range(17):        # round the column behind, sagging a little at the front
        a = i / 16 * 2 * math.pi; pts.append((math.sin(a) * .24, .16 + math.cos(a) * .20, 1.18 - .07 * max(0, -math.cos(a)) ))
    chain(pts)
    chain([(.10, -.06, 1.10), (.13, -.10, .98), (.12, -.11, .90)])
    m.box(.075, .165, -.14, -.085, .78, .90, 'steel_ladder_chain', r=(.5, .5, 1, 1))
    for i in range(9):
        a, b = math.pi * i / 8, math.pi * (i + 1) / 8
        rod(m, (.12 + math.cos(a + math.pi) * .032, -.112, .90 + math.sin(a) * .045), (.12 + math.cos(b + math.pi) * .032, -.112, .90 + math.sin(b) * .045), .007, 'brushed', 6)
    # a rag over a rung and paint freckles all down one rail
def paint():
    rng = np.random.default_rng(14); pic = Image.new('RGB', (512, 512), (224, 172, 26)); q = ImageDraw.Draw(pic)
    for i in range(420):
        x, y = rng.random() * 256, rng.random() * 512
        q.ellipse((x, y, x + rng.random() * 7 + 1, y + rng.random() * 5 + 1), fill=(238, 236, 230) if rng.random() < .55 else (150, 118, 34))
    q.rectangle((18, 60, 120, 150), fill=(240, 238, 232)); q.rectangle((18, 60, 120, 84), fill=(196, 44, 34))
    q.text((69, 64), 'DANGER', font=font(17), fill=(246, 244, 240), anchor='ma')
    for r in range(5): q.rectangle((26, 92 + r * 11, 108 - (r * 13) % 30, 96 + r * 11), fill=(110, 110, 108))
    q.rectangle((256, 0, 512, 256), fill=(226, 228, 230)); q.rectangle((256, 52, 512, 150), fill=(30, 70, 58))
    q.text((384, 72), 'TILE WHITE', font=font(34), fill=(240, 242, 240), anchor='ma')
    q.text((384, 114), 'GLOSS', font=font(22), fill=(240, 242, 240), anchor='ma')
    for i in range(40): x = 256 + rng.random() * 256; q.line((x, 0, x + rng.normal(0, 4), rng.random() * 90), fill=(242, 242, 240), width=5)
    q.rectangle((256, 256, 384, 384), fill=(236, 236, 232))
    q.rectangle((384, 256, 512, 512), fill=(150, 124, 74))
    a = np.asarray(pic, 'f4') / 255; a *= (.84 + .16 * noise(512, 512, [(80, 1), (10, .5)], 10))[..., None]
    rag = np.full((128, 128, 3), .66, 'f4'); rag *= (.7 + .3 * noise(128, 128, [(24, 1), (5, .6)], 3))[..., None]; rag[..., 2] *= .92
    return {'flat_ladder_chain': a, 'steel_ladder_chain': a, 'soft_ladder_chain': rag}
