from mathutils import Vector
# Five a cappella singers in the main hall at Times Sq (src/more/harmony_singers.h puts them in
# their line and moves them on the song). They are scanned people in their own street clothes, so
# nothing is built over them. Nobody else has any standing way of these five bodies.
#
# A way is two frames, but a body has five standing ways, so each singer gets six places to be
# and the ways join them up: quiet to sway, quiet to the low gather at the end of a build, and
# that same gather up into the drop, into the last chorus, or into a step. Every loud part of
# the song starts from the gather, which is why the drop can land without anybody jumping to a
# new pose, and a build run backwards is how they settle when the drums stop. Feet stay on their
# tiles except for a toe that taps out and comes back. Faces are blurred in the game, so the
# singing is in the jaw, the chin, the chest and the hands.
def harmony_leg(p, side, ankle, toes):
    # Ankle and toes are absolute, the way arm() takes a wrist, so dropped knees bend instead of
    # lifting the feet off the tiles.
    hip, calf, foot = (p.joint(f'Bip01 {side} {b}') for b in ('Thigh', 'Calf', 'Foot'))
    a, b = (calf - hip).length, (foot - calf).length; goal = Vector(ankle)
    d = min(max((goal - hip).length, abs(a - b) + .02), a + b - .015); goal = hip + (goal - hip).normalized() * d
    along = (a * a - b * b + d * d) / (2 * d); out = (max(a * a - along * along, 0)) ** .5; axis = (goal - hip).normalized()
    bend = Vector((.20 if side == 'L' else -.20, -.05, 1)); bend = bend - axis * bend.dot(axis)
    knee = hip + axis * along + bend.normalized() * out
    p.aim(f'Bip01 {side} Thigh', f'Bip01 {side} Calf', knee - hip)
    p.aim(f'Bip01 {side} Calf', f'Bip01 {side} Foot', goal - p.joint(f'Bip01 {side} Calf'))
    p.aim(f'Bip01 {side} Foot', f'Bip01 {side} Toe0', Vector(toes))
def harmony_singer(base, keys):
    def pose(name, p):
        v = {**base, **keys[name]}
        p.shift('Bip01 Pelvis', (v.get('x', 0), v['y'], v.get('z', 0))); p.spin('Bip01 Pelvis', (0, 1, 0), v['turn'])
        p.spin('Bip01 Spine1', (0, 0, 1), v.get('roll', 0)); p.spin('Bip01 Spine1', (0, 1, 0), v.get('twist', 0))
        p.spin('Bip01 Spine1', (1, 0, 0), v['lean'] * .4); p.spin('Bip01 Spine2', (1, 0, 0), v['lean'] * .6)
        p.spin('Bip01 Head', (1, 0, 0), v['head'][0]); p.spin('Bip01 Head', (0, 1, 0), v['head'][1]); p.spin('Bip01 Head', (0, 0, 1), v['head'][2])
        p.spin('Bip01 MJaw', (1, 0, 0), v['jaw'])
        for side, ankle, toes in zip('LR', v['feet'], v['toes']): harmony_leg(p, side, ankle, toes)
        wrist = v['r']
        if wrist == 'mouth':
            # From the head itself after it has been turned and dropped, so the cupped hand stays
            # on the mouth however hard the chest is pumping under it.
            head = p.joint('Bip01 Head'); wrist = (head.x - .075, head.y - .105, head.z + .165)
        p.arm('L', v['l'], v.get('lp', (1, -1, -.3)), v['lf'])
        p.arm('R', wrist, v.get('rp', (-1, -1, -.3)), v['rf'])
    ways = (('quiet', 'sway'), ('quiet', 'gather'), ('gather', 'drop'), ('gather', 'last'), ('gather', 'step'))
    return [lambda t, p, pair=pair: pose(pair[t > 0], p) for pair in ways]
# The beatboxer, at the west end in the black jacket, open over a shirt. One hand cupped tight to his mouth whenever
# the drums are in, chin down, and his chest and head do the kick while the free hand marks it.
# When the drums stop the hand comes down and he listens along the line like everybody else.
HARMONY_BOX = harmony_singer(
    dict(turn=7, feet=((.20, .105, -.03), (-.19, .105, .11)), toes=((.30, -.60, .74), (-.34, -.58, .72)),
         lf=(.15, -.85, .40), rf=(.25, 1, -.35), rp=(-1, -1, -.15)),
    dict(quiet=dict(y=-.030, lean=6, twist=7, head=(6, 17, -4), jaw=4, l=(.25, .96, .14), r=(-.13, 1.13, .26), rf=(.2, .7, .4)),
         sway=dict(y=-.016, x=.025, lean=4, twist=10, roll=3, head=(2, 21, -6), jaw=5, l=(.27, 1.02, .18), r=(-.10, 1.19, .25), rf=(.2, .7, .4)),
         gather=dict(y=-.112, lean=17, twist=6, head=(15, 10, -3), jaw=5, l=(.20, .91, .30), r='mouth'),
         drop=dict(y=-.045, x=.030, lean=10, twist=9, roll=3, head=(7, 14, -5), jaw=7, l=(.25, 1.08, .38), r='mouth'),
         last=dict(y=-.032, x=-.025, lean=12, twist=3, roll=-3, head=(9, 6, 3), jaw=8, l=(.30, 1.20, .34), r='mouth', lf=(.3, .55, .55)),
         step=dict(y=-.052, lean=13, twist=13, head=(11, 19, -6), jaw=6, l=(.16, 1.05, .38), r='mouth',
                   feet=((.20, .105, -.03), (-.26, .195, .24)), toes=((.30, -.60, .74), (-.30, -.95, .35)))))
# The alto, in the long brown coat, turned in toward the lead. She bounces hardest of
# the three, snaps the drop out at her side and steps one toe toward the middle of the line.
HARMONY_ALTO = harmony_singer(
    dict(turn=-5, feet=((.15, .10, .05), (-.13, .10, -.04)), toes=((.34, -.58, .72), (-.26, -.62, .75)),
         lf=(-.25, .75, .45), rf=(.30, .65, .45)),
    dict(quiet=dict(y=-.028, lean=5, twist=8, head=(5, 15, 5), jaw=13, l=(.13, 1.02, .24), r=(-.20, .94, .16)),
         sway=dict(y=-.014, x=.032, lean=2, twist=11, roll=4, head=(-2, 19, 7), jaw=15, l=(.20, 1.10, .27), r=(-.23, 1.00, .19)),
         gather=dict(y=-.098, lean=13, twist=6, head=(11, 11, 3), jaw=16, l=(.12, .93, .30), r=(-.14, .88, .28)),
         drop=dict(y=-.028, x=.035, lean=5, twist=10, roll=4, head=(0, 16, 6), jaw=17, l=(.28, 1.14, .32), r=(-.25, 1.06, .28),
                   feet=((.23, .195, .18), (-.13, .10, -.04)), toes=((.35, -.95, .35), (-.26, -.62, .75))),
         last=dict(y=-.016, lean=0, twist=5, roll=-3, head=(-7, 8, -2), jaw=19, l=(.38, 1.34, .20), r=(-.24, 1.18, .30), lf=(.25, .9, .2)),
         step=dict(y=-.040, x=-.030, lean=8, twist=15, head=(4, 24, 8), jaw=16, l=(.22, 1.12, .34), r=(-.34, 1.02, .14),
                   feet=((.15, .10, .05), (-.21, .195, .16)), toes=((.34, -.58, .72), (-.32, -.95, .35)))))
# The lead, in the olive coat and boots, a step out of the line. One hand carries the tune and the other
# stays at her chest, until the last chorus puts the carrying hand up beside her head.
HARMONY_LEAD = harmony_singer(
    dict(turn=-7, feet=((.17, .10, .13), (-.12, .10, -.05)), toes=((.36, -.56, .70), (-.20, -.63, .76)),
         lf=(-.35, .80, .25), rf=(-.15, .55, .75)),
    dict(quiet=dict(y=-.032, lean=6, twist=-5, head=(6, -10, 6), jaw=14, l=(.07, 1.05, .20), r=(-.22, .98, .24)),
         sway=dict(y=-.015, x=-.030, lean=2, twist=6, roll=-4, head=(-3, 12, -5), jaw=16, l=(.10, 1.10, .22), r=(-.30, 1.10, .30)),
         gather=dict(y=-.102, lean=14, twist=-2, head=(12, -4, 3), jaw=17, l=(.08, .96, .26), r=(-.17, .92, .34)),
         drop=dict(y=-.026, x=-.035, lean=4, twist=7, roll=-4, head=(-2, 10, -6), jaw=18, l=(.12, 1.12, .24), r=(-.42, 1.20, .33),
                   feet=((.24, .185, .26), (-.12, .10, -.05)), toes=((.38, -.92, .38), (-.20, -.63, .76))),
         last=dict(y=-.012, lean=-2, twist=3, roll=-5, head=(-10, 5, -7), jaw=20, l=(.09, 1.08, .22), r=(-.41, 1.60, .16), rf=(-.2, 1, .15), rp=(-1, -.35, -.3)),
         step=dict(y=-.038, x=.035, lean=8, twist=-12, head=(4, -20, 8), jaw=17, l=(.30, 1.16, .30), r=(-.24, 1.02, .38),
                   feet=((.17, .10, .13), (-.21, .185, .14)), toes=((.36, -.56, .70), (-.28, -.92, .38)))))
# The tenor, in the black hoodie. Both hands up at his chest conducting the chords he is in
# the middle of, palms up, and a smaller bounce than the two women either side of the lead.
HARMONY_TENOR = harmony_singer(
    dict(turn=6, feet=((.15, .105, -.04), (-.18, .105, .07)), toes=((.24, -.62, .76), (-.36, -.57, .71)),
         lf=(-.45, .75, .35), rf=(.45, .75, .35)),
    dict(quiet=dict(y=-.026, lean=5, twist=-8, head=(5, -16, -5), jaw=13, l=(.18, 1.06, .27), r=(-.16, 1.02, .29)),
         sway=dict(y=-.013, x=-.026, lean=2, twist=-11, roll=-3, head=(-2, -20, -7), jaw=15, l=(.23, 1.13, .29), r=(-.12, 1.10, .31)),
         gather=dict(y=-.092, lean=12, twist=-6, head=(10, -12, -3), jaw=16, l=(.15, .97, .34), r=(-.13, .94, .35)),
         drop=dict(y=-.030, x=-.030, lean=5, twist=-10, roll=-3, head=(0, -18, -6), jaw=17, l=(.23, 1.18, .39), r=(-.20, 1.12, .40)),
         last=dict(y=-.016, lean=0, twist=-4, head=(-7, -8, 2), jaw=19, l=(.36, 1.34, .26), r=(-.33, 1.30, .28)),
         step=dict(y=-.042, x=.030, lean=8, twist=-16, head=(4, -26, -8), jaw=16, l=(.20, 1.16, .38), r=(-.31, 1.06, .22),
                   feet=((.23, .190, .15), (-.18, .105, .07)), toes=((.30, -.93, .36), (-.36, -.57, .71)))))
# The bass, at the east end in the brown hoodie. The still one: feet planted wide, chin down
# into the note, one hand at his chest and his knees taking the whole weight of the downbeat.
HARMONY_BASS = harmony_singer(
    dict(turn=-6, feet=((.18, .105, .04), (-.17, .105, -.03)), toes=((.36, -.57, .71), (-.30, -.61, .75)),
         lf=(-.30, .70, .35), rf=(.15, -.80, .40)),
    dict(quiet=dict(y=-.030, lean=6, twist=-6, head=(8, -14, 3), jaw=12, l=(.09, 1.12, .20), r=(-.26, .92, .10)),
         sway=dict(y=-.018, x=-.022, lean=4, twist=-9, roll=-2, head=(4, -19, 5), jaw=13, l=(.11, 1.16, .22), r=(-.28, .97, .13)),
         gather=dict(y=-.108, lean=15, twist=-5, head=(14, -10, 2), jaw=15, l=(.08, 1.00, .28), r=(-.22, .84, .22)),
         drop=dict(y=-.042, lean=8, twist=-8, head=(7, -15, 4), jaw=16, l=(.14, 1.14, .26), r=(-.32, 1.02, .18)),
         last=dict(y=-.030, lean=5, twist=-3, roll=3, head=(2, -7, -2), jaw=18, l=(.24, 1.24, .30), r=(-.36, 1.12, .16), rf=(.3, .6, .5)),
         step=dict(y=-.050, x=.026, lean=10, twist=-13, head=(9, -23, 6), jaw=15, l=(.10, 1.08, .32), r=(-.28, .96, .28),
                   feet=((.18, .105, .04), (-.24, .190, .15)), toes=((.36, -.57, .71), (-.34, -.93, .36)))))
for _model, _ways in (('Male_Adult_04', HARMONY_BOX), ('Female_Adult_09', HARMONY_ALTO), ('Female_Adult_14', HARMONY_LEAD),
                      ('Male_Adult_17', HARMONY_TENOR), ('Male_Adult_20', HARMONY_BASS)):
    for _way, _pose in enumerate(_ways): OWN[(_model, _way)] = _pose
