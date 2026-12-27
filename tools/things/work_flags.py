# A flagman's lantern and flags left by the track.
def build(m):
    tube(m,(0,0,-1.15),'h',.020,1.55,'iron',8)
    m.box(-.14,.14,-.14,.14,-1.15,-1.08,'iron',scale=.35)
    # lantern hanging from an arm
    rod(m,(0,0,.38),(0,-.34,.42),.013,'iron',7)
    rod(m,(0,-.34,.42),(0,-.34,.30),.007,'iron',6)
    tube(m,(0,-.34,-.02),'h',.105,.06,'iron',14)
    tube(m,(0,-.34,.24),'h',.09,.06,'iron',14)
    ball(m,(0,-.34,.11),(.085,.085,.13),'glow_work_flags',(0,0,1,1),14,9)
    for i in range(6):
        a=2*math.pi*i/6; rod(m,(.105*math.cos(a),-.34+.105*math.sin(a),-.02),(.09*math.cos(a),-.34+.09*math.sin(a),.28),.006,'iron',5)
    # red and yellow flags in a tube at the base
    tube(m,(.22,.08,-1.15),'h',.055,.62,'iron',10)
    for k,(mat,lean) in enumerate((('flat_work_flags_red',-.16),('flat_work_flags_yellow',.10),('flat_work_flags_red',.28))):
        x=.22+lean*.35; rod(m,(.22,.08,-.70),(x,.02,.34),.009,'wood',7)
        secs=[]
        for i in range(7):
            t=i/6; wave=.055*math.sin(t*5+k*2)
            secs.append([(x+.44*t,.02+wave,.34-.04*t),(x+.44*t,.02+wave*1.4,.335-.27*(1-.12*t))])
        for p,q in zip(secs,secs[1:]):
            pts=[p[0],q[0],q[1],p[1]]; m.poly(pts,mat,[(0,0),(.2,0),(.2,.3),(0,.3)]); m.poly(pts[::-1],mat,[(0,0),(.2,0),(.2,.3),(0,.3)])
    m.box(-.34,-.08,-.10,.16,-1.15,-.92,'iron',scale=.35)  # battery box
def paint():
    out={'glow_work_flags':np.full((128,128,3),(.95,.42,.08),'f4')}
    for n,c in (('red',(.62,.07,.05)),('yellow',(.85,.62,.06))):
        a=np.tile(np.array(c,'f4'),(128,128,1)); a*=(.66+.34*noise(128,128,[(44,1),(8,.4)],6))[...,None]; out[f'flat_work_flags_{n}']=a
    return out
