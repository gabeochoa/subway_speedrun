# Times Sq-42 St, gray stage: the platforms and halls this builder can already walk, read off the station map that
# Sabrina J. Mielke drew in 2025, https://commons.wikimedia.org/wiki/File:Times_Square%E2%80%9342nd_Street_(NYC_subway_station_map).png
# The map is CC BY-SA 4.0, and so is this file.
#
# Coordinates are pixels in its top-down view, 16.6 to the metre. place() turns them into metres, x east and d north, with
# the 7 platform at height 0. Platform ends, widths and the shuttle curve come from the traced envelopes. Hall outlines are
# the traced grey polygons, cut only where zones or levels meet. The top-down picture cannot survey the lower mezzanine
# where the 41 St hall covers it, so that level is read from the map's exploded and side views and checked against walks
# through it: a corridor south of the 7 wells, cross passages north to both 1 2 3 islands, and fixed stairs beside both
# escalator banks. Published depths put the shuttle, 1 2 3, N Q R W and 7 about 20, 40, 50 and 60 feet below the street.
import math

PX = 16.6
U0, V0 = 3000., 2300.
def place(u, v): return (u - U0) / PX, -(v - V0) / PX
flat = lambda h: (lambda u, v: h)
def slope(a, ha, b, hb):
    dx, dy = b[0] - a[0], b[1] - a[1]; n = dx * dx + dy * dy
    return lambda u, v: ha + (hb - ha) * min(1, max(0, ((u - a[0]) * dx + (v - a[1]) * dy) / n))
def band(a, b, wide):
    """A hall of this width in pixels along a centreline."""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy); x, y = -dy / n * wide / 2, dx / n * wide / 2
    return [(a[0] + x, a[1] + y), (b[0] + x, b[1] + y), (b[0] - x, b[1] - y), (a[0] - x, a[1] - y)]
def flight(a, b, wide, lower, upper):
    """Stair corners in the kit's order, from the centre of the foot to the centre of the top. Width is metres."""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy); x, y = -dy / n * wide * PX / 2, dx / n * wide * PX / 2
    return (a[0] + x, a[1] + y), (a[0] - x, a[1] - y), (b[0] + x, b[1] + y), (b[0] - x, b[1] - y), lower, upper

SEVEN, BMT, LOWER, IRT, UPPER, SHUTTLE, STREET = 0., 3.05, 3.2, 6.1, 11., 12.2, 18.3

# Start, end, traced width in metres, height, sheet. North and south islands start at the south; the 7 starts in the west.
PLATFORMS = {
    'irt_down': ((1478, 3584), (2797, 1204), 7.2, IRT, 'I'),
    'irt_up':   ((1678, 3698), (2978, 1309), 6.5, IRT, 'I'),
    'bmt_down': ((2921, 5057), (3679, 1660), 6.3, BMT, 'B'),
    'bmt_up':   ((3137, 4996), (3900, 1723), 6.1, BMT, 'B'),
    'seven':    ((740, 1225), (3050, 2570), 8.0, SEVEN, 'V'),
}
SHUTTLE_LINE = [(4337, 1642), (4437, 1651), (4537, 1736), (4687, 1877), (4837, 1996), (4987, 2098), (5137, 2189), (5287, 2276), (5437, 2361), (5587, 2445), (5687, 2492)]
SHUTTLE_RING = [(4337, 1640), (4440, 1753), (4572, 1881), (4717, 2004), (4839, 2094), (5065, 2236), (5667, 2575), (5686, 2582), (5753, 2454), (5226, 2156), (5058, 2053), (4911, 1954), (4772, 1848), (4659, 1749), (4549, 1638), (4460, 1534)]
SHUTTLE_WIDE = 8.6

def along(name, foot, top, wide, lower, upper, off=0.):
    """A flight on a platform centreline, foot and top in metres from its start, off in metres to the local right."""
    a, b, *_ = PLATFORMS[name]; n = math.dist(a, b); u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    q = lambda s: (a[0] + u[0] * s * PX - u[1] * off * PX, a[1] + u[1] * s * PX + u[0] * off * PX)
    return flight(q(foot), q(top), wide, lower, upper)

def seven_at(s, t):
    """Map pixels s metres east from the west end of the 7 and t metres south of its middle. The covered
    lower level is easiest to read, and hardest to get wrong, in the frame of the platform under it."""
    a, b, *_ = PLATFORMS['seven']; n = math.dist(a, b); u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    return a[0] + (u[0] * s - u[1] * t) * PX, a[1] + (u[1] * s + u[0] * t) * PX

# Grey polygons from the mapwork, with small furniture and stair slits filled and each ring simplified by about .6 m. The
# straight edges left in a ring are cuts between game zones or levels, plus the closed ends of the two long passages. HOLES
# keeps the Broadway mezzanine's oval cut over the tracks. The lower ring is the rooms named above, not a grey polygon:
# its south wall runs straight past the 7 wells, the only fingers north are the two 1 2 3 cross passages, and the east
# end closes round the escalator well and the fixed stair. The ramp is south of the west escalator and its fixed stair,
# widening only west of that stair's foot, where the long passage meets it.
# The 41 St ring also had the slit the top-down view cuts where the uptown 1 2 3 stair hides the hall under it,
# and that bite left about a metre between the stair rail and the wall. Seed 2 jammed there for fifteen seconds,
# so the two slit points are out and the landing is the wide floor the side views show.
OUTLINES = {
    'hall42_w': [(3021, 885), (2797, 702), (2836, 649), (2806, 630), (2844, 636), (2867, 595), (2818, 541), (2890, 314), (2730,
        229), (2693, 297), (2795, 360), (2733, 564), (2623, 778), (2484, 823), (2455, 875), (2305, 795), (2234, 886), (2260, 879),
        (2248, 895), (2489, 1025), (2574, 868), (2644, 844), (2808, 940), (2841, 1042), (2764, 1175), (2834, 1212), (2915, 1073),
        (3005, 1123)],
    'hall42': [(3622, 1615), (3718, 1490), (3680, 1599), (3688, 1608), (3714, 1605), (3761, 1465), (3815, 1448), (3876, 1455),
        (3835, 1592), (3913, 1584), (3942, 1494), (3956, 1527), (3938, 1581), (3950, 1580), (3943, 1784), (3990, 1662), (4031,
        1649), (4052, 1614), (4173, 1667), (4280, 1750), (4309, 1727), (4357, 1777), (4371, 1766), (4144, 1468), (4198, 1432),
        (4344, 1633), (4455, 1535), (4291, 1321), (4142, 1030), (4075, 1058), (4046, 989), (3980, 1160), (3620, 1160), (3619, 1143),
        (3466, 1125), (3302, 1064), (3021, 885), (3005, 1123), (3044, 1144), (2998, 1229), (2993, 1304), (3014, 1317), (2986, 1408),
        (3300, 1450), (3305, 1499), (3336, 1495), (3332, 1466), (3365, 1406), (3246, 1336), (3249, 1312), (3429, 1432), (3433,
        1457), (3373, 1553), (3308, 1519), (3321, 1643)],
    'north_ent': [(3980, 1160), (4052, 970), (4033, 959), (4006, 895), (3945, 919), (3894, 908), (3936, 702), (3886, 691), (3865,
        786), (3840, 786), (3830, 835), (3772, 825), (3693, 1145), (3619, 1143), (3620, 1160)],
    'upper_bway': [(3488, 2207), (3532, 2218), (3502, 2357), (3541, 2365), (3581, 2226), (3754, 2267), (3730, 2400), (3769, 2408),
        (3809, 2209), (3762, 2197), (3771, 2103), (3793, 2006), (3844, 2017), (3875, 1882), (3916, 1870), (3923, 1833), (3906,
        1803), (3915, 1773), (3943, 1784), (3950, 1580), (3938, 1581), (3908, 1669), (3946, 1681), (3876, 1881), (3811, 1802),
        (3837, 1732), (3865, 1733), (3913, 1584), (3835, 1592), (3775, 1795), (3573, 1750), (3622, 1615), (3329, 1647), (3438,
        1717), (3470, 1702), (3492, 1665), (3526, 1672), (3346, 2498), (3320, 2549), (3255, 2514), (3220, 2680), (3397, 2637)],
    'upper_41': [(2251, 2060), (2281, 2073), (2275, 2095), (2311, 2117), (2312, 2133), (2293, 2154), (2250, 2138), (2155, 2311),
        (2194, 2333), (2246, 2237), (2263, 2241), (2283, 2254), (2278, 2269), (2411, 2331), (2357, 2435), (2395, 2456), (2449,
        2359), (2471, 2365), (2391, 2497), (2403, 2525), (2488, 2384), (2525, 2409), (2473, 2506), (2497, 2518), (2539, 2451),
        (2764, 2570), (2779, 2544), (2674, 2484), (2698, 2443), (3065, 2662), (3267, 2760), (3249, 2801), (3178, 2769), (3168,
        2788), (3258, 2834), (3317, 2731), (3419, 2770), (3405, 2840), (3425, 2844), (3466, 2665), (3446, 2660), (3429, 2728),
        (3381, 2711), (3397, 2637), (3220, 2680), (3255, 2514), (2706, 2220), (2715, 2194), (2689, 2179), (2745, 2076), (2662,
        2027), (2639, 2006), (2611, 1971), (2556, 2060), (2429, 1991), (2402, 1963), (2454, 1866),
        (2415, 1845), (2397, 1878), (2096, 1689), (2049, 1768), (2175, 1847), (2184, 1809), (2209, 1794), (2199, 1843), (2156,
        1891), (1990, 1797), (1949, 1873), (2132, 1970), (2129, 1997), (1799, 1818), (1791, 1833), (1811, 1855), (1784, 1845),
        (1771, 1865), (1755, 1856), (1700, 1951), (2169, 2209)],
    'upper_7ave': [(3058, 1501), (3095, 1531), (3321, 1643), (3308, 1519), (3277, 1503), (3305, 1499), (3300, 1450), (2985, 1408),
        (2987, 1441), (2893, 1611), (2794, 1633), (2774, 1665), (2717, 1783), (2757, 1803), (2816, 1695), (2839, 1701), (2662,
        2027), (2745, 2076)],
    'lower': [seven_at(s, t) for s, t in ((94, 7.8), (132.6, 7.8), (132.6, 4.75), (140.6, 4.75), (140.6, -7.6),
        (123.3, -7.6), (123.3, -12.6), (118.7, -12.6), (118.7, -7.6), (110.2, -7.6), (110.2, -12.6),
        (105.4, -12.6), (105.4, -7.6), (94, -7.6))],
    'pa_ramp': [seven_at(s, t) for s, t in ((72, 2.0), (85, 2.0), (85, 4.75), (94, 4.75), (94, 8.2), (72, 8.2))],
    'pa_passage': [(1432, 1679), (1450, 1634), (1192, 1489), (1162, 1543), (1139, 1530), (1124, 1548), (1062, 1516), (814, 1363),
        (674, 1205), (614, 1177), (547, 1292), (1093, 1617), (1700, 1951), (1755, 1856)],
    'bryant': [(5722, 2514), (5691, 2573), (5746, 2599), (5781, 2544), (6274, 2812), (6273, 2752), (5750, 2468), (5750, 2460)],
    'irt_40': [(1153, 3288), (1150, 3323), (1174, 3356), (1445, 3507), (1472, 3466), (1521, 3435), (1790, 3585), (1731, 3731),
        (1808, 3771), (1881, 3643), (1857, 3624), (1885, 3576), (1850, 3556), (1893, 3474), (1864, 3452), (1905, 3374), (1850,
        3345), (1785, 3448), (1639, 3363), (1692, 3260), (1637, 3230), (1581, 3329), (1550, 3317), (1520, 3368), (1469, 3355),
        (1413, 3430), (1220, 3326), (1253, 3258), (1209, 3233), (1173, 3294)],
    'bmt_40': [(2843, 3783), (2832, 3804), (2903, 3840), (2930, 3886), (3015, 3939), (2980, 4032), (2991, 4043), (2977, 4103),
        (2888, 4083), (2848, 4055), (2821, 4107), (2923, 4164), (2937, 4143), (2864, 4098), (3374, 4218), (3417, 4312), (3413,
        4393), (3452, 4426), (3434, 4453), (3551, 4524), (3586, 4461), (3481, 4397), (3464, 4361), (3499, 4205), (3627, 4262),
        (3653, 4220), (3554, 4164), (3541, 4186), (3453, 4164), (3411, 4076), (3419, 4041), (3378, 4080), (3439, 3817), (3403,
        3809), (3388, 3877), (3204, 3833), (3218, 3761), (3183, 3753), (3137, 3954), (3081, 3939), (2950, 3868), (2927, 3825)],
}
HOLES = {'upper_bway': [[(3680, 1852), (3759, 1866), (3701, 2105), (3638, 2072), (3594, 2021), (3567, 1924), (3563, 1823), (3631, 1839), (3599, 1997), (3642, 2007)]]}

ROOMS = {
    **{n: (band(a, b, w * PX), flat(h), s) for n, (a, b, w, h, s) in PLATFORMS.items()},
    'shuttle': (SHUTTLE_RING, flat(SHUTTLE), 'H'),
    # the trapezoidal upper mezzanine under 42 St, Broadway, 41 St and Seventh Avenue, and its north entrance hall
    'hall42_w': (OUTLINES['hall42_w'], flat(UPPER), 'U'),
    'hall42': (OUTLINES['hall42'], flat(UPPER), 'U'),
    'north_ent': (OUTLINES['north_ent'], flat(UPPER), 'U'),
    'upper_bway': (OUTLINES['upper_bway'], flat(UPPER), 'U'),
    'upper_41': (OUTLINES['upper_41'], flat(UPPER), 'U'),
    'upper_7ave': (OUTLINES['upper_7ave'], flat(UPPER), 'U'),
    # under the 1 2 3 and over the 7, then the ramp up to the long passage toward Port Authority. The passage is cut
    # short behind a gate, as is the Bryant Park passage at the east end of the shuttle.
    'lower': (OUTLINES['lower'], flat(LOWER), 'L'),
    'pa_ramp': (OUTLINES['pa_ramp'], slope((2088, 2010), LOWER, (1773, 1826), 5.), 'L'),
    'pa_passage': (OUTLINES['pa_passage'], flat(5.), 'L'),
    'bryant': (OUTLINES['bryant'], flat(SHUTTLE), 'H'),
    # the separate 40 St mezzanines over the south ends
    'irt_40': (OUTLINES['irt_40'], flat(9.6), 'X'),
    'bmt_40': (OUTLINES['bmt_40'], flat(7.), 'X'),
}

STAIRS = {}
# Stair tops sit inside the surveyed halls, near the map's tread candidates where a straight flight can reach them.
# The long flights to the upper halls are 2.7 m wide. At 2.2 m a trainload coming down one left no line past
# it, and the walker in the jam test could spend half a minute on a flight or wait out a whole train at its foot.
# The short 40 St and lower-mezzanine flights stay at 2.2 m, because their door sills sit where a wider flight
# pinched the platform strip to about a metre and a walker at the edge could not get round a door that was shut;
# times_sq_check.py still measures those strips. The 1 2 3 also gets the end stairs into the 42 St hall, which
# the old bands put over open platform.
#
# Which way a platform flight climbs was read one flight at a time off the walks and the map, because making
# them all climb north gave a rider coming from the north the blank back of a tiled box. Distances here run
# from the south end of an island, so a foot past its top is a flight that climbs south. The 1 2 3 at 40 St
# is met from the north on both islands, in the narrow fingers the surveyed mezzanine pushes out over them.
# At 41 St each 1 2 3 island has the pair the map draws either side of the hall: a south flight climbing
# north and a north flight climbing south, with the stair down to the lower mezzanine between them. The
# uptown south flight was the missing one. The 7 Avenue arm flight and both 42 St end flights climb north,
# as the walks meet them. The N Q R W at 40 St has the same pair on each island, south flights climbing north
# and the north flights in the mezzanine fingers climbing south, and its downtown 41 St flight is met from
# the north and climbs south into the 41 St hall. Both Broadway flights on an island stay climbing north:
# the walks pass the foot of the north uptown flight, go on to the tunnel, and come back to climb it away
# from the bridge, so that one is not a pair thrown in for symmetry. A straight flight is still the game's
# reading of stairs that have landings in the station, so a foot is put where the walk meets the steps and
# the top where that straight run can land in its hall, not on a tread counted off the map.
# The order here is the order the sign boards are first asked for, so the flights that were already here
# keep it and the three that are new go after the Broadway ones, where every board they need exists already.
for n, first in (('irt_down', (119, 110.5)), ('irt_up', (83.5, 92))):
    STAIRS[n + '_40'] = along(n, 23, 16.5, 2.2, n, 'irt_40')
    STAIRS[n + '_lower'] = along(n, 104, 98, 2.2, 'lower', n)
    STAIRS[n + '_upper0'] = along(n, *first, 2.7, n, 'upper_41')
STAIRS['irt_down_upper1'] = along('irt_down', 84, 92.5, 2.7, 'irt_down', 'upper_41')
STAIRS['irt_down_upper2'] = along('irt_down', 158, 166.5, 2.7, 'irt_down', 'hall42_w')
STAIRS['irt_up_upper1'] = along('irt_up', 131, 139.5, 2.7, 'irt_up', 'upper_7ave')
STAIRS['irt_up_upper2'] = along('irt_up', 158, 166.5, 2.7, 'irt_up', 'hall42')
STAIRS['bmt_down_40'] = along('bmt_down', 58, 65.5, 2.2, 'bmt_down', 'bmt_40')
STAIRS['bmt_up_40'] = along('bmt_up', 54, 61.5, 2.2, 'bmt_up', 'bmt_40')
STAIRS['bmt_down_upper2'] = along('bmt_down', 155.5, 142.5, 3.2, 'bmt_down', 'upper_41')   # centred and wider, landing where the 41 St hall opens west; at 2.7 m a trainload held its landing for ten seconds
STAIRS['bmt_down_upper0'] = along('bmt_down', 160.5, 174.5, 2.7, 'bmt_down', 'upper_bway')   # clear of the 41 St foot, or the board over that flight promises a longer way to the 1 2 3 than this one
STAIRS['bmt_down_upper1'] = along('bmt_down', 182, 196, 2.7, 'bmt_down', 'upper_bway')
STAIRS['bmt_up_upper0'] = along('bmt_up', 152, 166, 2.7, 'bmt_up', 'upper_bway')
STAIRS['bmt_up_upper1'] = along('bmt_up', 178, 192, 2.7, 'bmt_up', 'upper_bway')
STAIRS['irt_up_upper3'] = along('irt_up', 118, 109.5, 2.7, 'irt_up', 'upper_41')
STAIRS['bmt_down_40n'] = along('bmt_down', 81.5, 74, 2.2, 'bmt_down', 'bmt_40')
STAIRS['bmt_up_40n'] = along('bmt_up', 74, 66.5, 2.2, 'bmt_up', 'bmt_40')
# The 7 gets its two long escalator banks as walkable flights for now. A moving step needs a rise per escalator in the
# engine, so gray does not fake the Union Sq escalator at the wrong height. Each bank is 3.6 m across, which gives
# its two lanes room to pass somebody standing still, and the east lower-mezzanine stair sits a little further west
# so the gap between its top and the east escalator's foot can hold the people boarding there.
STAIRS['seven_esc_w'] = along('seven', 78, 98, 3.6, 'seven', 'upper_41')
STAIRS['seven_esc_e'] = along('seven', 134, 154, 3.6, 'seven', 'upper_41')
STAIRS['seven_lower_w'] = along('seven', 110, 116.5, 2.5, 'seven', 'lower')
STAIRS['seven_lower_e'] = along('seven', 122.5, 129, 2.5, 'seven', 'lower')
STAIRS['seven_pa'] = along('seven', 38, 47, 2.5, 'seven', 'pa_passage')
STAIRS['shuttle_w1'] = flight((4270, 1480), (4425, 1605), 2.9, 'hall42', 'shuttle')
STAIRS['shuttle_w2'] = flight((4250, 1620), (4455, 1725), 2.9, 'hall42', 'shuttle')
# The fixed stairs beside the 7 escalators, south of both banks in the map and in every walk that uses
# one. The west stair starts where the ramp meets the lower rooms and climbs east to the 41 St hall;
# the east stair starts at the end of the lower corridor and climbs east beside its escalator. Each is
# one straight flight here, where the station has landings, the same reading as the platform stairs.
# They go last, so every board they need exists already and no sign already on the sheet moves.
STAIRS['lower_41_w'] = along('seven', 85, 100, 2.7, 'pa_ramp', 'upper_41', off=3.3)
STAIRS['lower_41_e'] = along('seven', 132, 147, 2.7, 'lower', 'upper_41', off=3.3)

# One flight, one street zone and one goal for each open way out in the gray station. The street flights carry
# two directions at once and are where a trip starts, so they get the width of a real sidewalk stair rather than
# the slit the top-down map draws.
EXITS = {
    'ex_42_7w': (flight((2450, 980), (2300, 760), 3.8, 'hall42_w', 'up_42_7w'), '42 St & 7 Av', 10),
    'ex_42_north': (flight((3880, 920), (3945, 690), 3.8, 'north_ent', 'up_42_north'), '42 St & Broadway', 12),
    'ex_42_bway': (flight((4120, 1390), (4230, 1180), 3.6, 'hall42', 'up_42_bway'), '42 St & Broadway', 9),
    'ex_41_7': (flight((2260, 2060), (2110, 2280), 3.6, 'upper_41', 'up_41_7'), '41 St & 7 Av', 8),
    'ex_41_bway': (flight((3260, 2790), (3190, 3010), 3.4, 'upper_41', 'up_41_bway'), '41 St & Broadway', 6),
    'ex_40_7': (flight((1360, 3410), (1180, 3230), 3.6, 'irt_40', 'up_40_7'), '40 St & 7 Av', 7),
    'ex_40_bway_w': (flight((3000, 4120), (2820, 3940), 3.6, 'bmt_40', 'up_40_bway_w'), '40 St & Broadway', 8),
    'ex_40_bway_e': (flight((3480, 4240), (3660, 4420), 3.6, 'bmt_40', 'up_40_bway_e'), '40 St & Broadway', 8),
}
# Fare control, only where a street flight in the game meets a hall. The map draws most of these rows
# itself: the long new row under the north entrance, the diagonal row and booth at 42 St and 7 Avenue,
# the bank between the two 40 St N Q R W stairs, and the two banks and black fence at 40 St on the
# 1 2 3. The walks say what they are made of, glass and a glass emergency gate in the rebuilt end,
# black bars, high turnstiles, booths and emergency gates in the old halls, and the ornamental
# fence down the 40 St 1 2 3 corridor. A line is its two ends in map pixels, what fills it between
# the things in it, and those things in metres from its first end: a bank and how many lanes, a high
# turnstile, a booth, an emergency gate, a glass gate, or a gap where a stair bulkhead already
# closes the line. out is a point on the street side, so a gate can never be hung the wrong way.
#
# Three places are the game's reading, not a tracing. Its 41 St and 7 Avenue and 42 St and Broadway
# flights do not land in the entrance rooms the map draws south of the 41 St hall and south east of
# the shuttle, and that south east finger is a shuttle transfer here, so those two flights and the
# little 41 St and Broadway mouth get a fenced forecourt round the foot of the flight there is,
# tight on the shuttle side so the way to the shuttle stair stays open. No fare line goes across
# the central 42 St entrance either: the game has no flight there and the floor is a transfer route.
# At 40 St on the 1 2 3 the fence sits a little north of the traced banks, because changing between
# the islands has to stay behind it and never need a tap, and both corridors need their width. The
# 40 St N Q R W paid room also gets the short tiled west wall its ring leaves open to the entrance
# corridor, and its line ends at the east stair bulkhead, because the game stair and the wall
# behind it leave no floor for another gate east of there. Everywhere else the fence runs to a
# wall, a bulkhead or the side of its own flight.
FARE = {
    'north': dict(rooms=('north_ent', 'hall42'), out=(3880, 920), lines=[
        ((3630, 1150), (3745, 1118), 'glass', ()),
        ((3745, 1118), (3965, 1078), 'glass', (('bank', 3.1, 5), ('glass_gate', 6.55), ('bank', 10.4, 6))),
        ((3965, 1078), (4080, 1052), 'glass', ()), ((4080, 1052), (4150, 1030), 'glass', ())]),
    '42_7w': dict(rooms=('hall42_w',), out=(2600, 740), lines=[
        ((2645, 885), (2815, 705), 'bars', (('emergency', 3.0), ('bank', 7.6, 7), ('booth', 12.6)))]),
    '41_7': dict(rooms=('upper_41',), out=(2260, 2060), lines=[
        ((2281, 2086), (2351, 2038), 'bars', ()),
        ((2351, 2038), (2247, 1967), 'bars', (('bank', 2.2, 3), ('tall', 4.6), ('emergency', 6.4))),
        ((2247, 1967), (2228, 2050), 'bars', ())]),
    '41_bway': dict(rooms=('upper_41', 'upper_bway'), out=(3260, 2790), lines=[
        ((3213, 2734), (3230, 2705), 'bars', ()),
        ((3230, 2705), (3320, 2685), 'bars', (('bank', 2.0, 3), ('tall', 4.4))),
        ((3320, 2685), (3350, 2744), 'bars', (('emergency', 2.0),))]),
    '42_bway': dict(rooms=('hall42',), out=(4120, 1390), lines=[
        ((4096, 1366), (4037, 1399), 'glass', ()),
        ((4037, 1399), (4126, 1446), 'glass', (('bank', 2.45, 4), ('glass_gate', 5.3))),
        ((4126, 1446), (4153, 1396), 'glass', ())]),
    # Not a route: the glass emergency doors in the shuttle approach wall, where a shop used to be.
    'shuttle_emergency': dict(rooms=('hall42',), out=(4079, 1603), lines=[
        ((4165, 1495), (4198, 1540), 'doors', ())]),
    'irt_40': dict(rooms=('irt_40',), out=(1650, 3600), lines=[
        ((1444, 3349), (1874, 3539), 'grille', (('bank', 9.1, 4), ('emergency', 15.5), ('bank', 22.7, 4)))]),
    'bmt_40': dict(rooms=('bmt_40',), out=(3250, 4200), lines=[
        ((3065, 4052), (3081, 3939), 'wall', ()),
        ((3065, 4052), (3337, 4034), 'bars', (('emergency', 2.0), ('gap', 4.0, 6.1), ('booth', 7.6),
            ('bank', 11.6, 5), ('tall', 15.0)))]),
}
MOVING, ELEVATORS, STEPS = {}, {}, {}
PLACES = {'(S) platform': ('shuttle',), 'Downtown (123)': ('irt_down',), 'Uptown (123)': ('irt_up',),
    'Downtown (NQRW)': ('bmt_down',), 'Uptown (NQRW)': ('bmt_up',), '(7) platform': ('seven',),
    'Main hall': ('hall42_w', 'hall42', 'north_ent'), 'Broadway hall': ('upper_bway',), '41 St hall': ('upper_41',),
    '7 Av hall': ('upper_7ave',), 'Lower mezzanine': ('lower',), 'Port Authority passage': ('pa_ramp', 'pa_passage'),
    'Bryant Park passage': ('bryant',), '40 St': ('irt_40', 'bmt_40')}
