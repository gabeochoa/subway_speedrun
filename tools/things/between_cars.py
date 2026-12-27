# What joins two cars: the coupler, safety chains, air hoses and the cable between them.
import math
def build(m):
    # coupler shanks and heads, low in the middle
    for s in (1, -1):
        m.box(-.09, .09, min(0, s * .30), max(0, s * .30), -.52, -.34, 'iron', scale=.5)
        m.box(-.17, .17, min(s * .02, s * .12), max(s * .02, s * .12), -.56, -.28, 'iron', scale=.4)
        m.box(-.30, .30, min(s * .24, s * .32), max(s * .24, s * .32), -.48, -.30, 'steel', scale=.5)
    tube(m, (0, 0, -.42), 'd', .055, .12, 'steel', 10)
    # safety chains, crossed and hanging in a curve
    for a, b in (((-.62, -.30, -.22), (.38, .30, -.30)), ((.62, -.30, -.22), (-.38, .30, -.30))):
        pts = []
        for i in range(13):
            t = i / 12
            pts.append(tuple(a[j] + (b[j] - a[j]) * t - (0.20 * 4 * t * (1 - t) if j == 2 else 0) for j in range(3)))
        for p, q in zip(pts, pts[1:]): rod(m, p, q, .018, 'iron', 6)
        for p in pts[::2]: ball(m, p, (.030, .018, .024), 'iron', (0, 0, 1, 1), 7, 5)
    # air hoses hanging either side, and the electrical cable over them
    for x, sag, r, mat in ((-.42, .42, .030, 'prop_rubber'), (.46, .36, .027, 'prop_rubber'), (.18, .18, .020, 'car_dark')):
        pts = []
        for i in range(15):
            t = i / 14; d = -.32 + .64 * t
            pts.append((x + .06 * math.sin(t * 6.28), d, -.08 - sag * 4 * t * (1 - t) + (0.22 if mat == 'car_dark' else 0)))
        for p, q in zip(pts, pts[1:]): rod(m, p, q, r, mat, 8)
        for s in (1, -1): tube(m, (x, s * .32, -.08 + (0.22 if mat == 'car_dark' else 0)), 'h', r * 1.5, .07, 'steel', 8)
    # the walkway plate between the end doors, and its chains at waist height
    m.box(-.42, .42, -.20, .20, -.035, -.005, 'car_dark', scale=.5)
    for x in (-.52, .52):
        pts = [(x, -.30 + .60 * i / 10, .98 - .13 * 4 * (i / 10) * (1 - i / 10)) for i in range(11)]
        for p, q in zip(pts, pts[1:]): rod(m, p, q, .012, 'iron', 6)
        for p in pts[::2]: ball(m, p, (.020, .012, .016), 'iron', (0, 0, 1, 1), 6, 4)
    return []
