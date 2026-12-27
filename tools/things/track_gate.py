# Yellow gate and steel steps down to the track at the end of a platform.
def build(m):
    Y='flat_track_gate'
    # steps descend toward +d, from platform level to the bed
    for i in range(7):
        h=-.14-i*.145; d=.18+i*.27
        m.box(-.46,.46,d,d+.30,h-.035,h,'iron',scale=.45)
        for x in (-.42,.42): m.box(x-.025,x+.025,d+.02,d+.28,h-.16,h,'iron',scale=.25)
    for x in (-.50,.50):
        rod(m,(x,-.05,.95),(x,2.05,-.18),.024,Y,8)
        rod(m,(x,-.05,.50),(x,2.05,-.62),.016,Y,7)
        for d,h in ((-.05,0),(.65,-.38),(1.35,-.75),(2.05,-1.12)): rod(m,(x,d,h),(x,d,h+.95 if d<0 else h+.94),.020,Y,7)
    # gate across the top, chained shut
    for x in (-.50,.50): tube(m,(x,-.08,0),'h',.028,1.08,Y,9)
    for h in (.08,.58,1.04): rod(m,(-.50,-.08,h),(.50,-.08,h),.018,Y,8)
    for i in range(9):
        x=-.42+i*.105; rod(m,(x,-.08,.08),(x,-.08,1.04),.009,Y,6)
    rod(m,(-.50,-.08,.08),(.50,-.08,1.04),.011,Y,7)
    m.box(-.24,.24,-.135,-.11,.68,.92,'car_dark',scale=.3)
    m.front(-.14,-.22,.22,.70,.90,'flat_track_gate_sign',(0,0,1,1),-1)
    for i in range(8):
        t=i/7; ball(m,(.38+.14*t,-.16,.62-.08*math.sin(math.pi*t)),(.02,.008,.012),'iron',(0,0,1,1),7,5)
    m.box(.46,.55,-.20,-.14,.44,.56,'brushed',scale=.2)
def paint():
    a=np.tile(np.array((.82,.62,.07),'f4'),(128,128,1)); a*=(.70+.30*noise(128,128,[(36,1),(7,.5)],3))[...,None]
    h,w=128,256; s=np.tile(np.array((.82,.80,.74),'f4'),(h,w,1)); s*=(.76+.24*noise(h,w,[(50,1)],4))[...,None]
    pic=Image.fromarray((s*255).astype('u1')); d=ImageDraw.Draw(pic)
    d.rectangle((0,0,w,42),fill=(170,34,28)); d.text((58,6),'DANGER',font=font(30),fill=(245,242,235))
    d.text((34,56),'DO NOT ENTER',font=font(28),fill=(35,35,32)); d.text((62,92),'TRACK AREA',font=font(20),fill=(80,78,70))
    return {'flat_track_gate':a,'flat_track_gate_sign':pic}
