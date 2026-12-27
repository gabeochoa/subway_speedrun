# Black rubber mats at the foot of the street stairs, wet through and curling at one corner.
def build(m):
    # three mats laid edge to edge, none quite square, tread worn where the feet land
    def mat(x, d, yaw, w=1.5, q=.95):
        c, s = math.cos(yaw), math.sin(yaw)
        slab(m, V3((x - w/2 * c + q/2 * s, d - w/2 * s - q/2 * c, .004)), (w * c, w * s, 0), (0, 0, .014), (-q * s, q * c, 0),
             'wet_rubber_mats', r=(0, 0, 1, 1), faces={'t': (0, 0, 1, 1)})
    mat(-1.52, 0, .015); mat(0, .035, -.02); mat(1.52, -.02, .03)
    slab(m, V3((2.10, -.50, .012)), (.22, .03, 0), (0, -.10, .075), (0, 0, .010), 'wet_rubber_mats', r=(.8, .8, 1, 1))  # curled corner
    return []
def paint():
    rng = np.random.default_rng(59)
    a = np.zeros((256, 512, 4), 'f4'); a[..., :3] = (.055, .055, .06); a[..., 3] = 1
    y, x = np.mgrid[:256, :512]
    tread = ((x // 14 + y // 14) % 2) * .035 + (np.sin(x * 1.2) > .7) * .05
    a[..., :3] += tread[..., None]
    a[8:20, :] += .10; a[-20:-8, :] += .10; a[:, 8:20] += .10; a[:, -20:-8] += .10       # bevelled edge catching light
    a[..., :3] *= (.7 + .5 * noise(256, 512, [(70, 1), (12, .6)], 8))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1'), 'RGBA'); q = ImageDraw.Draw(pic)
    for i in range(26):      # wet footprints walking off the mat, and grit
        cx, cy = 30 + i * 36 % 470, 60 + (i % 2) * 90 + rng.normal(0, 16)
        q.ellipse((cx, cy, cx + 34, cy + 12), fill=(92, 98, 104, 150)); q.ellipse((cx - 10, cy, cx, cy + 11), fill=(92, 98, 104, 130))
    for i in range(900): x, y = rng.random() * 512, rng.random() * 256; q.rectangle((x, y, x + 2, y + 2), fill=(150, 146, 136, 190))
    return {'wet_rubber_mats': pic}
