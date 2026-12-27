# Fulton St: four stations that three companies built so you could not change between them, read off the station map that
# Sabrina J. Mielke drew in 2024, https://commons.wikimedia.org/wiki/File:Fulton_Street_(NYC_subway_station_map).png
# The map is CC BY-SA 4.0, and so is this file.
#
# That map is not a plan. It is the station pulled apart by level and drawn at an angle from the south, with thin lines
# tying a staircase on one level to where it lands on the next, and the box at the left is the Fulton Center straight
# from above. Measuring it in the 2500 pixel copy: the A C platform runs 712 pixels across the page for its 600 feet,
# Dutch St stays vertical, and every north-south platform gives about 2.8 pixels to the metre down the page against
# about 3.7 across it on the deepest level and more on the ones over it, because each level is its own render at its
# own scale. So east along Fulton St is across the page, north is up the page squashed to about three quarters, and
# each level is also shifted down the page by how deep it is. Drawing the rooms below back over that map, one scale
# to a level, lands the platforms and the mezzanine strips on the ones it draws. The streets at the
# top are a separate render at a bigger scale and cannot be measured against the levels under them.
#
# Because of that, nothing here is in pixels. Coordinates are metres in the station's own frame: x runs east along
# Fulton St with Nassau St at 0, d runs north with the A C platform at 0, and heights are metres above that platform.
# Outlines, stair places and gate lines come from the map's floor shapes once each level has its shift and its squash
# taken back out, and the sizes are then held to what is published. The 4 5 and the 2 3 were lengthened to 525 feet,
# the J Z platforms are 535 feet, and the A C was built at 600. Widths are the cruel part and they are real: the 2 3
# island is 13.5 feet, the J Z platforms about 14.5, the 4 5 platforms 7.5 to 19.3, and the A C island about 22. The
# game gives the 2 3 five metres rather than four and a bit, because nobody could get past a shut train door beside a
# stair cheek otherwise.
#
# Three levels do the work. The 4 5, the Broad St J Z and the 2 3 mezzanine are at the top. The A C mezzanine, the
# Jamaica J Z and the 2 3 are in the middle. The A C is alone at the bottom, and it has to be, because the J Z cuts
# the mezzanine over it in half on both levels above. West of Nassau the mezzanine reaches the Jamaica J Z and the
# 4 5, east of it the mezzanine reaches the Broad St J Z and then goes up to a passage before it can come down to the
# 2 3. Changing between those halves means walking the A C platform, which is the whole station in one sentence.
import math

flat = lambda h: (lambda x, d: h)
def slope(a, ha, b, hb):
    dx, dy = b[0] - a[0], b[1] - a[1]; n = dx * dx + dy * dy
    return lambda x, d: ha + (hb - ha) * min(1, max(0, ((x - a[0]) * dx + (d - a[1]) * dy) / n))
def band(a, b, wide):
    """A hall of this width along a centreline."""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy); x, y = -dy / n * wide / 2, dx / n * wide / 2
    return [(a[0] + x, a[1] + y), (b[0] + x, b[1] + y), (b[0] - x, b[1] - y), (a[0] - x, a[1] - y)]
def flight(a, b, wide, lower, upper):
    """Stair corners in the kit's order, from the centre of the foot to the centre of the top."""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy); x, y = -dy / n * wide / 2, dx / n * wide / 2
    return (a[0] + x, a[1] + y), (a[0] - x, a[1] - y), (b[0] + x, b[1] + y), (b[0] - x, b[1] - y), lower, upper
def line(c, angle, s0, s1, off=0.):
    """Two points on a street, angle degrees east of north, off metres east of its middle, s metres north of Fulton St."""
    a = math.radians(angle); u = (math.sin(a), math.cos(a)); n = (u[1], -u[0])
    return [(c[0] + u[0] * s + n[0] * off, c[1] + u[1] * s + n[1] * off) for s in (s0, s1)]
def at(c, angle, s, off=0.): return line(c, angle, s, s, off)[0]

# Broadway, Nassau St and William St, each refusing to run parallel to the other two, and Fulton St across them.
BROADWAY, NASSAU, WILLIAM = ((-160., 0.), 10.), ((0., 0.), 4.), ((118., 0.), -7.)

# No published table gives these depths, so they are fitted from two exact escalator rises, 5.23 m up to the 2 3
# mezzanine and 6.15 m up to the downtown 4 5, and from counting steps in the footage.
STREET, WILL_MEZZ, LEX, JZ_SOUTH = 16.0, 10.2, 10.8, 10.0
WILL, JZ_NORTH, IND_MEZZ, AC = 5.4, 5.5, 5.0, 0.

# Centreline, width, height, sheet, and which local side the track is on. 0 is an island with tracks both sides.
# The J Z platforms are both to the left of their track, which puts the Jamaica one west of Nassau St on the lower
# level and the Broad St one east of it on the upper, and that is why the right staircase matters more than the sign.
PLATFORMS = {
    'ac': ((-100., 0.), (92., 0.), 6.9, AC, 'A', 0),
    'william': (*line(*WILLIAM, -92, 70), 5.0, WILL, 'V', 0),
    'lex_down': (*line(*BROADWAY, -128, 34, -5.5), 4.6, LEX, 'L', 1),
    'lex_up': (*line(*BROADWAY, -128, 34, 5.5), 4.6, LEX, 'L', -1),
    'jz_south': (*line(*NASSAU, -78, 85, 5.5), 4.8, JZ_SOUTH, 'J', -1),
    'jz_north': (*line(*NASSAU, -82, 82, -5.0), 4.6, JZ_NORTH, 'K', 1),
}
def along(name, foot, top, wide, lower, upper, off=0.):
    """A flight on a platform centreline. Foot and top are metres from its first end."""
    a, b, *_ = PLATFORMS[name]; n = math.dist(a, b); u = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    q = lambda s: (a[0] + u[0] * s - u[1] * off, a[1] + u[1] * s + u[0] * off)
    return flight(q(foot), q(top), wide, lower, upper)

# Halls. Rooms that somebody can walk between without stairs share a sheet and meet at a neck, so the opening in a
# platform's back wall is only as wide as the neck is. The A C mezzanine is two rooms that never touch.
OUTLINES = {
    # west of Nassau: the strip over the A C, opening south into the concourse under the Fulton Center
    'mezz_west': [(-142., 3.6), (-10., 3.6), (-10., -3.6), (-96., -3.6), (-96., -26.), (-110., -44.), (-142., -44.)],
    # east of it: a strip and nothing else, because the 2 3 are a level up and then a level down from here
    'mezz_east': [(16., 3.6), (74., 3.6), (74., 7.), (86., 7.), (86., -7.), (74., -7.), (74., -3.6), (16., -3.6)],
    # under Broadway to the downtown 4 5, the permanent passage that replaced the ramps
    'underpass': [(-178., 4.5), (-140., 4.5), (-140., -2.5), (-178., -2.5)],
    # the Dey St passage, which leaves the paid part and ends at a gate in this game
    'dey': [(-192., -38.), (-128., -38.), (-128., -50.), (-192., -50.)],
    # the Fulton Center concourse east of the uptown 4 5, with the round hall at its north end
    'center_hall': [(-151., 14.), (-138., 20.), (-118., 18.), (-110., 8.), (-110., -24.), (-118., -34.), (-146., -34.),
        (-150., -20.), (-152., -20.), (-153., -6.), (-151., -6.)],
    'lex_west': [(-186., 30.), (-168., 28.), (-166., 12.), (-169., 12.), (-170., -4.), (-167., -4.), (-166., -14.),
        (-184., -16.)],
    'lex_south_west': [(-204., -104.), (-186., -106.), (-183., -128.), (-190., -140.), (-206., -136.)],
    'lex_south_east': [(-174., -108.), (-158., -104.), (-152., -122.), (-158., -138.), (-176., -134.)],
    # Nassau St entrances. The west one is for Jamaica and the A C, the east hall is the Broad St platform's own,
    # and the south one comes up at John St in the rush
    'nassau_west': [(-28., 18.), (-8., 18.), (-8., 4.), (-28., 4.)],
    'jz_south_hall': [(7.5, 18.), (28., 18.), (28., -18.), (7.5, -18.)],
    'nassau_south': [(-4., -70.), (24., -72.), (26., -94.), (0., -96.), (-6., -88.)],
    # up from the east mezzanine, along under Fulton St, then the 2 3 mezzanine over William St
    'william_passage': [(84., 8.), (114., 10.), (118., 4.), (116., -6.), (84., -8.)],
    'william_mezz': [(106., 34.), (118., 36.), (121., 6.), (125., -34.), (133., -80.), (137., -88.), (128., -96.),
        (117., -88.), (111., -40.), (108., 0.), (105., 18.)],
}
HOLES = {}
ROOMS = {
    **{n: (band(a, b, w), flat(h), s) for n, (a, b, w, h, s, _) in PLATFORMS.items()},
    'mezz_west': (OUTLINES['mezz_west'], flat(IND_MEZZ), 'M'),
    'mezz_east': (OUTLINES['mezz_east'], flat(IND_MEZZ), 'M'),
    'underpass': (OUTLINES['underpass'], flat(IND_MEZZ), 'M'),
    'dey': (OUTLINES['dey'], flat(IND_MEZZ), 'M'),
    'center_hall': (OUTLINES['center_hall'], flat(LEX), 'U'),
    'lex_west': (OUTLINES['lex_west'], flat(LEX), 'U'),
    'lex_south_west': (OUTLINES['lex_south_west'], flat(LEX), 'U'),
    'lex_south_east': (OUTLINES['lex_south_east'], flat(LEX), 'U'),
    'nassau_west': (OUTLINES['nassau_west'], flat(JZ_SOUTH + 1.0), 'U'),
    'jz_south_hall': (OUTLINES['jz_south_hall'], flat(JZ_SOUTH), 'U'),
    'nassau_south': (OUTLINES['nassau_south'], flat(JZ_SOUTH), 'U'),
    'william_passage': (OUTLINES['william_passage'], slope((84., 0.), WILL_MEZZ - .8, (116., 0.), WILL_MEZZ), 'U'),
    'william_mezz': (OUTLINES['william_mezz'], flat(WILL_MEZZ), 'U'),
    'william_fulton_lobby': ([(118., 24.), (134., 24.), (134., 8.), (119., 8.)], flat(WILL_MEZZ), 'U'),
    'william_john_lobby': ([(130., -62.), (146., -62.), (146., -84.), (132., -84.)], flat(WILL_MEZZ), 'U'),
}

STAIRS, MOVING = {}, set()
# The A C platform's own stairs, one after another, at the places the map draws them. Six come up west of Nassau and
# four east of it, which is the count in the video Gabe sent, and it is not a coincidence: the west six are the only
# way to a Jamaica J and the east four are the only way to a Broad St one. The westmost runs up toward Broadway into
# the concourse, the rest run up away from Nassau so their landings do not sit in the middle of the strip.
for i, x in enumerate((-86., -75., -58., -32., -19.)):
    STAIRS[f'ac_west{i}'] = flight((x + 4.5, 0.), (x - 4.5, 0.), 2.5, 'ac', 'mezz_west')
STAIRS['ac_west_end'] = flight((-93., 0.), (-102., 0.), 2.8, 'ac', 'mezz_west')
for i, x in enumerate((30., 41., 53., 65.)):
    STAIRS[f'ac_east{i}'] = flight((x - 4.5, 0.), (x + 4.5, 0.), 2.5, 'ac', 'mezz_east')
# The two J Z levels, each from its own half of the mezzanine and neither from the other.
STAIRS['mezz_jz_north'] = flight((-12., 0.), (-7.5, 0.), 3.2, 'mezz_west', 'jz_north')
STAIRS['mezz_jz_south'] = flight((24., 0.), (15., 0.), 3.2, 'mezz_east', 'jz_south_hall')
STAIRS['mezz_nassau_west'] = flight((-26., 1.), (-26., 11.), 2.8, 'mezz_west', 'nassau_west')
# The Fulton Center: escalators and a stair between the concourse and the mezzanine under it, and the underpass
# coming up into the downtown 4 5 lobby. Uptown and downtown do not use the same way down, which is real.
STAIRS['center_esc'] = flight((-124., -22.), (-124., -10.), 3.4, 'mezz_west', 'center_hall'); MOVING.add('center_esc')
STAIRS['center_stair'] = flight((-114., -21.), (-114., -11.), 2.6, 'mezz_west', 'center_hall')
STAIRS['center_esc_north'] = flight((-132., -4.), (-120., -4.), 3.2, 'mezz_west', 'center_hall'); MOVING.add('center_esc_north')
STAIRS['underpass_lex'] = flight((-175., 0.), (-175., 10.), 3.0, 'underpass', 'lex_west')
# East, where you go up before you can go down: escalators and a stair to the passage, then four stairs in the
# middle of a five metre island.
# A pair of escalators between two fixed stairs, which is what stands there. One stair alone made
# everybody for William St queue through the escalator landing.
STAIRS['east_esc'] = flight((76., 0.), (90., 0.), 3.4, 'mezz_east', 'william_passage'); MOVING.add('east_esc')
STAIRS['east_stair'] = flight((77., -4.6), (89., -4.6), 2.6, 'mezz_east', 'william_passage')
STAIRS['east_stair_north'] = flight((77., 4.6), (89., 4.6), 2.6, 'mezz_east', 'william_passage')
for i, s in enumerate((18., 50., 78., 100.)):  # the last one clear of the William St gates, which its landing used to sit in
    STAIRS[f'william{i}'] = along('william', s, s + 9.5, 1.8, 'william', 'william_mezz')

# Street doors, the busy ones first. A flight, what the sign says, and how many people want it next to the others.
# The big halls take most of the street crowd. Sending the small Nassau St and William St lobbies as
# many people as Broadway filled them with people walking in one door and out another, and nobody
# changing trains could get through their gates. Cutting the street as a whole was worse, because
# it put everybody onto the A C platform instead.
EXITS = {
    'ex_fulton_center': (flight((-118., 12.), (-118., 24.), 4.2, 'center_hall', 'up_fulton_center'), 'Broadway & Fulton St', 24),
    'ex_corbin': (flight((-122., -30.), (-122., -42.), 3.4, 'center_hall', 'up_corbin'), 'John St', 13),
    'ex_dey': (flight((-186., -47.), (-186., -24.), 3.2, 'dey', 'up_dey'), 'Dey St & Broadway', 8),
    'ex_bway_fulton': (flight((-178., 18.), (-178., 30.), 3.0, 'lex_west', 'up_bway_fulton'), 'Broadway & Fulton St', 10),
    'ex_cortlandt': (flight((-196., -118.), (-208., -118.), 3.0, 'lex_south_west', 'up_cortlandt'), 'Cortlandt St & Broadway', 6),
    'ex_maiden': (flight((-162., -118.), (-150., -118.), 2.8, 'lex_south_east', 'up_maiden'), 'Maiden Ln & Broadway', 4),
    'ex_nassau_west': (flight((-15., 12.), (-15., 24.), 3.0, 'nassau_west', 'up_nassau_west'), 'Nassau St & Fulton St', 2),
    'ex_nassau_east': (flight((24., 8.), (24., 20.), 3.0, 'jz_south_hall', 'up_nassau_east'), 'Nassau St & Fulton St', 4),
    'ex_nassau_john': (flight((14., -84.), (14., -98.), 3.0, 'nassau_south', 'up_nassau_john'), 'Nassau St & John St', 3),
    'ex_william_fulton': (flight((126., 16.), (138., 16.), 3.2, 'william_fulton_lobby', 'up_william_fulton'), 'William St & Fulton St', 8),
    'ex_william_north': (flight((112., 28.), (112., 42.), 3.0, 'william_mezz', 'up_william_north'), 'William St', 3),
    'ex_william_john': (flight((138., -72.), (150., -72.), 3.0, 'william_john_lobby', 'up_william_john'), 'William St & John St', 4),
}
# Level doorways through the backs of the side platforms, which is how this station connects. A link runs a little
# into the room at each end, so the strip really crosses the wall.
LINKS = {
    'lex_up_center': flight((-156., -13.), (-148., -13.), 7.0, 'lex_up', 'center_hall'),
    'lex_up_center_north': flight((-153., 3.), (-146., 3.), 4.0, 'lex_up', 'center_hall'),
    'lex_down_west': flight((-165., 4.), (-172., 4.), 6.0, 'lex_down', 'lex_west'),
    'lex_down_west_north': flight((-163., 11.), (-170., 11.), 3.6, 'lex_down', 'lex_west'),
    'lex_down_south': flight((-186., -116.), (-194., -116.), 5.0, 'lex_down', 'lex_south_west'),
    'lex_up_south': flight((-175., -118.), (-167., -118.), 5.0, 'lex_up', 'lex_south_east'),
    'jz_south_hall_a': flight((5., -10.), (12., -10.), 5.0, 'jz_south', 'jz_south_hall'),
    'jz_south_hall_b': flight((6., 12.), (13., 12.), 5.0, 'jz_south', 'jz_south_hall'),
    'jz_south_john': flight((1., -74.), (8., -78.), 4.6, 'jz_south', 'nassau_south'),
}
CLEAR = {'ac': 3.5, 'william': 3.1, 'lex_down': 3.2, 'lex_up': 3.2, 'jz_south': 3.0, 'jz_north': 3.0,
    'mezz_west': 2.9, 'mezz_east': 2.9, 'underpass': 2.7, 'dey': 3.4, 'center_hall': 5.2, 'lex_west': 3.0,
    'lex_south_west': 3.0, 'lex_south_east': 3.0, 'nassau_west': 2.8, 'jz_south_hall': 2.9, 'nassau_south': 2.8,
    'william_passage': 2.8, 'william_mezz': 2.8}
# The road an exit comes up beside, then the cross street where there is a corner to see. These are narrow streets
# with buildings right on top of them, which is why the station under them has no room to spare either.
STREETS = {
    'ex_fulton_center': [((-160., 24.), 10, 9.0), ((-118., 26.), 90, 8.0)],
    'ex_corbin': [((-122., -46.), 90, 7.5)],
    'ex_dey': [((-198., -44.), 10, 9.0), ((-196., -40.), 90, 7.5)],
    'ex_bway_fulton': [((-178., 34.), 10, 9.0), ((-178., 32.), 90, 8.0)],
    'ex_cortlandt': [((-210., -118.), 10, 9.0), ((-208., -114.), 90, 8.0)],
    'ex_maiden': [((-148., -118.), 10, 9.0), ((-150., -112.), 90, 7.5)],
    'ex_nassau_west': [((-18., 28.), 4, 7.5), ((-18., 26.), 90, 8.0)],
    'ex_nassau_east': [((20., 24.), 4, 7.5), ((20., 22.), 90, 8.0)],
    'ex_nassau_john': [((14., -102.), 4, 7.5), ((14., -100.), 90, 7.5)],
    'ex_william_fulton': [((134., 16.), -7, 7.5), ((132., 20.), 90, 8.0)],
    'ex_william_north': [((112., 46.), -7, 7.5)],
    'ex_william_john': [((144., -72.), -7, 7.5), ((142., -76.), 90, 7.5)],
}
# Turnstiles stand at the street and nowhere else, so changing trains never wants a tap and leaving is free. Line
# points go in the order that leaves the street on your right as you walk along the line, which is what the builder
# needs to turn the gates the right way round. Every line runs a little past the walls it meets, because
# a fence that stops a cell short is a gap the whole crowd queues through, and the William St lines sit
# far enough into their lobbies to leave a landing on both sides.
FARE = {
    'center_north': ('center_hall', [(-109., 9.), (-152., 9.)], [((-128., 9.), (-118., 9.))], [(-136., 9.)]),
    'center_south': ('center_hall', [(-149., -26.), (-110., -26.)], [((-129., -26.), (-119., -26.))], []),
    'dey': ('dey', [(-140., -37.), (-140., -51.)], [((-140., -47.), (-140., -41.))], []),
    'lex_west': ('lex_west', [(-165., 15.), (-186., 15.)], [((-182., 15.), (-174., 15.))], []),
    'lex_south_west': ('lex_south_west', [(-192., -103.), (-192., -139.)], [((-192., -122.), (-192., -114.))], []),
    'lex_south_east': ('lex_south_east', [(-164., -137.), (-164., -105.)], [((-164., -122.), (-164., -114.))], []),
    'nassau_west': ('nassau_west', [(-20.5, 3.), (-20.5, 19.)], [((-20.5, 7.), (-20.5, 15.))], []),
    'jz_south': ('jz_south_hall', [(19., -19.), (19., 19.)], [((19., 1.), (19., 11.))], [(19., -8.)]),
    'nassau_south': ('nassau_south', [(-6., -81.), (26., -81.)], [((9., -81.), (19., -81.))], []),
    'william_north': ('william_mezz', [(120., 24.), (104., 24.)], [((116., 24.), (108., 24.))], []),
    'william_fulton': ('william_fulton_lobby', [(123., 7.), (123., 25.)], [((123., 11.), (123., 21.))], []),
    'william_john': ('william_john_lobby', [(135., -85.), (135., -61.)], [((135., -77.), (135., -67.))], []),
}
CLOSED = [('dey', (-190., -50.), (-190., -38.), 'Dey St passage\nclosed')]
PLACES = {'(AC) platform': ('ac',), '(23) platform': ('william',), 'Downtown (45)': ('lex_down',),
    'Uptown (45)': ('lex_up',), '(JZ) to Broad St': ('jz_south',), '(JZ) to Jamaica': ('jz_north',),
    'A C mezzanine': ('mezz_west', 'mezz_east'), 'Fulton Center': ('center_hall',), 'Dey St passage': ('dey',),
    'Under Broadway': ('underpass',), 'Broadway': ('lex_west', 'lex_south_west', 'lex_south_east'),
    'Nassau St': ('nassau_west', 'jz_south_hall', 'nassau_south'), 'William St passage': ('william_passage',),
    'William St mezzanine': ('william_mezz', 'william_fulton_lobby', 'william_john_lobby')}
# Signs never lie here. They are the real ones, which is worse: a Broad St J really is signed "via A C platform" from
# the west half of this station, because there is no other way to it. The builder hangs a board at a stair foot or
# top, or in a hall at the choice itself. A face is its items and what its arrows promise, and the same face is
# reused wherever the station says the same thing, the way the real boards repeat.
AC_DOWN = (('v', '(AC)', 'one level down'), (('v', ('ac',)),))
# What the real boards over those stairs say, and the whole reason people get lost here
VIA_EAST = (('v', '(AC)', '(23)', '& to Broad St\nvia A C platform'), (('v', ('ac', 'william', 'jz_south')),))
VIA_WEST = (('v', '(AC)', '(45)', '& to Jamaica\nvia A C platform'), (('v', ('ac', 'lex_down', 'lex_up', 'jz_north')),))
WEST_UP = (('^', '(45)', '(JZ)', 'To Jamaica Center'), (('^', ('lex_down', 'lex_up', 'jz_north')),))
EAST_UP = (('^', '(23)', '(JZ)', 'To Broad Street'), (('^', ('william', 'jz_south')),))
TO_JAMAICA = (('^', '(JZ)', 'To Jamaica Center\nstraight ahead'), (('^', ('jz_north',)),))
TO_BROAD = (('^', '(JZ)', 'To Broad Street'), (('^', ('jz_south',)),))
TO_LEX = (('^', '(45)', 'Exit', 'Broadway'), (('^', ('lex_down', 'lex_up')),))
TO_WILLIAM = (('^', '(23)', 'William St'), (('^', ('william',)),))
AC_WEST = (('v', '(AC)', '(45)', '(JZ)'), (('v', ('ac', 'lex_down', 'lex_up', 'jz_north')),))
AC_EAST = (('v', '(AC)', '(23)', '(JZ)'), (('v', ('ac', 'william', 'jz_south')),))
EXIT_UP = (('^', 'Exit'), ())
SIGNS = []
for n in [f'ac_west{i}' for i in range(5)] + ['ac_west_end']:
    SIGNS += [('foot', n, 3.4, WEST_UP, None), ('top', n, 3.4, VIA_EAST, None)]
for n in [f'ac_east{i}' for i in range(4)]:
    SIGNS += [('foot', n, 3.4, EAST_UP, None), ('top', n, 3.4, VIA_WEST, None)]
SIGNS += [
    ('foot', 'mezz_jz_north', 3.4, TO_JAMAICA, None), ('top', 'mezz_jz_north', 3.4, AC_WEST, None),
    ('foot', 'mezz_jz_south', 3.4, TO_BROAD, None), ('top', 'mezz_jz_south', 3.4, AC_EAST, None),
    ('foot', 'mezz_nassau_west', 3.1, (('^', 'Exit', 'Nassau St & Fulton St'), ()), None),
    ('top', 'mezz_nassau_west', 3.4, AC_WEST, None),
    ('foot', 'center_esc', 3.4, TO_LEX, None), ('top', 'center_esc', 3.4, AC_WEST, None),
    ('foot', 'center_esc_north', 3.4, TO_LEX, None), ('top', 'center_esc_north', 3.4, AC_WEST, None),
    ('foot', 'center_stair', 3.4, TO_LEX, None), ('top', 'center_stair', 3.4, AC_WEST, None),
    ('foot', 'underpass_lex', 3.4, (('^', 'Downtown & Brooklyn', '(45)'), (('^', ('lex_down',)),)), None),
    ('top', 'underpass_lex', 3.4, AC_WEST, None),
    ('foot', 'east_esc', 3.4, TO_WILLIAM, None), ('top', 'east_esc', 3.4, AC_EAST, None),
    ('foot', 'east_stair', 3.4, TO_WILLIAM, None), ('top', 'east_stair', 3.4, AC_EAST, None),
    ('foot', 'east_stair_north', 3.4, TO_WILLIAM, None), ('top', 'east_stair_north', 3.4, AC_EAST, None),
]
for i in range(4):
    SIGNS += [('foot', f'william{i}', 3.1, (('^', 'Exit', 'William St'), ()), None),
        ('top', f'william{i}', 3.4, (('v', '(23)', 'Uptown & Brooklyn'), (('v', ('william',)),)), None)]
# Where the choice really is. The A C platform gets the boards that send you to one end or the other, because that
# is the decision this station is about, and each half of the mezzanine says plainly what it cannot reach.
WEST = (('^', '(45)', '(JZ)', 'To Jamaica Center'), (('^', ('lex_down', 'lex_up', 'jz_north')),))
EAST = (('^', '(23)', '(JZ)', 'To Broad Street'), (('^', ('william', 'jz_south')),))
for x in (-62., -4., 54.):
    SIGNS.append(('hall', 'ac', (x, 2.1), (x - 20., 2.1), 3.4, WEST, EAST))
SIGNS += [
    ('hall', 'mezz_west', (-34., 2.2), (-10., 2.2), 3.4, TO_JAMAICA,
        (('^', '(45)', 'Exit', 'Broadway'), (('^', ('lex_down', 'lex_up')),))),
    ('hall', 'mezz_west', (-96., 2.2), (-130., 2.2), 3.4, TO_LEX,
        (('^', '(JZ)', 'To Jamaica Center'), (('^', ('jz_north',)),))),
    ('hall', 'mezz_east', (42., 2.2), (80., 2.2), 3.4, TO_WILLIAM,
        (('^', '(JZ)', 'To Broad Street'), (('^', ('jz_south',)),))),
    ('hall', 'william_passage', (104., 0.), (86., 0.), 3.4,
        (('^', '(AC)', '(JZ)', 'To Broad Street'), (('^', ('ac', 'jz_south')),)),
        (('^', '(23)', 'William St'), (('^', ('william',)),))),
    ('hall', 'william_mezz', (114., -18.), (112., 6.), 3.4,
        (('^', '(AC)', '(JZ)', 'via passage'), (('^', ('ac', 'jz_south')),)), None),
    ('hall', 'center_hall', (-128., 2.), (-124., -16.), 3.4,
        (('^', '(AC)', '(JZ)', '1 level down'), (('^', ('ac', 'jz_north')),)),
        (('^', 'Exit', 'Broadway & Fulton St'), ())),
    ('hall', 'jz_south_hall', (16.5, 3.), (13., 3.), 3.4,
        (('^', '(AC)', '(23)', '1 level down'), (('^', ('ac', 'william')),)), None),
    ('hall', 'lex_west', (-174., 12.), (-172., 2.), 3.4,
        (('^', '(AC)', '(JZ)', 'via underpass'), (('^', ('ac', 'jz_north')),)), None),
    ('hall', 'underpass', (-158., 1.), (-176., 1.), 3.4,
        (('^', 'Downtown & Brooklyn', '(45)'), (('^', ('lex_down',)),)),
        (('^', '(AC)', '(JZ)'), (('^', ('ac', 'jz_north')),))),
]
# Hard mode is a place, not a set of tricks. The crowd is as thick as the game allows and the clock is shorter than
# it would be for a way that long anywhere else. The numbers come from playing it, not from a guess. Over 200 seeds
# at 1500 people the ordinary good walker took a median 1.36 times the shortest time, and a clock of 1.42 times
# plus six seconds leaves that walker about twelve seconds in hand and catches the first train about seven times in eight.
# One wrong staircase spends more than that, while the perfect run, at a median .69 times the shortest, shows
# there is plenty to get back by running. The usual clock elsewhere is 1.5 plus eight.
HARD = (1500, 1.42, 6)
# The trips that make New Yorkers swear, and every one of them crosses at least two levels. A Broad St J to a Jamaica
# J is in here on purpose: those platforms are one over the other and the only way between them is down to the A C,
# along it, and back up the other half of the mezzanine. Cortlandt St to William St, the way back, and Maiden Ln
# to William St are not here. At 174 to 188 seconds of shortest time they were four minute walks, most of it a
# straight slog along a platform, and the next trip down is 157.
LEX_T, WILL_T, AC_T = ('lex_down_downtown', 'lex_up_uptown'), ('william_uptown', 'william_brooklyn'), ('ac_uptown', 'ac_brooklyn')
JAMAICA, BROAD = 'jz_north_jamaica', 'jz_south_broad'
TRIPS = []
for a, b in [(LEX_T, WILL_T), (WILL_T, LEX_T), (AC_T, LEX_T), (LEX_T, AC_T), (AC_T, WILL_T), (WILL_T, AC_T)]:
    TRIPS += [(x, y) for x in a for y in b]
for group, j in [(LEX_T, BROAD), (LEX_T, JAMAICA), (WILL_T, JAMAICA), (WILL_T, BROAD), (AC_T, BROAD)]:
    TRIPS += [(x, j) for x in group] + [(j, x) for x in group]
TRIPS += [(BROAD, JAMAICA), (JAMAICA, BROAD)]
TRIPS += [
    ('ex_william_fulton', 'lex_up_uptown'), ('ex_william_fulton', JAMAICA), ('ex_william_john', 'lex_down_downtown'),
    ('ex_william_north', JAMAICA), ('ex_fulton_center', 'william_brooklyn'), ('ex_fulton_center', BROAD),
    ('ex_cortlandt', JAMAICA),
    ('ex_maiden', BROAD), ('ex_dey', BROAD), ('ex_dey', 'william_uptown'), ('ex_corbin', 'william_brooklyn'),
    ('ex_nassau_john', 'lex_up_uptown'), ('ex_nassau_west', BROAD), ('ex_nassau_east', JAMAICA),
    ('ex_bway_fulton', BROAD), ('ex_bway_fulton', 'william_brooklyn'),
    ('william_uptown', 'ex_fulton_center'), (BROAD, 'ex_fulton_center'),
    (BROAD, 'ex_maiden'), (JAMAICA, 'ex_william_fulton'), (JAMAICA, 'ex_william_john'),
    ('lex_down_downtown', 'ex_william_fulton'), ('lex_up_uptown', 'ex_william_john'),
    ('ac_uptown', 'ex_william_north'), ('ac_brooklyn', 'ex_cortlandt'), ('william_uptown', 'ex_dey'),
    (JAMAICA, 'ex_nassau_john'), (BROAD, 'ex_nassau_west'),
]
