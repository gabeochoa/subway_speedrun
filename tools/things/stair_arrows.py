# The yellow line down the middle of a stair landing, with arrows telling people which
# side is theirs. The paint is worn through where shoes actually land, which is
# mostly not where the arrows wanted them.
FLOOR = False
def build(m):
    m.top(.006, -.75, .75, -1.1, 1.1, 'decal_stair_arrows', (0, 0, 1, 1))
    return []

def paint():
    W, H = 256, 512; r = np.random.default_rng(19)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    yellow = (216, 172, 34, 255)
    for y in range(6, H, 64):                     # a dashed centre line
        d.rectangle((W / 2 - 5, y, W / 2 + 5, y + 38), fill=yellow)
    def arrow(cx, cy, up):
        s = 1 if up else -1
        d.rectangle((cx - 7, cy - s * 12, cx + 7, cy + s * 58) if s > 0 else (cx - 7, cy + s * 58, cx + 7, cy - s * 12), fill=yellow)
        d.polygon([(cx - 30, cy - s * 12), (cx + 30, cy - s * 12), (cx, cy - s * 62)], fill=yellow)
    arrow(W * .26, 150, True); arrow(W * .74, 360, False)
    arrow(W * .26, 440, True); arrow(W * .74, 70, False)
    a = np.asarray(img).astype('f4')
    n1 = noise(H, W, [(90, 1), (30, .8), (10, .6)], 20)
    n2 = noise(H, W, [(8, 1), (4, .8)], 21)
    yy, xx = np.mgrid[0:H, 0:W].astype('f4')
    # worn through in two lanes, and chipped everywhere else
    lanes = np.exp(-((xx / W - .26) / .16) ** 2) + np.exp(-((xx / W - .74) / .16) ** 2)
    a[..., 3] *= np.clip(1.05 - lanes * .72 * np.clip(n1 * 1.6 - .25, 0, 1), .08, 1) * np.clip(n2 * 2.1 - .3, 0, 1)
    a[..., :3] *= (.74 + .30 * n1)[..., None]
    return {'decal_stair_arrows': a / 255}
