# A string of caged work bulbs. They hang a little unevenly, the way a cable sags.
def build(m):
    pts=[]
    for i in range(7):
        x=-2.76+i*.92; h=2.50-(.06 if i%2 else 0); pts.append((x,0,h+.16))
        tube(m,(x,0,h+.05),'h',.035,.11,'dark',10)
        ball(m,(x,0,h-.02),(.045,.045,.060),'glow_shed_bulbs',(0,0,1,1),10,8)
        for a in range(6):
            t=a*math.pi/3
            rod(m,(x+.035*math.cos(t),.035*math.sin(t),h+.08),(x+.085*math.cos(t),.085*math.sin(t),h-.04),.005,'dark',5)
            rod(m,(x+.085*math.cos(t),.085*math.sin(t),h-.04),(x+.045*math.cos(t),.045*math.sin(t),h-.13),.005,'dark',5)
        for hh,r in ((h-.04,.088),(h-.13,.048)):
            ring=[(x+r*math.cos(a*math.pi/6),r*math.sin(a*math.pi/6),hh) for a in range(13)]
            for a,b in zip(ring,ring[1:]): rod(m,a,b,.005,'dark',5)
    for a,b in zip(pts,pts[1:]):
        mid=((a[0]+b[0])/2,0,(a[2]+b[2])/2-.09); rod(m,a,mid,.008,'dark',6); rod(m,mid,b,.008,'dark',6)
    return []
FLOOR=False
def paint():
    return {'glow_shed_bulbs': np.ones((128,128,3),'f4')*np.array((1,.80,.52))}
