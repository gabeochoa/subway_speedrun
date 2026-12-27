# A bike somebody walked down here and chained to the railing, helmet on the bars.
def build(m):
    # wheels with spokes, a diamond frame, and everything a commute hangs off it
    wheels = [(-.56, 0), (.58, .05)]
    for cx, turn in wheels:
        for i in range(26):
            a, b = i / 26 * 6.283, (i+1) / 26 * 6.283
            rod(m, (cx + math.cos(a)*.345, math.sin(a)*turn*.2, .345 + math.sin(a)*.345), (cx + math.cos(b)*.345, math.sin(b)*turn*.2, .345 + math.sin(b)*.345), .016, 'prop_rubber', 6)
            rod(m, (cx + math.cos(a)*.325, 0, .345 + math.sin(a)*.325), (cx + math.cos(b)*.325, 0, .345 + math.sin(b)*.325), .006, 'brushed', 4)
        for i in range(18):
            a = i / 18 * 6.283; rod(m, (cx, .012 if i % 2 else -.012, .345), (cx + math.cos(a)*.325, 0, .345 + math.sin(a)*.325), .0022, 'brushed', 3)
        tube(m, (cx, -.03, .345), 'd', .022, .06, 'brushed', 10)
    bb, seat, head = (-.05, 0, .34), (-.20, 0, .92), (.42, .02, .96)
    for a, b in ((bb, seat), (seat, head), (bb, head), (bb, (-.56, 0, .345)), (seat, (-.56, 0, .345)), (head, (.58, .05, .345))):
        rod(m, a, b, .017, 'flat_indoor_bike', 9, rr=(0, 0, .5, 1))
    rod(m, seat, (-.23, 0, 1.02), .012, 'brushed', 7)
    ball(m, (-.25, 0, 1.05), (.15, .075, .035), 'car_dark', (0,0,1,1), 12, 7, flat=.4)
    rod(m, head, (.40, .02, 1.06), .012, 'brushed', 7)
    rod(m, (.40, -.24, 1.08), (.40, .28, 1.08), .011, 'brushed', 8)
    for s in (-1, 1):
        rod(m, (.40, s*.18, 1.08), (.40, s*.27, 1.08), .017, 'prop_rubber', 8)
        rod(m, (.40, s*.15, 1.07), (.48, s*.17, .98), .006, 'brushed', 5)      # brake levers
        rod(m, (bb[0], s*.07, .34), (bb[0] + s*.12, s*.10, .34 - s*.14), .010, 'steel', 6)
        m.box(bb[0] + s*.12 - .07, bb[0] + s*.12 + .07, s*.10 - .035, s*.10 + .035, .34 - s*.14 - .012, .34 - s*.14 + .012, 'car_dark', scale=.1)
    tube(m, (-.05, .035, .34), 'd', .105, .008, 'steel', 20)
    rod(m, (-.05, .04, .445), (-.56, .04, .39), .005, 'car_dark', 4); rod(m, (-.05, .04, .235), (-.56, .04, .30), .005, 'car_dark', 4)
    # fenders, rack, a pannier, lights, bell
    for cx in (-.56, .58):
        for i in range(10):
            a, b = .3 + i*.24, .3 + (i+1)*.24
            slab(m, V3((cx + math.cos(a)*.375, -.035, .345 + math.sin(a)*.375)), (math.cos(b)*.375 - math.cos(a)*.375, 0, math.sin(b)*.375 - math.sin(a)*.375), (0, .07, 0), (0, 0, .005), 'car_dark', r=(0,0,.5,.5))
    for x in np.linspace(-.72, -.24, 6): rod(m, (x, -.09, .76), (x, .09, .76), .006, 'steel', 5)
    for s in (-1, 1): rod(m, (-.72, s*.09, .76), (-.24, s*.09, .76), .007, 'steel', 6)
    m.box(-.68, -.32, .10, .24, .40, .74, 'soft_indoor_bike', r=(0, 0, .5, 1))
    ball(m, (.40, .10, 1.02), (.11, .10, .085), 'flat_indoor_bike', (.5, 0, 1, .5), 13, 8, squash_top=.85)   # helmet
    # U-lock through the frame to the rail behind, and a cable for the front wheel
    for s in (-1, 1): rod(m, (-.02 + s*.07, .02, .62), (-.02 + s*.07, .30, .86), .009, 'car_dark', 7)
    rod(m, (-.09, .30, .86), (.05, .30, .86), .009, 'car_dark', 7)
    m.box(-.10, .06, -.01, .05, .56, .65, 'flat_indoor_bike', r=(.5, .5, .75, 1))
    pts = [(.58, .05, .60), (.44, .20, .82), (.20, .30, .88), (.02, .28, .80)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .007, 'prop_rubber', 6)
def paint():
    p = Image.new('RGB', (512, 256), (24, 70, 74)); q = ImageDraw.Draw(p)
    rng = np.random.default_rng(149)
    for i in range(160): x, y = rng.random()*256, rng.random()*256; q.line((x,y,x+rng.normal(0,14),y+rng.normal(0,8)), fill=(200,204,206), width=2)
    q.rectangle((256, 0, 512, 128), fill=(230, 232, 234))
    for i in range(6): q.rectangle((276 + i*38, 18, 296 + i*38, 110), fill=(40,44,52))
    q.rectangle((256, 128, 384, 256), fill=(220, 160, 40))
    s = np.full((128, 256, 3), (.16,.18,.22), 'f4'); s *= (.72+.28*noise(128,256,[(26,1)],9))[...,None]
    return {'flat_indoor_bike': np.asarray(p,'f4')/255, 'soft_indoor_bike': s}
