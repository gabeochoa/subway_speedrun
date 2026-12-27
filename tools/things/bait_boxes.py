# Black bait boxes along the wall base, chained, because the rats are a fact of the place.
def build(m):
    for x in (-1.5, 0, 1.5):
        m.box(x-.16,x+.16,-.24,-.02,0,.13,'flat_bait_boxes',r=(0,0,.5,1))
        slab(m,V3((x-.16,-.24,.13)),(.32,0,0),(0,.22,.045),(0,0,.018),'flat_bait_boxes',r=(0,0,.5,1))
        for s in (-1,1): ball(m,(x+s*.16,-.13,.065),(.012,.055,.052),'car_dark',(0,0,1,1),10,7)
        m.top(.178,x-.09,x+.09,-.20,-.06,'flat_bait_boxes',(.5,0,1,1))
        # chain to a wall eye
        pts=[(x+.14,-.06,.10),(x+.22,-.03,.06),(x+.26,-.01,.14),(x+.24,0,.24)]
        for a,b in zip(pts,pts[1:]):
            for k in range(4):
                t=k/4; ball(m,tuple(a[j]+(b[j]-a[j])*t for j in range(3)),(.009,.005,.013),'steel',(0,0,1,1),6,4)
        tube(m,(x+.24,0,.26),'d',.018,-.02,'steel',10)
def paint():
    pic=Image.new('RGB',(512,128),(34,36,38)); q=ImageDraw.Draw(pic)
    rng=np.random.default_rng(151)
    for i in range(160): x,y=rng.random()*256,rng.random()*128; q.line((x,y,x+rng.normal(0,18),y+rng.normal(0,6)),fill=(58,62,66),width=2)
    q.rectangle((256,0,512,128),fill=(240,200,40)); q.text((384,18),'CAUTION',font=font(34),fill=(28,28,30),anchor='ma')
    q.text((384,70),'do not move',font=font(24),fill=(28,28,30),anchor='ma')
    return {'flat_bait_boxes':np.asarray(pic,'f4')/255}
