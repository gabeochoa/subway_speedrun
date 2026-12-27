# A leaning bar, because sitting was apparently too much to ask. The steel shines where everybody leans.
def build(m):
    # three bays of brushed tube: the high bar, a foot rail, and posts bolted through the tile
    xs = [-1.35, -.45, .45, 1.35]
    for x in xs:
        rod(m, (x, 0, .02), (x, -.06, .98), .026, 'brushed', 12)
        tube(m, (x, 0, 0), 'h', .105, .018, 'brushed', 16)
        for a in range(4):
            tube(m, (x + math.cos(a * 1.57 + .7) * .082, math.sin(a * 1.57 + .7) * .082, .018), 'h', .009, .012, 'steel', 6)
        rod(m, (x, -.02, .30), (x, .24, .02), .016, 'brushed', 8)      # brace back to the wall side
    rod(m, (-1.48, -.06, .98), (1.48, -.06, .98), .030, 'brushed', 14)
    rod(m, (-1.42, -.14, .30), (1.42, -.14, .30), .019, 'brushed', 12)
    for s in (-1, 1):       # ends bent back so nobody catches a hip
        rod(m, (s * 1.48, -.06, .98), (s * 1.52, .10, .96), .030, 'brushed', 12)
        rod(m, (s * 1.42, -.14, .30), (s * 1.42, -.02, .30), .019, 'brushed', 10)
    for x in xs: rod(m, (x, -.035, .30), (x, -.14, .30), .014, 'brushed', 8)
    # a scarf somebody left over the bar, and a coffee on the floor at one end
    ball(m, (.72, -.06, 1.00), (.16, .055, .045), 'soft_leaning_bar', (0, 0, 1, 1), 12, 7, wobble=.14, seed=6)
    slab(m, V3((.60, -.115, .99)), (.20, 0, 0), (0, -.012, -.34), (0, .012, 0), 'soft_leaning_bar', r=(0, 0, 1, 1))
    slab(m, V3((.66, -.005, .99)), (.16, 0, 0), (0, .012, -.26), (0, -.012, 0), 'soft_leaning_bar', r=(0, 0, 1, 1))
    tube(m, (-1.18, -.24, 0), 'h', .034, .13, 'cream', 12, r2=.045); tube(m, (-1.18, -.24, .13), 'h', .047, .015, 'car_dark', 12)
def paint():
    pic = Image.new('RGB', (256, 128), (128, 44, 52)); q = ImageDraw.Draw(pic)
    for x in range(0, 256, 32): q.rectangle((x, 0, x + 13, 128), fill=(196, 168, 120))
    for y in range(0, 128, 4): q.line((0, y, 256, y), fill=(112, 38, 46), width=1)
    a = np.asarray(pic, 'f4') / 255; return {'soft_leaning_bar': a * (.85 + .15 * noise(128, 256, [(30, 1)], 4))[..., None]}
