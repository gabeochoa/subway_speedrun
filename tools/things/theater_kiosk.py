# A small booth with our show posters and a hand-painted board for today.
def build(m):
    m.box(-1.15,1.15,-.35,.35,0,.12,'iron',scale=.1)
    m.box(-1.05,1.05,-.28,.28,.12,1.05,'flat_theater_kiosk',r=(0,.5,.5,1))
    m.box(-1.18,1.18,-.42,.42,1.05,1.12,'wood',scale=.15)
    for s in (-1,1):
        for d in (-.34,.34): rod(m,(s*1.10,d,.1),(s*1.10,d,2.35),.022,'iron',8)
    slab(m,V3((-1.25,-.52,2.38)),(2.5,0,0),(0,.62,.22),(0,0,.045),'flat_theater_kiosk',r=(.5,.5,1,1))
    slab(m,V3((-1.25,.52,2.38)),(2.5,0,0),(0,-.62,.22),(0,0,.045),'flat_theater_kiosk',r=(.5,.5,1,1))
    m.box(-.85,.85,-.38,-.34,2.02,2.34,'car_dark',scale=.1)
    m.front(-.385,-.85,.85,2.02,2.34,'glow_theater_kiosk',(0,0,1,.25),-1)
    for i in range(4):
        x=-.96+i*.52; m.front(-.30,x,x+.44,.20,.98,'glow_theater_kiosk',(i*.25,.25,i*.25+.25,1),-1)
    # today board leaning
    slab(m,V3((1.28,-.55,0)),(.62,.12,0),(-.06,0,.92),(0,-.03,0),'flat_theater_kiosk',r=(0,0,.5,.5),faces={'f':(0,0,.5,.5)})
    for i in range(14): ball(m,(-1.05+i*.16,-.45,2.40),(.028,.028,.028),'glow_theater_kiosk',(.45,0,.55,.2),8,6)
def paint():
    shows=[('THE\nMIDNIGHT\nTRAIN',(34,40,90),(250,210,110)),('VELVET\nCITY',(130,30,54),(250,226,200)),('A SONG\nFOR\nJUNE',(24,96,90),(240,250,230)),('THE\nLAST\nDANCE',(210,130,30),(40,30,40))]
    pic=Image.new('RGB',(1024,512),(30,26,40)); q=ImageDraw.Draw(pic)
    q.rectangle((0,0,1024,128),fill=(28,24,48)); q.text((512,24),'SHOWS  TONIGHT',font=font(68),fill=(255,214,120),anchor='ma')
    for i,(t,c,fg) in enumerate(shows):
        x=i*256; q.rectangle((x,128,x+256,512),fill=c)
        for k in range(12): q.ellipse((x+20+k*18,150,x+30+k*18,160),fill=(255,220,140))
        q.ellipse((x+58,190,x+198,310),fill=fg); q.ellipse((x+98,220,x+158,280),fill=c)
        q.multiline_text((x+128,322),t,font=font(40),fill=fg,anchor='ma',align='center',spacing=2)
    fl=Image.new('RGB',(512,512),(70,54,42)); f=ImageDraw.Draw(fl)
    f.rectangle((0,0,256,256),fill=(36,40,44)); f.text((128,14),'TODAY',font=font(48),fill=(250,220,140),anchor='ma')
    for i,t in enumerate(['2:00  JUNE','3:00  VELVET','7:30  TRAIN','8:00  DANCE','half price','at the booth']): f.text((128,76+i*28),t,font=font(24),fill=(240,240,235),anchor='ma')
    f.rectangle((0,256,256,512),fill=(58,44,64)); f.rectangle((256,256,512,512),fill=(150,36,48))
    for x in range(256,512,42): f.rectangle((x,256,x+20,512),fill=(240,230,210))
    return {'glow_theater_kiosk':np.asarray(pic,'f4')/255,'flat_theater_kiosk':np.asarray(fl,'f4')/255}
