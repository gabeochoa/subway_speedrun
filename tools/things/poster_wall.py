# A wall of our show posters in brass frames.
FLOOR=False
def build(m):
    for i in range(5):
        x=-2.2+i*1.1; m.box(x-.48,x+.48,-.07,0,.72,2.28,'steel_poster_wall',scale=.08)
        m.front(-.08,x-.42,x+.42,.80,2.20,'glow_poster_wall',(i*.2,0,i*.2+.2,1),-1)
def paint():
    shows=[('THE\nMIDNIGHT\nTRAIN',(34,40,90)),('VELVET\nCITY',(130,30,54)),('A SONG\nFOR JUNE',(24,96,90)),('THE LAST\nDANCE',(210,130,30)),('BRASS\nAND\nSMOKE',(50,50,60))]
    pic=Image.new('RGB',(1024,512),(20,20,30)); q=ImageDraw.Draw(pic)
    for i,(t,c) in enumerate(shows):
        x=i*205; q.rectangle((x,0,x+205,512),fill=c)
        for k in range(10): q.ellipse((x+16+k*18,24,x+26+k*18,34),fill=(255,220,140))
        q.ellipse((x+42,70,x+164,210),fill=(250,220,170)); q.ellipse((x+76,104,x+130,176),fill=c)
        q.multiline_text((x+103,240),t,font=font(42),fill=(250,240,220),anchor='ma',align='center')
        q.text((x+103,460),'42ND STREET',font=font(24),fill=(255,220,150),anchor='ma')
    return {'glow_poster_wall':np.asarray(pic,'f4')/255,'steel_poster_wall':np.full((128,128,3),(.68,.54,.28),'f4')}
