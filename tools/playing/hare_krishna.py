# The kirtan group on the mezzanine over the 4 5 6 (tools/things/hare_krishna.py builds what they wear and
# play, measured off these posed bodies). They are a tight knot two deep round the harmonium, the way the
# group really sits, not a row: the flankers are turned in toward the leader in hare_krishna.h, one man
# behind has both arms up with shakers, and two people are on the low stools the group brings. The chair
# they were filmed in does not survive this: the pelvis drops to the mat, the thighs go out to the knees
# and the shins come back crossed in front of them. Wrist places match the instruments, so change one
# and you change the other.
import bpy
def cross_legged(p, wide=1.0, front=1, lean=7.0):
    # one of these bodies dances somewhere else with her scanned legs taken away under a dress;
    # crossed on a mat, she needs them back for this frame
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    for side in 'LR':
        bone = arm.pose.bones[f'Bip01 {side} Thigh']
        if bone.scale.x < .2: bone.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    p.shift('Bip01 Pelvis', (0, -.45, -.02))
    p.spin('Bip01 Spine1', (1, 0, 0), lean); p.spin('Bip01 Spine2', (1, 0, 0), 3)
    # knees out and a little up, one shin lying in front of the other, feet tucked at the far knee
    p.aim('Bip01 L Thigh', 'Bip01 L Calf', (wide, .03, .62)); p.aim('Bip01 L Calf', 'Bip01 L Foot', (-1, -.14, -.02 * front))
    p.aim('Bip01 L Foot', 'Bip01 L Toe0', (-1, -.06, -.28))
    p.aim('Bip01 R Thigh', 'Bip01 R Calf', (-wide, .07, .56)); p.aim('Bip01 R Calf', 'Bip01 R Foot', (1, -.18, -.04 * front))
    p.aim('Bip01 R Foot', 'Bip01 R Toe0', (1, -.06, -.22))
def gathered(p):
    # legs gathered narrower, under a sari or a long skirt
    for s in 'LR':
        q = 1 if s == 'L' else -1
        p.aim(f'Bip01 {s} Thigh', f'Bip01 {s} Calf', (q * .62, -.10, .58)); p.aim(f'Bip01 {s} Calf', f'Bip01 {s} Foot', (-q, -.22, -.38)); p.aim(f'Bip01 {s} Foot', f'Bip01 {s} Toe0', (-q, -.1, -.6))
def sing(p, jaw, pitch=0, yaw=0, roll=0):
    p.spin('Bip01 Spine1', (0, 0, 1), roll); p.spin('Bip01 Spine2', (0, 1, 0), yaw * .38)
    p.spin('Bip01 Spine2', (0, 0, 1), roll * .45); p.spin('Bip01 Head', (1, 0, 0), pitch)
    p.spin('Bip01 Head', (0, 1, 0), yaw); p.spin('Bip01 Head', (0, 0, 1), roll * .7)
    p.spin('Bip01 MJaw', (1, 0, 0), jaw)
# The leader, the drummer and the man in orange get a chain of four poses, their four sitting ways
# end to start, because two frames cannot pump bellows while a mouth works on the words, leave a
# drum head before a stroke, or clap overhead and sway both ways. Everybody else is one big
# movement and back: kartals, a clap, a shaker, or a hand that comes up now and then.
LEADER = [  # right hand on the keys, bellows, lean, roll, head pitch and turn, jaw
    ((-.19, .315, .290), .462, 5, -7, -16, -24, 27),   # chin up on the long syllable, looking one way
    ((-.06, .365, .265), .520, 15, 0, 11, -4, 9),      # forward over the keys as the bellows go
    ((.10, .315, .300), .578, 6, 7, -15, 27, 29),      # chin up again, round to the others
    ((-.03, .370, .260), .520, 16, 0, 12, 6, 11)]
def harmonium_chain(n):
    def pose(t, p):
        keys, bellows, lean, roll, pitch, yaw, jaw = LEADER[(n + (t > 0)) % 4]
        cross_legged(p, .88, 1, lean); sing(p, jaw, pitch, yaw, roll)
        p.arm('R', keys, (-1, -1, -.3), (0, -.35, 1))
        p.arm('L', (.335, .290, bellows), (1, -1, -.15), (-.4, -.2, .7))
    return pose
DRUM = [  # left wrist, right wrist, lean, roll, head pitch and turn, jaw. The heads are at x .318
          # and -.318, .27 up: a stroke is a wrist just outside one, and before the next stroke
          # that hand is 15 to 20 cm clear of it, with the shoulder and the head going along
    ((.365, .320, .255), (-.415, .585, .270), 13, -9, 16, -18, 24),
    ((.400, .490, .220), (-.430, .620, .260), 7, -2, -4, 0, 10),
    ((.420, .590, .205), (-.365, .325, .310), 13, 9, 17, 18, 26),
    ((.435, .625, .200), (-.400, .490, .270), 7, 2, -5, 0, 11)]
def mridanga_chain(n):
    def pose(t, p):
        left, right, lean, roll, pitch, yaw, jaw = DRUM[(n + (t > 0)) % 4]
        cross_legged(p, .98, -1, lean); sing(p, jaw, pitch, yaw, roll)
        p.arm('L', left, (1, -1, -.2), (-.15, .85, .35))
        p.arm('R', right, (-1, -1, -.2), (.15, .85, .35))
    return pose
def kartals_side(t, p):
    # At the west end, side on to the leader, kartals up at his chest: well apart, then shut
    cross_legged(p, .94, 1, 8); sing(p, 13 + 10 * t, 9 * t, -18 + 14 * t, 8 * t)
    for s, x in (('L', 1), ('R', -1)): p.arm(s, (x * (.110 - .060 * t), .630 + .025 * t, .335), (x, -1, -.3), (-x * .4, .75, .45))
def sari_clap(t, p):
    # The woman in red claps at chest height and looks in at the leader, rather than sitting still
    cross_legged(p, .62, -1, 8); gathered(p); sing(p, 14 + 11 * t, -2 + 8 * t, 22 - 16 * t, -8 * t)
    for s, x in (('L', 1), ('R', -1)): p.arm(s, (x * (.088 - .063 * t), .670 + .025 * t, .340), (x, -1, -.3), (0, 1, .2))
ORANGE = [  # hands apart, sway, height, roll, head turn, jaw: clap, open one way, clap, open the other
    (.045, 0, 1.120, 0, 0, 28), (.275, .075, 1.020, -10, -27, 9),
    (.045, 0, 1.130, 0, 5, 29), (.275, -.075, 1.020, 10, 27, 11)]
def arms_up_chain(n):
    def pose(t, p):
        apart, sway, high, roll, yaw, jaw = ORANGE[(n + (t > 0)) % 4]
        cross_legged(p, .92, 1, 5 if apart < .1 else 9); sing(p, jaw, -13 if apart < .1 else 3, yaw, roll)
        for s, x in (('L', 1), ('R', -1)): p.arm(s, (x * apart + sway, high, .165), (x, .2, -.4), (0, 1, .3))
    return pose
def shawl_singer(t, p):
    # One hand in her lap round a bead bag; the other comes up over her shoulder every few beats,
    # and she rocks and looks across at the drum as it does
    cross_legged(p, .62, 1, 7); gathered(p); sing(p, 13 + 11 * t, -7 * t, -14 + 20 * t, 9 * t)
    p.arm('L', (.090 + .020 * t, .360 + .020 * t, .250), (1, -1, -.3), (-.4, -.3, .8))
    p.arm('R', (-.195 - .105 * t, .590 + .230 * t, .240 - .020 * t), (-1, -.4, -.3), (0, 1, .25))

def on_stool(p, lean=8.0):
    p.shift('Bip01 Pelvis', (0, -.115, -.02)); p.spin('Bip01 Spine1', (1, 0, 0), lean)
    p.aim('Bip01 L Thigh', 'Bip01 L Calf', (.34, .12, 1)); p.aim('Bip01 L Calf', 'Bip01 L Foot', (.04, -1, -.06)); p.aim('Bip01 L Foot', 'Bip01 L Toe0', (.08, -.18, 1))
    p.aim('Bip01 R Thigh', 'Bip01 R Calf', (-.30, .12, 1)); p.aim('Bip01 R Calf', 'Bip01 R Foot', (-.04, -1, -.10)); p.aim('Bip01 R Foot', 'Bip01 R Toe0', (-.08, -.18, 1))
def stool_shaker(t, p):
    # An ordinary New Yorker the group has handed an egg shaker, on a step stool in the second row.
    # The shaker comes down hard and his whole top half goes with it, a little late
    on_stool(p, 8); sing(p, 12 + 8 * t, 2 + 9 * t, 18 - 14 * t, 8 * t)
    p.arm('L', (.200, .500 + .035 * t, .330), (1, -1, -.3), (0, -.4, 1))
    p.arm('R', (-.235 + .035 * t, .820 + .140 * t, .310 + .030 * t), (-1, -1, -.3), (0, .6, .5))

def stool_singer(t, p):
    # The older man at the end of the back row. He rocks on the stool and now and then a hand comes
    # up off his knee to shoulder height
    on_stool(p, 9); sing(p, 13 + 10 * t, -4 * t, -16 + 18 * t, 8 * t)
    p.arm('L', (.200, .490 + .025 * t, .330), (1, -1, -.3), (0, -.4, 1))
    p.arm('R', (-.255 - .065 * t, .700 + .220 * t, .300 - .020 * t), (-1, -.5, -.3), (0, 1, .25))

def book_standing(t, p):
    # By the book table, two books against his chest and one held out to whoever is passing
    p.spin('Bip01 Spine1', (0, 1, 0), -7 - 5 * t); sing(p, 8 + 5 * t, 3, -16 - 10 * t, 2.5 * t)
    p.arm('L', (.075, 1.13, .235), (1, -1, -.3), (-.7, .2, .5))
    p.arm('R', (-.190 + .030 * t, 1.07 + .035 * t, .310 + .055 * t), (-1, -1, -.25), (0, .2, 1))
def stopped_to_clap(t, p):
    # A passerby who stopped on his way past, clapping overhead and swaying with it
    sing(p, 14 + 11 * t, -10 + 6 * t, 14 * t, 9 * t)
    for s, x in (('L', 1), ('R', -1)): p.arm(s, (x * (.180 - .140 * t), 1.820 + .040 * t, .250), (x, .2, -.3), (0, 1, .25))
for _n in range(4): OWN[('Male_Adult_03', 5 + _n)] = harmonium_chain(_n)
for _n in range(4): OWN[('Male_Adult_09', 5 + _n)] = mridanga_chain(_n)
OWN[('Male_Adult_17', 7)] = kartals_side
OWN[('Female_Adult_13', 7)] = sari_clap
for _n in range(4): OWN[('Male_Adult_02', 5 + _n)] = arms_up_chain(_n)
OWN[('Female_Adult_09', 5)] = shawl_singer
OWN[('Male_Adult_20', 5)] = stool_shaker
OWN[('Business_Male_07', 5)] = stool_singer
OWN[('Male_Adult_11', 2)] = book_standing
OWN[('Male_Adult_08', 0)] = stopped_to_clap
