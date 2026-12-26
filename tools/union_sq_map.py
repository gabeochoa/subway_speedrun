# 14 St-Union Sq as it really is: every floor, stair and gate line, read off the station map that Sabrina J. Mielke drew
# from 3D scans in 2024, https://commons.wikimedia.org/wiki/File:14_St-Union_Square_(NYC_subway_station_map).png
# The map is CC BY-SA 4.0, and so is this file.
#
# Everything here is in map units: the picture scaled to 958 wide, u to the right and v down. place() turns them into
# metres, x east along 14 St and d uptown. Heights are metres above the L platform, off the side view on the same map.
import math
import numpy as np

UNIT = .267                                  # metres, from the published platform lengths and the MTA's own entrance coordinates
U0, V0, TILT = 364.2, 851.9, math.radians(.31)     # the middle of the L platform, and how far the map is from straight
def place(u, v):
    a, b = (u - U0) * UNIT, (v - V0) * UNIT; c, s = math.cos(TILT), math.sin(TILT); return a * c + b * s, a * s - b * c

LEAN = math.radians(19.4)                    # Broadway cuts across the grid
def B(t, s):
    """Broadway's own ruler: t across it to the east, s along it to the south."""
    return s * math.sin(LEAN) + t * math.cos(LEAN), s * math.cos(LEAN) - t * math.sin(LEAN)

# ---- how high things are.  Broadway's platforms and the mezzanine over them all lean the same way, 2.5 in a hundred
def south_of(u, v): return u * math.sin(LEAN) + v * math.cos(LEAN)                                    # B's s, for any spot
bway = lambda u, v: 11.6 - south_of(u, v) * .006733
north = lambda u, v: bway(u, v) + 3.45                                                                # the mezzanine north of the ramp
south = lambda u, v: bway(u, v) + 2.95                                                                # and south of it.  The elevators there climb 3.10
def ramp(u, v): return bway(u, v) + 3.45 - .50 * min(1, max(0, (south_of(u, v) - 671.7) / 17.6))
def lex_at(s): return 5.07 + .004 * (s - 121) + .099 * math.log1p(math.exp(min(60., (s - 121) / 5)))    # the four tracks of the 4 5 6 fall to the south, and level off where the mezzanine crosses over them, just clear of the trains
def lex(u, v): return lex_at(LEX.find(*place(u, v))[0])
lex_mezz = lambda u, v: 8.03 + .0095 * max(0, 811 - v)                                                # the one over the 4 5 6 rises a little to the north
flat = lambda h: (lambda u, v: h)
def slope(a, ha, b, hb):
    """From one height to another between two points, and level across."""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = dx * dx + dy * dy
    return lambda u, v: ha + (hb - ha) * min(1, max(0, ((u - a[0]) * dx + (v - a[1]) * dy) / n))
def off(u, v, a, b): return abs((u - a[0]) * (b[1] - a[1]) - (v - a[1]) * (b[0] - a[0])) / math.dist(a, b)      # how far from a line
def seam(f, g, a, b, deep):
    """One height along the edge from a to b, turning into another over this far, so rooms meet without a step."""
    def h(u, v): k = min(1, off(u, v, a, b) / deep); return f(u, v) * (1 - k) + g(u, v) * k
    return h
def between(f, a, b, g, c, d):
    """One height along the edge from a to b, another along the one from c to d, and an even slope from one to the other."""
    def h(u, v): p, q = off(u, v, a, b), off(u, v, c, d); return (f(u, v) * q + g(u, v) * p) / (p + q)
    return h
over_n = slope((516, 687), 9.40, (615, 637), 9.72)
link_w = seam(south, slope((371, 694), 9.31, (434, 667), 9.58), (357.7, 684), (385.4, 703.7), 24); link_e = seam(over_n, slope((434, 667), 9.58, (516, 687), 9.40), (516, 673.5), (505.7, 700), 20)
down_cut = between(over_n, (530.3, 704), (505.7, 700), lex_mezz, (590.8, 811), (543.8, 819)); down_west = seam(south, slope((281, 745), 9.20, (279.5, 783), 8.35), (283.7, 738.7), (288, 752.4), 8); up_pk = seam(link_w, flat(9.65), (403.4, 640.4), (417.5, 645.7), 18)

# ---- the platform edges, north to south
LEX_DOWN = [(515.8, 356), (512.8, 400), (511.3, 458), (512.3, 520), (518.7, 581), (532.0, 632), (544.5, 668), (557.8, 699), (572.8, 730), (588.0, 760), (613.0, 800), (637.5, 835), (660.0, 866)]
LEX_DOWN_W = [(508.5, 356.4), (506.9, 368.2), (504.9, 375.1), (502.6, 420), (501.0, 457.9), (500.4, 490), (500.6, 520.2), (502.0, 550), (505.0, 581.5), (508.8, 605), (513.6, 627.0), (519.5, 645), (527.0, 665.0), (541.4, 697.0), (557.2, 730.2), (573.0, 758.3), (594.1, 791.5), (602.0, 802.3), (628.0, 838.0), (654.2, 870.0), (686.0, 907.0)]
LEX_DOWN_E = [(524.6, 356.4), (523.2, 400), (521.5, 448.0), (521.6, 470.0), (523.1, 506.3), (525.6, 534.5), (529.8, 567.3), (533.6, 588.5), (538.5, 608), (543.3, 625.5), (550.4, 645.5), (558.7, 666.8), (573.4, 700.4), (587.4, 731.9), (597.4, 751.4), (603.0, 762.0), (622.0, 794.0), (645.0, 832.0), (665.6, 864.5), (688.5, 904.7)]
LEX_UP = [(584.8, 640), (592.0, 652), (603.0, 672), (617.0, 697), (638.0, 733), (652.0, 758), (672.0, 794), (690.0, 824), (712.0, 857), (735.0, 892), (780.0, 960), (800.0, 989), (827.0, 1031), (855.0, 1078), (877.0, 1117), (897.0, 1152)]
LEX_UP_W = [(575.6, 630.4), (578.0, 640.1), (581.8, 650.4), (601.7, 696.2), (612.8, 718.8), (636.3, 760.3), (651.2, 784.8), (672.0, 818.0), (692.8, 851.8), (701.0, 866.0), (720.6, 897.0), (762.7, 962.6), (778.5, 985.9), (802.8, 1019.3), (827.6, 1059.7), (868.9, 1130.4), (884.5, 1156.0)]
LEX_UP_E = [(586.9, 626.5), (594.9, 639.4), (603.6, 654.6), (625.0, 692.0), (650.0, 735.5), (675.0, 779.0), (697.8, 817.6), (733.0, 875.6), (770.0, 932.0), (815.7, 1001.4), (835.2, 1032.4), (865.6, 1083.0), (883.4, 1113.8), (901.5, 1147.6)]
class Line:
    """A smooth line through some places in the station, measured along it in metres."""
    def __init__(self, pts, soft=7.):
        p = np.array(pts, 'f8'); a, b = (p[0] - p[1]) / np.linalg.norm(p[0] - p[1]), (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2]); p = np.vstack([p[0] + a * 4 * soft, p, p[-1] + b * 4 * soft])
        p = self.even(p, .5); k = np.exp(-.5 * (np.arange(-round(6 * soft), round(6 * soft) + 1) * .5 / soft) ** 2); k /= k.sum(); n = len(k) // 2
        q = np.vstack([p[0] + (p[0] - p[1]) * i for i in range(n, 0, -1)] + [p] + [p[-1] + (p[-1] - p[-2]) * i for i in range(1, n + 1)]); q = np.stack([np.convolve(q[:, i], k, 'valid') for i in (0, 1)], 1); m = round(8 * soft)
        self.p = self.even(q[m:-m], 1.); self.long = len(self.p) - 1.
    @staticmethod
    def even(p, step): d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); s = np.arange(0, d[-1] + 1e-9, step); return np.stack([np.interp(s, d, p[:, i]) for i in (0, 1)], 1)
    def way(self, s): i = min(len(self.p) - 2, max(1, int(round(s)))); w = self.p[i + 1] - self.p[i - 1]; return w / np.linalg.norm(w)
    def smooth_way(self, s): k = min(self.long, max(0., s)); i = int(k); a, b = self.way(i), self.way(i + 1); w = a + (b - a) * (k - i); return w / np.linalg.norm(w)
    def at(self, s):
        k = min(self.long - 1e-6, max(0., s)); i = int(k); return self.p[i] + (self.p[i + 1] - self.p[i]) * (k - i) + self.smooth_way(k) * (s - k)
    def put(self, s, t, h=0.): c, w = self.at(s), self.smooth_way(s); return np.array((c[0] + t * w[1], c[1] - t * w[0], h))      # t to the right of it
    def find(self, x, d):
        """How far along it somebody is, and how far to the right."""
        q = np.array((x, d)); s = float(np.argmin(((self.p - q) ** 2).sum(1)))
        for _ in range(4): s += float((q - self.at(s)) @ self.smooth_way(s))
        w = self.smooth_way(s); o = q - self.at(s); return s, float(o[0] * w[1] - o[1] * w[0])
def beside(line, metres):
    """The same line moved over to the right, in map units, going the way it goes."""
    out = []
    for i, p in enumerate(line): a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]; n = math.hypot(b[0] - a[0], b[1] - a[1]); k = metres / UNIT; out.append((p[0] - (b[1] - a[1]) / n * k, p[1] + (b[0] - a[0]) / n * k))
    return out
def middle(a, b):
    """Halfway between two lines that run side by side."""
    out = []
    for p in a: q = min((near(p, r, t) for r, t in zip(b, b[1:])), key=lambda q: math.dist(p, q)); out.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    return out
def near(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; k = min(1, max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return a[0] + k * dx, a[1] + k * dy
# the 4 5 6: one line between the two express tracks, measured uptown, and the edges of both platforms from it
EXPRESS = 3.55                               # from that line to a platform, where only one side has one
_both = [p for p in LEX_DOWN_E if 660 < p[1] < 840]
LEX = Line([place(*p) for p in (beside([p for p in LEX_DOWN_E if p[1] < 640], -EXPRESS) + middle(_both, LEX_UP_W) + beside([p for p in LEX_UP_W if p[1] > 860], EXPRESS))[::-1]])
def edge(line, soft=5):
    """How far to the right of that line this edge is, all along it."""
    q = sorted(LEX.find(*place(*p)) for p in line); s = np.arange(math.ceil(q[0][0]), math.floor(q[-1][0]) + 1.); t = np.interp(s, *zip(*q)); k = np.pad(t, soft, 'edge'); t = np.convolve(k, np.ones(2 * soft + 1) / (2 * soft + 1), 'valid'); return lambda x: float(np.interp(x, s, t))
EDGES = {'lex_down': (edge(LEX_DOWN_W), edge(LEX_DOWN_E)), 'lex_up': (edge(LEX_UP_W), edge(LEX_UP_E))}
ENDS = {n: tuple(sorted(sum(LEX.find(*place(*l[i]))[0] for l in e) / 2 for i in (0, -1))) for n, e in (('lex_down', (LEX_DOWN_W, LEX_DOWN_E)), ('lex_up', (LEX_UP_W, LEX_UP_E)))}   # from the south end to the north end

# ---- rooms: outline, height of the floor, which sheet of the plan it is on (floors on one sheet never overlap)
ROOMS = {
    # the L, and the platforms one level up
    'l':        ([(71.5, 838.1), (656.8, 840.9), (656.8, 866.0), (71.5, 862.7)], flat(0), 'L'),
    'bway_down': ([B(33.6, 173), B(57.4, 173), B(57.4, 869.9), B(57.4, 882.8), B(47.4, 882.8), B(47.4, 869.9), B(33.6, 869.9)], bway, 'P'),
    'bway_up':  ([B(84.0, 171), B(107.8, 171), B(107.8, 875), B(84.0, 875)], bway, 'P'),
    'lex_down': (LEX_DOWN_W + LEX_DOWN_E[:0:-1], lex, 'P'),
    'lex_up':   (LEX_UP_W + LEX_UP_E[::-1], lex, 'P'),
    # Broadway's mezzanine, north to south
    'north_out': ([(112, 174.5), (124.2, 177.3), (135.8, 213.2), (161, 204.2), (177, 198.6), B(101.2, 270), B(42.2, 274.5), (116.3, 249), (104.2, 247.2), (110.2, 194)], lambda u, v: min(13.40, north(u, v)), 'M'),
    'north':    ([B(42.2, 274.5), B(101.2, 270), B(100.6, 310), B(101.3, 330), B(103, 351), B(104.3, 437.2), B(76.6, 437.2), B(45.3, 437.2), B(46, 383.2), B(54.4, 383), B(53.4, 350), B(42.4, 331), B(41.8, 299)], north, 'M'),
    'strip':    ([B(45.3, 437.2), B(76.6, 437.2), B(73.5, 655.8), B(50, 655.8), B(50, 624.5), B(45, 624)], north, 'M'),
    'head':     ([B(41.8, 655.8), B(50, 655.8), B(73.5, 655.8), B(101.6, 655.8), B(101.3, 671.7), B(93.7, 671.7), B(48.2, 671.7), B(42.1, 671.7)], north, 'M'),
    'ramp':     ([B(48.2, 671.7), B(93.7, 671.7), B(93.7, 689.3), B(48.2, 689.3)], ramp, 'M'),
    'hall':     ([B(39.8, 689.3), B(48.2, 689.3), B(93.7, 689.3), B(100.6, 689.3), B(103.4, 724), B(83.8, 724), B(83.9, 762.8), B(106.8, 763.7), (357.7, 684), (385.4, 703.7), (383.7, 722.3), (288, 752.4), (283.7, 738.7), (274.2, 707), (287, 700), (291.5, 697), (291.8, 685.5), (284.3, 673), (281.5, 664.6), B(45, 709.5), B(40.3, 709.2)], south, 'M'),
    'out_pw':   ([(251.3, 676), (263.6, 671.8), (265.6, 677), (277.9, 672.8), (276.2, 666.2), (281.5, 664.6), (284.3, 673), (291.8, 685.5), (291.5, 697), (287, 700), (274.2, 707), (226.5, 724), (221.7, 710.5), (259, 697)], south, 'M'),
    # the way across, past the park's other pavilion, to Lexington
    'link':     ([(357.7, 684), (362, 660.5), (400.5, 644.3), (403.4, 640.4), (417.5, 645.7), (419.6, 641.6), (422.4, 641.6), (426, 651.6), (390.2, 667), (391.6, 668.8), (434, 650.8), (435.2, 683.2), (385.4, 703.7)], link_w, 'M'),
    'out_pk':   ([(406.2, 624), (428.2, 624), (427.3, 630), (429, 638.5), (433.3, 648.7), (427, 651), (422.4, 641.6), (419.6, 641.6), (417.5, 645.7), (403.4, 640.4), (406.4, 633.7)], up_pk, 'M'),
    'link_e':   ([(434, 650.8), (484, 663.8), (516, 673.5), (505.7, 700), (479.5, 694.6), (435.2, 683.2)], link_e, 'M'),
    'bridge_n': ([(516, 673.5), (534.8, 664), (537, 666.7), (549, 659.3), (554, 669.7), (558.8, 666.7), (609.5, 632), (620.3, 642), (530.3, 704), (505.7, 700)], over_n, 'M'),
    'out_15':   ([(594.7, 599.3), (603.3, 592.6), (609.8, 600.5), (614, 601.3), (637.3, 631.8), (625, 640), (620.3, 642), (609.5, 632), (606, 626.3), (593, 608), (596.7, 604.3)], flat(9.72), 'M'),
    'cut':      ([(505.7, 700), (530.3, 704), (553.5, 752.5), (590.8, 811), (543.8, 819), (546.4, 796.5), (548.2, 778)], down_cut, 'M'),
    # the big mezzanine at 14 St and 4 Av
    'main':     ([(543.8, 819), (590.8, 811), (610, 797.5), (612.2, 793.7), (597.3, 768.9), (592.8, 766.2), (584.9, 752.6), (591.8, 748.5), (599.5, 761.3), (613.3, 765.8), (619.3, 761.8), (638.4, 793.2), (653.8, 784), (665, 802.8), (677.7, 795.8), (686.3, 810.3), (691.8, 821.4), (697.8, 817.7), (705.3, 813.6), (710.4, 821.7), (711.8, 829.7), (728.3, 857), (732.7, 853.6), (742.6, 870.6), (731.5, 876.5), (721, 884.2), (700.3, 853.5), (685.5, 850.2), (637.3, 880), (602.6, 879.6), (602.6, 861), (591.6, 861), (591.6, 857.5), (573.4, 857.5), (573.4, 863.8), (547.3, 863.3), (546.8, 861.5), (518.2, 862), (518.5, 844.5), (523.5, 844.5), (524.2, 831.5), (543.8, 832.8)], lex_mezz, 'M'),
    'out_sw':   ([(573.4, 857.5), (591.6, 857.5), (591.6, 861), (602.6, 861), (602.6, 879.6), (590.5, 879.6), (590.5, 888), (576.7, 888), (576.7, 866), (573.4, 866)], flat(8.03), 'M'),
    'out_se':   ([(711.8, 829.7), (726, 821), (721, 813.5), (751.5, 791.5), (768.5, 779.5), (780, 779.3), (780, 805), (791.3, 805), (791.3, 821.7), (781, 821.5), (766.3, 830), (766.3, 841), (809.3, 889), (809.2, 896.4), (800.6, 896.4), (800.5, 891), (795.3, 890), (754.3, 868.3), (742.6, 870.6), (732.7, 853.6), (728.3, 857)], flat(8.03), 'M'),
    # raised walks over the 4 5 6 platforms
    'gallery_d': ([(511.2, 539.8), (516.8, 539.8), (517, 553.5), (522.7, 564), (529, 588), (538, 624.5), (547.4, 656.2), (535.3, 663.3), (528, 645.7), (521.7, 629), (517.5, 607), (514, 580)], slope((514, 540), 9.60, (541, 657), 8.85), 'M'),
    'gallery_u': ([(591.2, 668.6), (602, 662), (638, 719.5), (645.2, 732.3), (665.7, 767.5), (669, 780.5), (674.8, 791.7), (664, 797.6), (604.3, 694), (597.3, 680)], slope((596, 665), 8.88, (669, 796), 7.62), 'M'),
    # the L's own mezzanine at 14 St and Broadway, and the passage up to it
    'west_n':   ([(283.7, 738.7), (288, 752.4), (285.9, 753.5), (284.9, 783.4), (274.2, 783.4), (275, 748.5)], down_west, 'M'),
    'west_s':   ([(274, 792.2), (284.6, 792.2), (283.9, 847), (273.4, 846.8)], slope((279, 792), 6.80, (278.6, 847), 5.65), 'M'),
    'west':     ([(273.4, 846.8), (283.9, 847), (283.6, 875.4), (219, 874.3), (219.4, 861.5), (227.3, 861.3), (227.7, 847.3)], flat(5.65), 'M'),
    'out_lw':   ([(243.3, 874.7), (283.6, 875.4), (283.9, 897.6), (278.4, 897.6), (278.4, 903.8), (247.5, 904.4), (247.5, 898.3), (242.8, 896.8)], flat(5.65), 'M'),
    'west_landing': ([(188.4, 843.2), (202.7, 843.8), (201.8, 861.2), (201.0, 878.2), (187.2, 877.8)], flat(3.07), 'M'),
    # halfway down from Lexington to the L
    'little':   ([(521, 831.5), (524, 803.6), (539, 793.6), (546.4, 796.5), (544, 818.5), (543.6, 832.8), (559.5, 833.5), (559.5, 840), (524, 839), (524.2, 831.8)], flat(5.45), 'K'),
    'little_landing': ([(519, 848.2), (541, 849.2), (541, 858.4), (519, 857.6)], flat(2.63), 'K'),
    # between Broadway's platforms and the L
    'b1_mid':   ([(342.8, 825), (349.3, 822.4), (362, 832.7), (348.4, 838)], flat(4.05), 'P'),
    'b1_low':   ([(351.5, 846.6), (358.3, 844.2), (362, 844.4), (361.8, 848.8), (358.6, 854.8), (351.9, 855.6)], flat(2.16), 'P'),
    'b2_mid':   ([(383, 808), (389.8, 806), (399.8, 839), (393, 841.2)], slope((386, 807), 4.05, (396, 840), 3.55), 'P'),
    'b2_low':   ([(395.6, 850.3), (402.5, 848.3), (404.7, 854.8), (401, 859), (395.7, 858.8)], flat(1.50), 'P'),
}

# ---- stairs: the two corners at the bottom, the two at the top, the room each end opens on
def across(t0, t1, s_low, s_high): return B(t0, s_low), B(t1, s_low), B(t0, s_high), B(t1, s_high)
STAIRS = {
    'n1': (*across(42.4, 52.4, 309.6, 289.0), 'bway_down', 'north'), 'n2': (*across(42.5, 53.0, 350.0, 331.7), 'bway_down', 'north'),
    'n3': (*across(90.0, 100.3, 310.4, 290.0), 'bway_up', 'north'), 'n4': (*across(90.7, 101.0, 348.0, 330.0), 'bway_up', 'north'),
    'm1': (*across(42.0, 48.2, 671.7, 689.3), 'bway_down', 'hall'), 'm2': (*across(93.7, 100.3, 671.7, 689.3), 'bway_up', 'hall'),
    's1': (*across(42.5, 53.0, 772.0, 789.5), 'bway_down', 'hall'), 's2': (*across(91.6, 102.2, 774.0, 793.7), 'bway_up', 'hall'),
    's3': (*across(41.0, 53.0, 825.7, 806.0), 'bway_down', 'hall'), 's4': (*across(91.1, 102.0, 827.3, 808.0), 'bway_up', 'hall'),
    # down from the platforms to the L, in three flights each
    'b1a': ((342.8, 825.0), (349.3, 822.4), (339.5, 816.2), (345.7, 814.1), 'b1_mid', 'bway_down'), 'b1b': ((351.5, 846.6), (358.3, 844.2), (348.6, 837.9), (355.2, 835.4), 'b1_low', 'b1_mid'),
    'b1c': ((340.3, 855.2), (340.3, 848.0), (351.8, 854.9), (351.6, 847.5), 'l', 'b1_low'),
    'b2a': ((383.0, 808.0), (389.8, 806.0), (378.5, 794.6), (385.2, 792.6), 'b2_mid', 'bway_up'), 'b2b': ((395.6, 850.3), (402.5, 848.3), (393.2, 841.1), (399.8, 839.1), 'b2_low', 'b2_mid'),
    'b2c': ((387.4, 857.2), (387.4, 850.2), (395.7, 857.2), (395.6, 850.3), 'l', 'b2_low'),
    # the west end of the L
    'w1': ((172.6, 853.3), (172.6, 847.8), (187.9, 853.6), (188.2, 848.0), 'l', 'west_landing'), 'w2': ((220.7, 855.2), (220.6, 848.8), (202.1, 854.5), (202.5, 848.0), 'l', 'west_landing'),
    'w3': ((201.8, 861.2), (201.1, 874.0), (219.4, 861.5), (219.0, 874.3), 'west_landing', 'west'), 'w4': ((274.0, 792.2), (284.6, 792.2), (274.2, 783.4), (284.9, 783.4), 'west_s', 'west_n'),
    # the 4 5 6
    'x1': ((511.0, 526.2), (516.4, 526.2), (511.2, 539.8), (516.8, 539.8), 'lex_down', 'gallery_d'), 'x2': ((523.4, 632.8), (533.4, 629.4), (528.0, 645.6), (538.0, 642.2), 'lex_down', 'gallery_d'),
    'x3': ((576.7, 736.6), (581.2, 734.0), (585.4, 752.3), (589.8, 749.8), 'lex_down', 'main'), 'x4': ((609.2, 796.6), (613.4, 793.2), (618.8, 810.9), (623.3, 807.8), 'lex_down', 'main'),
    'x5': ((651.0, 854.5), (655.5, 851.5), (641.9, 839.8), (646.6, 836.9), 'lex_down', 'main'),
    'y1': ((604.4, 692.6), (609.3, 689.8), (597.6, 680.2), (602.6, 677.5), 'lex_up', 'gallery_u'), 'y2': ((640.0, 735.6), (645.2, 732.5), (633.2, 722.4), (638.2, 719.4), 'lex_up', 'gallery_u'),
    'y3': ((669.8, 794.6), (674.5, 791.5), (663.5, 783.5), (668.8, 780.5), 'lex_up', 'gallery_u'), 'y4': ((689.4, 829.5), (695.0, 825.8), (680.4, 814.0), (686.0, 810.8), 'lex_up', 'main'),
    'y5': ((728.7, 896.0), (733.8, 892.7), (721.0, 884.2), (726.2, 881.0), 'lex_up', 'main'),
    # a few steps between the walks and the mezzanine
    'z1': ((535.3, 663.4), (547.4, 656.2), (537.0, 666.7), (549.0, 659.3), 'gallery_d', 'bridge_n'), 'z2': ((591.2, 668.6), (602.0, 662.0), (588.7, 663.8), (599.5, 656.4), 'gallery_u', 'bridge_n'),
    'z3': ((664.0, 797.6), (674.8, 791.7), (665.0, 802.8), (677.7, 795.8), 'gallery_u', 'main'),
    # Lexington's mezzanine down to the L
    'k1': ((543.8, 832.8), (558.8, 832.8), (544.2, 819.0), (558.8, 819.4), 'little', 'main'), 'k2': ((524.6, 848.4), (537.4, 849.0), (524.6, 834.4), (537.4, 835.0), 'little_landing', 'little'),
    'k3': ((499.0, 857.4), (499.0, 848.0), (519.0, 857.6), (519.0, 848.2), 'l', 'little_landing'), 'k4': ((560.7, 849.4), (560.7, 858.8), (541.0, 849.2), (541.0, 858.4), 'l', 'little_landing'),
}
MOVING = {'belt': ((447.5, 853.4), (447.5, 849.4), (518.4, 853.8), (518.4, 849.6), 'l', 'main')}        # the escalator goes up

# how many steps people can be seen climbing, for the ones that show up in a video or a photo
STEPS = dict(n1=18, n2=18, n3=18, n4=18, s1=14, s2=14, s3=15, s4=15, b1a=8, b2a=8, b2b=11, b2c=8, w1=17, w2=17, w3=13, w4=8, z1=4, k1=14, k3=13, k4=13)

# ---- the streets: every flight on the way, and what the last one comes up on
STREETS = {
    'g1': dict(name='street_pw', at='15 St & Union Sq West', frm='out_pw', to=12.2, kind='pavilion', flights=[((226.5, 724), (221.7, 710.5), (209.5, 730.2), (204.7, 716.6))]),
    'g2': dict(name='street_pk', at='15 St & Union Sq East', frm='out_pk', to=12.85, kind='pavilion', flights=[((406.2, 624), (428.2, 624), (407.5, 605.5), (427.5, 605.5))]),
    'g3': dict(name='street_16w', at='16 St & Union Sq West', frm='north_out', to=16.1, kind='rail', flights=[((104.2, 247.2), (116.3, 249.0), (101.3, 264.6), (113.4, 266.3))]),
    'g4': dict(name='street_16', at='16 St & Union Sq West', frm='north_out', to=16.4, kind='rail', flights=[((112.0, 174.5), (124.2, 177.3), (114.4, 156.6), (126.4, 158.6))]),
    'g5': dict(name='street_lw', at='14 St & Broadway', frm='out_lw', to=11.3, kind='rail', flights=[((247.5, 904.4), (247.5, 898.3), (241.3, 904.4), (241.3, 898.3), 6.65), ((238.0, 904.2), (236.2, 898.8), (230.2, 906.8), (228.4, 901.2), 8.40), ((222.0, 908.8), (222.0, 902.4), (207.5, 909.0), (207.5, 902.4))]),
    'g6': dict(name='street_sw', at='14 St & Broadway', frm='out_lw', to=11.3, kind='rail', flights=[((278.4, 897.6), (278.4, 903.2), (285.2, 897.6), (285.2, 903.2), 6.90), ((291.3, 897.6), (291.3, 903.2), (297.3, 897.6), (297.3, 903.2), 8.20), ((309.5, 898.6), (309.5, 905.0), (324.8, 898.2), (324.8, 904.8))]),
    'g7': dict(name='street_4w', at='14 St & 4 Av', frm='out_sw', to=11.4, kind='rail', flights=[((576.7, 887.8), (576.7, 882.2), (555.0, 887.8), (555.0, 882.2))]),
    'g8': dict(name='street_4e', at='14 St & 4 Av', frm='out_sw', to=11.4, kind='rail', flights=[((590.5, 882.6), (590.5, 888.0), (610.8, 882.6), (610.8, 888.2))]),
    'g9': dict(name='street_se', at='14 St & 4 Av', frm='out_se', to=11.4, kind='rail', flights=[((800.6, 896.8), (800.6, 892.2), (779.8, 897.4), (779.8, 892.4))]),
    'g10': dict(name='street_see', at='14 St & 4 Av', frm='out_se', to=11.4, kind='rail', flights=[((809.3, 891.4), (809.3, 896.6), (829.4, 891.4), (829.4, 896.8))]),
    'g11': dict(name='street_zk', at='14 St & Irving Pl', frm='out_se', to=12.1, kind='building', flights=[((780.0, 779.4), (780.0, 787.2), (795.2, 779.2), (795.2, 787.2), 10.75), ((800.2, 779.2), (800.2, 787.2), (806.8, 779.2), (806.8, 787.2))]),
    'g12': dict(name='street_15', at='15 St & Irving Pl', frm='out_15', to=13.7, kind='building', flights=[((594.7, 599.3), (603.3, 592.6), (590.8, 593.4), (599.4, 587.2), 11.15), ((588.0, 589.4), (596.6, 583.4), (579.8, 577.3), (588.5, 571.0))]),
}

# ---- what is left of the first station by the open cut: rough piers down the middle, which way they are long, and how long and wide
PIERS = [((519.5, 707), 336, 1.5, .55), ((531, 729), 336, 1.5, .55), ((543.5, 752), 335, 1.5, .55), ((557, 777), 90, 1.9, .6)]

# ---- fare control.  Each has a line to fence off, the first and last edge of every bank of turnstiles in it, the tall ones,
# and a point on the street side.  Lanes are .95 apart
FARE = {
    'north': dict(rooms=('north_out', 'north'), line=[B(101.2, 270), B(42.2, 274.5)], banks=[(B(56, 272.8), B(74, 271.6))], tall=[B(44.5, 274.3), B(50.0, 273.9), B(91.5, 270.8), B(97.0, 270.4)], out=(150, 220)),
    'pw':    dict(rooms=('out_pw', 'hall'), line=[(281.5, 664.6), (284.3, 673), (291.8, 685.5), (291.5, 697), (287, 700), (274.2, 707)], banks=[((285.7, 674.4), (291.2, 684.5)), ((276.6, 705.7), (284.0, 701.7))], tall=[], out=(265, 690)),
    'pk':    dict(rooms=('out_pk', 'link'), line=[(403.4, 640.4), (417.5, 645.7), (419.6, 641.6), (422.4, 641.6), (427, 651)], banks=[((403.8, 640.6), (417.1, 645.5))], tall=[(425.0, 646.9)], out=(415, 632)),
    'lw':    dict(rooms=('out_lw', 'west'), line=[(243.3, 874.7), (283.6, 875.4)], banks=[((259.3, 875.0), (273.6, 875.2))], tall=[(277.6, 875.3)], out=(263, 890)),
    'sw':    dict(rooms=('out_sw', 'main'), line=[(573.4, 863.8), (573.4, 857.5), (591.6, 857.5)], banks=[((577.4, 857.5), (591.4, 857.5))], tall=[]),
    'sw_e':  dict(rooms=('out_sw', 'main'), line=[(602.6, 861), (602.6, 879.6)], banks=[((602.6, 865.4), (602.6, 872.4))], tall=[]),
    'se':    dict(rooms=('out_se', 'main'), line=[(711.8, 829.7), (728.3, 857), (732.7, 853.6), (742.6, 870.6)], banks=[((713.6, 832.7), (725.0, 851.6))], tall=[], out=(745, 835)),
    '15':    dict(rooms=('out_15', 'bridge_n'), line=[(609.5, 632), (620.3, 642)], banks=[((611.6, 634.0), (618.8, 640.6))], tall=[], out=(620, 625)),
}

# ---- solid blocks that rise through the mezzanine: the uptown elevator and what is round it
CLOSED = {'hall_e': [B(83.8, 724), B(103.4, 724), B(106.8, 763.7), B(83.9, 762.8)]}
ELEVATORS = {'bway_down': ([(288.2, 687.4), (296.8, 683.2), (300.8, 693.2), (291.6, 697.0)], 'bway_down', 'hall'), 'l': ([(591.6, 850.2), (602.4, 850.2), (602.4, 861.0), (591.6, 861.0)], 'l', 'main'), 'zk': ([(738.6, 800.6), (751.5, 791.5), (746.4, 784.2), (733.5, 793.3)], 'out_se', 'street')}
RAMP_RAILS = [[(591.7, 849.8), (591.7, 844.4), (617.5, 845.3), (635.8, 867.0)], [(602.8, 851.5), (615.0, 851.5), (630.6, 871.0)]]     # railings along the way from the elevator to the L
SIGNAL_ROOM = [(528.0, 645.8), (538.5, 642.2), (556.0, 675.0), (542.5, 679.6)]     # under the crossing, so not on the map.  Read off a video
PLATES = [((564.7, 680.5), (573.6, 701.5), 1), ((588.0, 733.0), (597.4, 752.0), 1), ((543.3, 626.0), (550.4, 646.0), 1), ((518.6, 641.0), (527.8, 667.0), 0), ((511.0, 612.0), (514.2, 628.0), 0)]     # on the downtown platform: from, to, and which edge
PARK_CURB = [(434, 650.8), (391.6, 668.8), (390.2, 667), (426, 651.6), (427, 651), (433.3, 648.7)]     # between the corridor and the way out by the park there is only a curb, with iron work on it you can see through
PLACES = {'(L) platform': ('l',), 'Downtown (NQRW)': ('bway_down',), 'Uptown (NQRW)': ('bway_up',), 'Downtown (456)': ('lex_down',), 'Uptown (456)': ('lex_up',), 'Long hall': ('north', 'strip', 'head'), '(NQRW) hall': ('ramp', 'hall'),
    'Corridor': ('link', 'link_e'), 'Crossing': ('bridge_n',), 'Overlook': ('cut',), '(456) hall': ('main',), 'Downtown walkway': ('gallery_d',), 'Uptown walkway': ('gallery_u',), '(L) passage': ('west_n', 'west_s', 'west', 'west_landing'),
    '(L) stairs': ('little', 'little_landing', 'b1_mid', 'b1_low', 'b2_mid', 'b2_low'), 'Turnstiles': ('north_out', 'out_pw', 'out_pk', 'out_15', 'out_sw', 'out_se', 'out_lw')}   # what people would call it, for the splits
LOW_FENCES = [*zip(PARK_CURB, PARK_CURB[1:])]
# the columns of the mezzanines that are not on the scan, counted off in floor tiles from walls and rails in the videos
MIDDLE_ROW = [B(70.7, s) for s in (*(283 + 17 * i for i in range(10)), 692, 709, 726, 743, 760, 777, 794)]     # between Broadway's two rows, in both halls but not in the long stretch between them
CORRIDOR = [(361, 686), (378, 682), (395, 680), (412, 677), (429, 674), (445, 675), (461, 678), (478, 682), (495, 682), (512, 681)]
CURB_ROW = [(376, 671), (394.5, 663.6), (409.5, 661.6)]
CLOSE_ROWS = [[(612, 850), (609, 842), (605, 833), (602, 825), (599, 817), (597.5, 809.5)], [(590, 840), (586, 831), (582, 822), (579, 814.5)]]     # thin ones, close together, over the downtown 4 5 6
STOUT = [(695, 840), (640, 862), (625, 818)]; ROUND = [(760, 845), (742, 842), (728, 853.5)]
YELLOW = [(530, 843), (545, 843), (560, 843), (575, 843), (561.6, 820.5), (568, 815.5)]
RED_POSTS = [(552, 768), (538, 742), (527, 720)]
WRAPPED = [B(53.4, s) for s in (404.6, 421.6, 438.6, 760)] + [B(70.7, 760)] + [B(88, s) for s in (709, 760)]     # with an ad round them
BOOTH_FRONT = ((715.0, 827.7), (722.8, 823.0))     # the windows of the token booth, in the wall beside the turnstiles at 14 St & 4 Av
PLATFORM_ROOMS = {'bway_up_n': [B(92.4, 556), B(101.9, 556), B(101.9, 587.5), B(92.4, 587.5)], 'bway_up_s': [B(88.4, 727.5), B(100.4, 727.5), B(102.4, 759), B(90.2, 759)]}
BENCHES = [((291.3, 540.2), (295.2, 551.0), 'bway_up'), ((323.4, 778.6), (328.0, 789.0), 'bway_down'), ((369.0, 766.2), (373.2, 777.0), 'bway_up'), ((551.4, 690.4), (555.4, 697.8), 'lex_down'), ((562.6, 716.0), (566.3, 724.0), 'lex_down'), ((567.2, 726.0), (570.9, 734.0), 'lex_down')]
BINS = [(171.2, 351.2, 'bway_down'), (221.8, 495.8, 'bway_down'), (258.2, 593.4, 'bway_down'), (270.4, 480.2, 'bway_up'), (304.8, 576.6, 'bway_up'), (322.4, 774.2, 'bway_down'), (373.6, 778.8, 'bway_up'), (510.4, 483.2, 'lex_down'), (559.8, 709.6, 'lex_down'), (606.8, 812.6, 'main'), (766.8, 873.0, 'out_se'), (389.4, 848.2, 'l')]
MACHINES = [((255.2, 684.8), (258.6, 692.6), 'out_pw'), ((426.6, 632.2), (428.2, 636.4), 'out_pk'), ((108.6, 210.4), (108.0, 219.2), 'north_out'), ((282.4, 886.4), (282.4, 894.0), 'out_lw'), ((744.0, 867.4), (749.6, 866.8), 'out_se'), ((631.6, 632.4), (634.6, 630.2), 'out_15')]
