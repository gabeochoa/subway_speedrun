# Red sprinkler pipe, white painted lines and conduit crowding the ceilings
# of the lower halls and passages. The real ceilings are never clean between
# the beams.
import math
FLOOR = False
def _run(seed, boxes):
    def build(m):
        L = 5.5
        rod(m, (-L, -.30, .06), (L, -.30, .06), .045, 'red_steel', n=10)
        for x in (-4.6, -1.5, 1.6, 4.7):
            rod(m, (x - .05, -.30, .06), (x + .05, -.30, .06), .062, 'red_steel', n=10)
            rod(m, (x + 1.4, -.30, .06), (x + 1.4, -.30, -.10), .012, 'red_steel', n=6)
            m.box(x+1.365, x+1.435, -.335, -.265, -.13, -.10, 'steel')
        for d, h, r, mat in ((-.12, .12, .032, 'cream'), (-.03, .14, .022, 'cream'), (.05, .11, .028, 'steel'),
                             (.13, .13, .018, 'steel'), (.20, .10, .036, 'steel'), (.28, .12, .020, 'dark')):
            rod(m, (-L, d, h), (L, d, h), r, mat, n=8)
            for x in (-3.4, .2, 3.8): rod(m, (x + d*2 - .035, d, h), (x + d*2 + .035, d, h), r + .008, mat, n=8)
        for k, d in enumerate((-.06, .16, .38)):
            pts = [(-L + i*1.1, d + .04*math.sin(i*1.6+seed+k*2), -.01 + .025*abs(math.sin(i*1.2+k))) for i in range(11)]
            for a, b in zip(pts, pts[1:]): rod(m, a, b, .011, 'dark', n=5)
        y = .52
        m.box(-L, L, y-.16, y+.16, .02, .10, 'housing')
        for k in (-2,-1,0,1,2): m.box(-L, L, y+k*.07-.005, y+k*.07+.005, .012, .022, 'dark')
        for x in (-4.8, -2.4, 0, 2.4, 4.8):
            m.box(x-.022, x+.022, -.42, .68, -.02, .01, 'steel')
            for d in (-.36, .62): rod(m, (x, d, 0), (x, d, .40), .008, 'steel', n=5)
        for x, d, w, t in boxes:
            m.box(x-w/2, x+w/2, d-t/2, d+t/2, -.12, .02, 'housing')
            m.box(x-w/2-.012, x+w/2+.012, d-t/2-.012, d+t/2+.012, -.145, -.12, 'steel')
            rod(m, (x, d, .02), (x+.3, .05, .11), .014, 'dark', n=5)
        # a speaker, its cable never quite taut
        m.box(3.05, 3.45, -.08, .08, -.22, -.02, 'dark'); rod(m, (3.25, 0, -.02), (3.5, .12, .10), .008, 'dark', n=5)
        return []
    return build
PIECES = {'ts_pipes_a': _run(3, [(-2.6, .05, .42, .30), (1.8, .2, .30, .24)]),
          'ts_pipes_b': _run(11, [(.4, .0, .52, .34), (-4.0, .22, .28, .22)])}
