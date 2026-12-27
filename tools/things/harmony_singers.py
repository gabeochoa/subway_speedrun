# What five singers leave on the tiles: a hand-lettered card, a cap turned up for money, a phone
# filming them from the side, and their bags and water by the wall where nobody kicks them.
def lathe(m, cx, cd, profile, mat, r, n=24, flip=False, rot=0.):
    secs = [[(cx + math.cos(2 * math.pi * j / n + rot) * rad, cd + math.sin(2 * math.pi * j / n + rot) * rad, h) for rad, h in profile] for j in range(n + 1)]
    lo, hi = profile[0][1], profile[-1][1]
    def v(h): t = (h - lo) / max(hi - lo, 1e-6); return r[1] + (t if flip else 1 - t) * (r[3] - r[1])
    loft(m, secs, [(mat, (r[0], v(profile[k + 1][1]), r[2], v(profile[k][1])), None) for k in range(len(profile) - 1)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
def soft(m, x0, x1, d0, d1, h0, h1, mat, r=.035, bulge=.014):
    n = 5; secs = []
    for i in range(n + 1):
        t = i / n; h = h0 + (h1 - h0) * t; q = min(1, math.sin(math.pi * min(max(t, .04), .96)) * 1.9); c = r * (1.25 - .25 * q); b = bulge * q - .010 * (1 - q)
        secs.append([(x0 - b + c, d0 - b, h), (x1 + b - c, d0 - b, h), (x1 + b, d0 - b + c, h), (x1 + b, d1 + b - c, h), (x1 + b - c, d1 + b, h), (x0 - b + c, d1 + b, h), (x0 - b, d1 + b - c, h), (x0 - b, d0 - b + c, h)])
    P = [[s[j] for s in secs] for j in range(8)]
    for j in range(8):
        a, b = P[j], P[(j + 1) % 8]
        for i in range(n):
            v0, v1 = 1 - i / n, 1 - (i + 1) / n
            m.poly([a[i], b[i], b[i + 1], a[i + 1]], mat, [(j / 8, v0), ((j + 1) / 8, v0), ((j + 1) / 8, v1), (j / 8, v1)])
    for sec in (secs[-1], secs[0][::-1]):
        m.poly(sec[:4], mat, corners_uv((0, 0, .4, .4))); m.poly([sec[3], sec[4], sec[7], sec[0]], mat, corners_uv((0, 0, .4, .4))); m.poly(sec[4:], mat, corners_uv((0, 0, .4, .4)))
def build(m):
    # The card leans back on two sticks, the way a hand-lettered one has to, and the cap in front
    # of it is the beatboxer's, brim toward the hall and already holding a few bills.
    slab(m, (-.80, -.30, .012), (.66, .025, 0), (0, .120, .370), (0, .014, -.005), 'flat_singer_sign',
         faces={k: ('soft_singer_card', (0, 0, 1, 1)) for k in 'blrtu'})
    for x in (-.69, -.26):
        rod(m, (x, -.165, .335), (x + .02, .055, .008), .009, 'wood', n=8)
        rod(m, (x, -.28, .018), (x + .02, .055, .008), .007, 'wood', n=8)
    lathe(m, .30, -.20, [(.085, .010), (.108, .032), (.118, .105), (.128, .128), (.138, .112), (.126, .062)], 'soft_singer_cap', (0, 0, 1, 1), 28)
    disc(m, (.30, -.20, .064), .108, 'soft_singer_card', (0, 0, 1, 1), n=24)
    brim = [(.30 + .125 * math.cos(a), -.20 - .055 - .115 * math.sin(a), .052 - .035 * math.sin(a)) for a in [i * math.pi / 10 for i in range(11)]]
    m.capped(brim, 'soft_singer_cap', (0, 0, 1, 1), up=True, centre=(.30, -.255, .055))
    m.capped(brim, 'soft_singer_cap', (0, 0, 1, 1), up=False, centre=(.30, -.255, .048))
    for i, (x, d, a) in enumerate(((-.030, -.008, .4), (.028, .028, -.7), (.008, -.042, 1.2), (-.018, .038, .1), (.042, -.020, 2.2))):
        u, w = (math.cos(a) * .145, math.sin(a) * .145, .004 * i), (-math.sin(a) * .062, math.cos(a) * .062, .012)
        slab(m, (.30 + x - u[0] / 2 - w[0] / 2, -.20 + d - u[1] / 2 - w[1] / 2, .070 + .006 * i), u, w, (0, 0, .003), 'soft_singer_bills')
    for x, d in ((.075, -.020), (-.062, .022), (.040, .062), (-.035, -.065)):
        disc(m, (.30 + x, -.20 + d, .092), .014, 'steel', (0, 0, 1, 1), n=12)
    # A phone on a little tripod off to the east end, aimed back along the line. The hall sees
    # the back of it, which is what a hall sees.
    top = (2.42, -1.02, 1.02)
    for x, d in ((2.16, -1.28), (2.70, -1.24), (2.46, -.70)):
        rod(m, (top[0], top[1], .96), (x, d, .012), .009, 'dark', n=8)
        rod(m, (x, d, .012), (x + (top[0] - x) * .08, d + (top[1] - d) * .08, .006), .013, 'prop_rubber', n=8)
    rod(m, (2.42, -1.02, .92), (2.42, -1.02, 1.06), .012, 'dark', n=8)
    # Across the phone is along the hall and a little round, up it is up and tipped back
    slab(m, (2.465, -1.075, .995), (-.066, .072, 0), (.022, .024, .175), (.008, -.007, .002), 'dark')
    slab(m, (2.448, -1.072, 1.145), (-.020, .022, 0), (.004, .005, .034), (.004, -.004, 0), 'steel')
    # Duffels at the two ends, slumped where they were dropped, and water where the singer who
    # owns it can reach it between songs.
    for x, mat in ((-2.52, 'soft_singer_bag'), (1.92, 'soft_singer_pack')):
        soft(m, x, x + .54, 1.36, 1.65, .015, .285, mat, .10, .030)
        soft(m, x + .08, x + .30, 1.30, 1.38, .06, .20, mat, .04, .014)
        for s in (.14, .40):
            rod(m, (x + s, 1.38, .24), (x + s, 1.50, .335), .011, 'prop_rubber', n=8)
            rod(m, (x + s, 1.50, .335), (x + s, 1.63, .24), .011, 'prop_rubber', n=8)
        rod(m, (x + .14, 1.50, .335), (x + .40, 1.50, .335), .010, 'prop_rubber', n=8)
    for x, d, h in ((-1.88, 1.42, .22), (-1.78, 1.55, .19), (2.48, 1.46, .23), (.92, 1.52, .20)):
        tube(m, (x, d, .005), 'h', .034, h, 'shiny_singer_bottle', n=14, cap=('shiny_singer_bottle', (0, 0, 1, 1)))
        tube(m, (x, d, h), 'h', .015, .038, 'red_steel', n=10, cap=('red_steel', (0, 0, 1, 1)))
def paint():
    sign = Image.new('RGB', (512, 256), (240, 236, 224))
    n = noise(256, 512, [(48, .7), (9, .3)], seed=12); base = np.asarray(sign, 'f4') * (.88 + .16 * n[..., None]); sign = Image.fromarray(np.clip(base, 0, 255).astype('u1')); d = ImageDraw.Draw(sign)
    d.rectangle((13, 13, 499, 243), outline=(30, 32, 38), width=6)
    # Lettered a line at a time and never quite level, with a square in the corner for anybody
    # who wants to find them again. The square is made up and goes nowhere.
    for words, y, size, color, tilt, left in (('THE MEZZANINE', 30, 57, (28, 30, 40), 1.1, None), ('FIVE', 104, 92, (172, 36, 40), -1.2, 58),
                                               ('five voices, no instruments', 204, 25, (52, 54, 62), .4, 42)):
        line = Image.new('RGBA', (512, 116), (0, 0, 0, 0)); e = ImageDraw.Draw(line); f = font(size)
        e.text(((512 - e.textlength(words, font=f)) / 2 if left is None else left, 6), words, font=f, fill=color + (255,))
        sign.paste(line.rotate(tilt, resample=Image.BICUBIC), (0, y), line.rotate(tilt, resample=Image.BICUBIC))
    d = ImageDraw.Draw(sign); r = np.random.default_rng(8); d.rectangle((402, 122, 482, 202), fill=(246, 246, 242), outline=(30, 30, 30), width=3)
    for i in range(13):
        for j in range(13):
            if r.random() < .46: d.rectangle((406 + i * 6, 126 + j * 6, 411 + i * 6, 131 + j * 6), fill=(25, 25, 28))
    for x, y in ((406, 126), (462, 126), (406, 182)):
        d.rectangle((x, y, x + 18, y + 18), fill=(25, 25, 28)); d.rectangle((x + 4, y + 4, x + 14, y + 14), fill=(246, 246, 242)); d.rectangle((x + 7, y + 7, x + 11, y + 11), fill=(25, 25, 28))
    for x, y in ((38, 232), (360, 238), (496, 50), (24, 96)): d.ellipse((x - 18, y - 6, x + 18, y + 7), fill=(198, 190, 170))
    bills = Image.new('RGB', (128, 128), (158, 174, 148)); e = ImageDraw.Draw(bills)
    e.rectangle((4, 4, 124, 124), outline=(74, 98, 70), width=4); e.ellipse((42, 28, 86, 100), outline=(86, 110, 82), width=3)
    for x in range(10, 120, 7): e.line((x, 10, x - 4, 118), fill=(142, 160, 134), width=1)
    def cloth(color, seed, size=128):
        n = noise(size, size, [(24, .6), (4, .4)], seed=seed); return np.array(color, 'f4') * (.80 + .38 * n[..., None])
    def pack(color, dark, seed):
        im = Image.fromarray(np.clip(cloth(color, seed, 256) * 255, 0, 255).astype('u1')); e = ImageDraw.Draw(im)
        e.rectangle((0, 54, 256, 66), fill=dark); e.rectangle((0, 196, 256, 204), fill=dark)
        for x in range(4, 256, 7): e.ellipse((x, 58, x + 3, 62), fill=(150, 150, 145))
        e.rectangle((104, 120, 152, 148), fill=(226, 224, 214)); e.rectangle((110, 128, 146, 134), fill=(172, 36, 40))
        return im
    return {'flat_singer_sign': sign, 'soft_singer_bills': bills, 'soft_singer_cap': cloth((.58, .42, .26), 7),
            'soft_singer_card': cloth((.74, .70, .62), 9), 'soft_singer_bag': pack((.10, .13, .24), (16, 19, 32), 5),
            'soft_singer_pack': pack((.22, .26, .17), (30, 34, 24), 6), 'shiny_singer_bottle': cloth((.42, .56, .64), 3)}
def hear():
    # Five people and no instruments, in a tiled hall. A beatboxer makes the drums out of lip
    # pops, mouth cavities and breath, a bass sings an octave under the group with a real
    # fundamental, and three voices stay close enough to hear each other tune. The song is ours
    # and it has no words, only the syllables singers use when a part needs an edge. It runs at
    # a hundred beats a minute for twenty bars: the end of a build, the drop it was building to,
    # a verse, two bars with the drums out, another build, a bigger last chorus, and a quiet tag
    # that starts building again. The loop is cut inside the first build, the way you would come
    # on it in the hall, so nobody has to wait for the beginning. src/more/harmony_singers.h
    # moves them on this same bar and beat.
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    sounds.rng = np.random.default_rng(41); r = np.random.default_rng(41)
    beat, bars = .6, 20; n = secs(beat * 4 * bars); mix_ = np.zeros((n, 2))
    hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)
    def add(at, x, pan=.5):
        x = np.asarray(x, 'f8'); x = x[:, None] * np.array([2 * (1 - pan), 2 * pan]) if x.ndim == 1 else x
        i = int(round(at * SR)) % n
        while len(x): j = min(len(x), n - i); mix_[i:i + j] += x[:j]; x, i = x[j:], 0
    # Breath, sibilance and mouth noise are cut from long filtered pieces, so no two hits are the
    # same recording of one burst and none of them is white noise with an envelope on it.
    def bank(lo, hi, seconds=9): return band(r.normal(0, 1, (secs(seconds), 1)), lo, hi)[:, 0]
    air, hiss, mouth, low = bank(2600, 9500), bank(5800, 14000), bank(1200, 7500), bank(180, 1100)
    def cut(x, seconds):
        i = int(r.integers(0, len(x) - secs(seconds) - 1)); return x[i:i + secs(seconds)].copy()
    def ring(t, f, decay, how=1.): return np.sin(2 * np.pi * f * t) * np.exp(-t / decay) * how
    # The drums. A kick is a lip pop into a closed mouth: a click, a pitch that falls as the
    # cavity opens, and two short resonances, not a sine drum with a long tail. The snare is a
    # hard pf with a little body in it, hats are t and tss, and a snap is mostly one resonance.
    def kick(vel=1.):
        t = t_of(secs(.30)); f = 58 + 105 * np.exp(-t / .035) + r.normal(0, 2)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR + .7) * np.exp(-t / .085) + .42 * ring(t, 122, .070) + .18 * ring(t, 386, .026)
        pop = cut(low, .30) * np.exp(-t / .018) * 1.5 + cut(mouth, .30) * np.exp(-t / .006) * .55
        x = body * np.clip(t / .003, 0, 1) + pop
        return np.tanh(x * 1.25) / 1.25 * vel * 1.35
    def snare(vel=1., hard=1.):
        t = t_of(secs(.26))
        x = cut(mouth, .26) * (np.exp(-t / .038) + .38 * np.exp(-t / .105)) * 1.15 * hard
        x += cut(hiss, .26) * np.exp(-t / .075) * .55 + ring(t, 196 + r.normal(0, 7), .045, .38) + ring(t, 1840, .020, .13) + ring(t, 3270, .013, .08)
        return x * np.clip(t / .002, 0, 1) * vel * 1.25
    def hat(vel=1., open_=False):
        dur = .34 if open_ else .09; t = t_of(secs(dur))
        x = cut(hiss, dur) * np.exp(-t / (.11 if open_ else .020)) + ring(t, 7600, .025 if open_ else .010, .10) + ring(t, 10800, .018, .07)
        x += cut(mouth, dur) * np.exp(-t / .004) * .35          # the t in front of the sibilance
        return x * np.clip(t / .0015, 0, 1) * vel * 1.15
    def snap(vel=1.):
        t = t_of(secs(.10)); return (cut(mouth, .10) * np.exp(-t / .009) * .8 + ring(t, 1650, .018, .35) + ring(t, 2600, .010, .18)) * vel
    def breath(vel=.2, dur=.24):
        t = t_of(secs(dur)); return cut(air, dur) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * vel
    # Vowels as three formants apiece. A note moves between two of them, because nobody holds
    # one mouth shape for a whole bar, and each singer's formants sit where their head puts them.
    VOWEL = {'oo': (340, 920, 2400), 'oh': (500, 1020, 2600), 'ah': (820, 1220, 2850), 'uh': (620, 1120, 2550),
             'eh': (660, 1820, 2850), 'ee': (360, 2250, 3050), 'mm': (260, 900, 2050)}
    # pan, formants, tuning in cents, vibrato a second, vibrato in cents, how much breath
    WHO = {'bass': (.60, .87, -5, 4.6, 9, .025), 'tenor': (.58, 1.0, 8, 5.0, 17, .045),
           'alto': (.41, 1.13, -7, 5.3, 19, .055), 'lead': (.50, 1.09, 4, 5.7, 36, .075)}
    def voice(who, dur, midi, vel=1., vowel=('ah', 'ah'), onset='d', was=None, swell=0.):
        pan, head, cents, rate, deep, aspiration = WHO[who]
        lead_in = .085 if onset == 'm' else .030 if onset in 'db' else .012
        long = lead_in + dur + .14; t = t_of(secs(long)); s = t - lead_in; f0 = hz(midi)
        # Pitch: a little out, found quickly, sliding from the last note when there was one, then
        # vibrato that arrives late and a slow drift nobody is keeping track of.
        off = cents + r.normal(0, 5) - 22 * np.exp(-np.maximum(s, 0) / .055) * (s >= 0)
        if was is not None and abs(midi - was) <= 7: off = off + (was - midi) * 100 * .72 * np.exp(-np.maximum(s, 0) / .065)
        vib = deep * np.sin(2 * np.pi * rate * s + r.uniform(0, 6.3)) * np.clip((s - .20) / .55, 0, 1)
        drift = 7 * np.sin(2 * np.pi * .43 * s + r.uniform(0, 6.3)) + 4 * np.sin(2 * np.pi * 1.7 * s + r.uniform(0, 6.3))
        f = f0 * 2 ** ((off + vib + drift - 16 * np.clip((s - dur + .10) / .16, 0, 1)) / 1200)
        ph = 2 * np.pi * np.cumsum(f) / SR
        move = np.clip((s - dur * .35) / max(dur * .6, .08), 0, 1); move = move * move * (3 - 2 * move)
        def gains(name):
            form = [x * head for x in VOWEL[name]]; out = []
            for k in range(1, 44):
                if k * f0 > 10500: break
                g = .18 + sum(how * np.exp(-((k * f0 - c) / w) ** 2) for c, w, how in zip(form, (320, 520, 900), (1., .62, .30)))
                out.append(g / k ** 1.08 * (1.35 if k == 1 and who == 'bass' else 1.))
            return np.array(out)
        a, b = gains(vowel[0]), gains(vowel[1]); a /= np.sqrt((a ** 2).sum()); b /= np.sqrt((b ** 2).sum())
        x = np.zeros(len(t)); jitter = 1 + .018 * np.sin(2 * np.pi * 11.3 * s + r.uniform(0, 6.3))
        for k in range(len(a)):
            x += ((1 - move) * a[k] + move * b[k]) * np.sin((k + 1) * ph + (k + 1) * 1.31 + .4 * np.sin(k * 2.7))
        x *= jitter
        attack = .018 if onset in 'db' else .055 if onset == 'm' else .075
        env = np.clip(s / attack, 0, 1) ** .75 * np.clip((dur + .10 - s) / .15, 0, 1) ** 1.25
        env *= .70 + .30 * np.exp(-np.maximum(s, 0) / .25)      # the edge of a syllable, then the note
        if swell: env *= 1 - swell + swell * np.clip(s / max(dur, .1), 0, 1) ** 1.4
        if dur < .42: env *= .35 + .65 * np.exp(-np.maximum(s, 0) / (dur * .85))
        x = x * env + cut(air, long) * env * aspiration * (1 + 2.2 * np.exp(-np.maximum(s, 0) / .07))
        # What the mouth does before the note: a tongue burst, a lip pop, or a hum into it.
        i = secs(lead_in)
        if onset == 'd': x[max(0, i - secs(.026)):i + secs(.018)] += cut(mouth, .044) * np.exp(-t_of(secs(.044)) / .009) * .34
        elif onset == 'b':
            q = t_of(secs(.07)); x[max(0, i - secs(.030)):max(0, i - secs(.030)) + len(q)] += (ring(q, 128, .026, .55) + cut(low, .07) * np.exp(-q / .010) * .8)
        elif onset == 'm':
            q = t[:i + secs(.03)]; hum = sum(np.sin(2 * np.pi * f0 * k * q) / k ** 2.2 for k in (1, 2, 3, 4))
            x[:len(q)] += hum * np.clip(q / .035, 0, 1) * np.clip((q[-1] - q) / .035, 0, 1) * .30
        return x * vel * .50, lead_in
    def sing(who, bar, at, dur, midi, vel=1., vowel=('ah', 'ah'), onset='d', was=None, swell=0., late=0.):
        x, lead_in = voice(who, dur * beat, midi, vel, vowel, onset, was, swell)
        add((bar * 4 + at) * beat + late - lead_in, x, WHO[who][0])
    # One bar at a time: what part of the song, the bass note, tenor, alto. The last chorus puts
    # the harmony up where it can be heard over the drums instead of adding people who are not there.
    SONG = [('build', 46, 53, 62), ('drop', 39, 58, 63), ('drop', 36, 55, 60), ('drop', 44, 56, 60), ('drop', 46, 53, 62),
            ('verse', 36, 55, 60), ('verse', 44, 56, 60), ('verse', 39, 58, 63), ('verse', 46, 53, 62),
            ('break', 44, 56, 60), ('break', 41, 53, 60), ('rise', 36, 55, 60), ('build', 46, 53, 62),
            ('last', 39, 63, 67), ('last', 36, 60, 67), ('last', 44, 60, 68), ('last', 46, 62, 65),
            ('tag', 39, 58, 63), ('tag', 36, 55, 60), ('rise', 36, 55, 60)]
    drums_at, bass_late, tenor_late, alto_late = .37, .012, .026, .008
    for bar, (part, root, tenor, alto) in enumerate(SONG):
        at = bar * 4 * beat
        def drum(when, x, late=0.): add(at + when * beat + late + r.normal(0, .004), x, drums_at)
        if part in ('drop', 'last'):
            big = part == 'last'
            if bar in (1, 13): drum(0, hat(.75, open_=True))    # the open tss everybody hears land
            for when, vel in ((0, 1.), (1.75, .72), (2.5, .92), (3.5, .62 if big else .45)): drum(when, kick(vel * (1.08 if big else 1.)))
            for when in (1, 3): drum(when, snare(1.02 if big else .92), late=.011)
            for e in range(16 if big else 8):
                when = e * (4 / (16 if big else 8))
                drum(when, hat((.34 if e % 2 else .18) if big else (.42 if e % 2 else .22), open_=(when == 3.5)), late=.008 if e % 2 else 0)
            if bar in (4, 16):                                  # a fill out of the chorus, all mouth
                for e, when in enumerate((3., 3.25, 3.5, 3.75)): drum(when, snare(.45 + .16 * e, hard=.8), late=.006)
                drum(3.5, kick(.55))
        elif part == 'verse':
            for when, vel in ((0, .9), (2.5, .78), (3.5, .38)): drum(when, kick(vel))
            for when in (1, 3): drum(when, snare(.72, hard=.82), late=.014)
            for e in range(8): drum(e * .5, hat(.30 if e % 2 else .16), late=.009 if e % 2 else 0)
        elif part == 'rise':
            for when in (0, 2): drum(when, kick(.62))
            drum(3, snare(.55, hard=.8), late=.01)
            for e in range(8): drum(e * .5, hat(.14 + .025 * e))
        elif part == 'build':
            for when in range(4): drum(when, kick(.72 + .08 * when))
            for e in range(16): drum(e * .25, hat(.16 + .018 * e))
            for when in (1, 2): drum(when, snare(.7), late=.01)
            for e in range(7): drum(2.5 + e * .125, snare(.30 + .10 * e, hard=.85))  # then a breath of nothing
        elif part == 'break':
            for when in (1, 3): drum(when, snap(.5), late=.012)
        # The bass. Long notes when there is nothing to push against, and the same syncopation as
        # the kick when there is, a fifth or the octave where a bass player would go.
        if part in ('break', 'tag'):
            sing('bass', bar, 0, 4.1, root, .62, ('oo', 'oh'), 'm', late=bass_late)
        elif part == 'rise':
            for when in range(4): sing('bass', bar, when, .92, root, .72 + .07 * when, ('oo', 'uh'), 'd', late=bass_late)
        elif part == 'build':
            for e in range(7): sing('bass', bar, e * .5, .46, root, .74 + .045 * e, ('uh', 'uh'), 'd', late=bass_late)
        elif part == 'verse':
            sing('bass', bar, 0, 1.7, root, .95, ('oo', 'uh'), 'd', late=bass_late)
            sing('bass', bar, 2.5, 1.1, root + 7, .82, ('uh', 'oo'), 'd', was=root, late=bass_late)
            sing('bass', bar, 3.5, .45, root + 12, .62, ('uh', 'uh'), 'd', was=root + 7, late=bass_late)
        else:
            big = part == 'last'
            line = [(0, 1.15, root, 1.28), (1.75, .5, root, 1.05), (2.5, .85, root + 7, 1.12), (3.5, .48, root + 12, .92)]
            if big: line = [(0, .7, root, 1.34), (.75, .45, root, .98), (1.75, .5, root, 1.10), (2.5, .8, root + 7, 1.18), (3.5, .48, root + 12, 1.)]
            was = None
            for when, dur, midi, vel in line:
                sing('bass', bar, when, dur, midi, vel, ('oo', 'uh'), 'd', was=was, late=bass_late); was = midi
        # Two harmony voices. They hold the chord in the choruses, answer in the verse, and only
        # sing eighths at the start of the last chorus, where the arrangement asks for it.
        if part in ('break', 'tag'):
            pat = [(0, 4.15, .50, ('oo', 'ah'), 'm', 0.)]
        elif part == 'rise':
            pat = [(0, 4.1, .58, ('oo', 'ah'), 'm', .55)]
        elif part == 'build':
            pat = [(0, 2.0, .70, ('oh', 'ah'), 'm', .35), (2, 1.65, .86, ('ah', 'eh'), 'd', .45)]
        elif part == 'verse':
            pat = [(1, .48, .58, ('uh', 'uh'), 'b', 0.), (2.5, .48, .62, ('uh', 'oh'), 'b', 0.), (3.5, .44, .55, ('uh', 'uh'), 'd', 0.)]
        elif part == 'last' and bar < 15:
            pat = [(when, .62, .92, ('ah', 'uh'), 'd', 0.) for when in (0, .75, 1.5, 2.5, 3.5)]
        elif part == 'last':
            pat = [(0, 1.9, .88, ('ah', 'eh'), 'd', 0.), (2.5, 1.55, .92, ('ah', 'ah'), 'd', 0.)]
        else:
            pat = [(0, 1.85, .76, ('ah', 'oh'), 'd', 0.), (2.5, 1.55, .80, ('ah', 'uh'), 'd', 0.)]
        for who, midi, late in (('tenor', tenor, tenor_late), ('alto', alto, alto_late)):
            for when, dur, vel, vowel, onset, swell in pat:
                sing(who, bar, when, dur, midi, vel * (.92 if who == 'tenor' else 1.), vowel, onset, swell=swell, late=late + r.normal(0, .005))
    # The lead, mostly on top of the other two and inside the chord when the drums stop.
    # (bar, beat, beats, note, syllable)  a hook, a lower verse, then the hook up where it hurts
    LEAD = [(0,2,1,65,'m'),(0,3,.72,70,'d'),
            (1,0,1,67,'d'),(1,1,.5,70,'d'),(1,1.5,.5,72,'d'),(1,2,1.5,70,'m'),(1,3.5,.5,68,'d'),
            (2,0,1.5,67,'m'),(2,1.5,.5,65,'d'),(2,2,1,63,'d'),(2,3,.5,65,'d'),(2,3.5,.5,67,'d'),
            (3,0,1,68,'d'),(3,1,.5,70,'d'),(3,1.5,1.5,72,'m'),(3,3,.5,70,'d'),(3,3.5,.5,68,'d'),
            (4,0,1.5,70,'m'),(4,1.5,.5,74,'d'),(4,2,1,72,'d'),(4,3,1,70,'m'),
            (5,.5,.5,63,'d'),(5,1,.5,67,'d'),(5,1.5,1,65,'d'),(5,3,.5,63,'m'),
            (6,0,.5,60,'d'),(6,.5,.5,63,'d'),(6,1,1.5,68,'m'),(6,3,.5,67,'d'),
            (7,0,1,67,'d'),(7,1.5,.5,65,'d'),(7,2,.5,63,'d'),(7,2.5,1.5,65,'m'),
            (8,0,.5,62,'d'),(8,.5,.5,65,'d'),(8,1,1,70,'m'),(8,2.5,.5,68,'d'),(8,3,1,67,'m'),
            (9,0,4.1,63,'m'),(10,0,3.5,65,'m'),(10,3.5,.5,63,'d'),
            (11,2,2,67,'m'),(12,0,1,65,'d'),(12,1,.5,70,'d'),(12,2,1,74,'m'),(12,3,.72,70,'d'),
            (13,0,1,70,'d'),(13,1,.5,72,'d'),(13,1.5,1.5,75,'m'),(13,3,.5,72,'d'),(13,3.5,.5,70,'d'),
            (14,0,1.5,72,'m'),(14,1.5,.5,70,'d'),(14,2,1,67,'d'),(14,3,.5,70,'d'),(14,3.5,.5,72,'d'),
            (15,0,1.5,72,'m'),(15,1.5,.5,75,'d'),(15,2,1.5,72,'m'),(15,3.5,.5,70,'d'),
            (16,0,1,74,'d'),(16,1,.5,72,'d'),(16,1.5,1.5,70,'m'),(16,3,1,70,'m'),
            (17,0,4.1,67,'m'),(18,0,4.1,63,'m'),(19,2,2,67,'m')]
    was = None
    for bar, when, dur, midi, onset in LEAD:
        quiet = SONG[bar][0] in ('break', 'tag')
        vowel = ('oo', 'ah') if quiet else ('ah', 'eh') if dur >= 1.5 and midi >= 70 else ('ah', 'oh') if dur >= 1 else ('uh', 'ah')
        sing('lead', bar, when, dur, midi, .56 if quiet else 1.06 if SONG[bar][0] == 'last' else .90 if SONG[bar][0] == 'verse' else 1.0, vowel, onset,
             was=was, swell=.4 if SONG[bar][0] in ('rise', 'build') and dur > 1 else 0., late=r.normal(0, .006))
        was = midi
    for bar, when, pan in ((0, 3.72, .5), (9, -.35, .5), (12, 3.72, .5), (17, -.3, .45)): add((bar * 4 + when) * beat, breath(.30), pan)
    def loop_file(y, how):
        out = y[:n].copy()
        if len(y) > n: out[:len(y) - n] += y[n:]
        out = level(np.tanh(level(out, .24) * 1.05) / 1.05, how); k = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))[:, None]
        out[:k] *= w; out[-k:] *= w[::-1]; return out
    return {'harmony_close.ogg': loop_file(room(mix_, wet=.34, seconds=2.8), .075),
            'harmony_far.ogg': loop_file(shape(room(mix_, wet=1.0, seconds=4.0), low=2300), .075)}
