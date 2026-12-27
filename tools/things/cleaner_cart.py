# The cleaner's cart left against a column while its owner is somewhere else: mop bucket, bag, bottles and all.
def build(m):
    G, Y, B = (0, 0, .5, .5), (.5, 0, 1, .5), (0, .5, .5, 1)   # grey plastic, yellow plastic, the bag
    # low deck on casters, the little ones swivelled the way they stopped
    m.box(-.68, .60, -.27, .27, .15, .21, 'flat_cleaner_cart', r=G)
    m.box(-.68, .60, -.29, -.26, .21, .25, 'flat_cleaner_cart', r=G); m.box(-.68, .60, .26, .29, .21, .25, 'flat_cleaner_cart', r=G)
    for x, d, yaw in ((-.56, -.20, .5), (-.56, .20, -.3), (.48, -.20, 0), (.48, .20, 0)):
        m.box(x - .035, x + .035, d - .035, d + .035, .11, .16, 'steel', scale=.15)
        c, s = math.cos(yaw), math.sin(yaw); rod(m, (x - .03 * s, d - .03 * c, .075), (x + .03 * s, d + .03 * c, .075), .072 if x > 0 else .055, 'prop_rubber', 14)
        rod(m, (x - .036 * s, d - .036 * c, .075), (x + .036 * s, d + .036 * c, .075), .024, 'brushed', 10)
    # --- the yellow bucket, wider at the rim, grey water in it and a wringer bolted on the back
    bx, bd = -.43, 0
    lo, hi = .20, .56; a, b, c, e = .17, .20, .23, .26
    cnr = lambda w, q, h: [(bx - w, bd - q, h), (bx + w, bd - q, h), (bx + w, bd + q, h), (bx - w, bd + q, h)]
    L, U = cnr(a, b, lo), cnr(c, e, hi)
    for i in range(4): m.poly([L[i], L[(i+1)%4], U[(i+1)%4], U[i]] if i % 2 == 0 else [L[(i+1)%4], L[i], U[i], U[(i+1)%4]], 'flat_cleaner_cart', corners_uv(Y))
    # fix winding by drawing the rim and the water; the sides above are closed in pairs
    m.top(.53, bx - .205, bx + .205, bd - .235, bd + .235, 'shiny_cleaner_cart', (0, 0, 1, 1))
    for x0, x1, d0, d1 in ((bx-.24, bx+.24, bd-.275, bd-.245), (bx-.24, bx+.24, bd+.245, bd+.275), (bx-.24, bx-.21, bd-.25, bd+.25), (bx+.21, bx+.24, bd-.25, bd+.25)):
        m.box(x0, x1, d0, d1, .55, .585, 'flat_cleaner_cart', r=Y)
    m.front(bd - .263, bx - .13, bx + .13, .34, .50, 'flat_cleaner_cart', (.52, .52, .74, .70), -1)
    m.box(bx - .17, bx + .17, .10, .30, .56, .82, 'flat_cleaner_cart', r=Y)          # wringer
    for i in range(7): m.box(bx - .15 + i * .045, bx - .125 + i * .045, .085, .105, .60, .78, 'car_dark', scale=.1)
    rod(m, (bx + .16, .20, .80), (bx + .34, .24, .94), .012, 'steel', 7); tube(m, (bx + .34, .24, .94), 'x', .018, .13, 'prop_rubber', 8)
    # mop: grey head squeezed in the wringer, handle leaning on the cabinet
    ball(m, (bx - .02, .17, .82), (.13, .085, .075), 'soft_cleaner_cart', (0, 0, .5, 1), 12, 7, wobble=.22, seed=4)
    rod(m, (bx - .02, .17, .84), (-.02, .10, 1.72), .013, 'wood', 8)
    rod(m, (bx - .02, .17, .82), (bx + .02, .15, .98), .022, 'steel', 8)
    # --- the cabinet: open shelves at the front, a tray on top
    x0, x1, d0, d1 = -.10, .38, -.25, .25
    m.box(x0, x1, .20, d1, .21, 1.13, 'flat_cleaner_cart', r=G)
    for x in (x0, x1): m.box(x - .018, x + .018, d0, d1, .21, 1.13, 'flat_cleaner_cart', r=G)
    for h in (.21, .52, .82, 1.10): m.box(x0, x1, d0, d1, h, h + .035, 'flat_cleaner_cart', r=G)
    m.box(x0 - .02, x1 + .02, d0 - .02, d0 + .01, 1.13, 1.20, 'flat_cleaner_cart', r=G)
    m.box(x0 - .02, x1 + .02, d1 - .01, d1 + .02, 1.13, 1.20, 'flat_cleaner_cart', r=G)
    rod(m, (x1 + .02, .18, 1.16), (x1 + .14, .18, 1.16), .014, 'steel', 8); rod(m, (x1 + .14, -.18, 1.16), (x1 + .14, .18, 1.16), .016, 'prop_rubber', 8)
    rod(m, (x1 + .02, -.18, 1.16), (x1 + .14, -.18, 1.16), .014, 'steel', 8)
    def bottle(x, d, h, col, tall=.24):
        tube(m, (x, d, h), 'h', .037, tall * .78, 'flat_cleaner_cart', 12, rr=col)
        tube(m, (x, d, h + tall * .78), 'h', .037, .035, 'flat_cleaner_cart', 12, rr=col, r2=.012)
        m.box(x - .012, x + .055, d - .010, d + .010, h + tall - .015, h + tall + .012, 'car_dark', scale=.1)
        rod(m, (x + .045, d, h + tall - .01), (x + .02, d, h + tall - .075), .006, 'car_dark', 5)
    cols = [(.75, .52, .82, .70), (.82, .52, .89, .70), (.89, .52, .96, .70), (.52, .72, .59, .90)]
    for i, (x, h) in enumerate(((0.0, .855), (.10, .855), (.20, .855), (.29, .855), (.02, .555), (.27, .555), (.05, 1.135), (.16, 1.135))):
        bottle(x, -.13 if i < 6 else -.08, h, cols[i % 4], .22 if i % 3 else .26)
    ball(m, (.15, -.10, .62), (.09, .07, .065), 'soft_cleaner_cart', (0, 0, .5, 1), 10, 6, wobble=.18, seed=9)   # rags
    m.box(-.04, .16, -.18, .05, .245, .40, 'flat_cleaner_cart', r=(.60, .72, .82, .90))                        # a box of liners
    tube(m, (.27, -.08, .245), 'h', .075, .17, 'flat_cleaner_cart', 14, rr=(.82, .72, .96, .90))              # a tub with a lid
    tube(m, (.27, -.08, .415), 'h', .080, .022, 'flat_cleaner_cart', 14, rr=Y)
    m.box(.20, .34, -.16, -.02, 1.135, 1.20, 'soft_cleaner_cart', r=(0, 0, 1, 1))                              # gloves and a cloth
    # --- the bag hanging off the end in its steel hoop, half full
    for d in (-.20, .20): rod(m, (.38, d, 1.06), (.66, d, 1.06), .009, 'steel', 6)
    rod(m, (.66, -.20, 1.06), (.66, .20, 1.06), .009, 'steel', 6)
    ball(m, (.52, 0, .66), (.145, .21, .40), 'flat_cleaner_cart', B, 14, 9, wobble=.10, seed=6, flat=.25)
    m.box(.40, .65, -.205, .205, 1.02, 1.075, 'flat_cleaner_cart', r=B)
    # broom and dustpan clipped to the back
    rod(m, (.30, .30, .10), (.16, .24, 1.48), .011, 'wood', 8)
    slab(m, V3((.20, .29, .16)), (.20, 0, -.02), (.015, .01, -.16), (0, .035, 0), 'soft_cleaner_cart', r=(.5, 0, 1, 1))
    m.box(.19, .42, .28, .325, .14, .20, 'wood', scale=.2)
    slab(m, V3((-.06, .285, .24)), (.24, 0, 0), (0, .02, .26), (0, .012, 0), 'flat_cleaner_cart', r=G)
    # a wet floor sign folded flat against the cabinet side, ready
    slab(m, V3((x0 - .035, -.16, .30)), (0, .30, 0), (0, .015, .62), (-.018, 0, 0), 'flat_cleaner_cart', r=Y, faces={'f': (.52, .52, .74, .70)})
def paint():
    rng = np.random.default_rng(3); pic = Image.new('RGB', (512, 512), (128, 130, 132)); q = ImageDraw.Draw(pic)
    q.rectangle((256, 0, 512, 256), fill=(226, 178, 22)); q.rectangle((0, 256, 256, 512), fill=(44, 52, 68))
    for i in range(260):   # scuffs on the grey, dirt ground into the yellow
        x, y = rng.random() * 256, rng.random() * 256; q.line((x, y, x + rng.normal(0, 22), y + rng.normal(0, 4)), fill=(96, 98, 100) if rng.random() < .6 else (162, 164, 166), width=2)
        x, y = 256 + rng.random() * 256, rng.random() ** .5 * 256; q.ellipse((x, y, x + rng.random() * 26 + 3, y + rng.random() * 8 + 2), fill=(150, 116, 30) if rng.random() < .7 else (92, 80, 58))
    for i in range(120): x, y = rng.random() * 256, 256 + rng.random() * 256; q.line((x, y, x + rng.normal(0, 7), y + 30 + rng.random() * 60), fill=(30, 36, 50), width=3)
    q.rectangle((266, 266, 379, 358), fill=(232, 184, 24)); q.rectangle((272, 272, 373, 352), outline=(24, 24, 24), width=4)
    q.polygon([(322, 282), (348, 322), (296, 322)], outline=(24, 24, 24), width=5); q.text((322, 292), '!', font=font(30), fill=(24, 24, 24), anchor='ma')
    q.text((322, 326), 'WET FLOOR', font=font(17), fill=(24, 24, 24), anchor='ma')
    for i, c in enumerate(((38, 92, 170), (200, 220, 228), (52, 148, 92), (226, 120, 34))):
        x = 384 + (i % 3) * 36 if i < 3 else 266; y = 266 if i < 3 else 369
        q.rectangle((x, y, x + 36, y + 92), fill=c); q.rectangle((x + 3, y + 26, x + 33, y + 74), fill=(238, 236, 230))
        q.rectangle((x + 6, y + 32, x + 30, y + 38), fill=(40, 40, 44))
        for k in range(4): q.rectangle((x + 6, y + 44 + k * 7, x + 26 - k * 3, y + 47 + k * 7), fill=(130, 130, 128))
    q.rectangle((307, 369, 420, 461), fill=(196, 172, 138)); q.rectangle((307, 369, 420, 392), fill=(52, 86, 140))
    q.text((363, 373), 'LINERS', font=font(18), fill=(240, 240, 238), anchor='ma')
    q.rectangle((420, 369, 492, 461), fill=(232, 230, 224)); q.rectangle((420, 392, 492, 430), fill=(178, 42, 36))
    a = np.asarray(pic, 'f4') / 255; a *= (.82 + .18 * noise(512, 512, [(80, 1), (11, .5), (3, .2)], 8))[..., None]
    mop = np.full((128, 256, 3), .62, 'f4'); mop[..., 0] *= 1.02; mop[:, 128:] = (.45, .34, .20)
    mop *= (.55 + .45 * (np.sin(np.arange(256)[None, :] * 2.4) * .5 + .5))[..., None] * (.8 + .2 * noise(128, 256, [(20, 1)], 2))[..., None]
    return {'flat_cleaner_cart': a, 'soft_cleaner_cart': mop, 'shiny_cleaner_cart': np.full((128, 128, 3), (.16, .15, .13), 'f4')}
