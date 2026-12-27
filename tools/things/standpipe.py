# A red standpipe with a brass cap on a chain, and the pipe going up where the ceiling swallows it.
def build(m):
    R = (0, 0, .5, 1); B = (.5, 0, 1, .5)
    # the riser hugs the wall, elbows out at waist height, and vanishes into the ceiling
    tube(m, (0, -.10, 0), 'h', .062, 2.86, 'flat_standpipe', 16, rr=R)
    tube(m, (0, -.10, 2.80), 'h', .085, .10, 'flat_standpipe', 16, rr=R)       # ceiling collar
    m.box(-.11, .11, -.20, 0, 0, .035, 'flat_standpipe', r=R)                  # floor flange
    tube(m, (0, -.10, .03), 'h', .088, .055, 'flat_standpipe', 16, rr=R)
    for h in (.55, 1.85, 2.55):       # couplings and a strap to the wall
        tube(m, (0, -.10, h), 'h', .072, .075, 'flat_standpipe', 16, rr=R)
        m.box(-.025, .025, -.10, 0, h + .10, h + .15, 'steel', scale=.15)
    # the siamese: two inlets angled out, brass caps, one cap off and hanging on its chain
    m.box(-.13, .13, -.24, -.06, .92, 1.18, 'flat_standpipe', r=R)
    for s in (-1, 1):
        a, b = (s * .055, -.16, 1.05), (s * .14, -.30, 1.10)
        rod(m, a, b, .052, 'flat_standpipe', 14, rr=R)
        rod(m, b, (s * .165, -.345, 1.115), .058, 'steel_standpipe', 14, rr=B)
    tube(m, (-.175, -.355, 1.115), 'd', .046, -.012, 'car_dark', 14, cap=('car_dark', (0, 0, 1, 1)))  # the open mouth
    for i in range(8):       # lugs round the cap that stayed on
        a = i * math.pi / 4; m.box(.165 + math.cos(a) * .058 - .008, .165 + math.cos(a) * .058 + .008, -.365, -.335, 1.115 + math.sin(a) * .058 - .008, 1.115 + math.sin(a) * .058 + .008, 'steel_standpipe', r=B)
    ball(m, (.165, -.365, 1.115), (.052, .018, .052), 'steel_standpipe', B, 14, 7)
    # the loose cap on its chain, links and all
    pts = [(-.13, -.30, 1.06), (-.20, -.30, .94), (-.19, -.27, .82), (-.14, -.25, .76)]
    for a, b in zip(pts, pts[1:]):
        for k in range(5):
            t = k / 5; c = tuple(a[j] + (b[j] - a[j]) * t for j in range(3)); ball(m, c, (.009, .005, .013), 'steel', (0, 0, 1, 1), 6, 4)
    tube(m, (-.14, -.25, .68), 'h', .058, .045, 'steel_standpipe', 14, rr=B)
    ball(m, (-.14, -.25, .725), (.058, .058, .014), 'steel_standpipe', B, 14, 6)
    # a valve wheel above, and the sign that says what it feeds
    rod(m, (0, -.10, 1.52), (0, -.24, 1.52), .020, 'flat_standpipe', 8, rr=R)
    for i in range(16):
        a, b = i * math.pi / 8, (i + 1) * math.pi / 8
        rod(m, (math.cos(a) * .13, -.26, 1.52 + math.sin(a) * .13), (math.cos(b) * .13, -.26, 1.52 + math.sin(b) * .13), .011, 'flat_standpipe', 5, rr=R)
    for i in range(4):
        a = i * math.pi / 2 + .4; rod(m, (0, -.26, 1.52), (math.cos(a) * .13, -.26, 1.52 + math.sin(a) * .13), .008, 'flat_standpipe', 5, rr=R)
    tube(m, (0, -.24, 1.52), 'd', .030, -.045, 'steel_standpipe', 10, rr=B)
    m.box(.14, .48, -.035, -.01, 1.86, 2.10, 'flat_standpipe', r=R)
    m.front(-.038, .14, .48, 1.86, 2.10, 'flat_standpipe', (.5, .5, 1, .75), -1)
    # a little drain and a rusty puddle stain at the foot
    rod(m, (.06, -.10, .22), (.13, -.16, .16), .014, 'steel_standpipe', 7, rr=B)
    tube(m, (.13, -.16, .13), 'h', .020, .05, 'steel_standpipe', 8, rr=B)
def stain(m): m.top(.006, -.34, .34, -.42, .10, 'decal_standpipe', (0, 0, 1, 1)); return []
PIECES = {'standpipe_stain': stain}
def paint():
    rng = np.random.default_rng(5); pic = Image.new('RGB', (512, 512), (146, 30, 24)); q = ImageDraw.Draw(pic)
    q.rectangle((256, 0, 512, 256), fill=(154, 118, 62))
    for i in range(500):
        x, y = rng.random() * 256, rng.random() * 512; s = rng.random() * 5 + 1
        q.rectangle((x, y, x + s * 2, y + s), fill=(104, 96, 88) if rng.random() < .5 else (96, 30, 20))
        x, y = 256 + rng.random() * 256, rng.random() * 256; q.ellipse((x, y, x + rng.random() * 22 + 3, y + rng.random() * 8 + 2), fill=(120, 90, 44) if rng.random() < .6 else (196, 162, 96))
    for i in range(70): x = rng.random() * 256; q.line((x, rng.random() * 200, x + rng.normal(0, 4), 300 + rng.random() * 212), fill=(110, 52, 30), width=3)
    q.rectangle((256, 256, 512, 384), fill=(238, 236, 230)); q.rectangle((256, 256, 512, 292), fill=(170, 32, 26))
    q.text((384, 262), 'STANDPIPE', font=font(30), fill=(246, 244, 240), anchor='ma')
    q.text((384, 302), 'MEZZANINE AND', font=font(24), fill=(30, 30, 34), anchor='ma')
    q.text((384, 332), 'PLATFORMS BELOW', font=font(24), fill=(30, 30, 34), anchor='ma')
    a = np.asarray(pic, 'f4') / 255; a *= (.82 + .18 * noise(512, 512, [(80, 1), (10, .5)], 7))[..., None]
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; r = np.hypot(x, y) + .35 * (noise(256, 256, [(60, 1)], 3) - .5)
    st = np.zeros((256, 256, 4), 'f4'); st[..., :3] = (.34, .18, .09); st[..., 3] = np.clip((.82 - r) * 1.6, 0, .62)
    return {'flat_standpipe': a, 'steel_standpipe': a, 'decal_standpipe': st}
