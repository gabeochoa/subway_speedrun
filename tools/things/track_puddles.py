# Black water between the rails, and the drain it is failing to reach.
FLOOR = False
def build(m):
    m.top(-1.045, -1.45, 1.45, -2.6, 2.6, 'wet_track_puddles', (0, 0, 1, 1))
def drain(m):
    m.box(-.34, .34, -.20, .20, -1.15, -1.115, 'iron', scale=.4)
    for i in range(7):
        x = -.27 + i * .09; m.box(x, x + .045, -.15, .15, -1.115, -1.10, 'car_dark', scale=.2)
    return []
PIECES = {'track_drain': drain}
def paint():
    h, w = 512, 256; y, x = np.mgrid[:h, :w]
    u = (x / w - .5) * 2; v = (y / h - .5) * 2
    edge = np.hypot(u * (1 + .25 * np.sin(v * 4.2)), v) + .38 * (noise(h, w, [(90, 1), (28, .5)], 8) - .5)
    a = np.zeros((h, w, 4), 'f4'); a[..., :3] = np.array((.012, .014, .018))
    oil = np.clip(noise(h, w, [(18, 1), (7, .6)], 3) * 2.2 - 1.5, 0, 1)
    a[..., :3] += oil[..., None] * np.array((.012, .008, .020))  # a breath of oil; the lamps are the shader's job
    a[..., 3] = np.clip((.92 - edge) / .035, 0, 1) * .96
    return {'wet_track_puddles': a}
