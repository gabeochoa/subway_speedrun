# A bus shelter: glass, a bench you can't lie on, an ad panel, the route pole, and a light under the roof.
def build(m):
    G = 'glow_bus_shelter'
    m.top(.010, -2.4, 2.4, -1.0, 1.0, 'decal_shelter_shade', (0, 0, 1, 1))
    for x in (-2.1, 0, 2.1): tube(m, (x, .55, 0), 'h', .045, 2.55, 'dark', 12)
    for s in (-1, 1): tube(m, (s * 2.1, -.55, 0), 'h', .045, 2.55, 'dark', 12)
    # glass at the back and the ends, etched and scratched
    m.box(-2.1, 2.1, .52, .58, .22, 2.42, 'decal_shelter_glass', faces={'d-': (0, 0, 1, 1), 'd+': (0, 0, 1, 1)})
    for s in (-1, 1): m.box(s * 2.1 - .03, s * 2.1 + .03, -.55, .55, .22, 2.42, 'decal_shelter_glass', faces={'x+': (0, 0, .4, 1), 'x-': (0, 0, .4, 1)})
    for d in (.22, 2.42): m.box(-2.15, 2.15, .50, .60, d - .035, d + .035, 'dark', scale=.3)
    slab(m, (-2.35, -.85, 2.62), (4.7, 0, 0), (0, 1.65, .14), (0, 0, .06), 'dark', (0, 0, 1, 1))   # the roof
    m.box(-2.35, 2.35, -.90, -.84, 2.42, 2.66, G, faces={'d-': (0, .78, 1, 1), 'h+': (0, .9, .2, 1)})
    m.box(-1.9, 1.9, -.05, .05, 2.56, 2.62, G, faces={'h-': (.8, 0, 1, .3), 'd-': (.8, 0, 1, .3)})   # the light
    # the bench, with armrests every so often
    for d in (.12, .30, .48): m.box(-1.95, 1.25, d, d + .12, .50, .56, 'steel', scale=.5)
    for x in (-1.8, -.7, .4, 1.1):
        m.box(x - .05, x + .05, .14, .52, 0, .50, 'dark', scale=.3)
        rod(m, (x, .52, .56), (x, .52, .84), .018, 'dark', 8); rod(m, (x, .52, .84), (x, .10, .84), .018, 'dark', 8)
    # the ad panel at the end, lit
    m.box(1.45, 2.15, -.62, -.50, .18, 2.35, 'dark', scale=.3)
    m.front(-.64, 1.50, 2.10, .28, 2.25, G, (0, 0, .42, .78), -1)
    m.front(-.48, 1.50, 2.10, .28, 2.25, G, (.42, 0, .78, .78), 1)
    # the pole with the routes on it, and a trash can
    tube(m, (-2.75, -.45, 0), 'h', .042, 3.2, 'grass', 12)
    m.box(-2.98, -2.52, -.48, -.42, 2.35, 3.05, G, faces={'d-': (.78, .3, 1, .78), 'd+': (.78, .3, 1, .78)})
    tube(m, (2.75, -.35, 0), 'h', .29, .82, 'dark', 18, r2=.31); tube(m, (2.75, -.35, .82), 'h', .31, .08, 'dark', 18, r2=.24)

def paint():
    rng = np.random.default_rng(10)
    g = Image.new('RGB', (1024, 512), (240, 240, 244)); d = ImageDraw.Draw(g)
    d.rectangle((0, 0, 430, 400), fill=(24, 60, 120))
    d.text((36, 44), 'RIDE', font=font(104), fill=(248, 248, 250)); d.text((36, 164), 'THE BUS', font=font(76), fill=(248, 200, 70))
    d.text((36, 282), 'IT IS WARM IN THERE', font=font(30), fill=(220, 232, 250))
    d.rectangle((430, 0, 800, 400), fill=(245, 190, 60))
    d.text((466, 54), 'HOT', font=font(100), fill=(150, 40, 34)); d.text((466, 176), 'SOUP', font=font(100), fill=(150, 40, 34)); d.text((466, 310), 'TWO BLOCKS', font=font(36), fill=(90, 60, 40))
    d.rectangle((800, 154, 1024, 400), fill=(248, 248, 250))
    d.ellipse((824, 176, 904, 256), fill=(24, 60, 120)); d.text((842, 202), 'M14', font=font(30), fill=(255, 255, 255))
    d.text((824, 278), 'CROSSTOWN', font=font(28), fill=(30, 34, 44)); d.text((824, 322), 'E 14 ST', font=font(34), fill=(30, 34, 44))
    d.rectangle((820, 0, 1024, 154), fill=(255, 244, 214))
    d.rectangle((0, 400, 1024, 512), fill=(26, 30, 36)); d.text((360, 428), 'E 14 St  -  Union Sq', font=font(52), fill=(248, 248, 250))
    glass = np.zeros((256, 1024, 4), 'f4'); glass[..., :3] = np.array((.62, .74, .82))
    glass[..., 3] = .13 + .22 * noise(256, 1024, [(60, 1), (12, .6)], 4)
    pic = Image.fromarray((np.clip(glass, 0, 1) * 255).astype('u1'), 'RGBA'); e = ImageDraw.Draw(pic)
    for i in range(240):   # scratches and etching
        x, y = rng.random() * 1024, rng.random() * 256; e.line((x, y, x + (rng.random() - .5) * 90, y + (rng.random() - .5) * 40), fill=(225, 238, 248, 190), width=2)
    for x in (140, 560, 860): e.text((x, 70), 'KZ', font=font(54), fill=(220, 235, 245, 200))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'glow_bus_shelter': g, 'decal_shelter_glass': pic, 'decal_shelter_shade': sh}
