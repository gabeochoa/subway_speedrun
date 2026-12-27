# A shoe shine stand with two chairs, brushes in a row and polish tins open.
def build(m):
    # raised platform, two chairs, footrests in brass, the box of trade in front
    m.box(-1.05, 1.05, -.10, .62, 0, .22, 'wood_shoe_shine', r=(0, 0, .5, 1))
    m.box(-1.10, 1.10, -.14, .66, .22, .26, 'wood_shoe_shine', r=(0, 0, .5, 1))
    for x in (-.52, .52):
        m.box(x - .30, x + .30, .18, .58, .68, .76, 'soft_shoe_shine', r=(0, 0, .5, 1))
        slab(m, V3((x - .30, .56, .72)), (.60, 0, 0), (0, .10, .62), (0, .07, 0), 'soft_shoe_shine', r=(0, 0, .5, 1))
        for s in (-1, 1):
            m.box(x + s*.30 - .035, x + s*.30 + .035, .14, .62, .92, .98, 'wood_shoe_shine', r=(0,0,.5,1))
            rod(m, (x + s*.30, .18, .26), (x + s*.30, .18, .94), .020, 'wood_shoe_shine', 8, rr=(0,0,.5,1))
            rod(m, (x + s*.30, .58, .26), (x + s*.30, .64, 1.28), .020, 'wood_shoe_shine', 8, rr=(0,0,.5,1))
        # footrests
        for s in (-1, 1):
            rod(m, (x + s*.16, -.02, .26), (x + s*.16, -.06, .52), .014, 'iron', 8)
            slab(m, V3((x + s*.16 - .07, -.20, .50)), (.14, 0, 0), (0, .24, .07), (0, 0, .018), 'steel_shoe_shine', r=(0,0,1,1))
    m.box(-.42, .42, -.52, -.18, 0, .34, 'wood_shoe_shine', r=(.5, 0, 1, 1))
    for i in range(6):
        x = -.34 + i * .13; tube(m, (x, -.42, .34), 'h', .042, .028, 'flat_shoe_shine', 14, rr=(i*.12,0,i*.12+.12,.5))
    for i in range(5):
        x = -.30 + i * .15
        m.box(x - .025, x + .025, -.34, -.20, .36, .40, 'wood', scale=.12)
        ball(m, (x, -.27, .355), (.028, .075, .018), 'soft_shoe_shine', (.5,0,1,.5), 8, 6, wobble=.2, seed=i)
    ball(m, (.62, -.34, .06), (.20, .12, .06), 'soft_shoe_shine', (.5,.5,1,1), 11, 7, wobble=.18, seed=8, flat=.5)
    # sign overhead and a stool
    for s in (-1, 1): rod(m, (s*1.02, .60, .26), (s*1.02, .60, 1.92), .016, 'iron', 8)
    m.box(-.72, .72, .56, .62, 1.62, 1.94, 'car_dark', scale=.4)
    m.front(.552, -.72, .72, 1.62, 1.94, 'flat_shoe_shine', (0, .5, 1, 1), -1)
    tube(m, (-.72, -.34, .34), 'h', .17, .04, 'soft_shoe_shine', 16, rr=(0,0,.5,1))
    for a in range(4): rod(m, (-.72+math.cos(a*1.57+.7)*.12, -.34+math.sin(a*1.57+.7)*.12, .34), (-.72+math.cos(a*1.57+.7)*.16, -.34+math.sin(a*1.57+.7)*.16, 0), .011, 'iron', 7)
def paint():
    wood = np.zeros((256,512,3),'f4'); wood[:] = (.36,.25,.16); wood[:,256:] = (.26,.18,.12)
    wood *= (.72+.28*np.sin(np.arange(512)[None,:]*.6+noise(256,512,[(40,1)],4)*6)**2)[...,None]
    s = np.zeros((256,512,3),'f4'); s[:,:256]=(.30,.10,.10); s[128:,256:]=(.78,.74,.68); s[:128,256:]=(.20,.16,.12)
    s *= (.74+.26*noise(256,512,[(30,1),(7,.6)],9))[...,None]
    pic = Image.new('RGB',(512,256),(30,30,36)); q=ImageDraw.Draw(pic)
    cols=((30,30,34),(90,54,34),(140,40,36),(60,46,38),(170,130,80),(44,60,80))
    for i,c in enumerate(cols): q.rectangle((int(i*61),0,int(i*61+61),128),fill=c); q.text((i*61+30,48),'WAX',font=font(18),fill=(240,230,210),anchor='ma')
    q.rectangle((0,128,512,256),fill=(24,26,34)); q.text((256,146),'SHOE SHINE',font=font(58),fill=(246,220,170),anchor='ma')
    q.text((256,216),'since 1987',font=font(24,False),fill=(200,190,170),anchor='ma')
    brass=np.full((128,128,3),(.68,.56,.30),'f4'); brass*=(.76+.24*noise(128,128,[(24,1)],4))[...,None]
    return {'wood_shoe_shine':wood,'soft_shoe_shine':s,'flat_shoe_shine':np.asarray(pic,'f4')/255,'steel_shoe_shine':brass}
