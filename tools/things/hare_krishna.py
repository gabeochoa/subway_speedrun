# The Hare Krishna group on the mezzanine over the 4 5 6, with their backs to the stainless railing
# between two columns. They are a tight knot two deep on red mats, the way the footage of this spot
# has them in every season: a shaved head leading on the harmonium with a headset microphone, the
# two-ended drum turned in beside him, kartals at one end and a woman in red clapping at the other, a man behind with both arms overhead,
# two people on the low stools the group brings, one of them an ordinary New Yorker they have handed
# a shaker, and the book table past the column. White cotton, a yellow shawl, cream, one deep orange,
# one red sari, t-shirts over dhotis, and no garlands, because nobody in the footage wears one.
# The clothes are the bodies' own triangles, in their own frames (tools/clothes.py). src/more/hare_krishna.h puts the people in,
# moves the bellows, cymbals and shakers with their hands, and plays the chant.
import math
try:
    # The shade bake samples every face on its own, so plain cloth comes out as a checker of faces
    # that disagree at the seams. Averaging the shade at each shared point makes it continuous,
    # the same way the normals are.
    import props as _props
    _bake = _props.bake_ao
    def _smooth_bake(name, mesh, floors):
        ao = _bake(name, mesh, floors); at = {}
        for (pts, *_), vals in zip(mesh.p, ao):
            for q, v in zip(pts, vals): at.setdefault(tuple(np.round(q, 4)), []).append(v)
        mean = {q: sum(v) / len(v) for q, v in at.items()}
        return [[mean[tuple(np.round(q, 4))] for q in pts] for pts, *_ in mesh.p]
    _props.bake_ao = _smooth_bake
except Exception:
    pass

FULL = (0, 0, 1, 1)
def grid(m, rows, mat, r=FULL, both=True, flip=False):
    # rows of points top to bottom, each the same length. The picture runs across and down them, once,
    # so a garment wears one continuous map, and the normals are averaged at every point (and across
    # the seam where a shell meets itself) because cloth has no facets in it.
    R0 = [[V3(q) for q in row] for row in rows]
    # through the rings on a curve rather than in straight pieces, so hems pool and shoulders roll
    R = []
    for i in range(len(R0) - 1):
        for k in range(3):
            t = k / 3; R.append([.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
                                 for a, b, c, d in zip(R0[max(i - 1, 0)], R0[i], R0[i + 1], R0[min(i + 2, len(R0) - 1)])])
    R.append(R0[-1]); h, w = len(R), len(R[0]); N = []
    for i in range(h):
        row = []
        for j in range(w):
            du = R[i][min(j + 1, w - 1)] - R[i][max(j - 1, 0)]; dv = R[min(i + 1, h - 1)][j] - R[max(i - 1, 0)][j]
            q = np.cross(du, dv); row.append(q / max(np.linalg.norm(q), 1e-9))
        if np.linalg.norm(R[i][0] - R[i][-1]) < 1e-6:
            q = row[0] + row[-1]; row[0] = row[-1] = q / max(np.linalg.norm(q), 1e-9)
        N.append(row)
    for i in range(h - 1):
        for j in range(w - 1):
            a = [tuple(R[i][j]), tuple(R[i][j + 1]), tuple(R[i + 1][j + 1]), tuple(R[i + 1][j])]
            q = [N[i][j], N[i][j + 1], N[i + 1][j + 1], N[i + 1][j]]
            u = lambda k, t: (r[0] + (r[2] - r[0]) * k / (w - 1), r[1] + (r[3] - r[1]) * t / (h - 1))
            uv = [u(j, i), u(j + 1, i), u(j + 1, i + 1), u(j, i + 1)]
            if flip: a, uv, q = a[::-1], uv[::-1], [-v for v in q[::-1]]
            m.poly(a, mat, uv, [tuple(v) for v in q])
            if both: m.poly(a[::-1], mat, uv[::-1], [tuple(-v) for v in q[::-1]])
def shell(m, levels, a0, a1, mat, r=FULL, n=44, fold=0.):
    # clothing round a body. levels are (height, half width, front or back, middle), z in front of them
    rows = []
    for h, rx, rz, cz in levels:
        row = []
        for j in range(n + 1):
            a = a0 + (a1 - a0) * j / n; w = 1 + fold * math.sin(a * 8 + h * 4)
            row.append((rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), h))
        rows.append(row)
    grid(m, rows, mat, r, both=False, flip=True)
def strip(m, pts, wide, mat, r=FULL, across=(1, 0, 0)):
    a = V3(across); a = a / np.linalg.norm(a)
    grid(m, [[tuple(V3(p) + a * wide * (j / 6 - .5)) for j in range(7)] for p in pts], mat, r)
def cable(m, pts, r=.005):
    P = [V3(p) for p in pts]; out = []
    for a, b, c in zip([P[0]] + P[:-1], P, P[1:] + [P[-1]]):
        for i in range(6):
            t = i / 6; out.append(tuple((a + b) / 2 * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + c) / 2 * t * t))
    for a, b in zip(out, out[1:]): rod(m, a, b, r, 'car_dark', 5)
def place(m, fn, x=0., d=0., turn=0.):
    # a person or a thing of their own, put somewhere in the row and turned a little if it wants to be
    sub = Mesh(); fn(sub); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for pts, mat, uv, normals in sub.p:
        q = [(x + p[0] * c + p[1] * s, d - p[0] * s + p[1] * c, p[2]) for p in pts]
        m.poly(q, mat, uv, [(v[0] * c + v[1] * s, -v[0] * s + v[1] * c, v[2]) for v in normals] if normals else None)
def P(x, y, z): return (x, -z, y)   # a place on a body (x left, y up, z in front) as this mesh wants it

# Where everybody is, in this mesh's metres from the middle of the mats (main 62.9 3.6) and north of
# it, with which way they face. hare_krishna.h has the same people in the station's metres. Four in
# front turned in round the harmonium, four behind them, the book table past the column.
SPOTS = [(1.60, .42, 42), (.55, .35, 0), (-.50, .38, -38), (-1.48, .42, -18),
         (1.20, -.48, 12), (.20, -.52, 0), (-.75, -.48, -8), (-1.65, -.50, -14)]
TABLE = (-3.65, -.05); BOOK_MAN = (-4.85, .45, -25)

# Their clothes are their own triangles pushed out a little and baked in the same frames as the
# body (tools/clothes.py), so a sleeve bends where the arm bends and there is no box for a shoulder.
# Seven frames a person, twelve round a chain; hare_krishna.h places the one their clock is on. What is left in the
# person pieces below is only what does not bend: beads, a headset, a beanie, stools and books.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from clothes import pieces as worn_pieces, garment as worn_garment

def band(low, high, slope=1.1):
    # a diagonal band across the front and over the left shoulder: a pallu, or a shawl
    return lambda c, n: (n[2] > .15 and abs(c[1] - ((low + high) / 2 + c[0] * slope)) < (high - low) / 2) or (c[0] > .09 and c[1] > high - .18)
WORN = [
    ('Male_Adult_17', 7, [dict(region='top', cloth='cloth_hk_slate', out=.018, hem=.008, smooth=1),
                          dict(region='lap', cloth='cloth_hk_white', out=.020, smooth=1)]),
    ('Male_Adult_03', 6, [dict(region='top', cloth='cloth_hk_cotton', out=.018, hem=.010, smooth=1),
                          dict(region='lap', cloth='cloth_hk_cotton', out=.020, smooth=1),
                          dict(region='torso', cloth='cloth_hk_yellow', out=.027, smooth=1, keep=band(.36, .70))]),   # white cotton and a yellow shawl, nothing like his skin
    ('Male_Adult_09', 6, [dict(region='top', cloth='cloth_hk_pink', out=.017, hem=.007, smooth=1),
                          dict(region='lap', cloth='cloth_hk_white', out=.020, smooth=1)]),
    ('Female_Adult_13', 7, [dict(region='top', cloth='cloth_hk_maroon', out=.017, smooth=1),
                            dict(region='lap', cloth='cloth_hk_sari', out=.026, smooth=1),
                            dict(region='torso', cloth='cloth_hk_sari', out=.024, smooth=1, keep=band(.34, .68))]),
    ('Female_Adult_09', 5, [dict(region='top', cloth='cloth_hk_dark_top', out=.018, smooth=1),
                            dict(region='lap', cloth='cloth_hk_skirt', out=.028, smooth=1),
                            dict(region='torso', cloth='cloth_hk_shawl', out=.025, smooth=1, keep=band(.38, .70))]),
    ('Male_Adult_02', 8, [dict(region='top', cloth='cloth_hk_orange', out=.018, hem=.010, smooth=1),
                          dict(region='lap', cloth='cloth_hk_cream', out=.020, smooth=1)]),
    None,   # his own jacket and jeans are the point of him
    ('Business_Male_07', 5, [dict(region='top', cloth='cloth_hk_fleece', out=.023, hem=.008, smooth=1),
                             dict(region='legs', cloth='cloth_hk_cream', out=.021, hem=.008, smooth=1)]),
]
BOOK_WORN = ('Male_Adult_11', 2, [dict(region='top', cloth='cloth_hk_cotton', out=.018, hem=.010, smooth=1, length=.13),
                                  dict(region='legs', cloth='cloth_hk_white', out=.022, hem=.008, smooth=1)])

def tulasi(m, y, cz=-.03):
    # a double strand of small wooden beads tight at the base of the neck. The tilak that goes with
    # it is on a blurred face, so it is not painted.
    for k in range(2):
        for i in range(26):
            a = 2 * math.pi * i / 26
            ball(m, ((.096 + .007 * k) * math.sin(a), -(cz + (.086 + .007 * k) * math.cos(a)), y - .016 * k - .030 * max(0., math.cos(a))),
                 (.0075, .0075, .0075), 'soft_hk_brown', FULL, 6, 5)
def bead_bag(m, x, y, z, mat='cloth_hk_cream'):
    ball(m, P(x, y, z), (.042, .032, .058), mat, (0, 0, 1, .7), 10, 7, wobble=.08, seed=5)
    rod(m, P(x, y + .05, z), P(x * .5, y + .20, z - .09), .0035, 'soft_hk_brown', 5)
def beanie(m, mat, top=1.05, cz=.01):
    shell(m, [(top + .015, .058, .076, cz), (top - .04, .108, .114, cz), (top - .115, .121, .123, cz), (top - .165, .119, .121, cz)],
          -math.pi, math.pi, mat, (0, 0, 1, .7), n=20, fold=.015)
    shell(m, [(top - .150, .127, .129, cz), (top - .20, .123, .125, cz)], -math.pi, math.pi, mat, (0, .72, 1, .9), n=20)
def step_stool(m):
    # the black plastic step stools they bring for whoever wants to sit in
    m.box(-.19, .19, -.10, .17, .30, .345, 'car_dark', r=FULL)
    m.box(-.17, .17, -.20, -.08, .15, .185, 'car_dark', r=FULL)
    for x in (-.17, .15):
        m.box(x, x + .025, -.09, .16, .01, .31, 'car_dark', r=FULL); m.box(x, x + .025, -.19, -.09, .01, .16, 'car_dark', r=FULL)

def kartal_man(m): tulasi(m, .79)
def leader(m):
    # The shaved head and the headset microphone. This body is really bald; there is no hair shell
    # anywhere in the group.
    tulasi(m, .80)
    rod(m, P(.105, .875, .06), P(.115, .845, .14), .0045, 'car_dark', 6)
    rod(m, P(.115, .845, .14), P(.045, .825, .175), .004, 'car_dark', 6)
    ball(m, P(.040, .822, .180), (.013, .013, .013), 'car_dark', FULL, 8, 6)
    cable(m, [P(.11, .87, .02), P(.19, .66, -.08), P(.25, .36, -.04), P(.32, .05, .18), P(.12, .012, .66)], .0035)
def drummer(m): tulasi(m, .77)
def sari_woman(m): tulasi(m, .72, -.06)
def shawl_woman(m): tulasi(m, .72, -.06); bead_bag(m, .01, .345, .265)
def orange_man(m): tulasi(m, .78); beanie(m, 'cloth_hk_maroon', top=1.045, cz=.01)
def ordinary_man(m): step_stool(m)
def older_man(m): step_stool(m); tulasi(m, 1.10); bead_bag(m, .14, .72, .10)
def book_man(m):
    tulasi(m, 1.56, -.01)
    strip(m, [(0, -.180, .96), (.01, -.190, .70), (0, -.195, .42), (.015, -.190, .20)], .125, 'cloth_hk_white', (.35, 0, .65, 1))   # the dhoti fold hanging in front
    for i, (x, z, r) in enumerate(((.03, .230, (0, 0, .25, .25)), (-.015, .260, (.25, 0, .5, .25)))):
        m.box(x - .085, x + .085, -z - .018, -z + .018, 1.06 + i * .015, 1.30 + i * .015, 'flat_hk_books', faces={'d-': r}, r=(0, .9, .1, 1))

def harmonium(m):
    # A polished wooden box on the mat in front of him, because it is also its own suitcase: keys across
    # the top, a row of stop knobs, the slot grille facing the mezzanine, brass latches and a handle.
    # The bellows behind it are a piece of their own, since his left hand pumps them.
    m.box(-.305, .305, -.505, -.215, .012, .235, 'wood_hk_harm', r=FULL)
    m.front(-.508, -.285, .285, .030, .225, 'flat_hk_grille', FULL, -1)
    for x in (-.305, .285): m.box(x, x + .02, -.51, -.21, .005, .255, 'wood_hk_dark', r=FULL)   # the ends, with trim
    m.box(-.31, .31, -.51, -.21, .005, .035, 'wood_hk_dark', r=FULL)
    m.box(-.285, .285, -.405, -.225, .235, .262, 'wood_hk_dark', r=FULL)   # the key bed
    m.top(.263, -.275, .275, -.395, -.235, 'flat_hk_keys', FULL)
    for i in range(25):   # black keys, raised, in their twos and threes
        if i % 7 in (2, 6): continue
        x = -.262 + i * .0218; m.box(x, x + .011, -.395, -.325, .263, .278, 'car_dark', r=FULL)
    m.box(-.285, .285, -.505, -.405, .235, .272, 'wood_hk_harm', r=FULL)
    m.top(.273, -.275, .275, -.500, -.410, 'flat_hk_grille', (.40, .05, .60, 1))
    for i in range(7):   # stop knobs
        x = -.21 + i * .07; rod(m, (x, -.418, .272), (x, -.418, .292), .007, 'steel', 7); ball(m, (x, -.418, .298), (.014, .014, .012), 'cream', FULL, 9, 7)
    for x in (-.22, .22):   # latches on the front, and the handle between them
        m.box(x - .022, x + .022, -.522, -.505, .10, .17, 'shiny_hk_brass', r=FULL)
    rod(m, (-.085, -.52, .135), (-.085, -.565, .135), .008, 'shiny_hk_brass', 7); rod(m, (.085, -.52, .135), (.085, -.565, .135), .008, 'shiny_hk_brass', 7)
    rod(m, (-.085, -.565, .135), (.085, -.565, .135), .010, 'wood_hk_dark', 8)
    for x in (-.315, .315):
        for d in (-.50, -.22): m.box(x - .008, x + .008, d - .008, d + .008, .01, .06, 'shiny_hk_brass', r=FULL)
def bellows(m):
    # pleated cloth and the board his hand is on. The pleats run into the box, so the board can travel.
    for i in range(7):
        d = -.485 - i * .013; wide = .285 - .012 * (i % 2)
        m.box(-wide, wide, d - .007, d + .006, .035 + .008 * (i % 2), .228 - .008 * (i % 2), 'cloth_hk_maroon', r=(0, 0, 1, .7))
    m.box(-.30, .30, -.575, -.548, .018, .245, 'wood_hk_harm', r=FULL)
    m.front(-.578, -.28, .28, .035, .235, 'flat_hk_grille', (0, 0, 1, .5), -1)
    m.box(-.31, .31, -.578, -.548, .012, .040, 'wood_hk_dark', r=FULL); m.box(-.31, .31, -.578, -.548, .225, .252, 'wood_hk_dark', r=FULL)
    rod(m, (.30, -.562, .13), (.355, -.562, .13), .010, 'wood_hk_dark', 8)   # what he holds
    ball(m, (.358, -.562, .13), (.018, .018, .018), 'wood_hk_dark', FULL, 9, 7)
def mridanga(m):
    # Clay body swelling toward the bass end, cream heads with dark tuning paste, and the dense web of
    # cream and purple straps running lengthwise between the rims. It lies across his lap on the cloth.
    stations = [(.315, .148, .255), (.26, .162, .262), (.14, .168, .272), (0., .150, .282), (-.14, .128, .294), (-.24, .112, .302), (-.315, .102, .310)]
    cy = .270; rows = []
    for x, r, z in stations:
        rows.append([(x, -(z + r * math.cos(2 * math.pi * j / 22)), cy + r * math.sin(2 * math.pi * j / 22)) for j in range(23)])
    grid(m, rows, 'soft_hk_drum')
    for i in range(18):   # the straps
        a = 2 * math.pi * i / 18; pts = [(x, -(z + (r + .007) * math.cos(a + .16 * math.sin(x * 9))), cy + (r + .007) * math.sin(a + .16 * math.sin(x * 9))) for x, r, z in stations]
        for q, w in zip(pts, pts[1:]): rod(m, q, w, .0065, 'soft_hk_strap' if i % 3 else 'soft_hk_purple', 6)
    for x, r, z, big in ((.318, .148, .255, 1), (-.318, .102, .310, 0)):
        ring_pts = [(x, -(z + (r + .010) * math.cos(2 * math.pi * j / 22)), cy + (r + .010) * math.sin(2 * math.pi * j / 22)) for j in range(23)]
        for q, w in zip(ring_pts, ring_pts[1:]): rod(m, q, w, .013, 'soft_hk_brown', 7)   # the rim
        m.capped(ring_pts[:-1], 'flat_hk_head', (0, 0, .5, 1) if big else (.5, 0, 1, 1), up=(x > 0))
        ball(m, (x + (.008 if x > 0 else -.008), -z, cy), (.012, r * (.44 if big else .36), r * (.44 if big else .36)), 'car_dark', FULL, 14, 10)
    # a folded cloth under it, so it isn't rolling on the mat
    ball(m, (0, -.285, .115), (.30, .13, .045), 'soft_hk_teal', (0, 0, 1, .8), 14, 8, wobble=.07, seed=4, flat=.8)
def kartal(m, x, y, z):
    # a thick brass cymbal hanging on its cord below the hand, with the tassel
    ball(m, (x, -z, y), (.037, .012, .037), 'shiny_hk_brass', FULL, 16, 10)
    ball(m, (x, -z - .010, y), (.016, .010, .016), 'shiny_hk_brass', FULL, 10, 7)
    rod(m, (x, -z, y + .02), (x * 1.25, -z + .015, y + .075), .0045, 'cloth_hk_maroon', 5)
    for i in range(5): rod(m, (x, -z, y - .035), (x + (i - 2) * .008, -z + .006, y - .095), .0035, 'cloth_hk_orange', 4)
    ball(m, (x, -z, y - .038), (.011, .011, .014), 'cloth_hk_maroon', FULL, 8, 6)
def egg(m, x, y, z, mat='flat_hk_egg'):
    ball(m, (x, -z, y), (.027, .027, .038), mat, FULL, 12, 9)
def flowers(m, pts, r=.022, seed=1):
    q = np.random.default_rng(seed)
    for i, p in enumerate(pts):
        ball(m, tuple(V3(p) + V3((q.uniform(-.012, .012), q.uniform(-.012, .012), q.uniform(-.008, .012)))),
             (r, r, r * .85), ('cloth_hk_sari', 'cloth_hk_maroon', 'cloth_hk_pink', 'cloth_hk_sari')[i % 4], (0, 0, .3, .3), 8, 6, wobble=.22, seed=i + seed)
def mantra_board(m):
    # A low A-frame on the floor in front of the harmonium, gold with four lines of the chant painted on it
    # and roses along its base. The words are traditional and they are large enough here
    # to be read properly, so they're painted properly rather than as marks.
    lean = .16
    slab(m, (-.345, -lean, .015), (.69, 0, 0), (0, lean + .035, .375), (0, .022, -.008), 'wood_hk_dark',
         faces={'f': ('flat_hk_board', FULL)}, r=FULL)
    slab(m, (-.30, .10, .015), (.60, 0, 0), (0, -.085, .33), (0, .018, .006), 'wood_hk_dark', r=FULL)   # the leg behind
    for x in (-.30, .30): rod(m, (x, -.01, .36), (x, .035, .35), .008, 'shiny_hk_brass', 6)
    pts = []
    for i in range(29):   # red roses laid along its base, the only flowers in the group
        t = i / 28; pts.append((-.38 + .76 * t, -.215 - .030 * math.sin(math.pi * t), .035 + .014 * math.sin(t * 9)))
    flowers(m, pts, .028, 31)
    for i in range(34):   # the string of little lights round it, which the subway group really has
        t = i / 33; x = -.345 + .69 * t if i < 17 else .345 - .69 * (t - .5) * 2
        y = .385 if i < 17 else .030
        ball(m, (x, -lean - .018 + (y - .015) * .42, y), (.009, .009, .009), 'glow_hk_led', FULL, 7, 5)
    for s_ in (1, -1):
        for i in range(7):
            y = .04 + i * .055; ball(m, (s_ * .350, -lean - .018 + (y - .015) * .42, y), (.009, .009, .009), 'glow_hk_led', FULL, 7, 5)
def speaker(m):
    # a black battery speaker on the floor, tilted up a little at the mezzanine, with a phone on top
    A, B, C, E = (-.185, -.14, .01), (.185, -.14, .01), (.185, .15, .01), (-.185, .15, .01)
    F, G, H, I = (-.175, -.02, .36), (.175, -.02, .36), (.175, .14, .36), (-.175, .14, .36)
    for pts, mat, r in (([A, B, G, F], 'flat_hk_kit', (0, 0, .5, .5)), ([F, G, H, I], 'car_dark', FULL),
                        ([B, C, H, G], 'car_dark', FULL), ([E, A, F, I], 'car_dark', FULL), ([C, E, I, H], 'car_dark', FULL)):
        m.poly(pts, mat, corners_uv(r))
    rod(m, (-.09, .05, .365), (-.09, .05, .40), .008, 'car_dark', 6); rod(m, (-.09, .05, .40), (.09, .05, .40), .008, 'car_dark', 6); rod(m, (.09, .05, .40), (.09, .05, .365), .008, 'car_dark', 6)
    m.box(-.16, -.055, -.01, .12, .365, .382, 'flat_hk_kit', faces={'h+': (.52, .52, .72, .98)}, r=(0, .9, .1, 1))
    ball(m, (-.14, -.145, .055), (.009, .005, .009), 'glow_hk_lamp', FULL, 7, 5)

def mat_one(m, wide=1.62, deep=1.78, mat='cloth_hk_mat', seed=0.):
    # a thin woven mat, edges curling and one corner folded back on itself
    rows = []
    for j in range(9):
        t = j / 8; row = []
        for i in range(11):
            u = i / 10; edge = max(abs(u - .5), abs(t - .5)) * 2
            h = .008 + .030 * max(0, edge - .82) ** 1.5 * 4 + .004 * math.sin(u * 11 + seed) * math.sin(t * 7)
            row.append((-wide / 2 + wide * u, -deep / 2 + deep * t, h))
        rows.append(row)
    grid(m, rows, mat, both=True)
    grid(m, [[(wide / 2 - .22, -deep / 2, .012), (wide / 2, -deep / 2 + .05, .030)],
             [(wide / 2 - .20, -deep / 2 + .16, .018), (wide / 2 - .06, -deep / 2 + .17, .012)]], mat, (.8, 0, 1, .15))
def bottle(m, x, d, h=.185, mat='soft_hk_teal'):
    rod(m, (x, d, .01), (x, d, h - .035), .030, mat, 12, rr=(0, 0, 1, .7))
    rod(m, (x, d, h - .035), (x, d, h), .012, mat, 10, rr=(0, 0, 1, .7))
    rod(m, (x, d, h), (x, d, h + .025), .015, 'flat_hk_egg', 10)
def book_table(m):
    # A folding table at the end of the mats under a blue cloth that hangs to the floor, books in neat
    # stacks with a row standing upright at the back, a hand-lettered sign, and boxes of more underneath.
    x0, x1, d0, d1, h = -.78, .78, -.38, .38, .745
    def drape(pts, fold=.026):
        rows = []
        for q, (hh, out) in enumerate(((h + .012, .010), (h - .07, .028), (.44, .020), (.18, .028), (.022, .042))):
            rows.append([(x + nx * (math.sin(i * 2.5) * fold * (.35 + .65 * q / 4) + out),
                          d + nd * (math.sin(i * 2.5) * fold * (.35 + .65 * q / 4) + out),
                          hh + (.010 * math.sin(i * 3.0) if q == 4 else 0)) for i, (x, d, nx, nd) in enumerate(pts)])
        grid(m, rows, 'cloth_hk_table')
    drape([(x0 + (x1 - x0) * i / 26, d0, 0, -1) for i in range(27)])
    drape([(x1, d0 + (d1 - d0) * i / 10, 1, 0) for i in range(11)], .018)
    drape([(x0, d1 - (d1 - d0) * i / 10, -1, 0) for i in range(11)], .018)
    rows = [[(x0 - .012 + (x1 - x0 + .024) * i / 13, d0 - .012 + (d1 - d0 + .024) * j / 4, h + .014 - .005 * math.sin(i * 2.5) ** 2) for i in range(14)] for j in range(5)]
    grid(m, rows, 'cloth_hk_table', (0, .78, 1, 1), both=False)
    for x, d in ((x0 + .06, d0 + .05), (x1 - .06, d0 + .05), (x0 + .06, d1 - .05), (x1 - .06, d1 - .05)): rod(m, (x, d, 0), (x, d, h), .012, 'steel', 7)
    r = np.random.default_rng(12)
    covers = [(i % 4 / 4, i // 4 / 4, (i % 4 + 1) / 4, (i // 4 + 1) / 4) for i in range(16)]
    for k, (cx, cd, n) in enumerate(((-.58, -.12, 6), (-.30, -.16, 4), (.02, -.10, 5), (.34, -.15, 7), (.63, -.08, 4), (-.45, .14, 3), (.18, .16, 4))):
        for i in range(n):
            w, dp, th = .21 - .008 * i, .285 - .010 * i, .028 + .006 * ((k + i) % 3); a = r.uniform(-.07, .07); c, s = math.cos(a), math.sin(a)
            slab(m, (cx - w / 2 * c + dp / 2 * s, cd - w / 2 * s - dp / 2 * c, h + .018 + i * .034), tuple(V3((c, s, 0)) * w),
                 (0, 0, th), tuple(V3((-s, c, 0)) * dp), 'flat_hk_books',
                 faces={'t': covers[(k * 3 + i) % 16], 'f': covers[(k * 3 + i) % 16], 'r': (0, .92, .12, 1)}, r=covers[(k * 3 + i) % 16])
    for i in range(8):   # upright at the back, covers out
        x = -.62 + i * .165
        slab(m, (x, .30, h + .015), (.145, 0, 0), (0, .045, .235), (0, .028, -.004), 'flat_hk_books',
             faces={'f': covers[(i * 2 + 1) % 16]}, r=(0, .92, .12, 1))
    # the orange sign standing at the back, a donation bowl, and flowers
    slab(m, (-.52, .24, h + .10), (.52, 0, 0), (0, .06, .34), (0, .014, -.004), 'flat_hk_paper', faces={'f': (0, 0, .5, .32)}, r=(0, .9, .1, 1))
    for x in (-.44, -.08): rod(m, (x, .34, h + .01), (x, .29, h + .42), .007, 'wood_hk_dark', 6)
    rod(m, (.66, .18, h + .02), (.66, .18, h + .075), .085, 'shiny_hk_brass', 18, r2=.105)
    for i in range(7): disc(m, (.66 + float(r.uniform(-.06, .06)), .18 + float(r.uniform(-.06, .06)), h + .082), .013, 'brushed', FULL, 9)
    flowers(m, [(.70 + .035 * math.sin(i * 2.4), -.28 + .035 * math.cos(i * 2.4), h + .10 + .02 * math.sin(i)) for i in range(9)], .024, 71)
    rod(m, (.70, -.28, h + .015), (.70, -.28, h + .085), .038, 'soft_hk_teal', 12, r2=.028)
    for x, d, a in ((-.95, .05, .12), (-.88, -.38, -.08), (.92, .22, .2)):   # cardboard boxes of books
        c, s = math.cos(a), math.sin(a)
        slab(m, (x - .19 * c + .14 * s, d - .19 * s - .14 * c, .005), tuple(V3((c, s, 0)) * .38), (0, 0, .30), tuple(V3((-s, c, 0)) * .28),
             'flat_hk_paper', faces={'f': (.52, .35, 1, .68), 't': (.52, .70, 1, 1)}, r=(.52, .35, .8, .68))
def clutter(m):
    # What the footage always has round them. A tidy version would look staged.
    # the donation box on its step stool, with its sign, at the east end of the mats
    place(m, step_stool, -1.62, -1.22, -6)
    place(m, lambda q: (q.box(-.20, .20, -.14, .14, .345, .50, 'soft_hk_taupe', r=(0, 0, 1, .8)),
                        q.box(-.17, .17, -.11, .11, .50, .525, 'flat_hk_paper', faces={'h+': (0, .68, .5, 1)}, r=(0, .9, .1, 1)),
                        q.front(-.145, -.15, .15, .06, .28, 'flat_hk_kit', (.57, .08, .92, .42), -1)), -1.62, -1.22, -6)
    r = np.random.default_rng(23)
    for i in range(15):   # egg shakers and spare kartals for whoever stops, loose in front of the mats
        x, z = -.28 + float(r.uniform(-.24, .24)), 1.28 + float(r.uniform(-.09, .11))
        if i < 10: egg(m, x, .035, z, ('flat_hk_egg', 'soft_hk_green', 'soft_hk_blue', 'cloth_hk_pink')[i % 4])
        else: ball(m, (x, -z, .016), (.034, .034, .009), 'shiny_hk_brass', FULL, 13, 8)
    for x, z, a in ((.95, 1.30, .2), (.25, 1.38, -.15), (-.75, 1.24, .3)):   # leaflets laid out on the mat
        c, s_ = math.cos(a), math.sin(a)
        slab(m, (x - .11 * c, -z + .11 * s_, .012), tuple(V3((c, -s_, 0)) * .22), (0, 0, .008), tuple(V3((s_, c, 0)) * .15),
             'flat_hk_books', faces={'t': (.25, .25, .5, .5)}, r=(0, .92, .12, 1))
    # bags, coats and instrument cases heaped against the railing behind them
    for x, z, rad, mat, sd in ((1.95, -.78, .24, 'soft_hk_grey', 1), (1.05, -.84, .27, 'soft_hk_brown', 2), (-.15, -.86, .25, 'cloth_hk_maroon', 3),
                               (-1.15, -.82, .28, 'soft_hk_grey', 4), (-2.05, -.72, .22, 'soft_hk_teal', 5)):
        ball(m, (x, -z, rad * .55), (rad, rad * .62, rad * .62), mat, (0, 0, 1, .8), 14, 9, wobble=.09, seed=sd, flat=.8)
        rod(m, (x - .09, -z - .05, rad * 1.05), (x, -z, rad * 1.28), .011, 'car_dark', 6); rod(m, (x + .09, -z - .05, rad * 1.05), (x, -z, rad * 1.28), .011, 'car_dark', 6)
    m.box(.28, .86, .76, .96, .01, .19, 'soft_hk_grey', r=(0, 0, 1, .8))   # the harmonium case
    rod(m, (.48, .86, .19), (.48, .86, .24), .008, 'car_dark', 6); rod(m, (.48, .86, .24), (.64, .86, .24), .008, 'car_dark', 6); rod(m, (.64, .86, .24), (.64, .86, .19), .008, 'car_dark', 6)
    ball(m, (-1.85, .82, .23), (.14, .12, .23), 'soft_hk_teal', (0, 0, 1, .8), 13, 9, wobble=.05, seed=8)   # a padded drum cover
    for i, (x, d) in enumerate(((2.28, .35), (2.22, .05), (1.55, .88), (.55, .92), (-.62, .90), (-2.25, .30), (-2.32, -.02))):
        for s_ in (0, .115):   # shoes off the mats, in the loose row they really make
            ball(m, (x + s_, d + .02 * math.sin(i * 3 + s_ * 9), .045), (.050, .130, .050), ('soft_hk_brown', 'car_dark', 'soft_hk_grey')[i % 3], FULL, 11, 7, flat=.75)
            m.box(x + s_ - .050, x + s_ + .050, d - .12, d + .12, .002, .020, 'cream' if i % 2 else 'car_dark', r=FULL)
    for x, z in ((1.85, .72), (.95, .88), (-.15, .92), (-1.15, .78)): bottle(m, x, -z)
    rod(m, (2.05, -.62, .01), (2.05, -.62, .27), .042, 'steel', 13)   # a thermos and paper cups
    for x, z in ((1.90, .58), (-.45, 1.02)): rod(m, (x, -z, .01), (x, -z, .115), .027, 'cream', 11, r2=.036)
    m.box(.78, .86, -1.02, -.87, .012, .022, 'flat_hk_kit', faces={'h+': (.52, .52, .72, .98)}, r=(0, .9, .1, 1))   # a phone face up
    # a small tripod filming them from the west end, and an empty stool for whoever wants to join
    for i in range(3):
        a = i * 2.1 + .4; rod(m, (2.25, -1.72, .82), (2.25 + .32 * math.sin(a), -1.72 + .32 * math.cos(a), .01), .007, 'car_dark', 6)
    rod(m, (2.25, -1.72, .70), (2.25, -1.72, .92), .009, 'car_dark', 7)
    m.box(2.20, 2.30, -1.74, -1.705, .94, 1.08, 'flat_hk_kit', faces={'d+': (.52, .52, .72, .98)}, r=(0, .9, .1, 1))
    place(m, step_stool, 2.05, -1.05, 18)

def build(m):
    # one deep red mat and a second laid over its west end, a degree or two crooked
    place(m, lambda q: mat_one(q, wide=4.45, deep=1.98, seed=3.), .05, -.10, 1)
    place(m, lambda q: mat_one(q, wide=1.70, deep=1.80, mat='cloth_hk_mat_blue', seed=7.), 1.72, -.04, -3)
    place(m, lambda q: mat_one(q, wide=1.55, deep=.62, seed=11.), .45, -1.28, -2)   # the strip the board stands on
    place(m, harmonium, SPOTS[1][0], -SPOTS[1][1] + .055)
    place(m, mridanga, SPOTS[2][0], -SPOTS[2][1], SPOTS[2][2])
    place(m, mantra_board, .60, -1.36, -3)
    place(m, speaker, 2.02, -1.02, 18)
    cable(m, [(1.60, -1.14, .16), (1.25, -.96, .014), (.85, -1.04, .014), (.68, -.72, .014), (.62, -.48, .05)], .005)
    place(m, book_table, TABLE[0], -TABLE[1], 0)
    clutter(m)
# What moves with them. Each piece is built where it belongs, and the game slides it as they sway and
# as their hands travel, so the clothes are never left behind by the body inside them.
def at_person(fn, i, dz=0.):
    x, z, turn = SPOTS[i]
    def make(m): place(m, fn, x, -z + dz, turn)
    return make
PEOPLE = (kartal_man, leader, drummer, sari_woman, shawl_woman, orange_man, ordinary_man, older_man)
def chain_pieces(prefix, worn):
    # twelve moments round a chain of four sitting ways, three a way, endpoints shared
    return {f'{prefix}_{k}': (lambda way, at: lambda m: worn_garment(m, worn[0], ('playing', way), worn[2], at))(5 + k // 3, k % 3 / 3) for k in range(12)}
PIECES = {**{f'hk_person_{i}': at_person(fn, i) for i, fn in enumerate(PEOPLE)},
          **{name: at_person(fn, i) for i, worn in enumerate(WORN) if worn
             for name, fn in (chain_pieces(f'hk_worn_{i}', worn) if i in (1, 2, 5) else
                              worn_pieces(f'hk_worn_{i}', worn[0], ('playing', worn[1]), worn[2], frames=7)).items()},
          **{name: (lambda fn: lambda m: place(m, fn, BOOK_MAN[0], -BOOK_MAN[1], BOOK_MAN[2]))(fn)
             for name, fn in worn_pieces('hk_worn_book', BOOK_WORN[0], ('playing', BOOK_WORN[1]), BOOK_WORN[2], frames=7).items()},
          'hk_book_man': lambda m: place(m, book_man, BOOK_MAN[0], -BOOK_MAN[1], BOOK_MAN[2]),
          'hk_bellows': at_person(bellows, 1, .055),
          'hk_kartal_ml': at_person(lambda m: kartal(m, .120, .560, .335), 0),
          'hk_kartal_mr': at_person(lambda m: kartal(m, -.120, .560, .335), 0),
          'hk_shaker_l': at_person(lambda m: egg(m, .210, 1.045, .165), 5),
          'hk_shaker_r': at_person(lambda m: egg(m, -.210, 1.045, .165, 'cloth_hk_pink'), 5),
          'hk_egg': at_person(lambda m: egg(m, -.230, .785, .315), 6),
          'hk_book': lambda m: place(m, lambda q: q.box(-.275, -.105, -.400, -.365, 1.00, 1.235, 'flat_hk_books',
                                                         faces={'d-': (.5, 0, .75, .25)}, r=(0, .92, .12, 1)), BOOK_MAN[0], -BOOK_MAN[1], BOOK_MAN[2])}

def woven(pic, seed=2, amount=.10):
    a = np.asarray(pic).astype('f4'); h, w = a.shape[:2]
    a *= (1 - amount / 2 + amount * ((np.arange(h) % 2)[:, None] - .5) + amount * noise(h, w, [(24, 1), (5, .5)], seed) - amount / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
def motif(d, x, y, w, h, colors):
    for i, c in enumerate(colors):
        k = 1 - i / len(colors); d.polygon([(x, y - h * k), (x + w * k, y), (x, y + h * k), (x - w * k, y)], fill=c)
def cloth(base, border, accent, seed=1, pattern='plain'):
    # One garment cloth. The border along the bottom is what reads at distance, so it gets the work:
    # a wide band in a second colour, gold lines either side of it and a row of small woven motifs.
    pic = Image.new('RGB', (256, 256), base); d = ImageDraw.Draw(pic); r = np.random.default_rng(seed)
    if pattern == 'sari':
        for i in range(16):
            for j in range(13): motif(d, 8 + i * 16 + (8 if j % 2 else 0), 10 + j * 17, 3, 4, [tuple(int(c * .72 + a * .28) for c, a in zip(base, accent))])
    elif pattern == 'stripe': pass   # a kurta is plain cloth; the folds are in the shape
    elif pattern == 'shawl':
        for i, c in enumerate((border, accent, border)):
            for y in (40 + i * 7, 150 + i * 7): d.rectangle((0, y, 256, y + 4), fill=c)
        for i in range(16): motif(d, 8 + i * 16, 104, 5, 8, [tuple(int(c * .6 + a * .4) for c, a in zip(base, border))])
    d.rectangle((0, 224, 256, 256), fill=border)
    d.rectangle((0, 219, 256, 224), fill=(190, 148, 70)); d.rectangle((0, 250, 256, 254), fill=(190, 148, 70))
    for i in range(21): motif(d, 6 + i * 12, 237, 4, 7, [(220, 184, 108), border])
    a = np.asarray(pic).astype('f4')
    down = np.linspace(0, 66, 256)[None, :] + noise(256, 256, [(70, 1)], seed + 4) * 7
    a *= (1 - .22 * (.5 + .5 * np.cos(down)) ** 6)[..., None]
    return woven(Image.fromarray(np.clip(a, 0, 255).astype('u1')), seed, .035)
def plain(base, seed=1):
    # One plain garment cloth. A kurta has no border and no gold trim: only the weave, the soft
    # shading of folds running down it, and a little wear. The sari and the skirt keep cloth() above.
    a = np.full((256, 256, 3), base, 'f4')
    folds = 1 + .17 * np.sin(np.linspace(0, 44, 256)[None, :] + noise(256, 256, [(60, 1)], seed) * 5) + .07 * np.sin(np.linspace(0, 13, 256)[None, :] + seed)
    a *= (folds + .16 * noise(256, 256, [(36, 1), (6, .5)], seed) - .08)[..., None]
    # soft dark lines where cotton folds, down it and across an elbow, a waist and a knee
    down = np.linspace(0, 66, 256)[None, :] + noise(256, 256, [(70, 1)], seed + 4) * 7
    a *= (1 - .24 * (.5 + .5 * np.cos(down)) ** 6 - .035 * sum(np.exp(-((np.linspace(0, 1, 256)[:, None] - y) / .025) ** 2) for y in (.46, .69, .88)))[..., None]
    return woven(Image.fromarray(np.clip(a, 0, 255).astype('u1')), seed, .05)
def paint():
    out = {}
    # white, cream and one yellow shawl do most of the work. No cloth is near its body's skin:
    # every one is at least twice as bright or dark in linear light, or a plainly different hue
    for name, base, seed in (('cloth_hk_cotton', (246, 242, 230), 1), ('cloth_hk_yellow', (238, 182, 24), 2), ('cloth_hk_white', (216, 208, 190), 3), ('cloth_hk_cream', (212, 196, 168), 4),
                             ('cloth_hk_orange', (162, 62, 8), 5), ('cloth_hk_slate', (76, 92, 110), 6),
                             ('cloth_hk_pink', (190, 72, 98), 7), ('cloth_hk_maroon', (112, 38, 44), 8),
                             ('cloth_hk_dark_top', (42, 52, 66), 9), ('cloth_hk_fleece', (116, 56, 62), 10),
                             ('soft_hk_blue', (44, 74, 140), 11), ('soft_hk_green', (42, 104, 76), 12),
                             ('soft_hk_grey', (92, 94, 100), 13), ('soft_hk_brown', (104, 80, 58), 14),
                             ('soft_hk_taupe', (164, 148, 122), 15), ('soft_hk_teal', (38, 98, 104), 16),
                             ('soft_hk_strap', (224, 210, 184), 17), ('soft_hk_purple', (96, 62, 118), 18)):
        out[name] = plain(base, seed)
    out['cloth_hk_sari'] = cloth((176, 44, 38), (128, 28, 30), (238, 196, 110), 19, 'sari')
    out['cloth_hk_skirt'] = cloth((36, 82, 88), (74, 36, 60), (214, 180, 98), 20, 'sari')
    out['cloth_hk_shawl'] = cloth((214, 198, 170), (168, 84, 62), (90, 96, 112), 21, 'shawl')
    # a mat: deep red field, woven stripes, a patterned border all round and the wear where people sit
    for name, field, band, seed in (('cloth_hk_mat', (142, 38, 34), (46, 26, 46), 21), ('cloth_hk_mat_blue', (42, 52, 78), (30, 34, 54), 22)):
        pic = Image.new('RGB', (512, 512), field); d = ImageDraw.Draw(pic); r = np.random.default_rng(seed)
        for x in range(0, 512, 5): d.line((x, 0, x, 512), fill=tuple(int(c * .92) for c in field), width=2)
        for y in range(0, 512, 26): d.rectangle((0, y, 512, y + 3), fill=tuple(int(c * .82) for c in field))
        for i in range(46):
            for j in range(46): motif(d, 34 + i * 10, 34 + j * 10, 2, 3, [tuple(int(c * .66 + a * .34) for c, a in zip(field, (206, 164, 92)))])
        d.rectangle((0, 0, 512, 24), fill=band); d.rectangle((0, 488, 512, 512), fill=band)
        d.rectangle((0, 0, 24, 512), fill=band); d.rectangle((488, 0, 512, 512), fill=band)
        for i in range(28):
            motif(d, 10 + i * 18, 12, 4, 6, [(202, 168, 102), band]); motif(d, 10 + i * 18, 500, 4, 6, [(202, 168, 102), band])
            motif(d, 12, 10 + i * 18, 6, 4, [(202, 168, 102), band]); motif(d, 500, 10 + i * 18, 6, 4, [(202, 168, 102), band])
        d.rectangle((26, 26, 486, 486), outline=(190, 152, 88), width=3); d.rectangle((33, 33, 479, 479), outline=tuple(int(c * 1.25) for c in field), width=3)
        out[name] = woven(pic, seed, .20)
    # polished wood, and the darker trim round it
    for name, base, seed in (('wood_hk_harm', (.46, .24, .12), 31), ('wood_hk_dark', (.30, .15, .09), 32)):
        a = np.full((256, 256, 3), base, 'f4')
        a *= (.78 + .16 * np.sin(np.linspace(0, 110, 256)[None, :] + noise(256, 256, [(40, 1)], seed) * 7) + .22 * noise(256, 256, [(30, 1), (5, .5)], seed))[..., None]
        out[name] = a
    pic = Image.new('RGB', (512, 256), (150, 92, 42)); d = ImageDraw.Draw(pic)
    for x in range(512): d.line((x, 0, x + 14, 256), fill=(138, 82, 36) if x % 9 < 4 else (164, 104, 50), width=1)
    d.rectangle((10, 10, 502, 246), outline=(84, 46, 24), width=8); d.rectangle((26, 26, 486, 230), outline=(196, 154, 74), width=3)
    for i in range(30):   # the long grille of vertical slots
        x = 52 + i * 14; d.rounded_rectangle((x, 58, x + 7, 178), 3, fill=(38, 22, 14)); d.line((x + 8, 58, x + 8, 178), fill=(206, 156, 88), width=2)
    for x in (36, 476):
        for y in (40, 216): motif(d, x, y, 15, 15, [(226, 196, 132), (84, 46, 24), (178, 66, 44)])
    for i in range(12): motif(d, 70 + i * 34, 212, 9, 9, [(226, 196, 132), (84, 46, 24)])
    out['flat_hk_grille'] = pic
    pic = Image.new('RGB', (512, 256), (238, 232, 218)); d = ImageDraw.Draw(pic)
    for i in range(36):
        x = i * 14.2; d.rectangle((x + 1, 6, x + 13, 250), fill=(244, 240, 230) if i % 2 else (234, 228, 212), outline=(120, 110, 96), width=1)
        d.rectangle((x + 1, 232, x + 13, 250), fill=(206, 196, 176))
    d.rectangle((0, 0, 512, 22), fill=(84, 46, 24))
    out['flat_hk_keys'] = pic
    a = np.full((256, 256, 3), (.72, .58, .42), 'f4'); a *= (.80 + .34 * noise(256, 256, [(22, 1), (5, .6)], 41))[..., None]
    a[::42] *= .68; a[1::42] *= .80; out['soft_hk_drum'] = a
    pic = Image.new('RGB', (512, 256), (204, 190, 164)); d = ImageDraw.Draw(pic); r = np.random.default_rng(42)
    for cx, rad in ((128, 58), (384, 46)):
        for rr, c in ((124, (196, 178, 150)), (112, (238, 228, 204)), (96, (226, 212, 184))): d.ellipse((cx - rr, 128 - rr, cx + rr, 128 + rr), fill=c)
        for i in range(300):
            x, y = cx + r.normal(0, 62), 128 + r.normal(0, 62); d.ellipse((x, y, x + 5, y + 4), fill=(204, 188, 158))
        d.ellipse((cx - rad, 128 - rad, cx + rad, 128 + rad), fill=(44, 38, 42))   # the tuning paste
        d.ellipse((cx - rad * .7, 128 - rad * .7, cx + rad * .7, 128 + rad * .7), fill=(62, 54, 58))
    out['flat_hk_head'] = pic
    # the board
    pic = Image.new('RGB', (512, 256), (226, 182, 96)); d = ImageDraw.Draw(pic); r = np.random.default_rng(51)
    for i in range(160):
        x, y, w = r.uniform(0, 512), r.uniform(0, 256), r.uniform(6, 42)
        d.ellipse((x - w, y - w * .3, x + w, y + w * .3), fill=(216, 170, 86) if i % 2 else (236, 194, 112))
    d.rectangle((4, 4, 508, 252), outline=(110, 34, 28), width=10); d.rectangle((20, 20, 492, 236), outline=(150, 74, 34), width=4)
    for i in range(24):
        motif(d, 12 + i * 21, 12, 6, 6, [(240, 214, 150)]); motif(d, 12 + i * 21, 244, 6, 6, [(240, 214, 150)])
    try: face = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', 34)
    except Exception: face = font(34)
    lines = ('Hare Krishna Hare Krishna', 'Krishna Krishna Hare Hare', 'Hare Rama Hare Rama', 'Rama Rama Hare Hare')
    for i, line in enumerate(lines):
        w = d.textlength(line, font=face); d.text(((512 - w) / 2 + 2, 38 + i * 48 + 2), line, font=face, fill=(196, 142, 66))
        d.text(((512 - w) / 2, 38 + i * 48), line, font=face, fill=(92, 30, 24))
    out['flat_hk_board'] = pic
    # books, four by four: saturated painted covers with figures and landscapes, and no titles anybody can read
    pic = Image.new('RGB', (512, 512), (226, 218, 200)); d = ImageDraw.Draw(pic); r = np.random.default_rng(61)
    grounds = [(28, 66, 140), (196, 104, 28), (24, 92, 96), (150, 40, 44), (52, 40, 110), (214, 158, 44), (20, 110, 70), (170, 60, 90),
               (36, 90, 160), (206, 78, 34), (70, 110, 36), (120, 36, 86), (224, 180, 70), (30, 60, 100), (180, 120, 40), (96, 44, 34)]
    for k, g in enumerate(grounds):
        x, y = k % 4 * 128, k // 4 * 128; d.rectangle((x, y, x + 128, y + 128), fill=g)
        d.rectangle((x + 5, y + 5, x + 123, y + 123), outline=(232, 204, 140), width=3)
        d.ellipse((x + 78, y + 12, x + 116, y + 44), fill=(246, 206, 110))   # a low sun
        d.polygon([(x, y + 96), (x + 38, y + 58), (x + 70, y + 84), (x + 98, y + 62), (x + 128, y + 92), (x + 128, y + 128), (x, y + 128)],
                  fill=tuple(int(c * .45 + 12) for c in g))
        for i in range(3):   # painted figures, small and bright
            cx, cy, c = x + 34 + i * 30 + r.uniform(-5, 5), y + 84 + r.uniform(-4, 6), [(240, 198, 110), (220, 90, 50), (90, 170, 200)][(k + i) % 3]
            d.ellipse((cx - 6, cy - 26, cx + 6, cy - 14), fill=(196, 148, 110))
            d.polygon([(cx - 11, cy + 16), (cx, cy - 15), (cx + 11, cy + 16)], fill=c)
            d.line((cx, cy - 12, cx + (12 if i % 2 else -12), cy - 2), fill=c, width=4)
        d.rectangle((x + 14, y + 12, x + 82, y + 19), fill=(244, 232, 204)); d.rectangle((x + 14, y + 24, x + 62, y + 29), fill=(226, 210, 178))
        for i in range(9): motif(d, x + 12 + i * 13, y + 118, 5, 6, [(232, 204, 140)])
    d.rectangle((0, 470, 80, 512), fill=(232, 226, 210))   # page edges, where the slabs ask for them
    for y in range(472, 512, 3): d.line((0, y, 80, y), fill=(198, 190, 172), width=1)
    out['flat_hk_books'] = pic
    # signs, cash and cardboard
    pic = Image.new('RGB', (512, 512), (238, 234, 224)); d = ImageDraw.Draw(pic); r = np.random.default_rng(71)
    try: big = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', 30); small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf', 22)
    except Exception: big, small = font(30), font(22)
    d.rectangle((0, 0, 256, 164), fill=(226, 104, 30)); d.rectangle((6, 6, 250, 158), outline=(250, 214, 150), width=4)
    for i, line in enumerate(('BOOKS ON', 'SPIRITUAL', 'KNOWLEDGE')):
        w = d.textlength(line, font=big); d.text(((256 - w) / 2, 18 + i * 40), line, font=big, fill=(252, 240, 216))
    d.rectangle((0, 180, 256, 340), fill=(240, 236, 226))
    for i, line in enumerate(('Donations', 'thank you')):
        w = d.textlength(line, font=big); d.text(((150 - w) / 2, 200 + i * 42), line, font=big, fill=(40, 40, 46))
    for i in range(19):
        for j in range(19):
            if r.random() < .46: d.rectangle((168 + i * 4, 196 + j * 4, 172 + i * 4, 200 + j * 4), fill=(22, 22, 26))
    for x, y in ((168, 196), (220, 196), (168, 248)): d.rectangle((x, y, x + 22, y + 22), fill=(22, 22, 26)); d.rectangle((x + 4, y + 4, x + 18, y + 18), fill=(240, 236, 226)); d.rectangle((x + 8, y + 8, x + 14, y + 14), fill=(22, 22, 26))
    d.rectangle((0, 348, 256, 512), fill=(128, 132, 116))   # cash and coins in the crate
    for i in range(26):
        x, y, a = r.uniform(10, 210), r.uniform(356, 470), r.uniform(-.5, .5)
        d.polygon([(x, y), (x + 62 * math.cos(a), y + 62 * math.sin(a)), (x + 62 * math.cos(a) - 26 * math.sin(a), y + 62 * math.sin(a) + 26 * math.cos(a)), (x - 26 * math.sin(a), y + 26 * math.cos(a))],
                  fill=(176, 184, 164) if i % 2 else (196, 202, 184), outline=(110, 120, 104))
    for i in range(60):
        x, y = r.uniform(6, 250), r.uniform(352, 506); d.ellipse((x, y, x + 9, y + 9), fill=(206, 208, 212) if i % 3 else (196, 168, 110))
    d.rectangle((266, 180, 512, 348), fill=(172, 140, 104))   # cardboard, taped, with a shipping label
    for i in range(200):
        x, y = r.uniform(266, 512), r.uniform(180, 348); d.line((x, y, x + r.uniform(-24, 24), y + 2), fill=(158, 126, 92), width=2)
    d.rectangle((372, 180, 404, 348), fill=(198, 182, 152)); d.rectangle((292, 212, 368, 264), fill=(238, 236, 230))
    for i in range(22): d.rectangle((300 + i * 3, 240, 302 + i * 3, 258), fill=(40, 40, 44))
    d.rectangle((300, 220, 352, 226), fill=(90, 90, 96)); d.rectangle((266, 358, 512, 512), fill=(150, 120, 88))
    d.rectangle((380, 358, 410, 512), fill=(190, 172, 140))
    out['flat_hk_paper'] = pic
    # speaker grille, the donation crate, a phone and a bottle
    pic = Image.new('RGB', (512, 512), (26, 26, 30)); d = ImageDraw.Draw(pic)
    for yy in range(0, 256, 5):
        for xx in range((yy % 10), 256, 10): d.ellipse((xx, yy, xx + 4, yy + 3), fill=(66, 68, 76))
    d.ellipse((28, 66, 228, 246), outline=(80, 82, 90), width=8); d.ellipse((92, 10, 164, 62), outline=(80, 82, 90), width=6)
    d.rectangle((266, 0, 512, 256), fill=(132, 136, 140))
    for i in range(9): d.rectangle((266, i * 30, 512, i * 30 + 7), fill=(146, 150, 156))
    for i in range(8): d.rectangle((280 + i * 30, 0, 288 + i * 30, 256), fill=(154, 158, 164))
    d.rectangle((292, 58, 470, 178), fill=(240, 236, 226))
    for i, line in enumerate(('Donations', 'thank you')):
        w = d.textlength(line, font=small); d.text((300 + (104 - w) / 2, 78 + i * 34), line, font=small, fill=(40, 40, 46))
    for i in range(15):
        for j in range(15):
            if r.random() < .46: d.rectangle((412 + i * 3.4, 72 + j * 3.4, 415 + i * 3.4, 75 + j * 3.4), fill=(22, 22, 26))
    d.rectangle((266, 266, 370, 502), fill=(18, 24, 38)); d.rectangle((276, 282, 360, 400), fill=(52, 96, 140))
    d.ellipse((296, 300, 340, 344), fill=(240, 180, 80)); d.rectangle((278, 420, 346, 430), fill=(226, 236, 248)); d.rectangle((278, 442, 322, 450), fill=(150, 180, 210))
    d.rectangle((380, 266, 512, 420), fill=(142, 178, 198))
    for i in range(10): d.rectangle((380, 282 + i * 14, 512, 288 + i * 14), fill=(178, 204, 220))
    d.rectangle((380, 330, 512, 368), fill=(52, 110, 170))
    out['flat_hk_kit'] = pic
    pic = Image.new('RGB', (512, 512), (36, 66, 150)); d = ImageDraw.Draw(pic)
    for x in range(512):   # the blue cloth they really put over the book table, folds and all
        k = .86 + .14 * math.sin(x / 512 * 40) + .06 * math.sin(x / 512 * 9)
        d.line((x, 0, x, 512), fill=(int(36 * k), int(66 * k), int(150 * k)))
    d.rectangle((0, 492, 512, 512), fill=(28, 52, 118))
    out['cloth_hk_table'] = woven(pic, 81, .12)
    a = np.full((128, 128, 3), (.72, .52, .20), 'f4'); a *= (.72 + .5 * noise(128, 128, [(14, 1), (4, .6)], 91))[..., None]; out['shiny_hk_brass'] = a
    a = np.full((128, 128, 3), (.92, .72, .16), 'f4'); a *= (.82 + .3 * noise(128, 128, [(10, 1)], 92))[..., None]; out['flat_hk_egg'] = a
    out['glow_hk_lamp'] = np.full((128, 128, 3), (.2, .5, 1.0), 'f4')
    out['glow_hk_led'] = np.full((128, 128, 3), (1.0, .72, .38), 'f4')
    return out

def hear():
    # A real kirtan, because the words are the thing and a synthesis of them was vowels. One
    # continuous stretch of a CC0 festival recording (CREDITS.md): the leader sings the whole
    # mantra over the harmonium, everybody answers, and over a minute and a half it goes from a
    # beat of .65 seconds to .47 without ever stopping. The March Union Square footage is the
    # same shape and the same tempo, only buried in a station; this is a dozen rough voices you
    # can understand. hare_krishna.h has the same three tempi, so the drum, the kartals and the
    # clapping land on this recording's beats. Close is the recording with a little tile on it;
    # far is tile and the drum, the way it sounds from the stairs.
    import os, sys, urllib.request
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(root, 'dl', 'sounds', 'kirtan_antwerp_2013.ogg'); os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        url = 'https://archive.org/download/kirtan-mela-antwerp-2013/01-Arjun_Kirtan-mela-Antwerp_18-may-2013_antwerp_be.ogg'
        req = urllib.request.Request(url, headers={'User-Agent': 'subway-speedrun tools/things/hare_krishna.py'})
        with urllib.request.urlopen(req, timeout=120) as r, open(path + '.part', 'wb') as f: f.write(r.read())
        os.rename(path + '.part', path)
    # 61.5 s in, where a slow mantra starts, to the same place in a fast one 91.1 s later, the
    # tail crossfaded over the head the way recorded loops are done in tools/sounds.py
    x = loop_from(shape(load(path), low=13500, high=62), 61.5, 91.1, 1.2)
    x = level(np.tanh(level(x, .30) * 1.12) / 1.12, .175)
    def looped(y):
        out = y[:len(x)].copy()
        if len(y) > len(x): out[:len(y) - len(x)] += y[len(x):]
        return out
    return {'hare_krishna_close.ogg': np.tanh(level(looped(room(x, wet=.16, seconds=2.2)), .20) * 1.35) / 1.35,
            'hare_krishna_far.ogg': np.tanh(level(looped(shape(room(x, wet=.85, seconds=3.6), low=2400)), .20) * 1.35) / 1.35}
