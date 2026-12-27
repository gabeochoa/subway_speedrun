# Relay cases and a cable run on the tunnel wall.
FLOOR=False
def build(m):
    for x,w,h in ((-1.25,.72,1.05),(-.35,.58,.88),(.48,.82,1.12),(1.28,.48,.72)):
        m.box(x-w/2,x+w/2,-.20,0,.35,.35+h,'iron',scale=.55)
        m.front(-.208,x-w/2+.035,x+w/2-.035,.40,.30+h,'flat_signal_boxes',(0,0,1,1),-1)
        m.box(x-w/2-.025,x+w/2+.025,-.22,.02,.35+h,.40+h,'car_dark',scale=.4)
        for hh in (.55,.35+h-.18): m.box(x+w/2-.02,x+w/2+.025,-.16,-.08,hh,hh+.10,'car_dark',scale=.2)
        tube(m,(x-w/2+.09,-.24,.35+h/2),'d',.032,-.035,'brushed',10)
        for dx in (-.16,0,.16): tube(m,(x+dx,-.10,.35),'h',.018,-.55,'car_dark',7)
    for h,r in ((1.78,.035),(1.90,.026),(2.00,.020),(2.12,.030)):
        rod(m,(-2.6,-.10,h),(2.6,-.10,h),r,'car_dark',8)
    for x in np.linspace(-2.4,2.4,7):
        m.box(float(x)-.025,float(x)+.025,-.13,0,1.70,2.20,'iron',scale=.25)
        rod(m,(float(x),-.16,1.72),(float(x),-.16,2.18),.010,'iron',6)
    rod(m,(-2.6,-.06,.22),(2.6,-.06,.22),.024,'iron',8)
def paint():
    h,w=256,256; a=np.tile(np.array((.20,.21,.20),'f4'),(h,w,1)); a*=(.68+.32*noise(h,w,[(60,1),(8,.5)],12))[...,None]
    a[-46:]*=np.linspace(1,.4,46)[:,None,None]
    pic=Image.fromarray((a*255).astype('u1')); d=ImageDraw.Draw(pic)
    d.rectangle((8,8,w-9,h-9),outline=(28,29,28),width=5)
    d.rectangle((62,28,194,78),fill=(178,172,150)); d.text((82,40),'X-14 RLY',font=font(26),fill=(35,35,32))
    for i in range(7): d.line((34,205+i*6,222,205+i*6),fill=(18,19,18),width=3)
    r=np.random.default_rng(3)
    for i in range(50):
        x=int(r.integers(0,w)); d.line((x,0,x+int(r.integers(-5,6)),int(r.integers(30,170))),fill=(96,74,52),width=3)
    return {'flat_signal_boxes':pic}
