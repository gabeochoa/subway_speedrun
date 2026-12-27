# Christmas trees for sale on the sidewalk: a wooden rack, two rows of firs, a string of bulbs and a sign with the prices.
def _tree(m, x, d, h, seed):
    rng = np.random.default_rng(seed)
    tube(m, (x, d, 0), 'h', .035, .34, 'wood', 8)
    tube(m, (x, d, .22), 'h', .16, .07, 'wood', 10)   # the nailed-on cross of wood it stands in
    m.box(x - .24, x + .24, d - .035, d + .035, .02, .06, 'wood', scale=.3); m.box(x - .035, x + .035, d - .24, d + .24, .02, .06, 'wood', scale=.3)
    tiers = 7
    for i in range(tiers):
        t = i / (tiers - 1); r = (.52 - .40 * t) * h / 2.1 * (1 + (rng.random() - .5) * .14)
        z = .28 + t * (h - .55)
        # each tier sags at the skirt, so it is a wobbly ball flattened underneath rather than a cone
        ball(m, (x + (rng.random() - .5) * .05, d + (rng.random() - .5) * .05, z + .13), (r, r * .94, .31), 'soft_fir_needles', (0, 0, 1, 1), 16, 7, wobble=.30, seed=seed + i * 7, flat=.35)
    rod(m, (x, d, h - .18), (x + .03, d, h + .08), .014, 'soft_fir_needles', 6, r2=.003)

def build(m):
    m.top(.010, -2.8, 2.8, -1.0, 1.0, 'decal_tree_shade', (0, 0, 1, 1))
    for s in (-1, 1):   # the rack: posts, rails and a lean-to back
        for x in (-2.6, 0, 2.6): m.box(x - .045, x + .045, .78, .87, 0, 1.9, 'wood', scale=.4) if s > 0 else None
    for h in (.5, 1.15, 1.82): m.box(-2.7, 2.7, .79, .86, h, h + .09, 'wood', scale=.5)
    for x in (-2.6, -1.3, 0, 1.3, 2.6): rod(m, (x, .82, 1.86), (x, -.15, 2.28), .032, 'wood', 6)
    m.box(-2.7, 2.7, -.20, -.13, 2.24, 2.33, 'wood', scale=.5)
    heights = [2.3, 1.9, 2.5, 2.0, 2.4, 1.8]
    for i, x in enumerate((-2.25, -1.35, -.45, .45, 1.35, 2.25)): _tree(m, x, .42, heights[i], 20 + i * 13)
    for i, x in enumerate((-1.8, -.9, 0, .9, 1.8)): _tree(m, x, -.35, heights[(i + 2) % 6] * .82, 90 + i * 17)
    _tree(m, 2.85, -.55, 1.45, 201)
    # bulbs strung along the front rail, sagging between the posts
    for span in range(4):
        x0 = -2.6 + span * 1.3
        pts = [(x0 + i * .1625, -.18, 2.30 - .17 * math.sin(math.pi * i / 8)) for i in range(9)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .007, 'dark', 5)
        for i, p in enumerate(pts[1:-1]): ball(m, (p[0], p[1], p[2] - .055), (.028, .028, .036), 'glow_tree_bulbs', ((i + span) % 4 * .25, 0, (i + span) % 4 * .25 + .25, 1), 8, 6); tube(m, (p[0], p[1], p[2] - .03), 'h', .011, .035, 'dark', 6)
    # the sign, a stump with a saw on it, and netting
    m.box(-.62, .62, -.86, -.80, .78, 1.30, 'flat_tree_sign', faces={'d-': (0, 0, 1, 1), 'd+': (0, .9, .2, 1), 'x+': (0, .9, .2, 1), 'x-': (0, .9, .2, 1), 'h+': (0, .9, .2, 1)})
    for s in (-1, 1): rod(m, (s * .5, -.83, 0), (s * .5, -.83, .82), .025, 'wood', 6)
    tube(m, (-2.85, -.65, 0), 'h', .24, .42, 'wood', 14); disc(m, (-2.85, -.65, .425), .235, 'flat_tree_sign', (.75, .7, 1, 1), 14)
    slab(m, (-3.0, -.72, .44), (.55, .18, 0), (0, 0, .09), (.006, .006, 0), 'steel', (0, 0, 1, 1))
    m.box(-3.12, -2.96, -.78, -.62, .42, .56, 'red_steel', scale=.2)
    for i in range(9): ball(m, (-2.4 + i * .55, -.78 + (i % 3) * .12, .015), (.09, .07, .025), 'soft_fir_needles', (0, 0, 1, 1), 8, 5, wobble=.4, seed=i + 300, flat=.5)

def paint():
    a = np.zeros((512, 512, 3), 'f4'); a[:] = (.035, .10, .055)
    pic = Image.fromarray((a * 255).astype('u1')); d = ImageDraw.Draw(pic); rng = np.random.default_rng(7)
    for i in range(5200):
        x, y = rng.random() * 512, rng.random() * 512; t = rng.random()
        c = (int(18 + t * 40), int(58 + t * 78), int(34 + t * 42)) if rng.random() < .85 else (70, 90, 60)
        d.line((x, y, x + (rng.random() - .5) * 16, y + 5 + rng.random() * 11), fill=c, width=2)
    for i in range(120):   # brown where the branches are bare
        x, y = rng.random() * 512, rng.random() * 512; d.line((x, y, x + 20, y + 8), fill=(66, 52, 38), width=2)
    s = Image.new('RGB', (512, 256), (238, 234, 222)); e = ImageDraw.Draw(s)
    e.rectangle((0, 0, 512, 62), fill=(22, 78, 48)); e.text((120, 10), 'CHRISTMAS TREES', font=font(38), fill=(245, 242, 230))
    for i, t in enumerate(['5-6 FT    $65', '6-7 FT    $85', '7-8 FT   $110', 'STANDS    $25']): e.text((60, 78 + i * 42), t, font=font(32), fill=(28, 30, 32))
    e.text((330, 205), 'WE DELIVER', font=font(24), fill=(170, 40, 35))
    e.ellipse((392, 186, 500, 246), fill=(196, 168, 128))
    for i in range(4): e.ellipse((402 + i * 8, 192 + i * 5, 490 - i * 8, 240 - i * 5), outline=(150, 122, 88), width=2)
    b = np.zeros((128, 512, 3), 'f4')
    for i, c in enumerate(((.95, .75, .35), (.85, .20, .15), (.20, .65, .30), (.25, .40, .90))): b[:, i * 128:(i + 1) * 128] = c
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'soft_fir_needles': pic, 'flat_tree_sign': s, 'glow_tree_bulbs': b, 'decal_tree_shade': sh}
