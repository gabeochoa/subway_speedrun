# A coffee cup on its side, in twelve turns of its roll.
import math
def cup(turn):
    def build(m):
        n = 18; a0 = turn / 12 * 2 * math.pi
        # axis along x, lid at the wide end. The cup is tapered, so it never rolls quite straight.
        rings = [(-.075, .031), (-.070, .035), (.055, .044), (.068, .047), (.078, .049), (.084, .046)]
        secs = []
        for x, r in rings:
            secs.append([(x, r * math.cos(a0 + 2 * math.pi * i / n), .045 + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)])
        for j in range(len(rings) - 1):
            for i in range(n):
                k = (i + 1) % n
                q = [secs[j][i], secs[j][k], secs[j + 1][k], secs[j + 1][i]]
                u0 = .08 + j * .15 if j < 3 else .62
                m.poly(q, 'soft_rolling_cup', [(i / n, u0 + .13), ((i + 1) / n, u0 + .13), ((i + 1) / n, u0), (i / n, u0)])
        for x, r, flip in ((-.075, .031, -1), (.084, .046, 1)):
            c = (x, 0, .045)
            for i in range(n):
                a, b = a0 + 2 * math.pi * i / n, a0 + 2 * math.pi * (i + 1) / n
                q = [c, (x, r * math.cos(a), .045 + r * math.sin(a)), (x, r * math.cos(b), .045 + r * math.sin(b))]
                m.poly(q if flip > 0 else q[::-1], 'soft_rolling_cup', [(.86, .5), (.86 + .12 * math.cos(a), .5 + .42 * math.sin(a)), (.86 + .12 * math.cos(b), .5 + .42 * math.sin(b))])
        return []
    return build
PIECES = {f'rolling_cup_{i}': cup(i) for i in range(12)}
def paint():
    im = Image.new('RGB', (512, 256), (238, 234, 226)); d = ImageDraw.Draw(im)
    d.rectangle((0, 70, 512, 150), fill=(166, 116, 72))  # the sleeve
    for i in range(60): d.line((i * 9, 70, i * 9 + 5, 150), fill=(140, 94, 56), width=3)
    d.rectangle((0, 158, 512, 196), fill=(238, 234, 226)); d.rectangle((0, 196, 512, 256), fill=(70, 52, 40))  # lid band in the picture's lower rows
    serif = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', int(s))
    d.text((70, 18), 'Kestrel', font=serif(34), fill=(92, 56, 32)); d.text((320, 24), 'HOT', font=font(20), fill=(178, 44, 34))
    d.ellipse((400, 82, 492, 174), fill=(88, 64, 48)); d.ellipse((428, 106, 464, 150), fill=(58, 40, 30))
    a = np.asarray(im).astype('f4') / 255
    stain = np.clip(noise(256, 512, [(70, 1), (10, .6)], 6) - .55, 0, 1)
    a *= (1 - stain[..., None] * np.array((.25, .38, .45))) * (.88 + .12 * noise(256, 512, [(40, 1), (5, .5)], 2))[..., None]
    return {'soft_rolling_cup': a * .88}
def hear():
    # a paper cup rattling over the floor, faster and faster, then the knock at the end
    r = np.random.default_rng(4); n = int(48000 * 3.2); out = np.zeros(n, 'f4'); t = .05
    while t < 2.6:
        m = int(48000 * .07); u = np.arange(m) / 48000; loud = .25 + .75 * t / 2.6
        knock = (np.sin(2 * np.pi * (210 + r.uniform(-30, 50)) * u) * np.exp(-u * 55) + r.normal(0, 1, m) * np.exp(-u * 260) * .8 + np.sin(2 * np.pi * 1450 * u) * np.exp(-u * 120) * .25) * loud
        out[int(t * 48000):int(t * 48000) + m] += knock
        t += .34 - .24 * t / 2.6 + r.uniform(-.02, .02)
    for at, loud in ((2.62, 1.2), (2.82, .6), (3.0, .3)):
        m = int(48000 * .12); u = np.arange(m) / 48000
        out[int(at * 48000):int(at * 48000) + m] += (np.sin(2 * np.pi * 170 * u) * np.exp(-u * 38) + r.normal(0, 1, m) * np.exp(-u * 180) * .7) * loud
    return {'rolling_cup.wav': out * .55}
