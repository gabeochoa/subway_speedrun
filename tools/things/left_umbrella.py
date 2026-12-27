# A closed umbrella leaning where somebody left it, still a little wet.
import math
def build(m):
    n = 24
    # the canopy, folded into pleats and tapering to the ferrule. It leans as it rises.
    profile = [(.02, .012), (.10, .030), (.30, .047), (.58, .042), (.80, .026), (.90, .012)]
    secs = []
    for h, r in profile:
        d = .30 * h / .92
        secs.append([(r * (1 + .28 * math.cos(8 * a)) * math.cos(a), d + r * (1 + .28 * math.cos(8 * a)) * math.sin(a), h) for a in [2 * math.pi * i / n for i in range(n)]])
    for j in range(len(profile) - 1):
        for i in range(n):
            k = (i + 1) % n
            m.poly([secs[j][i], secs[j][k], secs[j + 1][k], secs[j + 1][i]], 'soft_left_umbrella', [(i / n, 1 - profile[j][0]), ((i + 1) / n, 1 - profile[j][0]), ((i + 1) / n, 1 - profile[j + 1][0]), (i / n, 1 - profile[j + 1][0])])
    rod(m, (0, .295, .90), (0, .335, 1.02), .006, 'steel', 7)  # ferrule
    # shaft and a curved handle at the bottom end, resting on the floor
    pts = [(0, .015, .10), (0, -.01, .02), (0, -.055, .005), (0, -.105, .03), (0, -.12, .085), (0, -.095, .13)]
    for p, q in zip(pts, pts[1:]): rod(m, p, q, .011, 'wood', 8)
    # the strap that keeps it closed, and a small puddle under the tip
    tube(m, (0, .16, .50), 'h', .052, .035, 'soft_left_umbrella', 14, rr=(0, .8, 1, .86))
    m.top(.004, -.18, .18, -.16, .20, 'wet_left_umbrella', (0, 0, 1, 1))
def paint():
    a = np.zeros((256, 512, 3), 'f4'); a[:] = np.array((.07, .09, .16))
    y, x = np.mgrid[0:256, 0:512].astype('f4')
    a *= (.72 + .45 * np.abs(np.sin(x / 512 * 25.1)) + .18 * noise(256, 512, [(60, 1), (8, .5)], 3))[..., None]
    a[205:222] = np.array((.35, .30, .22))
    r, alpha = None, None
    yy, xx = np.mgrid[-1:1:128j, -1:1:128j]; rr = np.hypot(xx, yy) + .35 * (noise(128, 128, [(40, 1), (10, .5)], 9) - .5)
    wet = np.zeros((128, 128, 4), 'f4'); wet[..., :3] = .04; wet[..., 3] = np.clip((.72 - rr) / .18, 0, 1) * .62
    return {'soft_left_umbrella': a, 'wet_left_umbrella': wet}
