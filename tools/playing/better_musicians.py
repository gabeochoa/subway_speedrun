# better musicians, in tools/people_playing.py's own-way hook.
def leg(p, side, knee, ankle, toe):
    # The chair clip leaves everybody with the same knees together. A musician's legs go round the
    # instrument instead, so point each bone of the leg at where that joint belongs.
    for bone, child, at in (('Thigh', 'Calf', knee), ('Calf', 'Foot', ankle), ('Foot', 'Toe0', toe)):
        p.aim(f'Bip01 {side} {bone}', f'Bip01 {side} {child}', Vector(at) - p.joint(f'Bip01 {side} {bone}'))
def saxophone(t, p):
    # The saxophone player in the hall, holding the horn in rather than up: left hand on the upper
    # pearls, right hand on the lower ones, elbows hanging at his ribs. He leans into the phrase and
    # comes back, and tools/things/sax_player.py puts the horn in these hands while the header moves
    # it by the same sway, so the mouthpiece never leaves his mouth.
    sway = Vector((-.019, -.021, .026)) * t
    p.spin('Bip01 Spine1', (1, 0, 0), 3 + 2.5 * t); p.spin('Bip01 Spine1', (0, 0, 1), 2 + 2.5 * t)
    p.spin('Bip01 Spine2', (1, 0, 0), 3 + 2 * t); p.spin('Bip01 Spine2', (0, 1, 0), -5 + 2 * t)
    p.spin('Bip01 Head', (1, 0, 0), 9 + 2.5 * t); p.spin('Bip01 Head', (0, 1, 0), -8 - 2 * t); p.spin('Bip01 Head', (0, 0, 1), 3 * t)
    leg(p, 'L', (.15, .50, .03), (.18, .10, -.03), (.22, .01, .09))
    leg(p, 'R', (-.17, .50, .10), (-.20, .10, .08), (-.26, .01, .22))
    p.arm('L', tuple(Vector((.030, 1.300, .255)) + sway), (.4, -1, -.3), (-.82, .05, .42))
    p.arm('R', tuple(Vector((-.125, 1.170, .245)) + sway), (-.4, -1, -.3), (.82, .02, .42))
def cello(t, p):
    # The cellist in the gallery, on the front edge of her stool with her knees round the cello, her
    # left hand on its neck and the bow travelling in her right. The cello in
    # tools/things/cello_player.py has its neck at (.086, 1.070, .196) and the strings under the bow
    # at (.051, .605, .420); the header slides the bow along (.986, -.125, -.109) with this hand.
    p.shift('Bip01 Pelvis', (0, 0, .10))
    p.spin('Bip01 Spine', (1, 0, 0), 3); p.spin('Bip01 Spine1', (1, 0, 0), 5 + t); p.spin('Bip01 Spine1', (0, 0, 1), -2 * t)
    p.spin('Bip01 Spine2', (1, 0, 0), 4); p.spin('Bip01 Spine2', (0, 1, 0), 9 - 2 * t)
    p.spin('Bip01 Head', (1, 0, 0), 13 + 2 * t); p.spin('Bip01 Head', (0, 1, 0), 13 - 6 * t)
    leg(p, 'L', (.27, .475, .42), (.29, .09, .35), (.34, .01, .49))
    leg(p, 'R', (-.27, .475, .42), (-.28, .09, .31), (-.33, .01, .45))
    p.arm('L', (.175, 1.005 + .004 * t, .145), (1, -.7, -.3), (-.58, .52, .48))
    p.arm('R', tuple(Vector((-.117, .690, .382)) - Vector((.986, -.125, -.109)) * .095 * t), (-1, -.6, -.2), (.12, -.78, .55))
def guitar(t, p):
    # The blues player on the L platform, leaned over the guitar on his thigh. His left hand comes
    # up behind the neck at (.304, .832, .280), his right wrist works across the soundhole, his head
    # travels a little way along the harmonica to find the notes, and his right foot keeps time.
    p.shift('Bip01 Pelvis', (0, 0, .05))
    p.spin('Bip01 Spine', (1, 0, 0), 4); p.spin('Bip01 Spine1', (1, 0, 0), 6 + 1.2 * t); p.spin('Bip01 Spine1', (0, 0, 1), -1.5 * t)
    p.spin('Bip01 Spine2', (1, 0, 0), 4); p.spin('Bip01 Spine2', (0, 1, 0), 10)
    p.spin('Bip01 Head', (1, 0, 0), 13 - 2 * t); p.spin('Bip01 Head', (0, 1, 0), -6); p.spin('Bip01 Head', (0, 0, 1), 4 * t)
    p.shift('Bip01 Head', (.018 * t, 0, 0))
    leg(p, 'L', (.21, .49, .36), (.23, .09, .29), (.28, .01, .43))
    leg(p, 'R', (-.25, .50, .39), (-.27, .10, .33), (-.31, .015 + .030 * (t + 1) / 2, .47))
    p.arm('L', (.295 + .004 * t, .765, .210), (.2, -1, -.2), (-.12, .78, .55))
    p.arm('R', tuple(Vector((-.050, .770, .322)) + Vector((.385, -.880, .277)) * .042 * t), (-1, -.8, -.4), (.30, -.82, .38))
def bucket_drums(t, p):
    # The drummer in the corridor east, low on a milk crate and bent well over the buckets, sticks
    # in antiphase and his shoulders rolling toward whichever hand is down. The sticks in
    # tools/things/bucket_drummer.py are built in these hands, and the header moves each one by the
    # same amount its wrist moves here, so a stick lands on a bucket and comes back up again.
    p.shift('Bip01 Pelvis', (0, -.10, .05))
    p.spin('Bip01 Spine', (1, 0, 0), 6 + 1.5 * t); p.spin('Bip01 Spine1', (1, 0, 0), 8 + 2 * t); p.spin('Bip01 Spine1', (0, 0, 1), 5 * t)
    p.spin('Bip01 Spine2', (1, 0, 0), 5); p.spin('Bip01 Spine2', (0, 1, 0), 6 * t)
    p.spin('Bip01 Head', (1, 0, 0), 16 - 3 * t); p.spin('Bip01 Head', (0, 1, 0), 10 * t)
    leg(p, 'L', (.29, .47, .34), (.33, .09, .46), (.39, .01, .60))
    leg(p, 'R', (-.29, .47, .34), (-.31, .10, .42), (-.36, .02 + .025 * (1 - t) / 2, .56))
    p.arm('L', tuple(Vector((.170, .665, .290)) + Vector((.030, -.065, .020)) * t), (.55, -1, -.35), (.05, -.95, .40))
    p.arm('R', tuple(Vector((-.160, .665, .315)) + Vector((-.030, .065, -.025)) * t), (-.55, -1, -.35), (-.05, -.95, .40))
# The four musicians who are always the same body. Nobody else in the game uses any of these bodies
# in these ways, though the line of people trying their hands shows the cellist too.
OWN.update({('Male_Adult_02', 4): saxophone, ('Female_Adult_04', 5): cello, ('Male_Adult_05', 7): guitar, ('Male_Adult_06', 6): bucket_drums})
