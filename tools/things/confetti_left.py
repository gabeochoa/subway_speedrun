# Last year's confetti, still in the corners.
def build(m):
    m.top(.007,-2.2,2.2,-1.0,.15,'decal_confetti_left',(0,0,1,1)); return []
def paint():
    p=Image.new('RGBA',(512,256),(0,0,0,0)); q=ImageDraw.Draw(p); rng=np.random.default_rng(31)
    cols=[(220,70,80,230),(250,200,80,230),(90,170,220,220),(240,240,230,220),(150,210,150,220),(210,140,220,220)]
    for i in range(900):
        # dense at wall (top) and corners
        x=rng.random()*512; y=256-(rng.random()**2.2)*240 if rng.random()<.75 else rng.random()*256
        if abs(x-256)>200: y=max(y-50,0)
        w=3+rng.random()*7; a=rng.random()*3.14
        q.line((x,y,x+w*np.cos(a),y+w*np.sin(a)),fill=cols[i%6],width=2)
    for i in range(40): x,y=rng.random()*512,200+rng.random()*50; q.ellipse((x,y,x+26,y+7),fill=(34,34,38,60))
    return {'decal_confetti_left':p}
