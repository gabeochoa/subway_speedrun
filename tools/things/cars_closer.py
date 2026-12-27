# A car wheel with depth, and somebody driving. The wheel is centred on its
# axle so the game can turn it; the driver sits where a sedan's driver sits.
import math
FLOOR = False
def wheel(m):
    tube(m, (-.105, 0, 0), 'x', .34, .21, 'prop_rubber', 28)
    for s in (-1, 1):
        ring_ = [(s * .108, .335 * math.cos(a), .335 * math.sin(a)) for a in [i * math.pi / 14 for i in range(29)]]
        m.capped(ring_, 'prop_rubber', (0, 0, 1, 1), up=s > 0)
        tube(m, (s * .055, 0, 0), 'x', .205, s * .035, 'dark', 24)          # the well of the rim
        tube(m, (s * .075, 0, 0), 'x', .165, s * .018, 'steel', 24)         # brake disc
        for k in range(5):                                                   # spokes, standing proud of it
            a = k * 2 * math.pi / 5 + .4
            rod(m, (s * .112, .035 * math.cos(a), .035 * math.sin(a)), (s * .112, .20 * math.cos(a), .20 * math.sin(a)), .032, 'brushed', 7)
        tube(m, (s * .09, 0, 0), 'x', .062, s * .035, 'brushed', 16)
        for k in range(24):                                                  # tread blocks
            a = k * math.pi / 12
            rod(m, (-.10, .342 * math.cos(a), .342 * math.sin(a)), (.10, .342 * math.cos(a + .06), .342 * math.sin(a + .06)), .012, 'dark', 5)
    return []
def driver(m):
    x = -.40
    ball(m, (x, .08, 1.24), (.105, .10, .13), 'soft_car_driver', (.5, 0, 1, .5), 12, 8)       # head, no face to read
    ball(m, (x, .03, 1.31), (.11, .105, .10), 'soft_car_driver', (0, .5, .5, 1), 12, 8)       # hair
    m.box(x - .20, x + .20, -.04, .22, .68, 1.16, 'soft_car_driver', r=(0, 0, .5, .5), scale=.4)
    for s in (-1, 1):
        rod(m, (x + s * .19, .14, 1.08), (x + s * .24, .42, .88), .055, 'soft_car_driver', 8, rr=(0, 0, .5, .5))
        rod(m, (x + s * .24, .42, .88), (-.38 + s * .17, .80, .98), .045, 'soft_car_driver', 8, rr=(0, 0, .5, .5))
        rod(m, (x + s * .12, .10, .66), (x + s * .15, .55, .60), .075, 'soft_car_driver', 8, rr=(.5, .5, 1, 1))
        rod(m, (x + s * .15, .55, .60), (x + s * .16, .82, .38), .055, 'soft_car_driver', 8, rr=(.5, .5, 1, 1))
    return []
PIECES = {'car_wheel': wheel, 'car_driver': driver}
def paint():
    im = Image.new('RGB', (128, 128), (44, 52, 66)); d = ImageDraw.Draw(im)
    d.rectangle((64, 0, 128, 64), fill=(150, 112, 92)); d.rectangle((0, 64, 64, 128), fill=(30, 27, 26)); d.rectangle((64, 64, 128, 128), fill=(34, 36, 42))
    glass = Image.new('RGBA', (128, 128), (18, 28, 38, 132))
    return {'soft_car_driver': im, 'decal_car_glass': glass}
