# The hander by the 16th St stairs, in tools/people_playing.py's own-way hook.
def free_paper_hander(t, p):
    # The hander by the 16th St stairs, with a stack of the free paper cradled over his left forearm.
    # The two frames are not a beat: they are waiting and reaching. In the first his right hand rests
    # on top of the stack at the top edge of the next copy, which hangs down in front of it. In the
    # second he has turned and leaned a little toward whoever is coming and that arm is out with the
    # copy hanging from his fingers. src/more/free_papers.h drives the blend from how near you are,
    # and tools/things/free_papers.py builds the papers round these wrist places: the stack sits over
    # the left wrist at (.085, 1.028, .305), fingers under its front edge, and his right wrist goes from (-.05, 1.18, .28),
    # resting on the stack, to (-.28, 1.335, .535), out toward whoever is passing. The left arm barely changes, because the stack does not move.
    k = (t + 1) / 2
    p.spin('Bip01 Spine1', (0, 1, 0), -3 + 9 * k); p.spin('Bip01 Spine1', (1, 0, 0), 2 + 5 * k)
    p.spin('Bip01 Spine2', (1, 0, 0), 1 + 3 * k)
    p.spin('Bip01 Head', (0, 1, 0), 8 - 14 * k); p.spin('Bip01 Head', (1, 0, 0), 5 - 7 * k)
    p.arm('L', (.085, 1.028, .305), (1, -1, -.35), (-.25, -.12, 1))
    p.arm('R', (-.05 - .23 * k, 1.18 + .155 * k, .28 + .255 * k), (-1, -1, -.25), (-.05 - .10 * k, -.35 - .60 * k, 1 - .35 * k))
OWN[('Male_Adult_12', 3)] = free_paper_hander
