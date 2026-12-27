# Sandbags stacked against a wet patch of wall, with water still coming through.
def build(m):
    r=np.random.default_rng(6)
    for row in range(5):
        n=5-(row>2)
        for i in range(n):
            x=-.95+i*.48+(row%2)*.20+r.uniform(-.03,.03)
            ball(m,(x,-.22-r.uniform(0,.08),.13+row*.20),(.27,.18,.13),'soft_sandbag_wall',(0,0,1,1),13,7,wobble=.10,seed=row*10+i,flat=.45)
    for i in range(3):
        ball(m,(-.65+i*.62,-.58,.10),(.27,.18,.12),'soft_sandbag_wall',(0,0,1,1),13,7,wobble=.12,seed=40+i,flat=.45)
    m.front(-.012,-1.35,1.35,0,2.5,'decal_sandbag_wall',(0,0,1,1),-1)
    m.top(.006,-1.25,1.25,-1.15,-.05,'wet_sandbag_wall',(0,0,1,1))
def paint():
    a=np.tile(np.array((.45,.42,.32),'f4'),(256,256,1)); a*=(.66+.34*noise(256,256,[(44,1),(7,.6),(3,.4)],8))[...,None]
    h,w=512,512; y,x=np.mgrid[:h,:w]
    damp=np.zeros((h,w,4),'f4'); damp[..., :3]=np.array((.16,.13,.09))
    blob=np.exp(-(((x/w-.5)/.34)**2+((y/h-.62)/.48)**2))
    damp[...,3]=np.clip(blob*(.45+.55*noise(h,w,[(70,1),(16,.5)],3))+.35*(y/h)**3,0,.88)
    wet=np.zeros((256,512,4),'f4'); wet[..., :3]=.035
    yy,xx=np.mgrid[:256,:512]; e=np.hypot((xx/512-.5)*1.7,(yy/256-.45)*1.4)+.3*(noise(256,512,[(70,1)],4)-.5)
    wet[...,3]=np.clip((.85-e)/.12,0,1)*.75
    wet[..., :3]+= (np.exp(-((xx/512-.55)/.08)**2)*.16)[...,None]
    return {'soft_sandbag_wall':a,'decal_sandbag_wall':damp,'wet_sandbag_wall':wet}
