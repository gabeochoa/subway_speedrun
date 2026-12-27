# A glass case with our own drawing of the station as it was, dusty on top.
def build(m):
    # timber and steel case, sloped glass, the drawing lying under it with an old tile beside it
    m.box(-.78, .78, -.34, .34, .08, .82, 'wood_display_case', r=(.5, 0, 1, 1))
    m.box(-.82, .82, -.38, .38, 0, .09, 'car_dark', scale=.6)
    m.box(-.74, .74, -.30, .30, .82, .86, 'flat_display_case', r=(0, .75, .5, 1))
    slab(m, V3((-.70, -.02, .865)), (1.02, 0, 0), (0, .30, .012), (0, 0, .006), 'flat_display_case', r=(0, 0, .625, .75), faces={'t': (0, 0, .625, .75)})
    m.box(.42, .68, -.18, .08, .86, .895, 'cream', scale=.25)          # a salvaged wall tile
    m.top(.898, .44, .66, -.16, .06, 'flat_display_case', (.625, 0, .85, .35))
    tube(m, (.55, .18, .87), 'h', .045, .025, 'steel_display_case', 16)  # a token, huge in its mount
    for x in (-.78, .78):
        for d in (-.34, .34): rod(m, (x, d, .84), (x, d * .82, 1.10 if d > 0 else .98), .014, 'brushed', 8)
    slab(m, V3((-.78, -.34, .98)), (1.56, 0, 0), (0, .62, .12), (0, 0, .006), 'decal_display_case', r=(0, 0, 1, 1))
    for s in (-1, 1):
        pts = [(s * .78, -.34, .84), (s * .78, .34, .84), (s * .78, .28, 1.10), (s * .78, -.34, .98)]
        m.poly(pts if s > 0 else pts[::-1], 'decal_display_case', corners_uv((0, 0, 1, 1)))
    m.front(-.345, -.78, .78, .84, .98, 'decal_display_case', (0, 0, 1, 1), -1)
    rod(m, (-.78, -.34, .98), (.78, -.34, .98), .014, 'brushed', 8); rod(m, (-.78, .28, 1.10), (.78, .28, 1.10), .014, 'brushed', 8)
    # label on the front and fingerprints where children press
    m.front(-.396, -.34, .34, .52, .74, 'flat_display_case', (.625, .35, 1, .65), -1)
    m.box(-.36, .36, -.39, -.37, .50, .76, 'brushed', scale=.3)
def paint():
    rng = np.random.default_rng(109); pic = Image.new('RGB', (1024, 512), (232, 224, 202)); q = ImageDraw.Draw(pic)
    # our drawing: the hall in one-point perspective, columns, a train, people in old coats
    q.rectangle((0, 0, 640, 384), fill=(226, 218, 196))
    vx, vy = 340, 190
    for x, y in ((0,0),(640,0),(0,384),(640,384),(0,120),(640,110)): q.line((x, y, vx, vy), fill=(120, 112, 96), width=3)
    for i in range(7):
        t = i / 7; x = 30 + t * 250; h = 330 - t * 230; w = 34 - t * 22
        q.rectangle((x, 190 - h/2, x + w, 190 + h/2), fill=(38, 84, 70))
        q.rectangle((640 - x - w, 190 - h/2, 640 - x, 190 + h/2), fill=(38, 84, 70))
    for i in range(12): q.line((0, 384 - i*i*2, 640, 384 - i*i*2), fill=(170, 160, 140), width=2)
    q.rectangle((360, 130, 560, 250), fill=(70, 76, 84))
    for i in range(6): q.rectangle((372 + i * 30, 148, 394 + i * 30, 196), fill=(226, 210, 160))
    for x, y, s, c in ((180,250,1.0,(50,48,60)),(240,230,.8,(110,60,50)),(430,260,.9,(60,70,60)),(300,210,.6,(80,70,90))):
        q.ellipse((x, y, x+18*s, y+18*s), fill=(214,180,150)); q.rectangle((x-4*s, y+18*s, x+22*s, y+86*s), fill=c)
        q.rectangle((x-2*s, y-8*s, x+20*s, y+2*s), fill=(34,34,40))
    q.rectangle((0, 350, 640, 384), fill=(240, 236, 224)); q.text((320, 354), 'THE HALL, DRAWN FROM THE OLD PLANS', font=font(22), fill=(70, 66, 58), anchor='ma')
    q.rectangle((640, 0, 870, 180), fill=(238, 240, 238)); q.rectangle((660, 20, 850, 160), fill=(30, 90, 78))
    q.text((755, 48), '14', font=font(76), fill=(246, 246, 242), anchor='ma')
    q.rectangle((640, 180, 1024, 333), fill=(54, 58, 64))
    q.text((832, 198), 'The station as it was', font=font(30), fill=(246, 246, 244), anchor='ma')
    q.text((832, 244), 'Drawn by us, from the plans', font=font(21, False), fill=(200, 206, 212), anchor='ma')
    q.rectangle((0, 384, 512, 512), fill=(70, 66, 72))
    a = np.asarray(pic, 'f4') / 255; a *= (.9 + .1 * noise(512, 1024, [(90, 1), (12, .4)], 43))[..., None]
    wood = np.zeros((256, 512, 3), 'f4'); wood[:, 256:] = (.30, .22, .16)
    wood *= (.72 + .28 * np.sin(np.arange(512)[None, :] * .7 + noise(256, 512, [(40, 1)], 4) * 6) ** 2)[..., None]
    g = np.zeros((256, 256, 4), 'f4'); g[..., :3] = (.80, .86, .88); y, x = np.mgrid[:256, :256]
    g[..., 3] = .05 + .30 * np.exp(-(((x - y * .5 - 40) / 24) ** 2)) + .12 * noise(256, 256, [(30, 1)], 8)
    return {'flat_display_case': a, 'wood_display_case': wood, 'decal_display_case': g,
            'steel_display_case': np.full((128,128,3), (.66,.58,.34), 'f4')}
