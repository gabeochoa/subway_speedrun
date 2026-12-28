# Flush stainless doors, access panels and intercoms on the signal room. The real
# enclosure is all brushed steel fittings set into white tile, not a beige
# door and blank walls.
FLOOR = False
def build(m):
    # door, frame first
    m.box(-.58, .58, -.008, 0, 0, 2.18, 'car_dark' if False else 'iron')
    m.box(-.50, .50, -.012, -.004, .03, 2.12, 'brushed')
    m.box(-.50, .50, -.016, -.010, 0, .28, 'steel')                    # kick plate
    for h in (.72, 1.42): m.box(-.50, .50, -.015, -.011, h, h + .018, 'steel')
    m.box(-.16, .16, -.017, -.011, 1.52, 1.92, 'iron')                 # wired window
    m.box(-.12, .12, -.019, -.016, 1.56, 1.88, 'dark')
    for x in (-.06, 0, .06): m.box(x - .004, x + .004, -.021, -.018, 1.56, 1.88, 'steel')
    rod(m, (.38, -.13, .82), (.38, -.13, 1.18), .014, 'brushed', n=8) # pull handle
    for h in (.84, 1.16): rod(m, (.38, -.012, h), (.38, -.13, h), .009, 'steel', n=6)
    m.box(.28, .42, -.030, -.012, 1.28, 1.42, 'iron')                 # lock plate
    # intercom and small signs beside it
    m.box(.68, .92, -.025, 0, 1.18, 1.62, 'steel')
    m.box(.72, .88, -.030, -.024, 1.42, 1.58, 'dark')
    for i in range(5): m.box(.735, .865, -.033, -.029, 1.44 + i * .026, 1.452 + i * .026, 'iron')
    disc(m, (.80, -.035, 1.30), .035, 'red_steel', (0, 0, 1, 1), n=12)
    m.box(.66, .94, -.010, 0, 1.70, 1.94, 'navy')
    # a big access panel on the other side, screwed at the corners
    m.box(-1.28, -.72, -.010, 0, .55, 1.95, 'brushed')
    m.box(-1.23, -.77, -.014, -.009, .62, 1.88, 'steel')
    for x in (-1.20, -.80):
        for h in (.68, 1.25, 1.82): rod(m, (x, -.020, h), (x, -.012, h), .012, 'iron', n=6)
    for i in range(6): m.box(-1.12, -.88, -.018, -.013, .72 + i * .045, .745 + i * .045, 'dark')  # vent slots
    return []
