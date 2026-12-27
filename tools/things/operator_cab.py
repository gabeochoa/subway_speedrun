# A closed cab: console, gauges, controller, seat, equipment, and the steel wall with its shut door.
def cab(half):
    def build(m):
        m.box(-half + .07, -.30, .04, .46, .14, .80, 'steel_operator_cab', scale=.5)
        m.box(-half + .07, -.30, .04, .50, .80, .88, 'flat_operator_cab', scale=.5)
        m.poly([(-half + .15, .10, .88), (-.38, .10, .88), (-.38, .34, 1.00), (-half + .15, .34, 1.00)], 'glow_operator_cab', [(0, 1), (1, 1), (1, 0), (0, 0)])
        m.box(-1.18, -.82, .16, .28, .88, 1.16, 'flat_operator_cab', scale=.3)
        m.front(.285, -1.15, -.85, .92, 1.13, 'glow_operator_cab', (.05, .05, .45, .95), 1)
        rod(m, (-.62, .42, .86), (-.62, .36, 1.06), .018, 'flat_operator_cab', 8)
        ball(m, (-.62, .355, 1.08), (.045, .045, .045), 'flat_operator_cab')
        m.box(.32, half - .07, .04, .52, .08, 1.02, 'steel_operator_cab', scale=.5)  # equipment the other side
        m.box(-.92, -.76, .62, .78, .05, .58, 'steel_operator_cab', scale=.4)
        m.box(-1.08, -.60, .52, .86, .58, .68, 'soft_operator_cab', scale=.4)
        m.box(-1.08, -.60, .80, .90, .66, 1.28, 'soft_operator_cab', scale=.4)
        m.box(-.95, -.55, .25, .75, 2.06, 2.13, 'glow_operator_cab', scale=.3)  # cab light
        # the bulkhead, across the car, with a shut door and a small window in it
        for x0, x1, h0, h1 in ((-half, -.08, 0, 2.15), (.58, half, 0, 2.15), (-.08, .58, 2.0, 2.15)):
            m.box(x0, x1, 1.16, 1.23, h0, h1, 'steel_operator_cab', scale=.7)
        m.box(-.06, .56, 1.175, 1.215, .02, 2.0, 'steel_operator_cab', scale=.5)
        m.front(1.218, .06, .44, 1.22, 1.82, 'flat_operator_cab', (0, 0, .2, .2), 1)  # lit glass in the door, from the car
        m.front(1.172, .06, .44, 1.22, 1.82, 'flat_operator_cab', (0, 0, .2, .2), -1)
        rod(m, (.50, 1.26, .82), (.50, 1.26, 1.12), .014, 'steel_operator_cab', 8)
        m.box(-half + .12, -half + .52, 1.23, 1.25, 1.35, 1.78, 'flat_operator_cab', scale=.3)  # notices by the door
        return []
    return build
PIECES = {'operator_cab': cab(1.50), 'operator_cab_narrow': cab(1.33)}
def paint():
    A = Image.new('RGB', (512, 256), (16, 20, 26)); d = ImageDraw.Draw(A)
    d.rectangle((14, 14, 240, 150), fill=(30, 74, 84))
    for i in range(6): d.rectangle((30, 32 + i * 18, 30 + (150, 110, 180, 80, 140, 100)[i], 38 + i * 18), fill=(170, 230, 220))
    for cx in (300, 390, 470):
        d.ellipse((cx - 38, 24, cx + 38, 100), fill=(214, 210, 194)); d.line((cx, 62, cx + 24, 40), fill=(20, 20, 24), width=5)
    for i in range(36):
        x, y = 24 + (i % 12) * 40, 180 + (i // 12) * 26; d.ellipse((x, y, x + 16, y + 12), fill=[(240, 180, 60), (210, 70, 50), (110, 210, 130), (100, 110, 130)][i % 4])
    B = Image.new('RGB', (512, 512), (138, 138, 134)); e = ImageDraw.Draw(B)
    for x in range(0, 513, 128): e.line((x, 0, x, 512), fill=(92, 92, 90), width=3)
    for y in (70, 430): e.line((0, y, 512, y), fill=(98, 98, 96), width=3)
    for x in range(12, 512, 24):
        for y in (14, 498, 82, 418): e.ellipse((x, y, x + 5, y + 5), fill=(100, 100, 98))
    return {'glow_operator_cab': A, 'flat_operator_cab': np.full((128, 128, 3), (.16, .17, .19), 'f4'),
            'steel_operator_cab': B, 'soft_operator_cab': np.full((128, 128, 3), (.08, .10, .20), 'f4')}
