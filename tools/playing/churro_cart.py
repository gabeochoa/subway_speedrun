# The woman behind the churro cart, in tools/people_playing.py's own-way hook.
def churro_seller(t, p):
    # The woman behind the churro cart in the hall: small, dark hair tied back under her hat, and
    # bundled up in a padded jacket with an apron over it (tools/things/churro_cart.py makes those
    # out of this body's own triangles, in these frames). The scanned body is 1.74 and the women
    # who sell churros in these stations are nearer 1.50, so the whole skeleton is scaled from the
    # pelvis and put back on the floor before anything is posed: head, hands and arms keep their
    # proportions, and every wrist place below is in her own finished metres. The two frames are not
    # a beat, they are waiting and attending to somebody. Her left wrist never moves, at
    # (.22, 1.070, .250), with the palm flat on the narrow work shelf behind the glass case (its top
    # is 1.040, which is chest high on her, and she stands .52 behind the middle of the cart).
    # Waiting, she is bent a little over the case, looking down to her right at the tray, with the
    # tongs held just over the churros. Attending, she straightens, brings her eyes up to whoever
    # has stopped, and lifts the tongs clear of the pile ready to pick one up. src/more/churro_cart.h
    # drives the blend from how near you are and turns her a little way toward you, and it puts the
    # tongs in this right hand in both frames.
    import bpy   # the hook has no scale verb, and the loader stays the same in every branch
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    arm.pose.bones['Bip01 Pelvis'].scale = (.86, .86, .86)
    bpy.context.view_layer.update()
    p.shift('Bip01 Pelvis', (0, -.132, 0))   # what scaling from the pelvis lifted her feet by
    k = (t + 1) / 2
    p.spin('Bip01 Spine1', (1, 0, 0), 3.5 - 2.0 * k); p.spin('Bip01 Spine1', (0, 1, 0), -4 + 4 * k)
    p.spin('Bip01 Spine2', (1, 0, 0), 2.0 - 1.0 * k)
    p.spin('Bip01 Head', (1, 0, 0), 9 - 8 * k); p.spin('Bip01 Head', (0, 1, 0), -8 + 8 * k)
    p.arm('L', (.22, 1.070, .250), (.55, -1, -.35), (.05, -.15, 1))
    p.arm('R', (-.18 - .020 * k, 1.140 + .050 * k, .310 + .020 * k), (-.55, -1, -.35), (0, -.35, 1))
OWN[('Female_Adult_15', 1)] = churro_seller
