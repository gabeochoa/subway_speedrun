# Yellow and black stripes where there is no room to stand in the tunnel.
FLOOR=False
def build(m):
    m.front(-.015,-2.4,2.4,-.55,1.55,'flat_clearance_stripes',(0,0,1,1),-1)
def paint():
    h,w=256,512; y,x=np.mgrid[:h,:w]
    stripe=(((x+y*1.4)//64)%2).astype('f4')
    a=np.where(stripe[...,None]>0,np.array((.78,.60,.07)),np.array((.045,.045,.045))).astype('f4')
    a*=(.58+.42*noise(h,w,[(70,1),(12,.5),(4,.3)],17))[...,None]
    a[-70:]*=np.linspace(1,.35,70)[:,None,None]
    r=np.random.default_rng(9)
    pic=Image.fromarray((np.clip(a,0,1)*255).astype('u1')); d=ImageDraw.Draw(pic)
    for i in range(240):
        x0,y0=int(r.integers(0,w)),int(r.integers(0,h)); s=int(r.integers(2,14))
        d.ellipse((x0-s,y0-s//2,x0+s,y0+s//2),fill=(52,50,46))
    return {'flat_clearance_stripes':pic}
