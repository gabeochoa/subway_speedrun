# A souvenir stall of our own shirts, hats and little skylines.
def build(m):
    m.box(-1.15,1.15,-.32,.32,0,.92,'flat_souvenir_stall',r=(0,.55,.5,1))
    m.box(-1.22,1.22,-.40,.40,.92,.98,'wood',scale=.12)
    for s in (-1,1): rod(m,(s*1.12,.28,0),(s*1.12,.28,2.18),.018,'iron',8)
    rod(m,(-1.12,.28,2.22),(1.12,.28,2.22),.014,'iron',8)
    for i in range(7):
        x=-.92+i*.31
        slab(m,V3((x-.13,.20,1.48)),(.26,0,0),(.01,0,.68),(0,.035,0),'glow_souvenir_stall',r=((i%4)/4,0,(i%4)/4+.25,.55),faces={'f':((i%4)/4,0,(i%4)/4+.25,.55)})
    for i in range(10):
        x=-1.0+i*.22; ball(m,(x,-.22,1.03),(.09,.09,.055),'soft_souvenir_stall',((i%5)/5,0,(i%5)/5+.2,1),10,7,flat=.3)
        disc(m,(x,-.34,1.00),.085,'soft_souvenir_stall',((i%5)/5,0,(i%5)/5+.2,1),12)
    for i in range(8): m.box(-.95+i*.24,-.80+i*.24,.02,.16,.98,1.20,'glow_souvenir_stall',r=(i*.12,.55,i*.12+.12,1))
    m.box(-.72,.72,-.36,-.32,2.16,2.40,'car_dark',scale=.08)
    m.front(-.365,-.72,.72,2.16,2.40,'flat_souvenir_stall',(.5,0,1,.55),-1)
def paint():
    pic=Image.new('RGB',(1024,512),(240,240,238)); q=ImageDraw.Draw(pic)
    cols=[(240,240,240),(30,40,80),(180,40,50),(40,120,110)]
    for i,c in enumerate(cols):
        x=i*256; q.rectangle((x,0,x+256,282),fill=c); fg=(30,40,80) if i==0 else (250,240,220)
        q.text((x+128,54),'NEW YORK',font=font(44),fill=fg,anchor='ma')
        for k in range(9): q.rectangle((x+28+k*22,220-((k*37)%70),x+44+k*22,220),fill=fg)
        q.ellipse((x+104,116,x+152,164),fill=(240,190,70))
    for i in range(8):
        x=i*128; q.rectangle((x,282,x+128,512),fill=(220,228,240))
        for k in range(6): q.rectangle((x+12+k*18,470-((k*43)%100),x+26+k*18,470),fill=(50,70,120))
        q.text((x+64,478),'42 ST',font=font(24),fill=(40,50,80),anchor='ma')
    fl=Image.new('RGB',(512,256),(50,60,90)); f=ImageDraw.Draw(fl)
    f.rectangle((256,0,512,140),fill=(180,36,60)); f.text((384,28),'SOUVENIRS',font=font(48),fill=(255,240,210),anchor='ma')
    s=np.zeros((128,512,3),'f4')
    for i,c in enumerate([(.1,.15,.4),(.7,.15,.2),(.1,.4,.35),(.9,.7,.2),(.25,.25,.3)]): s[:,i*102:(i+1)*102]=c
    return {'glow_souvenir_stall':np.asarray(pic,'f4')/255,'flat_souvenir_stall':np.asarray(fl,'f4')/255,'soft_souvenir_stall':s}
