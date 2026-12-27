# The emergency cabinet by the stairs, stretcher showing behind scratched glass.
def build(m):
    m.box(-1.05, 1.05, -.20, .02, .06, 1.72, 'red_steel', scale=.7)
    m.box(-1.08, 1.08, -.22, .04, 1.72, 1.79, 'iron', scale=.5)
    m.box(-1.08, 1.08, -.22, .04, 0, .08, 'iron', scale=.5)
    m.front(-.212, -.92, .92, .22, 1.28, 'flat_stretcher_cabinet', (0, .18, 1, 1), -1)
    m.front(-.212, -1.0, 1.0, 1.34, 1.66, 'flat_stretcher_cabinet', (0, 0, 1, .18), -1)
    for x in (-.96, 0, .96): m.box(x-.025, x+.025, -.23, -.19, .16, 1.70, 'iron', scale=.3)
    for h in (.16, 1.28): m.box(-1.0, 1.0, -.23, -.19, h, h+.05, 'iron', scale=.3)
    for x in (-.08, .08):
        rod(m, (x, -.28, .72), (x, -.28, .98), .014, 'brushed', 8)
        for h in (.72, .98): rod(m, (x, -.20, h), (x, -.28, h), .010, 'brushed', 7)
    for i in range(8):
        t=i/7; ball(m, (-.06+.12*t, -.30, .86-.07*math.sin(math.pi*t)), (.02,.008,.012), 'iron', (0,0,1,1), 7, 5)
    m.box(-.045, .045, -.34, -.29, .68, .80, 'brushed', scale=.2)
def paint():
    h, w = 512, 1024; a = np.tile(np.array((.10,.10,.105),'f4'),(h,w,1))
    pic = Image.fromarray((a*255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((0,0,w,92), fill=(158,32,26))
    d.rectangle((36,18,92,74), fill=(235,232,224)); d.rectangle((54,26,74,66), fill=(158,32,26)); d.rectangle((44,36,84,56), fill=(158,32,26))
    d.text((122,22),'EMERGENCY',font=font(52),fill=(245,242,235))
    d.text((560,34),'STRETCHER · FIRST AID',font=font(27),fill=(238,210,200))
    # the stretcher itself, orange canvas on poles, seen through glass
    d.rectangle((40,150,w-40,470), fill=(38,40,42))
    for y in (205, 355):
        d.line((70,y,w-70,y), fill=(150,150,145), width=13)
        for x in (70,w-70): d.line((x-28 if x<w/2 else x, y, x if x<w/2 else x+28, y), fill=(70,62,50), width=17)
    d.rectangle((120,205,w-120,355), fill=(196,96,38))
    for i in range(9): d.line((120+i*96,205,120+i*96,355), fill=(160,74,30), width=5)
    for x in (250,512,774): d.rectangle((x-18,196,x+18,366), fill=(42,42,44))
    d.rectangle((700,386,900,452), fill=(225,222,214)); d.rectangle((786,398,814,440), fill=(170,40,32)); d.rectangle((772,412,828,426), fill=(170,40,32))
    d.rectangle((90,392,300,452), fill=(52,64,54))
    r=np.random.default_rng(8)
    for i in range(130):  # scratches and grime on the glass
        x,y=int(r.integers(0,w)),int(r.integers(100,h)); d.line((x,y,x+int(r.integers(-70,71)),y+int(r.integers(-18,19))), fill=(150,155,150), width=1)
    for i in range(40):
        x=int(r.integers(0,w)); d.line((x,100,x+int(r.integers(-5,6)),100+int(r.integers(30,180))), fill=(70,68,60), width=4)
    return {'flat_stretcher_cabinet':pic}
