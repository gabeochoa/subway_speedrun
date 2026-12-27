# A hand truck of bottled water for the newsstand, parked with its nose to the wall.
def build(m):
    R = (0, 0, .5, 1)
    tilt = .13
    # frame: two rails, cross bars with a curve at the top, toe plate, axle and honest pneumatic wheels
    for s in (-1, 1):
        rod(m, (s * .19, 0, .10), (s * .19, tilt, 1.28), .016, 'flat_hand_truck', 9, rr=R)
        rod(m, (s * .19, tilt, 1.28), (s * .10, tilt + .03, 1.38), .016, 'flat_hand_truck', 9, rr=R)
        rod(m, (s * .19, .02, .16), (s * .25, .05, .16), .012, 'steel', 7)
        tube(m, (s * .235, .05, .16), 'x', .155, s * .055, 'prop_rubber', 18)
        tube(m, (s * .265, .05, .16), 'x', .070, s * .012, 'flat_hand_truck', 14, rr=R)
    rod(m, (-.10, tilt + .03, 1.38), (.10, tilt + .03, 1.38), .017, 'prop_rubber', 9)
    for h in (.34, .68, 1.02): rod(m, (-.19, tilt * h / 1.28, h), (.19, tilt * h / 1.28, h), .011, 'flat_hand_truck', 7, rr=R)
    slab(m, V3((-.19, -.28, .025)), (.38, 0, 0), (0, .30, .045), (0, 0, .012), 'steel', r=(0, 0, .6, .6))
    # cases of water: bottles under clear wrap, cardboard tray under each case
    for level in range(3):
        h = .08 + level * .30; d = -.10 + level * .028
        m.box(-.21, .21, d - .17, d + .17, h, h + .055, 'flat_hand_truck', r=(.5, .65, 1, 1))
        for i in range(6):
            for j in range(4):
                x, y = -.165 + i * .066, d - .125 + j * .083
                tube(m, (x, y, h + .045), 'h', .030, .17, 'shiny_hand_truck', 9)
                tube(m, (x, y, h + .215), 'h', .030, .045, 'shiny_hand_truck', 9, r2=.011)
                tube(m, (x, y, h + .26), 'h', .013, .022, 'flat_hand_truck', 8, rr=(.5, 0, .625, .2))
        m.box(-.215, .215, d - .175, d + .175, h + .04, h + .285, 'decal_hand_truck', r=(0, 0, 1, 1), skip='h-')
        m.front(d - .178, -.15, .15, h + .10, h + .20, 'flat_hand_truck', (.5, .2, 1, .45), -1)
    # a strap over the load and a jacket over the handle
    for s in (-1, 1): slab(m, V3((s * .12, -.30, .06)), (.035, 0, 0), (0, .05, .92), (0, -.008, 0), 'flat_hand_truck', r=(.5, 0, .56, .2))
def paint():
    rng = np.random.default_rng(37); pic = Image.new('RGB', (512, 512), (168, 44, 36)); q = ImageDraw.Draw(pic)
    for i in range(340):
        x, y = rng.random() * 256, rng.random() * 512; q.line((x, y, x + rng.normal(0, 12), y + rng.normal(0, 30)), fill=(196, 196, 198) if rng.random() < .45 else (126, 34, 28), width=3)
    q.rectangle((256, 0, 512, 512), fill=(240, 244, 248))
    q.rectangle((256, 0, 288, 102), fill=(30, 90, 170))
    q.rectangle((256, 102, 512, 230), fill=(30, 110, 190)); q.text((384, 122), 'SPRING', font=font(44), fill=(244, 250, 252), anchor='ma')
    q.text((384, 172), '24 BOTTLES', font=font(26), fill=(200, 232, 248), anchor='ma')
    q.rectangle((256, 333, 512, 512), fill=(178, 152, 116))
    for i in range(160): x, y = 256 + rng.random() * 256, 333 + rng.random() * 179; q.line((x, y, x + rng.normal(0, 30), y), fill=(150, 126, 92), width=2)
    a = np.asarray(pic, 'f4') / 255; a *= (.87 + .13 * noise(512, 512, [(80, 1), (10, .4)], 19))[..., None]
    water = np.full((128, 128, 3), (.55, .72, .86), 'f4'); water *= (.8 + .2 * noise(128, 128, [(18, 1)], 3))[..., None]
    wrap = np.zeros((256, 256, 4), 'f4'); wrap[..., :3] = (.86, .92, .96)
    y, x = np.mgrid[:256, :256]; wrap[..., 3] = .10 + .28 * np.exp(-(((x - y * .4 - 50) / 18) ** 2)) + .16 * noise(256, 256, [(14, 1), (5, .6)], 6)
    cloth = np.full((128, 128, 3), (.16, .20, .26), 'f4'); cloth *= (.7 + .3 * noise(128, 128, [(24, 1)], 8))[..., None]
    return {'flat_hand_truck': a, 'shiny_hand_truck': water, 'decal_hand_truck': wrap, 'soft_hand_truck': cloth}
