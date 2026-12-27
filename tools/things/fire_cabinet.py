# A red wall cabinet with the extinguisher behind scratched glass, the way the mezzanine walls carry them.
FLOOR = False
def build(m):
    R = (0, 0, .5, .5)          # worn red paint
    L = (.5, 0, .75, .5)        # the extinguisher label
    H = (0, .5, 1, .625)        # FIRE across the header
    I = (.75, 0, 1, .5)         # the dark inside
    # shell: back, cheeks, floor and roof, all of folded sheet steel
    m.box(-.20, .20, -.018, 0, .86, 1.68, 'flat_fire_cabinet', r=I)
    for s in (-1, 1): m.box(s * .20 - .012, s * .20 + .012, -.19, 0, .86, 1.68, 'flat_fire_cabinet', r=R)
    m.box(-.212, .212, -.19, 0, .845, .885, 'flat_fire_cabinet', r=R)
    m.box(-.212, .212, -.19, 0, 1.665, 1.70, 'flat_fire_cabinet', r=R)
    m.front(-.020, -.19, .19, .89, 1.54, 'flat_fire_cabinet', I, -1)
    m.box(-.20, .20, -.20, -.185, 1.545, 1.68, 'flat_fire_cabinet', r=R)
    m.front(-.203, -.20, .20, 1.545, 1.68, 'flat_fire_cabinet', H, -1)
    # the door: a frame standing a little proud, hinges on the left, a pull and a wire seal on the right
    for s in (-1, 1): m.box(s * .185 - .016, s * .185 + .016, -.212, -.192, .89, 1.545, 'flat_fire_cabinet', r=R)
    for h in (.89, 1.513): m.box(-.201, .201, -.212, -.192, h, h + .032, 'flat_fire_cabinet', r=R)
    for h in (1.00, 1.38): tube(m, (-.208, -.20, h), 'h', .009, .075, 'brushed', 8)
    m.box(.145, .175, -.238, -.212, 1.16, 1.20, 'brushed', scale=.15)
    tube(m, (.160, -.240, 1.09), 'h', .007, .14, 'brushed', 8)
    rod(m, (.160, -.225, 1.10), (.185, -.215, 1.02), .0018, 'steel', 4)
    ball(m, (.188, -.215, 1.01), (.012, .006, .016), 'flat_fire_cabinet', H, 8, 5)
    m.front(-.200, -.169, .169, .922, 1.513, 'decal_fire_cabinet', (0, 0, 1, 1), -1)
    # the extinguisher itself, standing on the cabinet floor
    x, d, r = -.015, -.098, .083
    tube(m, (x, d, .895), 'h', r * .96, .025, 'car_dark', 20)
    tube(m, (x, d, .905), 'h', r, .40, 'flat_fire_cabinet', 20, rr=R)
    tube(m, (x, d, 1.305), 'h', r, .085, 'flat_fire_cabinet', 20, rr=R, r2=.026)
    tube(m, (x, d, 1.39), 'h', .024, .035, 'brushed', 10)
    m.box(x - .035, x + .035, d - .018, d + .018, 1.42, 1.455, 'brushed', scale=.15)
    for a, b in (((x - .01, d, 1.45), (x - .105, d - .01, 1.475)), ((x - .01, d, 1.435), (x - .10, d - .01, 1.425))):
        rod(m, a, b, .007, 'flat_fire_cabinet', 6, rr=R)
    tube(m, (x + .025, d - .02, 1.43), 'd', .020, -.012, 'brushed', 12, cap=('flat_fire_cabinet', (.78, .52, .86, .60)))
    rod(m, (x + .02, d, 1.44), (x + .095, d - .025, 1.42), .009, 'prop_rubber', 7)
    rod(m, (x + .095, d - .025, 1.42), (x + .115, d - .045, 1.25), .009, 'prop_rubber', 7)
    rod(m, (x + .115, d - .045, 1.25), (x + .105, d - .05, 1.08), .009, 'prop_rubber', 7)
    tube(m, (x + .105, d - .05, 1.09), 'h', .016, -.09, 'car_dark', 10, r2=.026)
    for i in range(6):        # the label bent round the tank
        a0, a1 = -0.95 + i * .317, -0.95 + (i + 1) * .317
        p = lambda a, h: (x + math.sin(a) * (r + .002), d - math.cos(a) * (r + .002), h)
        m.poly([p(a0, .985), p(a1, .985), p(a1, 1.275), p(a0, 1.275)], 'flat_fire_cabinet',
               [(L[0] + (L[2] - L[0]) * i / 6, L[3]), (L[0] + (L[2] - L[0]) * (i + 1) / 6, L[3]),
                (L[0] + (L[2] - L[0]) * (i + 1) / 6, L[1]), (L[0] + (L[2] - L[0]) * i / 6, L[1])])
    # conduit nowhere, just four screws and a scuffed plaque above so it can be found in a hurry
    m.box(-.24, .24, -.025, 0, 1.78, 1.94, 'flat_fire_cabinet', r=R)
    m.front(-.028, -.24, .24, 1.78, 1.94, 'flat_fire_cabinet', (0, .625, 1, .75), -1)
def paint():
    rng = np.random.default_rng(7); pic = Image.new('RGB', (512, 512), (158, 24, 18)); q = ImageDraw.Draw(pic)
    q.rectangle((384, 0, 512, 256), fill=(52, 50, 48))                       # inside, never cleaned
    for i in range(90): q.line((388 + rng.random() * 120, rng.random() * 60, 388 + rng.random() * 120, 120 + rng.random() * 136), fill=(38, 36, 34), width=2)
    q.rectangle((256, 0, 384, 256), fill=(232, 228, 218))                    # label
    q.rectangle((256, 0, 384, 52), fill=(178, 26, 20)); q.rectangle((256, 198, 384, 256), fill=(28, 28, 30))
    q.text((320, 12), 'FIRE', font=font(34), fill=(245, 242, 235), anchor='ma')
    q.text((320, 58), 'EXTINGUISHER', font=font(15), fill=(30, 30, 32), anchor='ma')
    q.text((320, 82), 'ABC', font=font(40), fill=(178, 26, 20), anchor='ma')
    for y in (132, 148, 164, 180): q.rectangle((272, y, 272 + rng.integers(62, 100), y + 5), fill=(96, 94, 90))
    q.text((320, 206), 'PULL PIN\nAIM LOW', font=font(16), fill=(240, 238, 232), anchor='ma', align='center')
    q.rectangle((0, 256, 512, 320), fill=(166, 25, 19))
    q.text((256, 264), 'FIRE', font=font(48), fill=(246, 243, 238), anchor='ma')
    q.rectangle((0, 320, 512, 384), fill=(166, 25, 19)); q.rectangle((6, 326, 506, 378), outline=(246, 243, 238), width=4)
    q.text((256, 334), 'FIRE EXTINGUISHER', font=font(34), fill=(246, 243, 238), anchor='ma')
    q.ellipse((400, 268, 440, 308), fill=(235, 232, 224), outline=(40, 40, 40), width=3)
    q.pieslice((404, 272, 436, 304), 200, 320, fill=(40, 130, 70)); q.line((420, 288, 412, 276), fill=(20, 20, 20), width=3)
    for i in range(700):        # chipped paint and the grey steel under it, mostly low down
        x, y = rng.random() * 256, rng.random() ** .6 * 256; s = rng.random() * 4 + 1
        q.rectangle((x, y, x + s * 2, y + s), fill=(118, 112, 104) if rng.random() < .6 else (92, 18, 14))
    a = np.asarray(pic, 'f4') / 255; a *= (.80 + .20 * noise(512, 512, [(90, 1), (13, .55), (3, .25)], 11))[..., None]
    a[380:] *= .7
    g = np.zeros((256, 256, 4), 'f4'); g[..., :3] = (.72, .80, .84)
    y, x = np.mgrid[:256, :256]; g[..., 3] = .07 + .30 * np.exp(-(((x - y * .55 - 30) / 26) ** 2)) + .16 * np.exp(-(((x - y * .55 - 150) / 12) ** 2))
    g[..., 3] += .10 * noise(256, 256, [(40, 1), (6, .5)], 5)
    glass = Image.fromarray((np.clip(g, 0, 1) * 255).astype('u1')); s = ImageDraw.Draw(glass)
    for i in range(46): x, y = rng.random() * 256, rng.random() * 256; s.line((x, y, x + rng.normal(0, 26), y + rng.normal(0, 7)), fill=(210, 225, 230, 90), width=1)
    return {'flat_fire_cabinet': a, 'decal_fire_cabinet': glass}
