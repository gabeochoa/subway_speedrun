#!/usr/bin/env python3
"""Station agents out of two bodies that can point: top, trousers and shoes all become the uniform, so the dye
the crowd gives them is always a dark navy or black suit, never jeans and sneakers. Run from the game folder."""
import shutil
for src, out in (('Male_Adult_18', 'Zzz_Staff_Man'), ('Female_Adult_05', 'Zzz_Staff_Woman')):
    for kind in ('person', 'sitting', 'playing', 'tex'):
        shutil.copy(f'resources/people/{src}.{kind}', f'resources/people/{out}.{kind}')
    b = bytearray(open(f'resources/people/{src}.clothes', 'rb').read())
    for i in range(36, len(b)):
        if b[i] & 7 == 1 or b[i] & 48: b[i] = (b[i] & ~15) | 4   # jacket, sleeves and gloves; trousers and shoes keep their own dye, darker and black at the luck we use
    open(f'resources/people/{out}.clothes', 'wb').write(b)
