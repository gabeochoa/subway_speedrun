# An open guitar case by the wall, lined in red, with what the morning has brought in.
def build(m):
    # case shape: wide bout, narrow neck, in flat sections round a plan outline
    outline = [(-.52, 0), (-.50, .13), (-.38, .20), (-.18, .19), (-.02, .13), (.14, .10), (.48, .075), (.56, .045), (.56, -.045), (.48, -.075), (.14, -.10), (-.02, -.13), (-.18, -.19), (-.38, -.20), (-.50, -.13)]
    def shell(h0, h1, mat, r, grow=0):
        pts = [(x * (1+grow), d * (1+grow*2)) for x, d in outline]
        for i in range(len(pts)):
            a, b = pts[i], pts[(i+1) % len(pts)]
            m.poly([(a[0], a[1], h0), (b[0], b[1], h0), (b[0], b[1], h1), (a[0], a[1], h1)], mat, corners_uv(r))
        for i in range(1, len(pts)-1):
            m.poly([(pts[0][0], pts[0][1], h1), (pts[i][0], pts[i][1], h1), (pts[i+1][0], pts[i+1][1], h1)], mat,
                   [((pts[j][0]+.6)/1.2*.5, (pts[j][1]+.25)/.5) for j in (0, i, i+1)])
    shell(0, .075, 'flat_guitar_case', (.5, 0, 1, 1))
    shell(.075, .095, 'soft_guitar_case', (0, 0, .5, 1), -.035)
    # lid propped open against the wall behind it
    for i in range(len(outline)):
        a, b = outline[i], outline[(i+1) % len(outline)]
        def at(p, t): return (p[0], .20 + t * .06 + (p[1]+.20) * .12, .08 + (p[1]+.20) * .96 + t)
        # a simple leaning lid: rim quads only where the outline turns
        m.poly([at(a, 0), at(b, 0), at(b, .05), at(a, .05)], 'flat_guitar_case', corners_uv((.5, 0, 1, 1)))
    # liner of the lid, one painted plane cut to the bout
    lid = [(x, .20 + (d + .20) * .22, .08 + (d + .20) * .96) for x, d in outline]
    for i in range(1, len(lid) - 1): m.poly([lid[0], lid[i+1], lid[i]], 'soft_guitar_case', [((outline[j][0]+.6)/1.2*.5, (outline[j][1]+.25)/.5) for j in (0, i+1, i)])
    # coins, bills, a pick, strings in a packet, a set list
    rng = np.random.default_rng(83)
    for i in range(34):
        x, d = rng.uniform(-.42, .05), rng.uniform(-.13, .13)
        disc(m, (x, d, .098 + rng.random() * .006), .013 if i % 3 else .016, 'steel_guitar_case', (0, 0, 1, 1), 10)
    for i in range(6):
        x, d, yaw = rng.uniform(-.38, 0), rng.uniform(-.10, .10), rng.random() * 3
        slab(m, V3((x, d, .100 + i * .003)), (.156 * math.cos(yaw), .156 * math.sin(yaw), .006), (0, 0, .004), (-.066 * math.sin(yaw), .066 * math.cos(yaw), 0),
             'flat_guitar_case', r=(0, .5, .5, .75), faces={'t': (0, .5, .5, .75)})
    m.box(.30, .44, -.05, .05, .095, .115, 'flat_guitar_case', r=(0, .75, .25, 1))
    slab(m, V3((.62, -.24, .006)), (.20, .04, 0), (0, 0, .005), (-.03, .27, 0), 'flat_guitar_case', r=(.25, .5, .5, 1), faces={'t': (.25, .5, .5, 1)})
    # amp, cable, stool: the rest of the pitch
    m.box(-.92, -.58, -.05, .22, 0, .42, 'flat_guitar_case', r=(.5, .5, 1, 1))
    m.front(-.054, -.90, -.60, .04, .34, 'flat_guitar_case', (.5, 0, .75, .5), -1)
    m.box(-.88, -.62, -.02, .18, .42, .46, 'car_dark', scale=.2)
    for i in range(5): tube(m, (-.84 + i * .05, .02, .465), 'h', .012, .018, 'cream', 8)
    pts = [(-.62, -.02, .40), (-.45, -.28, .10), (-.10, -.38, .02), (.25, -.30, .02), (.48, -.42, .02)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .007, 'prop_rubber', 6)
    tube(m, (.78, .18, .44), 'h', .17, .04, 'car_dark', 16)
    for a in range(3): rod(m, (.78, .18, .44), (.78 + math.cos(a*2.1)*.20, .18 + math.sin(a*2.1)*.20, 0), .011, 'steel', 7)
def paint():
    rng = np.random.default_rng(89)
    s = np.full((256, 512, 3), (.42, .07, .10), 'f4'); s *= (.65 + .35 * noise(256, 512, [(26, 1), (6, .7)], 9))[..., None]
    pic = Image.new('RGB', (512, 512), (40, 38, 40)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 256, 256, 384), fill=(150, 168, 140))
    q.rectangle((8, 264, 248, 376), outline=(70, 92, 72), width=4); q.ellipse((88, 282, 168, 358), outline=(70, 92, 72), width=4)
    q.text((128, 300), 'ONE', font=font(34), fill=(60, 84, 64), anchor='ma')
    for x in (24, 214): q.text((x, 276), '1', font=font(40), fill=(60, 84, 64), anchor='ma')
    q.rectangle((128, 256, 256, 512), fill=(246, 244, 238))
    q.text((144, 272), 'SET LIST', font=font(20), fill=(40, 40, 90))
    for r in range(8): q.rectangle((144, 310 + r * 22, 230 - (r * 19) % 50, 315 + r * 22), fill=(80, 80, 120))
    q.rectangle((0, 384, 128, 512), fill=(220, 160, 40)); q.text((64, 420), 'STRINGS', font=font(20), fill=(40, 34, 20), anchor='ma')
    q.rectangle((256, 0, 384, 256), fill=(92, 86, 76))
    for x in range(256, 384, 4): q.line((x, 0, x, 256), fill=(70, 66, 58), width=2)
    for y in range(0, 256, 4): q.line((256, y, 384, y), fill=(114, 108, 96), width=1)
    for i in range(300): x, y = 256 + rng.random() * 256, rng.random() * 512; q.line((x, y, x + rng.normal(0, 16), y + rng.normal(0, 16)), fill=(58, 56, 58), width=2)
    coins = np.full((128, 128, 3), (.72, .70, .66), 'f4'); coins *= (.75 + .25 * noise(128, 128, [(20, 1)], 3))[..., None]
    return {'soft_guitar_case': s, 'flat_guitar_case': np.asarray(pic, 'f4') / 255, 'steel_guitar_case': coins}
