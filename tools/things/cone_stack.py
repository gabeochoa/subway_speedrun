# A stack of cones and rolled barrier tape by a service door, ready for the next leak.
def build(m):
    def cone(x, d, h, lean=0.0):
        m.box(x - .17, x + .17, d - .17, d + .17, h, h + .028, 'flat_cone_stack', r=(0, 0, .5, 1))
        tube(m, (x, d, h + .02), 'h', .108, .17, 'flat_cone_stack', 16, rr=(0, 0, .5, 1), r2=.074)
        tube(m, (x + lean * .3, d, h + .19), 'h', .074, .11, 'cream', 16, r2=.056)
        tube(m, (x + lean * .6, d, h + .30), 'h', .056, .18, 'flat_cone_stack', 16, rr=(0, 0, .5, 1), r2=.027)
        tube(m, (x + lean, d, h + .48), 'h', .027, .04, 'flat_cone_stack', 12, rr=(0, 0, .5, 1))
    for i in range(6): cone(-.30 + (i % 2) * .012, (i % 3 - 1) * .010, i * .085, .015 * i)
    cone(.12, .10, 0); cone(.12, .10, .085, -.02)
    # a roll of tape on the top cone, another on the floor with its end loose
    tube(m, (-.22, 0, .86), 'h', .085, .075, 'flat_cone_stack', 18, rr=(.5, 0, 1, .5))
    disc(m, (-.22, 0, .937), .083, 'flat_cone_stack', (.5, .5, .75, 1), 18)
    tube(m, (.48, -.22, 0), 'h', .095, .075, 'flat_cone_stack', 18, rr=(.5, 0, 1, .5))
    for i in range(8):
        t0, t1 = i / 8, (i + 1) / 8
        def at(t): return (.52 + t * .62, -.28 - .14 * math.sin(t * 4.2), .012 + .02 * math.sin(t * 9))
        a, b = at(t0), at(t1)
        m.poly([a, b, (b[0], b[1] + .075, b[2]), (a[0], a[1] + .075, a[2])], 'flat_cone_stack',
               [(.5 + t0 * .5, .5), (.5 + t1 * .5, .5), (.5 + t1 * .5, 0), (.5 + t0 * .5, 0)])
    # sandbags and a folding barrier foot leaning on the wall
    for x, d, h in ((.56, .22, .07), (.60, .20, .19), (.30, .30, .07)):
        ball(m, (x, d, h), (.22, .13, .070), 'soft_cone_stack', (0, 0, 1, 1), 12, 7, wobble=.08, seed=int(x * 40), flat=.6)
def paint():
    rng = np.random.default_rng(107); pic = Image.new('RGB', (512, 256), (214, 96, 34)); q = ImageDraw.Draw(pic)
    for i in range(340): x, y = rng.random() * 256, rng.random() ** .7 * 256; q.line((x, y, x + rng.normal(0, 24), y + rng.normal(0, 6)), fill=(122, 88, 68) if rng.random() < .7 else (240, 136, 66), width=3)
    q.rectangle((256, 0, 512, 128), fill=(240, 196, 30))
    for i in range(3): q.text((300 + i * 86, 44), 'CAUTION', font=font(24), fill=(28, 28, 30), anchor='ma')
    q.ellipse((256, 128, 384, 256), fill=(232, 190, 40)); q.ellipse((292, 164, 348, 220), fill=(180, 168, 150))
    a = np.asarray(pic, 'f4') / 255; a *= (.87 + .13 * noise(256, 512, [(70, 1), (12, .4)], 41))[..., None]
    s = np.full((128, 128, 3), (.30, .32, .26), 'f4'); s *= (.7 + .3 * noise(128, 128, [(24, 1)], 8))[..., None]
    return {'flat_cone_stack': a, 'soft_cone_stack': s}
