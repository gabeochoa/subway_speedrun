# Stainless handrails on the walls of the sloping passages down to the L.
# The real ones run the length of the slope on little brackets, bright where
# hands have polished them.
FLOOR = False
def _rail(drop):
    def build(m):
        L = 1.6
        def h(x): return .92 - drop * (x + L) / (2 * L)
        pts = [(-L, -.075, h(-L) - .06), (-L + .12, -.11, h(-L + .12)), (L - .12, -.11, h(L - .12)), (L, -.075, h(L) - .06)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .021, 'brushed', n=10)
        for x in (-1.25, -.42, .42, 1.25):
            rod(m, (x, 0, h(x) - .10), (x, -.105, h(x) - .015), .009, 'steel', n=6)
            m.box(x - .035, x + .035, -.012, 0, h(x) - .17, h(x) - .035, 'steel')
        return []
    return build
PIECES = {'passage_rail_down': _rail(.13), 'passage_rail_up': _rail(-.13)}
