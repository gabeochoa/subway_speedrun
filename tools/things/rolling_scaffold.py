# A rolling scaffold parked in the corridor, brakes on, paint and a tube still on the deck.
def build(m):
    Y=(0,0,.5,1)
    for x in (-.85,.85):
        for d in (-.34,.34):
            rod(m,(x,d,.14),(x,d,1.86),.020,'flat_rolling_scaffold',9,rr=Y)
            tube(m,(x,d,.09),'x',.09,.04,'prop_rubber',14)
            m.box(x-.035,x+.035,d-.035,d+.035,.14,.20,'steel',scale=.1)
        for h in (.45,1.05,1.65): rod(m,(x,-.34,h),(x,.34,h),.013,'flat_rolling_scaffold',7,rr=Y)
        for i in range(5): rod(m,(x,-.30,.30+i*.30),(x,.30,.30+i*.30),.009,'flat_rolling_scaffold',6,rr=Y) if x<0 else None
    for d in (-.34,.34):
        for h in (.45,1.65,1.86): rod(m,(-.85,d,h),(.85,d,h),.014,'flat_rolling_scaffold',8,rr=Y)
        rod(m,(-.85,d,.45),(.85,d,1.65),.009,'flat_rolling_scaffold',6,rr=Y)
        rod(m,(-.85,d,1.65),(.85,d,.45),.009,'flat_rolling_scaffold',6,rr=Y)
    for d in (-.24,-.08,.08,.24): m.box(-.88,.88,d-.07,d+.07,1.66,1.71,'wood',r=(0,0,1,1))
    tube(m,(-.45,-.12,1.71),'h',.085,.16,'flat_rolling_scaffold',16,rr=(.5,0,.75,.5))
    disc(m,(-.45,-.12,1.875),.082,'cream',(0,0,1,1),16)
    slab(m,V3((-.28,-.18,1.73)),(.22,.03,0),(0,0,.018),(-.02,.09,0),'wood',r=(0,0,.5,.5))
    tube(m,(-.75,.18,1.76),'x',.016,1.5,'cream',10)
    ball(m,(.55,.10,1.78),(.18,.11,.06),'soft_rolling_scaffold',(0,0,1,1),11,7,wobble=.16,seed=6,flat=.45)
    slab(m,V3((-.30,-.40,.72)),(.60,0,0),(0,0,.42),(0,-.010,0),'flat_rolling_scaffold',r=(.5,.5,1,1),faces={'f':(.5,.5,1,1)})
def paint():
    pic=Image.new('RGB',(512,256),(226,178,30)); q=ImageDraw.Draw(pic)
    rng=np.random.default_rng(157)
    for i in range(260): x,y=rng.random()*256,rng.random()*256; q.line((x,y,x+rng.normal(0,18),y+rng.normal(0,8)),fill=(170,140,60) if rng.random()<.6 else (240,240,238),width=3)
    q.rectangle((256,0,384,128),fill=(230,232,234)); q.rectangle((256,36,384,92),fill=(36,80,70)); q.text((320,50),'WHITE',font=font(26),fill=(250,250,250),anchor='ma')
    q.rectangle((256,128,512,256),fill=(240,196,30)); q.rectangle((256,128,512,168),fill=(28,28,32))
    q.text((384,134),'WORK AREA',font=font(30),fill=(250,250,250),anchor='ma'); q.text((384,188),'watch your head',font=font(28),fill=(28,28,32),anchor='ma')
    s=np.full((128,128,3),(.72,.70,.66),'f4'); s*=(.7+.3*noise(128,128,[(24,1)],8))[...,None]
    return {'flat_rolling_scaffold':np.asarray(pic,'f4')/255,'soft_rolling_scaffold':s}
