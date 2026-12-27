# A moving truck double-parked with its ramp down, blankets and a dolly, and the back lit from inside.
def build(m):
    F = 'flat_moving_van'; G = 'glow_moving_van'
    m.top(.012, -1.7, 1.7, -4.6, 6.6, 'decal_van_shade', (0, 0, 1, 1))
    # the box, open at the back. It runs along d, cab toward -d
    for s in (-1, 1): m.box(s * 1.22 - .035, s * 1.22 + .035, -2.2, 3.6, .78, 3.35, F, faces={'x+': (0, 0, 1, .72), 'x-': (0, 0, 1, .72), 'd-': (0, .72, .2, 1), 'd+': (0, .72, .2, 1)})
    m.box(-1.26, 1.26, -2.2, -2.12, .78, 3.35, F, faces={'d-': (0, .72, .5, 1), 'd+': (0, .72, .5, 1)})
    m.box(-1.26, 1.26, -2.2, 3.6, 3.35, 3.43, 'cream', scale=.6)
    m.box(-1.22, 1.22, -2.2, 3.6, .70, .80, 'wood', scale=.5)          # the floor you can see
    m.front(-2.10, -1.18, 1.18, .80, 3.33, G, (0, 0, .62, 1), 1)       # lit inside, stacked to the roof
    m.box(-1.26, 1.26, 3.56, 3.64, 3.02, 3.38, 'dark', scale=.4)       # the rolled-up door
    for i in range(5): m.box(-1.26, 1.26, 3.58, 3.66, 3.04 + i * .07, 3.08 + i * .07, 'steel', scale=.3)
    for s in (-1, 1): m.box(s * 1.22 - .05, s * 1.22 + .05, 3.56, 3.66, .70, 3.38, 'dark', scale=.3)
    # the ramp, down to the road, with its cleats
    slab(m, (-.62, 3.60, .78), (1.24, 0, 0), (0, 2.85, -.76), (0, .012, .045), 'steel', (0, 0, 1, 1))
    for i in range(12):
        d = 3.85 + i * .235; h = .78 - (d - 3.60) * .267
        m.box(-.60, .60, d, d + .05, h + .035, h + .065, 'dark', scale=.3)
    # the cab
    m.box(-1.12, 1.12, -4.05, -2.25, .42, 1.18, F, faces={'x+': (.5, .72, 1, 1), 'x-': (.5, .72, 1, 1), 'd-': (0, .72, .5, 1), 'h+': (.5, .72, 1, .85)})
    m.box(-1.08, 1.08, -3.85, -2.30, 1.18, 2.02, G, faces={'x+': (.62, 0, 1, .55), 'x-': (.62, 0, 1, .55), 'd-': (.62, .55, 1, 1), 'd+': (.62, 0, 1, .3)})
    m.box(-1.10, 1.10, -3.90, -2.26, 2.02, 2.14, 'cream', scale=.5)
    m.box(-1.14, 1.14, -4.18, -4.05, .36, .74, 'dark', scale=.4)
    for x in (-.84, .84): ball(m, (x, -4.12, .92), (.16, .05, .10), G, (.9, .8, 1, 1), 12, 8)
    for s in (-1, 1):
        rod(m, (s * 1.08, -3.80, 1.90), (s * 1.34, -4.05, 2.0), .016, 'dark', 7); m.box(s * 1.34 - .035, s * 1.34 + .035, -4.10, -4.0, 1.70, 2.06, 'dark', scale=.2)
        for d in (-3.35, 2.45, 3.05):
            tube(m, (1.08 if s > 0 else -1.30, d, .46), 'x', .46, .22, 'prop_rubber', 20)
            tube(m, (1.28 if s > 0 else -1.34, d, .46), 'x', .21, .06, 'steel', 14)
    m.box(-1.0, 1.0, -2.2, 3.6, .30, .72, 'dark', scale=.6)
    # what came out of it: wrapped furniture, boxes, a dolly, blankets, cones
    m.box(1.75, 2.85, 2.4, 3.3, 0, 1.15, 'soft_van_blankets', faces={'d-': (0, 0, .5, 1), 'x+': (.5, 0, 1, 1), 'x-': (.5, 0, 1, 1), 'h+': (0, 0, .5, .5), 'd+': (0, 0, .5, 1)})   # a dresser in a blanket
    for i, (x, d, h) in enumerate(((2.0, 4.2, .55), (2.55, 4.35, .42), (2.1, 4.25, 1.02), (1.75, 5.0, .48))):
        m.box(x - .26, x + .26, d - .22, d + .22, h - .48, h, 'flat_van_boxes', faces={'d-': (i % 2 * .5, 0, i % 2 * .5 + .5, 1), 'x+': (0, 0, .5, 1), 'x-': (0, 0, .5, 1), 'h+': (.5, 0, 1, .6), 'd+': (0, 0, .5, 1)})
    for s in (-1, 1): rod(m, (-1.55 + s * .19, 4.6, 0), (-1.55 + s * .19, 5.05, 1.25), .018, 'red_steel', 8)   # the dolly
    for h, d in ((.35, 4.73), (.75, 4.87), (1.15, 5.02)): rod(m, (-1.74, d, h), (-1.36, d, h), .014, 'red_steel', 7)
    m.box(-1.78, -1.32, 4.32, 4.62, 0, .035, 'steel', scale=.2)
    for s in (-1, 1): tube(m, (-1.55 + s * .24 - .04, 4.62, .13), 'x', .13, .08, 'prop_rubber', 14)
    for x, d in ((-1.8, 6.2), (1.9, 6.4), (-1.9, -4.4)):
        m.box(x - .19, x + .19, d - .19, d + .19, 0, .025, 'flat_van_boxes', faces={'h+': (.8, .8, 1, 1)})
        tube(m, (x, d, .02), 'h', .155, .68, 'flat_van_cone', 14, r2=.035)

def paint():
    rng = np.random.default_rng(8)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.86, .87, .88))
    a *= (.82 + .28 * noise(512, 1024, [(70, 1), (10, .5)], 4))[..., None]
    a[300:] *= np.linspace(1, .80, 212)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in range(0, 1024, 64): d.line((x, 0, x, 370), fill=(170, 174, 178), width=4)   # panel ribs
    d.rectangle((0, 250, 1024, 300), fill=(232, 120, 30))
    d.text((70, 66), 'TWO GUYS', font=font(96), fill=(32, 62, 120)); d.text((70, 168), 'AND A STAIRWELL', font=font(58), fill=(32, 62, 120))
    d.text((700, 96), 'MOVING', font=font(54), fill=(232, 120, 30)); d.text((700, 162), 'STORAGE', font=font(54), fill=(232, 120, 30))
    d.text((70, 316), 'NO JOB TOO WALK-UP', font=font(36), fill=(90, 94, 100))
    for i in range(120):
        x, y = rng.random() * 1024, 300 + rng.random() * 210; d.ellipse((x, y, x + 22, y + 7), fill=(120, 122, 124))
    g = Image.new('RGB', (512, 512), (60, 52, 42)); e = ImageDraw.Draw(g)
    for y in range(512): e.line((0, y, 318, y), fill=(int(205 - y * .16), int(178 - y * .15), int(140 - y * .12)))
    for row in range(4):
        y = 60 + row * 112
        for i in range(3):
            x = 18 + i * 102; e.rectangle((x, y, x + 94, y + 104), fill=[(176, 146, 108), (96, 110, 96), (150, 120, 92)][(i + row) % 3]); e.rectangle((x, y, x + 94, y + 104), outline=(80, 70, 58), width=5)
            e.line((x + 47, y, x + 47, y + 104), fill=(200, 186, 162), width=9)
    e.rectangle((318, 0, 512, 512), fill=(48, 56, 64))
    e.polygon([(330, 512), (400, 120), (512, 60), (512, 512)], fill=(86, 100, 114))
    e.rectangle((460, 410, 512, 512), fill=(255, 240, 200))
    b = np.ones((256, 512, 3), 'f4') * np.array((.30, .36, .34))
    b *= (.72 + .5 * noise(256, 512, [(26, 1), (7, .7)], 6))[..., None]
    bp = Image.fromarray((np.clip(b, 0, 1) * 255).astype('u1')); bd = ImageDraw.Draw(bp)
    for x in (80, 260, 430): bd.rectangle((x, 0, x + 26, 256), fill=(226, 224, 216))   # the tape holding it on
    c = Image.new('RGB', (512, 256), (170, 137, 96)); cd = ImageDraw.Draw(c)
    for x in (0, 256):
        cd.line((x + 128, 0, x + 128, 256), fill=(120, 96, 68), width=7); cd.rectangle((x + 106, 0, x + 150, 256), fill=(202, 186, 160))
        cd.text((x + 30, 60), 'KITCHEN' if x == 0 else 'BOOKS', font=font(46), fill=(52, 58, 96))
        cd.text((x + 30, 130), 'HEAVY', font=font(38), fill=(170, 50, 42))
    cone = np.zeros((128, 128, 3), 'f4'); cone[:] = (.85, .34, .09); cone[40:66] = (.88, .86, .82)
    cone *= (.66 + .44 * noise(128, 128, [(30, 1), (7, .5)], 2))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .6
    return {'flat_moving_van': pic, 'glow_moving_van': g, 'soft_van_blankets': bp, 'flat_van_boxes': c, 'flat_van_cone': cone, 'decal_van_shade': sh}
