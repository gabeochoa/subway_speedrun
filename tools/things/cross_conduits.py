# Runs of conduit that leave the lengthwise bundles and cross the south
# mezzanine ceiling, tray, straps, junction boxes and all. The real ceiling
# there is crowded in both directions, not clean between the beams.
import math
FLOOR = False
def _run(seed, boxes, tray_side):
    def build(m):
        L = 7.0
        pipes = [(-.42, .10, .020), (-.36, .10, .030), (-.28, .11, .018), (-.20, .09, .038),
                 (-.11, .10, .022), (-.04, .12, .028), (.03, .10, .018), (.10, .11, .032), (.18, .09, .020)]
        for d, h, r in pipes:
            rod(m, (-L, d, h), (L, d, h), r, 'steel', n=8)
            for x in (-3.9, -1.1, 1.9, 4.6):                       # couplers
                rod(m, (x + d * 2 - .035, d, h), (x + d * 2 + .035, d, h), r + .008, 'steel', n=8)
        rod(m, (-L, .34, .07), (L, .34, .07), .055, 'steel', n=10)   # the fat one
        for x in (-4.2, -1.5, 1.2, 3.9): rod(m, (x - .05, .34, .07), (x + .05, .34, .07), .070, 'steel', n=10)
        for k, (d, h) in enumerate(((-.16, .015), (.06, .01), (.24, .02))):   # black cable, never quite straight
            pts = [(-L + i * 1.1, d + .035 * math.sin(i * 1.7 + seed + k * 2), h + .018 * abs(math.sin(i * 1.3 + k))) for i in range(11)]
            for a, b in zip(pts, pts[1:]): rod(m, a, b, .011, 'dark', n=5)
            rod(m, pts[3 + k], (pts[3 + k][0] + .28, pts[3 + k][1], pts[3 + k][2]), .019, 'ochre', n=6)
        y = tray_side * .52                                          # cable tray, ribbed underneath
        m.box(-L, L, y - .17, y + .17, .015, .10, 'housing')
        for k in (-2, -1, 0, 1, 2): m.box(-L, L, y + k * .07 - .005, y + k * .07 + .005, .008, .018, 'dark')
        for x in (-4.4, -1.4, 1.6, 4.5): m.box(x - .08, x + .08, y - .19, y + .19, .005, .12, 'housing')
        for x in (-5.0, -3.2, -1.4, .4, 2.2, 4.0, 5.2):            # trapeze straps and hangers
            m.box(x - .022, x + .022, -.52, .62, -.015, .012, 'steel')
            for d in (-.46, .56): rod(m, (x, d, 0), (x, d, .42), .008, 'steel', n=5)
        for x, d, w, t, h in boxes:                                  # junction boxes, lids and screws implied by shadow
            m.box(x - w / 2, x + w / 2, d - t / 2, d + t / 2, -.10, .02, 'housing')
            m.box(x - w / 2 - .012, x + w / 2 + .012, d - t / 2 - .012, d + t / 2 + .012, -.125, -.10, 'steel')
            rod(m, (x, d, .02), (x + .3, d * .4, .10), .014, 'dark', n=5)
            rod(m, (x - w / 3, d, .02), (x - w / 3, d, .30), .007, 'steel', n=5)
        return []
    return build
PIECES = {'cross_conduits_a': _run(3, [(-2.8, -.05, .42, .30, .1), (2.4, .16, .30, .24, .1)], 1),
          'cross_conduits_b': _run(11, [(.6, -.12, .52, .34, .1), (-4.0, .20, .28, .22, .1), (4.2, -.02, .34, .26, .1)], -1)}
