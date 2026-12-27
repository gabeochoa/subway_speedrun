# A row of staff lockers with bent doors, one padlock missing and boots underneath.
def build(m):
    # cabinet on short legs, sloped top so nothing lives up there (a lunch bag lives up there anyway)
    m.box(-.92, .92, -.40, 0, .12, 1.92, 'flat_steel_lockers', r=(.75, 0, 1, 1))
    slab(m, V3((-.94, -.42, 1.92)), (1.88, 0, 0), (0, .42, .14), (0, 0, .025), 'flat_steel_lockers', r=(.75, 0, 1, 1))
    for x in (-.86, 0, .86):
        for d in (-.36, -.05): m.box(x - .025, x + .025, d - .025, d + .025, 0, .12, 'car_dark', scale=.12)
    for i in range(6):
        x = -.92 + i * .307
        ajar = .10 if i == 4 else 0
        if ajar:
            m.front(-.36, x + .02, x + .287, .16, 1.88, 'flat_steel_lockers', (.5, .5, .75, 1), -1)
            c, s = math.cos(.42), math.sin(.42)
            slab(m, V3((x + .012, -.405, .15)), (.283 * c, -.283 * s, 0), (0, 0, 1.74), (.016 * s, .016 * c, 0),
                 'flat_steel_lockers', r=(i * .083, 0, i * .083 + .083, 1), faces={'f': (i * .083, 0, i * .083 + .083, 1)})
        else:
            m.box(x + .012, x + .295, -.425, -.40, .15, 1.89, 'flat_steel_lockers', r=(i * .083, 0, i * .083 + .083, 1))
            m.front(-.428, x + .012, x + .295, .15, 1.89, 'flat_steel_lockers', (i * .083, 0, i * .083 + .083, 1), -1)
        if i != 4:
            m.box(x + .235, x + .275, -.47, -.425, 1.02, 1.18, 'brushed', scale=.1)
            tube(m, (x + .255, -.475, 1.06), 'h', .008, .10, 'brushed', 7)
            if i in (0, 2, 5): m.box(x + .22, x + .29, -.50, -.465, .92, 1.02, 'steel_steel_lockers', r=(0, 0, 1, 1) if i != 2 else (.5, 0, 1, 1))
    # inside the open one: a coat on a hook, a helmet, boots
    ball(m, (.52, -.22, 1.28), (.11, .07, .34), 'soft_steel_lockers', (0, 0, 1, 1), 11, 8, wobble=.14, seed=6)
    ball(m, (.52, -.20, .72), (.105, .10, .075), 'flat_steel_lockers', (.5, 0, .625, .25), 12, 7, squash_top=.8)
    for s in (-1, 1):
        m.box(.52 + s * .07 - .045, .52 + s * .07 + .045, -.34, -.08, 0, .07, 'prop_rubber', scale=.15)
        m.box(.52 + s * .07 - .042, .52 + s * .07 + .042, -.18, -.08, .07, .24, 'prop_rubber', scale=.15)
    ball(m, (-.60, -.18, 2.02), (.13, .09, .07), 'soft_steel_lockers', (0, 0, 1, 1), 11, 7, wobble=.16, seed=10)
    tube(m, (.72, -.16, 1.98), 'h', .045, .20, 'flat_steel_lockers', 12, rr=(.5, 0, .625, .25))
def paint():
    rng = np.random.default_rng(97); pic = Image.new('RGB', (1024, 512), (96, 112, 118)); q = ImageDraw.Draw(pic)
    for i in range(6):
        x = int(i * 85.3); tone = [(96,112,118),(88,104,112),(104,116,120),(92,108,110),(98,110,116),(86,100,108)][i]
        q.rectangle((x, 0, x + 85, 512), fill=tone); q.rectangle((x + 5, 8, x + 80, 504), outline=(62, 74, 80), width=4)
        for y in list(range(42, 110, 13)) + list(range(410, 478, 13)):
            q.rectangle((x + 18, y, x + 68, y + 7), fill=(52, 62, 68)); q.line((x + 18, y + 7, x + 68, y + 7), fill=(140, 150, 156), width=2)
        q.rectangle((x + 24, 126, x + 62, 156), fill=(220, 222, 224), outline=(70, 78, 84), width=2)
        q.text((x + 43, 130), str(14 + i), font=font(24), fill=(40, 46, 54), anchor='ma')
        q.rectangle((x + 58, 238, x + 78, 300), fill=(70, 80, 86))
        for k in range(34):
            xx, yy = x + rng.random() * 85, rng.random() ** .7 * 512
            q.line((xx, yy, xx + rng.normal(0, 14), yy + rng.normal(0, 20)), fill=(70, 82, 88) if rng.random() < .7 else (150, 146, 138), width=3)
        q.rectangle((x, 482, x + 85, 512), fill=(70, 74, 72))
    q.rectangle((512, 256, 768, 512), fill=(44, 48, 52)); q.rectangle((768, 0, 1024, 512), fill=(84, 98, 104))
    q.rectangle((512, 0, 640, 128), fill=(240, 180, 34))
    a = np.asarray(pic, 'f4') / 255; a *= (.87 + .13 * noise(512, 1024, [(90, 1), (12, .4)], 37))[..., None]
    s = np.full((128, 128, 3), (.14, .18, .24), 'f4'); s *= (.7 + .3 * noise(128, 128, [(24, 1)], 8))[..., None]
    brass = np.full((128, 256, 3), (.62, .50, .28), 'f4'); brass[:, 128:] = (.16, .30, .55)
    return {'flat_steel_lockers': a, 'soft_steel_lockers': s, 'steel_steel_lockers': brass}
