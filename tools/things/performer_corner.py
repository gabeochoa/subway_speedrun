# A busker's corner between sets: amp, mic stand, open case and a stool.
def build(m):
    m.box(-.65,-.15,-.18,.18,0,.48,'flat_performer_corner',r=(0,0,.5,1))
    m.front(-.19,-.62,-.18,.04,.38,'flat_performer_corner',(.5,0,1,.7),-1)
    for i in range(5): tube(m,(-.56+i*.09,-.20,.43),'d',.018,.025,'cream',9)
    rod(m,(.05,.05,0),(.05,.05,1.55),.011,'iron',7)
    for a in range(3): rod(m,(.05,.05,.28),(.05+math.cos(a*2.1)*.32,.05+math.sin(a*2.1)*.32,0),.008,'iron',6)
    rod(m,(.05,.05,1.52),(-.12,-.18,1.66),.009,'iron',6)
    ball(m,(-.16,-.22,1.68),(.055,.07,.055),'car_dark',(0,0,.3,.3),10,8,wobble=.08,seed=2)
    # open case on floor
    m.box(.25,.95,-.42,-.05,0,.09,'car_dark',scale=.1)
    slab(m,V3((.25,-.05,.09)),(.70,0,0),(0,.22,.34),(0,.035,0),'soft_performer_corner',r=(0,0,1,1))
    for i in range(18): disc(m,(.34+(i*37)%52/100,-.36+(i*23)%24/100,.095),.022,'steel_performer_corner',(0,0,.4,.4),9)
    tube(m,(-.05,-.45,.48),'h',.17,.05,'soft_performer_corner',14,rr=(0,0,.5,.5))
    for a in range(4): rod(m,(-.05+math.cos(a*1.57+.7)*.12,-.45+math.sin(a*1.57+.7)*.12,.48),(-.05+math.cos(a*1.57+.7)*.17,-.45+math.sin(a*1.57+.7)*.17,0),.010,'iron',6)
    slab(m,V3((.55,.22,0)),(.48,0,0),(0,-.05,.62),(0,-.02,0),'flat_performer_corner',r=(.5,.7,1,1),faces={'f':(.5,.7,1,1)})
def paint():
    pic=Image.new('RGB',(512,256),(36,34,38)); q=ImageDraw.Draw(pic)
    q.rectangle((256,0,512,180),fill=(70,66,60))
    for x in range(260,512,8): q.line((x,0,x,180),fill=(42,40,38),width=3)
    for y in range(0,180,8): q.line((256,y,512,y),fill=(92,86,76),width=2)
    q.rectangle((256,180,512,256),fill=(246,240,224)); q.text((384,188),'THANK YOU',font=font(38),fill=(40,36,60),anchor='ma')
    s=np.full((128,128,3),(.42,.10,.20),'f4'); s*=(.7+.3*noise(128,128,[(16,1)],3))[...,None]
    g=np.full((128,128,3),(.72,.62,.34),'f4')
    return {'flat_performer_corner':np.asarray(pic,'f4')/255,'soft_performer_corner':s,'steel_performer_corner':g}
