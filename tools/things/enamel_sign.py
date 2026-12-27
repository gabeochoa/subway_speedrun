# An old enamel station sign, chipped down to the steel along its edges.
FLOOR = False
def build(m):
    m.box(-1.65, 1.65, -.045, 0, 1.05, 1.85, 'iron', scale=.6)
    m.front(-.052, -1.60, 1.60, 1.10, 1.80, 'shiny_enamel_sign', (0, 0, 1, 1), -1)
    for x in np.linspace(-1.52, 1.52, 7):
        for h in (1.14, 1.76): tube(m, (float(x), -.055, h), 'd', .016, -.012, 'iron', 8)
def paint():
    h, w = 256, 1024; a = np.tile(np.array((.035, .07, .16), 'f4'), (h, w, 1))
    a *= (.78 + .22 * noise(h, w, [(160, 1), (24, .5), (5, .3)], 14))[..., None]
    pic = Image.fromarray((a*255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((12,12,w-13,h-13), outline=(222,220,205), width=7)
    d.rectangle((28,28,w-29,h-29), outline=(180,178,162), width=2)
    word='14 STREET · UNION SQUARE'; f=font(76); box=d.textbbox((0,0),word,font=f)
    d.text(((w-box[2]-box[0])/2,(h-box[3]-box[1])/2-4), word, font=f, fill=(230,228,212))
    r=np.random.default_rng(14)
    for i in range(420):
        edge=r.random()<.68
        x=int(r.integers(0,w)); y=int(r.choice([r.integers(0,34),r.integers(h-34,h)])) if edge else int(r.integers(0,h))
        if r.random()<.25: x=int(r.choice([r.integers(0,40),r.integers(w-40,w)]))
        s=int(r.integers(2,13)); d.ellipse((x-s,y-s//2,x+s,y+s//2), fill=(112,82,58) if r.random()<.6 else (58,56,52))
    for i in range(52):
        x=int(r.integers(0,w)); d.line((x,0,x+int(r.integers(-8,9)),int(r.integers(30,150))), fill=(86,70,52), width=3)
    return {'shiny_enamel_sign': pic}
