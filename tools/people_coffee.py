# The same people carrying a coffee, baked the way their playing poses are.
#   /usr/bin/python3 tools/people_coffee.py
# One elbow bends, and then the hand closes: the cup stands in the hollow of the palm, each
# finger is laid round the front of it by its own length, and the thumb lies along the back.
# Nothing is stretched onto the cup, so a finger stays a finger. Arms only, over eight walk
# frames and standing, so the legs keep walking.
import glob, os, struct
import numpy as np

# right wrist, left wrist, shoulder twist (radians, right shoulder back is negative), lean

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

R, EPS, THUMB, FW = .039, .0005, 62, .022   # the cup at its sleeve, a hair of air, how far the thumb swings, where the fingers part
CUP = np.array([-.155, .285])               # where the middle of the cup is on everybody (src/more/coffee_cups.h)
def smooth(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def parts(Q,T,keep):
    """connected pieces of the points in keep, welded by place"""
    key={}; weld=np.array([key.setdefault(tuple(np.round(q,4)),len(key)) for q in Q]); par=list(range(len(key)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for t in T:
        k=[j for j in t if keep[j]]
        for j in k[1:]: par[f(weld[j])]=f(weld[k[0]])
    return np.array([f(weld[i]) if keep[i] else -1 for i in range(len(Q))])
def wrap(Q,T,r=R):
    wr=Q[(Q[:,2]>.19)&(Q[:,2]<.225)][:,[0,2]].mean(0); kn=Q[(Q[:,2]>.26)&(Q[:,2]<.275)][:,[0,2]].mean(0); a=kn-wr; a/=np.linalg.norm(a); v=np.array([a[1],-a[0]])
    X=Q[:,[0,2]]-wr; u,w,y=X@a,X@v,Q[:,1]; uk=.54*u.max(); top=y[u>uk*.5].max()
    tm=np.zeros(len(Q),bool); thumb=[]
    for cut in (.54,.50,.46,.58,.42,.62,.38,.35):     # the thumb is the short piece on top, wherever the web between it and the finger ends
        lab=parts(Q,T,u>cut*u.max()); comp=[(lab==c) for c in np.unique(lab[lab>=0]) if (lab==c).sum()>=6]
        thumb=[c for c in comp if u[c].max()<u.max()*.80 and y[c].mean()>top-.035 and u[c].max()<max(u[o].max() for o in comp)-.02]
        if thumb: break
    for c in thumb:
        tm|=c; root=c&(u<u[c].min()+.015); tm|=(u>uk)&(u<=u[c].min()+.002)&(y>y[root].min()-.002)   # and its root, down to where the fingers start
    fingers=(u>uk)&~tm; pal=(np.abs(u-uk)<.012)&~tm&(y<top-.03); W0=np.quantile(w[pal],.97)
    cu,cw=uk,W0+r+EPS; U,V,N=u.copy(),w.copy(),np.zeros(len(Q))
    L=parts(Q,T,(u>uk+FW)&~tm); big=[c for c in np.unique(L[L>=0]) if (L==c).sum()>=8]
    ym=np.array([np.average(y[L==c]) for c in big]); near=np.array([c for c in big])
    # the roots, and crumbs, go with the finger whose height they have
    yat=lambda c,uq: np.interp(uq,*map(np.array,zip(*sorted((u[L==c].min()+k*(u[L==c].max()-u[L==c].min())/4, np.median(y[(L==c)&(np.abs(u-(u[L==c].min()+k*(u[L==c].max()-u[L==c].min())/4))<.012)])) for k in range(5)))))
    YA=np.stack([yat(c,u) for c in big]); own=near[np.abs(YA-y).argmin(0)]; L=np.where(fingers,np.where(np.isin(L,big),L,own),-1)
    for c in np.unique(L[L>=0]):
        m=L==c; uu=u[m]-uk; A=np.c_[np.ones(m.sum()),uu,uu**2]; wt=np.ones(m.sum())
        for _ in range(40):      # the finger's inner side: a curve nearly all its points lie under
            k=np.linalg.lstsq(A*wt[:,None]**.5,w[m]*wt**.5,rcond=None)[0] if m.sum()>6 else np.array([w[m].max(),0,0]); wt=np.where(w[m]>A@k,30.,1.)
        inn=A@k; inn=inn+(W0-k[0])*(1-smooth(uu/.03)); t=np.maximum(inn-w[m],-.001); th=uu/(r+.007); rad=r+EPS+t
        U[m],V[m],N[m]=cu+rad*np.sin(th),cw-rad*np.cos(th),th
    # the thumb swings out at its root and lies along the near side of the cup
    ub=.20*u.max(); hi=smooth((y-(top-.042))/.022); hi=np.maximum(hi,tm*smooth((u-uk+.01)/.015)); far=(u>ub)&(tm|(u<u.max()*.72)&(hi>0)&~fingers); phi=np.radians(THUMB); Rb=.030
    uu=np.maximum(u-ub,0); th=np.minimum(uu/Rb,phi)*hi; s=np.maximum(uu-Rb*phi,0); z0=w-.012
    bu=ub+Rb*np.sin(th)-z0*np.sin(th)+s*np.cos(th); bw=.012+Rb*(1-np.cos(th))+z0*np.cos(th)+s*np.sin(th); hm=far; U[hm]=u[hm]*(1-hi[hm])+bu[hm]*hi[hm]; V[hm]=w[hm]*(1-hi[hm])+bw[hm]*hi[hm]; N[hm]=th[hm]
    d=np.hypot(U-cu,V-cw); ins=(d<r)&(u>ub*.5)   # whatever still pokes in is laid on the cup
    s=np.where(ins,(r)/np.maximum(d,1e-6),1); U,V=cu+(U-cu)*s,cw+(V-cw)*s
    out=Q.copy(); xz=wr+U[:,None]*a+V[:,None]*v; out[:,0],out[:,2]=xz[:,0],xz[:,1]; C=wr+cu*a+cw*v
    return out,C,N,dict(fingers=len(np.unique(L[L>=0])),thumb=len(thumb),inside=float((r-d[ins]).max() if ins.any() else 0),ins=int(ins.sum()))

for path in sorted(glob.glob('resources/people/*.person')):
    name = os.path.basename(path)[:-7]
    raw = open(path, 'rb').read(); _, count, order, walk, idle, lods = struct.unpack('<6I', raw[:24]); g = np.frombuffer(raw, 'f4', 9, 24)
    heads = np.frombuffer(raw, 'f4', (walk + idle) * 3, 60 + lods * 12).reshape(-1, 3)
    worn = open(f'resources/people/{name}.clothes', 'rb').read(); wears = np.frombuffer(worn, 'u1', count, 36).astype(int)
    at = 60 + lods * 12 + (walk + idle) * 12 + count * 8 + order * 2
    packed = np.frombuffer(raw, 'u2', count * (walk + idle) * 4, at).reshape(walk + idle, count, 4)
    BASE = (packed[walk, :, :3] / 65535. * g[6:9] + g[3:6]).astype('f8')
    r = open(f'resources/people/{name}.playing', 'rb').read(); _, c, n = struct.unpack('<3I', r[:12]); box = np.frombuffer(r, 'f4', 6, 12)
    q = np.frombuffer(r, 'u2', c * n * 4, 36 + n * 12).reshape(n, c, 4); Q = q[:10, :, :3] / 65535. * box[3:] + box[:3]
    moved = np.linalg.norm(Q - BASE, axis=2).max(0)
    frames, facing, out_heads, arm_mask = [], [], [], None
    lodn = np.frombuffer(raw, 'u4', lods * 3, 60).reshape(-1, 3)[0]; T = np.frombuffer(raw, 'u2', order, at - order * 2)[lodn[0]:lodn[0] + lodn[1]].reshape(-1, 3).astype(int)
    still = (packed[walk, :, :3] / 65535. * g[6:9] + g[3:6]).astype('f8'); wrist, held = np.array([-.20, 1.14, .27]), None
    for pose_i, source in enumerate([walk] * 4 + list(range(0, walk, 3)) + [walk]):   # four goes at standing first, to put the cup where it belongs
        P = (packed[source, :, :3] / 65535. * g[6:9] + g[3:6]).astype('f8'); N = unfold(packed[source, :, 3].astype('i8'))
        right, left, twist, lean = tuple(wrist), None, 0.0, 0.0
        p, nn = P.copy(), N.copy()
        if right is not None:
            arms = []
            for side, goal in ((-1, right),):
                m = (wears & 48) == 32  # the scan itself tags the right arm, sleeve and all
                arms.append(m)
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
            arm_mask = m = arms[0]; low = 1 - np.clip((still[m, 1] - 1.00) / .14, 0, 1)[:, None]
            if pose_i < 4:
                pos = np.full(count, -1); pos[np.where(m)[0]] = np.arange(m.sum()); tt = pos[T]; O, C, turn, grip = wrap(p[m], tt[(tt >= 0).all(1)])
                wr = p[m]; w0 = wr[(wr[:, 2] > .19) & (wr[:, 2] < .225)][:, [0, 2]].mean(0); kn = wr[(wr[:, 2] > .26) & (wr[:, 2] < .275)][:, [0, 2]].mean(0); ax = (kn - w0) / np.linalg.norm(kn - w0)
                flat = nn[m].copy(); na, nv = flat[:, [0, 2]] @ ax, flat[:, [0, 2]] @ np.array([ax[1], -ax[0]]); ra, rv = na * np.cos(turn) - nv * np.sin(turn), na * np.sin(turn) + nv * np.cos(turn)
                flat[:, 0], flat[:, 2] = ra * ax[0] + rv * ax[1], ra * ax[1] - rv * ax[0]; O[:, [0, 2]] += CUP - C; held, held_n = O, flat; wrist[[0, 2]] += CUP - C
                continue
            p[m] = low * held + (1 - low) * p[m]; nn[m] = low * held_n + (1 - low) * nn[m]
            rest = ~arm_mask
            weight = np.clip((P[:, 1] - .95) / .45, 0, 1) ** 1.5
            for mask in (rest,):
                a = twist * weight[mask]; co, si = np.cos(a), np.sin(a)
                x, z = P[mask, 0].copy(), P[mask, 2].copy()
                p[mask, 0] = x * co + z * si; p[mask, 2] = -x * si + z * co + lean * weight[mask]
                x, z = N[mask, 0].copy(), N[mask, 2].copy(); nn[mask, 0] = x * co + z * si; nn[mask, 2] = -x * si + z * co
        p=np.nan_to_num(p,nan=0.0,posinf=0.0,neginf=0.0); nn=np.nan_to_num(nn,nan=0.0,posinf=0.0,neginf=0.0)
        frames.append(p); facing.append(nn); out_heads.append(heads[source])
    # Arms only, in the body's own quantization, so the game can lay them over the walk it
    # already has. The whole body nine times over was 16 MB for two arms.
    idx = np.where(arm_mask)[0].astype('u2')
    A, B = np.stack(frames)[:, idx], np.stack(facing)[:, idx]
    motion = np.empty(A.shape[:2] + (4,), 'u2'); motion[..., :3] = np.clip(np.floor((A - g[3:6]) / g[6:9] * 65535 + .5), 0, 65535); motion[..., 3] = octahedral(B)
    with open(f'resources/people/{name}.coffee', 'wb') as f:
        f.write(struct.pack('<3I', 0x31464f43, len(idx), len(frames))); f.write(np.stack(out_heads).astype('f4').tobytes()); f.write(idx.tobytes()); f.write(motion.tobytes())
    print('COFFEE', name, count, 'off by', np.round(CUP - C, 3), grip, flush=True)
