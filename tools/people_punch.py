# The same people throwing one punch, baked the way their playing poses are.
#   /usr/bin/python3 tools/people_punch.py
# The rigged bodies are not in this repo, so this starts from the packed idle body and finds
# the arms the honest way: they are the points the playing frames move. Two bones a side,
# elbow solved from the wrist, shoulders twisting with the swing. Eight frames: annoyed,
# ready, wound up, swinging, contact, follow through, recovering, and back to standing.
import glob, os, struct
import numpy as np

# right wrist, left wrist, shoulder twist (radians, right shoulder back is negative), lean
POSES = [
    ((-0.30, 1.02, 0.14), (0.30, 0.98, 0.08), 0.00, 0.00),    # annoyed: hands up, square on
    ((-0.26, 1.28, 0.16), (0.20, 1.24, 0.26), -0.18, 0.01),   # ready, guard up
    ((-0.25, 1.50, 0.02), (0.17, 1.34, 0.32), -0.46, -0.02),  # wound up: fist at the cheek, shoulder back, left hand in front
    ((-0.10, 1.44, 0.38), (0.20, 1.24, 0.24), 0.02, 0.05),    # swinging
    ((0.00, 1.40, 0.72), (0.22, 1.14, 0.16), 0.36, 0.11),     # contact, fist in the middle and a little high
    ((0.00, 1.40, 0.72), (0.22, 1.14, 0.16), 0.36, 0.11),     # it stays there
    ((-0.26, 0.92, 0.10), (0.27, 0.94, 0.06), 0.04, 0.01),    # the arm drops
    (None, None, 0.00, 0.00),                                  # standing again
    # shove, both hands
    ((-0.26,1.22,0.12),(0.26,1.22,0.12),0,-0.03),
    ((-0.20,1.30,0.38),(0.20,1.30,0.38),0,0.05),
    ((-0.16,1.32,0.68),(0.16,1.32,0.68),0,0.10),
    ((-0.16,1.32,0.68),(0.16,1.32,0.68),0,0.10),
    ((-0.27,0.95,0.08),(0.27,0.95,0.08),0,0.01),
    (None,None,0,0),
]
# following and yelling, laid over walking
FOLLOW=[((-.30,1.62,.20),None,0,.03),((-.34,1.50,.28),None,0,.03)]*4

def octahedral(n):
    n = n / (np.abs(n).sum(-1, keepdims=True) + 1e-9); x, y = n[..., 0].copy(), n[..., 1].copy(); under = n[..., 2] < 0
    x[under], y[under] = (1 - np.abs(y[under])) * np.where(x[under] >= 0, 1, -1), (1 - np.abs(n[under, 0])) * np.where(y[under] >= 0, 1, -1)
    q = lambda v: np.clip(np.floor((v * .5 + .5) * 255 + .5), 0, 255).astype('u2'); return q(x) | q(y) << 8

def unfold(v):
    f = np.stack([(v & 255) / 255. * 2 - 1, (v >> 8) / 255. * 2 - 1], -1)
    n = np.c_[f, 1 - np.abs(f).sum(-1)]; t = np.maximum(-n[:, 2], 0)
    n[:, :2] += np.where(n[:, :2] >= 0, -t[:, None], t[:, None])
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)

def rotation(a, b):
    if np.linalg.norm(a) < 1e-8 or np.linalg.norm(b) < 1e-8: return np.eye(3)
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v = np.cross(a, b); c = float(a @ b)
    if np.linalg.norm(v) < 1e-6 or c < -.90: return np.eye(3) if c > 0 else -np.eye(3)
    x = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + x + x @ x / (1 + c)

def elbow(s, goal, a, b, pole):
    a, b = max(a,.15), max(b,.15)
    d = min(max(np.linalg.norm(goal - s), abs(a - b) + .02), a + b - .012)
    goal = s + (goal - s) / max(np.linalg.norm(goal - s),1e-9) * d
    along = (a*a - b*b + d*d) / (2*d); out = max(a*a - along*along, 0) ** .5
    axis = (goal - s) / d; bend = pole - axis * (pole @ axis); bend = bend / np.linalg.norm(bend) if np.linalg.norm(bend) > 1e-8 else np.array([0.,-1.,0.])
    return s + axis * along + bend * out, goal

for path in sorted(glob.glob('resources/people/*.person')):
    name = os.path.basename(path)[:-7]
    raw = open(path, 'rb').read(); _, count, order, walk, idle, lods = struct.unpack('<6I', raw[:24]); g = np.frombuffer(raw, 'f4', 9, 24)
    heads = np.frombuffer(raw, 'f4', (walk + idle) * 3, 60 + lods * 12).reshape(-1, 3)
    at = 60 + lods * 12 + (walk + idle) * 12 + count * 8 + order * 2
    packed = np.frombuffer(raw, 'u2', count * (walk + idle) * 4, at).reshape(walk + idle, count, 4)
    P = (packed[walk, :, :3] / 65535. * g[6:9] + g[3:6]).astype('f8'); N = unfold(packed[walk, :, 3].astype('i8'))
    r = open(f'resources/people/{name}.playing', 'rb').read(); _, c, n = struct.unpack('<3I', r[:12]); box = np.frombuffer(r, 'f4', 6, 12)
    q = np.frombuffer(r, 'u2', c * n * 4, 36 + n * 12).reshape(n, c, 4); Q = q[:10, :, :3] / 65535. * box[3:] + box[:3]
    moved = np.linalg.norm(Q - P, axis=2).max(0)
    frames, facing, out_heads = [], [], []
    all_poses=POSES+FOLLOW
    for pose_i, (right, left, twist, lean) in enumerate(all_poses):
        if pose_i>=len(POSES):
            src=(pose_i-len(POSES))*3; P=(packed[src,:,:3]/65535.*g[6:9]+g[3:6]).astype('f8'); N=unfold(packed[src,:,3].astype('i8'))
        p, nn = P.copy(), N.copy()
        if right is not None:
            arms = []
            for side, goal in (((-1, right), (1, left)) if left is not None else ((-1, right),)):
                m = (moved > .08) & (P[:, 0] * side > .10) & (P[:, 1] > .65) & (P[:, 1] < 1.55)
                arms.append(m)
                top = m & (P[:, 1] > 1.20); s = np.array([P[top, 0].mean() if top.sum() else side * .18, 1.42, 0.0])
                mid = m & (P[:, 1] > 1.02) & (P[:, 1] < 1.12); e0 = P[mid].mean(0) if mid.sum() else np.array([side * .24, 1.07, 0.0])
                low = m & (P[:, 1] > .78) & (P[:, 1] < .88); w0 = P[low].mean(0) if low.sum() else np.array([side * .25, .83, .04])
                # the shoulder travels with the twist, the wrist is where the pose says
                a0 = twist; s2 = np.array([s[0] * np.cos(a0), s[1], -s[0] * np.sin(a0) + lean * .4])
                e, goal = elbow(s2, np.array(goal, 'f8'), np.linalg.norm(e0 - s), np.linalg.norm(w0 - e0), np.array([side * .7, -1.0, -.25]))
                for mask, j0, j1, d0, d1 in ((m & (P[:, 1] >= 1.07), s, s2, e0 - s, e - s2), (m & (P[:, 1] < 1.07), e0, e, w0 - e0, goal - e)):
                    R = rotation(d0, d1)
                    p[mask] = j1 + (P[mask] - j0) @ R.T; nn[mask] = N[mask] @ R.T
                # soften the elbow seam
                seam = m & (P[:, 1] > 1.00) & (P[:, 1] < 1.14)
                if seam.sum():
                    k = ((P[seam, 1] - 1.00) / .14)[:, None]
                    R1, R2 = rotation(e0 - s, e - s2), rotation(w0 - e0, goal - e)
                    p[seam] = (1 - k) * (e + (P[seam] - e0) @ R2.T) + k * (s2 + (P[seam] - s) @ R1.T)
                if side < 0 and 1 <= pose_i <= 6:
                    # a closed fist, not a wave: fingers roll in around the knuckle line in
                    # three steps towards the palm, and the whole hand shortens into them
                    hand = m & (P[:, 1] < .90)
                    if hand.sum():
                        knuckle = goal + (goal - e) / max(np.linalg.norm(goal - e), 1e-9) * .055
                        depth = np.clip((.90 - P[hand, 1]) / .16, 0, 1)[:, None]
                        steps = np.floor(depth * 3) / 3
                        p[hand] = knuckle + (p[hand] - knuckle) * (1 - .82 * steps - .10 * depth)
            rest = ~arms[0] if len(arms)==1 else ~(arms[0] | arms[1])
            weight = np.clip((P[:, 1] - .95) / .45, 0, 1) ** 1.5
            for mask in (rest,):
                a = twist * weight[mask]; co, si = np.cos(a), np.sin(a)
                x, z = P[mask, 0].copy(), P[mask, 2].copy()
                p[mask, 0] = x * co + z * si; p[mask, 2] = -x * si + z * co + lean * weight[mask]
                x, z = N[mask, 0].copy(), N[mask, 2].copy(); nn[mask, 0] = x * co + z * si; nn[mask, 2] = -x * si + z * co
        p=np.nan_to_num(p,nan=0.0,posinf=0.0,neginf=0.0); nn=np.nan_to_num(nn,nan=0.0,posinf=0.0,neginf=0.0)
        frames.append(p); facing.append(nn); out_heads.append(heads[walk] + [0, 0, lean])
    A, B = np.stack(frames), np.stack(facing); lo, hi = A.reshape(-1, 3).min(0), A.reshape(-1, 3).max(0)
    motion = np.empty(A.shape[:2] + (4,), 'u2'); motion[..., :3] = np.clip(np.floor((A - lo) / (hi - lo) * 65535 + .5), 0, 65535); motion[..., 3] = octahedral(B)
    with open(f'resources/people/{name}.punch', 'wb') as f:
        f.write(struct.pack('<3I6f', 0x314e5550, count, len(frames), *lo, *(hi - lo))); f.write(np.stack(out_heads).astype('f4').tobytes()); f.write(motion.tobytes())
    print('PUNCH', name, count, flush=True)
