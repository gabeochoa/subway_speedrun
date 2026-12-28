# The man with the double seconds at the far end of the Broadway platform, in
# tools/people_playing.py's own-way hook. Five standing ways end to start, and every end is a
# place his sticks really land: a named note area on each pan, low G, high G, E minor, A minor
# and D, in an order a tune can walk round. Two frames cannot play a pan, but five places
# joined in a ring can, because src/more/steel_pan.h chooses when he leaves one, which stick
# falls and which only hovers, and tools/things/steel_pan.py builds the pans, the note areas
# and the sticks on these same numbers. Change one and you change all three.
#
# The pans are a 55 gallon drum across, 57.2 cm, their rims a metre up and tipped 20 degrees
# toward him, the way the ones in the subway are. A note is its place on a double second:
# the angle round the pan from the far edge, and how far out it is, with the dish sunk
# 14.8 cm in the middle. His wrist is a stick's length behind and above the note, always the
# same stick, so the rubber tip cannot drift off the area it is sounding.
PAN_R, PAN_TIP = .286, math.radians(20)
PAN_KEYS = [  # left note, right note: (degrees from the far edge, how far out), then his lean, roll and turn
    ((227, .76), (272, .76), 7, -4, 6),     # D4 and G3, out at the edges, leaned into it
    ((237, .42), (62, .42), 5, 3, -5),      # D5 and B4
    ((302, .42), (2, .42), 8, -2, 3),       # E5 and G5, the furthest reach of the tune
    ((62, .42), (0, 0), 6, 5, -8),          # C5 and A5 in the middle of the right pan
    ((127, .42), (182, .42), 4, -3, 7),     # F sharp 5 and A4, close in, standing back a little
]

def pan_note(side, note):
    angle, out = note; a = math.radians(angle)
    u, v = -math.sin(a) * out * PAN_R, math.cos(a) * out * PAN_R   # page right is his right
    depth = .148 * max(0., 1 - out * out) ** .82 - .005             # the dish, less the hammered island
    n = Vector((0, math.cos(PAN_TIP), -math.sin(PAN_TIP)))
    return Vector((side * .305 + u, 1.01 + v * math.sin(PAN_TIP), .45 + v * math.cos(PAN_TIP))) - n * depth

def pan_wrist(side, note):
    return pan_note(side, note) - Vector((-side * .024, -.132, .146))   # a 23 cm stick, held near the butt

def pan_fist(p, side):
    # Fingers round a stick, not a flat hand near one: over it, down the far side and back
    # underneath, the thumb across them and the index a little way up the shaft.
    for i in range(1, 5):
        p.aim(f'Bip01 {side} Finger{i}', f'Bip01 {side} Finger{i}1', (.05 * (i - 2), -1, .34))
        p.aim(f'Bip01 {side} Finger{i}1', f'Bip01 {side} Finger{i}2', (0, -.30, -1))
        p.spin(f'Bip01 {side} Finger{i}2', (1, 0, 0), 62)
    p.aim(f'Bip01 {side} Finger0', f'Bip01 {side} Finger01', (.62 if side == 'L' else -.62, -.42, .78))
    p.aim(f'Bip01 {side} Finger01', f'Bip01 {side} Finger02', (.32 if side == 'L' else -.32, -.85, .28))
    p.spin(f'Bip01 {side} Finger02', (1, 0, 0), 42)

def steel_pan_chain(n):
    def pose(t, p):
        left, right, lean, roll, turn = PAN_KEYS[(n + (t > 0)) % 5]
        # Feet where the scan put them and never moving. All the music is above the knees:
        # he leans over the far notes, comes back for the near ones, his shoulders roll
        # toward the hand that is working and his head is down at the areas, not at you.
        p.spin('Bip01 Spine', (1, 0, 0), lean * .35)
        p.spin('Bip01 Spine1', (1, 0, 0), lean * .65); p.spin('Bip01 Spine1', (0, 0, 1), roll)
        p.spin('Bip01 Spine2', (1, 0, 0), 3); p.spin('Bip01 Spine2', (0, 1, 0), turn)
        p.spin('Bip01 Head', (1, 0, 0), 25 - lean * .5); p.spin('Bip01 Head', (0, 1, 0), -turn * 1.6)
        p.spin('Bip01 Head', (0, 0, 1), -roll * .8)
        p.arm('L', tuple(pan_wrist(1, left)), (.75, -1, -.35), (0, -.30, 1))
        p.arm('R', tuple(pan_wrist(-1, right)), (-.75, -1, -.35), (0, -.30, 1))
        pan_fist(p, 'L'); pan_fist(p, 'R')
    return pose

# One body, all five standing ways. Nobody else in the game is this man in any of them.
for _n in range(5): OWN[('Male_Adult_18', _n)] = steel_pan_chain(_n)
