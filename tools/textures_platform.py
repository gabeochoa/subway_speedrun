# Surfaces for the New York platform: tile, mosaic, concrete, the train, signs and posters. Writes data/tex/.
# Photo surfaces come from Poly Haven (CC0).
import numpy as np, json, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=np.random.default_rng(7); O='data/tex/'
A='/System/Library/Fonts/Supplemental/Arial Bold.ttf'; HV='/System/Library/Fonts/HelveticaNeue.ttc'
def F(s,p=A,i=0): return ImageFont.truetype(p,s,index=i)
def blur(a,r):
    a=a.astype('f4'); k=max(1,int(round(r*1.0)))
    for ax in(0,1):
        for _ in range(3): a=sum(np.roll(a,i,ax) for i in range(-k,k+1))/(2*k+1)
    return a
def wrapnoise(h,w,scales,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((h,w),'f4')
    for s,a in scales:
        n=r.random((max(2,h//s),max(2,w//s))).astype('f4'); n=np.pad(n,((0,1),(0,1)),'wrap'); o+=a*np.asarray(Image.fromarray(n,'F').resize((w,h),Image.BICUBIC))
    o-=o.min(); return o/o.max()
def save(n,c): Image.fromarray(np.clip(c*255+R.normal(0,.6,c.shape),0,255).astype('u1')).save(O+n+'.png',compress_level=1)
def normal(n,h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; v=np.stack([-gx,gy,np.ones_like(h)],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True); Image.fromarray(((v*.5+.5)*255).astype('u1')).save(O+n+'_n.png',compress_level=1)
def ph(n,res='2k',kind='Diffuse'):
    os.makedirs('tex',exist_ok=True); j=f'tex/{n}.json'
    if not os.path.exists(j): subprocess.run(['curl','-s','-o',j,f'https://api.polyhaven.com/files/{n}'],check=True)
    f=json.load(open(j))[kind][res]['jpg']['url']; o=f'tex/{n}_{kind}_{res}.jpg'
    if not os.path.exists(o): subprocess.run(['curl','-s','-o',o,f],check=True)
    return Image.open(o).convert('RGB')
def arr(im): return np.asarray(im).astype('f4')/255
# ---- wall: one 4.5 x 3.05 m bay of 3x6 inch white tile with a mosaic band.   two versions, B has the station name
def wall(name,tablet,seed):
    W,H=4096,2776; ppm=W/4.5; tw,th=W/30,H/40.0; y,x=np.mgrid[0:H,0:W].astype('f4'); row=np.floor(y/th); xo=(x+(row%2)*tw/2)%W; col=np.floor(xo/tw); u=xo-col*tw; v=y-row*th; g=2.2
    e=np.minimum(np.minimum(u,tw-u),np.minimum(v,th-v)); grout=np.clip((e-g)/1.6,0,1); r=np.random.default_rng(seed); tid=(row*31+col).astype(int)%1300; tone=r.normal(0,1,1300)[tid]
    base=np.stack([.80+.022*tone,.785+.022*tone,.72+.026*tone],-1); crack=r.random(1300)[tid]<.02; base[crack]*=.86
    n1=wrapnoise(H,W,[(900,1),(300,.6),(90,.35),(24,.2)],seed+1); n2=wrapnoise(H,W,[(40,1),(12,.7),(5,.4)],seed+2); zz=1-y/H
    band=(y>H*.215)&(y<H*.335); 
    # mosaic band
    q=11.0; mx=np.floor(x/q); my=np.floor((y-H*.215)/q); inb=(my>=0)&(my<np.ceil(H*.12/q)); rr=int(H*.12/q); d=np.abs(((mx+rr//2)%28)-14)+np.abs(my-rr/2); pal=np.array([[.10,.17,.34],[.62,.42,.12],[.80,.76,.62],[.07,.10,.20],[.16,.30,.30]]); pi=np.where((my<2)|(my>rr-3),3,np.where((my<4)|(my>rr-5),1,np.where(d<5,1,np.where(d<8,2,np.where(d<13,0,4))))); tj=r.normal(0,.035,(400,60))[mx.astype(int)%400,np.clip(my.astype(int),0,59)]; mo=pal[pi]+tj[...,None]; mg=np.minimum(np.minimum((x%q),q-(x%q)),np.minimum(((y-H*.215)%q),q-((y-H*.215)%q))); mgr=np.clip((mg-.7)/1.2,0,1)
    base=np.where(band[...,None],mo,base); grout=np.where(band,mgr,grout)
    foot=y>H*.945; base=np.where(foot[...,None],np.array([.13,.12,.11])+.02*tone[...,None],base)
    if tablet:
        T=Image.new('RGB',(1500,430),(18,28,58)); d=ImageDraw.Draw(T); d.rectangle((14,14,1486,416),outline=(150,104,34),width=22); d.rectangle((48,48,1452,382),outline=(196,186,150),width=9); f=F(250,'/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'); b=d.textbbox((0,0),'CANAL ST',font=f); d.text((750-(b[0]+b[2])/2,215-(b[1]+b[3])/2),'CANAL ST',font=f,fill=(214,204,172)); T=T.resize((1500//11,430//11),Image.BOX).resize((1496,429),Image.NEAREST); t=arr(T)*np.random.default_rng(3).normal(1,.07,(39,136)).repeat(11,0).repeat(11,1)[...,None]; X,Y=W//2-748,int(H*.36); base[Y:Y+429,X:X+1496]=t; yy,xx=np.mgrid[0:429,0:1496]; m=np.minimum(np.minimum(xx%11,11-xx%11),np.minimum(yy%11,11-yy%11)); grout[Y:Y+429,X:X+1496]=np.clip((m-.7)/1.2,0,1)
    gc=np.array([.36,.33,.28])*(.7+.5*n2[...,None]); c=base*grout[...,None]+gc*(1-grout[...,None])
    drip=blur(np.where(wrapnoise(4,W,[(60,1),(14,.8)],seed+5)[:1]>.68,1.,0.).repeat(H,0)*np.clip((zz-.2)*1.6,0,1),6)*.5; dirt=np.clip(n1*1.25-.42,0,1)*.42+np.clip(.16-zz,0,1)*2.6*(.5+.7*n2)+drip*.38*n1+np.clip(zz-.93,0,1)*3*n1
    c=c*(1-np.clip(dirt,0,.75)[...,None]*np.array([.62,.72,.92])); save(name,c); normal(name,blur(grout,1.1)*1.0+(tone*.012)*grout,1.6)
wall('wall_a',False,11); wall('wall_b',True,23)
# ---- floor: 4.5 m square of worn platform concrete with joints and gum
S=2048; b=arr(ph('dirty_concrete').resize((S,S),Image.LANCZOS)); b2=arr(ph('concrete_floor_worn_001').resize((S,S))); n=wrapnoise(S,S,[(700,1),(200,.7),(60,.4)],31); c=b*.55+b2.mean()*.25; c=c*(.62+.5*n[...,None])*np.array([1.0,.975,.93]); y,x=np.mgrid[0:S,0:S]; j=S/3; e=np.minimum(np.minimum(x%j,j-x%j),np.minimum(y%j,j-y%j)); joint=np.clip((e-2.2)/3,0,1); c*=(.45+.55*joint)[...,None]
G=Image.new('L',(S,S),0); d=ImageDraw.Draw(G)
for _ in range(620):
    X,Y=R.random(2)*S; r0=R.uniform(3,10); d.ellipse((X-r0,Y-r0*R.uniform(.7,1),X+r0,Y+r0),fill=int(R.uniform(90,220)))
gum=arr(G.filter(ImageFilter.GaussianBlur(1.1))); c*=(1-.62*gum)[...,None]; save('floor',np.clip(c,0,1)); normal('floor',joint*.8+blur(c.mean(-1),1)*.9+gum*.12,2.0)
# ---- yellow warning strip, 0.6 m square
S=512; y,x=np.mgrid[0:S,0:S].astype('f4'); q=S/10; u=(x%q-q/2)/q; v=(y%q-q/2)/q; bump=np.clip(1-(np.hypot(u,v)/.26)**2,0,1)**.5; n=wrapnoise(S,S,[(120,1),(30,.7),(8,.5)],9); c=np.array([.78,.55,.08])*(.55+.55*n[...,None])*(1-.45*np.clip(n-.5,0,1)[...,None]); c=c*(1-.25*(1-bump[...,None])*n[...,None]); save('strip',c); normal('strip',bump,5)
# ---- painted things from photo textures
def tint(n,src,col,amt,res='1k',size=1024,con=1.0):
    a=arr(ph(src,res).resize((size,size),Image.LANCZOS)); l=a.mean(-1,keepdims=True); l=(l/l.mean()-1)*con+1; save(n,np.clip((a/a.mean((0,1))*amt+(1-amt)*l)*np.array(col),0,1)); normal(n,blur(l[...,0],1),1.2)
tint('green','green_metal_rust',(.085,.175,.125),.40,con=1.5); tint('ceiling','dirty_concrete',(.70,.66,.57),.35,'2k',2048,1.35); tint('beam','rusty_painted_metal',(.52,.49,.41),.12,con=.9); tint('pipe','concrete_wall_006',(.25,.105,.075),.3); tint('steel','concrete_floor_worn_001',(.33,.33,.33),.2); tint('dark','dirty_concrete',(.055,.052,.05),.3); tint('stair','dirty_concrete',(.34,.33,.31),.3,con=1.3); tint('wood','concrete_layers_02',(.30,.17,.08),.2)
# ---- one 18.3 m stainless car side, 2.55 m tall. alpha = how much it glows (lit windows)
W,H=8192,1142; ppm=W/18.3; c=np.zeros((H,W,3),'f4'); y,x=np.mgrid[0:H,0:W].astype('f4'); z=(H-y)/H*2.55; n=wrapnoise(H,W,[(500,1),(120,.6),(30,.3)],41); st=wrapnoise(H,W//64,[(8,1),(3,.8)],42).repeat(64,1)
c[:]=(np.array([.46,.465,.47])*(.80+.18*n[...,None]+.12*st[...,None])); hgt=np.zeros((H,W),'f4'); rib=(z<.95); hgt+=np.where(rib,np.abs(((z*22)%1)-.5)*1.4,0); top=(z>2.02); hgt+=np.where(top,np.abs(((z*18)%1)-.5)*1.0,0); im=Image.fromarray((np.clip(c,0,1)*255).astype('u1')); gl=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); g=ImageDraw.Draw(gl); hm=Image.fromarray((hgt*120).astype('u1')); hd=ImageDraw.Draw(hm)
def rc(x0,z0,x1,z1): return (x0*ppm,H-z1/2.55*H,x1*ppm,H-z0/2.55*H)
def win(x0,z0,x1,z1,r=26):
    b=rc(x0,z0,x1,z1); d.rounded_rectangle([b[0]-9,b[1]-9,b[2]+9,b[3]+9],r+6,fill=(24,24,25)); hd.rounded_rectangle([b[0]-9,b[1]-9,b[2]+9,b[3]+9],r+6,fill=20); d.rounded_rectangle(b,r,fill=(86,88,82)); w=b[2]-b[0]; h=b[3]-b[1]
    d.rectangle((b[0]+4,b[1]+6,b[2]-4,b[1]+h*.16),fill=(250,246,226)); d.rectangle((b[0]+4,b[1]+h*.16,b[2]-4,b[1]+h*.58),fill=(142,140,126)); 
    for X in [b[0]+20+k*.46*ppm for k in range(int(w/(0.46*ppm))+1) if b[0]+60+k*.46*ppm<b[2]]: k=int((X-b[0])/(.46*ppm)); d.rounded_rectangle((X,b[1]+h*.60,min(X+.40*ppm,b[2]-6),b[3]-4),12,fill=(196,96,30) if k%3 else (214,150,46))
    for X in [b[0]+30+k*.9*ppm+R.random()*60 for k in range(int(w/(.9*ppm))+1)]: X>b[2]-12 or d.line((X,b[1],X,b[3]),fill=(190,192,190),width=6)
    g.rounded_rectangle(b,r,fill=150); g.rectangle((b[0]+4,b[1]+6,b[2]-4,b[1]+h*.16),fill=255)
doors=[1.9,6.5,11.1,15.7]; px=.35
for k,xd in enumerate(doors+[18.1]):
    if xd-px>1.0: 
        w0,w1=px+.25,xd-.35
        if w1-w0>2.6: m=(w0+w1)/2; win(w0,1.0,m-.09,1.92); win(m+.09,1.0,w1,1.92)
        elif w1-w0>.6: win(w0,1.0,w1,1.92)
    if xd<18:
        b=rc(xd,.02,xd+1.28,2.06); d.rectangle([b[0]-10,b[1]-10,b[2]+10,b[3]],fill=(30,30,31)); d.rectangle(b,fill=(118,120,121)); hd.rectangle([b[0]-10,b[1]-10,b[2]+10,b[3]],fill=0); hd.rectangle(b,fill=46); m=(b[0]+b[2])/2; d.line((m,b[1],m,b[3]),fill=(14,14,14),width=9); hd.line((m,b[1],m,b[3]),fill=0,width=9)
        win(xd+.12,.98,xd+.54,1.86,18); win(xd+.74,.98,xd+1.16,1.86,18)
    px=xd+1.28
b=rc(8.6,1.98,9.7,2.28); d.rectangle(b,fill=(10,10,12)); d.ellipse((b[0]+14,b[1]+12,b[0]+122,b[1]+120),fill=(0,57,166)); f=F(92); d.text((b[0]+34,b[1]+14),'A',font=f,fill='white'); d.text((b[0]+150,b[1]+26),'8 Avenue Exp',font=F(48),fill=(255,190,60)); g.rectangle(b,fill=120)
im=Image.composite(im.filter(ImageFilter.GaussianBlur(5)),im,gl.point(lambda v:255 if v==150 or v==255 else 0)); c=arr(im); c*=(1-.30*np.clip(n*1.3-.5,0,1)*(z<2.4))[...,None]; a=np.asarray(gl).astype('f4')/255; Image.fromarray((np.dstack([np.clip(c,0,1),a])*255).astype('u1')).save(O+'train.png',compress_level=1); normal('train',blur(np.asarray(hm).astype('f4')/120,1.0),2.2)
# ---- signs and posters
def sign(n,t):
    W,H=1600,560; s=2; im=Image.new('RGB',(W,H),(16,16,17)); d=ImageDraw.Draw(im); d.rectangle((0,34,W,42),fill=(235,235,230)); R0=118; cx=W//2; d.ellipse((cx-R0,190-R0+12,cx+R0,190+R0+12),fill=(0,57,166)); f=F(190,HV,1); b=d.textbbox((0,0),'A',font=f); d.text((cx-(b[0]+b[2])/2,202-(b[1]+b[3])/2),'A',font=f,fill='white'); f=F(215,HV,1); b=d.textbbox((0,0),t,font=f); d.text((cx-(b[0]+b[2])/2,438-(b[1]+b[3])/2),t,font=f,fill=(240,240,236)); a=arr(im); q=wrapnoise(H,W,[(200,1),(40,.6)],len(t)); save(n,a*(.86+.14*q[...,None])+.012*q[...,None])
sign('sign_up','Uptown'); sign('sign_down','Downtown')
def poster(n,bg,fg,big,small,k):
    W,H=900,1200; im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); r=np.random.default_rng(k)
    if k%3==0: d.ellipse((150,420,750,1020),fill=fg); d.ellipse((250,360,650,620),fill=tuple(int(v*.7) for v in fg))
    elif k%3==1:
        for i in range(9): d.polygon([(W*i/8-120,H),(W*i/8,430+r.integers(0,300)),(W*i/8+120,H)],fill=tuple(int(v*(.5+.06*i)) for v in fg))
    else: [d.rectangle((90+i*150,1020-r.integers(150,560),200+i*150,1020),fill=fg if i%2 else tuple(int(v*.6) for v in fg)) for i in range(5)]
    y=70
    for t in big.split('|'): f=F(148,HV,1); b=d.textbbox((0,0),t,font=f); d.text((W/2-(b[0]+b[2])/2,y),t,font=f,fill='white' if sum(bg)<380 else (20,20,24)); y+=150
    f=F(46,HV,1); b=d.textbbox((0,0),small,font=f); d.text((W/2-(b[0]+b[2])/2,H-90),small,font=f,fill='white' if sum(bg)<380 else (20,20,24)); save(n,arr(im)*.9)
poster('poster_0',(196,44,38),(250,196,60),'HOT|SLICE','Open until the last train',0); poster('poster_1',(24,60,92),(120,190,200),'GO|UPSTATE','Two hours from here',1); poster('poster_2',(236,226,200),(40,90,70),'QUIET|HOURS','A play in three stops',2)
print(sorted(os.listdir(O)))
