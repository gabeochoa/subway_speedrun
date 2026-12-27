# A theater marquee over the sidewalk, rows of bulbs and a show of our own on the boards.
def build(m):
    F = 'flat_marquee_theater'; G = 'glow_marquee_boards'
    # the theater front behind it: doors, poster cases, a box office
    m.box(-5.2, 5.2, .25, .80, 0, 6.4, F, faces={'d-': (0, 0, 1, .72), 'x+': (0, .72, .4, 1), 'x-': (0, .72, .4, 1), 'h+': (0, .72, .4, .9)})
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
        if i in (1, 2): m.front(.20, x - .85, x + .85, 0, 3.1, G, (.72, 0, 1, .62), -1)
        else: m.box(x - .75, x + .75, .12, .26, .45, 2.85, G, faces={'d-': (i * .18, .62, i * .18 + .18, 1), 'x+': (0, .9, .1, 1), 'x-': (0, .9, .1, 1)})
        m.box(x - .88, x + .88, .08, .28, 3.05, 3.20, 'shiny_marquee_brass', scale=.3)
    # the canopy, out over the sidewalk on rods
    m.box(-4.6, 4.6, -3.2, .35, 3.55, 3.78, 'dark', scale=.8)
    m.box(-4.6, 4.6, -3.2, .35, 3.42, 3.56, G, faces={'h-': (.8, .62, 1, 1), 'd-': (0, .62, .7, .8)})
    for s in (-1, 1):
        rod(m, (s * 4.3, -3.0, 3.78), (s * 4.3, .30, 6.2), .028, 'dark', 8)
        rod(m, (s * 2.0, -3.0, 3.78), (s * 2.0, .30, 6.0), .022, 'dark', 8)
    # three boards: the front and both ends
    m.box(-4.6, 4.6, -3.38, -3.12, 3.78, 5.55, G, faces={'d-': (0, 0, .72, .62), 'h+': (0, .6, .3, .68), 'x+': (0, .6, .1, .68), 'x-': (0, .6, .1, .68)})
    for s in (-1, 1): m.box(s * 4.52 - .13, s * 4.52 + .13, -3.2, .30, 3.78, 5.55, G, faces={'x+': (0, 0, .5, .62), 'x-': (0, 0, .5, .62), 'h+': (0, .6, .3, .68)})
    # bulbs round every board and under the canopy
    for i in range(37):
        x = -4.5 + i * .25
        for h in (3.86, 5.47): ball(m, (x, -3.46, h), (.052, .052, .052), 'glow_marquee_bulbs', ((i % 3) / 3, 0, (i % 3) / 3 + .33, 1), 9, 7)
    for i in range(8):
        for s in (-1, 1): ball(m, (s * 4.66, -3.35, 3.9 + i * .22), (.052, .052, .052), 'glow_marquee_bulbs', ((i % 3) / 3, 0, (i % 3) / 3 + .33, 1), 9, 7)
    for i in range(15):
        for d in (-2.9, -1.9, -.9): ball(m, (-4.2 + i * .6, d, 3.38), (.045, .045, .055), 'glow_marquee_bulbs', (0, 0, .33, 1), 9, 7)
    # the vertical sign up the building
    m.box(5.05, 5.75, -.9, -.55, 3.4, 11.6, G, faces={'x+': (.86, 0, 1, .82), 'x-': (.86, 0, 1, .82), 'd-': (.8, 0, .86, .8)})
    for i in range(30):
        for x in (4.98, 5.82): ball(m, (x, -.72, 3.6 + i * .27), (.055, .055, .055), 'glow_marquee_bulbs', ((i % 3) / 3, 0, (i % 3) / 3 + .33, 1), 9, 7)
    rod(m, (5.4, -.7, 11.6), (5.2, .3, 9.5), .025, 'dark', 7); rod(m, (5.4, -.7, 7.5), (5.2, .3, 7.5), .025, 'dark', 7)

def paint():
    rng = np.random.default_rng(7)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.42, .30, .26))
    a *= (.78 + .38 * noise(512, 1024, [(50, 1), (10, .6)], 5))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for y in range(0, 380, 22): d.line((0, y, 1024, y), fill=(90, 68, 60), width=4)
    g = Image.new('RGB', (1024, 512), (250, 244, 226)); e = ImageDraw.Draw(g)
    e.rectangle((0, 0, 738, 318), fill=(252, 248, 236))
    e.text((60, 26), 'THE SHUTTLE', font=font(92), fill=(190, 26, 36))
    e.text((64, 142), 'A MUSICAL IN TWO TUNNELS', font=font(42), fill=(30, 40, 90))
    e.text((64, 216), 'TONIGHT 8 PM', font=font(62), fill=(20, 22, 30)); e.text((470, 232), 'MATINEE SAT', font=font(36), fill=(90, 96, 110))
    e.rectangle((738, 0, 880, 318), fill=(250, 226, 180))
    for i in range(4): e.ellipse((770, 40 + i * 70, 850, 100 + i * 70), fill=(255, 240, 205))
    e.rectangle((880, 0, 1024, 420), fill=(186, 22, 34))
    for i, ch in enumerate('SHUTTLE'): e.text((912, 14 + i * 58), ch, font=font(58), fill=(255, 240, 210))
    for i in range(4):
        x = i * 184; e.rectangle((x, 318, x + 184, 512), fill=[(40, 60, 150), (190, 40, 90), (20, 150, 140), (250, 170, 30)][i])
        e.text((x + 18, 348), ['THE', '42ND', 'NIGHT', 'ENCORE'][i], font=font(40), fill=(255, 250, 240))
        e.text((x + 18, 404), ['SHUTTLE', 'STREET', 'TRAIN', ''][i], font=font(34), fill=(255, 250, 240))
        e.ellipse((x + 50, 448, x + 140, 512), fill=(255, 230, 170))
    b = np.zeros((128, 512, 3), 'f4')
    for i, c in enumerate(((1, .86, .55), (.55, .38, .18), (.95, .72, .40))): b[:, i * 170:(i + 1) * 170] = c
    return {'flat_marquee_theater': pic, 'glow_marquee_boards': g, 'glow_marquee_bulbs': b, 'shiny_marquee_brass': np.ones((128, 128, 3), 'f4') * np.array((.74, .60, .30))}
