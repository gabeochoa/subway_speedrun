# Neon in the shop windows across the street: Open, Pizza, Nails, Keys, each in its own tube color and one of them buzzing.
def _sign(i):
    def f(m):
        m.box(-1.15, 1.15, -.035, .035, 1.05, 2.15, 'dark', scale=.3)
        m.front(-.045, -1.10, 1.10, 1.10, 2.10, 'glow_neon_signs', (i / 4, 0, i / 4 + .25, 1), -1)
        for s in (-1, 1): rod(m, (s * .48, 0, 2.02), (s * .48, .05, 2.55), .006, 'dark', 5)
        return []
    return f
def build(m): return _sign(0)(m)
PIECES = {'neon_pizza': _sign(1), 'neon_nails': _sign(2), 'neon_keys': _sign(3)}
FLOOR = False

def paint():
    pic = Image.new('RGB', (1024, 256), (10, 12, 18)); d = ImageDraw.Draw(pic)
    signs = [('OPEN', (80, 220, 255), (255, 70, 140)), ('PIZZA', (255, 80, 50), (255, 200, 60)), ('NAILS', (255, 110, 210), (120, 230, 255)), ('KEYS', (90, 240, 170), (255, 220, 90))]
    for i, (t, c, c2) in enumerate(signs):
        x = i * 256
        d.rounded_rectangle((x + 14, 18, x + 242, 238), 34, outline=c2, width=7)
        size = 84
        while d.textlength(t, font=font(size)) > 200: size -= 6
        w = d.textlength(t, font=font(size))
        for k in range(7, 0, -1): d.text((x + 128 - w / 2, 128 - size / 2), t, font=font(size), fill=tuple(int(v * (.25 + .75 / k)) for v in c), stroke_width=k, stroke_fill=tuple(int(v * .45) for v in c))
        d.text((x + 128 - w / 2, 128 - size / 2), t, font=font(size), fill=(245, 250, 255))
    return {'glow_neon_signs': pic.filter(ImageFilter.GaussianBlur(1.4))}
