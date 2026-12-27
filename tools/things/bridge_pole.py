# The thin round navy pole on the north crossing, square capital plate and
# all. It stands by itself in front of the cut fence, much slimmer than the
# columns either side of it.
def build(m):
    tube(m, (0, 0, 0), 'h', .16, .035, 'iron', n=16)
    tube(m, (0, 0, .03), 'h', .095, .12, 'navy', n=16)
    tube(m, (0, 0, .12), 'h', .062, 2.66, 'navy', n=16)
    tube(m, (0, 0, 2.70), 'h', .085, .07, 'navy', n=16)
    m.box(-.19, .19, -.19, .19, 2.80, 2.90, 'navy')
    m.box(-.13, .13, -.13, .13, 2.90, 3.02, 'iron')
    for x in (-.13, .13):
        for d in (-.13, .13): tube(m, (x, d, 2.76), 'h', .014, .05, 'steel', n=6)
