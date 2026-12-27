# The stainless leaning rail in front of the iron fence at 14 St and 4 Av,
# where people wait with a coffee and watch the board. Two posts, one long
# top rail at hip height, feet bolted to the tile.
def build(m):
    rod(m, (-1.5, 0, .96), (1.5, 0, .96), .026, 'brushed', n=12)
    for x in (-1.5, 1.5):
        rod(m, (x, 0, .96), (x, 0, .88), .026, 'brushed', n=10)
    for x in (-1.32, 1.32):
        tube(m, (x, 0, 0), 'h', .11, .025, 'steel', n=16)
        tube(m, (x, 0, .02), 'h', .032, .90, 'brushed', n=12)
        tube(m, (x, 0, .86), 'h', .045, .07, 'steel', n=12)
        for a in (0, 2.1, 4.2):
            import math
            tube(m, (x + .075 * math.cos(a), .075 * math.sin(a), .02), 'h', .009, .018, 'iron', n=6)
