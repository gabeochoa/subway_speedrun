# The sign behind the glass at the top of the window, one page at a time.
PAGES = [
    'L  8 AV', 'L  CANARSIE-ROCKAWAY PKY', 'R  BAY RIDGE-95 ST', '', '', '', 'R  FOREST HILLS-71 AV', '', '', '',
    '6  BROOKLYN BRIDGE', '4  CROWN HTS-UTICA AV', '5  FLATBUSH AV', '6  PARKCHESTER', '6  PELHAM BAY PARK',
    '4  WOODLAWN', '5  EASTCHESTER-DYRE AV', 'NEXT 14 ST-UNION SQ', '14 ST-UNION SQ', 'VIA 14 ST', 'VIA BROADWAY', 'VIA LEXINGTON AV',
]
def page(i):
    def build(m):
        m.side(0, -.82, .82, 0, .258, 'glow_side_sign_pages', (0, i / 22, 1, (i + 1) / 22), 1)
        return []
    return build
PIECES = {f'side_sign_pages_{i}': page(i) for i, t in enumerate(PAGES) if t}
def paint():
    im = Image.new('RGB', (1024, 1024), (8, 8, 7)); d = ImageDraw.Draw(im)
    for i, text in enumerate(PAGES):
        if not text: continue
        y0 = i * 1024 / 22; h = 1024 / 22; pitch = 4.0
        d.rectangle((0, y0, 1024, y0 + h), fill=(9, 9, 8))
        W, Hh = int(1024 / pitch) - 4, int(h / pitch) - 1
        mask = Image.new('1', (W, Hh), 0); q = ImageDraw.Draw(mask); q.fontmode = '1'
        face = lambda s: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', int(s), index=1)
        size = Hh + 4
        while face(size).getlength(text) > W - 8 and size > 7: size -= 1
        q.text((W / 2, Hh / 2), text, font=face(size), fill=1, anchor='mm')
        amber = i < 10 or i >= 17
        for yy, xx in np.argwhere(np.asarray(mask)):
            cx, cy = (xx + 2.5) * pitch, y0 + (yy + 1) * pitch
            d.ellipse((cx - 2.2, cy - 2.2, cx + 2.2, cy + 2.2), fill=(120, 72, 8) if amber else (70, 90, 10))
            d.ellipse((cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4), fill=(255, 178, 30) if amber else (214, 236, 40))
    return {'glow_side_sign_pages': im}
