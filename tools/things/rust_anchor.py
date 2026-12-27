# Plates where something used to be bolted to the wall, and the rust that has run down
# from them ever since. The rust is darkest right under the plate, spreads into a thin
# veil, and gives out. It is never an even stripe, and no two of them run the same length.
FLOOR = False
# Placements sit on a tile joint, so the grout painted here is the grout that is really there.
def piece(k, px):
    def build(m):
        m.front(-.003, -.28, .28, 0, 2.86, 'decal_rust_anchor', (k / 4, 0, (k + 1) / 4, 1))
        m.box(px - .080, px + .080, -.022, 0, 2.00, 2.10, 'iron')          # the plate that stayed
        for b in (-.042, .042):                                            # and its two bolts
            tube(m, (px + b, -.022, 2.05), 'd', .013, -.012, 'dark', 8)
        return []
    return build
PIECES = {f'rust_anchor_{c}': piece(i, px) for i, (c, px) in enumerate(zip('abcd', (-.02, .05, -.06, .01)))}

def paint():
    H, W = 512, 128
    z = (1 - (np.arange(H) + .5) / H) * 2.86; x = ((np.arange(W) + .5) / W - .5) * .56
    Z, X = z[:, None], x[None, :]
    row = np.floor(Z / .1017); dh = np.abs(Z / .1017 - np.round(Z / .1017)) * .1017
    jo = np.where(row % 2, .15, 0.); dv = np.abs((X - jo) / .30 - np.round((X - jo) / .30)) * .30
    grout = np.clip(np.exp(-(dh / .007) ** 2) + np.exp(-(dv / .007) ** 2) * np.clip(dh / .02, 0, 1), 0, 1)
    grout *= (Z > .17) & ~((Z > 2.24) & (Z < 2.56))
    def run(seed, px, ends, strength, spread):
        r = np.random.default_rng(seed); v = np.clip(2.05 - Z, 0, 9)      # metres below the plate
        E = np.zeros((H, W), 'f4')
        for b, k in ((-.042, 1.), (.042, .8)):                             # one run from each bolt
            path = px + b + .006 * np.sin(v * 1.7 + seed + b * 40) * np.clip(v, 0, 1)
            width = (.016 + spread * np.clip(v / 1.1, 0, 1)) * np.clip((Z - ends) / .3, .5, 1)
            fade = np.clip((Z - ends) / .5, 0, 1) ** .8 * np.exp(-v / 1.35)
            E = np.maximum(E, k * fade * np.exp(-np.abs((X - path) / width) ** 2.4))
        halo = np.exp(-np.abs((X - px) / (.16 + .05 * np.clip(v, 0, 1))) ** 2) * np.exp(-v / .8) * np.clip((Z - ends + .3) / .5, 0, 1)
        n1 = noise(H, W, [(70, 1), (26, .7), (9, .5)], seed + 1)
        grain = np.asarray(Image.fromarray(r.random((300, 90)).astype('f4')).resize((W, H), Image.BICUBIC))
        streak = np.asarray(Image.fromarray(r.random((30, 46)).astype('f4')).resize((W, H), Image.BICUBIC))
        E = np.clip((E * (.72 + .45 * n1) * (.75 + .42 * streak) + .30 * halo * n1), 0, 1.2)
        E *= (Z < 2.07)
        pits = np.clip(grain * 2.4 - 1.45, 0, 1) * np.clip(E * 1.4, 0, 1)
        a = np.clip(strength * (.78 * np.clip(E, 0, 1) ** 1.15 + .18 * pits + .30 * grout * np.clip(E * 1.5, 0, 1)), 0, .88)
        pale, deep = np.array((.58, .31, .14)), np.array((.30, .13, .06))
        k = np.clip(E * 1.35 + pits * .5, 0, 1)[..., None]
        c = (pale * (1 - k) + deep * k) * (.9 + .18 * grain)[..., None]
        return np.dstack([c, a]).astype('f4')
    kinds = [(7, -.02, .35, 1.0, .060), (19, .05, 1.30, .78, .040),
             (31, -.06, .80, .92, .072), (43, .01, 1.55, .64, .032)]
    return {'decal_rust_anchor': np.hstack([run(*k) for k in kinds])}
