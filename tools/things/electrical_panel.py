# A gray steel panel, door open a crack on real hinges: deadfront, two columns of breakers with labels,
# two of them off, conduit bent into the top, warning label and a padlock on the hasp.
import math
FLOOR = False
def build(m):
    m.box(-.36, .36, -.035, 0, .78, 1.90, 'flat_electrical_panel')  # back can
    for x0, x1, h0, h1 in ((-.36, -.325, .78, 1.90), (.325, .36, .78, 1.90), (-.36, .36, 1.865, 1.90), (-.36, .36, .78, .815)):
        m.box(x0, x1, -.17, 0, h0, h1, 'flat_electrical_panel')
    m.box(-.325, .325, -.150, -.138, .815, 1.865, 'flat_electrical_panel')  # deadfront
    m.box(-.14, .14, -.172, -.150, 1.68, 1.82, 'car_dark', scale=.2)  # main breaker
    m.box(-.018, .018, -.190, -.168, 1.73, 1.79, 'cream', scale=.1)
    for r in range(12):
        h = 1.58 - r * .058
        for c, x in enumerate((-.205, .025)):
            off = (r, c) in ((3, 1), (8, 0))
            m.box(x, x + .18, -.168, -.150, h - .024, h + .024, 'car_dark', scale=.15)
            m.box(x + .055, x + .095, -.186, -.164, h + (-.018 if off else .002), h + (-.002 if off else .018), 'flat_ep_switch', scale=.1)
            m.front(-.170, x + .105, x + .175, h - .016, h + .016, 'flat_ep_labels', ((r + c * 12) % 6 / 6, 0, ((r + c * 12) % 6 + 1) / 6, 1), -1)
    for x in (-.30, .30):
        for h in (.86, 1.34, 1.82): rod(m, (x, -.160, h), (x, -.172, h), .009, 'steel', n=8)  # deadfront screws
    def conduit(x, r, bend):
        pts = [(x, -.085, 1.90 + i * .07) for i in range(5)]
        pts += [(x + bend * .22 * math.sin(a), -.085 + .085 * (1 - math.cos(a)) * .7, 2.18 + .22 * (1 - math.cos(a))) for a in (0, .4, .8, 1.2, 1.57)]
        # simpler reading: up, then a quarter bend toward the wall
        pts = [(x, -.085, 1.88), (x, -.085, 2.22)] + [(x, -.085 + .20 * math.sin(a), 2.22 + .20 * (1 - math.cos(a))) for a in (.3, .6, .9, 1.2, 1.57)] + [(x, .16, 2.42)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, r, 'steel', n=10)
        tube(m, (x, -.085, 1.90), 'h', r + .014, .05, 'brushed', 6)  # locknut
        tube(m, (x, -.085, 2.10), 'h', r + .006, .025, 'brushed', 10)  # coupling
    conduit(-.24, .028, -1); conduit(-.08, .019, 0); conduit(.10, .023, 1); conduit(.25, .015, 1)
    for x in (-.16, .14):
        tube(m, (x, -.085, .12), 'h', .018, .66, 'steel', 9); tube(m, (x, -.085, .73), 'h', .030, .05, 'brushed', 6)
    yaw = .46; c, s = math.cos(yaw), math.sin(yaw)
    slab(m, V3((-.36, -.175, .80)), (.72 * c, -.72 * s, 0), (0, 0, 1.08), (.022 * s, .022 * c, 0), 'flat_electrical_panel')
    # folded door edge
    ex, ed = -.36 + .72 * c, -.175 - .72 * s
    slab(m, V3((ex, ed, .80)), (-.035 * s, -.035 * c, 0), (0, 0, 1.08), (.006 * c, -.006 * s, 0), 'flat_electrical_panel')
    for h in (.95, 1.34, 1.73):
        tube(m, (-.365, -.175, h), 'h', .014, .11, 'brushed', 10)
        m.box(-.36, -.325, -.185, -.165, h + .01, h + .10, 'brushed', scale=.1)
    def on_door(a, h, out=.008): return (-.36 + a * c - out * s, -.175 - a * s - out * c, h)
    slab(m, V3(on_door(.20, 1.36)), (.28 * c, -.28 * s, 0), (0, 0, .36), (.004 * s, .004 * c, 0), 'flat_ep_warning', r=(0, 0, 1, 1), faces={'f': (0, 0, 1, 1)})
    slab(m, V3(on_door(.07, 1.76)), (.20 * c, -.20 * s, 0), (0, 0, .09), (.004 * s, .004 * c, 0), 'flat_ep_labels', r=(0, 0, 1, 1), faces={'f': (0, 0, 1, 1)})
    x, d, _ = on_door(.64, 1.30, .02)
    rod(m, (x, d, 1.18), (x, d, 1.38), .011, 'brushed', n=8)  # handle
    m.box(x - .04, x + .04, d - .035, d, 1.02, 1.13, 'steel_electrical_panel', scale=.1)  # padlock
    for a, b in (((x - .026, d - .018, 1.13), (x - .026, d - .018, 1.20)), ((x - .026, d - .018, 1.20), (x + .026, d - .018, 1.20)), ((x + .026, d - .018, 1.20), (x + .026, d - .018, 1.13))): rod(m, a, b, .006, 'brushed', n=6)
    return []
def paint():
    r = np.random.default_rng(79); pic = Image.new('RGB', (512, 512), (126, 132, 136)); q = ImageDraw.Draw(pic, 'RGBA')
    for i in range(900):
        x, y = r.random() * 512, r.random() * 512; q.line((x, y, x + r.normal(0, 12), y + r.normal(0, 30)), fill=(104, 110, 114, 70) if r.random() < .6 else (156, 160, 164, 60), width=2)
    for i in range(60):
        x, y = r.random() * 512, 380 + r.random() * 132; q.ellipse((x, y, x + r.random() * 50, y + 8), fill=(72, 68, 62, 55))
    L = Image.new('RGB', (768, 64), (232, 230, 220)); q = ImageDraw.Draw(L)
    for i, t in enumerate(('LIGHTS', 'FANS', 'SIGNS', 'PUMPS', 'GATES', 'SPARE')):
        q.rectangle((i * 128, 0, i * 128 + 3, 64), fill=(90, 90, 90)); q.text((i * 128 + 64, 32), t, font=font(25), fill=(35, 38, 44), anchor='mm')
    W = Image.new('RGB', (256, 340), (246, 198, 32)); q = ImageDraw.Draw(W)
    q.rectangle((0, 0, 256, 62), fill=(28, 28, 32)); q.text((128, 31), 'DANGER', font=font(38), fill=(246, 198, 32), anchor='mm')
    q.polygon([(128, 82), (196, 196), (60, 196)], fill=(28, 28, 32))
    q.polygon([(136, 104), (112, 158), (130, 158), (118, 188), (154, 140), (134, 140), (148, 104)], fill=(246, 198, 32))
    q.text((128, 232), '480 VOLTS', font=font(36), fill=(28, 28, 32), anchor='mm')
    q.text((128, 282), 'KEEP OUT', font=font(30), fill=(28, 28, 32), anchor='mm')
    brass = np.full((128, 128, 3), (.60, .48, .26), 'f4'); brass *= (.75 + .25 * noise(128, 128, [(24, 1)], 4))[..., None]
    return {'flat_electrical_panel': pic, 'flat_ep_labels': L, 'flat_ep_warning': W, 'flat_ep_switch': np.full((64, 64, 3), (.72, .16, .10), 'f4'), 'steel_electrical_panel': brass}
