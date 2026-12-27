# The cars that stop at Union Sq: length with the gap to the next car, half the width, where the doors are, and how many to a train.
CARS = {'r160': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10), 8), 'r68': (22.95, 1.50, (2.85, 8.48, 14.12, 19.75), 6), 'r142': (15.60, 1.33, (2.55, 7.625, 12.70), 10), 'r62': (15.60, 1.33, (2.55, 7.625, 12.70), 10), 'r62s': (15.60, 1.33, (2.55, 7.625, 12.70), 6), 'r211': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10), 10), 'r179': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10), 10)}
BETWEEN, GAP = .35, .13      # from car to car, and from the platform edge to the side of a car
'''Every train has its own row on the sheet of signs, 1024 by 640.  These are the pieces of a row.'''
SIGN_W, SIGN_H = 1024, 640
SIGNS = {'side': (0, 0, 640, 150), 'num': (650, 0, 370, 140), 'hold': (0, 160, 320, 48), 'lean': (330, 160, 320, 48), 'flag': (660, 150, 180, 114), 'ring': (850, 150, 160, 160), 'disc': (0, 220, 200, 200), 'map': (210, 220, 440, 272),
         'rules': (660, 320, 360, 172), 'strip': (0, 500, 1024, 76), 'hang': (0, 582, 512, 54), 'stripe': (520, 582, 500, 54), 'call': (660, 270, 90, 46)}

CHAIR = .46   # how wide a seat is
def bays(kind): d = CARS[kind][2]; return [(a + .65, b - .65) for a, b in zip(d, d[1:])]   # the wall between two doors
def benches(kind):
    """Seats along the sides: from where to where, and which of the two colors comes first."""
    L, d = CARS[kind][0] - BETWEEN, CARS[kind][2]
    if kind == 'r62s': return [(.14, d[0] - .81, 0), (d[-1] + .81, L - .14, 0)]  # the shuttle keeps its middle open for standing
    if kind != 'r68': return [(a + .16, b - .16, 0) for a, b in bays(kind)] + [(.14, d[0] - .81, 0), (d[-1] + .81, L - .14, 0)]
    return [q for a, b in bays(kind) for q in ((a + .28, a + 1.63, 0), (b - 1.16, b - .26, 1))] + [(.16, d[0] - .92, 0), (d[-1] + .92, L - .16, 0)]
def pairs(kind): return [q for a, b in bays(kind) for q in ((a + 1.68, 1), (b - 1.18, -1))[:2 if b - a > 4 else 1]] if kind == 'r68' else []   # seats facing along the car
def chairs(kind):
    """Where people sit in a car: across, along, and which way they look."""
    inn = CARS[kind][1] - .09; out = []
    for s in (1, -1):
        for a, b, _ in benches(kind): k = max(1, round((b - a) / CHAIR)); out += [(s * (inn - .33), a + (b - a) * (i + .5) / k, -s, 0) for i in range(k)]
        for d, way in pairs(kind): out += [(s * (x + .235), d + way * .33, 0, way) for x in (inn - .94, inn - .47)]
    return out
