# A trackside telephone in a steel box, with the blue light that marks it.
def build(m):
    tube(m, (0, .10, -1.15), 'h', .038, 3.20, 'iron', 9)
    m.box(-.17, .17, -.02, .24, -1.15, -1.05, 'iron', scale=.4)
    m.box(-.20, .20, -.10, .08, .72, 1.34, 'steel', scale=.45)
    m.front(-.108, -.185, .185, .74, 1.32, 'flat_tunnel_phones', (0, 0, 1, 1), -1)
    m.box(-.22, .22, -.12, .10, 1.34, 1.39, 'iron', scale=.4)  # rain hood
    for h in (.82, 1.24): m.box(.185, .215, -.06, .02, h, h + .07, 'iron', scale=.2)
    tube(m, (-.13, -.13, 1.03), 'd', .028, -.03, 'iron', 10)
    rod(m, (0, .08, 1.85), (0, -.18, 1.92), .013, 'iron', 7)
    tube(m, (0, -.18, 1.82), 'h', .055, .07, 'car_dark', 10)
    ball(m, (0, -.18, 1.78), (.085, .085, .075), 'glow_tunnel_phones', (0, 0, 1, 1), 14, 8, squash_top=.7)
    tube(m, (.12, .08, -1.10), 'h', .016, 1.85, 'car_dark', 7)  # cable
def paint():
    h, w = 256, 256; a = np.tile(np.array((.42, .44, .43), 'f4'), (h, w, 1))
    a *= (.68 + .32 * noise(h, w, [(70, 1), (12, .5), (3, .3)], 6))[..., None]
    a[-40:] *= np.linspace(1, .42, 40)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((8, 8, w - 9, h - 9), outline=(52, 54, 52), width=4)
    d.rectangle((18, 18, w - 19, 62), fill=(18, 34, 78))
    d.text((66, 26), 'PHONE', font=font(30), fill=(220, 226, 235))
    d.rectangle((58, 82, w - 58, 112), outline=(60, 62, 60), width=3)
    for i in range(70):
        r = np.random.default_rng(i); x, y = r.integers(0, w), r.integers(0, h)
        d.line((x, y, x + r.integers(-4, 5), y + r.integers(4, 28)), fill=(58, 52, 42), width=2)
    return {'flat_tunnel_phones': pic, 'glow_tunnel_phones': np.full((128, 128, 3), (.08, .22, .95), 'f4')}
