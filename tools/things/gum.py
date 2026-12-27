# Black gum spots trodden into the platform floors, thick where people wait and walk.
FLOOR = False
def build(m):
    m.top(.005, -1, 1, -1, 1, 'decal_gum', (0, 0, 1, 1))
    return []
def paint():
    import math
    r = np.random.default_rng(11)
    img = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i in range(120):
        x, y = float(r.uniform(8, 504)), float(r.uniform(8, 504))
        rx = float(r.uniform(2.5, 7)); ry = rx * float(r.uniform(.55, 1))
        a = float(r.uniform(0, 180))
        old = r.random() < .3
        v = int(r.uniform(55, 80)) if old else int(r.uniform(5, 26))
        alpha = int(r.uniform(150, 220)) if old else int(r.uniform(190, 245))
        for rr, aa in ((1.35, int(alpha * .28)), (1.0, alpha)):
            d.ellipse((x - rx * rr, y - ry * rr, x + rx * rr, y + ry * rr), fill=(v, v, v + 2, aa))
        if r.random() < .4:
            hx, hy = x - rx * .3, y - ry * .3
            d.ellipse((hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5), fill=(v + 25, v + 25, v + 25, int(alpha * .5)))
    return {'decal_gum': img}
