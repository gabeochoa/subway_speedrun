# A little record shop behind glass in the hall wall, records and guitars in the window.
# Our own name and every sleeve in the racks is one of ours.
def build(m):
    m.box(-2.4,2.4,-.16,0,0,2.78,'car_dark',scale=.35)
    m.front(-.165,-2.4,2.4,2.28,2.78,'glow_record_shop',(0,0,1,.25),-1)
    m.front(-.165,-2.28,1.05,.28,2.24,'glow_record_shop',(0,.25,.72,1),-1)
    m.front(-.165,1.22,2.28,.12,2.24,'glow_record_shop',(.72,.25,1,1),-1)
    for x in (-2.34,-1.18,0,1.12,1.18,2.32): m.box(x-.035,x+.035,-.20,-.14,0,2.28,'brushed',scale=.1)
    m.box(-2.4,2.4,-.20,-.13,2.24,2.30,'brushed',scale=.1)
    m.box(-2.4,2.4,-.22,-.10,0,.12,'brushed',scale=.1)
    rod(m,(1.30,-.24,1.05),(1.30,-.24,1.45),.014,'steel',8)
    # records leaning in the window sill, proud of the glass line as crates inside
    for i in range(7):
        x=-2.0+i*.42
        slab(m,V3((x,-.30,.14)),(.31,0,0),(.03,.06,.32),(0,-.015,0),'flat_record_shop',r=(i/8,0,i/8+.125,1),faces={'f':(i/8,0,i/8+.125,1)})
    m.box(-2.12,.92,-.34,-.17,0,.15,'wood',scale=.2)
    for s in (-1.9,-.6,.7):
        rod(m,(s,-.19,2.24),(s,-.34,2.16),.010,'iron',7)
        disc(m,(s,-.36,2.13),.075,'iron',(0,0,.2,.2),14,up=False)
def paint():
    W,H=1024,512; pic=Image.new('RGB',(W,H),(38,28,26)); q=ImageDraw.Draw(pic); rng=np.random.default_rng(41)
    # fascia
    q.rectangle((0,0,W,128),fill=(22,18,30))
    for i in range(42): q.ellipse((18+i*24,8,28+i*24,18),fill=(255,196,80)); q.ellipse((18+i*24,110,28+i*24,120),fill=(255,196,80))
    q.text((512,28),'NIGHT TRAIN  RECORDS',font=font(62),fill=(255,214,120),anchor='ma')
    q.text((512,94),'records  ·  guitars  ·  strings',font=font(24,False),fill=(220,190,220),anchor='ma')
    # interior: warm back wall, shelves of sleeves
    x0,x1,y0,y1=0,737,128,512
    q.rectangle((x0,y0,x1,y1),fill=(92,64,44))
    for y in range(y0,y1,18): q.line((x0,y,x1,y),fill=(78,52,36),width=2)
    cols=[(196,60,52),(230,170,60),(52,110,140),(76,140,90),(220,210,190),(150,70,130),(240,120,60),(40,44,70),(190,180,90)]
    names=['BLUE HOUR','THE TUNNEL','LAST CAR','CITY RAIN','NO SLEEP','BRASS','VELVET','UPTOWN','SIGNAL','SMOKE']
    for row,yy in enumerate((150,238,326)):
        q.rectangle((16,yy+72,520,yy+80),fill=(42,30,22))
        for i in range(11):
            x=20+i*45; c=cols[(i+row*3)%len(cols)]
            q.rectangle((x,yy,x+38,yy+72),fill=c); q.rectangle((x+4,yy+5,x+34,yy+40),fill=tuple(min(255,v+55) for v in c))
            q.ellipse((x+10,yy+10,x+28,yy+28),fill=(28,26,30)); q.ellipse((x+16,yy+16,x+22,yy+22),fill=c)
            q.text((x+19,yy+48),names[(i+row*2)%len(names)][:7],font=font(9),fill=(245,240,225),anchor='ma')
    # guitars hanging on the right of the window
    for i,(gx,c) in enumerate(((565,(170,70,36)),(645,(52,90,110)),(705,(214,160,84)))):
        q.line((gx,150,gx+10,270),fill=(70,46,28),width=10)
        q.rectangle((gx-6,140,gx+12,176),fill=(50,34,22))
        for f in range(8): q.line((gx-4+f,178+f*12,gx+8+f,178+f*12),fill=(210,200,180),width=2)
        q.ellipse((gx-38,262,gx+48,344),fill=c); q.ellipse((gx-28,322,gx+58,420),fill=c)
        q.ellipse((gx-8,300,gx+28,336),fill=(30,22,18)); q.rectangle((gx-4,354,gx+34,366),fill=(35,28,22))
        for s in range(4): q.line((gx+2+s*3,150,gx+6+s*4,360),fill=(230,225,210),width=1)
        q.rectangle((gx+28,386,gx+70,412),fill=(246,238,216)); q.text((gx+49,389),('$299','$449','$189')[i],font=font(17),fill=(40,34,28),anchor='ma')
    # bins and counter in front, with people-height clutter
    q.rectangle((10,424,535,512),fill=(58,40,28))
    for i in range(28):
        x=16+i*18; c=cols[i%len(cols)]; q.polygon([(x,512),(x+6,432+((i*7)%14)),(x+18,436+((i*5)%12)),(x+16,512)],fill=c)
    q.rectangle((548,430,737,512),fill=(44,36,34)); q.rectangle((570,398,660,430),fill=(30,30,34))
    q.ellipse((584,402,646,428),fill=(18,18,20)); q.ellipse((606,410,624,420),fill=(200,70,50))
    q.text((680,446),'WE BUY\nRECORDS',font=font(20),fill=(250,220,150),anchor='ma')
    for i in range(9): q.ellipse((50+i*78,132,74+i*78,146),fill=(255,224,150))
    # door glass
    q.rectangle((737,128,1024,512),fill=(66,48,36))
    q.rectangle((760,150,1000,430),fill=(110,82,58))
    for row,yy in enumerate((170,252,334)):
        q.rectangle((775,yy+62,990,yy+68),fill=(42,30,22))
        for i in range(5):
            x=782+i*42; c=cols[(i+row+2)%len(cols)]; q.rectangle((x,yy,x+34,yy+62),fill=c); q.ellipse((x+8,yy+8,x+26,yy+26),fill=(26,24,28))
    q.rectangle((800,196,962,252),fill=(246,240,224)); q.text((881,204),'OPEN',font=font(38),fill=(170,44,40),anchor='ma')
    q.text((881,438),'open every day  8 to midnight',font=font(17,False),fill=(240,226,200),anchor='ma')
    # glass streaks
    a=np.asarray(pic,'f4')/255; a[128:]=a[128:]*.78+.035
    a[128:]*=(.88+.12*noise(384,1024,[(60,1)],3))[...,None]
    # sleeves sheet
    sl=Image.new('RGB',(1024,256),(30,28,26)); s=ImageDraw.Draw(sl)
    for i in range(8):
        c=cols[i]; s.rectangle((i*128,0,i*128+128,256),fill=c)
        s.ellipse((i*128+24,28,i*128+104,108),fill=(24,22,26)); s.ellipse((i*128+52,56,i*128+76,80),fill=c)
        s.text((i*128+64,128),names[i],font=font(24),fill=(248,242,228),anchor='ma')
        s.text((i*128+64,180),'NIGHT TRAIN',font=font(15,False),fill=(230,220,200),anchor='ma')
    return {'glow_record_shop':a,'flat_record_shop':np.asarray(sl,'f4')/255}
