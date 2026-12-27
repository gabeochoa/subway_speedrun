# A juice bar in the passage wall, oranges stacked in the window.

def build(m):
    m.box(-1.75,1.75,-.16,0,0,2.72,'car_dark',scale=.3)
    m.front(-.165,-1.75,1.75,2.24,2.72,'glow_juice_bar',(0,0,1,.22),-1)
    m.front(-.165,-1.64,.72,.14,2.20,'glow_juice_bar',(0,.22,.68,1),-1)
    m.front(-.165,.86,1.64,.10,2.20,'glow_juice_bar',(.68,.22,1,1),-1)
    for x in (-1.70,-.5,.78,1.68): m.box(x-.035,x+.035,-.20,-.13,0,2.24,'brushed',scale=.08)
    m.box(-1.75,1.75,-.20,-.12,2.20,2.26,'brushed',scale=.08)
    m.box(-1.75,1.75,-.22,-.08,0,.11,'brushed',scale=.08)
    rod(m,(.94,-.24,1.02),(.94,-.24,1.42),.013,'steel',8)
    m.box(-1.5,.5,-.46,-.16,.82,.90,'brushed',scale=.1)
    for i in range(9): ball(m,(-1.35+i*.22,-.32,.97),(.075,.075,.075),'flat_juice_bar',(0,0,.2,1),10,7)


def paint():
    pic=Image.new('RGB',(1024,512),(240,220,190)); q=ImageDraw.Draw(pic)
    q.rectangle((0,0,1024,113),fill=(24,96,64)); q.text((512,18),'GREEN LIGHT  JUICE',font=font(64),fill=(255,240,200),anchor='ma')
    q.rectangle((0,113,1024,512),fill=(88,78,60))
    q.rectangle((30,140,500,250),fill=(34,42,40))
    for i,t in enumerate(['ORANGE  6','GREEN  7','CARROT  6','BERRY  8']): q.text((58,152+i*24),t,font=font(22),fill=(240,235,200))
    for r,yy in enumerate((286,360)):
        q.rectangle((20,yy+54,660,yy+62),fill=(90,70,50))
        for i in range(16):
            x=34+i*39; c=[(240,140,40),(120,190,70),(210,60,70),(250,200,70)][(i+r)%4]
            q.ellipse((x,yy,x+34,yy+52),fill=c); q.line((x+17,yy,x+22,yy-10),fill=(50,90,40),width=4)
    q.rectangle((0,430,700,512),fill=(170,180,178))
    for i in range(6):
        x=70+i*100; q.polygon([(x,512),(x+12,438),(x+54,438),(x+64,512)],fill=[(240,150,50),(130,200,90),(220,90,90)][i%3]); q.line((x+34,440,x+52,402),fill=(200,50,50),width=6)
    q.rectangle((696,113,1024,512),fill=(76,68,54)); q.rectangle((730,150,990,430),fill=(96,86,68))
    q.rectangle((790,210,930,268),fill=(250,246,232)); q.text((860,220),'OPEN',font=font(38),fill=(24,96,64),anchor='ma')
    a=np.asarray(pic,'f4')/255; a[113:]*=.86
    o=np.full((128,128,3),(.92,.52,.12),'f4'); o*=(.8+.2*noise(128,128,[(8,1)],2))[...,None]
    return {'glow_juice_bar':a,'flat_juice_bar':o}
