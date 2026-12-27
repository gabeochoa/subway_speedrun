
# A cello between the knees, endpin out, with a stool and a case leaning behind.

def cello_player_tip_case(m, x=.55, d=-.75, mat='soft_cello_player_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_cello_player_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_cello_player_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def cello_player_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_cello_player_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_cello_player_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_cello_player_tip_bill':bill}

def build(m):
    stool(m,0,.10,.46)
    ball(m,(0,-.38,.42),(.23,.09,.30),'wood_cello',(0,0,1,1),20,11)
    ball(m,(0,-.36,.72),(.18,.08,.20),'wood_cello',(0,0,1,1),20,11)
    m.box(-.08,.08,-.45,-.30,.55,.78,'wood_cello',r=(0,0,1,1))
    rod(m,(0,-.48,.72),(.07,-.34,1.28),.018,'car_dark',8,r2=.010)
    ball(m,(.08,-.33,1.32),(.035,.02,.045),'wood_cello',(0,0,1,1),10,7)
    m.box(-.05,.05,-.50,-.46,.48,.58,'bench_wood',r=(0,0,1,1))
    rod(m,(0,-.40,.14),(0,-.52,0),.005,'steel',6)
    for k in range(4): rod(m,(-.025+k*.016,-.505,.30),(.055+k*.008,-.36,1.28),.0015,'steel',4)
    slab(m,(-.62,.22,0),(.34,0,0),(0,-.08,1.18),(0,.12,.02),'soft_cello_case',r=(0,0,1,1))
    cello_player_tip_case(m,.55,-.80)
def bow(m):
    rod(m,(-.42,-.58,.78),(.34,-.48,.42),.005,'wood',6); rod(m,(-.41,-.56,.75),(.33,-.47,.45),.0018,'cream',4)
PIECES = {'cello_bow': bow}
def paint():
    a=np.zeros((256,256,3),'f4'); a[:] = (.36,.13,.045)
    a *= (.82+np.sin(np.linspace(0,80,256))[None,:]*.06+noise(256,256,[(36,1),(7,.5)],4)*.18)[...,None]
    out=cello_player_tip_paint(); out.update({'wood_cello':a,'soft_cello_case':np.full((128,128,3),(.08,.08,.09),'f4')}); return out

def hear():
    # A long low line of ours in C minor. The bow takes time to speak, open strings ring under the
    # melody, and the corridor does the rest.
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

    sounds.rng=np.random.default_rng(41)
    def cello(dur,f,vel,r,_=None):
        long=dur+.7; t=t_of(secs(long)); vib=1+.006*np.sin(2*np.pi*4.8*t)*np.clip((t-.35)/.6,0,1)
        ph=2*np.pi*np.cumsum(f*vib*(1-.002*np.exp(-t*8)))/SR; x=np.zeros(len(t))
        for k in range(1,18):
            hz=f*k; body=.4+np.exp(-((np.log(hz/220))**2)/.3)+.8*np.exp(-((np.log(hz/620))**2)/.2)+.55*np.exp(-((np.log(hz/1450))**2)/.16)
            x+=np.sin(k*ph+.2*np.sin(ph))*body/k**1.12
        bow=band(r.normal(0,1,(len(t),1)),900,6500)[:,0]*(.07*np.exp(-t*5)+.012)
        env=np.clip(t/.16,0,1)**.8*np.clip((dur+.25-t)/.3,0,1)**1.2
        return ((x*.5+bow)*env*vel)[:,None]
    beat=60/52; seconds=beat*48; notes=[]
    line=[48,None,None,51,55,None,53,None,51,None,None,None,53,None,55,58,55,None,53,None,51,None,None,None,48,None,50,51,53,None,51,50,48,None,None,None,43,None,46,48,None,None,None,None,48,None,None,None]
    i=0
    while i<len(line):
        j=i+1
        while j<len(line) and line[j] is None: j+=1
        if line[i]: notes.append((i*beat,(j-i)*beat*.97,line[i],.92))
        i=j
    for at,m in [(0,36),(12,39),(24,36),(36,31)]: notes.append((at*beat,5*beat,m,.48))
    x=render(seconds,human(notes,41,.018,.09),cello,41)
    return {'cello_player_close.ogg':loop_file(in_tiles(x,seconds,.24),.18),'cello_player_far.ogg':loop_file(shape(in_tiles(x,seconds,.9,3.6),low=2600),.18)}
