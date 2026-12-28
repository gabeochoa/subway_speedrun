# lip sync singer, in tools/people_playing.py's own-way hook.
import bpy
# She dances. Her five standing ways are one chain of five poses, the end of each the start of the
# next, and the idea in src/more/lip_sync_singer.h walks that chain in time with the song: gather
# with the phone hand on her chest, step out wide to her right, cross the other foot in front and
# sit into her hip, step the first foot behind her, then unwind from there with her head back.
# Only one foot moves in any one way and the other stays exactly where it was, so the foot she is
# standing on never skates. The microphone is put at her mouth after her head is posed, in every
# pose, and the phone never leaves her other hand. Nobody else has her standing ways.
# A pose is her hips, how her pelvis and her chest are turned and tilted, her head, the wrist with
# the phone in it, and an ankle and a toe for each foot, left foot first.
SINGING = [
    ((.030, -.010, .005), (18, -7), (-8, 8, 6), (12, 8, -8), (-.030, 1.220, .220), (-.35, -1, -.2), (.15, 1, .05),
     ((.17, .1, -.05), (.2, .01, .1)), ((-.18, .11, .09), (-.21, .01, .24))),
    ((-.080, -.006, -.010), (-16, 8), (4, 1, -8), (-7, -10, 7), (-.620, .970, .020), (-.2, -1, -.6), (-1, -.25, .1),
     ((.17, .1, -.05), (.2, .01, .1)), ((-.36, .1, -.07), (-.42, .01, .05))),
    ((-.100, -.012, .020), (22, -9), (-10, 10, 9), (3, 16, -11), (-.680, 1.190, -.060), (-.2, -1, -.5), (-1, .05, .05),
     ((-.03, .13, .23), (-.06, .01, .36)), ((-.36, .1, -.07), (-.42, .01, .05))),
    ((-.010, -.010, .005), (-24, 7), (12, 5, -10), (-3, -18, 11), (-.300, 1.250, .400), (-.6, -1, -.2), (-.2, .7, .7),
     ((-.03, .13, .23), (-.06, .01, .36)), ((.08, .15, -.29), (.11, .01, -.21))),
    ((.040, .000, .000), (10, -6), (2, -8, 11), (-17, 12, -15), (-.600, 1.440, -.080), (-.2, -.7, -.7), (-1, .35, 0),
     ((.15, .1, .19), (.18, .01, .33)), ((.08, .15, -.29), (.11, .01, -.21))),
]
def leg(p, side, ankle, toe):
    # The same two bones and a bend as an arm, with the knee out over the foot, and then the foot
    # itself aimed at its toe, which is what puts a heel up or a sneaker flat on the tiles.
    thigh, calf, foot = (f'Bip01 {side} {x}' for x in ('Thigh', 'Calf', 'Foot'))
    # Her own jeans are under a long dress, and a scanned leg at full thickness finds every fold
    # in it when a knee crosses. Take the scanned legs away under the dress: the steps are in her hips and
    # in the sneakers the idea puts where her feet are, and no jeans can show through the cloth.
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    arm.pose.bones[thigh].scale = (.04, .04, .04)
    bpy.context.view_layer.update()
    s, e, w = p.joint(thigh), p.joint(calf), p.joint(foot); a, b = (e - s).length, (w - e).length; goal = Vector(ankle)
    d = min(max((goal - s).length, abs(a - b) + .02), a + b - .015); goal = s + (goal - s).normalized() * d
    along = (a * a - b * b + d * d) / (2 * d); out = (max(a * a - along * along, 0)) ** .5; axis = (goal - s).normalized()
    bend = Vector((.35 if side == 'L' else -.35, .05, 1)); bend = bend - axis * bend.dot(axis)
    knee = s + axis * along + bend.normalized() * out
    p.aim(thigh, calf, knee - s); p.aim(calf, foot, goal - p.joint(calf)); p.aim(foot, f'Bip01 {side} Toe0', Vector(toe) - goal)
def singer_pose(n):
    def pose(t, p):
        hips, (turn, tilt), (twist, lean, side), head, phone, pole, fingers, left, right = SINGING[(n + (t > 0)) % 5]
        p.shift('Bip01 Pelvis', hips)
        p.spin('Bip01 Pelvis', (0, 1, 0), turn); p.spin('Bip01 Pelvis', (0, 0, 1), tilt)
        p.spin('Bip01 Spine1', (0, 1, 0), twist); p.spin('Bip01 Spine1', (0, 0, 1), side)
        p.spin('Bip01 Spine1', (1, 0, 0), lean / 2); p.spin('Bip01 Spine2', (1, 0, 0), lean / 2)
        for axis, degrees in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), head): p.spin('Bip01 Head', axis, degrees)
        leg(p, 'L', *left); leg(p, 'R', *right)
        mouth = p.joint('Bip01 MUpperLip')
        p.arm('L', mouth + Vector((.135, -.155, .115)), (.22, -1, -.3), (-.40, .80, .20))
        p.arm('R', phone, pole, fingers)
    return pose
def filming(up, both=True):
    # Somebody who has stopped to film her. The phone is up in front of their face and aimed at her,
    # elbows tucked in, and they hardly move at all, which is what people filming really look like.
    def pose(t, p):
        p.spin('Bip01 Spine1', (0, 0, 1), 1.1 * t); p.spin('Bip01 Head', (1, 0, 0), 3 + t); p.spin('Bip01 Head', (0, 0, 1), 2 * t)
        sway = .008 * t
        if both:
            p.arm('L', (.045 + sway, up + .006 * t, .385), (1, -1, -.25), (-.25, .9, .15))
            p.arm('R', (-.115 + sway, up - .012 + .006 * t, .390), (-1, -1, -.25), (.25, .9, .15))
        else:
            p.arm('R', (-.12 + sway, up + .008 * t, .395), (-1, -1, -.3), (.1, .95, .1))
            p.arm('L', (.235, .80, .07), (1, -.4, -.4), (0, -1, .15))
    return pose
for _n in range(5): OWN[('Female_Adult_13', _n)] = singer_pose(_n)
OWN.update({('Male_Adult_03', 1): filming(1.42),
       ('Female_Adult_05', 1): filming(1.30, both=False),
       ('Male_Adult_05', 1): filming(1.34)})
