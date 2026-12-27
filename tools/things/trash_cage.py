# A chain-link cage for full trash bags, with a padlocked gate and a bent corner.
def build(m):
    X, D, H = 1.15, .52, 1.62
    for x in (-X, X):
        for d in (-D, D): tube(m, (x, d, 0), 'h', .030, H + .04, 'steel', 9)
    for d in (-D, D):
        for h in (.06, H): rod(m, (-X, d, h), (X, d, h), .022, 'steel', 8)
        tube(m, (0, d, 0), 'h', .022, H, 'steel', 8)
    for x in (-X, X):
        for h in (.06, H): rod(m, (x, -D, h), (x, D, h), .022, 'steel', 8)
    rod(m, (-X, 0, H), (X, 0, H), .016, 'steel', 7)
    # chain link in panels, sagging a little between posts
    def panel(pts, r):
        m.poly(pts, 'decal_trash_cage', corners_uv(r)); m.poly(pts[::-1], 'decal_trash_cage', corners_uv(r))
    for d in (-D, D):
        for x0, x1 in ((-X, 0), (0, X)):
            panel([(x0, d, .05), (x1, d, .05), ((x0+x1)/2, d, H-.035), (x0, d, H)] if False else [(x0, d, .05), (x1, d, .05), (x1, d, H), (x0, d, H)], (0, 0, 3, 2))
    for x in (-X, X): panel([(x, -D, .05), (x, D, .05), (x, D, H), (x, -D, H)], (0, 0, 1.4, 2))
    panel([(-X, -D, H), (X, -D, H), (X, D, H), (-X, D, H)], (0, 0, 3, 1.4))
    # gate in the front, its frame, hinges, chain and padlock
    for x in (.08, 1.02): tube(m, (x, -D-.025, .08), 'h', .018, H-.16, 'brushed', 8)
    for h in (.10, H-.08): rod(m, (.08, -D-.025, h), (1.02, -D-.025, h), .016, 'brushed', 7)
    rod(m, (.08, -D-.025, .10), (1.02, -D-.025, H-.08), .010, 'brushed', 6)
    for h in (.35, 1.30): m.box(.02, .12, -D-.055, -D+.01, h, h+.09, 'iron', scale=.2)
    for i in range(9):
        t = i / 8; ball(m, (.98 + .13*t, -D-.07, 1.02 - .10*math.sin(math.pi*t)), (.026, .010, .016), 'iron', (0,0,1,1), 7, 5)
    m.box(1.02, 1.13, -D-.10, -D-.055, .78, .92, 'brushed', scale=.2)
    for i in range(7):
        a, b = math.pi*i/6, math.pi*(i+1)/6
        rod(m, (1.075+.038*math.cos(a), -D-.078, .92+.045*math.sin(a)), (1.075+.038*math.cos(b), -D-.078, .92+.045*math.sin(b)), .007, 'steel', 6)
    m.box(-.82, -.38, -D-.045, -D-.025, 1.18, 1.42, 'car_dark', scale=.3)
    m.front(-D-.05, -.80, -.40, 1.20, 1.40, 'flat_trash_cage', (0, 0, 1, 1), -1)
def paint():
    h = w = 256; a = np.zeros((h, w, 4), 'f4')
    pic = Image.fromarray((a*255).astype('u1')); d = ImageDraw.Draw(pic)
    s = 32
    for k in range(-h, w+h, s):
        d.line((k, 0, k+h, h), fill=(150, 152, 148, 255), width=4)
        d.line((k, 0, k-h, h), fill=(118, 120, 116, 255), width=4)
    sign = np.tile(np.array((.78, .76, .68), 'f4'), (128, 256, 1)); sign *= (.72+.28*noise(128,256,[(50,1),(8,.4)],2))[...,None]
    q = Image.fromarray((np.clip(sign,0,1)*255).astype('u1')); e = ImageDraw.Draw(q)
    e.rectangle((4,4,251,123), outline=(40,40,38), width=5); e.text((48,18), 'TRASH', font=font(44), fill=(35,35,32)); e.text((62,76), 'KEEP GATE SHUT', font=font(19), fill=(60,58,50))
    return {'decal_trash_cage': pic, 'flat_trash_cage': q}
