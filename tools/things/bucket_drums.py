# Bucket drums left by a column between trains.
def build(m):
    for x,d,h,c in [(-.45,0,.52,0),(-.08,-.18,.44,1),(.30,0,.58,2),(.62,-.12,.38,3)]:
        tube(m,(x,d,0),'h',.15,h,'flat_hall_buckets',16,rr=(c/4,0,c/4+.25,1),r2=.18)
        disc(m,(x,d,h+.005),.17,'cream',(0,0,.5,.5),16)
    for s in (-1,1): rod(m,(-.08+s*.05,-.18,.50),(-.08+s*.28,-.38,.46),.009,'wood',6)
    m.box(.55,.92,.12,.34,0,.30,'car_dark',scale=.1)
    for i in range(12): disc(m,(-.2+(i*31)%60/100,-.48+(i*17)%18/100,.008),.02,'steel',(0,0,.3,.3),8)
def paint():
    pic=Image.new('RGB',(512,256),(200,200,200)); q=ImageDraw.Draw(pic)
    for i,c in enumerate([(36,70,150),(220,220,220),(190,50,44),(240,170,50)]):
        q.rectangle((i*128,0,i*128+128,256),fill=c); q.text((i*128+64,90),'PAINT' if i%2 else '5 GAL',font=font(34),fill=(40,40,46),anchor='ma')
    a=np.asarray(pic,'f4')/255; a*=(.78+.22*noise(256,512,[(20,1)],5))[...,None]
    return {'flat_hall_buckets':a}
