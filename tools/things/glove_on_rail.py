# A glove and a scarf hung on a railing by somebody kind, at the height a person would look.
def build(m):
    # the glove: cuff, palm and fingers, draped over the rail and gone stiff in the cold
    x = -.14
    ball(m, (x, 0, 1.02), (.055, .045, .035), 'soft_glove_on_rail', (0, 0, .5, 1), 10, 7, wobble=.1, seed=3)
    slab(m, V3((x - .052, -.035, 1.00)), (.104, 0, 0), (0, -.018, -.17), (0, .030, 0), 'soft_glove_on_rail', r=(0, 0, .5, 1))
    for i in range(4):       # fingers, not quite the same length
        fx = x - .040 + i * .027; ln = .085 + (i in (1, 2)) * .025 - (i == 3) * .02
        rod(m, (fx, -.050, .85), (fx + (i - 1.5) * .006, -.058, .85 - ln), .0125, 'soft_glove_on_rail', 7, rr=(0, 0, .5, 1), r2=.010)
    rod(m, (x + .052, -.045, .92), (x + .085, -.055, .84), .012, 'soft_glove_on_rail', 7, rr=(0, 0, .5, 1), r2=.010)
    slab(m, V3((x - .048, .035, 1.00)), (.096, 0, 0), (0, .014, -.11), (0, -.026, 0), 'soft_glove_on_rail', r=(0, 0, .5, 1))
    # the scarf beside it, looped once round the rail so it does not blow down the stairs
    ball(m, (.22, 0, 1.03), (.13, .055, .050), 'soft_glove_on_rail', (.5, 0, 1, 1), 12, 7, wobble=.12, seed=7)
    for s, ln, sway in ((-1, .52, -.05), (1, .38, .07)):
        for i in range(5):
            t0, t1 = i / 5, (i + 1) / 5
            y0, y1 = s * (.045 + sway * t0 * t0), s * (.045 + sway * t1 * t1)
            pts = [(.10 + .02 * math.sin(t0 * 5), y0, 1.02 - ln * t0), (.34 + .02 * math.sin(t0 * 5 + 1), y0, 1.02 - ln * t0),
                   (.34 + .02 * math.sin(t1 * 5 + 1), y1, 1.02 - ln * t1), (.10 + .02 * math.sin(t1 * 5), y1, 1.02 - ln * t1)]
            uv = [(.5, t0), (1, t0), (1, t1), (.5, t1)]
            m.poly(pts if s < 0 else pts[::-1], 'soft_glove_on_rail', uv if s < 0 else uv[::-1])
            m.poly(pts[::-1] if s < 0 else pts, 'soft_glove_on_rail', uv[::-1] if s < 0 else uv)
        for i in range(9):   # fringe
            fx = .12 + i * .026; rod(m, (fx, s * (.045 + sway), 1.02 - ln), (fx + .006, s * (.05 + sway), .96 - ln), .0035, 'soft_glove_on_rail', 4, rr=(.5, .9, .6, 1))
def paint():
    s = np.zeros((256, 512, 3), 'f4'); s[:, :256] = (.16, .18, .24); s[:, 256:] = (.62, .20, .16)
    pic = Image.fromarray((s * 255).astype('u1')); q = ImageDraw.Draw(pic)
    for x in range(256, 512, 42): q.rectangle((x, 0, x + 16, 256), fill=(226, 196, 140))
    for y in range(0, 256, 5): q.line((0, y, 512, y), fill=(90, 90, 100), width=1)
    for x in range(0, 256, 6): q.line((x, 0, x, 256), fill=(52, 56, 72), width=1)
    a = np.asarray(pic, 'f4') / 255; return {'soft_glove_on_rail': a * (.8 + .2 * noise(256, 512, [(30, 1), (7, .6)], 5))[..., None]}
