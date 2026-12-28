# Sign faces at the size the station really hangs them.  A face says how tall the board is and how tall the
# letters on it are, in metres, and its width comes out of the words: nothing here shrinks a row to fit a
# board somebody guessed at first.  The builder runs inside Blender, which has no picture library, so the
# laying out is plain python with the letter widths written down, and only drawing needs Pillow.
#
# A face is read left to right, the way it is painted:
#
#   face(.30, arrow('^', .22), exit_(.18), chair(.07, 'top'),
#        words(.06, '42 Street', '7 Avenue', 'Times Sq'), circles(.11, 'NQRWS', align='top'),
#        rule(), circles(.11, 'BD', 'FM'), arrow('^', .22), to=[('^', ('shuttle',))])
#
# The board families the station buys are beam() .20 m, hanging() .30 m, tall_board() .45 m and service()
# .42 m, and any of them takes another height when the table for that board says so.  circles() takes a row
# a string, up to three rows, so 'NQRW', '1237', 'ACE' stacks the way the shuttle boards do.  Inside
# words(), {N} is a small route circle in the sentence and {@} is the wheelchair, which is how the service
# boards talk: 'take {N} to Lex Av-59 St, then'.  An arrow belongs at the edge it points to.  Put it first
# or last in the face and it is there, and to= says what every arrow promises, for the game's route test.
#
# Two faces of one board go through pair(), which gives both the width of the wider one.  The shorter face
# keeps its letters at their size and leaves black at the end, the way the real boards do.
import math, re

# Helvetica Neue Bold, how wide each letter is next to its size.  The capitals are .714 of the size tall,
# which is what turns a cap height in metres into a font to draw with.
ADVANCE = {'0': .556, '1': .556, '2': .556, '3': .556, '4': .556, '5': .556, '6': .556, '7': .556, '8': .556, '9': .556,
    'a': .574, 'b': .611, 'c': .574, 'd': .611, 'e': .574, 'f': .333, 'g': .611, 'h': .593, 'i': .258, 'j': .278, 'k': .574,
    'l': .258, 'm': .906, 'n': .593, 'o': .611, 'p': .611, 'q': .611, 'r': .389, 's': .537, 't': .352, 'u': .593, 'v': .520,
    'w': .814, 'x': .537, 'y': .519, 'z': .519, 'A': .685, 'B': .704, 'C': .741, 'D': .741, 'E': .648, 'F': .593, 'G': .759,
    'H': .741, 'I': .295, 'J': .556, 'K': .722, 'L': .593, 'M': .907, 'N': .741, 'O': .778, 'P': .667, 'Q': .778, 'R': .722,
    'S': .649, 'T': .611, 'U': .741, 'V': .630, 'W': .944, 'X': .667, 'Y': .667, 'Z': .648, '!': .278, '&': .685, "'": .278,
    '(': .296, ')': .296, ',': .278, '-': .407, '.': .278, '/': .371, ':': .278, ';': .278, '?': .556, '@': .800, ' ': .278}
CAP = .714
WAYS = {'^': 'up', 'v': 'up', '<': 'left', '>': 'right', '<^': 'up_left', '^>': 'up_right', 'v<': 'up_left', 'v>': 'up_right'}
# Routes that do not stop at this station still get their own color, because the boards name them.
ROUTES = {**{c: ('#0039A6', '#FFFFFF') for c in 'ACE'}, **{c: ('#FF6319', '#FFFFFF') for c in 'BDFM'},
    **{c: ('#00933C', '#FFFFFF') for c in '456'}, **{c: ('#EE352E', '#FFFFFF') for c in '123'},
    **{c: ('#F6BC26', '#000000') for c in 'NQRW'}, '7': ('#B933AD', '#FFFFFF'), 'S': ('#808183', '#FFFFFF'), 'L': ('#A7A9AC', '#FFFFFF'), 'G': ('#6CBE45', '#FFFFFF'), 'J': ('#996633', '#FFFFFF'), 'Z': ('#996633', '#FFFFFF')}

def text_width(s, cap): return sum(ADVANCE.get(c, .6) for c in s) * cap / CAP
def parts(line):
    """A line split into words and the marks inside it: {N} a route, {@} the wheelchair."""
    return [p for p in re.split(r'(\{.\})', line) if p != '']
def line_width(line, cap):
    return sum(1.42 * cap + .018 if re.fullmatch(r'\{.\}', p) else text_width(p, cap) for p in parts(line))

def arrow(way, tall=.22, align='middle'): return {'kind': 'arrow', 'way': way, 'tall': tall, 'align': align}
def exit_(cap=.17, block=None): return {'kind': 'exit', 'cap': cap, 'block': block, 'align': 'middle'}
def chair(tall=.09, align='top'): return {'kind': 'chair', 'tall': tall, 'align': align}
def lift(tall=.09, align='top'): return {'kind': 'lift', 'tall': tall, 'align': align}
def rule(): return {'kind': 'rule', 'align': 'middle'}
def gap(wide): return {'kind': 'gap', 'wide': wide, 'align': 'middle'}
def words(cap, *lines, pitch=None, align='middle', ink=None):
    return {'kind': 'words', 'cap': cap, 'pitch': pitch or cap * 1.42, 'lines': list(lines), 'align': align, 'ink': ink}
def circles(diam, *rows, align='middle', between=.018):
    return {'kind': 'circles', 'diam': diam, 'rows': list(rows), 'align': align, 'between': between}
def stack(*items, between=.02, align='middle'):
    """Things one over another in one place on the board, like a wheelchair over a note."""
    return {'kind': 'stack', 'items': list(items), 'between': between, 'align': align}

def item_size(it, board_tall):
    k = it['kind']
    if k == 'arrow': return it['tall'] * .82, it['tall']
    if k == 'exit': return text_width('Exit', it['cap']) + it['cap'] * .42, it['block'] or board_tall - .045
    if k in ('chair', 'lift'): return it['tall'], it['tall']
    if k == 'rule': return .012, board_tall - .07
    if k == 'gap': return it['wide'], 0.
    if k == 'words':
        return max(line_width(l, it['cap']) for l in it['lines']), (len(it['lines']) - 1) * it['pitch'] + it['cap'] * 1.22
    if k == 'circles':
        d, b = it['diam'], it['between']
        return max(len(r) for r in it['rows']) * d + (max(len(r) for r in it['rows']) - 1) * b, len(it['rows']) * d + (len(it['rows']) - 1) * b
    if k == 'stack':
        sizes = [item_size(q, board_tall) for q in it['items']]
        return max(s[0] for s in sizes), sum(s[1] for s in sizes) + it['between'] * (len(sizes) - 1)
    raise ValueError(k)

def face(tall, *items, pad=.065, between=.075, least=0., back='black', to=(), top_rule=False):
    """One face.  pad is the black at each end and between the air between groups; a gap() item replaces that
    air where the real board has more of it, and a rule() keeps its own."""
    wide, previous = pad, None
    for it in items:
        w, h = item_size(it, tall)
        if h > tall - .015: raise ValueError(f"{it} is {h:.2f} m on a {tall} m board")
        if previous is not None and 'gap' not in (previous['kind'], it['kind']):
            wide += .055 if 'rule' in (previous['kind'], it['kind']) else between
        wide += w; previous = it
    return {'kind': 'face', 'tall': tall, 'wide': round(max(wide + pad, least), 3), 'items': list(items), 'pad': pad,
        'between': between, 'back': back, 'top_rule': top_rule,
        'to': [[WAYS[a], list(q)] for a, q in to]}
def beam(*items, **k): return face(k.pop('tall', .20), *items, **k)
def hanging(*items, **k): return face(k.pop('tall', .30), *items, **k)
def tall_board(*items, **k): return face(k.pop('tall', .45), *items, **k)
def service(*items, **k): return face(k.pop('tall', .42), *items, **k)
def pair(front, back):
    """The two faces of one board.  Neither is blank, neither is the other turned round, and both are as
    wide as the wider one."""
    front, back = dict(front), dict(back); front['wide'] = back['wide'] = max(front['wide'], back['wide'])
    assert front['tall'] == back['tall']
    return front, back
def countdown(wide, tall, lines):
    """A dot matrix case's face: a route, where it goes, and the minutes.  The game's own clocks are one
    fixed case with two lines on it, so a case like this one is painted until the clocks learn more."""
    return {'kind': 'countdown', 'tall': tall, 'wide': wide, 'lines': [list(l) for l in lines], 'to': []}
def plate(wide, tall, *lines):
    """A column plate, with the thin rule near the top that all of them carry."""
    return {'kind': 'plate', 'tall': tall, 'wide': wide, 'lines': list(lines), 'to': []}
def promises(spec): return [(a, tuple(q)) for a, q in spec.get('to', [])]

# ---- the sheet.  Every board gets a rectangle as big as it really is, at one scale for the whole station,
# so a seven metre service board is not squeezed into the place a name board used to have.  Old boards from
# the kit keep their .45 m height and take a rectangle like the rest; the kit's sheet place is only a number
# now, and times_sq.py turns it into the rectangle here.  Union Sq does not use any of this.
PX = 320          # picture dots to the metre, so every face fits one sheet
SHEET = 4096
AIR = 10          # between boards, so the small copies of the sheet do not bleed into each other
def board_size(b):
    return (b[1]['wide'], b[1]['tall']) if b[0] == 'face' else (b[1], .45)
def atlas(boards):
    """(width, height, a rectangle a board), the boards in shelves in the order they were made."""
    rects, x, y, shelf = [], 0, 0, 0
    for b in boards:
        w, h = board_size(b); w, h = round(w * PX / 4) * 4, round(h * PX / 4) * 4
        if w > SHEET: raise ValueError(f'a board {w / PX:.1f} m wide does not fit the sheet')
        if x + w > SHEET: x, y, shelf = 0, y + shelf + AIR, 0
        rects.append((x, y, w, h)); x += w + AIR; shelf = max(shelf, h)
    return SHEET, ((y + shelf + 255) // 256) * 256, rects

# ---- drawing, which is the only part that needs Pillow
def draw(spec, size, colors, font_path):
    from PIL import Image, ImageDraw, ImageFont
    W, H = size; px = W / spec['wide']       # dots to the metre on this rectangle
    back = {'black': (15, 15, 16), 'blue': (16, 62, 128), 'red': (150, 22, 20)}.get(spec.get('back', 'black'), (15, 15, 16))
    im = Image.new('RGB', (W, H), (8, 9, 8) if spec['kind'] == 'countdown' else back); d = ImageDraw.Draw(im)
    font = lambda cap: ImageFont.truetype(font_path, max(6, round(cap * px / CAP)), index=1)
    ink = (243, 243, 239)
    def bullet(x, y, diam, letter):
        color, inside = colors.get(letter, ROUTES[letter]); r = diam * px / 2; cx, cy = x * px + r, y * px + r
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
        d.text((cx, cy + r * .03), letter, font=font(diam * .58), fill=inside, anchor='mm')
    def chair_at(x, y, tall):
        x, y, s = x * px, y * px, tall * px; d.rounded_rectangle((x, y, x + s, y + s), radius=s * .12, fill=(13, 76, 158))
        w = max(2, round(s * .09)); c = x + s * .42
        d.ellipse((c - s * .09, y + s * .10, c + s * .09, y + s * .28), fill='white')
        d.line((c, y + s * .32, c - s * .04, y + s * .55, c + s * .30, y + s * .55, c + s * .38, y + s * .82), fill='white', width=w, joint='curve')
        d.line((c, y + s * .40, c + s * .24, y + s * .52), fill='white', width=w)
        d.arc((x + s * .14, y + s * .46, x + s * .66, y + s * .94), 300, 175, fill='white', width=w)
    def lift_at(x, y, tall):
        x, y, s = x * px, y * px, tall * px; d.rectangle((x, y, x + s, y + s), fill=(238, 238, 234))
        d.rectangle((x + s * .08, y + s * .34, x + s * .92, y + s * .92), fill=(15, 15, 16))
        for g, up in ((.30, True), (.70, False)):
            d.polygon([(x + s * g, y + s * (.07 if up else .29)), (x + s * (g - .13), y + s * (.29 if up else .07)), (x + s * (g + .13), y + s * (.29 if up else .07))], fill=(15, 15, 16))
        for g in (.24, .5, .76):
            d.ellipse((x + s * (g - .07), y + s * .42, x + s * (g + .07), y + s * .56), fill='white')
            d.rectangle((x + s * (g - .09), y + s * .60, x + s * (g + .09), y + s * .88), fill='white')
    def arrow_at(x, y, tall, way):
        if way == 'uturn':   # back the way you came
            c, s, w = (x + tall * .41) * px, tall * px, max(3, round(tall * px * .13)); y *= px
            d.arc((c - s * .30, y + s * .06, c + s * .30, y + s * .66), 180, 360, fill=ink, width=w)
            d.line((c + s * .30, y + s * .36, c + s * .30, y + s * .78), fill=ink, width=w)
            d.line((c - s * .30, y + s * .36, c - s * .30, y + s * .92), fill=ink, width=w)
            d.polygon([(c + s * .30, y + s * .98), (c + s * .08, y + s * .70), (c + s * .52, y + s * .70)], fill=ink); return
        a = {'^': 0, '^>': 45, '>': 90, 'v>': 135, 'v': 180, 'v<': 225, '<': 270, '<^': -45}[way] * math.pi / 180
        # the solid arrow the station paints, a head on a stem, turned the way it points
        shape = [(0, -.5), (.41, -.08), (.15, -.08), (.15, .5), (-.15, .5), (-.15, -.08), (-.41, -.08)]
        c, s = math.cos(a), math.sin(a); cx, cy = (x + tall * .41) * px, (y + tall / 2) * px
        d.polygon([(cx + (u * c - v * s) * tall * px, cy + (u * s + v * c) * tall * px) for u, v in shape], fill=ink)
    def line_at(x, top, line, cap, color):
        """One line of words, its capitals starting at top, with its marks sitting on the same line."""
        for p in parts(line):
            if re.fullmatch(r'\{.\}', p):
                diam = cap * 1.42
                (chair_at(x + .009, top + (cap - diam) / 2 + cap * .06, diam) if p == '{@}' else bullet(x + .009, top + (cap - diam) / 2 + cap * .06, diam, p[1]))
                x += diam + .018
            else:
                d.text((x * px, (top + cap) * px), p, font=font(cap), fill=color, anchor='ls'); x += text_width(p, cap)
    def item_at(it, x, y):
        k = it['kind']; w, h = item_size(it, spec['tall'])
        if k == 'arrow': arrow_at(x, y, it['tall'], it['way'])
        elif k == 'exit':
            d.rectangle((x * px, y * px, (x + w) * px, (y + h) * px), fill=(178, 24, 24))
            d.text(((x + it['cap'] * .21) * px, (y + .022 + it['cap']) * px), 'Exit', font=font(it['cap']), fill=(250, 250, 247), anchor='ls')
        elif k == 'chair': chair_at(x, y, it['tall'])
        elif k == 'lift': lift_at(x, y, it['tall'])
        elif k == 'rule': d.rectangle((x * px, y * px, (x + w) * px, (y + h) * px), fill=(150, 150, 146))
        elif k == 'words':
            for i, l in enumerate(it['lines']): line_at(x, y + i * it['pitch'], l, it['cap'], it.get('ink') or ink)
        elif k == 'circles':
            for j, row in enumerate(it['rows']):
                for i, c in enumerate(row): bullet(x + i * (it['diam'] + it['between']), y + j * (it['diam'] + it['between']), it['diam'], c)
        elif k == 'stack':
            for q in it['items']: item_at(q, x, y); y += item_size(q, spec['tall'])[1] + it['between']
    if spec['kind'] == 'countdown':
        # Green dots, a red route at the left of every line.  Drawn as words first, then cut into dots,
        # because dots laid over letters read as a screen and letters drawn small do not.
        n = len(spec['lines']); pitch = spec['tall'] / n; cap = pitch * .58
        for i, (route, where, minutes) in enumerate(spec['lines']):
            top = i * pitch + pitch * .19; color = colors.get(route, ROUTES[route])[0]
            d.ellipse((.045 * px, (top - cap * .16) * px, (.045 + cap * 1.32) * px, (top + cap * 1.16) * px), fill=color)
            d.text(((.045 + cap * .66) * px, (top + cap * .5) * px), route, font=font(cap * .82), fill='white', anchor='mm')
            d.text(((.10 + cap * 1.32) * px, (top + cap) * px), where, font=font(cap), fill=(128, 232, 72), anchor='ls')
            d.text(((spec['wide'] - .05) * px, (top + cap) * px), minutes, font=font(cap), fill=(128, 232, 72), anchor='rs')
        small = im.resize((max(1, round(W / 3)), max(1, round(H / 3))), Image.BOX)
        im = Image.new('RGB', (W, H), (7, 8, 7)); d = ImageDraw.Draw(im); step = W / small.size[0]
        for j in range(small.size[1]):
            for i in range(small.size[0]):
                c = small.getpixel((i, j))
                if max(c) > 42:
                    r = step * .40; x, y = (i + .5) * step, (j + .5) * (H / small.size[1])
                    d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(min(255, round(v * 1.35)) for v in c))
        return im
    if spec['kind'] == 'plate':
        d.rectangle((0, .035 * px, W, .045 * px), fill=(214, 214, 208)); y = .085
        for l in spec['lines']:
            cap = min(.085, (spec['wide'] - .07) / max(.1, text_width(l, 1.))) if len(l) > 2 else .13; d.text((.035 * px, (y + cap) * px), l, font=font(cap), fill=ink, anchor='ls'); y += cap * 1.35
        return im
    if spec.get('top_rule'): d.rectangle((0, .018 * px, W, .026 * px), fill=(220, 220, 214))
    x, previous = spec['pad'], None
    for it in spec['items']:
        w, h = item_size(it, spec['tall'])
        if previous is not None and 'gap' not in (previous['kind'], it['kind']):
            x += .055 if 'rule' in (previous['kind'], it['kind']) else spec['between']
        y = .032 if it['align'] == 'top' else spec['tall'] - .032 - h if it['align'] == 'bottom' else (spec['tall'] - h) / 2
        item_at(it, x, y); x += w; previous = it
    return im
