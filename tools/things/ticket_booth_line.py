# The cheap theater ticket booth and the line for it, stanchions and straps and a board with tonight on it.
def build(m):
    F = 'flat_ticket_booth'; G = 'glow_ticket_booth'
    m.top(.010, -3.4, 3.4, -5.4, 1.2, 'decal_booth_shade', (0, 0, 1, 1))
    m.box(-2.4, 2.4, -.2, 1.0, 0, 2.65, F, faces={'x+': (.6, 0, 1, 1), 'x-': (.6, 0, 1, 1), 'd+': (.6, 0, 1, 1), 'h+': (.6, .85, 1, 1)})
    m.front(-.22, -2.35, 2.35, .55, 2.15, G, (0, 0, .78, .82), -1)
    m.box(-2.4, 2.4, -.30, -.16, 0, .55, F, faces={'d-': (0, .8, .6, 1)})
    m.box(-2.55, 2.55, -.42, 1.05, 2.65, 3.28, G, faces={'d-': (0, .82, 1, 1), 'x+': (.8, .82, 1, 1), 'x-': (.8, .82, 1, 1), 'h+': (0, .82, .3, .9)})
    for x in (-2.35, -.78, .78, 2.35): m.box(x - .05, x + .05, -.28, -.14, .5, 2.65, 'dark', scale=.3)
    for x in (-1.55, 0, 1.55): m.box(x - .55, x + .55, -.62, -.20, 1.02, 1.10, 'steel', scale=.4)   # counters
    # the board with tonight's shows
    for s in (-1, 1): tube(m, (3.05 + s * .8, -.3, 0), 'h', .04, 2.5, 'dark', 10)
    m.box(2.15, 3.95, -.38, -.22, .85, 2.75, G, faces={'d-': (.78, 0, 1, .82), 'd+': (.78, 0, 1, .82), 'h+': (.78, .8, 1, .9)})
    # the line: stanchions and red straps, doubling back once
    posts = []
    for row, d in enumerate((-1.5, -3.1, -4.7)):
        xs = [-2.6 + i * 1.3 for i in range(5)] if row % 2 == 0 else [2.6 - i * 1.3 for i in range(5)]
        for x in xs:
            posts.append((x, d))
            tube(m, (x, d, 0), 'h', .19, .05, 'dark', 14); tube(m, (x, d, .05), 'h', .028, .92, 'steel', 10); ball(m, (x, d, 1.0), (.055, .055, .055), 'steel', (0, 0, 1, 1), 10, 8)
    for a, b in zip(posts, posts[1:]):
        if abs(a[1] - b[1]) < .1 or abs(a[0] - b[0]) < .1:
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .86)
            rod(m, (a[0], a[1], .94), mid, .028, 'soft_booth_straps', 7); rod(m, mid, (b[0], b[1], .94), .028, 'soft_booth_straps', 7)

def paint():
    rng = np.random.default_rng(6)
    a = np.ones((256, 512, 3), 'f4') * np.array((.16, .18, .22)); a *= (.8 + .36 * noise(256, 512, [(44, 1), (9, .5)], 4))[..., None]
    g = Image.new('RGB', (1024, 512), (70, 58, 44)); d = ImageDraw.Draw(g)
    for y in range(420): d.line((0, y, 800, y), fill=(int(238 - y * .16), int(210 - y * .16), int(170 - y * .14)))
    for i in range(3):
        x = 60 + i * 260
        d.rectangle((x, 250, x + 190, 420), fill=(96, 78, 64))
        d.ellipse((x + 66, 132, x + 124, 198), fill=(96, 76, 66)); d.polygon([(x + 44, 270), (x + 62, 198), (x + 128, 198), (x + 146, 270)], fill=(44, 60, 110) if i != 1 else (150, 60, 60))
        d.rectangle((x + 130, 210, x + 196, 270), fill=(36, 42, 56))
        d.text((x + 70, 44), str(i + 1), font=font(76), fill=(190, 40, 40))
    d.rectangle((800, 0, 1024, 420), fill=(18, 20, 34))
    d.text((824, 24), 'TONIGHT', font=font(38), fill=(255, 210, 90))
    shows = ['SHUTTLE  50%', 'CROSSTOWN', 'THE BALL', 'NIGHT TRAIN', '42ND ST', 'ENCORE']
    for i, t in enumerate(shows):
        d.text((824, 92 + i * 54), t, font=font(25), fill=(240, 244, 255) if i % 2 else (255, 170, 80))
    d.rectangle((0, 420, 1024, 512), fill=(190, 30, 36))
    d.text((250, 436), 'HALF PRICE TICKETS', font=font(56), fill=(255, 246, 230))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_ticket_booth': a, 'glow_ticket_booth': g, 'soft_booth_straps': np.ones((128, 128, 3), 'f4') * np.array((.62, .08, .14)), 'decal_booth_shade': sh}
