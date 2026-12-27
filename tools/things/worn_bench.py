# A wooden platform bench, pale where forty years of people have sat.
def build(m):
    for x in np.linspace(-.285,.285,6):
        m.box(float(x)-.042,float(x)+.042,-1.18,1.18,.435,.485,'wood_worn_bench',r=(0,0,1,1))
    for s in (-1,1):
        m.box(s*.30-.02,s*.30+.02,-1.18,1.18,.20,.44,'wood_worn_bench',r=(0,.55,1,.8))
        m.box(s*.27-.015,s*.27+.015,-1.12,1.12,.07,.14,'wood_worn_bench',r=(0,.55,1,.75))
    for d in (-1.18,1.18): m.box(-.32,.32,d-.02,d+.02,.20,.44,'wood_worn_bench',r=(0,.55,.35,.8))
    for d in (-.92,0,.92):
        m.box(-.26,.26,d-.075,d+.075,0,.44,'iron',scale=.5)
        m.box(-.31,.31,d-.11,d+.11,0,.035,'iron',scale=.4)
        for x in (-.24,.24): tube(m,(x,d,.03),'h',.016,.035,'steel',8)
    for d in (-.59,.59):
        pts=[(-.31,d,.49),(-.31,d,.67),(-.18,d,.735),(.18,d,.735),(.31,d,.67),(.31,d,.49)]
        for p,q in zip(pts,pts[1:]): rod(m,p,q,.014,'brushed',8)
    # a forgotten paperback and a coffee cup, because a bench is never just a bench
    m.box(.10,.24,-.86,-.65,.49,.525,'flat_worn_bench',r=(0,0,1,1))
    tube(m,(-.18,.72,.49),'h',.038,.115,'cream',12,r2=.047,cap=('car_dark',(0,0,1,1)))
    tube(m,(-.18,.72,.565),'h',.043,.035,'wood_worn_bench',12)
def paint():
    h,w=512,512; y,x=np.mgrid[:h,:w]
    grain=np.sin(y*2.2+18*noise(h,w,[(90,1)],2))*.5+.5
    a=np.array((.42,.29,.17),'f4')*(.72+.38*grain[...,None])*(.82+.18*noise(h,w,[(40,1),(6,.4)],3))[...,None]
    # pale polished places where people sit, three of them between the dividers
    for c in (.18,.50,.82):
        d=np.hypot((x/w-.5)*1.5,(y/h-c)*3.2)
        wear=np.clip(1-d,0,1)**1.6
        a=a*(1-wear[...,None]*.55)+np.array((.68,.55,.38),'f4')*wear[...,None]*.55
    a[:24]*=.72; a[-24:]*=.72
    book=np.tile(np.array((.12,.22,.38),'f4'),(128,128,1))
    pic=Image.fromarray((book*255).astype('u1')); d=ImageDraw.Draw(pic)
    d.text((14,24),'THE',font=font(20),fill=(230,225,205)); d.text((14,48),'LONG',font=font(27),fill=(230,225,205)); d.text((14,80),'RIDE',font=font(27),fill=(230,225,205))
    return {'wood_worn_bench':a,'flat_worn_bench':pic}
