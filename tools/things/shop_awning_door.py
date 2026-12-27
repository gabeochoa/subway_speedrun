# A real shop entrance across the street: a canvas awning with the name on it, a recessed door, and warm light spilling out.
def build(m):
    F = 'flat_awning_canvas'; G = 'glow_awning_shop'
    # the storefront frame, proud of the flat shops behind it
    for s in (-1, 1): m.box(s * 2.55 - .12, s * 2.55 + .12, -.30, .10, 0, 3.35, 'dark', scale=.5)
    m.box(-2.67, 2.67, -.30, .10, 3.20, 3.42, 'dark', scale=.5)
    m.front(.06, -2.45, -.55, .18, 3.18, G, (0, 0, .5, 1), -1)          # the window, lit
    m.front(.06, 1.05, 2.45, .18, 3.18, G, (.5, 0, .82, 1), -1)
    m.box(-2.45, -.55, -.06, .08, 0, .18, 'dark', scale=.3); m.box(1.05, 2.45, -.06, .08, 0, .18, 'dark', scale=.3)
    # the recessed door, half open in the light
    for s, x in ((-1, -.55), (1, 1.05)): m.box(x - .05, x + .05, -.05, .75, 0, 3.18, 'dark', scale=.4)
    m.front(.72, -.50, 1.0, 0, 3.18, G, (.82, 0, 1, 1), -1)
    slab(m, (.95, .68, 0), (-.72, -.42, 0), (0, 0, 2.55), (.03, -.02, 0), 'dark', (0, 0, 1, 1))
    m.top(.015, -.55, 1.05, -2.3, .7, 'wet_awning_light', (0, 0, 1, 1))   # light on the wet sidewalk
    # the awning: a slope, a valance with the name, and arms
    slab(m, (-2.75, -.05, 3.38), (5.5, 0, 0), (0, -1.55, -.62), (0, 0, .035), F, faces={'f': (0, 0, 1, .62), 'b': (0, .86, 1, 1), 't': (0, .86, 1, .9)})
    m.box(-2.75, 2.75, -1.66, -1.58, 2.38, 2.80, F, faces={'d-': (0, .62, 1, .86), 'd+': (0, .86, 1, 1), 'h+': (0, .86, 1, .9)})
    for s in (-1, 0, 1): rod(m, (s * 2.6, .02, 2.45), (s * 2.6, -1.58, 2.72), .018, 'dark', 7)
    for i in range(13): ball(m, (-2.55 + i * .425, -1.62, 2.34), (.030, .030, .038), G, (.9, .8, 1, 1), 8, 6)
    # crates and a sandwich board by the door
    m.box(-3.15, -2.65, -.85, -.40, 0, .42, 'wood', scale=.3); m.box(-3.10, -2.70, -.80, -.45, .42, .78, 'wood', scale=.3)
    slab(m, (2.75, -.95, 0), (.62, 0, 0), (0, .18, .92), (0, .03, 0), 'flat_awning_board', faces={'f': (0, 0, 1, 1), 'b': (0, 0, 1, 1)})
    slab(m, (2.75, -.55, 0), (.62, 0, 0), (0, -.22, .92), (0, .03, 0), 'flat_awning_board', faces={'f': (0, 0, 1, 1), 'b': (0, 0, 1, 1)})
    return []

def paint():
    a = np.zeros((512, 1024, 3), 'f4')
    for i in range(18): a[:, i * 57:(i + 1) * 57] = (.14, .30, .24) if i % 2 == 0 else (.88, .86, .80)
    a *= (.74 + .38 * noise(512, 1024, [(54, 1), (9, .5)], 4))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((0, 317, 1024, 440), fill=(22, 62, 50))
    d.text((270, 342), 'UNION DELI', font=font(72), fill=(248, 244, 230))
    d.rectangle((0, 440, 1024, 512), fill=(40, 44, 42))
    g = Image.new('RGB', (1024, 512), (80, 62, 42)); e = ImageDraw.Draw(g); rng = np.random.default_rng(7)
    for y in range(512): e.line((0, y, 840, y), fill=(int(235 - y * .22), int(196 - y * .20), int(146 - y * .15)))
    for row in range(4):
        y = 70 + row * 108; e.rectangle((20, y + 76, 820, y + 88), fill=(96, 78, 60))
        for i in range(20):
            x = 34 + i * 40; c = [(190, 70, 50), (240, 200, 90), (90, 150, 90), (240, 238, 230), (70, 100, 170), (200, 140, 80)][(i + row * 2) % 6]
            e.rectangle((x, y + 18, x + 28, y + 76), fill=c); e.rectangle((x + 8, y + 6, x + 20, y + 20), fill=(220, 220, 214))
    e.rectangle((840, 0, 1024, 512), fill=(250, 220, 170))
    e.rectangle((880, 60, 990, 300), fill=(120, 96, 72))
    b = Image.new('RGB', (256, 256), (34, 38, 40)); bd = ImageDraw.Draw(b)
    bd.text((34, 26), 'SOUP', font=font(58), fill=(250, 240, 220)); bd.text((30, 104), 'TOMATO', font=font(40), fill=(250, 200, 170)); bd.text((30, 160), 'SANDWICHES', font=font(30), fill=(240, 240, 236)); bd.text((30, 206), 'ALL NIGHT', font=font(34), fill=(160, 230, 200))
    wet = np.zeros((256, 256, 4), 'f4')
    y, x = np.mgrid[0:256, 0:256]
    wet[..., :3] = np.array((.55, .38, .18))
    wet[..., 3] = np.clip(1 - np.hypot((x - 128) / 105, (y - 235) / 230), 0, 1) * .42 * (.7 + .5 * noise(256, 256, [(30, 1), (8, .6)], 3))
    return {'flat_awning_canvas': pic, 'glow_awning_shop': g, 'flat_awning_board': b, 'wet_awning_light': wet}
