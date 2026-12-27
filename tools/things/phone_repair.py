# A phone repair shop with the shutter half down and a paper sign in the door.

def build(m):
    m.box(-1.75,1.75,-.16,0,0,2.72,'car_dark',scale=.3)
    m.front(-.165,-1.75,1.75,2.24,2.72,'glow_phone_repair',(0,0,1,.22),-1)
    m.front(-.165,-1.64,.72,.14,2.20,'glow_phone_repair',(0,.22,.68,1),-1)
    m.front(-.165,.86,1.64,.10,2.20,'glow_phone_repair',(.68,.22,1,1),-1)
    for x in (-1.70,-.5,.78,1.68): m.box(x-.035,x+.035,-.20,-.13,0,2.24,'brushed',scale=.08)
    m.box(-1.75,1.75,-.20,-.12,2.20,2.26,'brushed',scale=.08)
    m.box(-1.75,1.75,-.22,-.08,0,.11,'brushed',scale=.08)
    rod(m,(.94,-.24,1.02),(.94,-.24,1.42),.013,'steel',8)
    for i in range(13): m.box(-1.68,.78,-.24,-.19,1.28+i*.075,1.35+i*.075,'brushed',scale=.06)
    m.box(-1.68,.78,-.26,-.18,1.22,1.30,'iron',scale=.08)


def paint():
    pic=Image.new('RGB',(1024,512),(210,216,224)); q=ImageDraw.Draw(pic)
    q.rectangle((0,0,1024,113),fill=(18,70,150)); q.text((512,14),'SCREEN  FIX  EXPRESS',font=font(60),fill=(255,255,255),anchor='ma')
    q.text((512,80),'cracked screens  ·  batteries  ·  while you wait',font=font(22,False),fill=(200,220,250),anchor='ma')
    q.rectangle((0,113,1024,512),fill=(74,82,96))
    for r,yy in enumerate((150,250,350)):
        q.rectangle((24,yy+78,670,yy+86),fill=(90,100,112))
        for i in range(12):
            x=36+i*53; q.rounded_rectangle((x,yy,x+38,yy+78),7,fill=(24,26,32)); q.rectangle((x+4,yy+7,x+34,yy+66),fill=[(90,160,220),(240,150,90),(130,210,170),(210,120,190)][(i+r)%4])
            q.ellipse((x+15,yy+68,x+23,yy+76),fill=(180,190,200))
    q.rectangle((0,452,700,512),fill=(70,78,90))
    q.rectangle((696,113,1024,512),fill=(66,74,88)); q.rectangle((730,150,990,430),fill=(86,94,108))
    q.rectangle((780,230,944,350),fill=(250,248,240)); q.text((862,244),'BACK IN',font=font(34),fill=(30,30,36),anchor='ma'); q.text((862,286),'10 MIN',font=font(42),fill=(190,50,44),anchor='ma')
    a=np.asarray(pic,'f4')/255; a[113:]*=.82
    return {'glow_phone_repair':a}
