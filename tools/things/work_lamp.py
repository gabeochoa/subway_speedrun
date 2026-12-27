# A work lamp on a tripod, fed by orange cords looped along the ceiling.
def build(m):
    for i in range(3):
        a=2*math.pi*i/3+.5
        rod(m,(0,0,1.05),(.52*math.cos(a),.52*math.sin(a),0),.016,'iron',8)
        ball(m,(.52*math.cos(a),.52*math.sin(a),.015),(.045,.045,.02),'car_dark',(0,0,1,1),8,5)
    tube(m,(0,0,.55),'h',.022,1.05,'iron',9)
    m.box(-.42,.42,-.04,.04,1.58,1.64,'iron',scale=.3)
    for x in (-.26,.26):
        m.box(x-.17,x+.17,-.10,.08,1.30,1.60,'car_dark',scale=.35)
        m.front(-.108,x-.145,x+.145,1.34,1.56,'glow_work_lamp_tall',(0,0,1,1),-1)
        for i in range(5): rod(m,(x-.15+i*.075,-.13,1.31),(x-.15+i*.075,-.13,1.59),.005,'iron',5)
        rod(m,(x,0,1.60),(x,0,1.64),.012,'iron',6)
    # orange cord: up to the ceiling, then looped away along it
    pts=[(.18,.06,1.58),(.34,.20,2.15),(.30,.28,2.88)]
    for i in range(1,25):
        t=i/24; pts.append((.30+5.4*t,.28+.15*math.sin(t*9),2.88-.34*abs(math.sin(t*math.pi*3.5))))
    for p,q in zip(pts,pts[1:]): rod(m,p,q,.013,'flat_work_lamp',7)
    for t in (0,.285,.57,.855):
        x=.30+5.4*t; rod(m,(x,.28,2.88),(x,.28,3.34),.006,'car_dark',5)
    # and a coil on the floor
    for k in range(3):
        n=20
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; r=.30-k*.055
            rod(m,(-.72+r*math.cos(a),.42+r*math.sin(a)*.75,.025+k*.035),(-.72+r*math.cos(b),.42+r*math.sin(b)*.75,.025+k*.035),.013,'flat_work_lamp',6)
def paint():
    return {'glow_work_lamp_tall':np.full((128,128,3),(.98,.90,.70),'f4'),
            'flat_work_lamp':np.tile(np.array((.82,.36,.05),'f4'),(128,128,1))*(.72+.28*noise(128,128,[(30,1)],4))[...,None]}
