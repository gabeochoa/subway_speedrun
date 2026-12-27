# A home signal on a black post: two heads, long visors, a number plate and a ladder.
def head(m, c):
    m.box(-.17, .17, -.06, .10, c - .34, c + .34, 'car_dark', scale=.4)
    m.box(-.20, .20, -.075, -.055, c - .37, c + .37, 'iron', scale=.4)  # backing plate
    for h in (c + .20, c - .02, c - .24):
        tube(m, (0, -.07, h), 'd', .096, -.025, 'iron', 14)
        tube(m, (0, -.096, h), 'd', .078, -.006, 'shiny_platform_signals', 14, cap=('shiny_platform_signals', (0, 0, 1, 1)))
        # visor, open underneath
        n = 9
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            pts = [(.105 * math.cos(a), -.08, h + .105 * math.sin(a)) for a in (a0, a1)] + [(.105 * math.cos(a), -.30, h + .105 * math.sin(a) - .025) for a in (a1, a0)]
            m.poly(pts, 'iron', [(0, 0), (.2, 0), (.2, .2), (0, .2)]); m.poly(pts[::-1], 'car_dark', [(0, 0), (.2, 0), (.2, .2), (0, .2)])
def build(m):
    tube(m, (0, .14, -1.15), 'h', .045, 3.35, 'iron', 10)
    m.box(-.20, .20, -.02, .30, -1.15, -1.03, 'iron', scale=.4)
    m.box(-.24, .24, -.06, .34, -1.18, -1.12, 'car_dark', scale=.5)
    head(m, 1.92); head(m, 1.12)
    m.box(-.15, .15, -.035, -.015, .58, .76, 'car_dark', scale=.3)
    m.front(-.040, -.14, .14, .59, .75, 'flat_platform_signals', (0, 0, 1, 1), -1)
    for h in (.67, 1.12, 1.92): m.box(-.045, .045, .02, .15, h - .03, h + .03, 'iron', scale=.25)
    for x in (-.15, .15): rod(m, (x, .30, -1.05), (x, .30, .55), .014, 'iron', 7)
    for i in range(6): rod(m, (-.15, .30, -.92 + i * .27), (.15, .30, -.92 + i * .27), .010, 'iron', 6)
    m.box(-.13, .13, .10, .30, .18, .52, 'iron', scale=.35)  # relay box
    tube(m, (.10, .20, -1.12), 'h', .018, .32, 'car_dark', 7)
def paint():
    a = np.full((64, 128, 3), .07, 'f4'); a *= (.75 + .25 * noise(64, 128, [(20, 1), (5, .4)], 4))[..., None]
    pic = Image.fromarray((a * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.text((34, 12), 'X14', font=font(36), fill=(205, 202, 190))
    return {'flat_platform_signals': pic, 'shiny_platform_signals': np.full((128, 128, 3), .025, 'f4')}
