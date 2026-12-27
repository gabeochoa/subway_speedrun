# A wall of our show posters in brass cases: a stepped profile with mitred corners,
# glass in front, and light inside that falls off to the edges.
FLOOR=False
def build(m):
    for i in range(5):
        x=-2.2+i*1.1
        m.box(x-.48,x+.48,-.055,0,.72,2.28,'car_dark',scale=.4)  # back can
        m.front(-.065,x-.415,x+.415,.795,2.205,'glow_poster_wall',(i*.2,0,i*.2+.2,1),-1)
        # brass profile: outer bead, flat, inner bead, each side
        for inset, d0, w in ((0,-.105,.030),(.030,-.092,.026),(.056,-.102,.014)):
            a,b,h0,h1=x-.48+inset,x+.48-inset,.72+inset,2.28-inset
            m.box(a,a+w,d0,-.055,h0,h1,'steel_poster_wall',scale=.12); m.box(b-w,b,d0,-.055,h0,h1,'steel_poster_wall',scale=.12)
            m.box(a,b,d0,-.055,h0,h0+w,'steel_poster_wall',scale=.12); m.box(a,b,d0,-.055,h1-w,h1,'steel_poster_wall',scale=.12)
        for sx, sh in ((-1,-1),(-1,1),(1,-1),(1,1)):  # mitres: a diagonal bead across each corner
            cx, ch=x+sx*.445, 1.5+sh*.745
            rod(m,(cx-sx*.045,-.108,ch),(cx,-.108,ch-sh*.045),.007,'steel_poster_wall',n=6)
            rod(m,(x+sx*.46,-.112,1.5+sh*.76),(x+sx*.46,-.098,1.5+sh*.76),.008,'brushed',n=8)  # case screw
        m.front(-.082,x-.415,x+.415,.795,2.205,'glass',(0,0,1,1),-1)
        m.box(x+.43,x+.475,-.10,-.07,1.42,1.58,'brushed',scale=.1)  # lock
    return []
def paint():
    shows=[('THE\nMIDNIGHT\nTRAIN',(34,40,90)),('VELVET\nCITY',(130,30,54)),('A SONG\nFOR JUNE',(24,96,90)),('THE LAST\nDANCE',(210,130,30)),('BRASS\nAND\nSMOKE',(50,50,60))]
    pic=Image.new('RGB',(1600,800),(20,20,30)); q=ImageDraw.Draw(pic)
    for i,(t,c) in enumerate(shows):
        x=i*320; q.rectangle((x,0,x+320,800),fill=c)
        for k in range(12): q.ellipse((x+24+k*24,34,x+38+k*24,48),fill=(255,220,140))
        q.ellipse((x+64,104,x+256,326),fill=(250,220,170)); q.ellipse((x+118,158,x+202,272),fill=c)
        q.multiline_text((x+160,376),t,font=font(64),fill=(250,240,220),anchor='ma',align='center')
        q.text((x+160,716),'42ND STREET',font=font(36),fill=(255,220,150),anchor='ma')
    a=np.asarray(pic,'f4')/255
    y,x=np.mgrid[0:800,0:1600].astype('f4'); u=((x%320)/320-.5)*2; v=(y/800-.5)*2
    a*=(1.12-.38*np.clip(u*u*.7+v*v*.45,0,1))[...,None]  # backlight falling off to the edges
    brass=np.full((256,256,3),(.66,.52,.27),'f4'); brass*=(.72+.38*noise(256,256,[(40,1),(6,.6)],7))[..., None]
    return {'glow_poster_wall':np.clip(a,0,1),'steel_poster_wall':brass}
