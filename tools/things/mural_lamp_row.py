# Small lamps along the long mural, one of them out.
FLOOR=False
def build(m):
    rod(m,(-4.5,-.06,2.86),(4.5,-.06,2.86),.014,'iron',8)
    for i in range(10):
        x=-4.05+i*.9
        rod(m,(x,0,2.86),(x,-.06,2.86),.010,'iron',6)
        rod(m,(x,-.06,2.86),(x,-.42,2.78),.010,'iron',6)
        tube(m,(x,-.46,2.66),'d',.065,.13,'car_dark',14,r2=.045)
        if i!=6: disc(m,(x,-.40,2.68),.052,'glow_mural_lamp_row',(0,0,1,1),14,up=False)
def paint():
    a=np.full((128,128,3),(.98,.86,.62),'f4'); y,x=np.mgrid[0:128,0:128]; a*=np.clip(1.15-np.sqrt((x-64)**2+(y-64)**2)/90,.55,1)[...,None]
    return {'glow_mural_lamp_row':a}
