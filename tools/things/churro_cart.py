# A shopping cart turned into a churro stall, and the two things that move with the woman behind it.
# The cart is the sort that stands in the mezzanine all winter: a board laid over the basket, a
# warmer and a plexiglass case on it with the sliding door at the back left open where her tongs go
# in, a narrow work shelf behind the case for bags and sugar, her cooler and a crate of drinks
# underneath, a milk crate to sit on and her tote beside it. She herself is a scanned body in her
# own skirt and boots, scaled whole to about 1.50 (tools/playing/churro_cart.py); what is built
# for her here is the padded jacket and apron out of her own triangles, a knit hat over her dark
# hair, and the tongs in her right hand. src/more/churro_cart.h places those.
import math
try:
    # The shade bake samples every face on its own, so plain cloth comes out as a checker of faces
    # that disagree at the seams. Averaging the shade at each shared point makes it continuous.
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
def P(x, y, z): return (x, -z, y)   # a place on a body (x to her left, y up, z in front) as this mesh wants it

def grid(m, rows, mat, r=FULL, both=True, flip=False):
    # Rows of points top to bottom, each the same length, one continuous map and normals averaged
    # at every point, because knit has no facets in it.
    R0 = [[V3(q) for q in row] for row in rows]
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

def shell(m, levels, mat, r=FULL, n=32, fold=0.):
    # Clothing round a body. A level is (height, half width, how far the front and back are from
    # the middle, middle), with the angle 0 in front of her.
    rows = []
    for h, rx, rz, cz in levels:
        row = []
        for j in range(n + 1):
            a = -math.pi + 2 * math.pi * j / n
            w = 1 + fold * math.sin(a * 9 + h * 4.0)
            row.append((-.008 + rx * w * math.sin(a), -(cz + rz * w * math.cos(a)), h))
        rows.append(row)
    grid(m, rows, mat, r, both=False, flip=True)
    return rows

def hat(m):
    # A dark knit hat with the brim turned up, over dark hair tied back. The levels
    # are measured off her scaled head in the waiting frame of her pose, forehead at z .132 and the
    # back of her hair at -.130 where the brim sits; the header carries it back with her head as
    # she looks up, which is most of what her head does between the two frames.
    shell(m, [(1.528, .026, .046, -.010), (1.512, .058, .083, -.004), (1.484, .079, .107, .004),
              (1.452, .096, .126, .008), (1.426, .099, .131, .010)], 'soft_churro_hat', (0, 0, 1, .66), fold=.010)
    shell(m, [(1.456, .104, .137, .008), (1.426, .105, .138, .009), (1.402, .102, .134, .009)],
          'soft_churro_hat', (0, .66, 1, 1), fold=.006)
    return []

def tongs(m):
    # Kitchen tongs built round the grip in her right hand, which is the origin, reaching .27 in
    # front of it and dropping a little on the way: two flat arms out of the bent spring behind her
    # hand, the ring that locks them, and scalloped ends that are open a finger's width, the way
    # tongs hang in a hand that is not squeezing them yet.
    for s_ in (1, -1):
        back, tip = s_ * .016, s_ * .008
        slab(m, V3((back - .006, .060, .002)), (tip - back, -.262, -.024), (.012, 0, .001), (0, 0, .003), 'brushed', r=(0, 0, .4, .1))
        slab(m, V3((s_ * .010 - .011, -.190, -.020)), (s_ * -.003, -.082, -.007), (.022, 0, .001), (0, 0, .0025), 'brushed', r=(0, 0, .3, .1))
        for i in range(4):      # the scallops on the gripping end
            rod(m, (s_ * .007 - .009 + i * .006, -.270, -.027), (s_ * .007 - .009 + i * .006, -.280, -.028), .0022, 'brushed', 5)
    pts = [(-.016, .060, .004), (-.018, .084, .006), (-.008, .098, .007), (0, .102, .007), (.008, .098, .007), (.018, .084, .006), (.016, .060, .004)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .0038, 'brushed', 6)          # the spring
    for a, b in (((-.022, .030, .009), (.022, .030, .009)), ((-.022, .030, -.005), (.022, .030, -.005)),
                 ((-.022, .030, -.005), (-.022, .030, .009)), ((.022, .030, -.005), (.022, .030, .009))):
        rod(m, a, b, .0024, 'steel', 5)                                       # the locking ring, slid back
    return []

def build(m):
    # --- the shopping cart: wire basket, wider at the top, on its own frame
    def rim(h, a, b): return [(-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]
    levels = [(.64, .34, .19), (.76, .39, .22), (.88, .44, .25), (1.00, .48, .27)]
    for h, a, b in levels:
        r = rim(h, a, b)
        for i in range(4): rod(m, r[i], r[(i + 1) % 4], .006 if h < 1 else .009, 'brushed', 5)
    for i in range(15):       # uprights, front and back
        t = -1 + i / 7
        for s in (-1, 1): rod(m, (t * .34, s * .19, .64), (t * .48, s * .27, 1.00), .0035, 'brushed', 4)
    for i in range(9):
        t = -1 + i / 4
        for s in (-1, 1): rod(m, (s * .34, t * .19, .64), (s * .48, t * .27, 1.00), .0035, 'brushed', 4)
    for i in range(11): rod(m, (-.34 + i * .068, -.19, .64), (-.34 + i * .068, .19, .64), .0035, 'brushed', 4)
    for x, d in ((-.38, -.20), (-.38, .20), (.40, -.22), (.40, .22)):     # legs splaying to the wheels
        rod(m, (x * .82, d * .85, .66), (x, d, .13), .011, 'brushed', 6)
        m.box(x - .03, x + .03, d - .03, d + .03, .10, .15, 'steel', scale=.12)
        rod(m, (x, d - .026, .065), (x, d + .026, .065), .062, 'prop_rubber', 13)
        rod(m, (x, d - .032, .065), (x, d + .032, .065), .020, 'brushed', 8)
    for i in range(9): rod(m, (-.36 + i * .09, -.20, .24), (-.36 + i * .09, .20, .24), .004, 'brushed', 4)   # low rack
    for s in (-1, 1):
        rod(m, (-.36, s * .20, .24), (.38, s * .20, .24), .007, 'brushed', 5)
        rod(m, (.48, s * .27, 1.00), (.58, s * .24, 1.06), .009, 'brushed', 6)
    tube(m, (.58, -.24, 1.06), 'd', .017, .48, 'flat_churro_cart', 10, rr=(.75, 0, 1, .25))   # the red handle
    m.box(.44, .50, -.14, .14, .78, .98, 'dark', scale=.3)               # child seat flap, folded
    # what rides underneath: a cooler, a crate of drinks and the battery the warmer runs off
    m.box(-.34, .02, -.19, .19, .25, .58, 'flat_churro_cart', r=(0, .5, .5, 1))
    m.box(-.36, .04, -.21, .21, .56, .62, 'cream', scale=.4)
    rod(m, (-.30, -.21, .60), (-.02, -.21, .60), .010, 'cream', 6)
    m.box(.08, .38, -.17, .17, .25, .46, 'flat_churro_cart', r=(.5, .5, 1, 1))
    for i in range(6):
        x, d = .13 + (i % 3) * .09, -.07 + (i // 3) * .14
        tube(m, (x, d, .42), 'h', .032, .13, 'flat_churro_cart', 12, rr=(.75, 0, 1, .25) if i % 2 else (0, .5, .25, .75))
        disc(m, (x, d, .551), .028, 'brushed', FULL, 12)
    m.box(-.46, -.26, .10, .26, .24, .44, 'car_dark', scale=.3)               # the battery
    m.box(-.43, -.39, .13, .17, .44, .475, 'red_steel', scale=.1); m.box(-.33, -.29, .13, .17, .44, .475, 'dark', scale=.1)
    # --- a board over the basket, the warmer on it, and the case
    m.box(-.50, .41, -.29, .34, .996, 1.015, 'flat_churro_board', r=FULL)
    x0, x1, d0, d1, h0, h1 = -.48, .36, -.28, .08, 1.015, 1.260
    m.box(x0, x1, d0, d1, h0, 1.065, 'brushed', scale=.5)                     # the warmer
    for i in range(13): m.box(-.43 + i * .038, -.414 + i * .038, d0 - .003, d0, 1.032, 1.042, 'dark', scale=.1)   # its vents
    tube(m, (.24, d0 - .016, 1.040), 'd', .015, .016, 'dark', 12)             # the knob, and its lamp
    ball(m, (.295, d0 - .006, 1.040), (.007, .005, .007), 'red_steel', FULL, 8, 6)
    m.top(1.067, x0 + .012, x1 - .012, d0 + .012, d1 - .012, 'shiny_churro_cart', FULL)   # foil lining
    # four foil trays of churros. One churro is a hand and a half of ridged dough with sugar on it,
    # and a tray is rows of them nested into each other, never quite in line and never all there:
    # the front trays have been sold down, the back one at her right is the one her tongs are over.
    rng = np.random.default_rng(8)
    def churro(a, b):
        # No churro is straight and none is the same thickness at both ends, which is most of the
        # difference between a tray of them and a stack of dowels.
        a, b = V3(a), V3(b); mid = (a + b) / 2 + V3((0, rng.uniform(-.012, .012), rng.uniform(-.004, .009)))
        rr = (rng.random() * .4, 0, .6 + rng.random() * .4, 1)
        r1 = rod(m, tuple(a), tuple(mid), .0155, 'soft_churro_cart', 10, rr=rr, r2=.0175)
        r2 = rod(m, tuple(mid), tuple(b), .0175, 'soft_churro_cart', 10, rr=rr, r2=.0145)
        m.capped(r1[0], 'cream', (.3, .3, .6, .6), False); m.capped(r2[1], 'cream', (.3, .3, .6, .6), True)
    for (cx, dd, layers, gone) in ((-.27, -.185, 3, .68), (.15, -.185, 3, .52), (-.27, -.015, 3, .28), (.15, -.015, 3, .44)):
        m.box(cx - .195, cx + .195, dd - .080, dd + .080, 1.065, 1.080, 'shiny_churro_cart', r=FULL)
        for s_ in (-1, 1):
            m.box(cx - .195, cx + .195, dd + s_ * .080 - .004, dd + s_ * .080 + .004, 1.080, 1.098, 'shiny_churro_cart', r=FULL)
            m.box(cx + s_ * .195 - .004, cx + s_ * .195 + .004, dd - .080, dd + .080, 1.080, 1.098, 'shiny_churro_cart', r=FULL)
        for layer in range(layers):
            for i in range(5):
                if rng.random() < gone * (layer / max(layers - 1, 1)) ** 2: continue
                d = dd - .066 + i * .033 + (layer % 2) * .015 + rng.uniform(-.007, .007)
                h = 1.094 + layer * .029 + rng.uniform(-.006, .006)
                long = rng.uniform(.30, .38); x_ = cx + rng.uniform(-.030, .030)
                a = (x_ - long / 2, d + rng.uniform(-.022, .022), h + rng.uniform(-.006, .006))
                b = (x_ + long / 2, d + rng.uniform(-.022, .022), h + rng.uniform(-.006, .006))
                churro(a, b)
        for i in range(2):    # the ones on top, put down across the rows at a slight angle
            if rng.random() < gone: continue
            d = dd + rng.uniform(-.04, .04); h = 1.094 + layers * .029
            a = (cx - .15 + rng.uniform(-.02, .02), d - .028, h); b = (cx + .16, d + .030, h + rng.uniform(-.005, .005))
            churro(a, b)
    for x in (x0, x1):
        for d in (d0, d1): m.box(x - .008, x + .008, d - .008, d + .008, 1.065, h1, 'brushed', scale=.2)
    for h in (1.065, h1 - .015):
        m.box(x0, x1, d0 - .008, d0 + .008, h, h + .015, 'brushed', scale=.3); m.box(x0, x1, d1 - .008, d1 + .008, h, h + .015, 'brushed', scale=.3)
        for x in (x0, x1): m.box(x - .008, x + .008, d0, d1, h, h + .015, 'brushed', scale=.3)
    m.box(-.057, -.043, d0 - .007, d0 + .007, 1.065, h1, 'brushed', scale=.2)  # where the two front sheets meet
    m.front(d0 - .002, x0 + .009, x1 - .009, 1.080, h1 - .015, 'decal_churro_cart', FULL, -1)
    for s_, x in ((-1, x0 - .002), (1, x1 + .002)): m.side(x, d0 + .009, d1 - .009, 1.080, h1 - .015, 'decal_churro_cart', FULL, s_)
    m.top(h1 - .002, x0 + .009, x1 - .009, d0 + .009, d1 - .009, 'decal_churro_cart', FULL)
    m.box(x0, x1, -.108, -.092, h1 - .004, h1 + .006, 'brushed', scale=.3)    # the strip across the top
    # the back: tracks, and the sliding door pushed over to her left, so the right half is open
    m.box(.015, x1 - .008, d1 - .005, d1 + .006, 1.088, h1 - .022, 'decal_churro_cart', r=FULL)
    m.box(.010, .026, d1 - .008, d1 + .010, 1.084, h1 - .018, 'brushed', scale=.2)
    m.box(x1 - .026, x1 - .010, d1 - .008, d1 + .010, 1.084, h1 - .018, 'brushed', scale=.2)
    ball(m, (.042, d1 + .018, 1.18), (.009, .007, .015), 'dark', FULL, 8, 6)  # the door's finger pull
    # --- the work shelf behind the case. Its top is 1.040 and her left palm is flat on it at x .26,
    # so the bags, the sugar and the napkins all keep out of that piece of it.
    m.box(x0, .40, .08, .35, 1.015, 1.040, 'brushed', scale=.5)
    m.box(x0, .40, .342, .356, 1.040, 1.062, 'brushed', scale=.3)             # the lip at her edge
    for x in (-.40, .32):
        rod(m, (x, .33, 1.02), (x, .24, .90), .008, 'steel', 6)               # what holds the overhang up
    for i in range(7):    # paper bags, flat, each a hair out of line
        o = (i % 3 - 1) * .006
        m.box(-.015 + o, .135 + o, .175 + (i % 2) * .005, .325, 1.040 + i * .0035, 1.044 + i * .0035, 'flat_churro_cart', r=(.5, 0, .75, .25))
    tube(m, (.175, .135, 1.040), 'h', .034, .115, 'brushed', 16)              # the sugar shaker
    tube(m, (.175, .135, 1.155), 'h', .036, .018, 'steel', 16); disc(m, (.175, .135, 1.174), .033, 'steel', FULL, 16)
    for i in range(6):     # napkins, in a flat stack at the far end
        m.box(-.455 + (i % 2) * .006, -.375, .175, .305, 1.040 + i * .004, 1.045 + i * .004, 'flat_churro_cart', r=(.5, .25, .75, .5))
    m.box(-.16, -.05, .24, .335, 1.040, 1.058, 'flat_churro_cart', r=(.5, .25, .75, .5))   # her towel, folded
    # a spare bundle of bags in the basket end, by the handle, still in its wrapper
    m.box(.395, .49, -.12, .02, .94, 1.020, 'flat_churro_cart', r=(.5, 0, .75, .25))
    m.box(.395, .49, -.062, -.040, .935, 1.026, 'dark', scale=.2)
    # the card with the price, hand lettered and wired to the front of the basket where it does not
    # hide the churros, leaning the way the basket leans
    slab(m, V3((-.174, -.262, .760)), (.34, 0, .006), (.004, -.038, .235), (0, .005, 0), 'flat_churro_cart',
         r=(.5, .25, .75, .5), faces={'f': (0, 0, .5, .5)})
    for x in (-.13, .13): rod(m, (x, -.302, .99), (x, -.272, 1.005), .0028, 'steel', 5)
    # her milk crate to sit on, against the wall at her right, and her tote on the tiles beside it
    m.box(-.80, -.47, .24, .57, 0, .33, 'flat_churro_cart', r=(.5, .5, 1, 1))
    m.box(-.82, -.45, .22, .59, .33, .365, 'flat_churro_cart', r=(.5, .5, 1, .75))
    m.box(-.78, -.49, .26, .55, .365, .395, 'flat_churro_cart', r=(.75, .25, 1, .5))   # a folded blanket on it
    m.box(-.78, -.48, -.06, .07, 0, .31, 'flat_churro_cart', r=(.75, .25, 1, .5))   # her tote, on the tiles
    m.box(-.765, -.495, -.045, .055, .31, .335, 'dark', scale=.2)                  # its open top
    m.box(-.72, -.54, -.068, -.060, .07, .22, 'flat_churro_cart', r=(.75, .30, 1, .45))   # the pocket on it
    for s_ in (-1, 1):
        pts = [(-.63 + s_ * .09, -.04, .32), (-.63 + s_ * .10, -.01, .45), (-.63 + s_ * .07, .03, .48), (-.63 + s_ * .09, .05, .33)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .008, 'dark', 6)          # its straps, fallen in
# What she wears is her own triangles pushed out and baked in her pose frames (tools/clothes.py),
# so the padded jacket bends where her arms bend and the apron over it is never left behind. The
# jacket is an ordinary dark quilted winter jacket to her hips, of the sort in every photo of the
# women who do this job; the apron is only the front of her, narrow at the bib and wider below
# the waist, with the pocket her money goes in. Thick tights cover her legs from under the skirt down into her boots, front and back. Her own skirt and boots stay hers.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from clothes import pieces as worn_pieces
def _worn(m, fn): fn(m); return []
PIECES = {'churro_cart_hat': hat, 'churro_cart_tongs': tongs,
          **{name: (lambda fn: lambda m: _worn(m, fn))(fn) for name, fn in worn_pieces(
              'churro_worn', 'Female_Adult_15', ('playing', 1),
              [dict(region='top', cloth='soft_churro_jacket', out=.030, hem=.014, underarm=.012, length=.090, smooth=2),
               dict(region=(1, 2), cloth='soft_churro_apron', out=.048, hem=.006, height=(.68, 1.18), smooth=1,
                    keep=lambda c, n: n[2] > .22 and -.01 < c[2] < .16 and abs(c[0]) < (.115 if c[1] > 1.02 else .175)),
               dict(region=(0,), cloth='soft_churro_tights', out=.008, hem=.002, height=(.20, .40), smooth=1)],
              frames=5).items()}}

def paint():
    rng = np.random.default_rng(21); pic = Image.new('RGB', (512, 512), (200, 200, 198)); q = ImageDraw.Draw(pic)
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    # the price card, marker on the back of a piece of card, taped at the corners and rained on once
    q.rectangle((0, 0, 256, 256), fill=(240, 234, 220))
    for _ in range(26):
        x, y = rng.uniform(0, 256), rng.uniform(0, 256); q.ellipse((x, y, x + rng.uniform(6, 42), y + rng.uniform(4, 18)), fill=(232, 222, 200))
    q.rectangle((7, 7, 249, 249), outline=(52, 56, 92), width=5)
    q.text((128, 18), 'CHURROS', font=cond(58), fill=(34, 40, 96), anchor='ma')
    q.text((82, 82), '$3', font=cond(104), fill=(182, 34, 28), anchor='ma')
    q.text((188, 104), '3 por', font=cond(38), fill=(34, 40, 96), anchor='ma')
    q.text((188, 140), '$8', font=cond(52), fill=(182, 34, 28), anchor='ma')
    q.text((128, 202), 'calientes', font=cond(40), fill=(34, 40, 96), anchor='ma')
    q.rectangle((0, 0, 66, 24), fill=(222, 210, 186)); q.rectangle((192, 0, 256, 24), fill=(222, 210, 186))   # tape
    # kraft paper bags, with the fold and the serrated top
    q.rectangle((256, 0, 384, 128), fill=(198, 166, 128))
    for i in range(22): q.line((256, i * 6, 384, i * 6), fill=(176, 144, 108), width=2)
    q.rectangle((256, 0, 384, 16), fill=(178, 146, 112))
    for x in range(256, 384, 8): q.polygon([(x, 16), (x + 4, 6), (x + 8, 16)], fill=(160, 128, 94))
    q.line((282, 0, 282, 128), fill=(168, 136, 100), width=3); q.line((358, 0, 358, 128), fill=(168, 136, 100), width=3)
    q.rectangle((384, 0, 512, 128), fill=(178, 40, 36))                      # the handle
    for _ in range(40):
        x, y = rng.uniform(384, 512), rng.uniform(0, 128); q.line((x, y, x + rng.uniform(4, 26), y), fill=(146, 32, 30), width=2)
    q.rectangle((256, 128, 384, 256), fill=(234, 232, 226))                  # napkins and her towel
    for y in range(128, 256, 5): q.line((256, y, 384, y), fill=(218, 215, 206), width=1)
    q.rectangle((256, 226, 384, 236), fill=(70, 96, 140)); q.rectangle((256, 242, 384, 248), fill=(70, 96, 140))
    q.rectangle((384, 128, 512, 256), fill=(58, 62, 76))                     # her tote and the blanket
    for x in range(384, 512, 4): q.line((x, 128, x, 256), fill=(50, 54, 68), width=1)
    for y in (160, 176, 224): q.rectangle((384, y, 512, y + 8), fill=(124, 66, 60))
    q.rectangle((0, 256, 256, 512), fill=(44, 82, 132))                      # the cooler
    q.rectangle((0, 300, 256, 322), fill=(34, 66, 108)); q.rectangle((96, 356, 160, 404), fill=(220, 224, 228), outline=(90, 96, 104), width=3)
    for i in range(160):
        x, y = rng.random() * 256, 256 + rng.random() * 256; q.line((x, y, x + rng.normal(0, 26), y + rng.normal(0, 5)), fill=(30, 58, 96) if rng.random() < .6 else (84, 116, 158), width=2)
    q.rectangle((256, 256, 512, 512), fill=(38, 40, 44))                     # a milk crate
    for y in range(270, 500, 34): q.rectangle((266, y, 502, y + 14), fill=(60, 64, 70))
    for x in range(286, 500, 36): q.rectangle((x, 262, x + 12, 506), fill=(60, 64, 70))
    q.rectangle((256, 256, 512, 282), fill=(74, 78, 84))
    a = np.asarray(pic, 'f4') / 255; a *= (.84 + .16 * noise(512, 512, [(80, 1), (10, .5)], 6))[..., None]
    foil = .62 + .38 * noise(256, 256, [(7, 1), (3, .7)], 13); foil = np.dstack([foil] * 3) * np.array((1, 1.01, 1.04))
    # a churro: the picture goes round it across and along it down, so the ridges the dough came out
    # of the press with run the length of it, browned harder on their edges, and sugar sits in the
    # grooves and wherever else it landed
    s = np.random.default_rng(2); ch = np.zeros((256, 256, 3), 'f4')
    ridge = .5 + .5 * np.sin(np.arange(256)[None, :] / 256 * 2 * np.pi * 8)
    along = .90 + .20 * noise(256, 256, [(46, 1), (9, .6), (3, .4)], 4)
    ch[:] = np.array((.67, .46, .23)) * (0.80 + .28 * ridge)[..., None] * along[..., None]
    ch += np.array((.07, .035, .008)) * (ridge ** 3)[..., None]
    dust = np.clip((noise(256, 256, [(7, 1), (3, .8)], 12) - .34) * 1.5, 0, 1) * (1.15 - .55 * ridge)
    ch = ch * (1 - .62 * dust[..., None]) + np.array((.88, .81, .70)) * (.62 * dust[..., None])   # sugar, dusted on
    ch[s.random((256, 256)) > .996] = (.34, .18, .07)                        # a dark spot from the oil, here and there
    # plexiglass that has been wiped, breathed on and stood over something hot all morning
    g = np.zeros((256, 256, 4), 'f4'); g[..., :3] = (.80, .86, .89); y, x = np.mgrid[:256, :256]
    g[..., 3] = .03 + .20 * np.exp(-(((x - y * .5 - 40) / 20) ** 2)) + .10 * np.exp(-(((x - y * .5 - 190) / 30) ** 2))
    g[..., 3] += .16 * np.clip((y - 168) / 88, 0, 1) ** 2 * (.5 + .5 * noise(256, 256, [(18, 1), (4, .6)], 5))   # steam low on it
    for i in range(28):    # drips running down through the steam
        cx = int(s.uniform(0, 256)); top = int(s.uniform(150, 210)); long = int(s.uniform(18, 70))
        g[top:min(top + long, 256), max(cx - 1, 0):cx + 2, 3] += .07
    g[..., 3] += .05 * noise(256, 256, [(36, 1)], 7)
    # charcoal knit, ribs round her head and a grey stripe in the turned up brim
    knit = Image.new('RGB', (256, 256), (46, 46, 52)); d = ImageDraw.Draw(knit)
    for x in range(256): d.line((x, 0, x, 256), fill=(62, 62, 70) if (x // 5) % 2 else (32, 32, 38), width=1)
    for y in range(0, 256, 4): d.line((0, y, 256, y), fill=(38, 38, 44), width=1)
    d.rectangle((0, 190, 256, 202), fill=(150, 150, 156)); d.rectangle((0, 210, 256, 217), fill=(150, 150, 156))
    for x in range(256):
        if (x // 5) % 2 == 0: d.line((x, 188, x, 220), fill=(118, 118, 124), width=1)
    hat_pic = np.asarray(knit, 'f4') / 255 * (.82 + .30 * noise(256, 256, [(40, 1), (5, .6)], 19))[..., None]
    # the plywood board over the basket, pale, with its grain and the rings of everything put on it
    yy, xx = np.mgrid[0:256, 0:256]
    grain = .92 + .10 * np.sin(yy / 256 * 90 + 3 * noise(256, 256, [(60, 1)], 23)) + .10 * noise(256, 256, [(24, 1), (5, .5)], 24)
    board = np.dstack([grain] * 3) * np.array((.78, .66, .48))
    for cx, cy, rr in ((60, 70, 26), (190, 150, 20), (120, 210, 30)):
        ring_ = np.abs(np.hypot(xx - cx, yy - cy) - rr) < 3; board[ring_] *= .82
    board[:8] *= .78; board[-8:] *= .78
    # her jacket: dark quilted nylon, the channels puffing between their seams, a zip up the front
    # (the front of her is the left half of the picture, its middle at a quarter) and a collar
    pic = Image.new('RGB', (512, 512), (52, 46, 42)); d = ImageDraw.Draw(pic)
    for y in range(512):
        puff = .72 + .42 * abs(np.sin((y / 512 * 7.5 + .12) * np.pi)) ** .7
        d.line((0, y, 512, y), fill=tuple(int(v * puff) for v in (66, 58, 50)), width=1)
    for i in range(9): d.line((0, i * 68 + 8, 512, i * 68 + 8), fill=(30, 27, 25), width=4)
    d.rectangle((0, 0, 512, 42), fill=(44, 39, 36)); d.line((0, 42, 512, 42), fill=(26, 24, 22), width=5)   # the collar
    d.rectangle((121, 36, 135, 512), fill=(34, 32, 30))                       # the zip
    for y in range(44, 512, 7): d.line((124, y, 132, y), fill=(150, 148, 142), width=2)
    d.rectangle((122, 74, 134, 104), fill=(120, 118, 112))                    # its pull, done up to her chin
    for x in (44, 178): d.line((x, 392, x + 44, 376), fill=(30, 27, 25), width=7)   # pocket mouths
    jacket = np.asarray(pic, 'f4') / 255 * (.84 + .26 * noise(512, 512, [(70, 1), (6, .6)], 31))[..., None]
    # her apron: faded blue cotton gone grey with washing, a divided pocket across the front where
    # the money is, stitching, and the marks a morning of sugar and foil trays leaves on it
    pic = Image.new('RGB', (512, 512), (86, 100, 118)); d = ImageDraw.Draw(pic)
    for x in range(0, 512, 3): d.line((x, 0, x, 512), fill=(78, 92, 110), width=1)
    for y in range(0, 512, 3): d.line((0, y, 512, y), fill=(94, 108, 126), width=1)
    d.rectangle((66, 282, 190, 402), fill=(76, 90, 108))                      # the pocket
    d.rectangle((66, 282, 190, 402), outline=(52, 64, 82), width=5); d.rectangle((66, 282, 190, 300), fill=(52, 64, 82))
    d.line((128, 300, 128, 402), fill=(52, 64, 82), width=5)
    for inset in (8, 14): d.rectangle((66 + inset, 282 + inset, 190 - inset, 402 - inset), outline=(120, 132, 146), width=2)
    d.line((0, 258, 256, 258), fill=(52, 64, 82), width=9)                    # the waistband
    d.line((0, 250, 256, 250), fill=(120, 132, 146), width=2); d.line((0, 268, 256, 268), fill=(120, 132, 146), width=2)
    a_ = np.asarray(pic, 'f4')
    a_ *= (.78 + .34 * noise(512, 512, [(80, 1), (12, .6), (3, .4)], 33))[..., None]
    a_[380:] *= np.linspace(1, .80, 132)[:, None, None]
    apron = np.clip(a_, 0, 255) / 255
    return {'flat_churro_cart': a, 'shiny_churro_cart': foil, 'soft_churro_cart': ch,
            'decal_churro_cart': g, 'soft_churro_hat': hat_pic, 'flat_churro_board': board, 'soft_churro_jacket': jacket, 'soft_churro_apron': apron, 'soft_churro_tights': np.full((128, 128, 3), (.10, .10, .12), 'f4') * (.80 + .35 * noise(128, 128, [(18, 1), (3, .7)], 37))[..., None]}

def hear():
    # Only the tongs. She does not call out and nothing is frying, so what there is to hear is the
    # ends of the tongs coming up off the foil tray when somebody stops, and the tray settling.
    sr = 48000; r = np.random.default_rng(17); x = np.zeros(int(sr * .55))
    def ring(at, hz, loud, decay):
        n = int(sr * .4); t = np.arange(n) / sr
        x[int(at * sr):int(at * sr) + n] += np.sin(2 * np.pi * hz * t + r.uniform(0, 6)) * np.exp(-t * decay) * loud
    for hz, loud, decay in ((3150, .30, 46), (4720, .20, 62), (6890, .12, 90), (1180, .10, 30)): ring(0, hz, loud, decay)
    for hz, loud, decay in ((3410, .16, 54), (5260, .09, 80)): ring(.085, hz, loud, decay)
    n = int(sr * .09); t = np.arange(n) / sr
    x[:n] += (r.normal(0, 1, n) - np.roll(r.normal(0, 1, n), 1)) * np.exp(-t * 90) * .10    # foil, crinkling
    x[:int(sr * .3)] += np.sin(2 * np.pi * 132 * np.arange(int(sr * .3)) / sr) * np.exp(-np.arange(int(sr * .3)) / sr * 20) * .05
    for delay, gain in ((.058, .18), (.129, .09), (.27, .04)):                # the tiled hall, a little of it
        y = np.zeros_like(x); y[int(sr * delay):] = x[:-int(sr * delay)] * gain; x = x + y
    return {'churro_cart_tongs.wav': x / max(np.abs(x).max(), 1e-6) * .36}
