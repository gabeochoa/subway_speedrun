# Rust under the seams, long brown runs, a dirty base and newer white tiles
# among cream ones, along the tile walls of the long passages.
FLOOR=False
def _p(i):
 def build(m): m.front(-.012,-3,3,0,2.62,'decal_ts_grime',(i/2,0,(i+1)/2,1)); return []
 return build
PIECES={'ts_grime_a':_p(0),'ts_grime_b':_p(1)}
def paint():
 W,H=512,256; sheets=[]
 for seed in (5,17):
  r=np.random.default_rng(seed); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im,'RGBA')
  n=noise(H,W,[(70,1),(20,.7)],seed)
  a=np.zeros((H,W),'f4'); yy,xx=np.mgrid[0:H,0:W].astype('f4')
  a+=np.clip((yy-(H-58))/58,0,1)**1.5*(.10+.20*n)  # base
  a+=np.clip((42-yy)/42,0,1)*(.05+.12*n) # ceiling seam
  for band in (.36,.62): a+=np.exp(-((yy/H-band)/.055)**2)*(.11+.13*n)  # shoulders and hips brushing along
  a+=(np.abs(yy % 10 - 5) > 4.2)*np.clip((yy-(H-64))/64,0,1)*.16  # darker grout near the floor
  c=np.array((.16,.12,.08))*(.7+.6*n)[...,None]
  im=Image.fromarray((np.clip(np.dstack([c,np.clip(a,0,.72)]),0,1)*255).astype('u1')); d=ImageDraw.Draw(im,'RGBA')
  for _ in range(6): # rust runs from seams/bolts
   x=float(r.uniform(10,W-10)); y0=float(r.uniform(6,70)); ln=float(r.uniform(55,205)); w=float(r.uniform(2,7))
   for k in range(int(ln)):
    t=k/ln; alpha=int(132*(1-t)**.7*float(r.uniform(.55,1)))
    xx2=x+3*np.sin(k/22+seed)+float(r.uniform(-1,1))
    d.line([(xx2-w*(1-t*.5),y0+k),(xx2+w*(1-t*.5),y0+k)],fill=(112,58,28,alpha),width=1)
   d.ellipse((x-5,y0-4,x+5,y0+5),fill=(70,42,26,220))
  for _ in range(5): # old scuffs at bag height
   x=float(r.uniform(30,W-60)); y=float(r.uniform(H*.48,H*.72)); d.line([(x,y),(x+float(r.uniform(14,46)),y+float(r.uniform(-4,4)))],fill=(52,46,38,85),width=3)
  sheets.append(im)
 out=Image.new('RGBA',(W*2,H),(0,0,0,0)); out.paste(sheets[0],(0,0)); out.paste(sheets[1],(W,0))
 return {'decal_ts_grime':out}
