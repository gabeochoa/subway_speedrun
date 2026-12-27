# The same people playing instruments, baked from their rigged bodies.
#   blender -b --python people_playing.py -- PEOPLE_DIR NAME...     after pack_people, in the folder that has dl/.  Writes PEOPLE_DIR/NAME.playing
# Each way of playing has two frames, there and back, so the game can move the hands in time with whatever it is playing.
# The points are matched back to NAME.person, so one body has one set of triangles whatever it is doing.
import bpy, math, os, struct, sys
from types import SimpleNamespace
import numpy as np
from mathutils import Matrix, Quaternion, Vector
WALK = ['walk_neutral_01', 'walk_fast_01', 'walk_neutral_02', 'walk_neutral']
# Wrist places in the game's axes (x to their left, y up, z in front), how the elbows hang, and which way the fingers point.
# t is -1 in one frame and 1 in the other. Five ways stand, then four sit. The last two are only for STAFF: from arms down to pointing, left and right.
STAFF = ('Business_Female_04', 'Female_Adult_05', 'Male_Adult_11', 'Male_Adult_18')
def ways(t):
    return [
      (((.50,1.40,.16),(-.02+.09*t,1.22,.30)), ((1,-1,-.2),(-1,-1,-.3)), ((0,.6,.4),(-.6,0,.5))),          # bowing on the shoulder
      (((.25,.99+.035*t,.40),(-.25,.99-.035*t,.40)), ((1,-1,-.4),(-1,-1,-.4)), ((0,-.2,1),(0,-.2,1))),       # keys, bars or a pan
      (((.33+.055*t,1.09,.31),(-.33-.055*t,1.09,.31)), ((1,-1,-.3),(-1,-1,-.3)), ((1,0,.2),(-1,0,.2))),      # squeezing
      (((.44,1.16,.22),(-.03,1.00+.07*t,.32)), ((1,-1,-.2),(-1,-1,-.3)), ((0,.5,.4),(0,-1,.3))),              # strumming
      (((.02,1.43+.01*t,.18),(-.38,1.40+.01*t,.17)), ((.3,-1,-.3),(-1,-1,-.2)), ((0,-.4,.6),(0,-.4,.6))),     # a flute at the mouth
      (((.26,1.02,.30),(-.20+.09*t,.74,.40)), ((1,-1,-.2),(-1,-1,-.3)), ((0,.6,.4),(-.6,0,.5))),              # bowing, sitting
      (((.25,.74+.06*t,.43),(-.25,.74-.06*t,.43)), ((1,-1,-.4),(-1,-1,-.4)), ((0,-.5,1),(0,-.5,1))),          # drums
      (((.43,.90,.23),(-.03,.74+.06*t,.35)), ((1,-1,-.2),(-1,-1,-.3)), ((0,.5,.4),(0,-1,.3))),                # strumming, sitting
      (((.12,.98,.35),(-.24+.08*t,.74,.40)), ((.5,-1,-.3),(-1,-1,-.3)), ((0,.6,.4),(-.6,0,.5))),              # a saw between the knees
      (((.62,1.40,.27) if t > 0 else None, None), ((.2,-1,-.6), None), ((.9,.10,.42), None)),                 # pointing
      ((None, (-.62,1.40,.27) if t > 0 else None), (None, (-.2,-1,-.6)), (None, (-.9,.10,.42))),
    ]
# One body may have a way of its own in place of a shared one, when one musician is that body every time and the
# instrument has to be in that pair of hands. It gets the same two frames: arm(side, wrist, pole, fingers) puts a
# hand somewhere, spin(bone, axis, degrees) turns a bone where it stands, aim(bone, child, way) points one bone
# at the next, and shift(bone, by) moves it. All in the game's axes, and absolute: no lift for the shoulders.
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
OWN = {('Male_Adult_07', 4): wooden_flute}
def load(path): had = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path); return [o for o in bpy.data.objects if o not in had]
def octahedral(n):
    n = n / (np.abs(n).sum(-1, keepdims=True) + 1e-9); x, y = n[..., 0].copy(), n[..., 1].copy(); under = n[..., 2] < 0
    x[under], y[under] = (1 - np.abs(y[under])) * np.where(x[under] >= 0, 1, -1), (1 - np.abs(n[under, 0])) * np.where(y[under] >= 0, 1, -1)
    q = lambda v: np.clip(np.floor((v * .5 + .5) * 255 + .5), 0, 255).astype('u2'); return q(x) | q(y) << 8

def playing(name, i, out_dir):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
    new = load(f'dl/av/{name}/{name}.fbx'); arm = next(o for o in new if o.type == 'ARMATURE'); body = max((o for o in new if o.type == 'MESH'), key=lambda o: len(o.data.polygons)); arm.animation_data_clear()
    m = body.data; uv = m.uv_layers[0].data; part = [0 if 'body' in x.name else 1 if 'head' in x.name else 2 for x in m.materials]; seen = {}; points = []; uvs = []; m.calc_loop_triangles()
    for tri in m.loop_triangles:
        for l in tri.loops:
            v, u = m.loops[l].vertex_index, uv[l].uv; c = part[tri.material_index]; key = (v, round(u[0], 5), round(u[1], 5), c)
            if key not in seen:
                seen[key] = len(points); points.append(v); a = min(max(u[0] % 1.0 if not 0 <= u[0] <= 1 else u[0], .002), .998); b = 1 - (u[1] % 1.0 if not 0 <= u[1] <= 1 else u[1])
                uvs.append((a * 2 / 3, b) if c == 0 else (2 / 3 + a / 3, b / 2 + (.5 if c == 2 else 0)))
    points = np.array(points); sex = 'f' if 'Female' in name else 'm'
    def take_pose(clip, part_of_it):
        src = next(o for o in load(f'dl/anim/{clip}.max.fbx') if o.type == 'ARMATURE'); first, last = src.animation_data.action.frame_range
        for bone in arm.pose.bones:
            for c in list(bone.constraints): bone.constraints.remove(c)
            if bone.name not in src.pose.bones: continue
            c = bone.constraints.new('COPY_ROTATION'); c.target = src; c.subtarget = bone.name
            if bone.name == 'Bip01 Pelvis': c = bone.constraints.new('COPY_LOCATION'); c.target = src; c.subtarget = bone.name
        arm.location = (0, 0, 0); arm.rotation_euler = (0, 0, 0)
        def at(f): sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()
        at(first); start = src.matrix_world @ src.pose.bones['Bip01 Pelvis'].head; at(last); travelled = (src.matrix_world @ src.pose.bones['Bip01 Pelvis'].head) - start
        if 'walk' not in clip: travelled = Vector((0, 0, 0))
        at(first + (last - first) * part_of_it)
        # keep what the clip did, then let go of it so the arms are ours to move
        bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.visual_transform_apply(); bpy.ops.object.mode_set(mode='OBJECT')
        for b in arm.pose.bones:
            for c in list(b.constraints): b.constraints.remove(c)
        bpy.context.view_layer.update(); matrices = {b.name: b.matrix_basis.copy() for b in arm.pose.bones}
        for o in list(bpy.data.objects):
            if o not in new: bpy.data.objects.remove(o, do_unlink=True)
        off = start + travelled * part_of_it; off.z = 0; return off, matrices
    def shape_now(off):
        bpy.context.view_layer.update(); now = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = now.to_mesh(); W = np.array(now.matrix_world).astype('f4')
        P, N = np.empty(len(e.vertices) * 3, 'f4'), np.empty(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', P); e.vertices.foreach_get('normal', N)
        P = P.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3] - np.array(off, 'f4'); N = N.reshape(-1, 3) @ W[:3, :3].T; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; now.to_mesh_clear()
        turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype('f4')
        head = (arm.matrix_world @ arm.pose.bones['Bip01 Head'].head) - off
        return turn(P[points]), turn(N[points]), np.array((head.x, head.z, -head.y), 'f4')
    def joint(n, off): p = (arm.matrix_world @ arm.pose.bones[n].head) - off; return Vector((p.x, p.z, -p.y))
    def turn_bone(n, child, wanted, off):
        # rotate one bone in the world, about its own head, until its child lies the way we want
        bpy.context.view_layer.update(); b = arm.pose.bones[n]; here = joint(n, off); have = joint(child, off) - here
        if have.length < 1e-6 or wanted.length < 1e-6: return
        q = have.normalized().rotation_difference(wanted.normalized())
        # from the game's axes back to Blender's: (x, y, z) there is (x, -z, y) here
        swap = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        head = arm.matrix_world @ b.head; spin = Matrix.Translation(head) @ swap @ q.to_matrix().to_4x4() @ swap.inverted() @ Matrix.Translation(-head)
        b.matrix = arm.matrix_world.inverted() @ spin @ arm.matrix_world @ b.matrix; bpy.context.view_layer.update()
    def in_world(n, m):
        bpy.context.view_layer.update(); b = arm.pose.bones[n]
        b.matrix = arm.matrix_world.inverted() @ m @ arm.matrix_world @ b.matrix; bpy.context.view_layer.update()
    def spin_bone(n, axis, degrees, off):
        swap = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        head = arm.matrix_world @ arm.pose.bones[n].head; q = Quaternion(Vector(axis).normalized(), math.radians(degrees))
        in_world(n, Matrix.Translation(head) @ swap @ q.to_matrix().to_4x4() @ swap.inverted() @ Matrix.Translation(-head))
    def shift_bone(n, by, off): in_world(n, Matrix.Translation((by[0], -by[2], by[1])))
    def arm_to(side, wrist, pole, fingers, off):
        up, fore, hand = (f'Bip01 {side} {x}' for x in ('UpperArm', 'Forearm', 'Hand'))
        s, e, w = joint(up, off), joint(fore, off), joint(hand, off); a, b = (e - s).length, (w - e).length; goal = Vector(wrist)
        d = min(max((goal - s).length, abs(a - b) + .02), a + b - .015); goal = s + (goal - s).normalized() * d
        along = (a * a - b * b + d * d) / (2 * d); out = (max(a * a - along * along, 0)) ** .5; axis = (goal - s).normalized()
        bend = Vector(pole); bend = bend - axis * bend.dot(axis); bend = bend.normalized() if bend.length else Vector((0, -1, 0))
        elbow = s + axis * along + bend * out
        turn_bone(up, fore, elbow - s, off); turn_bone(fore, hand, goal - joint(fore, off), off); turn_bone(hand, f'Bip01 {side} Finger2', Vector(fingers), off)
    # where the packed body puts each point: one frame of its walk is enough to tell, with the photo each point wears
    off, _ = take_pose(f'{sex}_{WALK[i % 4]}', 6 / 24); reference, _, _ = shape_now(off)
    raw = open(f'{out_dir}/{name}.person', 'rb').read(); _, count, order, walk, idle, lods = struct.unpack('<6I', raw[:24]); g = np.frombuffer(raw, 'f4', 9, 24); at = 60 + lods * 12 + (walk + idle) * 12
    skin = np.frombuffer(raw, 'u2', count * 4, at).reshape(-1, 4); at += count * 8 + order * 2
    packed = np.frombuffer(raw, 'u2', count * (walk + idle) * 4, at).reshape(walk + idle, count, 4)[6, :, :3] / 65535. * g[6:9] + g[3:6]
    mine = np.c_[reference, np.array(uvs) * .2]; theirs = np.c_[packed, skin[:, :2] / 65535. * .2]; which = np.empty(count, int)
    for k in range(0, count, 512): which[k:k+512] = np.argmin(((theirs[k:k+512, None] - mine[None]) ** 2).sum(-1), axis=1)
    far = float(np.sqrt(((theirs - mine[which]) ** 2).sum(-1)).max())
    if far > .002: print('PLAYING', name, 'a point matched %.3f away' % far, flush=True)
    frames, facing, heads = [], [], []
    standing = ('cell_phone_textmessage', 'idle_neutral_03', 'idle_waiting_01', 'idle_neutral_05')[i // 2 % 4]
    for base, first, last in ((f'{sex}_idle_neutral_03', 0, 5), (f'{sex}_sit_chair_idle_neutral_01', 5, 9), (f'{sex}_{standing}', 9, 11 if name in STAFF else 9)):
        off, matrices = take_pose(base, 0)
        for n in range(first, last):
            for t in (-1, 1):
                for b in arm.pose.bones: b.matrix_basis = matrices[b.name]
                bpy.context.view_layer.update()
                if own := OWN.get((name, n)):
                    own(t, SimpleNamespace(arm=lambda *a: arm_to(*a, off), spin=lambda *a: spin_bone(*a, off), aim=lambda b, c, w: turn_bone(b, c, Vector(w), off), shift=lambda *a: shift_bone(*a, off), joint=lambda b: joint(b, off)))
                else:
                    wrists, poles, fingers = ways(t)[n]
                    lift = (joint('Bip01 L UpperArm', off).y + joint('Bip01 R UpperArm', off).y) / 2 - (1.05 if first == 5 else 1.40)
                    for side, wrist, pole, finger in zip('LR', wrists, poles, fingers):
                        if wrist: arm_to(side, (wrist[0], wrist[1] + lift, wrist[2]), pole, finger, off)
                p, q, h = shape_now(off); frames.append(p[which]); facing.append(q[which]); heads.append(h)
    P, N = np.stack(frames), np.stack(facing); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    motion = np.empty(P.shape[:2] + (4,), 'u2'); motion[..., :3] = np.clip(np.floor((P - lo) / (hi - lo) * 65535 + .5), 0, 65535); motion[..., 3] = octahedral(N)
    with open(f'{out_dir}/{name}.playing', 'wb') as f:
        f.write(struct.pack('<3I6f', 0x31594c50, count, len(frames), *lo, *(hi - lo))); f.write(np.stack(heads).astype('f4').tobytes()); f.write(motion.tobytes())
    print('PLAYING', name, count, 'points', len(frames), 'frames', flush=True)
for i, name in enumerate(sys.argv[sys.argv.index('--') + 2:]): playing(name.split(':')[0], int(name.split(':')[1]) if ':' in name else i, sys.argv[sys.argv.index('--') + 1])
