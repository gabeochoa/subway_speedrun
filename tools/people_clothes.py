# Says which points of a body are its top, its trousers, its shoes and its hair, so that the game can dye them.
#   python3 tools/people_clothes.py PHOTOS PEOPLE NAME...      after pack_people.  Reads PEOPLE/NAME.person and PHOTOS/NAME, writes PEOPLE/NAME.clothes
# Pieces of a photo that hang together are one piece of cloth, and the face says what color this person's skin is.
import glob, os, struct, sys
import numpy as np
KEEP, TOP, BOTTOM, SHOES, SUIT, HAIR, TIGHTS, CLOSED, ALWAYS, LEFT_ARM, RIGHT_ARM, COVER = 0, 1, 2, 3, 4, 5, 6, 7, 8, 16, 32, 64   # COVER is bare skin that gets cloth over it in December, dyed like the piece it goes on from. Whoever has some always wears that piece dyed. Hands and faces stay skin. The arms are sleeves and hands. A phone goes in the right one
DRESSES = {'Female_Adult_06', 'Female_Adult_11'}         # one piece from the shoulders down
BOOTS = {'Female_Adult_04': .345, 'Female_Adult_05': .13, 'Female_Adult_07': .33, 'Female_Adult_11': 1, 'Female_Adult_14': .21, 'Female_Adult_15': .38}   # leather up to here, which never gets dyed
SKIN_COLORED = {'Male_Adult_02', 'Female_Adult_06'}      # clothes as light and warm as skin, but clothes
CLOTH_BELT = {'Female_Adult_14'}  # the belt of the cardigan is made of the cardigan
DARK_TIGHTS = {'Business_Female_03', 'Female_Adult_11'}  # a skirt suit and a short dress in December
SHOES_CLOSED = {'Female_Adult_10': .16, 'Male_Adult_15': .14, 'Male_Adult_19': .16}  # pieces that end below here are the feet. The scans wore sandals; the feet themselves are shoe shaped, so they are closed dark shoes here
UNDYED = {'Female_Adult_10', 'Male_Adult_15', 'Male_Adult_19', 'Police_Male_03', 'Police_Male_07', 'Construction_Female_01', 'Construction_Male_07'}  # one whole garment, or a uniform: dyeing the top and the rest apart would take it to pieces
HAND = .165  # metres from the tip of a hanging hand to the wrist
def photo_of(folder, what, size):
    from PIL import Image
    named = open(glob.glob(f'{folder}/*.fbx')[0], 'rb').read() if glob.glob(f'{folder}/*.fbx') else b''   # some folders hold somebody else's photos too
    files = [f for f in glob.glob(f'{folder}/*{what}*color.tga') or glob.glob(f'{folder}/*_color.tga') if not named or os.path.basename(f).encode() in named]
    return (np.asarray(Image.open(min(files, key=len)).convert('RGB').resize((size, size))) / 255.) ** 2.2
def person(path):
    b = open(path, 'rb').read(); _, points, order, walk, idle, lods = struct.unpack('<6I', b[:24]); g = np.frombuffer(b, 'f4', 9, 24); at = 60
    lod = np.frombuffer(b, 'u4', lods * 3, at).reshape(-1, 3); at += lods * 12 + (walk + idle) * 12
    skin = np.frombuffer(b, 'u2', points * 4, at).reshape(-1, 4) / 65535.; at += points * 8; idx = np.frombuffer(b, 'u2', order, at).astype(int); at += order * 2; move = np.frombuffer(b, 'u2', points * (walk + idle) * 4, at).reshape(walk + idle, points, 4)
    return skin, idx[lod[0, 0]:lod[0, 0] + lod[0, 1]].reshape(-1, 3), move[..., :3] / 65535. * g[6:9] + g[3:6], walk
def pieces(points, tri):
    up = list(range(points))
    def find(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for a, b, c in tri: up[find(b)] = find(a); up[find(c)] = find(a)
    return np.array([find(i) for i in range(points)])
def like_skin(c, tone):
    n = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-6); step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    return step(.95, .98, (n(c) * n(tone)).sum(-1)) * step(.18, .4, c.mean(-1) / tone.mean())
def clothes(name, photos, people):
    skin, tri, pos, walk = person(f'{people}/{name}.person'); photo = photo_of(f'{photos}/{name}', 'body', 1024); body = tri[skin[tri[:, 0], 3] < .2]; piece = pieces(len(skin), body)
    uv = skin[:, :2] * (1.5, 1); mid = uv[body]; e, f = mid[:, 1] - mid[:, 0], mid[:, 2] - mid[:, 0]; size = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]); w = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, .5), (.5, 2, 2), (2, .5, 2)]); w = w / w.sum(1, keepdims=True)
    spots = np.einsum('kj,tjc->tkc', w, mid); q = np.clip((spots * 1024).astype(int), 0, 1023); color = photo[q[..., 1], q[..., 0]]; mine = piece[body[:, 0]]; stand = pos[walk]; out = np.zeros(len(skin), 'u1'); found = []
    for p in np.unique(mine):
        t = mine == p; v = np.unique(body[t]); found.append((len(v), p, v, (color[t].mean(1) * size[t, None]).sum(0) / (size[t].sum() + 1e-12), t))
    head = np.flatnonzero((skin[:, 3] > .2) & (skin[:, 3] < .5)); h = stand[head]; looks = np.zeros((len(head), 3)); tone = np.array([.3, .2, .15])   # somebody with one photo and no face in it keeps the tone nobody sees
    if len(head):
        face = head[(h[:, 1] > h[:, 1].max() - .20) & (h[:, 1] < h[:, 1].max() - .13) & (h[:, 2] > np.median(h[:, 2]) + .03)]
        q = np.clip(((skin[head, :2] - (2 / 3, 0)) * (3, 2) * 128).astype(int), 0, 127); looks = photo_of(f'{photos}/{name}', 'head', 128)[q[:, 1], q[:, 0]]; tone = np.median(looks[np.isin(head, face)], 0) if len(face) else tone   # a scarf can leave too little face to find
    light = {TOP: [], BOTTOM: [], SHOES: []}
    for n, p, v, c, t in found:
        y = stand[v, 1]; x = pos[0, v, 0]; arm = 0 if y.mean() < .7 else LEFT_ARM if x.min() > .08 else RIGHT_ARM if x.max() < -.08 else 0; bare = (like_skin(color[t], tone).mean(1) * size[t]).sum() / (size[t].sum() + 1e-12); small = np.ptp(stand[v], 0).max() < .3
        bare = 0 if name in SKIN_COLORED and not (small and n > 100) else bare
        kind = KEEP if bare > .8 or n < 12 else SHOES if y.max() < .42 and y.mean() < .22 else BOTTOM if y.mean() < .88 else KEEP if np.ptp(y) < .12 and .85 < y.mean() < 1.12 else TOP
        if name in DRESSES and kind == BOTTOM and y.max() > .8: kind = TOP
        if name.startswith('Business') and name != 'Business_Male_07': kind = SUIT if kind in (TOP, BOTTOM) and c.mean() < .12 else KEEP
        if name in DARK_TIGHTS and bare > .5 and y.max() < .9 and not arm: kind = TIGHTS
        if y.max() <= SHOES_CLOSED.get(name, 0): kind = CLOSED
        if kind in light or kind == SUIT: light[TOP if kind == SUIT else kind].append((c.mean(), size[t].sum()))
        if kind == KEEP and n >= 12 and (np.ptp(y) > HAND + .05 or y.min() > .97 if arm else y.max() > .2) and (bare > .8 or (arm and not name.startswith('Business') and y.min() > HAND + .8)):
            kind = np.where(y < y.min() + HAND, KEEP, TOP + COVER) if arm and y.min() < .8 else TIGHTS if y.mean() < .88 else TOP + COVER   # short sleeves and bare necks, and dark tights under a skirt or shorts
        elif kind == KEEP and n >= 20 and bare > .45 and .02 < y.min() and y.max() < .2: kind = CLOSED   # feet in open shoes
        if name in CLOTH_BELT and kind == KEEP and not arm and .85 < y.mean() < 1.2: kind = TOP
        boots = BOOTS.get(name, 0); leather = y.max() < boots + .06 or (y < boots if boots > .9 else False)   # a boot is a piece of its own, and trousers go into it in one color
        out[v] = arm + np.where(leather & (np.asarray(kind) < TIGHTS), KEEP, kind)
    # whatever on the head is closer to the color on top of it than to the face is hair, or a hat
    crown = np.median(looks[h[:, 1] > h[:, 1].max() - .05], 0) if len(head) else tone; far = lambda a: np.abs(np.log(looks + .004) - np.log(a + .004)).sum(1); cards = skin[:, 3] > .5
    if len(head) and np.abs(np.log(crown + .004) - np.log(tone + .004)).sum() > 1: out[head[far(crown) < far(tone)]] = HAIR; out[cards] = HAIR
    if name in UNDYED: out = np.where(out % 8 == CLOSED, out, out & (LEFT_ARM | RIGHT_ARM))
    if (out >= COVER).any(): out[out % 8 == TOP] |= ALWAYS
    hand = np.zeros(len(skin), bool)
    for side in (LEFT_ARM, RIGHT_ARM): a = (out & side) > 0; hand |= a & (stand[:, 1] < (stand[a, 1].min() if a.any() else 0) + .10)
    assert not (out[hand] % 8).any() and hand.sum() > 400, f'{name} would get colored hands'
    mean = [float(np.average([a for a, _ in light[k]], weights=[b for _, b in light[k]])) if light[k] else .1 for k in (TOP, BOTTOM, SHOES)] + [float(crown.mean())]
    with open(f'{people}/{name}.clothes', 'wb') as f: f.write(struct.pack('<2I7f', 0x31444c43, len(skin), *tone, *mean)); f.write(out.tobytes())
    return out, tone, mean, skin, tri, pos, walk, photo
if __name__ == '__main__':
    for n in sys.argv[3:]: out, tone, mean, *_ = clothes(n, sys.argv[1], sys.argv[2]); print(f'{n:20} skin {tone.round(2)}  top, trousers, shoes and hair {np.round(mean, 3)}  points {[int((out % 8 == k).sum()) for k in range(8)]}')
