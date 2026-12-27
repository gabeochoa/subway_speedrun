# The morning papers outside the newsstand, still tied with string, because the stand opens when it opens.
def build(m):
    PAGES = (0, .75, 1, 1)
    tops = [(0, 0, .5, .375), (.5, 0, 1, .375), (0, .375, .5, .75), (.5, .375, 1, .75)]
    def stack(x, d, h, yaw, top, h0=0.0, w=.44, q=.31):
        c, s = math.cos(yaw), math.sin(yaw)
        def at(a, b, hh): return (x + a * c - b * s, d + a * s + b * c, hh)
        slab(m, V3(at(-w/2, -q/2, h0)), (w * c, w * s, 0), (0, 0, h), (-q * s, q * c, 0),
             'soft_newspaper_bundles', r=PAGES, faces={'t': top, 'u': PAGES})
        for a in (-w * .28, w * .28):      # string, over the top and down both sides
            rod(m, at(a, -q/2 - .004, h0 + h + .003), at(a, q/2 + .004, h0 + h + .003), .0028, 'flat_newspaper_bundles', 4)
            rod(m, at(a, -q/2 - .005, h0), at(a, -q/2 - .005, h0 + h), .0028, 'flat_newspaper_bundles', 4)
            rod(m, at(a, q/2 + .005, h0), at(a, q/2 + .005, h0 + h), .0028, 'flat_newspaper_bundles', 4)
        rod(m, at(-w/2, 0, h0 + h + .003), at(w/2, 0, h0 + h + .003), .0028, 'flat_newspaper_bundles', 4)
    stack(-.42, .02, .30, .06, tops[0]); stack(-.42, .02, .13, -.05, tops[1], .30)
    stack(.06, -.04, .24, -.10, tops[2]); stack(.52, .06, .17, .14, tops[3])
    stack(.10, .30, .11, .35, tops[1], 0, .40, .28)
    # one bundle cut open, copies fanned where people help themselves and leave coins
    for i in range(6):
        yaw = -.5 + i * .17; x, d = .46 + i * .035, -.30 + abs(i - 2) * .012; c, s = math.cos(yaw), math.sin(yaw)
        slab(m, V3((x - .18 * c + .13 * s, d - .18 * s - .13 * c, .006 + i * .004)), (.36 * c, .36 * s, 0), (0, 0, .006), (-.26 * s, .26 * c, 0),
             'soft_newspaper_bundles', r=PAGES, faces={'t': tops[i % 4]})
    # the clear wrap somebody tore off, and a milk crate the bundles came on
    ball(m, (-.08, -.34, .035), (.16, .10, .035), 'decal_newspaper_bundles', (0, 0, 1, 1), 11, 6, wobble=.32, seed=7, flat=.4)
    m.box(-.78, -.45, .18, .48, 0, .30, 'flat_newspaper_bundles', r=(0, 0, 1, 1))
def paint():
    rng = np.random.default_rng(31); pic = Image.new('RGB', (512, 512), (232, 230, 224)); q = ImageDraw.Draw(pic)
    papers = [('The Morning Ledger', 'CITY OPENS\nTHE NEW HALL', (24, 24, 28)), ('LA MANANA', 'EL TREN LLEGA\nA TIEMPO', (170, 36, 30)),
              ('DAILY PICTURE', 'Home team does it\nin the ninth', (20, 40, 90)), ('El Barrio', 'Mercado nuevo\nen la esquina', (24, 110, 80))]
    for i, (name, head, c) in enumerate(papers):
        x, y = (i % 2) * 256, (i // 2) * 192
        q.rectangle((x, y, x + 256, y + 192), fill=(238, 236, 230) if i % 2 else (232, 230, 224))
        q.rectangle((x, y, x + 256, y + 38), fill=c if i == 2 else (238, 236, 230))
        q.text((x + 128, y + 5), name, font=font(25 if len(name) < 15 else 20), fill=(240, 240, 238) if i == 2 else c, anchor='ma')
        q.line((x + 8, y + 40, x + 248, y + 40), fill=(30, 30, 34), width=3)
        q.text((x + 12, y + 46), head, font=font(23), fill=(24, 24, 28), spacing=2)
        # the photograph: a skyline in grey, a yellow cab, nobody real
        q.rectangle((x + 132, y + 48, x + 246, y + 132), fill=(168, 178, 188))
        for k in range(9):
            bx = x + 136 + k * 13; bh = 24 + (k * 17 + i * 9) % 42; q.rectangle((bx, y + 132 - bh, bx + 11, y + 132), fill=(72 + k * 6, 76 + k * 5, 88 + k * 4))
            for r in range(4): q.rectangle((bx + 2, y + 126 - bh + r * 9, bx + 5, y + 130 - bh + r * 9), fill=(226, 214, 170))
        q.rectangle((x + 150, y + 116, x + 196, y + 130), fill=(232, 182, 30)); q.rectangle((x + 160, y + 108, x + 186, y + 118), fill=(232, 182, 30))
        for col in range(3):
            for r in range(8): q.rectangle((x + 12 + col * 82, y + 140 + r * 6, x + 82 + col * 82 - (r * 7) % 18, y + 143 + r * 6), fill=(120, 120, 118))
    for y in range(384, 512, 3):        # page edges, hundreds of them, none quite even
        q.line((0, y, 512, y + rng.normal(0, 1.4)), fill=(196, 192, 182) if (y // 3) % 2 else (226, 222, 212), width=2)
    for i in range(160): x, y = rng.random() * 512, 384 + rng.random() * 128; q.line((x, y, x + rng.random() * 40, y), fill=(150, 146, 136), width=2)
    a = np.asarray(pic, 'f4') / 255; a *= (.88 + .12 * noise(512, 512, [(90, 1), (12, .4)], 12))[..., None]
    crate = Image.new('RGB', (256, 256), (34, 38, 46)); q = ImageDraw.Draw(crate)
    for y in range(12, 250, 36): q.rectangle((8, y, 248, y + 15), fill=(56, 62, 74))
    for x in range(26, 250, 38): q.rectangle((x, 6, x + 13, 250), fill=(56, 62, 74))
    q.rectangle((0, 0, 256, 30), fill=(72, 78, 90)); q.rectangle((70, 4, 186, 26), fill=(34, 38, 46))
    wrap = np.zeros((128, 128, 4), 'f4'); wrap[..., :3] = (.82, .88, .92); wrap[..., 3] = .18 + .5 * noise(128, 128, [(6, 1), (3, .6)], 4)
    return {'soft_newspaper_bundles': a, 'flat_newspaper_bundles': np.asarray(crate, 'f4') / 255, 'decal_newspaper_bundles': wrap}
