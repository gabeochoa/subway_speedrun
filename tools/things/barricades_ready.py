# Steel barricades stacked and ready for the thirty-first, some already out in a line.
def _one(m, x, d, turn, h=0.0):
    c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b, z: (x + a * c - b * s, d + a * s + b * c, h + z)
    rod(m, at(-1.1, 0, 1.08), at(1.1, 0, 1.08), .022, 'steel', 9)
    rod(m, at(-1.1, 0, .18), at(1.1, 0, .18), .017, 'steel', 8)
    for i in range(17):
        a = -1.06 + i * .1325; rod(m, at(a, 0, .18), at(a, 0, 1.08), .009, 'steel', 6)
    for q in (-1, 1):
        rod(m, at(q * 1.1, 0, .05), at(q * 1.1, 0, 1.14), .024, 'steel', 9)
        rod(m, at(q * 1.1, -.42, .035), at(q * 1.1, .42, .035), .020, 'steel', 8)
        ball(m, at(q * 1.1, 0, 1.16), (.035, .035, .035), 'steel', (0, 0, 1, 1), 9, 7)
    slab(m, at(-.32, -.025, .78), (.64 * c, .64 * s, 0), (0, 0, .24), (-.015 * s, .015 * c, 0), 'flat_barrier_signs', (0, 0, 1, 1))

def build(m):
    for i in range(5): _one(m, -5.5 + i * 2.28, 0, .04 * ((i % 3) - 1))
    for i in range(7): _one(m, 7.4, -1.2 + i * .17, .5 + i * .025)   # the stack waiting its turn

def paint():
    pic = Image.new('RGB', (256, 128), (24, 38, 84)); d = ImageDraw.Draw(pic)
    d.text((52, 22), 'POLICE', font=font(48), fill=(255, 252, 246)); d.text((38, 78), 'DO NOT CROSS', font=font(26), fill=(255, 220, 160))
    return {'flat_barrier_signs': pic}
