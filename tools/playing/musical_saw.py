# The woman with the musical saw at the north end of the gallery, in tools/people_playing.py's
# own-way hook. Four sitting ways end to start, one bow stroke a way, because two frames cannot
# bend a blade up a line, bring it down again and keep the bow travelling the other way. A key is
# how far the blade is bent and how far along the bow the blade is: low notes stand the tip up
# over her head with the sweet spot low on the blade, high notes pull the tip down and back and
# walk the bow up it. tools/things/musical_saw.py builds the blade and the bow on these same
# numbers, and src/more/musical_saw.h has the song that goes between them, so change one and you
# change all three.
SAW_KEYS = [(.15, .12), (.72, .92), (.28, .08), (.86, .96)]   # bend, bow. The last way comes home to the first

def saw_tip(bend):
    return Vector((.35 + .07 * bend, 1.46 - .16 * bend, .30 - .10 * bend))

def saw_contact(bend):
    # The sweet spot on the smooth edge, where the bow hair is. It is the blade's own curve in
    # tools/things/musical_saw.py worked out at the place that is flat enough to sing.
    s = .36 + .24 * bend
    at = Vector((0, .56, .37)).lerp(saw_tip(bend), s)
    return at + Vector((.012 * math.sin(math.pi * s) + .050, -.025, (.032 + .038 * bend) * math.sin(2 * math.pi * s) + .010))

def saw_wrist(bend, bow):
    # The frog in her right hand. The bow lies nearly across her, a little up and out to its tip,
    # so a stroke is her hand travelling away from the blade and back to it.
    return saw_contact(bend) - Vector((.989, .071, .131)) * (.10 + .38 * bow) + Vector((0, -.015, 0))

def saw_leg(p, side, knee, ankle, toe):
    for bone, child, at in (('Thigh', 'Calf', knee), ('Calf', 'Foot', ankle), ('Foot', 'Toe0', toe)):
        p.aim(f'Bip01 {side} {bone}', f'Bip01 {side} {child}', Vector(at) - p.joint(f'Bip01 {side} {bone}'))

def saw_fist(p, side):
    # A closed fist, not a flat hand near the thing it is holding. Her fingers come forward over
    # the handle or the frog, down the far side of it and back underneath, thumb across them.
    # The wrist is put behind and a little above what she holds, so it ends up inside the fist.
    for i in range(1, 5):
        p.aim(f'Bip01 {side} Finger{i}', f'Bip01 {side} Finger{i}1', (.04 * (i - 2), -1, .28))
        p.aim(f'Bip01 {side} Finger{i}1', f'Bip01 {side} Finger{i}2', (0, -.35, -1))
        p.spin(f'Bip01 {side} Finger{i}2', (1, 0, 0), 65)
    p.aim(f'Bip01 {side} Finger0', f'Bip01 {side} Finger01', (.65 if side == 'L' else -.65, -.45, .75))
    p.aim(f'Bip01 {side} Finger01', f'Bip01 {side} Finger02', (.35 if side == 'L' else -.35, -.85, .25))
    p.spin(f'Bip01 {side} Finger02', (1, 0, 0), 45)

def musical_saw_chain(n):
    def pose(t, p):
        bend, bow = SAW_KEYS[(n + (t > 0)) % 4]
        # On the front of a folding chair with her knees round the handle, leaned a little way
        # into the blade. She goes with a high note rather than sitting still under it, her head
        # follows the sweet spot up the blade, and her shoulders turn after the bow.
        p.shift('Bip01 Pelvis', (0, 0, .05))
        p.spin('Bip01 Spine', (1, 0, 0), 3 + 2 * bend)
        p.spin('Bip01 Spine1', (1, 0, 0), 5 + 4 * bend); p.spin('Bip01 Spine1', (0, 0, 1), -3 - 5 * bend + 3 * bow)
        p.spin('Bip01 Spine2', (1, 0, 0), 3); p.spin('Bip01 Spine2', (0, 1, 0), 10 - 13 * bow + 5 * bend)
        p.spin('Bip01 Head', (1, 0, 0), 24 - 7 * bend); p.spin('Bip01 Head', (0, 1, 0), 26 - 8 * bow)
        p.spin('Bip01 Head', (0, 0, 1), -10 - 7 * bend + 4 * bow)   # down at where the bow touches, tilted to the blade
        saw_leg(p, 'L', (.185, .480, .405), (.235, .090, .335), (.275, .010, .475))
        saw_leg(p, 'R', (-.185, .480, .405), (-.225, .090, .305), (-.265, .010, .445))
        # Her left hand round the little wooden handle at the tip, fingers over it, and her right
        # hand under the frog with the bow out across the blade. The elbows hang: a saw is played
        # with the whole arm, not shrugged at.
        p.arm('L', tuple(saw_tip(bend) + Vector((0, .032, -.078))), (.7, -1, -.35), (0, -.08, 1))
        p.arm('R', tuple(saw_wrist(bend, bow) + Vector((0, .030, -.078))), (-1, -.85, -.30), (0, -.08, 1))
        saw_fist(p, 'L'); saw_fist(p, 'R')
    return pose

# One body, all four sitting ways. Nobody else in the game is this woman in any of them.
for _n in range(4): OWN[('Female_Adult_07', 5 + _n)] = musical_saw_chain(_n)
