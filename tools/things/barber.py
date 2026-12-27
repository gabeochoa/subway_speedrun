# A barber in the wall, pole turning by the door and chairs inside.

def build(m):
    m.box(-1.75,1.75,-.16,0,0,2.72,'car_dark',scale=.3)
    m.front(-.165,-1.75,1.75,2.24,2.72,'glow_barber',(0,0,1,.22),-1)
    m.front(-.165,-1.64,.72,.14,2.20,'glow_barber',(0,.22,.68,1),-1)
    m.front(-.165,.86,1.64,.10,2.20,'glow_barber',(.68,.22,1,1),-1)
    for x in (-1.70,-.5,.78,1.68): m.box(x-.035,x+.035,-.20,-.13,0,2.24,'brushed',scale=.08)
    m.box(-1.75,1.75,-.20,-.12,2.20,2.26,'brushed',scale=.08)
    m.box(-1.75,1.75,-.22,-.08,0,.11,'brushed',scale=.08)
    rod(m,(.94,-.24,1.02),(.94,-.24,1.42),.013,'steel',8)
    rod(m,(1.92,-.28,1.25),(1.92,-.28,2.25),.018,'iron',8)
    rod(m,(1.75,-.28,2.18),(1.92,-.28,2.18),.011,'iron',7)
    tube(m,(1.92,-.28,1.42),'h',.085,.68,'flat_barber',18)


def paint():
    pic=Image.new('RGB',(1024,512),(220,210,190)); q=ImageDraw.Draw(pic)
    q.rectangle((0,0,1024,113),fill=(30,34,54)); q.text((512,20),'FORTY SECOND  BARBER',font=font(58),fill=(246,230,190),anchor='ma')
    q.rectangle((0,113,1024,512),fill=(92,84,72))
    for y in range(430,512,20):
        for x in range(0,700,40): q.rectangle((x+((y//20)%2)*20,y,x+20+((y//20)%2)*20,y+20),fill=(40,40,46))
    for i in range(3):
        x=70+i*200; q.rounded_rectangle((x,140,x+130,330),18,fill=(150,180,190)); q.rounded_rectangle((x+10,150,x+120,320),14,fill=(190,214,220))
        q.rectangle((x-8,330,x+142,356),fill=(80,60,44))
        for k in range(6): q.rectangle((x+12+k*20,306,x+24+k*20,332),fill=[(180,60,50),(50,90,130),(240,230,210)][k%3])
        q.rectangle((x+18,372,x+112,404),fill=(110,36,38)); q.rectangle((x+18,404,x+40,470),fill=(110,36,38))
        q.rectangle((x+58,404,x+70,478),fill=(160,160,166)); q.ellipse((x+22,474,x+106,492),fill=(140,140,146))
    q.rectangle((696,113,1024,512),fill=(80,74,64)); q.rectangle((730,150,990,430),fill=(100,94,82))
    q.rectangle((770,180,950,320),fill=(246,242,230))
    for i,t in enumerate(['CUT  25','SHAVE  20','BEARD  15','WALK IN']): q.text((860,192+i*32),t,font=font(28),fill=(36,36,42),anchor='ma')
    a=np.asarray(pic,'f4')/255; a[113:]*=.88
    p=Image.new('RGB',(256,256),(245,245,245)); d=ImageDraw.Draw(p)
    for i in range(-4,10): d.polygon([(i*48,256),(i*48+90,0),(i*48+114,0),(i*48+24,256)],fill=(180,36,44) if i%2 else (34,54,130))
    return {'glow_barber':a,'flat_barber':np.asarray(p,'f4')/255}
