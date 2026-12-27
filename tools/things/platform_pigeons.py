# Gabe's pigeon from Cartographer, as it is: perched, gliding, and both halves of a wingbeat. The models are in
# tools/models/cartographer, real size in metres and facing +z there, which is -d here. See CREDITS.md.
FLOOR = False
import json, struct
def cartographer(m, name, mat, scale=1.0, lift=0.):
    import os
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'cartographer')
    g = json.load(open(os.path.join(here, name + '.gltf'))); raw = open(os.path.join(here, g['buffers'][0]['uri']), 'rb').read()
    def read(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        kind = {5126: 'f', 5123: 'H', 5125: 'I', 5121: 'B'}[a['componentType']]; at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        vals = struct.unpack_from(f"<{a['count'] * n}{kind}", raw, at)
        return [vals[k:k + n] for k in range(0, len(vals), n)] if n > 1 else list(vals)
    for mesh in g['meshes']:
        for prim in mesh['primitives']:
            pos, uv, idx = read(prim['attributes']['POSITION']), read(prim['attributes']['TEXCOORD_0']), read(prim['indices'])
            for k in range(0, len(idx), 3):
                tri = idx[k:k + 3][::-1]      # z to -d turns the model inside out, so turn each triangle back
                m.poly([(pos[i][0] * scale, -pos[i][2] * scale, pos[i][1] * scale + lift) for i in tri], mat, [uv[i] for i in tri])
def bird(pose):
    return lambda m: cartographer(m, 'bird_pigeon_' + pose, 'soft_platform_pigeons', 1.12)
def build(m): bird('perched')(m)
PIECES = {'pigeon_flap_up': bird('flap_up'), 'pigeon_flap_down': bird('flap_down'), 'pigeon_glide': bird('glide')}
def paint():
    import os
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'cartographer')
    return {'soft_platform_pigeons': Image.open(os.path.join(here, 'bird_pigeon_psx.png')).convert('RGB').resize((512, 512), Image.NEAREST)}
