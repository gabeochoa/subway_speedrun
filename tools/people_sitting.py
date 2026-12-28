# The same people sitting down, for the seats in the trains and the platform benches.
#   blender -b --python people_sitting.py -- NAME...      after people.py, in the same folder.  Writes data/sitting/NAME.sit
# The points come out in the same order as people.py's, so one body has one set of triangles whatever it is doing.
import bpy, os, struct, sys
import numpy as np
OUT = 'data/sitting'; os.makedirs(OUT, exist_ok=True); FRAMES = 8
WAYS = ['neutral_01', 'waiting_01', 'relaxed_01', 'neutral_02', 'look_around']   # taken in turns
def load(path): had = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path); return [o for o in bpy.data.objects if o not in had]
def sit_down(name, i):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
    new = load(f'dl/av/{name}/{name}.fbx'); arm = next(o for o in new if o.type == 'ARMATURE'); body = max((o for o in new if o.type == 'MESH'), key=lambda o: len(o.data.polygons)); arm.animation_data_clear()
    m = body.data; uv = m.uv_layers[0].data; part = [0 if 'body' in x.name or len(m.materials) == 1 else 1 if 'head' in x.name else 2 for x in m.materials]; seen = {}; points = []; m.calc_loop_triangles()
    for tri in m.loop_triangles:
        for l in tri.loops:
            v, u = m.loops[l].vertex_index, uv[l].uv; key = (v, round(u[0], 5), round(u[1], 5), part[tri.material_index])
            if key not in seen: seen[key] = len(points); points.append(v)
    points = np.array(points); clip = f'{"f" if "Female" in name else "m"}_sit_chair_idle_{WAYS[i % 5]}'
    src = next(o for o in load(f'dl/anim/{clip}.max.fbx') if o.type == 'ARMATURE'); first, last = src.animation_data.action.frame_range
    for bone in arm.pose.bones:
        for c in list(bone.constraints): bone.constraints.remove(c)
        if bone.name not in src.pose.bones: continue
        c = bone.constraints.new('COPY_ROTATION'); c.target = src; c.subtarget = bone.name
        if bone.name == 'Bip01 Pelvis': c = bone.constraints.new('COPY_LOCATION'); c.target = src; c.subtarget = bone.name
    arm.location = (0, 0, 0); arm.rotation_euler = (0, 0, 0); shape, facing, heads = [], [], []
    for k in range(FRAMES):   # there and back again, so that it loops
        f = first + min(last - first, 240) * (1 - abs(1 - 2 * k / FRAMES)); sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update()
        now = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = now.to_mesh(); W = np.array(now.matrix_world).astype('f4')
        P, N = np.empty(len(e.vertices) * 3, 'f4'), np.empty(len(e.vertices) * 3, 'f4'); e.vertices.foreach_get('co', P); e.vertices.foreach_get('normal', N); P = P.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; N = N.reshape(-1, 3) @ W[:3, :3].T; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        if k == 0: off = np.array(src.matrix_world @ src.pose.bones['Bip01 Pelvis'].head).astype('f4'); off[2] = 0   # the middle of the seat is where they are
        shape.append(P[points] - off); facing.append(N[points]); heads.append(np.array(arm.matrix_world @ arm.pose.bones['Bip01 Head'].head) - off); now.to_mesh_clear()
    turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype('f4')   # from Blender's axes to the game's
    with open(f'{OUT}/{name}.sit', 'wb') as f: f.write(struct.pack('<3I', 0x54495331, len(points), FRAMES)); [f.write(turn(np.stack(a)).tobytes()) for a in (heads, shape, facing)]
    print('SITTING', name, clip, len(points), 'points', flush=True)
for i, name in enumerate(sys.argv[sys.argv.index('--') + 1:]): sit_down(name.split(':')[0], int(name.split(':')[1]) if ':' in name else i)  # NAME:WHERE, as in people.py
