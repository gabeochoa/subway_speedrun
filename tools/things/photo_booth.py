# Four pictures for five dollars, a curtain and a stool.
def build(m):
    m.box(-.65,.65,-.42,.42,0,2.15,'flat_photo_booth',r=(.5,0,1,1))
    m.box(-.70,.70,-.47,.47,2.15,2.32,'car_dark',scale=.1)
    m.front(-.48,-.70,.70,2.15,2.32,'glow_photo_booth',(0,0,1,.2),-1)
    m.front(-.435,-.60,-.02,.25,2.05,'glow_photo_booth',(0,.2,.5,1),-1)
    # curtained opening right: dark + hanging cloth folds
    m.front(-.435,.08,.60,.12,2.05,'car_dark',(0,0,.2,.2),-1)
    for i in range(8):
        x=.10+i*.062; slab(m,V3((x,-.48-(i%2)*.035,.18)),(.07,(.035 if i%2 else -.035),0),(0,0,1.82),(0,-.008,0),'soft_photo_booth',r=(i/8,0,i/8+.125,1))
    tube(m,(.36,-.62,.46),'h',.16,.05,'soft_photo_booth',14,rr=(.5,0,1,.3))
    rod(m,(.36,-.62,0),(.36,-.62,.46),.020,'steel',8); disc(m,(.36,-.62,.015),.17,'iron',(0,0,.2,.2),16)
    slab(m,V3((-.18,-.46,1.18)),(.09,0,0),(0,-.06,.20),(0,-.004,0),'glow_photo_booth',r=(.5,.2,.68,.7),faces={'f':(.5,.2,.68,.7)})
def paint():
    pic=Image.new('RGB',(512,512),(30,30,54)); q=ImageDraw.Draw(pic)
    q.rectangle((0,0,512,102),fill=(180,36,60)); q.text((256,18),'PHOTOS',font=font(62),fill=(255,240,210),anchor='ma')
    q.rectangle((0,102,256,512),fill=(238,232,220)); q.text((128,118),'4 FOR $5',font=font(44),fill=(180,36,60),anchor='ma')
    for r in range(2):
        for c in range(2):
            x=24+c*112; y=180+r*150; q.rectangle((x,y,x+96,y+132),fill=(70,90,130) if (r+c)%2 else (200,140,90))
            q.ellipse((x+30,y+18,x+66,y+58),fill=(240,200,170)); q.polygon([(x+12,y+132),(x+30,y+72),(x+66,y+72),(x+84,y+132)],fill=(50,60,90) if (r+c)%2 else (170,50,70))
    q.rectangle((256,102,360,360),fill=(250,248,244))
    for i in range(4): q.rectangle((268,114+i*60,348,166+i*60),fill=(90,110,150)); q.ellipse((292,122+i*60,324,150+i*60),fill=(240,200,170))
    fl=np.zeros((256,512,3),'f4'); fl[:]=(.16,.30,.42); fl*=(.8+.2*noise(256,512,[(30,1)],4))[...,None]
    s=np.zeros((256,256,3),'f4'); s[:]=(.45,.10,.16); s*=(.65+.35*noise(256,256,[(18,1),(6,.5)],8))[...,None]
    return {'glow_photo_booth':np.asarray(pic,'f4')/255,'flat_photo_booth':fl,'soft_photo_booth':s}
