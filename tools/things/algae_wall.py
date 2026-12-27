# The one corner that is always wet has gone green. Algae in the grout first, then
# across the glaze low down, with the damp still dark behind it.
FLOOR = False
def piece(k):
    def build(m):
        m.front(-.004, -.7, .7, 0, 2.2, 'decal_algae_wall', (k / 2, 0, (k + 1) / 2, 1))
        return []
    return build
PIECES = {f'algae_wall_{c}': piece(i) for i, c in enumerate('ab')}

def paint():
    H, W = 512, 256
    z = (1 - (np.arange(H) + .5) / H) * 2.2; x = ((np.arange(W) + .5) / W - .5) * 1.4
    Z, X = z[:, None], x[None, :]
    row = np.floor(Z / .1017); dh = np.abs(Z / .1017 - np.round(Z / .1017)) * .1017
    jo = np.where(row % 2, .15, 0.); dv = np.abs((X - jo) / .30 - np.round((X - jo) / .30)) * .30
    grout = np.clip(np.exp(-(dh / .006) ** 2) + np.exp(-(dv / .006) ** 2), 0, 1)
    def one(seed, cx):
        r = np.random.default_rng(seed)
        n1 = noise(H, W, [(110, 1), (40, .8), (13, .6)], seed)
        n2 = noise(H, W, [(12, 1), (5, .8)], seed + 1)
        damp = np.exp(-np.abs((X - cx) / .62) ** 2.4) * np.clip((.80 - Z) / .50, 0, 1) ** .8
        damp = np.clip(damp * (.6 + .65 * n1), 0, 1)
        green = np.clip(damp * np.clip((.58 - Z) / .38, 0, 1) * (.35 + .9 * n1) + .65 * grout * damp, 0, 1)
        out = np.zeros((H, W, 4), 'f4')
        out[..., :3] = np.array((.22, .21, .17))
        out[..., 3] = damp * .36
        c = np.array((.23, .27, .20))[None, None] * (.7 + .5 * n2 + .2 * n1)[..., None]
        c += np.array((.06, .08, .02)) * np.clip(n2 * 2.2 - 1.4, 0, 1)[..., None]
        k = np.clip(green * 1.25, 0, 1)[..., None]
        out[..., :3] = out[..., :3] * (1 - k) + c * k
        out[..., 3] = np.maximum(out[..., 3], green * .80)
        return out
    return {'decal_algae_wall': np.hstack([one(11, -.08), one(29, .12)])}
