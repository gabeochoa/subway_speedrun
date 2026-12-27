# The red steps: glass treads lit from underneath, with the booth under them and rails up the sides.
def build(m):
    R = 'glow_red_steps'
    n = 12
    for i in range(n):
        d = -i * .52; h = .42 + i * .38; w = 4.6 - i * .10
        m.box(-w, w, d - .58, d, 0, h - .10, 'dark', scale=1.0)
        m.box(-w, w, d - .60, d + .02, h - .10, h, R, faces={'h+': (0, 0, 1, .55), 'd+': (0, .55, 1, 1), 'x+': (0, .55, .3, 1), 'x-': (0, .55, .3, 1)})
    top = .42 + n * .38
    m.box(-3.6, 3.6, -n * .52 - 1.4, -n * .52, 0, top - .42, 'dark', scale=1.0)
    m.box(-3.6, 3.6, -n * .52 - 1.4, -n * .52, top - .52, top - .40, R, faces={'h+': (0, 0, 1, .55)})
    for s in (-1, 1):
        for i in range(n + 1):
            x = s * (4.7 - i * .10); tube(m, (x, -i * .52, .42 + i * .38), 'h', .028, 1.0, 'steel', 10)
        rod(m, (s * 4.7, 0, 1.42), (s * 3.6, -n * .52, top + .55), .032, 'steel', 10)
        rod(m, (s * 4.7, 0, 1.0), (s * 3.6, -n * .52, top + .13), .020, 'steel', 8)
        # glass side panels
        slab(m, (s * 4.68, 0, .45), (0, -n * .52, top - .45), (0, 0, .95), (.025, 0, 0), 'decal_steps_glass', (0, 0, 1, 1), skip='lrtu')
    # the front of the booth underneath, lit
    m.front(.06, -3.4, 3.4, 0, .40, R, (0, .8, 1, 1), 1)

def paint():
    a = np.ones((256, 512, 3), 'f4') * np.array((.92, .06, .10))
    a *= (.82 + .34 * noise(256, 512, [(40, 1), (9, .6)], 4))[..., None]
    a[::4] *= .80
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in range(0, 512, 86): d.line((x, 0, x, 256), fill=(70, 8, 14), width=6)
    g = np.zeros((128, 256, 4), 'f4'); g[..., :3] = np.array((.70, .82, .90)); g[..., 3] = .16 + .18 * noise(128, 256, [(40, 1), (10, .6)], 3)
    return {'glow_red_steps': pic, 'decal_steps_glass': g}
