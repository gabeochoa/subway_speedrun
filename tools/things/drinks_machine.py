# A lit drinks machine with a paper on it that says out of order, in handwriting, at a slant.
def build(m):
    # cabinet against the wall, glowing front, dark where the drinks should drop
    m.box(-.52, .52, -.62, 0, .07, 1.92, 'flat_drinks_machine', r=(.75, 0, 1, 1))
    m.box(-.48, .48, -.58, -.04, 0, .09, 'car_dark', scale=.5)
    m.box(-.54, .54, -.64, 0, 1.92, 1.97, 'car_dark', scale=.5)
    m.front(-.628, -.52, .52, .07, 1.92, 'glow_drinks_machine', (0, 0, .625, 1), -1)
    m.box(-.52, -.47, -.66, -.62, .07, 1.92, 'car_dark', scale=.3); m.box(.47, .52, -.66, -.62, .07, 1.92, 'car_dark', scale=.3)
    # the drop bin, a real recess with a flap, and one can that never got picked up
    m.box(-.42, .10, -.66, -.60, .16, .52, 'car_dark', scale=.4)
    m.front(-.612, -.40, .08, .18, .50, 'flat_drinks_machine', (.625, .75, .75, 1), -1)
    slab(m, V3((-.40, -.655, .50)), (.48, 0, 0), (0, -.035, -.20), (0, -.008, 0), 'decal_drinks_machine', r=(0, 0, 1, 1))
    tube(m, (-.28, -.64, .20), 'x', .033, .12, 'flat_drinks_machine', 12, rr=(.75, 0, .875, .25))
    # coin panel proud of the glass, buttons that do nothing now
    m.box(.20, .44, -.69, -.62, .86, 1.62, 'car_dark', scale=.3)
    m.front(-.694, .21, .43, .88, 1.60, 'flat_drinks_machine', (.625, 0, .75, .75), -1)
    for r in range(4):
        for c in range(2): tube(m, (.27 + c * .10, -.694, 1.08 + r * .11), 'd', .021, -.014, 'glow_drinks_machine', 10, rr=(.65 + r * .07, 0, .71 + r * .07, .1), cap=('glow_drinks_machine', (.65 + r * .07, 0, .71 + r * .07, .1)))
    # the paper, taped on at a slant over the prices
    c, s = math.cos(-.09), math.sin(-.09)
    slab(m, V3((-.34, -.645, 1.18)), (.34 * c, 0, .34 * s), (-.42 * s, .006, .42 * c), (0, -.004, 0), 'flat_drinks_machine', r=(0, 0, .5, .5), faces={'f': (0, 0, .5, .5)})
    # cable down the side to a wall plate, and a crate of empties beside it
    pts = [(.52, -.10, 1.60), (.58, -.08, 1.10), (.56, -.05, .62), (.60, -.03, .40)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .009, 'prop_rubber', 6)
    m.box(.56, .66, -.035, 0, .34, .48, 'steel', scale=.15)
    m.box(-.92, -.56, -.44, -.08, 0, .32, 'flat_drinks_machine', r=(.5, .5, .75, 1))
    for i in range(8): tube(m, (-.86 + (i % 4) * .085, -.36 + (i // 4) * .16, .28), 'h', .033, .12, 'flat_drinks_machine', 10, rr=(.75, 0, .875, .25) if i % 2 else (0, .5, .125, .75))
def paint():
    rng = np.random.default_rng(27)
    g = Image.new('RGB', (512, 512), (20, 60, 120)); q = ImageDraw.Draw(g)
    for y in range(512): q.line((0, y, 320, y), fill=(18 + y // 14, 58 + y // 18, 126 - y // 22))
    q.ellipse((-120, 90, 300, 470), fill=(36, 108, 178)); q.ellipse((-60, 140, 260, 430), fill=(64, 148, 208))
    # a made-up soda, cold, with the bubbles drawn the way the lightbox has them
    q.rounded_rectangle((118, 66, 222, 420), 26, fill=(196, 38, 44)); q.rounded_rectangle((118, 66, 152, 420), 20, fill=(226, 86, 86))
    q.ellipse((122, 58, 218, 86), fill=(206, 210, 214)); q.ellipse((156, 64, 184, 80), outline=(140, 144, 150), width=3)
    q.rectangle((118, 176, 222, 262), fill=(246, 246, 244)); q.text((170, 188), 'FIZZ', font=font(52), fill=(196, 38, 44), anchor='ma')
    q.text((170, 240), 'cola', font=font(20, False), fill=(60, 60, 66), anchor='ma')
    for i in range(180):
        x, y = rng.random() * 320, rng.random() * 512; s = rng.random() * 7 + 2
        q.ellipse((x, y, x + s, y + s), outline=(210, 236, 250), width=2)
    q.rectangle((0, 430, 320, 512), fill=(14, 34, 72)); q.text((160, 448), 'ICE COLD', font=font(40), fill=(226, 244, 252), anchor='ma')
    cols = ((196,38,44),(36,140,80),(240,150,30),(40,80,180))
    for i, c in enumerate(cols): q.rectangle((332 + i * 36, 0, 364 + i * 36, 52), fill=c)
    a = np.asarray(g, 'f4') / 255; a *= (.9 + .1 * noise(512, 512, [(60, 1)], 4))[..., None]
    a[300:340, :320] *= .55          # one tube in the lightbox has died
    pic = Image.new('RGB', (512, 512), (240, 238, 232)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 0, 256, 256), fill=(242, 240, 234))
    for i, t in enumerate(('OUT OF', 'ORDER', 'sorry!!')):
        q.text((128 + (i - 1) * 6, 44 + i * 62), t, font=font(52 if i < 2 else 34, i < 2), fill=(36, 36, 90), anchor='ma')
    q.rectangle((70, 0, 186, 26), fill=(226, 216, 192))
    q.rectangle((384, 0, 512, 512), fill=(28, 56, 104))       # sides
    for i in range(200): x, y = 384 + rng.random() * 128, rng.random() * 512; q.line((x, y, x + rng.normal(0, 14), y + rng.normal(0, 20)), fill=(20, 42, 80) if rng.random() < .6 else (52, 88, 140), width=3)
    q.rectangle((320, 0, 384, 384), fill=(36, 38, 42))        # coin panel
    q.rectangle((328, 18, 376, 66), fill=(16, 40, 36)); q.text((352, 28), '----', font=font(24), fill=(80, 220, 170), anchor='ma')
    q.rectangle((330, 84, 374, 92), fill=(10, 10, 12)); q.ellipse((342, 104, 362, 124), outline=(170, 174, 178), width=4)
    q.rectangle((328, 140, 376, 210), fill=(52, 54, 58))
    for r in range(4): q.rectangle((332, 230 + r * 36, 372, 252 + r * 36), fill=(24, 24, 28))
    q.rectangle((320, 384, 384, 512), fill=(18, 18, 20))
    q.rectangle((256, 256, 384, 512), fill=(36, 62, 110))
    for y in range(270, 500, 36): q.rectangle((264, y, 378, y + 15), fill=(56, 86, 138))
    for x in range(282, 380, 34): q.rectangle((x, 262, x + 12, 506), fill=(56, 86, 138))
    b = np.asarray(pic, 'f4') / 255; b *= (.87 + .13 * noise(512, 512, [(80, 1), (10, .4)], 11))[..., None]
    flap = np.zeros((128, 128, 4), 'f4'); flap[..., :3] = (.30, .34, .38); flap[..., 3] = .55 + .3 * noise(128, 128, [(30, 1)], 2)
    return {'glow_drinks_machine': a, 'flat_drinks_machine': b, 'decal_drinks_machine': flap}
