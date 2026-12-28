# Distance and wall direction from outer mezzanine rings only
import sys,math
sys.path.insert(0,'tools')
import union_sq_map as S
import numpy as np
from PIL import Image,ImageDraw
MEZZ={'main','hall','link','link_e','bridge_n','cut','gallery_d','gallery_u','west','west_n','west_s','north','strip','head','ramp','out_se','out_sw','north_out','out_pw','out_pk','out_15','west_landing','little'}
X0,D0,W,H=-90,-30,2400,2600
segs=[]
for n,(o,_,_) in S.ROOMS.items():
 if n not in MEZZ: continue
 r=[S.place(*p) for p in o]
 for a,b in zip(r,r[1:]+r[:1]):
  if math.dist(a,b)>=3: segs.append((a,b))
# rasterize distance via segment bounding boxes
dist=np.full((H,W),9.,np.float32); along=np.zeros((H,W),np.float32)
for a,b in segs:
 x0,x1=int((min(a[0],b[0])-.8-X0)*10),int((max(a[0],b[0])+.8-X0)*10); d0,d1=int((min(a[1],b[1])-.8-D0)*10),int((max(a[1],b[1])+.8-D0)*10)
 x0,d0=max(0,x0),max(0,d0); x1,d1=min(W,x1),min(H,d1)
 y,x=np.mgrid[d0:d1,x0:x1].astype(float); x=X0+x/10; y=D0+y/10
 vx,vy=b[0]-a[0],b[1]-a[1]; t=np.clip(((x-a[0])*vx+(y-a[1])*vy)/(vx*vx+vy*vy),0,1); dd=np.hypot(x-a[0]-vx*t,y-a[1]-vy*t)
 sub=dist[d0:d1,x0:x1]; m=dd<sub; sub[m]=dd[m]; along[d0:d1,x0:x1][m]=(t*math.hypot(vx,vy)%3/3)[m]
im=np.zeros((H,W,3),np.uint8); im[...,0]=np.clip(dist/1.2*255,0,255); im[...,1]=along*255; im[...,2]=255
Image.fromarray(im).save('/tmp/dark_border.png'); print(len(segs))
