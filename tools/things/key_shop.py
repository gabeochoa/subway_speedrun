# A tiny key and watch repair window in the wall.
def build(m):
    m.box(-.85,.85,-.14,0,.15,2.45,'car_dark',scale=.1)
    m.front(-.15,-.85,.85,2.02,2.45,'glow_key_shop',(0,0,1,.22),-1)
    m.front(-.15,-.76,.76,.24,1.98,'glow_key_shop',(0,.22,1,1),-1)
    m.box(-.85,.85,-.30,-.10,.92,.98,'brushed',scale=.08)
    for x in (-.82,0,.82): m.box(x-.03,x+.03,-.18,-.11,.15,2.02,'brushed',scale=.06)
def paint():
    pic=Image.new('RGB',(512,512),(90,76,60)); q=ImageDraw.Draw(pic)
    q.rectangle((0,0,512,113),fill=(30,50,80)); q.text((256,22),'KEYS  ·  WATCHES',font=font(52),fill=(255,230,180),anchor='ma')
    q.rectangle((0,113,512,512),fill=(86,72,58))
    for r in range(4):
        for i in range(14):
            x=24+i*34; y=140+r*62
            q.line((x,y,x,y+34),fill=(210,180,100),width=5); q.ellipse((x-8,y,x+8,y+16),outline=(220,190,110),width=4); q.line((x,y+26,x+10,y+26),fill=(210,180,100),width=4)
    q.rectangle((0,400,512,512),fill=(60,50,42))
    for i in range(6):
        x=50+i*76; q.ellipse((x,420,x+52,480),fill=(240,240,240),outline=(180,160,100),width=6); q.line((x+26,450,x+26,430),fill=(30,30,36),width=4); q.line((x+26,450,x+42,458),fill=(30,30,36),width=4)
    return {'glow_key_shop':np.asarray(pic,'f4')/255}
