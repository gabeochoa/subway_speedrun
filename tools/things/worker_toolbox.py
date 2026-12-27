# A track worker's toolbox, gloves and hard hat left at the end of a platform.
def build(m):
    m.box(-.30,.30,-.15,.15,0,.24,'red_steel',scale=.45)
    m.box(-.31,.31,-.16,.16,.24,.29,'iron',scale=.4)
    pts=[(-.14,0,.29),(-.14,0,.39),(-.08,0,.43),(.08,0,.43),(.14,0,.39),(.14,0,.29)]
    for p,q in zip(pts,pts[1:]): rod(m,p,q,.013,'iron',8)
    for x in (-.18,.18):
        m.box(x-.035,x+.035,-.175,-.145,.18,.28,'brushed',scale=.2)
    m.front(-.156,-.20,.20,.06,.20,'flat_worker_toolbox',(0,0,1,1),-1)
    # hard hat beside it
    ball(m,(.48,-.08,.02),(.145,.16,.11),'flat_worker_hat',(0,0,1,1),16,8,flat=.55)
    disc(m,(.48,-.08,.018),.175,'flat_worker_hat',(0,0,1,1),18)
    m.box(.46,.50,-.22,.06,.10,.145,'flat_worker_hat',r=(0,0,1,1))
    # gloves dropped on top of each other
    for k,(x,d,a) in enumerate(((-.48,.16,.4),(-.42,.05,-.3))):
        ball(m,(x,d,.025+k*.025),(.085,.13,.028),'soft_worker_toolbox',(0,0,1,1),12,6,wobble=.12,seed=k+2,flat=.4)
        for i in range(4):
            rod(m,(x-.05+i*.033,d-.10,.035+k*.025),(x-.06+i*.04,d-.20,.025+k*.025),.013,'soft_worker_toolbox',6)
    # a wrench and a flashlight
    rod(m,(-.10,.34,.025),(.22,.42,.025),.013,'brushed',7)
    ball(m,(.25,.43,.025),(.045,.035,.014),'brushed',(0,0,1,1),10,6)
    tube(m,(-.42,-.30,.035),'x',.032,.17,'car_dark',11)
    tube(m,(-.25,-.30,.035),'x',.042,.035,'iron',11,cap=('glow_worker_toolbox',(0,0,1,1)))
def paint():
    h,w=128,256; a=np.tile(np.array((.55,.10,.08),'f4'),(h,w,1)); a*=(.68+.32*noise(h,w,[(40,1),(6,.5)],4))[...,None]
    pic=Image.fromarray((a*255).astype('u1')); d=ImageDraw.Draw(pic); d.text((54,42),'TRACK DEPT',font=font(30),fill=(232,226,210))
    return {'flat_worker_toolbox':pic,'flat_worker_hat':np.tile(np.array((.88,.66,.06),'f4'),(128,128,1))*(.72+.28*noise(128,128,[(30,1)],5))[...,None],
            'soft_worker_toolbox':np.tile(np.array((.38,.30,.20),'f4'),(128,128,1))*(.68+.32*noise(128,128,[(24,1),(5,.5)],6))[...,None],
            'glow_worker_toolbox':np.full((128,128,3),(.9,.88,.75),'f4')}
