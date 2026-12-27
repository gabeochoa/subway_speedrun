# A drinking fountain that has been dry for years, with the mineral stain to prove it once worked.
def build(m):
    # pedestal, basin with a rolled edge, bubbler, push bar, and the pipework behind
    m.box(-.24, .24, -.34, .30, 0, .78, 'steel_dry_fountain', r=(0, 0, .5, 1))
    m.box(-.27, .27, -.37, 0, 0, .07, 'car_dark', scale=.3)
    m.box(-.30, .30, -.46, .02, .78, .86, 'brushed', scale=.5)
    m.top(.845, -.26, .26, -.42, -.02, 'steel_dry_fountain', (.5, 0, 1, 1))   # stained basin
    for x0, x1, d0, d1 in ((-.30, .30, -.48, -.44), (-.30, .30, -.01, .03), (-.32, -.28, -.46, .02), (.28, .32, -.46, .02)):
        m.box(x0, x1, d0, d1, .84, .89, 'brushed', scale=.3)
    disc(m, (0, -.24, .848), .055, 'car_dark', (0, 0, 1, 1), 16)
    for i in range(8): ball(m, (math.cos(i*.78)*.04, -.24 + math.sin(i*.78)*.04, .852), (.008, .008, .004), 'steel', (0,0,1,1), 6, 4)
    # bubbler guard: two horns round a nozzle that points the wrong way now
    tube(m, (0, -.10, .86), 'h', .035, .045, 'brushed', 12)
    rod(m, (0, -.10, .90), (.035, -.16, .96), .012, 'brushed', 8, r2=.008)
    for s in (-1, 1):
        pts = [(s * .07, -.08, .86), (s * .085, -.12, .96), (s * .06, -.18, 1.00)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .011, 'brushed', 8)
    m.box(-.20, .20, -.49, -.45, .68, .76, 'brushed', scale=.25)       # push bar, shiny in the middle
    m.front(-.365, -.18, .18, .18, .58, 'steel_dry_fountain', (0, 0, .5, 1), -1)
    for x in (-.15, .15): tube(m, (x, -.365, .30), 'd', .009, -.008, 'steel', 8, cap=('steel', (0,0,1,1)))
    # bottle filler above it, newer than everything else and also dark
    m.box(-.16, .16, -.14, .32, 1.18, 1.72, 'car_dark', scale=.3)
    m.front(-.145, -.15, .15, 1.20, 1.70, 'flat_dry_fountain', (0, 0, .5, 1), -1)
    m.box(-.10, .10, -.20, -.08, 1.12, 1.18, 'brushed', scale=.2)
def paint():
    rng = np.random.default_rng(127); pic = Image.new('RGB', (512, 512), (168, 172, 176)); q = ImageDraw.Draw(pic)
    for i in range(900): x, y = rng.random() * 256, rng.random() * 512; q.line((x, y, x, y + rng.random() * 50), fill=(148, 152, 156) if rng.random() < .5 else (190, 194, 198), width=1)
    q.rectangle((256, 0, 512, 512), fill=(176, 180, 182))
    for i in range(26):      # mineral rings and green round the drain
        r = 12 + i * 7; q.ellipse((384 - r, 256 - r * .8, 384 + r, 256 + r * .8), outline=(150, 148, 132) if i % 2 else (110, 140, 130), width=6)
    for i in range(200): x, y = 256 + rng.random() * 256, rng.random() * 512; q.ellipse((x, y, x + 14, y + 8), fill=(196, 192, 178))
    a = np.asarray(pic, 'f4') / 255; a *= (.86 + .14 * noise(512, 512, [(70, 1), (10, .4)], 53))[..., None]
    p = Image.new('RGB', (256, 256), (30, 34, 40)); q = ImageDraw.Draw(p)
    q.rectangle((20, 18, 108, 66), fill=(16, 40, 54)); q.text((64, 28), '0', font=font(36), fill=(70, 160, 210), anchor='ma')
    q.ellipse((58, 96, 106, 150), outline=(120, 190, 230), width=5)
    q.text((64, 208), 'BOTTLES', font=font(20), fill=(200, 210, 218), anchor='ma')
    return {'steel_dry_fountain': a, 'flat_dry_fountain': np.asarray(p, 'f4') / 255}
