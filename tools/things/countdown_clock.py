# A countdown clock for the big night on the hall wall.
FLOOR=False
def build(m):
    m.box(-1.25,1.25,-.13,0,1.42,2.42,'car_dark',scale=.1)
    m.front(-.14,-1.18,1.18,1.49,2.35,'glow_countdown_clock',(0,0,1,1),-1)
    for s in (-1,1): rod(m,(s*1.05,0,2.42),(s*1.05,0,2.75),.012,'iron',7)
    for i in range(12): ball(m,(-1.12+i*.20,-.16,2.45),(.026,.026,.026),'glow_countdown_clock',(.45,0,.55,.15),8,6)
def paint():
    pic=Image.new('RGB',(1024,512),(14,16,34)); q=ImageDraw.Draw(pic)
    q.text((512,22),'UNTIL MIDNIGHT',font=font(52),fill=(255,214,120),anchor='ma')
    for i,(n,t) in enumerate([('04','DAYS'),('11','HOURS'),('07','MINUTES')]):
        x=92+i*300; q.rounded_rectangle((x,104,x+240,286),14,fill=(8,10,20),outline=(90,100,160),width=4)
        q.text((x+120,122),n,font=font(132),fill=(255,84,70),anchor='ma'); q.text((x+120,306),t,font=font(34),fill=(210,218,240),anchor='ma')
    return {'glow_countdown_clock':np.asarray(pic,'f4')/255}
