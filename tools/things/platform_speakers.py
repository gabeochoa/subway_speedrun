# The black PA speaker, tilted down at the platform. You have never understood a word from one.
FLOOR = False
def build(m):
    # a wedge box, front tilted down
    slab(m, (-.19, -.16, 2.18), (.38, 0, 0), (0, .10, .42), (0, .24, -.02), 'car_dark', r=(0, 0, .5, .5))
    pts = [(-.165, -.165, 2.205), (.165, -.165, 2.205), (.165, -.065, 2.575), (-.165, -.065, 2.575)]
    m.poly(pts, 'flat_platform_speakers', corners_uv((0, 0, 1, 1)))
    for x in (-.12, .12):
        rod(m, (x, .02, 2.60), (x * .5, .02, 3.36), .013, 'iron', 7)
    m.box(-.10, .10, -.05, .09, 3.32, 3.38, 'iron', scale=.3)
    rod(m, (.14, .08, 2.55), (.20, .10, 3.36), .008, 'car_dark', 6)
    m.box(-.05, .05, -.18, -.16, 2.12, 2.18, 'iron', scale=.2)
def paint():
    h = w = 256; a = np.full((h, w, 3), .055, 'f4')
    pic = Image.fromarray((a*255).astype('u1')); d = ImageDraw.Draw(pic)
    for y in range(12, h-8, 11):
        for x in range(12 + (y//11 % 2)*6, w-8, 12): d.ellipse((x-3,y-3,x+3,y+3), fill=(8,8,9))
    d.ellipse((58,58,198,198), outline=(38,38,40), width=7)
    d.ellipse((96,96,160,160), outline=(30,30,32), width=5)
    d.rectangle((88,224,168,244), fill=(70,72,74))
    return {'flat_platform_speakers': pic}
