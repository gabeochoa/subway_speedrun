# Stacked steel crowd fences along the wall, saved for the big night.
def build(m):
    for k in range(6):
        d=-.08-k*.075; tilt=k*.012
        for h in (.18,.62,1.08): rod(m,(-1.15,d+tilt*(h),h),(1.15,d+tilt*h,h),.016,'brushed',8)
        for i in range(15):
            x=-1.08+i*.154; rod(m,(x,d,.18),(x,d+tilt*1.08,1.08),.009,'brushed',6)
        for s in (-1,1):
            rod(m,(s*1.15,d,0),(s*1.15,d+tilt*1.08,1.12),.018,'brushed',8)
            if k in (0,5): m.box(s*1.15-.04,s*1.15+.04,d-.34,d+.12,0,.035,'iron',scale=.08)
    rod(m,(-.25,-.58,1.10),(-.25,0,1.10),.008,'car_dark',6)
    slab(m,V3((.25,-.62,.72)),(.34,0,0),(0,0,.22),(0,-.008,0),'flat_crowd_fences',r=(0,0,1,1),faces={'f':(0,0,1,1)})
def paint():
    pic=Image.new('RGB',(512,256),(246,240,224)); q=ImageDraw.Draw(pic)
    q.text((256,34),'DEC 31',font=font(72),fill=(30,30,36),anchor='ma'); q.text((256,128),'do not move',font=font(42),fill=(180,44,40),anchor='ma')
    return {'flat_crowd_fences':np.asarray(pic,'f4')/255}
