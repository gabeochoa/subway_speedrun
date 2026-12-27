# A steel shelf of free papers and brochures by the turnstiles, mostly taken.
FLOOR = False
def build(m):
    m.box(-.55, .55, -.035, 0, .78, 1.66, 'steel', scale=.6)
    m.front(-.040, -.55, .55, 1.50, 1.66, 'flat_paper_shelf', (0, 0, 1, .18), -1)
    rng = np.random.default_rng(113)
    for r, h in enumerate((.82, 1.06, 1.30)):
        # wire pocket: bottom, a low front rail, dividers
        m.box(-.52, .52, -.17, -.03, h, h + .014, 'brushed', scale=.4)
        rod(m, (-.52, -.17, h + .13), (.52, -.17, h + .13), .007, 'brushed', 7)
        for x in np.linspace(-.52, .52, 9): rod(m, (x, -.17, h), (x, -.17, h + .13), .004, 'brushed', 5)
        for i in range(5):
            if (r, i) in ((1, 3), (2, 0), (0, 4)): continue       # taken already
            x = -.43 + i * .205; n = int(rng.integers(2, 7))
            for k in range(n):
                lean = .04 + k * .012 + rng.uniform(0, .02)
                slab(m, V3((x - .085, -.145 + k * .009, h + .015)), (.17, 0, rng.uniform(-.006, .006)), (0, lean, .235), (0, -.004, 0),
                     'flat_paper_shelf', r=((i + r * 2) % 6 * .166, .18, (i + r * 2) % 6 * .166 + .166, 1),
                     faces={'f': ((i + r * 2) % 6 * .166, .18, (i + r * 2) % 6 * .166 + .166, 1)})
    slab(m, V3((.22, -.34, .006)), (.17, .03, 0), (0, 0, .005), (-.02, .24, 0), 'flat_paper_shelf', r=(.33, .18, .5, 1), faces={'t': (.33, .18, .5, 1)})
def paint():
    pic = Image.new('RGB', (1024, 256), (20, 40, 90)); q = ImageDraw.Draw(pic)
    q.text((512, 8), 'F R E E', font=font(34), fill=(250, 250, 252), anchor='ma')
    leaflets = [('WEEKEND\nWORK', (240,170,30)), ('NEW\nTIMETABLE', (30,90,180)), ('RIDE\nSAFE', (30,150,90)),
                ('ART IN\nTHE STATION', (170,60,140)), ('LOST &\nFOUND', (220,80,50)), ('BUS\nBRIDGE', (50,60,80))]
    for i, (t, c) in enumerate(leaflets):
        x = int(i * 170.6); q.rectangle((x, 46, x + 170, 256), fill=(248, 247, 243))
        q.rectangle((x, 46, x + 170, 140), fill=c); q.text((x + 85, 58), t, font=font(30), fill=(252, 252, 250), anchor='ma', align='center')
        for r in range(5): q.rectangle((x + 16, 158 + r * 17, x + 150 - (r * 23) % 60, 164 + r * 17), fill=(160, 160, 158))
    return {'flat_paper_shelf': np.asarray(pic, 'f4') / 255 * (.92 + .08 * noise(256, 1024, [(80, 1)], 47))[..., None]}
