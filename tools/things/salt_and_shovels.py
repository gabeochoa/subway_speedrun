# The super's kit by the stairs: torn bags of salt, shovels against the railing, and the pink grit spread where people walk.
def build(m):
    m.top(.012, -2.6, 2.6, -1.4, 1.4, 'decal_salt_spread', (0, 0, 1, 1))
    rng = np.random.default_rng(4)
    for i, (x, d, h) in enumerate(((-.55, .25, .22), (.10, .30, .22), (-.22, .27, .44), (.72, .18, .20))):
        ball(m, (x, d, h), (.34, .23, .13), 'flat_salt_bags', (i % 2 * .5, 0, i % 2 * .5 + .5, 1), 14, 9, wobble=.18, seed=i * 9 + 3, flat=.45)
    ball(m, (1.05, -.25, .06), (.34, .28, .09), 'flat_salt_pile', (0, 0, 1, 1), 14, 8, wobble=.3, seed=8, flat=.6)   # the torn one
    tube(m, (-1.05, .25, 0), 'h', .20, .48, 'flat_salt_bags', 14, rr=(0, .5, .5, 1), r2=.23)   # the bucket
    disc(m, (-1.05, .25, .46), .20, 'flat_salt_pile', (0, 0, 1, 1), 14)
    for i, x in enumerate((-.35, -.12, .14)):
        # shovels leaning, blades up
        rod(m, (x, -.55, 0), (x + .06, .18, 1.28), .020, 'wood', 8)
        slab(m, (x - .19, -.62, .01), (.42, 0, 0), (0, .10, .34), (0, .025, 0), 'flat_shovel_blades', ((i % 3) / 3, 0, (i % 3) / 3 + .33, 1))
        rod(m, (x + .06, .18, 1.28), (x + .06, .24, 1.44), .016, 'dark', 7)
        rod(m, (x - .06, .24, 1.44), (x + .18, .24, 1.44), .014, 'dark', 7)
    # a spreader, and a broom
    m.box(.82, 1.22, .55, .92, .38, .78, 'red_steel', scale=.3)
    for s in (-1, 1):
        tube(m, (1.02 + s * .24 - .04, .74, .17), 'x', .17, .08, 'prop_rubber', 14)
        rod(m, (1.02 + s * .18, .80, .70), (1.02 + s * .20, 1.35, 1.02), .014, 'steel', 7)
    rod(m, (.82, 1.35, 1.02), (1.22, 1.35, 1.02), .014, 'dark', 7)
    rod(m, (-1.35, -.4, 0), (-1.25, .25, 1.5), .016, 'wood', 8)
    ball(m, (-1.36, -.46, .14), (.20, .07, .17), 'flat_salt_pile', (0, 0, 1, 1), 12, 8, wobble=.45, seed=14)

def paint():
    rng = np.random.default_rng(6)
    pic = Image.new('RGB', (1024, 256), (238, 238, 240)); d = ImageDraw.Draw(pic)
    for x in (0, 512):
        d.rectangle((x, 0, x + 512, 74), fill=(24, 70, 140)); d.text((x + 60, 12), 'ICE MELT', font=font(58), fill=(250, 250, 252))
        d.text((x + 60, 96), '50 LB', font=font(54), fill=(30, 40, 70)); d.text((x + 60, 170), 'SAFE ON CONCRETE', font=font(30), fill=(110, 116, 126))
        d.polygon([(x + 400, 90), (x + 470, 190), (x + 330, 190)], outline=(90, 170, 220), width=7)
    a = np.asarray(pic).astype('f4') / 255; a *= (.78 + .36 * noise(256, 1024, [(44, 1), (9, .6)], 5))[..., None]
    p = np.ones((128, 128, 3), 'f4') * np.array((.86, .78, .78)); p *= (.78 + .38 * noise(128, 128, [(16, 1), (5, .7)], 3))[..., None]
    b = np.zeros((128, 512, 3), 'f4')
    for i, c in enumerate(((.16, .16, .18), (.80, .55, .10), (.14, .34, .60))): b[:, i * 170:(i + 1) * 170] = c
    b *= (.72 + .48 * noise(128, 512, [(30, 1), (8, .6)], 7))[..., None]
    spread = np.zeros((256, 512, 4), 'f4')
    n = noise(256, 512, [(12, 1), (4, .8)], 9); y, x = np.mgrid[0:256, 0:512]
    spread[..., :3] = np.array((.82, .70, .70))
    spread[..., 3] = np.clip(n * 1.7 - .75, 0, 1) * np.clip(1.4 - np.hypot((x - 256) / 240, (y - 128) / 115), 0, 1)
    return {'flat_salt_bags': np.clip(a, 0, 1), 'flat_salt_pile': p, 'flat_shovel_blades': b, 'decal_salt_spread': spread}
