# Standpipes on an end wall: risers, red hand wheels, gauges and a chained cap.
FLOOR = False
def wheel(m, x, h, r):
    for i in range(18):
        a, b = 2*math.pi*i/18, 2*math.pi*(i+1)/18
        rod(m, (x+r*math.cos(a), -.34, h+r*math.sin(a)), (x+r*math.cos(b), -.34, h+r*math.sin(b)), .016, 'red_steel', 7)
    for i in range(5):
        a = 2*math.pi*i/5 + .4; rod(m, (x, -.34, h), (x+r*math.cos(a), -.34, h+r*math.sin(a)), .011, 'red_steel', 6)
    tube(m, (x, -.38, h), 'd', .045, .10, 'iron', 10)
def build(m):
    for x, r in ((-1.05,.075),(-.62,.055),(.05,.085),(.72,.060),(1.12,.045)):
        tube(m, (x, -.14, -.05), 'h', r, 3.15, 'iron', 13)
        for h in (.35, 1.55, 2.65): tube(m, (x, -.14, h), 'h', r+.028, .10, 'steel', 13)
        for h in (.75, 2.15):
            m.box(x-.05, x+.05, -.14, 0, h, h+.06, 'iron', scale=.25)  # wall strap
    rod(m, (-1.05, -.14, 2.42), (1.12, -.14, 2.42), .052, 'iron', 11)
    rod(m, (-.62, -.14, .48), (.72, -.14, .48), .042, 'iron', 10)
    for x, h, r in ((-1.05,1.18,.24),(.05,1.32,.28),(.72,1.08,.20)):
        tube(m, (x, -.14, h), 'd', .055, -.20, 'iron', 11); wheel(m, x, h, r)
    for x, h in ((-.62,1.85),(.38,2.02)):
        tube(m, (x, -.14, h-.22), 'h', .014, .22, 'brushed', 7)
        tube(m, (x, -.20, h), 'd', .115, -.045, 'brushed', 18)
        n=18; ring=[(x+.1*math.cos(2*math.pi*i/n), -.248, h+.1*math.sin(2*math.pi*i/n)) for i in range(n)]
        for i in range(n):
            a,b=ring[i],ring[(i+1)%n]
            def uv(p): return (((p[0]-x)/.1+1)/2, 1-((p[2]-h)/.1+1)/2)
            m.poly([(x,-.248,h),a,b], 'flat_pipe_wheels', [uv((x,0,h)),uv(a),uv(b)])
    # capped outlet with its chain
    tube(m, (1.12, -.14, .92), 'd', .075, -.18, 'iron', 12)
    tube(m, (1.12, -.32, .92), 'd', .095, -.07, 'brushed', 12)
    pts=[(1.12+.22*math.sin(t*2.4), -.36, .92-.42*t) for t in np.linspace(0,1,11)]
    for p in pts: ball(m, p, (.022,.009,.014), 'iron', (0,0,1,1), 7, 5)
    m.box(-.28, .20, -.035, -.015, 2.62, 2.84, 'car_dark', scale=.3)
def paint():
    import math
    h=w=256; a=np.tile(np.array((.82,.80,.74),'f4'),(h,w,1)); a*=(.76+.24*noise(h,w,[(60,1),(10,.4)],5))[...,None]
    pic=Image.fromarray((a*255).astype('u1')); d=ImageDraw.Draw(pic); c=128
    d.ellipse((6,6,249,249),outline=(40,40,38),width=8)
    for i in range(21):
        ang=math.radians(-220+i*13); r0=92 if i%5 else 80
        d.line((c+r0*math.sin(ang),c-r0*math.cos(ang),c+108*math.sin(ang),c-108*math.cos(ang)),fill=(35,35,32),width=5 if i%5==0 else 2)
    d.text((92,164),'WATER',font=font(24),fill=(70,68,60))
    ang=math.radians(38); d.line((c,c,c+92*math.sin(ang),c-92*math.cos(ang)),fill=(165,35,25),width=7)
    d.ellipse((c-12,c-12,c+12,c+12),fill=(35,35,32))
    return {'flat_pipe_wheels':pic}
