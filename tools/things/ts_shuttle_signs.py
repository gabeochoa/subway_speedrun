# Boarding signs over the shuttle platform, the black boards with the gray
# bullet that tell you both sides go to the same place.
FLOOR=False
def build(m):
 m.box(-1.35,1.35,-.035,.035,0,.52,'car_dark',scale=.4)
 for s in (-1,1): m.front(s*.042,-1.35,1.35,0,.52,'flat_ts_shuttle_sign',(0,0,1,1),s)
 for x in (-1.05,1.05): rod(m,(x,0,.52),(x,0,1.05),.011,'steel',n=6)
 return []
def paint():
 W,H=512,100; im=Image.new('RGB',(W,H),(16,17,19)); d=ImageDraw.Draw(im)
 d.ellipse((18,18,82,82),fill=(128,129,131)); d.text((50,50),'S',font=font(42),fill=(245,245,245),anchor='mm')
 d.text((100,16),'Grand Central',font=font(34),fill=(245,245,245))
 d.text((102,60),'Boarding area',font=font(22,False),fill=(190,195,200))
 d.rectangle((0,96,W,100),fill=(70,74,80))
 return {'flat_ts_shuttle_sign':im}
