# Rows of lit ad screens hanging over the big crossings, three across on one
# bar, showing made-up ads on both sides.
FLOOR = False
def build(m):
    rod(m, (-2.25, 0, .78), (2.25, 0, .78), .025, 'car_dark', n=8)
    for x in (-1.8, 0, 1.8): rod(m, (x, 0, .78), (x, 0, 1.25), .012, 'steel', n=6)
    for i, x in enumerate((-1.5, 0, 1.5)):
        m.box(x-.68, x+.68, -.045, .045, 0, .72, 'car_dark', scale=.4)
        for s in (-1, 1):
            m.front(s*.052, x-.63, x+.63, .045, .675, 'glow_ts_screens', ((i + (0 if s<0 else 2)) % 4 / 4, 0, ((i + (0 if s<0 else 2)) % 4 + 1) / 4, 1), s)
        for dx in (-.45, .45): rod(m, (x+dx, 0, .72), (x+dx, 0, .80), .010, 'steel', n=5)
        rod(m, (x+.5, .06, .72), (x+.7, .06, .95), .007, 'dark', n=5)
    return []
def paint():
    W, H = 256, 128; sheet = Image.new('RGB', (W*4, H))
    ads = [((18,70,120),'RIDE\nTHE CITY',(255,214,80)), ((170,42,38),'HOT\nSOUP',(255,240,220)),
           ((235,232,224),'NEW YORK\nIN WINTER',(24,40,70)), ((28,92,72),'GO\nUPSTATE',(240,246,230))]
    for i,(bg,words,ink) in enumerate(ads):
        im = Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); r=np.random.default_rng(i+7)
        for k in range(26): # skyline / shapes behind, all our own
            x=float(r.uniform(0,W)); h=float(r.uniform(18,72)); w=float(r.uniform(8,24))
            c=tuple(int(v*.62) for v in bg) if i!=2 else (150,166,186)
            d.rectangle((x,H-h,x+w,H),fill=c)
            for _ in range(7):
                y=H-h+float(r.uniform(4,max(6,h-6))); d.rectangle((x+2,y,x+5,y+3),fill=(255,214,120))
        if i==1: d.ellipse((158,38,238,104),fill=(245,238,228)); d.ellipse((168,46,228,92),fill=(214,120,44))
        if i==3: d.polygon([(150,128),(198,36),(246,128)],fill=(18,64,54)); d.polygon([(184,62),(198,36),(212,62)],fill=(240,246,240))
        d.multiline_text((16,18),words,font=font(30),fill=ink,spacing=2)
        d.rectangle((16,102,92,116),fill=ink)
        sheet.paste(im,(i*W,0))
    return {'glow_ts_screens': sheet}
