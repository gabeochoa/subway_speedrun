# A fire extinguisher cabinet with a lit sign over it.
FLOOR=False
def build(m):
    m.box(-.30,.30,-.17,0,.42,1.42,'red_steel',scale=.45)
    m.front(-.178,-.25,.25,.48,1.36,'flat_fire_cabinets',(0,.16,1,1),-1)
    m.box(-.34,.34,-.13,0,1.52,1.78,'car_dark',scale=.35)
    m.front(-.138,-.31,.31,1.55,1.75,'glow_fire_cabinets',(0,0,1,1),-1)
    for x in (-.27,.27): m.box(x-.018,x+.018,-.19,-.15,.42,1.42,'iron',scale=.25)
    tube(m,(.20,-.20,.92),'d',.025,-.03,'brushed',9)
    tube(m,(0,-.05,1.42),'h',.012,.10,'iron',7)
def paint():
    h,w=512,256; a=np.tile(np.array((.16,.16,.17),'f4'),(h,w,1))
    pic=Image.fromarray((a*255).astype('u1')); d=ImageDraw.Draw(pic)
    # extinguisher behind glass
    d.rounded_rectangle((72,190,184,480),radius=38,fill=(178,34,28))
    d.rectangle((72,300,184,390),fill=(232,228,216)); d.text((88,322),'FIRE',font=font(34),fill=(170,34,28))
    d.rectangle((118,150,138,196),fill=(50,50,52)); d.line((128,155,190,120),fill=(35,35,36),width=10); d.line((190,120,205,190),fill=(35,35,36),width=8)
    d.line((128,150,82,128),fill=(160,160,155),width=8)
    r=np.random.default_rng(2)
    for i in range(80):
        x,y=int(r.integers(0,w)),int(r.integers(80,h)); d.line((x,y,x+int(r.integers(-50,51)),y+int(r.integers(-12,13))),fill=(140,145,140),width=1)
    sign=Image.new('RGB',(512,128),(150,24,20)); e=ImageDraw.Draw(sign)
    e.text((92,28),'FIRE EXTINGUISHER',font=font(42),fill=(250,246,238))
    return {'flat_fire_cabinets':pic,'glow_fire_cabinets':sign}
