# A pretzel cart waits at the foot of the stairs, umbrella folded.
def build(m):
    m.box(-.75,.75,-.38,.38,.42,1.12,'brushed',scale=.16)
    m.front(-.39,-.75,.75,.48,1.06,'flat_pretzel_cart_down',(0,.35,1,1),-1)
    m.box(-.80,.80,-.43,.43,1.12,1.18,'steel',scale=.1)
    # glass case
    m.box(-.72,.18,-.34,.30,1.18,1.62,'car_dark',scale=.1)
    m.front(-.35,-.72,.18,1.22,1.58,'glow_pretzel_cart_down',(0,0,.7,1),-1)
    for x in (-.72,-.27,.18): m.box(x-.02,x+.02,-.37,-.31,1.18,1.64,'brushed',scale=.06)
    tube(m,(.48,.05,1.18),'h',.17,.30,'brushed',16)
    for i in range(5): tube(m,(.32+i*.08,-.28,1.18),'h',.030,.13,'flat_pretzel_cart_down',9,rr=(i*.12,0,i*.12+.1,.3))
    for s in (-1,1):
        tube(m,(s*.62,0,.22),'d',.22,.05,'prop_rubber',18); disc(m,(s*.62,-.03,.22),.07,'steel',(0,0,.2,.2),12,up=False)
        rod(m,(s*.75,.38,.95),(s*.92,.62,1.05),.014,'steel',7)
    rod(m,(-.92,.62,1.05),(.92,.62,1.05),.014,'steel',7)
    # folded umbrella leaning
    rod(m,(-.55,.30,1.10),(-.30,.38,2.55),.014,'wood',7)
    tube(m,(-.38,.36,1.72),'h',.10,.78,'soft_pretzel_cart_down',12,rr=(0,0,1,1),r2=.025)
    m.box(.55,.95,.30,.62,0,.42,'wood',scale=.12)
def paint():
    pic=Image.new('RGB',(512,256),(240,190,120)); q=ImageDraw.Draw(pic)
    q.rectangle((0,0,512,256),fill=(92,58,34))
    for r in range(3):
        for i in range(6):
            x=24+i*62; y=18+r*76
            q.ellipse((x,y,x+50,y+52),outline=(196,124,58),width=13)
            q.line((x+8,y+44,x+42,y+10),fill=(196,124,58),width=10); q.line((x+42,y+44,x+8,y+10),fill=(180,108,48),width=10)
            for k in range(10): q.point((x+8+(k*13)%36,y+8+(k*17)%36),fill=(250,240,220))
    fl=Image.new('RGB',(512,256),(230,226,218)); f=ImageDraw.Draw(fl)
    for i,c in enumerate([(190,50,40),(240,200,80),(90,140,70),(240,240,240),(60,80,140)]): f.rectangle((i*61,0,i*61+61,90),fill=c)
    f.rectangle((0,90,512,256),fill=(180,36,44)); f.text((256,104),'HOT PRETZELS',font=font(58),fill=(255,240,200),anchor='ma')
    f.text((256,182),'nuts  ·  coffee  ·  cold drinks',font=font(30,False),fill=(255,225,190),anchor='ma')
    s=Image.new('RGB',(256,256),(240,190,50)); d=ImageDraw.Draw(s)
    for x in range(0,256,64): d.rectangle((x,0,x+30,256),fill=(36,70,130))
    a=np.asarray(s,'f4')/255; a*=(.75+.25*noise(256,256,[(24,1)],6))[...,None]
    return {'glow_pretzel_cart_down':np.asarray(pic,'f4')/255,'flat_pretzel_cart_down':np.asarray(fl,'f4')/255,'soft_pretzel_cart_down':a}
