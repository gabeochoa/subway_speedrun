# A stroller folded against the wall by the elevator, one wheel turned the wrong way.
def build(m):
    # folded flat: frame tubes together, fabric slumped between them, wheels at the bottom
    for s in (-1, 1):
        rod(m, (s * .20, 0, .14), (s * .20, .16, 1.02), .013, 'brushed', 8)
        rod(m, (s * .20, .02, .14), (s * .19, .20, .78), .011, 'brushed', 8)
        rod(m, (s * .20, .16, 1.02), (s * .16, .22, 1.12), .012, 'brushed', 8)
        tube(m, (s * .21, 0, .14), 'x', .135, s * .035, 'prop_rubber', 18)
        tube(m, (s * .235, 0, .14), 'x', .055, s * .010, 'flat_stroller', 12, rr=(.5, 0, .75, .5))
        tube(m, (s * .20, -.06, .085), 'x', .082, s * .030, 'prop_rubber', 16)
    rod(m, (-.16, .22, 1.12), (.16, .22, 1.12), .017, 'prop_rubber', 9)
    rod(m, (-.20, .06, .42), (.20, .06, .42), .010, 'brushed', 7)
    ball(m, (0, .10, .66), (.19, .085, .34), 'soft_stroller', (0, 0, .5, 1), 13, 9, wobble=.10, seed=6)
    ball(m, (0, .04, .92), (.17, .07, .13), 'soft_stroller', (0, 0, .5, 1), 12, 8, wobble=.12, seed=9)
    for s in (-1, 1): rod(m, (s * .17, .02, .86), (s * .10, -.04, .55), .012, 'soft_stroller', 6, rr=(.5, 0, 1, .5))
    # cup holder, a blanket stuffed in, a bag on the handle
    tube(m, (.24, .18, .98), 'h', .055, .07, 'car_dark', 14)
    ball(m, (-.05, .02, .38), (.16, .09, .11), 'soft_stroller', (.5, .5, 1, 1), 12, 8, wobble=.16, seed=14)
    ball(m, (.10, .26, .92), (.13, .06, .17), 'soft_stroller', (.5, 0, 1, .5), 12, 8, wobble=.12, seed=18)
def paint():
    s = np.zeros((256, 512, 3), 'f4'); s[:, :256] = (.16, .18, .22); s[:, 256:] = (.55, .20, .24)
    s[128:, 256:] = (.82, .74, .62); s *= (.72 + .28 * noise(256, 512, [(30, 1), (7, .6)], 11))[..., None]
    p = np.full((128, 256, 3), (.7, .72, .74), 'f4')
    return {'soft_stroller': s, 'flat_stroller': p}
