# Steel railing across the back of a platform, with a staff gate in it.
def build(m):
    for x in np.linspace(-2.8,2.8,9):
        if abs(float(x))<.55: continue
        tube(m,(float(x),0,0),'h',.026,1.12,'iron',9)
        m.box(float(x)-.09,float(x)+.09,-.09,.09,0,.025,'iron',scale=.3)
    for a,b in ((-2.8,-.55),(.55,2.8)):
        for h in (1.10,.72,.34): rod(m,(a,0,h),(b,0,h),.020 if h>1 else .014,'iron',8)
        for x in np.linspace(a+.18,b-.18,12): rod(m,(float(x),0,.04),(float(x),0,1.08),.008,'iron',6)
    # gate, slightly ajar in its frame
    for x in (-.55,.55): tube(m,(x,0,0),'h',.032,1.18,'iron',9)
    for h in (.08,1.08): rod(m,(-.52,-.10,h),(.42,-.28,h),.017,'brushed',8)
    rod(m,(-.52,-.10,.08),(.42,-.28,1.08),.011,'brushed',7)
    for i in range(7):
        t=i/6; x=-.48+.86*t; d=-.11-.16*t; rod(m,(x,d,.08),(x,d,1.08),.008,'brushed',6)
    m.box(-.22,.22,-.24,-.20,.72,.96,'car_dark',scale=.3)
    m.front(-.245,-.20,.20,.74,.94,'flat_staff_railing',(0,0,1,1),-1)
def paint():
    h,w=128,256; a=np.tile(np.array((.78,.77,.72),'f4'),(h,w,1)); a*=(.76+.24*noise(h,w,[(40,1)],2))[...,None]
    pic=Image.fromarray((a*255).astype('u1')); d=ImageDraw.Draw(pic)
    d.text((42,18),'STAFF ONLY',font=font(34),fill=(35,35,32)); d.text((70,76),'KEEP GATE SHUT',font=font(20),fill=(90,86,76))
    return {'flat_staff_railing':pic}
