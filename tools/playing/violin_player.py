# The violinist in the hall over the 4 5 6, in tools/people_playing.py's own-way hook. Four
# standing ways end to start, one bow stroke a way: down, up, down, up, two seconds each, round twice in
# src/more/violin_player.h, which is also where the notes are. tools/things/violin_player.py
# builds the violin and the bow on these same numbers, so change one and you change all three.
#
# The violin in her own metres, x to her left, y up, z in front: the bottom of the body on her
# left shoulder, the neck out to her left and a little in front, the scroll a hand below her
# chin. Across, along and out of the top plate are worked out from that, the way the builder
# works them out. The bow lies across the strings a little above the bridge, frog in her right
# hand in front of her and tip up behind the violin, tipped toward the floor at the frog the
# way a bow on the middle strings is.
VL_O = Vector((.010, 1.418, .048))
VL_V = Vector((.86, -.05, .46)).normalized()                       # along, to the scroll
VL_W = (Vector((-.12, 1, .15)) - VL_V * VL_V.dot(Vector((-.12, 1, .15)))).normalized()   # out of the top
VL_U = VL_V.cross(VL_W)                                            # across, toward the bow hand
VL_B = (VL_U - VL_W * .28).normalized()                            # the bow, frog first
def vl_at(across, along, out=0.): return VL_O + VL_U * across + VL_V * along + VL_W * out
VL_CONTACT = vl_at(0, .188, .053)   # the hair on the strings, 28 mm above the bridge
# A key is how far the frog is from the strings, where her left hand is on the neck, and how far
# she has gone with the phrase. She uses the middle of the bow, the way somebody playing a slow
# line in a hall does, and her left hand stays in first position all through it: it is her
# fingers that move, not her elbow. The last way comes home to the first.
VL_KEYS = [(.08, .448, Vector((0, 0, 0))),
           (.34, .436, Vector((-.018, -.006, .014))),
           (.09, .445, Vector((.008, .004, -.004))),
           (.33, .452, Vector((-.014, -.004, .010)))]

def vl_leg(p, side, knee, ankle, toe):
    for bone, child, at in (('Thigh', 'Calf', knee), ('Calf', 'Foot', ankle), ('Foot', 'Toe0', toe)):
        p.aim(f'Bip01 {side} {bone}', f'Bip01 {side} {child}', Vector(at) - p.joint(f'Bip01 {side} {bone}'))

def vl_fingers(p, side, first, second, thumb):
    for i in range(1, 5):
        p.aim(f'Bip01 {side} Finger{i}', f'Bip01 {side} Finger{i}1', first)
        p.aim(f'Bip01 {side} Finger{i}1', f'Bip01 {side} Finger{i}2', second)
        p.spin(f'Bip01 {side} Finger{i}2', (1, 0, 0), 55)
    p.aim(f'Bip01 {side} Finger0', f'Bip01 {side} Finger01', thumb)
    p.aim(f'Bip01 {side} Finger01', f'Bip01 {side} Finger02', second)

def violin_chain(n):
    def pose(t, p):
        bow, neck, sway = VL_KEYS[(n + (t > 0)) % 4]
        lean = -sway.x * 55            # how far into the phrase she is, in degrees of her back
        p.shift('Bip01 Pelvis', tuple(sway * .7))
        p.spin('Bip01 Spine', (1, 0, 0), 2 + lean * .4)
        p.spin('Bip01 Spine1', (1, 0, 0), 3 + lean * .5); p.spin('Bip01 Spine1', (0, 0, 1), -2 - lean)
        p.spin('Bip01 Spine2', (0, 1, 0), 19); p.spin('Bip01 Spine2', (1, 0, 0), 2)
        # Her chin is on the chin rest and she is looking along the fingerboard, not at the hall.
        # The turn of her shoulders is what brings her right arm round to the bow at all.
        p.spin('Bip01 Neck', (1, 0, 0), 7); p.spin('Bip01 Neck', (0, 0, 1), -7)
        p.spin('Bip01 Head', (1, 0, 0), 21 + lean * .6)
        p.spin('Bip01 Head', (0, 1, 0), 16 - lean)
        p.spin('Bip01 Head', (0, 0, 1), -17)
        vl_leg(p, 'L', (.155, .48, .055), (.185, .09, .015), (.245, .01, .125))
        vl_leg(p, 'R', (-.145, .48, -.020), (-.175, .09, -.085), (-.195, .01, .025))
        # Her left wrist under the neck with her fingers over the fingerboard, and her right hand
        # over the frog with the stick under her fingers. Both hands go with the sway, because
        # the header moves the violin and the bow by the same amount.
        p.arm('L', tuple(vl_at(-.038, neck, -.078) + sway), (.55, -1, -.25), tuple(VL_W))
        p.arm('R', tuple(VL_CONTACT + VL_B * (bow + .065) + VL_W * .040 + sway), (-1.25, -1, -.15), tuple(-VL_B - VL_W * .25))
        vl_fingers(p, 'L', tuple(VL_U + VL_W * .18), tuple(VL_U * .30 - VL_W), tuple(VL_V * .6 + VL_W * .5))
        vl_fingers(p, 'R', tuple(-VL_W - VL_B * .2), tuple(VL_B * .8 - VL_W * .25), tuple(VL_W * .4 - VL_V * .8))
    return pose

# One body, four standing ways. Nobody else in the game is this woman in any of them.
for _n in range(4): OWN[('Female_Adult_11', _n)] = violin_chain(_n)
