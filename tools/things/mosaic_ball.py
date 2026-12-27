# A big mosaic of the falling ball in small glass squares, our own drawing.
FLOOR=False
def build(m):
    m.box(-2.55,2.55,-.09,0,.55,2.75,'iron',scale=.2)
    m.front(-.10,-2.42,2.42,.66,2.64,'shiny_mosaic_ball',(0,0,1,1),-1)
    for s in (-1.8,-.6,.6,1.8):
        rod(m,(s,-.05,2.82),(s,-.38,2.76),.011,'iron',7)
        tube(m,(s,-.40,2.70),'d',.055,.10,'car_dark',12)
    m.box(-.42,.42,-.13,-.08,.38,.54,'brushed',scale=.08)
    m.front(-.135,-.42,.42,.38,.54,'flat_mosaic_ball',(0,0,1,1),-1)
def paint():
    # draw small, blow up with jitter per tile
    s=Image.new('RGB',(256,128),(28,38,86)); q=ImageDraw.Draw(s); rng=np.random.default_rng(99)
    for i in range(160): x,y=rng.random()*256,rng.random()*70; q.point((x,y),fill=(240,230,190))
    for i in range(28):
        x=i*10-6; h=28+((i*37)%48); q.rectangle((x,128-h,x+8,128),fill=(52,66,120) if i%2 else (72,52,104))
        for k in range(10): q.rectangle((x+2+(k%2)*4,128-h+5+(k//2)*8,x+4+(k%2)*4,128-h+8+(k//2)*8),fill=(255,208,110)); q.point((x+2+(k%2)*4,128-h+5+(k//2)*8),fill=(255,208,110))
    q.rectangle((122,18,134,128),fill=(18,20,42)); q.line((128,0,128,128),fill=(210,200,170),width=1)
    for y in range(4,124,8): q.line((120,y,136,y+5),fill=(90,100,150),width=1)
    q.ellipse((104,8,152,56),fill=(240,190,70))
    for i in range(70):
        a=rng.random()*6.28; r=rng.random()**0.5*21; x=128+r*np.cos(a); y=32+r*np.sin(a)
        q.point((x,y),fill=[(255,240,180),(240,120,90),(130,200,240),(250,250,250)][i%4])
    for i in range(130):
        x=128+rng.normal(0,52); y=20+rng.random()**1.6*100
        q.point((x,y),fill=[(240,90,80),(250,200,80),(90,180,220),(240,240,230),(150,210,150)][i%5])
    q.text((128,104),'MIDNIGHT',font=font(13),fill=(250,220,150),anchor='ma')
    small=np.asarray(s,'f4')/255; big=np.repeat(np.repeat(small,4,0),4,1)
    jit=np.random.default_rng(3).normal(1,.09,(128,256,1)); big*=np.repeat(np.repeat(jit,4,0),4,1)
    big[::4]*=.62; big[:,::4]*=.62
    pic=Image.new('RGB',(512,128),(150,146,138)); p=ImageDraw.Draw(pic)
    p.text((256,22),'MIDNIGHT OVER THE SQUARE',font=font(30),fill=(38,36,34),anchor='ma')
    p.text((256,72),'glass mosaic, given by the riders',font=font(22,False),fill=(60,56,50),anchor='ma')
    return {'shiny_mosaic_ball':np.clip(big,0,1),'flat_mosaic_ball':np.asarray(pic,'f4')/255}
