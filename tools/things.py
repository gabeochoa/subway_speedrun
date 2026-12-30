#!/usr/bin/env python3
"""Loose things for the stations, each in a file of its own in tools/things, so that adding one never gets in the way of another.
    python3 tools/things.py NAME...      builds them and paints whatever pictures they need
A file is python, and says
    def build(m): ...                    m is a Mesh, see tools/props.py: m.box, m.front, m.side, m.top, tube(m, ...), rod(m, ...), ball(m, ...), slab(m, ...).
                                         x is to the right, d is away from you and h is up, in metres. The front looks toward -d, and it stands on h 0
    def paint(): return {'flat_NAME': picture}
                                         a picture for each material of its own: an Image, or a grid of (red, green, blue) from 0 to 1. What it is
                                         made of comes first in the name: flat_ print or paint, glow_ a lit screen, steel_, wood_, soft_ paper or fur, cloth_ cotton with no highlight at all, shiny_ glazed or wet, decal_ something thin lying on something else, and wet_ a puddle. The last two may
                                         be see-through. Sides that are 128, 256, 512 or 1024 dots
    def hear(): return {'NAME.ogg': samples, 'other.wav': samples}
                                         sounds, 48000 numbers a second from -1 to 1, in one column or in two for left and right. An ogg is a loop, so its
                                         end has to run into its beginning. A wav is heard once
    FLOOR = False                        for something that hangs on a wall or a ceiling, so that no floor darkens it
    PIECES = {'other': other}            more pieces than one from the same file, each a function like build
Needs Blender, and python3 with numpy and Pillow. BLENDER and PYTHON say where they are, if they are somewhere else."""
import glob, os, subprocess as sp, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.dirname(HERE); WORK = os.path.join(GAME, 'output/things')

def load(name, given):
    path = os.path.join(HERE, 'things', name + '.py'); given['__file__'] = path
    with open(path) as f: exec(compile(f.read(), path, 'exec'), given)
    return given

if '--' in sys.argv:   # inside Blender
    names = sys.argv[sys.argv.index('--') + 1:]; sys.argv = [*sys.argv[:sys.argv.index('--') + 1], os.path.join(GAME, 'resources/rooms'), 'none of them']; sys.path.insert(0, HERE)
    import props
    for name in names:
        got = load(name, {**vars(props), '__name__': 'thing'})
        for piece, fn in {**({name: got['build']} if 'build' in got else {}), **got.get('PIECES', {})}.items():
            m = props.Mesh(); more = fn(m); props.write_prop(piece, m, more if more is not None else None if got.get('FLOOR', True) else [])
elif __name__ == '__main__':
    import numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
    def font(size, bold=True): return ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', int(size), index=1 if bold else 0)
    def noise(h, w, scales, seed=1):
        """0 to 1, and it repeats at the edges. scales is a list of (how many dots across a blob is, how much of it)."""
        r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4')
        for s, a in scales:
            n = r.random((max(2, h // s), max(2, w // s))).astype('f4'); n = np.pad(n, ((0, 1), (0, 1)), 'wrap'); o += a * np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
        o -= o.min(); return o / max(float(o.max()), 1e-6)
    os.makedirs(WORK, exist_ok=True); packer = os.path.join(WORK, 'pack_tex')
    dxt = os.path.join(WORK, 'stb_dxt.h')
    sys.path.insert(0, HERE); from fetch import fetch
    fetch('https://raw.githubusercontent.com/nothings/stb/master/stb_dxt.h', dxt)
    sources = [os.path.join(HERE, n) for n in ('pack_tex.cpp', 'tex_pack.h')] + [dxt, os.path.join(GAME, 'vendor/afterhours/vendor/stb/stb_image.h')]
    if not os.path.exists(packer) or os.path.getmtime(packer) < max(os.path.getmtime(n) for n in sources):
        sp.run(['xcrun', '--sdk', 'macosx', 'clang++', '-O2', '-std=c++23', '-I' + WORK, '-I' + os.path.join(GAME, 'vendor/afterhours/vendor/stb'), os.path.join(HERE, 'pack_tex.cpp'), '-o', packer + '.part'], check=True)
        os.rename(packer + '.part', packer)
    names = sys.argv[1:] or sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(HERE, 'things', '*.py')))
    for name in names:
        try: got = load(name, dict(np=np, Image=Image, ImageDraw=ImageDraw, ImageFilter=ImageFilter, ImageFont=ImageFont, font=font, noise=noise, __name__='thing'))
        except NameError as e: got = {} ; print(f'{name}: {e}, which only exists in Blender. Keep it inside build()') ; sys.exit(1)
        for piece, picture in (got['paint']() if 'paint' in got else {}).items():
            if not isinstance(picture, Image.Image): picture = Image.fromarray((np.clip(np.asarray(picture, 'f4'), 0, 1) * 255 + .5).astype('u1'))
            if piece.split('_')[0] not in ('flat', 'glow', 'steel', 'wood', 'soft', 'cloth', 'shiny', 'decal', 'wet'): sys.exit(f'{piece}: say what it is made of first, see the top of tools/things.py')
            see_through = piece.startswith(('decal_', 'wet_')); picture = picture.convert('RGBA' if see_through else 'RGB'); png = os.path.join(WORK, piece + '.png'); picture.save(png)
            sp.run([packer, png, os.path.join(GAME, 'resources/tex', piece + '.tex'), 'alpha' if see_through else 'color', str(min(1024, picture.width))], check=True, stdout=sp.DEVNULL); print('painted', piece, *picture.size)
        for sound, x in (got['hear']() if 'hear' in got else {}).items():
            x = np.atleast_2d(np.asarray(x, 'f4').T).T; to = os.path.join(GAME, 'resources/sounds', sound); codec = ['-c:a', 'vorbis', '-strict', '-2', '-q:a', '5'] if sound.endswith('.ogg') else ['-c:a', 'pcm_s16le']
            sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', str(x.shape[1]), '-i', '-', *codec, to], input=np.clip(x, -1, 1).tobytes(), check=True); print(f'heard {sound}: {len(x) / 48000:.2f} s, peak {np.abs(x).max():.2f}')
        if 'build' not in got and 'PIECES' not in got: names = [n for n in names if n != name]
    if not names: sys.exit()
    blender = os.environ.get('BLENDER', '/Applications/Blender.app/Contents/MacOS/Blender')
    p = sp.run([blender, '-b', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', *names], cwd=GAME, stdout=sp.PIPE, stderr=sp.STDOUT, text=True)
    print('\n'.join(l for l in p.stdout.splitlines() if 'triangles' in l or 'rror' in l or 'File "' in l or 'line ' in l)); sys.exit(p.returncode)
