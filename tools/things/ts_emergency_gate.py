# A shut emergency gate in an old Times Square fare line: black welded mesh in a heavy frame,
# a push bar, and the two red signs on the paid side. The front looks toward -d, as a prop does.
import math

def build(m):
    # The frame it shuts in, then the leaf itself.
    for x in (-.715, .715):
        m.box(x - .038, x + .038, -.055, .055, 0, 2.34, 'iron', scale=.4)
        m.box(x - .085, x + .085, -.085, .085, 0, .028, 'iron', scale=.3)
    m.box(-.75, .75, -.052, .052, 2.25, 2.34, 'iron', scale=.4)
    m.box(-.68, .68, -.034, .034, .035, .10, 'iron', scale=.4)
    # Welded mesh first, at the spacing the walks show: close horizontal wires, wider verticals.
    # The strong uprights and rails go over it in the same plane.
    for i in range(55):
        z = .075 + i * .040
        if z < 2.23: m.box(-.665, .665, -.004, .004, z - .003, z + .003, 'iron', scale=.5, skip='x+x-')
    for i in range(13):
        x = -.66 + i * .11; m.box(x - .004, x + .004, -.005, .005, .06, 2.24, 'iron', scale=.5, skip='h+h-')
    for x in (-.66, -.33, 0, .33, .66): m.box(x - .015, x + .015, -.022, .022, .05, 2.26, 'iron', scale=.4)
    for z, tall in ((.84, .13), (1.47, .035), (2.20, .055)): m.box(-.68, .68, -.026, .026, z, z + tall, 'iron', scale=.4)
    # The shallow arch under the middle rail, hinges on one side and the latch on the other.
    pts = [(-.34 + .68 * i / 20, 0, 1.475 - .115 * math.sin(math.pi * i / 20)) for i in range(21)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .013, 'iron', n=6)
    for z in (.32, 1.12, 1.96): tube(m, (.69, 0, z), 'h', .024, .17, 'iron', 8)
    m.box(-.70, -.61, -.075, .045, .94, 1.10, 'car_dark', scale=.25)
    tube(m, (-.655, -.082, 1.02), 'd', .020, .035, 'steel', 10)
    # The push bar, standing off the mesh on the paid side.
    rod(m, (-.60, -.105, 1.00), (.60, -.105, 1.00), .021, 'brushed', n=10)
    for x in (-.60, .60):
        rod(m, (x, -.105, 1.00), (x, -.026, 1.00), .014, 'steel', n=8)
        m.box(x - .045, x + .045, -.040, -.020, .94, 1.06, 'car_dark', scale=.2)
    # Red plates over the mesh, with their own faces. Nothing is written on the street side.
    for lo, hi, r in ((1.95, 2.14, (0, 0, 1, .36)), (1.10, 1.38, (0, .42, 1, .96))):
        m.box(-.63, .63, -.038, -.018, lo, hi, 'red_steel', scale=.5)
        m.front(-.041, -.63, .63, lo, hi, 'flat_ts_emergency_exit', r, -1)

def paint():
    im = Image.new('RGB', (1024, 512), (196, 28, 32)); d = ImageDraw.Draw(im)
    # A little light at the top of each enamel plate and wear at its foot, then the words.
    for lo, hi in ((0, 184), (215, 492)):
        d.rectangle((0, lo, 1024, lo + 10), fill=(224, 66, 62)); d.rectangle((0, hi - 12, 1024, hi), fill=(148, 20, 26))
        for x in (24, 1000):
            for y in (lo + 24, hi - 24): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(92, 18, 22))
    d.text((512, 92), 'EMERGENCY EXIT', font=font(104), fill=(248, 246, 240), anchor='mm')
    d.text((512, 354), 'Unauthorized Use Prohibited', font=font(66), fill=(248, 246, 240), anchor='mm')
    a = np.asarray(im).astype('f4') / 255
    a *= (.90 + .10 * noise(512, 1024, [(90, 1), (9, .45)], 31))[..., None]
    return {'flat_ts_emergency_exit': a}
