# One bin did not get emptied. The pizza box would not fit, so it lives on top now.
def build(m):
    import math
    for i in range(28):  # the black bag, folded over the rim and hanging in folds
        a, b = i / 28 * 2 * math.pi, (i + 1) / 28 * 2 * math.pi; r = .238 + .012 * math.sin(i * 2.7)
        rod(m, (r * math.cos(a), r * math.sin(a), .975 + .012 * math.sin(i * 3.1)), (r * math.cos(b), r * math.sin(b), .975 + .012 * math.sin((i + 1) * 3.1)), .020, 'soft_full_bin', 6, rr=(0, 0, .4, 1))
        if i % 2 == 0: slab(m, V3((r * math.cos(a), r * math.sin(a), .97)), (.055 * -math.sin(a), .055 * math.cos(a), 0), (0, 0, -.10 - .05 * abs(math.sin(i))), (.006 * math.cos(a), .006 * math.sin(a), 0), 'soft_full_bin', r=(0, 0, .4, 1))
    # the heap that sits in the mouth of the bin, built apart so it can go on a bin that is already there
    ball(m, (0, 0, .97), (.20, .19, .09), 'soft_full_bin', (0, 0, .5, 1), 14, 8, wobble=.24, seed=9)
    slab(m, V3((-.24, -.19, 1.06)), (.24, .03, .035), (0, 0, .035), (-.04, .39, 0), 'flat_full_bin', r=(0, 0, .25, .5), faces={'t': (0, 0, .25, .5), 'f': (.5, 0, 1, .25)})  # box bending over the heap
    slab(m, V3((.00, -.16, 1.095)), (.25, .03, -.055), (0, 0, .035), (-.04, .39, .01), 'flat_full_bin', r=(.25, 0, .5, .5), faces={'t': (.25, 0, .5, .5), 'f': (.5, 0, 1, .25)})
    slab(m, V3((-.22, .18, 1.10)), (.42, .02, .10), (0, 0, .008), (0, .18, .07), 'flat_full_bin', r=(.5, .25, 1, .5))  # lid ajar
    def cup(x, d, h, lean=0.0, lying=False):
        if lying:
            rod(m, (x, d, h + .04), (x + .13, d + .03, h + .035), .030, 'flat_full_bin', 12, rr=(0, .5, .25, 1), r2=.042)
            rod(m, (x + .13, d + .03, h + .035), (x + .145, d + .035, h + .035), .044, 'cream', 12); return
        tube(m, (x, d, h), 'h', .032, .13, 'flat_full_bin', 12, rr=(0, .5, .25, 1), r2=.044)
        tube(m, (x, d, h + .13), 'h', .047, .014, 'cream', 14)
        tube(m, (x, d, h + .144), 'h', .038, .010, 'cream', 14)
        rod(m, (x + .01, d, h + .15), (x + .07, d + .03, h + .30), .0045, 'flat_full_bin', 6, rr=(.25, .5, .35, .7))  # straw
    cup(.12, -.13, 1.00); cup(-.15, .10, .98); cup(.02, .16, 1.02, lying=True); cup(-.10, -.18, 1.04, lying=True)
    for i, (x, d, h) in enumerate(((.17, .05, 1.0), (-.18, -.05, 1.02), (.06, -.02, 1.09))):   # bags and wrappers
        ball(m, (x, d, h), (.075, .06, .05), 'soft_full_bin', (.5, 0, 1, 1), 10, 6, wobble=.42, seed=20 + i)
    tube(m, (-.04, -.16, 1.02), 'h', .033, .12, 'flat_full_bin', 12, rr=(.25, .5, .5, 1))   # a can, upright against the odds
    rod(m, (.14, .14, 1.02), (.24, .20, 1.10), .004, 'flat_full_bin', 5)                     # a straw
    # what missed: a cup on its side, a lid, napkins, a paper bag going soft
    cup(.34, -.34, 0, lying=True); cup(-.40, -.22, 0)
    disc(m, (.18, -.48, .012), .045, 'cream', (0, 0, 1, 1), 14)
    ball(m, (-.28, -.42, .07), (.11, .08, .075), 'soft_full_bin', (.5, 0, 1, 1), 11, 7, wobble=.2, seed=31, flat=.3)
    for i, (x, d, h) in enumerate(((.20, -.08, 1.04), (-.05, .20, 1.03), (.42, .18, .045), (-.38, .28, .04))):
        ball(m, (x, d, h), (.055, .05, .048), 'soft_full_bin', (.5, 0, 1, 1), 7, 5, wobble=.45, seed=50 + i)  # crumpled paper, faceted
    ball(m, (.05, -.52, .022), (.09, .07, .022), 'soft_full_bin', (.5, 0, 1, 1), 10, 5, wobble=.3, seed=33, flat=.4)
def spill(m): m.top(.006, -.55, .65, -.75, .15, 'wet_full_bin', (0, 0, 1, 1)); return []
PIECES = {'full_bin_spill': spill}
def paint():
    rng = np.random.default_rng(41); pic = Image.new('RGB', (512, 512), (238, 234, 226)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 0, 256, 256), fill=(228, 218, 198)); q.ellipse((38, 28, 218, 208), outline=(178, 44, 34), width=7)
    q.text((128, 76), 'SLICE', font=font(52), fill=(178, 44, 34), anchor='ma')
    q.text((128, 132), 'HOT', font=font(34), fill=(44, 110, 70), anchor='ma')
    for i in range(10):        # grease, which is the whole point of the box
        x, y = rng.random() * 256, rng.random() * 256; s = rng.random() * 42 + 8
        q.ellipse((x, y, x + s, y + s * .7), fill=(206, 184, 146))
    q.rectangle((256, 0, 512, 128), fill=(214, 202, 182)); q.rectangle((256, 128, 512, 256), fill=(236, 230, 218))
    for i in range(50): x, y = 256 + rng.random() * 256, 128 + rng.random() * 128; q.ellipse((x, y, x + rng.random() * 50 + 6, y + rng.random() * 24 + 4), fill=(214, 194, 158))
    q.rectangle((0, 256, 128, 512), fill=(242, 240, 236)); q.rectangle((0, 330, 128, 410), fill=(172, 130, 96))
    q.text((64, 352), 'COFFEE', font=font(19), fill=(250, 248, 244), anchor='ma')
    q.rectangle((128, 256, 256, 512), fill=(36, 110, 76)); q.rectangle((128, 330, 256, 400), fill=(240, 242, 240))
    q.text((192, 348), 'FIZZ', font=font(30), fill=(36, 110, 76), anchor='ma')
    a = np.asarray(pic, 'f4') / 255; a *= (.88 + .12 * noise(512, 512, [(70, 1), (10, .4)], 15))[..., None]
    s = np.zeros((256, 512, 3), 'f4'); s[:, :256] = (.16, .16, .18); s[:, 256:] = (.78, .72, .62)
    s *= (.6 + .4 * noise(256, 512, [(26, 1), (6, .7)], 8))[..., None]
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; r = np.hypot(x * .9, y) + .3 * (noise(256, 256, [(50, 1)], 4) - .5)
    w = np.zeros((256, 256, 4), 'f4'); w[..., :3] = (.10, .07, .05); w[..., 3] = np.clip((.75 - r) * 1.8, 0, .55)
    return {'flat_full_bin': a, 'soft_full_bin': s, 'wet_full_bin': w}
