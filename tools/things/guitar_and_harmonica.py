
# A worn acoustic guitar in the lap, a harmonica rack, a small amp and a case.

def guitar_and_harmonica_tip_case(m, x=.55, d=-.75, mat='soft_blues_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_blues_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_blues_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def guitar_and_harmonica_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_blues_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_blues_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_blues_bill':bill}

def build(m):
    stool(m,0,.10,.45)
    ball(m,(0.05,-.50,.68),(.23,.06,.19),'wood_guitar',(0,0,1,1),20,11)
    ball(m,(0.18,-.49,.78),(.16,.055,.14),'wood_guitar',(0,0,1,1),18,10)
    for cx,ch,rx,rh in ((.05,.66,.20,.17),(.17,.77,.14,.12)):
        ring=[(cx+rx*math.cos(a),-.54,ch+rh*math.sin(a)) for a in [i*math.pi/12 for i in range(24)]]; m.capped(ring,'wood_guitar',(0,0,1,1),up=False)
    ring=[(.10+.055*math.cos(a),-.55,.68+.055*math.sin(a)) for a in [i*math.pi/9 for i in range(18)]]; m.capped(ring,'car_dark',(0,0,1,1),up=False)
    rod(m,(0.2,-.38,.74),(0.62,-.30,.98),.020,'wood_guitar',8,r2=.014)
    rod(m,(0.2,-.405,.74),(0.62,-.33,.98),.014,'car_dark',8,r2=.010)
    slab(m,(0.68,-.35,.96),(-0.1,0,.035),(0,0,.055),(-0,.025,0),'car_dark',r=(0,0,1,1))
    m.box(-0.13,-0.02,-.41,-.38,.55,.60,'car_dark',r=(0,0,1,1))
    for k in range(6): rod(m,(-0.07,-.415,.545+k*.008),(0.64,-.35,.965+k*.006),.001,'steel',4)
    # harmonica rack round the neck
    rod(m,(0.16,-.10,1.05),(0.1,-.28,1.18),.005,'steel',6); rod(m,(.16,-.10,1.05),(-0.1,-.28,1.18),.005,'steel',6)
    m.box(-0.09,0.09,-.31,-.27,1.16,1.21,'steel',r=(0,0,1,1))
    m.box(-0.74,-0.42,-.55,-.30,0,.34,'flat_guitar_amp',r=(0,0,1,1))   # little amp
    guitar_and_harmonica_tip_case(m,0.55,-.85)
def paint():
    a=np.zeros((256,256,3),'f4'); a[:] = (.55,.34,.16)
    a *= (.85+np.sin(np.linspace(0,100,256))[None,:]*.05+noise(256,256,[(30,1)],4)*.14)[...,None]
    pic=Image.new('RGB',(256,256),(35,32,30)); d=ImageDraw.Draw(pic)
    for i in range(42): d.line((0,60+i*4,256,60+i*4),fill=(62,56,48),width=2)
    d.rectangle((0,0,256,52),fill=(20,19,18))
    for i in range(5): d.ellipse((30+i*42,14,52+i*42,36),fill=(180,170,150))
    out=guitar_and_harmonica_tip_paint(); out.update({'wood_guitar':a,'flat_guitar_amp':pic}); return out

def hear():
    # Twelve bars of slow blues of ours in E. The guitar is a real plucked string, a delay line fed
    # back through a filter, so notes bend and ring the way strings do. The harmonica answers.
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import sounds; globals().update({k: v for k, v in vars(sounds).items() if not k.startswith('_')})
    def render(seconds, notes, voice, seed=1):
        # notes: (start, dur, midi, vel, extra) rendered with tails folded round the loop seam
        r = np.random.default_rng(seed); n = secs(seconds); x = np.zeros((n, 1))
        for at, dur, midi, vel, *extra in notes:
            y = voice(dur, 440 * 2 ** ((midi - 69) / 12), vel, r, *(extra or [None]))
            i = int(at * SR) % n
            while len(y): j = min(len(y), n - i); x[i:i+j] += y[:j]; y, i = y[j:], 0
        return x
    def in_tiles(x, seconds, wet, tail=2.4):
        y = room(x, wet=wet, seconds=tail); n = secs(seconds); out = y[:n].copy()
        if len(y) > n: out[:len(y)-n] += y[n:]
        return out
    def loop_file(x, level_):
        x = level(np.tanh(level(x, .34) * 1.5) / 1.5, level_)
        n = secs(.004); w = (.5 - .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
        x[:n] *= w; x[-n:] *= w[::-1]; return x
    def human(notes, seed=5, when=.012, loud=.12):
        r = np.random.default_rng(seed)
        return [(a + (r.normal(0, when) if a else 0), d, m, v * r.uniform(1-loud, 1+loud), *e) for a,d,m,v,*e in notes]

    sounds.rng=np.random.default_rng(12)
    def pluck(dur,f,vel,r,kind=None):
        if kind=='harp':
            long=dur+.3; t=t_of(secs(long)); bend=1-.035*np.exp(-t*5)+.006*np.sin(2*np.pi*5*t)*np.clip((t-.2)/.3,0,1)
            ph=2*np.pi*np.cumsum(f*bend)/SR; x=sum(np.sin(k*ph)*(.9 if k%2 else .5)/k**1.2 for k in range(1,12))
            x+=band(r.normal(0,1,(len(t),1)),700,7000)[:,0]*.08
            return (x*.4*np.clip(t/.05,0,1)*np.clip((dur+.1-t)/.16,0,1)*vel)[:,None]
        if kind=='foot':
            t=t_of(secs(.25)); return ((tone(.25,72,54,decay=.07,attack=.003)[:,0]+band(r.normal(0,1,(len(t),1)),100,1600)[:,0]*np.exp(-t/.03)*.5)*vel)[:,None]
        n=max(2,int(SR/f)); long=dur+1.2; x=np.zeros(secs(long)); x[:n]=r.normal(0,1,n)
        x[:n]=np.convolve(np.pad(x[:n],2,mode='wrap'),np.ones(5)/5,'valid')[:n]
        for i in range(n,len(x)): x[i]=.996*.5*(x[i-n]+x[i-n+1])
        return (shape(x[:,None],low=6500,high=70)*vel*1.4)
    beat=60/66; seconds=beat*48; notes=[]
    roots=[40,40,40,40,45,45,40,40,47,45,40,47]
    for bar,root in enumerate(roots):
        at=bar*4*beat
        for i in range(4):
            notes.append((at+i*beat,beat*.5,28,.5,'foot'))
            notes.append((at+i*beat,beat*1.2,root+(0 if i%2==0 else 7),.8))
            if i in (1,3):
                for m in (root+16,root+19,root+22): notes.append((at+i*beat+.012,beat,m,.34))
        if bar%2==0:
            for s,m in [(0,64),(1.5,67),(2.5,64)]: notes.append((at+s*beat,beat*1.2,m+(5 if root==45 else 7 if root==47 else 0),.55,'harp'))
        else:
            for s,m in [(0,71),(1,69),(2.5,64)]: notes.append((at+s*beat,beat*1.1,m,.5,'harp'))
    x=render(seconds,human(notes,12,.012,.15),pluck,12)
    return {'guitar_and_harmonica_close.ogg':loop_file(in_tiles(x,seconds,.18),.17),'guitar_and_harmonica_far.ogg':loop_file(shape(in_tiles(x,seconds,.82,3),low=3400),.17)}
