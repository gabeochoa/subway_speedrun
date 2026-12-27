# A length of rubber edge strip and the steel lip trains have scratched bright.
FLOOR=False
def build(m):
    # x across from the edge, d along the platform. One piece is 4.5 m.
    m.box(0,.16,-2.25,2.25,-.035,.012,'prop_rubber',scale=.5)
    m.box(-.035,0,-2.25,2.25,-.10,.006,'brushed',scale=.4)
    m.top(.014,.01,.15,-2.25,2.25,'decal_platform_edge',(0,0,1,1))
    for d in (-2.0,-1.0,0,1.0,2.0): tube(m,(.08,d,.012),'h',.018,.008,'iron',8)
def paint():
    h,w=512,64; a=np.zeros((h,w,4),'f4')
    r=np.random.default_rng(12)
    for i in range(500):
        y=int(r.integers(0,h)); x=int(r.integers(0,w)); ln=int(r.integers(4,60))
        a[y:min(h,y+ln),x:x+2,:3]=np.array((.62,.60,.55)); a[y:min(h,y+ln),x:x+2,3]=r.uniform(.25,.8)
    a[...,3]=np.maximum(a[...,3], (noise(h,w,[(40,1)],3)>.78)*.35)
    a[...,:3]=np.maximum(a[...,:3],.35)
    return {'decal_platform_edge':a}
