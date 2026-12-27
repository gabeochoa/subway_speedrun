# Water stains spreading from seams in the old hall ceilings.
FLOOR=False
def build(m):
 pts=[(-1.6,-1.1,0),(1.6,-1.1,0),(1.6,1.1,0),(-1.6,1.1,0)]
 m.poly(pts[::-1],'decal_ts_stain',[(0,0),(1,0),(1,1),(0,1)]); return []
def paint():
 W,H=256,192; r=np.random.default_rng(4); n=noise(H,W,[(60,1),(18,.8),(6,.5)],8)
 yy,xx=np.mgrid[0:H,0:W].astype('f4'); dist=np.sqrt(((xx-W*.48)/(W*.42))**2+((yy-H*.5)/(H*.42))**2)
 edge=np.clip(1.15-dist+ .45*(n-.5),0,1)
 a=(edge**1.6)*(.28+.5*n)+np.exp(-((dist-.92)/.07)**2)*.35*edge
 c=np.array((.22,.15,.08))*(.65+.7*n)[...,None]
 im=Image.fromarray((np.clip(np.dstack([c,np.clip(a,0,.78)]),0,1)*255).astype('u1')); d=ImageDraw.Draw(im,'RGBA')
 for _ in range(240):
  x=float(r.normal(W/2,55));y=float(r.normal(H/2,38));s=float(r.uniform(1,5))
  if 0<=x<W and 0<=y<H: d.ellipse((x-s,y-s,x+s,y+s),fill=(70,48,26,int(r.uniform(50,180))))
 return {'decal_ts_stain':im}
