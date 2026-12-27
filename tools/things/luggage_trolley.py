# A bus terminal luggage trolley loaded and left by the passage wall.
def build(m):
    m.box(-.55,.55,-.34,.34,.18,.24,'brushed',scale=.1)
    for s in (-1,1):
        for d in (-.30,.30):
            rod(m,(s*.52,d,.2),(s*.52,d,1.25),.014,'brushed',8); tube(m,(s*.48,d,.09),'x',.09,.04,'prop_rubber',12)
        rod(m,(s*.52,-.30,1.25),(s*.52,.30,1.25),.012,'brushed',7)
    rod(m,(-.52,.30,1.25),(.52,.30,1.25),.012,'brushed',7)
    cases=[(-.48,.02,.24,.46,.58,.28,0),(.02,.48,.24,.42,.56,.26,1),(-.38,.10,.82,.40,.48,.24,2),(.12,.44,.80,.34,.42,.22,3)]
    for x0,x1,h,w,hh,dd,c in cases:
        m.box(x0,x1,-dd/2,dd/2,h,h+hh,'soft_luggage_trolley',r=(c/4,0,c/4+.25,1))
        rod(m,((x0+x1)/2-.12,0,h+hh),((x0+x1)/2-.12,0,h+hh+.07),.010,'car_dark',6)
        rod(m,((x0+x1)/2-.12,0,h+hh+.07),((x0+x1)/2+.12,0,h+hh+.07),.010,'car_dark',6)
        rod(m,((x0+x1)/2+.12,0,h+hh+.07),((x0+x1)/2+.12,0,h+hh),.010,'car_dark',6)
    ball(m,(.05,0,1.32),(.26,.15,.11),'soft_luggage_trolley',(.5,0,.75,1),12,8,wobble=.12,seed=7,flat=.35)
    slab(m,V3((-.62,-.1,.75)),(.02,0,0),(0,.22,.30),(-.01,0,0),'flat_luggage_trolley',r=(0,0,1,1))
def paint():
    s=np.zeros((256,512,3),'f4')
    for i,c in enumerate([(.16,.22,.42),(.55,.14,.18),(.18,.38,.36),(.62,.50,.36)]): s[:,i*128:(i+1)*128]=c
    s*=(.72+.28*noise(256,512,[(18,1),(6,.5)],4))[...,None]; s[118:138]*=.55
    pic=Image.new('RGB',(256,256),(246,242,230)); q=ImageDraw.Draw(pic); q.text((128,60),'BUS',font=font(64),fill=(30,50,110),anchor='ma'); q.text((128,140),'TERMINAL',font=font(36),fill=(60,60,66),anchor='ma')
    return {'soft_luggage_trolley':s,'flat_luggage_trolley':np.asarray(pic,'f4')/255}
