# A rolling rack of costumes on its way to a theater.
def build(m):
    for s in (-1,1):
        rod(m,(s*.85,0,.12),(s*.85,0,1.78),.016,'brushed',8)
        rod(m,(s*.85,-.30,.12),(s*.85,.30,.12),.013,'brushed',7)
        for d in (-.27,.27): tube(m,(s*.85,d,.06),'x',.065,.035,'prop_rubber',12)
    rod(m,(-.88,0,1.78),(.88,0,1.78),.015,'brushed',8)
    rng=np.random.default_rng(5)
    for i in range(13):
        x=-.76+i*.127; ln=.78+((i*37)%45)/100; w=.115
        rod(m,(x,0,1.78),(x,0,1.68),.005,'steel',5)
        slab(m,V3((x-w,-.035,1.68-ln)),(w*2,0,0),(.015*((i%3)-1),0,ln),(0,.07,0),'soft_costume_trolley',r=((i%6)/6,0,(i%6)/6+.16,1))
        if i%4==1: ball(m,(x,0,1.70),(.085,.055,.07),'soft_costume_trolley',((i%6)/6,0,(i%6)/6+.16,.4),9,7,wobble=.12,seed=i)
    slab(m,V3((-.95,-.20,1.25)),(.30,0,0),(0,0,.36),(0,-.01,0),'flat_costume_trolley',r=(0,0,1,1),faces={'f':(0,0,1,1)})
    m.box(-.55,-.05,-.22,.22,0,.28,'flat_costume_trolley',r=(0,.6,.4,1))
def paint():
    s=np.zeros((256,768,3),'f4'); cols=[(.62,.12,.24),(.12,.24,.52),(.85,.62,.16),(.20,.48,.38),(.78,.74,.70),(.38,.16,.48)]
    for i,c in enumerate(cols): s[:,i*128:(i+1)*128]=c
    s*=(.62+.38*np.abs(np.sin(np.arange(768)[None,:]*.35)))[...,None]
    s*=(.85+.15*noise(256,768,[(20,1)],3))[...,None]
    pic=Image.new('RGB',(512,256),(246,242,232)); q=ImageDraw.Draw(pic)
    q.text((256,30),'VELVET CITY',font=font(52),fill=(40,34,50),anchor='ma'); q.text((256,100),'act two  ·  wardrobe',font=font(34,False),fill=(90,84,80),anchor='ma')
    q.rectangle((0,154,512,256),fill=(120,96,70))
    return {'soft_costume_trolley':s[:,:512] if False else np.asarray(Image.fromarray((s*255).astype('u1')).resize((512,256)),'f4')/255,'flat_costume_trolley':np.asarray(pic,'f4')/255}
