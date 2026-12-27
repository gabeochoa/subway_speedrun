# The preacher with the bullhorn at Times Sq, in tools/people_playing.py's own-way hook.
# His five standing ways are one chain of five poses, the end of each the start of the next,
# and the idea in src/more/preacher_box.h walks it out into the hall and back again: pointing
# at the people coming, palm out, hand to his own chest, arm thrown wide, and the hand up
# over his head. The legs alternate front and back the way a slow walk does, the standing
# foot flat and the other on its toe, so the idea can keep the standing foot on its tile and
# let the steps travel. The bullhorn is put at his mouth after his head is posed, in every
# pose, and it never comes down. This body is nobody else's in any way.
# A pose is his hips, how his pelvis and his chest are turned and tilted, his head, the free
# wrist, and an ankle and a toe for each foot, left foot first.
PREACHING = [
    ((.030, -.030, .000), (-8, -1), (6, 6, -1), (-2, -4, 2), (.160, 1.485, .535), (1, -1, -.2), (-.05, .08, 1),
     ((.150, .105, .170), (.185, .015, .305)), ((-.170, .138, -.145), (-.195, .040, -.060))),
    ((-.025, -.038, .010), (7, 1), (-5, 5, 1), (0, 5, -3), (.405, 1.545, .300), (1, -1, -.4), (.10, 1, .25),
     ((.180, .135, -.155), (.205, .040, -.070)), ((-.140, .105, .160), (-.170, .015, .295))),
    ((.020, -.026, .005), (-6, -1), (5, 8, -1), (3, -3, 4), (.060, 1.305, .198), (1, -1, .25), (-.35, .85, -.10),
     ((.130, .105, .150), (.160, .015, .290)), ((-.200, .132, -.165), (-.225, .040, -.080))),
    ((-.030, -.034, .000), (8, 1), (-7, 4, 2), (-3, 6, -4), (.695, 1.345, .085), (.2, -1, -.6), (1, .20, .05),
     ((.200, .132, -.135), (.225, .040, -.050)), ((-.150, .105, .180), (-.185, .015, .315))),
    ((.025, -.020, .010), (-7, -1), (6, 2, -2), (-6, -5, 3), (.465, 1.735, .180), (1, -.3, -.7), (.20, 1, .10),
     ((.140, .105, .160), (.170, .015, .300)), ((-.230, .120, -.075), (-.255, .035, -.005))),
]
def leg(p, side, ankle, toe):
    # The same two bones and a bend as an arm, with the knee out over the foot, and then the foot
    # itself aimed at its toe, which is what puts a heel up or a sneaker flat on the tiles.
    thigh, calf, foot = (f'Bip01 {side} {x}' for x in ('Thigh', 'Calf', 'Foot'))
    s, e, w = p.joint(thigh), p.joint(calf), p.joint(foot); a, b = (e - s).length, (w - e).length; goal = Vector(ankle)
    d = min(max((goal - s).length, abs(a - b) + .02), a + b - .015); goal = s + (goal - s).normalized() * d
    along = (a * a - b * b + d * d) / (2 * d); out = (max(a * a - along * along, 0)) ** .5; axis = (goal - s).normalized()
    bend = Vector((.45 if side == 'L' else -.45, .05, 1)); bend = bend - axis * bend.dot(axis)
    knee = s + axis * along + bend.normalized() * out
    p.aim(thigh, calf, knee - s); p.aim(calf, foot, goal - p.joint(calf)); p.aim(foot, f'Bip01 {side} Toe0', Vector(toe) - goal)
def preacher_pose(n):
    def pose(t, p):
        hips, (turn, tilt), (twist, lean, side), head, hand, pole, fingers, left, right = PREACHING[(n + (t > 0)) % 5]
        p.shift('Bip01 Pelvis', hips)
        p.spin('Bip01 Pelvis', (0, 1, 0), turn); p.spin('Bip01 Pelvis', (0, 0, 1), tilt)
        p.spin('Bip01 Spine1', (0, 1, 0), twist); p.spin('Bip01 Spine1', (0, 0, 1), side)
        p.spin('Bip01 Spine1', (1, 0, 0), lean / 2); p.spin('Bip01 Spine2', (1, 0, 0), lean / 2)
        for axis, degrees in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), head): p.spin('Bip01 Head', axis, degrees)
        leg(p, 'L', *left); leg(p, 'R', *right)
        mouth = p.joint('Bip01 MUpperLip')
        p.arm('R', mouth + Vector((-.045, -.145, .155)), (-1, -1, -.3), (.15, 1, .10))
        p.arm('L', hand, pole, fingers)
    return pose
for _n in range(5): OWN[('Delivery_Male_01', _n)] = preacher_pose(_n)
