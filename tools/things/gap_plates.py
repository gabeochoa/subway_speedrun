# One sliding plate from the curved 4 5 6 platform, and its clank.
FLOOR=False
def build(m):
    m.box(0,.92,-1.22,1.22,-.035,.018,'iron',scale=.6)
    m.top(.020,.02,.90,-1.20,1.20,'flat_gap_plates',(0,0,1,1))
    m.box(.88,.96,-1.22,1.22,-.07,.012,'brushed',scale=.4)
    for d in (-1.05,-.35,.35,1.05): tube(m,(.12,d,.018),'h',.022,.010,'car_dark',8)
def paint():
    h,w=512,192; a=np.tile(np.array((.30,.31,.30),'f4'),(h,w,1)); a*=(.66+.34*noise(h,w,[(50,1),(8,.5)],5))[...,None]
    pic=Image.fromarray((a*255).astype('u1')); d=ImageDraw.Draw(pic)
    for y in range(18,h,34):
        for x in range(16,w-8,28): d.ellipse((x-7,y-4,x+7,y+4),fill=(92,94,92),outline=(40,41,40))
    d.rectangle((w-34,0,w,h),fill=(190,155,28))
    for y in range(0,h,46): d.polygon([(w-34,y),(w,y+18),(w,y+36),(w-34,y+18)],fill=(35,35,33))
    return {'flat_gap_plates':pic}
def hear():
    n=int(48000*.8); t=np.arange(n)/48000; r=np.random.default_rng(15); x=np.zeros(n)
    for at,loud in ((0,.8),(.055,1),(.13,.45),(.24,.2)):
        k=int(at*48000); m=n-k
        x[k:]+=r.normal(0,1,m)*np.exp(-t[:m]*120)*loud*.7
        for f,a in ((180,.35),(1240,.22),(2700,.12),(4300,.06)): x[k:]+=np.sin(2*np.pi*f*t[:m]+f)*np.exp(-t[:m]*22)*a*loud
    return {'gap_plates.wav':np.clip(x*.8,-1,1)}
