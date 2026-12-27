# A job behind blue plywood: real 1.2 by 2.4 m sheets on a 2x4 frame, a padlocked door in one of them,
# notices in plastic sleeves, and orange mesh sagging between posts, with cones.
import math
SHEET = 1.22
def build(m):
    for i in range(5):  # sheets, each a hair out of line with the next
        x = -2.5 * SHEET + i * SHEET; d = (-.006, .004, -.002, .008, -.004)[i]
        if i == 3:  # the sheet with the door in it: pieces round the opening
            for a, b, h0, h1 in ((x, x + .16, .02, 2.42), (x + 1.06, x + SHEET, .02, 2.42), (x + .16, x + 1.06, 2.06, 2.42)):
                m.box(a, b, d - .012, d + .012, h0, h1, 'flat_ts_hoarding', scale=.4)
            m.box(x + .15, x + 1.07, d - .016, d + .01, .03, 2.06, 'car_dark', scale=.3)  # dark gap all round
            for a, b, h0, h1 in ((x + .15, x + .19, .03, 2.06), (x + 1.03, x + 1.07, .03, 2.06), (x + .15, x + 1.07, 2.02, 2.06)):
                m.box(a, b, d - .035, d - .01, h0, h1, 'wood', scale=.3)  # wooden door edge
            m.box(x + .18, x + 1.04, d - .030, d - .002, .04, 2.04, 'flat_ts_door', scale=.4)  # the door, with thickness
            for h in (.35, 1.05, 1.75): m.box(x + .14, x + .22, d - .045, d - .030, h, h + .12, 'steel', scale=.2)  # hinges
            m.box(x + .94, x + 1.10, d - .048, d - .038, 1.02, 1.10, 'steel', scale=.2)  # hasp
            m.box(x + .985, x + 1.055, d - .075, d - .045, .90, 1.00, 'steel', scale=.15)  # padlock body
            rod(m, (x + 1.00, d - .06, 1.00), (x + 1.00, d - .06, 1.06), .008, 'steel', n=6); rod(m, (x + 1.04, d - .06, 1.00), (x + 1.04, d - .06, 1.06), .008, 'steel', n=6); rod(m, (x + 1.00, d - .06, 1.06), (x + 1.04, d - .06, 1.06), .008, 'steel', n=6)
            continue
        m.box(x + .004, x + SHEET - .004, d - .012, d + .012, .02, 2.42, 'car_dark', scale=.8)
        m.front(d - .014, x + .004, x + SHEET - .004, .02, 2.42, 'flat_ts_hoarding', (i / 5, 0, (i + 1) / 5, 1), -1)
    for x in (-3.05, 3.05): m.box(x - .045, x + .045, -.02, .07, 0, 2.46, 'wood', scale=.5)  # 2x4 ends
    m.box(-3.10, 3.10, -.02, .07, 2.42, 2.51, 'wood', scale=.6)
    m.box(-3.10, 3.10, -.06, .10, 0, .09, 'wood', scale=.6)  # sill, kicked
    for x in (-1.83, -.61, .61, 1.83): m.box(x - .02, x + .02, .012, .10, 0, 2.42, 'wood', scale=.5)
    for x, h in ((-.95, 1.42), (-.58, 1.38), (.25, 1.46)):  # notices in sleeves, standing off the boards
        m.front(-.030, x, x + .30, h, h + .40, 'flat_ts_notice', (0, 0, 1, 1), -1)
        m.box(x - .008, x + .308, -.034, -.028, h + .40, h + .415, 'steel', scale=.2)
    def cone(x, d, tip=0):
        m.box(x - .19, x + .19, d - .19, d + .19, 0, .022, 'flat_ts_cone', scale=.3)
        m.box(x - .15, x + .15, d - .15, d + .15, .022, .045, 'flat_ts_cone', scale=.3)
        for h0, h1, r0, r1, mat in ((.04, .20, .145, .115, 'flat_ts_cone'), (.20, .32, .115, .092, 'cream'), (.32, .44, .092, .070, 'flat_ts_cone'), (.44, .53, .070, .053, 'cream'), (.53, .71, .053, .026, 'flat_ts_cone')):
            rod(m, (x, d, h0), (x + tip * h1, d, h1), r0, mat, n=14, r2=r1)
    cone(-2.5, -.75); cone(-.2, -.92, .03); cone(2.2, -.70)
    posts = (-3.0, 0.0, 3.0)
    for x in posts:
        rod(m, (x, -.78, 0), (x, -.78, 1.05), .016, 'steel', n=8)
        m.box(x - .16, x + .16, -.94, -.62, 0, .07, 'prop_rubber', scale=.3)
    for a, b in zip(posts, posts[1:]):  # mesh, sagging in each bay
        def at(t, h): return (a + (b - a) * t, -.78 - .05 * math.sin(math.pi * t), h - .10 * math.sin(math.pi * t) * (h / 1.0))
        for i in range(25):
            t = i / 24; rod(m, at(t, .16), at(t, .98), .0035, 'flat_ts_cone', n=4)
        for h in (.16, .32, .48, .65, .82, .98):
            pts = [at(i / 12, h) for i in range(13)]
            for p, q in zip(pts, pts[1:]): rod(m, p, q, .004 if h < .9 else .007, 'flat_ts_cone', n=4)
    return []
def paint():
    W, H = 2560, 1024; r = np.random.default_rng(9)
    n = noise(H, W, [(90, 1), (16, .7), (4, .5)], 3); grain = noise(H, 64, [(8, 1)], 5)
    c = np.array((.055, .17, .34)) * (.78 + .45 * n)[..., None]
    c *= (.80 + .38 * np.repeat(grain, W // 64 + 1, 1)[:, :W])[..., None]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(6):
        x = i * W // 5; d.line([(x, 0), (x, H)], fill=(5, 12, 24, 255), width=5); d.line([(x + 4, 0), (x + 4, H)], fill=(70, 110, 150, 120), width=2)
    for i in range(5):  # screws into the studs, and along the rails
        for x in (i * W // 5 + 22, (i + 1) * W // 5 - 22):
            for y in range(36, H, 128):
                d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(185, 190, 196, 255)); d.line([(x - 4, y), (x + 4, y)], fill=(70, 74, 80, 255), width=2)
        for y in (30, H - 34):
            for x in range(i * W // 5 + 70, (i + 1) * W // 5 - 40, 110): d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(180, 186, 192, 255))
    d.text((70, 90), 'WORK IN\nPROGRESS', font=font(92), fill=(228, 235, 240, 235), spacing=8)
    d.text((2110, 100), 'A-37119', font=font(86), fill=(228, 235, 240, 220))  # stencilled job number
    d.text((70, H - 190), 'KEEP OUT', font=font(64), fill=(220, 228, 235, 200))
    for _ in range(240):  # grain showing through the paint
        x = float(r.uniform(0, W)); d.line([(x, 0), (x + float(r.normal(0, 18)), H)], fill=(30, 64, 104, int(r.uniform(25, 80))), width=int(r.uniform(1, 4)))
    for _ in range(90):  # filled screw holes from the last job
        x, y = float(r.uniform(0, W)), float(r.uniform(0, H)); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(112, 96, 74, 210))
    for _ in range(700):
        x, y = float(r.uniform(0, W)), float(r.uniform(H * .72, H)); s = float(r.uniform(3, 46))
        d.line([(x, y), (x + s, y + float(r.uniform(-7, 7)))], fill=(195, 200, 204, int(r.uniform(18, 100))), width=int(r.uniform(1, 4)))
    for _ in range(130):
        x = float(r.uniform(0, W)); d.line([(x, H - float(r.uniform(0, 130))), (x + float(r.uniform(-10, 10)), H)], fill=(22, 20, 18, int(r.uniform(40, 150))), width=int(r.uniform(2, 8)))
    N = Image.new('RGB', (256, 340), (236, 234, 226)); q = ImageDraw.Draw(N, 'RGBA')
    q.rectangle((0, 0, 256, 52), fill=(178, 44, 32)); q.text((128, 26), 'NOTICE', font=font(34), fill=(255, 255, 255), anchor='mm')
    q.text((18, 68), 'Work in this area', font=font(25), fill=(30, 32, 38))
    for k in range(11): q.line([(18, 116 + k * 19), (238 - float(r.uniform(0, 70)), 116 + k * 19)], fill=(95, 98, 104), width=5)
    q.polygon([(0, 340), (150, 0), (230, 0), (80, 340)], fill=(255, 255, 255, 62))  # the plastic catching the light
    return {'flat_ts_hoarding': im, 'flat_ts_notice': N, 'flat_ts_door': np.full((128, 128, 3), (.05, .16, .32), 'f4'), 'flat_ts_cone': np.full((128, 128, 3), (.92, .30, .05), 'f4')}
