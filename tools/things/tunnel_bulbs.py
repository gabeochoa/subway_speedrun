# One bare bulb in a wire cage on a short arm, the way tunnel lights are kept.
FLOOR = False
def build(m):
    m.box(-.055, .055, -.02, .02, 2.08, 2.34, 'iron', scale=.3)
    rod(m, (0, 0, 2.30), (0, -.30, 2.34), .014, 'iron', 7)
    tube(m, (0, -.30, 2.22), 'h', .035, .10, 'car_dark', 10)
    ball(m, (0, -.30, 2.13), (.048, .048, .065), 'glow_tunnel_bulbs', (0, 0, 1, 1), 12, 8)
    for i in range(6):
        a = math.pi * i / 3
        pts = [(.075 * math.cos(a), -.30 + .075 * math.sin(a), 2.02), (.085 * math.cos(a), -.30 + .085 * math.sin(a), 2.13), (.045 * math.cos(a), -.30 + .045 * math.sin(a), 2.24)]
        for p, q in zip(pts, pts[1:]): rod(m, p, q, .004, 'iron', 5)
    for h, r in ((2.02, .075), (2.13, .085)):
        for i in range(12):
            a, b = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            rod(m, (r * math.cos(a), -.30 + r * math.sin(a), h), (r * math.cos(b), -.30 + r * math.sin(b), h), .004, 'iron', 5)
def paint(): return {'glow_tunnel_bulbs': np.full((128, 128, 3), (.95, .72, .38), 'f4')}
