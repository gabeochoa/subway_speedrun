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
# The Fulton Center over the concourse: street level, then two shop balconies. The mirror cone
# starts over the top one. These are floor heights, not decoration hung where a ring looked right.
CENTER_BALCONY, CENTER_GALLERY = 20.6, 24.8
WILL, JZ_NORTH, IND_MEZZ, AC = 5.4, 5.5, 5.0, 0.

# Nassau St bends east as it goes north, and the two J Z levels are staggered along it. Fulton St crosses the
# Broad St platform about 50 m from its south end, so most of that platform runs north from the bank and the long
# passage south is a real walk of its own. The curve keeps Fulton St where it was and carries the ends east:
# about 9.6 m at the Broad St platform's north end, which is enough that nobody sees either platform whole.
def nassau(s, off): return at(*NASSAU, s, off + .00075 * s * s)
def ribbon(pts, wide):
    sides = []
    for i, q in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; u = (b[0] - a[0], b[1] - a[1]); n = math.hypot(*u)
        sides.append(((q[0] + u[1] / n * wide / 2, q[1] - u[0] / n * wide / 2), (q[0] - u[1] / n * wide / 2, q[1] + u[0] / n * wide / 2)))
    return [q[0] for q in sides] + [q[1] for q in sides[::-1]]
CURVES = {'jz_south': [nassau(s, 5.5) for s in range(-50, 114, 8)] + [nassau(113, 5.5)],
    'jz_north': [nassau(s, -5.0) for s in range(-78, 87, 8)] + [nassau(86, -5.0)]}
# Centreline, width, height, sheet, and which local side the track is on. 0 is an island with tracks both sides.
# The J Z platforms are both to the left of their track, which puts the Jamaica one west of Nassau St on the lower
# level and the Broad St one east of it on the upper, and that is why the right staircase matters more than the sign.
PLATFORMS = {
    'ac': ((-100., 0.), (92., 0.), 6.9, AC, 'A', 0),
    'william': (*line(*WILLIAM, -92, 70), 5.0, WILL, 'V', 0),
    'lex_down': (*line(*BROADWAY, -128, 34, -5.5), 4.6, LEX, 'L', 1),
    'lex_up': (*line(*BROADWAY, -128, 34, 5.5), 4.6, LEX, 'L', -1),
    'jz_south': (CURVES['jz_south'][0], CURVES['jz_south'][-1], 4.8, JZ_SOUTH, 'J', -1),
    'jz_north': (CURVES['jz_north'][0], CURVES['jz_north'][-1], 4.6, JZ_NORTH, 'K', 1),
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
    'mezz_west': [(-142., 3.6), (-10., 3.6), (-10., -3.6), (-88., -3.6), (-92., -26.), (-110., -44.), (-142., -44.)],
    # east of it: a strip and nothing else, because the 2 3 are a level up and then a level down from here
    # It only flares where the William St bank needs the room, and even there the tiled walls stay
    # close enough to the outer strings that the bank fills the end of the strip.
    'mezz_east': [(16., 3.6), (67., 3.6), (71., 5.3), (88., 5.3), (88., -5.3), (71., -5.3), (67., -3.6), (16., -3.6)],
    # Under Broadway to the downtown 4 5. The walks do not show a tube into the strip:
    # a stair comes down south from the fare area to a blank tiled landing, the route turns
    # east and drops again, and a 4.4 m corridor bends a little south as its floor falls
    # toward five steps back up into the mezzanine.
    'underpass_landing': [(-178.5, 3.0), (-170.5, 3.0), (-170.5, -2.8), (-178.5, -2.8)],
    'underpass': [(-167.5, 2.2), (-158., 2.2), (-150., 1.4), (-144.2, 1.4),
        (-144.2, -3.0), (-150., -3.0), (-158., -2.2), (-167.5, -2.2)],
    # the Dey St passage, which leaves the paid part and ends at a gate in this game
    # 8.8 m of passage, then a real concourse at the Fulton end. A 12 m tube the whole
    # way made the walk feel half as long and left fare control nowhere to arrive.
    'dey': [(-192., -39.6), (-154., -39.6), (-148., -38.), (-128., -38.), (-128., -50.),
        (-148., -50.), (-154., -48.4), (-192., -48.4)],
    # the Fulton Center concourse east of the uptown 4 5. The unpaid end is north of the gates,
    # the well stands in the paid floor, and the Corbin side keeps its own small unpaid strip
    'center_hall': [(-151., 14.), (-138., 20.), (-118., 18.), (-110., 8.), (-110., -24.), (-118., -34.), (-146., -34.),
        (-150., -20.), (-152., -20.), (-153., -6.), (-151., -6.)],
    # street level in the glass building, and the two balcony plates over it. Their north edges
    # stop short of the front, so the doors open into the full height of the hall
    'center_street': [(-149., 18.), (-109., 18.), (-109., -30.), (-116., -34.), (-144., -34.), (-149., -28.)],
    'center_balcony': [(-148., 6.), (-110., 6.), (-110., -28.), (-148., -28.)],
    'center_gallery': [(-147., 5.), (-111., 5.), (-111., -27.), (-147., -27.)],
    'lex_west': [(-186., 30.), (-168., 28.), (-166., 12.), (-169., 12.), (-170., -4.), (-167., -4.), (-166., -14.),
        (-184., -16.)],
    # The lower concourse does not stop at the well. Its west arm runs under Broadway to the
    # downtown escalator lobby, north of the Dey St fare line, and the room above is the widening
    # of the downtown platform where that escalator, its fixed stair and the Dey fare control
    # all land. The platform wall opens to it in two places, not along its whole back.
    'center_downtown_low': [(-140., -11.), (-162., -10.), (-168., -4.5), (-177., -4.5), (-182., -9.),
        (-183., -30.), (-178., -35.5), (-168., -31.), (-140., -25.)],
    'lex_dey': [at(*BROADWAY, -7., -16.5), at(*BROADWAY, -7., -7.3), at(*BROADWAY, -45., -7.3),
        at(*BROADWAY, -45., -16.5)],
    'lex_south_west': [(-204., -104.), (-186., -106.), (-183., -128.), (-190., -140.), (-206., -136.)],
    'lex_south_east': [(-174., -108.), (-158., -104.), (-152., -122.), (-158., -138.), (-176., -134.)],
    # Nassau St entrances. The west one is for Jamaica and the A C, the east hall is the Broad St platform's own,
    # and the south one comes up at John St in the rush
    'nassau_west': [(-28., 16.), (-8., 16.), (-8., 4.), (-28., 4.)],
    # The Broad St hall is a cross room at Fulton St, not a second mezzanine: platform doors and the glass
    # elevator west, the open bank well in the middle, and fare control with the street stair east of it.
    'jz_south_hall': [(7.5, 8.5), (30., 8.5), (30., -8.5), (7.5, -8.5)],
    # South of the platform the station keeps going for about 46 m. The passage is 4.4 m of plain white tile
    # on the platform's own line, then it opens east at John St, where tall gates stand in its east side and
    # a cream brick wall ends the walk. A broad hall beside the track was never this place.
    'jz_south_passage': ribbon([nassau(s, 5.8) for s in range(-49, -97, -8)] + [nassau(-96, 5.8)], 4.4),
    'nassau_south': [(7., -88.), (26., -88.), (26., -106.), (7., -106.)],
    # The William St end, held to the map's strip and to the walks. The bank rises in a tiled well
    # 10.6 m across, the passage east of its landing is 5.6 m and bends, and the 2 3 mezzanine is
    # about 7 m over the island with its stair wells hard against the east wall. It jogs west south
    # of the gate and east again toward John St, so no one view shows the whole run. The wider
    # pieces are only where fare control sits to the side. An earlier outline gave this transfer
    # 15 to 18 m of pale floor, which is a different station and a much easier trip.
    'william_well': [(75., 5.3), (97., 5.3), (97., -5.3), (75., -5.3)],
    'william_passage': [(95., 2.8), (99., 2.6), (99., 4.2), (102.5, 4.2), (102.5, 2.2), (108., 2.8),
        (113., 4.5), (114., -2.5), (108., -3.2), (102., -2.8), (95., -2.8)],
    'william_mezz': [(110.6, 34.), (117.4, 35.), (118.2, 24.), (119.2, 16.), (119.8, 7.), (120.3, 2.), (120.7, -6.), (121., -9.), (122., -20.), (123.2, -33.), (126.2, -44.), (127.2, -58.),
        (130., -70.), (131.2, -82.), (130., -93.), (123.5, -95.), (121., -86.), (120.2, -74.),
        (118.6, -62.), (119.4, -50.), (117.2, -38.), (115.8, -24.), (114.8, -13.), (110.7, -11.),
        (110.4, -2.5),
        (111.2, 3.), (110.8, 12.), (111.2, 22.)],
}
HOLES = {}
ROOMS = {
    **{n: (ribbon(CURVES[n], w) if n in CURVES else band(a, b, w), flat(h), s) for n, (a, b, w, h, s, _) in PLATFORMS.items()},
    'mezz_west': (OUTLINES['mezz_west'], flat(IND_MEZZ), 'M'),
    'mezz_east': (OUTLINES['mezz_east'], flat(IND_MEZZ), 'M'),
    'underpass_landing': (OUTLINES['underpass_landing'], flat(7.2), 'P'),
    'underpass': (OUTLINES['underpass'], slope((-167.5, 0.), 4.75, (-144.2, 0.), 4.10), 'M'),
    'dey': (OUTLINES['dey'], flat(IND_MEZZ), 'M'),
    'center_hall': (OUTLINES['center_hall'], flat(LEX), 'U'),
    'center_street': (OUTLINES['center_street'], flat(STREET), 'C'),
    'center_balcony': (OUTLINES['center_balcony'], flat(CENTER_BALCONY), 'B'),
    'center_gallery': (OUTLINES['center_gallery'], flat(CENTER_GALLERY), 'G'),
    'lex_west': (OUTLINES['lex_west'], flat(LEX), 'U'),
    # A shallow fall west of the well. The A C mezzanine sits a little over the lower concourse,
    # and those 35 cm are the difference between the escalator's published 6.15 m rise and the
    # 5.8 m a flat floor at mezzanine height would have given it.
    'center_downtown_low': (OUTLINES['center_downtown_low'], slope((-140., 0.), IND_MEZZ, (-154., 0.), LEX - 6.15), 'M'),
    'lex_dey': (OUTLINES['lex_dey'], flat(LEX), 'U'),
    'lex_south_west': (OUTLINES['lex_south_west'], flat(LEX), 'U'),
    'lex_south_east': (OUTLINES['lex_south_east'], flat(LEX), 'U'),
    'nassau_west': (OUTLINES['nassau_west'], flat(JZ_SOUTH + 1.0), 'U'),
    'jz_south_hall': (OUTLINES['jz_south_hall'], flat(JZ_SOUTH), 'U'),
    'jz_south_passage': (OUTLINES['jz_south_passage'], flat(JZ_SOUTH), 'U'),
    'nassau_south': (OUTLINES['nassau_south'], flat(JZ_SOUTH), 'U'),
    'william_well': (OUTLINES['william_well'], flat(WILL_MEZZ - .5), 'U'),
    'william_passage': (OUTLINES['william_passage'], slope((95., 0.), WILL_MEZZ - .5, (113., 0.), WILL_MEZZ), 'U'),
    'william_mezz': (OUTLINES['william_mezz'], flat(WILL_MEZZ), 'U'),
    # Fare rooms off the side of the strip, in sight from it, not halls of their own
    'william_fulton_lobby': ([(118., 23.), (133., 23.), (133., 9.), (118.5, 9.)], flat(WILL_MEZZ), 'U'),
    'william_john_lobby': ([(128., -64.), (145., -64.), (145., -82.), (129., -82.)], flat(WILL_MEZZ), 'U'),
}

STAIRS, MOVING = {}, set()
# The A C platform's own stairs, one after another, at the places the map draws them. Six come up west of Nassau and
# four east of it, which is the count in the video Gabe sent, and it is not a coincidence: the west six are the only
# way to a Jamaica J and the east four are the only way to a Broad St one. The westmost runs up toward Broadway into
# the concourse, the rest run up away from Nassau so their landings do not sit in the middle of the strip.
for i, x in enumerate((-86., -75., -58., -32., -19.)):
    STAIRS[f'ac_west{i}'] = flight((x + 4.5, 0.), (x - 4.5, 0.), 2.85, 'ac', 'mezz_west')
STAIRS['ac_west_end'] = flight((-93., 0.), (-102., 0.), 3.0, 'ac', 'mezz_west')
for i, x in enumerate((30., 41., 53., 65.)):
    STAIRS[f'ac_east{i}'] = flight((x - 4.5, 0.), (x + 4.5, 0.), 2.85, 'ac', 'mezz_east')
# The two J Z levels, each from its own half of the mezzanine and neither from the other.
STAIRS['mezz_jz_north'] = flight((-12., 0.), (-7.5, 0.), 3.2, 'mezz_west', 'jz_north')
STAIRS['mezz_jz_south'] = flight((22., 0.), (13., 0.), 6.0, 'mezz_east', 'jz_south_hall')
STAIRS['mezz_nassau_west'] = flight((-26., 1.), (-26., 11.8), 2.8, 'mezz_west', 'nassau_west')
# The Fulton Center, level by level. Two escalator pairs flank the well between street level and
# the unpaid concourse. Past the gates, a wide fixed stair and another pair go down together to
# the lower concourse. The underpass coming up into the downtown 4 5 lobby stays its own way.
# Uptown and downtown do not use the same way down, which is real. The spiral stairs round the
# glass elevator are curved, so the builder carries those two itself.
STAIRS['center_esc_west'] = flight((-144., 8.), (-144., -2.5), 3.4, 'center_hall', 'center_street'); MOVING.add('center_esc_west')
STAIRS['center_esc_east'] = flight((-118., 8.), (-118., -2.5), 3.4, 'center_hall', 'center_street'); MOVING.add('center_esc_east')
STAIRS['center_esc'] = flight((-121.5, -25.5), (-121.5, -14.), 3.6, 'mezz_west', 'center_hall'); MOVING.add('center_esc')
STAIRS['center_stair'] = flight((-115., -25.), (-115., -14.), 6.0, 'mezz_west', 'center_hall')
STAIRS['underpass_lex'] = flight((-175., 1.0), (-175., 10.0), 3.4, 'underpass_landing', 'lex_west')
STAIRS['underpass_west'] = flight((-166.5, 0.), (-171.5, 0.), 3.8, 'underpass', 'underpass_landing')
STAIRS['underpass_east'] = flight((-144.7, -.8), (-141.3, -.8), 4.0, 'underpass', 'mezz_west')
# One escalator to the downtown 4 5, not a pair. Both full tours ride the same single lane up
# from the lower concourse, southward in a white tiled shaft, and land on the platform widening
# with the train on their left. The equipment list names one machine for it too. Coming back
# down is the fixed stair beside it or the underpass, which is why no down lane is invented here.
STAIRS['downtown_esc'] = flight(at(*BROADWAY, -14.5, -9.8), at(*BROADWAY, -25.2, -9.8), 2.1, 'center_downtown_low', 'lex_dey'); MOVING.add('downtown_esc')
STAIRS['downtown_stair'] = flight(at(*BROADWAY, -14.5, -13.9), at(*BROADWAY, -25.2, -13.9), 2.6, 'center_downtown_low', 'lex_dey')
# East, where you go up before you can go down: escalators and a stair to the passage, then four stairs in the
# middle of a five metre island.
# A pair of escalators between two fixed stairs, which is what stands there. One stair alone made
# everybody for William St queue through the escalator landing.
# The fixed stairs start in front of you and the escalator foot sits recessed between them, which
# is how every walk meets this bank. Outer walls are 40 cm from the stair strings.
STAIRS['east_esc'] = flight((79., 0.), (88.2, 0.), 3.2, 'mezz_east', 'william_well'); MOVING.add('east_esc')
STAIRS['east_stair'] = flight((75., -3.7), (84.1, -3.7), 2.4, 'mezz_east', 'william_well')
STAIRS['east_stair_north'] = flight((75., 3.7), (84.1, 3.7), 2.4, 'mezz_east', 'william_well')
for i, s in enumerate((18., 50., 78., 100.)):  # the last one clear of the William St gates, which its landing used to sit in
    STAIRS[f'william{i}'] = along('william', s, s + 9.5, 1.8, 'william', 'william_mezz')

# Street doors, the busy ones first. A flight, what the sign says, and how many people want it next to the others.
# The big halls take most of the street crowd. Sending the small Nassau St and William St lobbies as
# many people as Broadway filled them with people walking in one door and out another, and nobody
# changing trains could get through their gates. Cutting the street as a whole was worse, because
# it put everybody onto the A C platform instead.
EXITS = {
    'ex_fulton_center': (flight((-131., 16.5), (-131., 20.5), 12.0, 'center_street', 'up_fulton_center'), 'Broadway & Fulton St', 24),
    'ex_corbin': (flight((-122., -32.2), (-122., -42.), 3.4, 'center_hall', 'up_corbin'), 'John St', 13),
    'ex_dey': (flight((-186., -44.6), (-186., -24.), 3.2, 'dey', 'up_dey'), 'Dey St & Broadway', 8),
    'ex_bway_fulton': (flight((-178., 20.2), (-178., 30.), 3.0, 'lex_west', 'up_bway_fulton'), 'Broadway & Fulton St', 10),
    'ex_dey_downtown': (flight(at(*BROADWAY, -40., -12.), at(*BROADWAY, -51.5, -12.), 3.4, 'lex_dey', 'up_dey_downtown'), 'Dey St & Broadway', 3),
    'ex_cortlandt': (flight((-198.2, -118.), (-208., -118.), 3.0, 'lex_south_west', 'up_cortlandt'), 'Cortlandt St & Broadway', 6),
    'ex_maiden': (flight((-159.8, -118.), (-150., -118.), 2.8, 'lex_south_east', 'up_maiden'), 'Maiden Ln & Broadway', 4),
    'ex_nassau_west': (flight((-15., 14.8), (-15., 24.), 3.0, 'nassau_west', 'up_nassau_west'), 'Nassau St & Fulton St', 2),
    'ex_nassau_east': (flight((27.8, 2.), (27.8, 13.), 3.0, 'jz_south_hall', 'up_nassau_east'), 'Nassau St & Fulton St', 4),
    'ex_nassau_john': (flight((20., -96.), (20., -107.), 3.4, 'nassau_south', 'up_nassau_john'), 'Nassau St & John St', 3),
    'ex_william_fulton': (flight((127.2, 16.5), (138., 16.5), 3.6, 'william_fulton_lobby', 'up_william_fulton'), 'William St & Fulton St', 5),
    # Fulton and William has stairs on more than one corner. One building stair carrying the
    # whole street crowd wedged solid at its top in the trip test, in both directions at once.
    'ex_william_fulton_south': (flight((127.2, 10.8), (138., 10.8), 2.8, 'william_fulton_lobby', 'up_william_fulton_south'), 'William St & Fulton St', 4),
    'ex_william_north': (flight((112., 31.2), (112., 42.), 3.6, 'william_mezz', 'up_william_north'), 'William St', 3),
    'ex_william_john': (flight((139.2, -72.), (150., -72.), 4.2, 'william_john_lobby', 'up_william_john'), 'William St & John St', 4),
}
# Level doorways through the backs of the side platforms, which is how this station connects. A link runs a little
# into the room at each end, so the strip really crosses the wall.
LINKS = {
    'lex_up_center': flight((-156., -13.), (-148., -13.), 7.0, 'lex_up', 'center_hall'),
    'lex_up_center_north': flight((-154., -1.), (-147., -1.), 4.0, 'lex_up', 'center_hall'),
    'lex_down_west': flight((-165., 4.), (-172., 4.), 6.0, 'lex_down', 'lex_west'),
    'lex_down_west_north': flight((-163., 11.), (-170., 11.), 3.6, 'lex_down', 'lex_west'),
    'lex_down_dey': flight(at(*BROADWAY, -23., -5.5), at(*BROADWAY, -23., -11.), 8.0, 'lex_down', 'lex_dey'),
    'lex_down_dey_north': flight(at(*BROADWAY, -10.5, -5.5), at(*BROADWAY, -10.5, -11.), 4.5, 'lex_down', 'lex_dey'),
    'lex_down_south': flight((-186., -116.), (-194., -116.), 5.0, 'lex_down', 'lex_south_west'),
    'lex_up_south': flight((-175., -118.), (-167., -118.), 5.0, 'lex_up', 'lex_south_east'),
    'jz_south_hall_a': flight((4.5, -5.5), (11., -5.5), 4.2, 'jz_south', 'jz_south_hall'),
    'jz_south_hall_b': flight((5.5, 5.5), (12., 5.5), 4.2, 'jz_south', 'jz_south_hall'),
    'jz_south_john': flight(nassau(-47, 5.8), nassau(-54, 5.8), 4.2, 'jz_south', 'jz_south_passage'),
}
# The A C is low over its island, with the plant in the clear height rather than a black lid over it.
CLEAR = {'ac': 3.2, 'william': 3.1, 'lex_down': 3.2, 'lex_up': 3.2, 'jz_south': 3.0, 'jz_north': 3.0,
    'mezz_west': 2.9, 'mezz_east': 2.9, 'underpass': 2.55, 'underpass_landing': 3.4, 'dey': 3.4, 'center_hall': 5.2, 'center_street': 4.6, 'center_balcony': 4.2, 'center_gallery': 3.6, 'lex_west': 3.0,
    'center_downtown_low': 2.9, 'lex_dey': 3.0, 'lex_south_west': 3.0, 'lex_south_east': 3.0, 'nassau_west': 2.8, 'jz_south_hall': 2.9, 'jz_south_passage': 2.65, 'nassau_south': 2.8,
    'william_well': 4.6, 'william_passage': 2.6, 'william_mezz': 2.55,
    'william_fulton_lobby': 2.65, 'william_john_lobby': 2.65}
# The road an exit comes up beside, then the cross street where there is a corner to see. These are narrow streets
# with buildings right on top of them, which is why the station under them has no room to spare either.
STREETS = {
    'ex_fulton_center': [((-160., 24.), 10, 9.0), ((-118., 26.), 90, 8.0)],
    'ex_corbin': [((-122., -46.), 90, 7.5)],
    'ex_dey': [((-198., -44.), 10, 9.0), ((-196., -40.), 90, 7.5)],
    'ex_bway_fulton': [((-178., 34.), 10, 9.0), ((-178., 32.), 90, 8.0)],
    'ex_dey_downtown': [((-196., -52.), 10, 9.0), ((-188., -50.), 90, 7.5)],
    'ex_cortlandt': [((-210., -118.), 10, 9.0), ((-208., -114.), 90, 8.0)],
    'ex_maiden': [((-148., -118.), 10, 9.0), ((-150., -112.), 90, 7.5)],
    'ex_nassau_west': [((-18., 28.), 4, 7.5), ((-18., 26.), 90, 8.0)],
    'ex_nassau_east': [((24., 17.), 4, 7.5), ((24., 15.), 90, 8.0)],
    'ex_nassau_john': [((16., -111.), 4, 7.5), ((16., -109.), 90, 7.5)],
    'ex_william_fulton': [((134., 16.), -7, 7.5), ((132., 20.), 90, 8.0)],
    'ex_william_fulton_south': [((134., 10.), -7, 7.5)],
    'ex_william_north': [((112., 46.), -7, 7.5)],
    'ex_william_john': [((144., -72.), -7, 7.5), ((142., -76.), 90, 7.5)],
}
# Turnstiles stand at the street and nowhere else, so changing trains never wants a tap and leaving is free. Line
# points go in the order that leaves the street on your right as you walk along the line, which is what the builder
# needs to turn the gates the right way round. Every line runs a little past the walls it meets, because
# a fence that stops a cell short is a gap the whole crowd queues through, and the William St lines sit
# far enough into their lobbies to leave a landing on both sides.
FARE = {
    'center_north': ('center_hall', [(-109., 3.), (-152., 3.)], [((-137., 3.), (-125., 3.))], [(-141., 3.)]),
    'center_south': ('center_hall', [(-149., -27.), (-109., -27.)], [((-138., -27.), (-127., -27.))], []),   # clear of the wide stair bank north of the east lanes
    'dey': ('dey', [(-140., -37.), (-140., -51.)], [((-140., -47.), (-140., -41.))], []),
    'lex_west': ('lex_west', [(-165., 15.), (-186., 15.)], [((-182., 15.), (-174., 15.))], []),
    'lex_dey': ('lex_dey', [at(*BROADWAY, -36., -17.5), at(*BROADWAY, -36., -6.8)], [(at(*BROADWAY, -36., -15.), at(*BROADWAY, -36., -9.))], [at(*BROADWAY, -36., -16.4)]),
    'lex_south_west': ('lex_south_west', [(-192., -103.), (-192., -139.)], [((-192., -122.), (-192., -114.))], []),
    'lex_south_east': ('lex_south_east', [(-164., -137.), (-164., -105.)], [((-164., -122.), (-164., -114.))], []),
    'nassau_west': ('nassau_west', [(-20.5, 3.), (-20.5, 19.)], [((-20.5, 7.), (-20.5, 15.))], []),
    'jz_south': ('jz_south_hall', [(25., -9.), (25., 9.)], [((25., -3.), (25., 3.))], [(25., -6.2), (25., 6.2)]),
    'nassau_south': ('nassau_south', [(10.5, -107.), (10.5, -87.)], [], [(10.5, -100.5), (10.5, -99.1), (10.5, -97.7), (10.5, -96.3)]),
    'william_north': ('william_mezz', [(119., 24.), (110., 24.)], [((116.5, 24.), (112., 24.))], []),
    'william_fulton': ('william_fulton_lobby', [(123., 8.), (123., 24.)], [((123., 11.), (123., 21.))], []),
    'william_john': ('william_john_lobby', [(135., -83.), (135., -63.)], [((135., -77.), (135., -67.))], []),
}
CLOSED = [('dey', (-190.5, -48.4), (-190.5, -39.6), 'Dey St passage\nclosed')]
PLACES = {'(AC) platform': ('ac',), '(23) platform': ('william',), 'Downtown (45)': ('lex_down',),
    'Uptown (45)': ('lex_up',), '(JZ) to Broad St': ('jz_south',), '(JZ) to Jamaica': ('jz_north',),
    'A C mezzanine': ('mezz_west', 'mezz_east'), 'Fulton Center': ('center_hall', 'center_street', 'center_balcony', 'center_gallery', 'center_downtown_low'), 'Dey St passage': ('dey',),
    'Under Broadway': ('underpass', 'underpass_landing'), 'Broadway': ('lex_west', 'lex_dey', 'lex_south_west', 'lex_south_east'),
    'Nassau St': ('nassau_west', 'jz_south_hall', 'jz_south_passage', 'nassau_south'), 'William St passage': ('william_well', 'william_passage'),
    'William St mezzanine': ('william_mezz', 'william_fulton_lobby', 'william_john_lobby')}
# Signs never lie here. They are the real ones, which is worse: a Broad St J really is signed "via A C platform" from
# the west half of this station, because there is no other way to it. The builder hangs a board at a stair foot or
# top, or in a hall at the choice itself. A face is its items and what its arrows promise, and the same face is
# reused wherever the station says the same thing, the way the real boards repeat.
AC_DOWN = (('v', '(AC)', 'one level down'), (('v', ('ac',)),))
# What the real boards over those stairs say, and the whole reason people get lost here
VIA_EAST = (('v', '(AC)', '(23)', '& to Broad St\nvia A C platform', '(JZ)'), (('v', ('ac', 'william', 'jz_south')),))
VIA_WEST = (('v', '(AC)', '(45)', '& to Jamaica\nvia A C platform', '(JZ)'), (('v', ('ac', 'lex_down', 'lex_up', 'jz_north')),))
WEST_UP = (('Exit', 'Broadway & Fulton St', '(45)', 'To Jamaica Center', '(JZ)'), (('^', ('lex_down', 'lex_up', 'jz_north')),))
EAST_UP = (('Exit', 'William St', '(23)', 'To Broad St', '(JZ)'), (('^', ('william', 'jz_south')),))
TO_JAMAICA = (('^', '(JZ)', 'To Jamaica Center\nstraight ahead'), (('^', ('jz_north',)),))
TO_BROAD = (('^', 'Exit', 'Nassau Street &\nFulton Street', 'To Broad St', '(JZ)'), (('^', ('jz_south',)),))
# Each 4 5 flight serves one platform, so its board names that platform alone. A board only promises both where
# both really are the same way, on the A C stairs and well east in the west mezzanine, before the choice happens.
UPTOWN_45 = (('^', 'Uptown & The Bronx', '(45)'), (('^', ('lex_up',)),))
DOWNTOWN_45 = (('^', 'Downtown & Brooklyn', '(45)'), (('^', ('lex_down',)),))
WEST_45 = (('^', '(45)', 'Downtown\n& Uptown', 'Exit', 'Broadway'), (('^', ('lex_down', 'lex_up')),))
TO_WILLIAM = (('^', 'Exit', 'William Street & Fulton Street\n9/11 Memorial', '(23)'), (('^', ('william',)),))
TO_WILLIAM_ESC = (('^', 'Exit', 'William Street & Fulton Street\n9/11 Memorial', '(23)', '#'), (('^', ('william',)),))
# The board at the east end of the strip, pointing back down the nearest A C stair. The 4 5 and the
# Jamaica J really are that way, by way of the platform below, so the board keeps its promise.
DOWN_AC_45 = (('v', '(45)', '(AC)', 'Brooklyn & Queens', '(JZ)'), (('v', ('ac', 'lex_down', 'lex_up', 'jz_north')),))
# The top of a flight gets the transfers below it, never the train the reader has just left behind. That is why the
# Jamaica and Broad St stair tops do not share these faces, and why the William St escalator tops do not promise the
# 2 3, which is behind the reader in the William St mezzanine.
AC_WEST = (('v', '(AC)', '(JZ)', 'To Jamaica Center'), (('v', ('ac', 'jz_north')),))
AC_EAST = (('v', '(AC)', '(JZ)', 'To Broad Street'), (('v', ('ac', 'jz_south')),))
AC_JAMAICA = (('^', '(AC)', '(JZ)', 'To Jamaica Center'), (('^', ('ac', 'jz_north')),))
AC_BROAD = (('^', '(AC)', '(JZ)', 'To Broad Street'), (('^', ('ac', 'jz_south')),))
FROM_BROAD = (('v', '(AC)', '(23)', '& to Jamaica\nvia A C platform'), (('v', ('ac', 'william', 'jz_north')),))
EXIT_UP = (('^', 'Exit'), ())
# The board over the fixed stair down from the downtown fare area, as the tours read it
DOWN_ALL = (('v', '(AC)', '(JZ)', '(23)', '& Uptown & The Bronx', '(45)'), (('v', ('ac', 'jz_north', 'william', 'lex_up')),))
# Over the underpass mouth, as the walks read it. The exit is up the same stairs, and the
# route promise is the downtown platform alone.
DOWN_DOWNTOWN = (('v', 'Exit', 'Fulton St &\nBroadway', '|', 'Downtown &\nBrooklyn', '(45)'), (('v', ('lex_down',)),))
SIGNS = []
for n in [f'ac_west{i}' for i in range(5)] + ['ac_west_end']:
    SIGNS += [('foot', n, 4.6, WEST_UP, None), ('top', n, 4.2, VIA_EAST, None)]
for n in [f'ac_east{i}' for i in range(4)]:
    SIGNS += [('foot', n, 4.2, EAST_UP, None), ('top', n, 4.2, VIA_WEST, None)]
SIGNS += [
    ('foot', 'mezz_jz_north', 3.4, TO_JAMAICA, None), ('top', 'mezz_jz_north', 4.2, VIA_EAST, None),
    ('foot', 'mezz_jz_south', 5.8, TO_BROAD, None),
    # The Broad St bank's top sign hangs over the hall floor before the opening. At the stair top itself nobody could stand under it, because the centre rails and the well are what is there.
    ('hall', 'jz_south_hall', (8.5, 0.), (22., 0.), 4.4, FROM_BROAD, None),
    ('foot', 'mezz_nassau_west', 3.1, (('^', 'Exit', 'Nassau St & Fulton St'), ()), None),
    ('top', 'mezz_nassau_west', 3.4, AC_WEST, None),
    ('foot', 'center_esc', 3.4, UPTOWN_45, None), ('top', 'center_esc', 3.4, AC_WEST, None),
    ('foot', 'center_stair', 4.4, (('^', 'Exit', 'Broadway & Fulton Street', '(45)'), (('^', ('lex_up',)),)), None),
    ('top', 'center_stair', 4.4, (('v', '(AC)', '(JZ)', 'To Jamaica Center'), (('v', ('ac', 'jz_north')),)), None),
    ('foot', 'center_esc_west', 3.4, (('^', 'Exit', 'Broadway & Fulton St'), ()), None),
    ('foot', 'center_esc_east', 3.4, (('^', 'Exit', 'Broadway & Fulton St'), ()), None),
    ('top', 'center_esc_west', 3.4, (('v', '(ACJZ2345)'), (('v', ('ac',)),)), None),
    ('top', 'center_esc_east', 3.4, (('v', '(ACJZ2345)'), (('v', ('ac',)),)), None),
    ('foot', 'underpass_lex', 3.4, DOWNTOWN_45, None),
    ('foot', 'underpass_west', 3.4, DOWNTOWN_45, None), ('top', 'underpass_west', 3.4, AC_WEST, None),
    ('foot', 'underpass_east', 3.4, AC_JAMAICA, None), ('top', 'underpass_east', 4.4, DOWN_DOWNTOWN, None),
    ('foot', 'downtown_esc', 3.4, DOWNTOWN_45, None),
    ('foot', 'downtown_stair', 3.4, DOWNTOWN_45, None), ('top', 'downtown_stair', 4.4, DOWN_ALL, None),
    ('top', 'underpass_lex', 4.4, DOWN_ALL, None),
    ('foot', 'east_esc', 4.2, TO_WILLIAM_ESC, None), ('top', 'east_esc', 3.4, AC_EAST, None),
    ('foot', 'east_stair', 3.1, TO_WILLIAM, None), ('foot', 'east_stair_north', 3.1, TO_WILLIAM, None),  # no boards over the stair tops; the ships own that wall
]
for i in range(4):
    SIGNS += [('foot', f'william{i}', 3.4, (('^', 'Exit', 'William St & Fulton St\n9/11 Memorial'),
            ()), None),
        # A plain down arrow and the routes, the way the wells really announce themselves. Which
        # side is which waits until you are halfway down, where the builder hangs the split.
        ('top', f'william{i}', 1.5, (('v', '(23)'), (('v', ('william',)),)), None)]
# Where the choice really is. The A C platform gets the boards that send you to one end or the other, because that
# is the decision this station is about, and each half of the mezzanine says plainly what it cannot reach.
WEST = (('^', '(45)', '(JZ)', 'To Jamaica Center'), (('^', ('lex_down', 'lex_up', 'jz_north')),))
LEX_CHOICE = (('<', '(45)', 'Uptown &\nThe Bronx', '|', '^', '(45)', 'Downtown &\nBrooklyn'),
    (('<', ('lex_up',)), ('^', ('lex_down',))))
EAST = (('^', '(23)', '(JZ)', 'To Broad Street'), (('^', ('william', 'jz_south')),))
for x in (-4., 60.):  # not beside a nearer stair the board does not mean; every name on it has to come closer when you follow it
    SIGNS.append(('hall', 'ac', (x, 2.1), (x - 20., 2.1), 3.4, WEST, EAST))
SIGNS += [
    ('hall', 'mezz_west', (-34., 2.2), (-10., 2.2), 3.4, TO_JAMAICA, WEST_45),
    # The 4 5 choice itself. Uptown turns left into the south concourse for the Fulton Center flights, downtown
    # stays in the strip for the underpass at its west end, and each arrow promises only the platform it reaches.
    # The board is at -106 rather than at the concourse edge, because the A C west end stair occupies the strip
    # from -102 to -93. A board at -96 would hang over that flight, sit behind the people coming up it, and point
    # its left arrow at the concourse wall. At -106 the left arrow has open concourse floor all the way south to
    # the center stair and escalator feet to its west, and the straight arrow has open strip all the way west.
    ('hall', 'mezz_west', (-106., 0.), (-130., 0.), 4.4, LEX_CHOICE, AC_JAMAICA),
    # The same choice again at the west end, for the people the first board could not help. Westbound, the left
    # turn here is west of the north center escalator flight, so it reaches that escalator's foot at (-132, -4)
    # instead of its side, and somebody who came down from the Fulton Center gets downtown straight ahead.
    # Somebody coming back east from downtown with the wrong side in mind gets the same escalator as a right turn
    # south, while the strip east is the A C and Jamaica.
    ('hall', 'mezz_west', (-138.5, -.8), (-160., -.8), 4.4, LEX_CHOICE,
        (('^', '(AC)', '(JZ)', 'To Jamaica', '|', '>', '(45)', 'Uptown &\nThe Bronx'),
            (('^', ('ac', 'jz_north')), ('>', ('lex_up',))))),
    ('hall', 'mezz_east', (42., 2.2), (80., 2.2), 4.4, TO_WILLIAM,
        (('^', '(JZ)', 'To Broad Street'), (('^', ('jz_south',)),))),
    # At the bank itself: the full exit board ahead, and the way back down behind you
    ('hall', 'mezz_east', (70., 0.), (84., 0.), 4.4, TO_WILLIAM, DOWN_AC_45),
    ('hall', 'william_well', (93., 0.), (108., 0.), 4.4, TO_WILLIAM, AC_EAST),
    ('hall', 'william_passage', (105., 0.), (90., 0.), 3.4, AC_BROAD, TO_WILLIAM),
    ('hall', 'william_mezz', (117., -20.), (114., 2.), 3.4, AC_BROAD, None),
    # The big transfer board in the Fulton Center, southbound off the Broadway and Fulton St gates. It hangs east
    # of the round atrium and north of the escalator tops, in the open floor between the north escalator top at
    # (-120, -4) and the stair top at (-114, -11). Further south it would sit between those tops, where walking
    # on no longer gets a reader closer to either of them. The A C is two levels down from here, not one.
    ('hall', 'center_hall', (-117., -3.), (-117., -20.), 4.4,
        (('^', '(AC)', '2 levels down', '(JZ)', 'To Jamaica Center'), (('^', ('ac', 'jz_north')),)),
        (('^', 'Exit', 'Broadway & Fulton St'), ())),
    # The choice in the lower concourse: the strip east, or up to the uptown 4 5 and the gates
    ('hall', 'mezz_west', (-118., -30.), (-100., -30.), 4.4,
        (('^', '(AC)', '(JZ)', 'To Jamaica Center'), (('^', ('ac', 'jz_north')),)), None),
    # The west arm's own choice, before the doors to the downtown lobby
    ('hall', 'center_downtown_low', (-148., -18.), (-172., -18.), 3.4, DOWNTOWN_45, AC_JAMAICA),
    ('hall', 'mezz_west', (-136., -18.), (-160., -18.), 3.4, DOWNTOWN_45, AC_JAMAICA),
    ('hall', 'jz_south_hall', (23.8, -5.5), (18., -5.5), 3.4,
        (('^', '(AC)', '(23)'), (('^', ('ac', 'william')),)), None),
    ('hall', 'lex_west', (-174., 12.), (-172., 2.), 3.4, AC_JAMAICA, None),
]
# Hard mode is a place, not a set of tricks. The crowd is as thick as the game allows and the clock is shorter than
# it would be for a way that long anywhere else. The numbers come from playing it, not from a guess. A fresh 200-seed
# sample at 1500 people, with crowd recovery in, put the ordinary good walker at a median 1.35 times the shortest
# time on train trips. A clock of 1.35 times plus six seconds leaves that walker a median eight seconds in hand and
# catches the first train about four times in five. One wrong staircase spends more than eight seconds, while perfect
# runs at a median .76 times the shortest show there is plenty to get back by running. The usual clock elsewhere is
# 1.5 plus eight, and the old 1.48 here left a median seventeen seconds, which was not hard enough.
HARD = (1150, 1.35, 6)  # 1500 made a 15 second queue on a stair with no way past; a speedrun player needs a lane
# The trips that make New Yorkers swear, and every one of them crosses at least two real levels. A Broad St J to a
# Jamaica J is in here on purpose: those platforms are one over the other and the only way between them is down to
# the A C, along it, and back up the other half of the mezzanine. The 4 5 to Jamaica trips are not here, because
# they only cross one real level. The half metre step between the west mezzanine and the Jamaica platform is a
# second flight, but it is not a level, and counting it as one let four long straight walks along that mezzanine
# pretend to be hard trips. Cortlandt St to Jamaica is out too, since it is mostly a slog along the downtown 4 5
# platform and then the mezzanine, and it never touches the A C at all. There are simply fewer trips now.
# Cortlandt St to William St, the way back, and Maiden Ln to William St are not here either. At 174 to 188
# seconds of shortest time they were four minute walks, most of it a straight slog along a platform, and the
# next trip down is 157.
LEX_T, WILL_T, AC_T = ('lex_down_downtown', 'lex_up_uptown'), ('william_uptown', 'william_brooklyn'), ('ac_uptown', 'ac_brooklyn')
JAMAICA, BROAD = 'jz_north_jamaica', 'jz_south_broad'
TRIPS = []
for a, b in [(LEX_T, WILL_T), (WILL_T, LEX_T), (AC_T, LEX_T), (LEX_T, AC_T), (AC_T, WILL_T), (WILL_T, AC_T)]:
    TRIPS += [(x, y) for x in a for y in b]
for group, j in [(LEX_T, BROAD), (WILL_T, JAMAICA), (WILL_T, BROAD), (AC_T, BROAD)]:
    TRIPS += [(x, j) for x in group] + [(j, x) for x in group]
TRIPS += [(BROAD, JAMAICA), (JAMAICA, BROAD)]
TRIPS += [
    ('ex_william_fulton', 'lex_up_uptown'), ('ex_william_fulton', JAMAICA), ('ex_william_john', 'lex_down_downtown'),
    ('ex_william_north', JAMAICA), ('ex_fulton_center', 'william_brooklyn'), ('ex_fulton_center', BROAD),
    ('ex_maiden', BROAD), ('ex_dey', BROAD), ('ex_dey', 'william_uptown'), ('ex_corbin', 'william_brooklyn'),
    ('ex_nassau_john', 'lex_up_uptown'), ('ex_nassau_west', BROAD), ('ex_nassau_east', JAMAICA),
    ('ex_bway_fulton', BROAD), ('ex_bway_fulton', 'william_brooklyn'),
    ('william_uptown', 'ex_fulton_center'), (BROAD, 'ex_fulton_center'),
    (BROAD, 'ex_maiden'), (JAMAICA, 'ex_william_fulton'), (JAMAICA, 'ex_william_john'),
    ('lex_down_downtown', 'ex_william_fulton'), ('lex_up_uptown', 'ex_william_john'),
    ('ac_uptown', 'ex_william_north'), ('ac_brooklyn', 'ex_cortlandt'), ('william_uptown', 'ex_dey'),
    (JAMAICA, 'ex_nassau_john'), (BROAD, 'ex_nassau_west'),
]
