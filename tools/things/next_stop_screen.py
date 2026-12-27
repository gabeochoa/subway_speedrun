# The red sign that hangs from the ceiling of the newer cars, one page at a time.
PAGES = [
    'L  TO 8 AV', 'L  TO CANARSIE-ROCKAWAY PKY', 'R  TO BAY RIDGE-95 ST', '', '', '', 'R  TO FOREST HILLS-71 AV', '', '', '',
    '6  TO BROOKLYN BRIDGE', '4  TO CROWN HTS-UTICA AV', '5  TO FLATBUSH AV', '6  TO PARKCHESTER', '6  TO PELHAM BAY PARK',
    '4  TO WOODLAWN', '5  TO EASTCHESTER-DYRE AV',
    'THE NEXT STOP IS', '14 ST-UNION SQ', 'THIS IS', 'STAND CLEAR OF THE CLOSING DOORS',
    'TRANSFER TO N Q R W 4 5 6', 'TRANSFER TO L 4 5 6', 'TRANSFER TO L N Q R W',
    '2  TO FLATBUSH AV', '2  TO WAKEFIELD-241 ST', '7  TO FLUSHING-MAIN ST', '7  TO 34 ST-HUDSON YARDS', '<7>  TO FLUSHING-MAIN ST',
    'TIMES SQ-42 ST', 'TRANSFER TO 1 2 3 N Q R W S', 'TRANSFER TO 1 3 7 N Q R W S', 'TRANSFER TO 1 2 3 7 N Q W S',
]
def page(i):
    def build(m):
        m.box(-.445, .445, -.056, .056, 0, .132, 'flat_next_stop_screen', r=(0, 0, .04, .04))
        uv = (0, i / 36, 1, (i + 1) / 36)
        m.front(-.059, -.425, .425, .012, .120, 'glow_next_stop_screen', uv, -1)
        m.front(.059, -.425, .425, .012, .120, 'glow_next_stop_screen', uv, 1)
        return []
    return build
PIECES = {f'next_stop_screen_{i}': page(i) for i, t in enumerate(PAGES) if t}
def paint():
    # An LED sign: the words drawn small with no smoothing, then every lit pixel becomes a dot.
    im = Image.new('RGB', (1024, 1536), (8, 7, 7)); d = ImageDraw.Draw(im)
    for i, text in enumerate(PAGES):
        if not text: continue
        y0 = i * 1536 / 36; h = 1536 / 36; pitch = 2.7
        d.rectangle((0, y0, 1024, y0 + h), fill=(10, 8, 8))
        W, Hh = int(1024 / pitch) - 4, int(h / pitch) - 1
        mask = Image.new('1', (W, Hh), 0); q = ImageDraw.Draw(mask); q.fontmode = '1'
        size = Hh + 3
        face = lambda s: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', int(s), index=1)
        while face(size).getlength(text) > W - 6 and size > 7: size -= 1
        q.text((W / 2, Hh / 2), text, font=face(size), fill=1, anchor='mm')
        for yy, xx in np.argwhere(np.asarray(mask)):
            cx, cy = (xx + 2.5) * pitch, y0 + (yy + 1) * pitch
            d.ellipse((cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6), fill=(130, 20, 12))
            d.ellipse((cx - 1.0, cy - 1.0, cx + 1.0, cy + 1.0), fill=(255, 72, 42))
    return {'glow_next_stop_screen': im, 'flat_next_stop_screen': np.full((128, 128, 3), .05, 'f4')}
