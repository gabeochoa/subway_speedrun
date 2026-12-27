# A long wooden bench where the hall has room, worn where everybody sits.
def build(m):
    # thick slats with gaps, a low back, cast ends, and armrests dividing it into seats
    for d in (-.24, -.08, .08, .24):
        m.box(-1.55, 1.55, d - .065, d + .065, .44, .50, 'bench_wood', r=(0, 0, 1, 1))
    for h in (.68, .84):
        slab(m, V3((-1.55, .30 + (h-.68)*.3, h)), (3.10, 0, 0), (0, .035, .13), (0, -.045, 0), 'bench_wood', r=(0, 0, 1, 1))
    for x in (-1.42, 0, 1.42):
        # cast-iron end: feet, a leg that becomes the back support
        m.box(x - .045, x + .045, -.34, .40, 0, .07, 'iron', scale=.35)
        m.box(x - .040, x + .040, -.26, -.12, .07, .44, 'iron', scale=.3)
        slab(m, V3((x - .040, .24, .07)), (.08, 0, 0), (0, .14, .92), (0, .10, 0), 'iron', r=(0, 0, .5, .5))
        m.box(x - .04, x + .04, -.28, .30, .38, .45, 'iron', scale=.3)
        for d in (-.28, .32): tube(m, (x, d, .07), 'h', .010, .014, 'steel', 7)
    for x in (-.78, .78):       # armrests, so it is three seats and not a bed
        pts = [(x, .30, .50), (x, .30, .74), (x, .16, .78), (x, -.22, .76), (x, -.30, .68), (x, -.30, .50)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .018, 'iron', 9)
    for s in (-1, 1):
        pts = [(s*1.42, .32, .50), (s*1.42, .32, .76), (s*1.42, .10, .80), (s*1.42, -.24, .78), (s*1.42, -.30, .68)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .019, 'iron', 9)
    # a newspaper left folded, a coffee under the end
    slab(m, V3((.30, -.14, .505)), (.34, .04, 0), (0, 0, .012), (-.02, .24, 0), 'flat_hall_bench', r=(0, 0, 1, 1), faces={'t': (0, 0, 1, 1)})
    tube(m, (-1.20, -.42, 0), 'h', .034, .13, 'cream', 12, r2=.045); tube(m, (-1.20, -.42, .13), 'h', .047, .015, 'car_dark', 12)
def paint():
    pic = Image.new('RGB', (256, 256), (238, 236, 230)); q = ImageDraw.Draw(pic)
    q.text((128, 14), 'The Morning Ledger', font=font(22), fill=(28,28,34), anchor='ma')
    q.line((10, 52, 246, 52), fill=(28,28,34), width=3)
    q.text((20, 66), 'CITY OPENS', font=font(30), fill=(28,28,34))
    q.text((20, 102), 'THE NEW HALL', font=font(30), fill=(28,28,34))
    for r in range(7): q.rectangle((20, 158 + r*12, 220 - (r*31)%70, 163 + r*12), fill=(150,150,148))
    return {'flat_hall_bench': np.asarray(pic,'f4')/255}
