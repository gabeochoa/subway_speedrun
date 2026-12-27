# A cart of fluorescent tubes, the long ones, with a ladder of dead tubes going back.
def build(m):
    # flat cart, end frames, casters
    m.box(-.95, .95, -.32, .32, .22, .27, 'flat_tube_cart', r=(.5,0,1,1))
    for x, d in ((-.82,-.26),(-.82,.26),(.82,-.26),(.82,.26)):
        m.box(x-.04,x+.04,d-.04,d+.04,.13,.23,'steel',scale=.12)
        rod(m,(x,d-.035,.075),(x,d+.035,.075),.075,'prop_rubber',14)
    for s in (-1,1):
        for d in (-.30,.30): rod(m,(s*.92,d,.27),(s*.92,d,1.02),.016,'flat_tube_cart',8,rr=(.5,0,1,1))
        rod(m,(s*.92,-.30,1.02),(s*.92,.30,1.02),.016,'flat_tube_cart',8,rr=(.5,0,1,1))
        rod(m,(s*.92,-.30,.62),(s*.92,.30,.62),.011,'flat_tube_cart',7,rr=(.5,0,1,1))
    rod(m,(-1.06,-.30,.92),(-.92,-.30,1.02),.014,'steel',8); rod(m,(-1.06,.30,.92),(-.92,.30,1.02),.014,'steel',8)
    rod(m,(-1.06,-.30,.92),(-1.06,.30,.92),.016,'prop_rubber',8)
    # long boxes of new tubes, one open with tubes showing
    for i,(d,h) in enumerate(((-.18,.27),(.02,.27),(.20,.27),(-.08,.43),(.12,.43),(-.16,.59))):
        m.box(-.88,.88,d-.085,d+.085,h,h+.15,'flat_tube_cart',r=(0,0,.5,1))
    for i in range(7):
        d = -.22 + i*.022; tube(m,(-.92,d,.79),'x',.016,1.84,'glow_tube_cart',10)
        for s in (-1,1): tube(m,(s*.92,d,.79),'x',.017,s*.035,'brushed',10)
    m.box(-.88,.88,-.26,-.10,.71,.76,'flat_tube_cart',r=(0,0,.5,1))
    # dead tubes taped in a bundle on top, grey at the ends
    for i in range(6):
        d=.14+(i%3)*.04; h=.78+(i//3)*.045; tube(m,(-.80,d,h),'x',.017,1.66,'flat_tube_cart',10,rr=(.5,.5,.75,1))
    for x in (-.55,.35): tube(m,(x,.18,.80),'x',.075,.05,'car_dark',14)
def paint():
    pic=Image.new('RGB',(512,256),(226,222,214)); q=ImageDraw.Draw(pic)
    q.rectangle((0,60,256,180),fill=(30,90,170)); q.text((128,82),'COOL WHITE',font=font(34),fill=(250,250,252),anchor='ma')
    q.text((128,130),'48 in  ·  30 tubes',font=font(22),fill=(210,232,250),anchor='ma')
    for i in range(14): q.rectangle((20+i*5,200,23+i*5,240),fill=(50,50,54))
    q.rectangle((256,0,512,128),fill=(70,78,86)); q.rectangle((256,128,384,256),fill=(188,192,190))
    a=np.asarray(pic,'f4')/255; a*=(.88+.12*noise(256,512,[(80,1)],67))[...,None]
    return {'flat_tube_cart':a,'glow_tube_cart':np.full((128,128,3),(.92,.95,.96),'f4')}
