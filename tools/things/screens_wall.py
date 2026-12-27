# The wall of lit screens, one made-up drink running over every panel.
def build(m):
    m.box(-3.2,3.2,-.14,0,.35,2.75,'car_dark',scale=.3)
    for r in range(3):
        for c in range(6):
            x0=-3.05+c*1.03; h0=.48+r*.73
            m.front(-.155,x0,x0+.94,h0,h0+.64,'glow_screens_wall',(c/6,1-(r+1)/3,(c+1)/6,1-r/3),-1)
    for c in range(7): m.box(-3.10+c*1.03-.025,-3.10+c*1.03+.025,-.18,-.12,.35,2.75,'iron',scale=.08)
    for r in range(4): m.box(-3.2,3.2,-.18,-.12,.42+r*.73,.48+r*.73,'iron',scale=.08)
    m.box(-3.2,3.2,-.28,0,.28,.35,'brushed',scale=.1)
    rod(m,(2.8,-.05,.35),(3.35,-.05,.02),.012,'car_dark',7)
def paint():
    pic=Image.new('RGB',(1024,512),(18,60,120)); q=ImageDraw.Draw(pic)
    for y in range(512): q.line((0,y,1024,y),fill=(14+int(y*.08),50+int(y*.22),120+int(y*.18)))
    for i in range(26):
        x=i*42-60; q.polygon([(x,512),(x+190,0),(x+230,0),(x+40,512)],fill=(30,105,175))
    # skyline and a huge bottle across all panels
    rng=np.random.default_rng(7)
    for i in range(34):
        x=i*31; h=70+((i*47)%130); q.rectangle((x,512-h,x+26,512),fill=(12,28,58))
        for k in range(12): q.rectangle((x+4+(k%3)*7,512-h+12+(k//3)*24,x+8+(k%3)*7,512-h+20+(k//3)*24),fill=(255,214,120))
    q.rounded_rectangle((650,118,790,470),55,fill=(16,92,86)); q.rectangle((696,58,742,150),fill=(16,92,86)); q.rectangle((692,38,746,66),fill=(240,190,60))
    q.rectangle((650,252,790,392),fill=(246,240,220)); q.text((720,272),'FIZZ',font=font(62),fill=(170,36,44),anchor='ma')
    q.text((720,344),'cola',font=font(30,False),fill=(40,40,46),anchor='ma')
    q.polygon([(672,470),(706,120),(726,120),(700,470)],fill=(120,200,190))
    for i in range(90):
        x,y=rng.random()*1024,rng.random()*430; r=3+rng.random()*10; q.ellipse((x,y,x+r,y+r),outline=(190,230,255),width=2)
    q.text((72,78),'THE CITY',font=font(92),fill=(255,255,255))
    q.text((72,176),'NEVER',font=font(92),fill=(255,214,90))
    q.text((72,274),'SLEEPS',font=font(92),fill=(255,255,255))
    q.rectangle((76,392,420,448),fill=(170,36,44)); q.text((248,400),'DRINK FIZZ',font=font(38),fill=(255,255,255),anchor='ma')
    return {'glow_screens_wall':np.asarray(pic,'f4')/255}
