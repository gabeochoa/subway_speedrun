# The flute player over Broadway, in tools/people_playing.py's own-way hook.
def wooden_flute(t, p):
    # The flute player over Broadway: a wooden flute held out and down from his mouth, left hand high on it and
    # right hand low, elbows hanging. He sways a little from the waist and breathes with the phrase. The flute
    # itself is in tools/things/pan_flute_player.py, from his mouth at (0, 1.605, .125) to (.03, 1.215, .365),
    # and it is moved the same (.018, .006) he is, so his mouth and hands stay on it.
    sway = .018 * t
    p.spin('Bip01 Spine1', (0, 0, 1), 1.6 * t); p.spin('Bip01 Spine2', (1, 0, 0), 2.5 + t)
    p.spin('Bip01 Head', (1, 0, 0), 7 - 1.5 * t); p.spin('Bip01 Head', (0, 1, 0), -5 + 2 * t)
    p.arm('L', (.075 + sway, 1.44 + .006 * t, .185), (1, -1, -.25), (-.8, .15, .3))
    p.arm('R', (-.065 + sway, 1.325 + .006 * t, .245), (-1, -1, -.25), (.8, .1, .3))
OWN[('Male_Adult_07', 4)] = wooden_flute
