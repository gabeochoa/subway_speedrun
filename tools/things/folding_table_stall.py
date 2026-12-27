# A folding table with umbrellas and phone cases, set up where the crowd has to slow down.
def build(m):
    # table under a cloth that hangs past the edges, legs and a stool showing below it
    for x in (-.82, .82):
        for s in (-1, 1): rod(m, (x, s * .28, .74), (x + (0.08 if x < 0 else -.08), s * .34, 0), .013, 'steel', 8)
        rod(m, (x + (0.05 if x < 0 else -.05), -.32, .12), (x + (0.05 if x < 0 else -.05), .32, .12), .010, 'steel', 7)
    m.box(-.92, .92, -.38, .38, .72, .76, 'soft_folding_table_stall', r=(0, 0, .5, 1))
    for d, s in ((-.38, -1), (.38, 1)):
        for i in range(12):      # cloth skirt, wavy at the hem
            x0, x1 = -.92 + i * .153, -.92 + (i + 1) * .153
            pts = [(x0, d + s * .012 * math.sin(i * 2.6), .30 + .025 * math.sin(i * 3.1)), (x1, d + s * .012 * math.sin((i+1) * 2.6), .30 + .025 * math.sin((i+1) * 3.1)),
                   (x1, d, .75), (x0, d, .75)]
            uv = [(i / 24, 1), ((i+1) / 24, 1), ((i+1) / 24, 0), (i / 24, 0)]
            m.poly(pts if s < 0 else pts[::-1], 'soft_folding_table_stall', uv if s < 0 else uv[::-1])
    for s in (-1, 1): m.box(s * .92 - .008, s * .92 + .008, -.38, .38, .32, .75, 'soft_folding_table_stall', r=(0, 0, .25, 1))
    # umbrellas lying in a row, then a bucket of them standing up
    cols = [0, .125, .25, .375]
    for i in range(7):
        x, d = -.78 + i * .085, .02 + (i % 2) * .03
        tube(m, (x, d - .26, .80), 'd', .032, .46, 'soft_folding_table_stall', 10, rr=(.5 + cols[i % 4], 0, .625 + cols[i % 4], .5), r2=.012)
        rod(m, (x, d + .20, .80), (x, d + .30, .80), .006, 'steel', 6)
        ball(m, (x, d - .28, .80), (.018, .018, .018), 'car_dark', (0, 0, 1, 1), 8, 6)
    tube(m, (-1.08, .10, 0), 'h', .15, .42, 'flat_folding_table_stall', 16, rr=(.75, .5, 1, 1), r2=.17)
    rng = np.random.default_rng(4)
    for i in range(9):
        a, lean = i * .7, .10 + rng.random() * .14; x, d = -1.08 + math.cos(a) * .07, .10 + math.sin(a) * .07
        top = (x + math.cos(a) * lean, d + math.sin(a) * lean, 1.02 + rng.random() * .12)
        rod(m, (x, d, .30), top, .030, 'soft_folding_table_stall', 9, rr=(.5 + cols[i % 4], 0, .625 + cols[i % 4], .5), r2=.010)
        rod(m, top, (top[0] + .03, top[1], top[2] + .09), .006, 'steel', 5)
    # phone cases on a stepped rack, chargers and cables in front of them
    for k in range(3): m.box(-.05, .86, -.02 + k * .13, .10 + k * .13, .76, .80 + k * .09, 'car_dark', scale=.4)
    for k in range(3):
        for i in range(8):
            x = .01 + i * .105
            slab(m, V3((x, .02 + k * .13, .80 + k * .09)), (.085, 0, 0), (0, .045, .165), (0, -.010, 0),
                 'flat_folding_table_stall', r=((i + k * 3) % 8 * .125, 0, (i + k * 3) % 8 * .125 + .125, .5), faces={'f': ((i + k * 3) % 8 * .125, 0, (i + k * 3) % 8 * .125 + .125, .5)})
    for i in range(6): m.box(.02 + i * .13, .11 + i * .13, -.28, -.13, .76, .795, 'flat_folding_table_stall', r=(i * .125, .5, i * .125 + .125, .75))
    # handwritten cards, a cash box, bags of stock underneath, the stool
    for x, r in ((-.55, (0, .75, .25, 1)), (.40, (.25, .75, .5, 1))):
        slab(m, V3((x - .11, -.34, .76)), (.22, 0, 0), (0, .035, .15), (0, -.005, 0), 'flat_folding_table_stall', r=r, faces={'f': r})
    m.box(.70, .90, .18, .34, .76, .86, 'flat_folding_table_stall', r=(.75, .5, 1, 1))
    ball(m, (-.35, .05, .16), (.30, .20, .17), 'soft_folding_table_stall', (.5, .5, 1, 1), 12, 8, wobble=.14, seed=8, flat=.3)
    ball(m, (.28, .10, .13), (.24, .17, .14), 'soft_folding_table_stall', (.5, .5, 1, 1), 12, 8, wobble=.16, seed=10, flat=.3)
    tube(m, (1.08, .22, .46), 'h', .17, .045, 'flat_folding_table_stall', 16, rr=(.75, .5, 1, 1))
    for a in range(4): rod(m, (1.08 + math.cos(a * 1.57 + .7) * .13, .22 + math.sin(a * 1.57 + .7) * .13, .46), (1.08 + math.cos(a * 1.57 + .7) * .17, .22 + math.sin(a * 1.57 + .7) * .17, 0), .011, 'steel', 7)
def paint():
    rng = np.random.default_rng(51)
    s = np.zeros((256, 512, 3), 'f4'); s[:, :256] = (.14, .20, .38)
    for i, c in enumerate(((.10,.10,.14),(.62,.12,.16),(.14,.36,.30),(.86,.62,.14))): s[:128, 256 + i*64:320 + i*64] = c
    s[128:, 256:] = (.20, .20, .24)
    s *= (.74 + .26 * noise(256, 512, [(30, 1), (7, .6)], 7))[..., None]
    s[:, :256] *= (.86 + .14 * np.sin(np.arange(256)[None, :] * .8) ** 2)[..., None]
    pic = Image.new('RGB', (512, 256), (240, 240, 242)); q = ImageDraw.Draw(pic)
    cols = ((30,30,36),(220,70,80),(60,140,200),(250,190,60),(80,190,140),(170,110,220),(245,245,248),(240,130,60))
    for i, c in enumerate(cols):
        x = i * 64; q.rectangle((x, 0, x + 64, 128), fill=(248, 248, 246)); q.rounded_rectangle((x + 8, 10, x + 56, 120), 12, fill=c)
        q.rounded_rectangle((x + 14, 16, x + 34, 42), 6, fill=(248, 248, 246))
        q.ellipse((x + 26, 62, x + 44, 80), outline=(250, 250, 250), width=3)
        q.rectangle((x, 128, x + 64, 192), fill=(246, 246, 244)); q.rectangle((x + 6, 140, x + 58, 168), fill=c)
        q.text((x + 32, 168), 'CHARGE', font=font(11), fill=(70, 70, 76), anchor='ma')
    q.rectangle((0, 192, 128, 256), fill=(248, 246, 238)); q.text((64, 200), 'UMBRELLAS', font=font(20), fill=(28, 28, 34), anchor='ma'); q.text((64, 226), '$10', font=font(26), fill=(190, 40, 34), anchor='ma')
    q.rectangle((128, 192, 256, 256), fill=(248, 246, 238)); q.text((192, 200), 'CASES', font=font(22), fill=(28, 28, 34), anchor='ma'); q.text((192, 226), '$8  2 for $15', font=font(19), fill=(190, 40, 34), anchor='ma')
    q.rectangle((384, 128, 512, 256), fill=(44, 48, 54))
    return {'soft_folding_table_stall': s, 'flat_folding_table_stall': np.asarray(pic, 'f4') / 255}
