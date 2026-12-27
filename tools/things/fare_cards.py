# Used fare cards around the machines and turnstiles. Yellow, stepped on, a couple of
# them bent where a shoe caught them, and never in a neat pile.
def card(m, cx, cy, ang, bend, face_up):
    u = np.array((np.cos(ang), np.sin(ang), 0.)); v = np.array((-np.sin(ang), np.cos(ang), 0.))
    a0 = 0 if face_up else .5
    halves = [(0., .086, 0., 0.)] if not bend else [(0., .043, 0., 0.), (.043, .086, 0., bend)]
    for s, e, hs, he in halves:
        c = np.array((cx, cy, .004)) + u * (s - .043)
        P = [c - v * .027 + (0, 0, hs), c + u * (e - s) - v * .027 + (0, 0, he),
             c + u * (e - s) + v * .027 + (0, 0, he), c + v * .027 + (0, 0, hs)]
        m.poly(P, 'flat_fare_cards', [(a0 + s / .086 * .5, 1), (a0 + e / .086 * .5, 1),
                                      (a0 + e / .086 * .5, 0), (a0 + s / .086 * .5, 0)])
def scatter(cards):
    def build(m):
        for c in cards: card(m, *c)
        return []
    return build
PIECES = {
 'fare_cards_a': scatter([(0, 0, .4, 0, 1), (.22, .14, 2.2, .012, 1), (-.18, .28, 1.1, 0, 0),
                          (.38, -.18, -.6, 0, 1), (-.34, -.10, 2.9, .008, 0)]),
 'fare_cards_b': scatter([(.05, -.05, 1.8, 0, 1), (-.24, .16, .2, 0, 1), (.30, .24, 2.7, .014, 0)]),
 'fare_cards_c': scatter([(0, .08, -.3, .010, 1), (.26, -.14, 1.4, 0, 0), (-.28, -.20, 2.4, 0, 1),
                          (.12, .34, .9, 0, 1)]),
}
def paint():
    W, H = 512, 256
    img = Image.new('RGB', (W, H), (232, 178, 32)); d = ImageDraw.Draw(img)
    r = np.random.default_rng(4)
    # the front
    d.rectangle((0, 0, 256, 60), fill=(24, 54, 96))
    d.text((18, 12), 'HURRY', font=font(40), fill=(245, 245, 240))
    d.text((150, 20), 'CARD', font=font(24), fill=(180, 200, 225))
    d.rectangle((0, 196, 256, 214), fill=(24, 54, 96))
    d.text((18, 224), 'ONE RIDE', font=font(19), fill=(90, 70, 20))
    d.ellipse((186, 86, 238, 138), outline=(24, 54, 96), width=5)
    d.text((212, 112), 'H', font=font(34), fill=(24, 54, 96), anchor='mm')
    d.polygon([(18, 150), (92, 150), (74, 132), (92, 150), (74, 168)], fill=(24, 54, 96))
    # the back, mostly small print nobody read
    d.rectangle((256, 0, 512, H), fill=(226, 170, 36))
    d.rectangle((256, 26, 512, 62), fill=(40, 38, 36))
    for k in range(9):
        y = 86 + k * 16; d.line([(276, y), (276 + int(r.uniform(120, 200)), y)], fill=(110, 88, 34), width=4)
    d.text((276, 228), 'NOT REFUNDABLE', font=font(15), fill=(90, 70, 20))
    a = np.asarray(img).astype('f4') / 255
    n = noise(H, W, [(70, 1), (20, .7), (7, .5)], 5)
    a *= (.80 + .22 * n)[..., None]
    a *= (1 - .45 * np.clip(n * 2.0 - 1.45, 0, 1))[..., None]      # shoe dirt ground in
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(img)
    for _ in range(26):
        px, py = r.uniform(0, W), r.uniform(0, H)
        d.line([(px, py), (px + float(r.normal(0, 26)), py + float(r.normal(0, 7)))],
               fill=(70, 62, 48), width=2)
    return {'flat_fare_cards': img}
