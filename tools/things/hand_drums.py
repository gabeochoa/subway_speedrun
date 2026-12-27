
# Two congas, one taller than the other, with worn heads and a stool.

def hand_drums_tip_case(m, x=.55, d=-.75, mat='soft_hand_drums_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_hand_drums_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_hand_drums_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def hand_drums_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_hand_drums_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_hand_drums_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_hand_drums_tip_bill':bill}

def drum(m,x,d,h,r,mat):
    ball(m,(x,d,h*.50),(r,r,h*.52),mat,(0,0,1,1),20,11,flat=.55)
    disc(m,(x,d,h),r*.92,'soft_hand_heads',(0,0,1,1),22)
    for i in range(6):
        import math
        a=i*6.283/6; rod(m,(x+math.cos(a)*r*.98,d+math.sin(a)*r*.98,h-.02),(x+math.cos(a)*r*.9,d+math.sin(a)*r*.9,h-.20),.008,'steel',6)
def build(m):
    stool(m,0,.12,.46); drum(m,-.28,-.42,.72,.19,'wood_hand_conga'); drum(m,.20,-.50,.66,.17,'flat_hand_conga')
    hand_drums_tip_case(m,.62,-.85)
    ball(m,(-.62,.15,.13),(.19,.12,.14),'soft_hand_bag',(0,0,1,1),12,7,wobble=.07,seed=4,flat=.6)
def paint():
    a=np.zeros((256,256,3),'f4'); a[:]= (.48,.22,.09)
    for i in range(16): a[:,i*16:i*16+3]*=.55
    a*= (.85+noise(256,256,[(30,1)],4)*.2)[...,None]
    out=hand_drums_tip_paint(); out.update({'wood_hand_conga':a,'flat_hand_conga':np.full((256,256,3),(.12,.20,.28),'f4')*(.8+.3*noise(256,256,[(20,1)],3))[...,None],
      'soft_hand_heads':np.full((128,128,3),(.72,.64,.50),'f4')*(.78+.35*noise(128,128,[(18,1)],6))[...,None],'soft_hand_bag':np.full((128,128,3),(.16,.12,.08),'f4')}); return out

def hear():
    # A rumba pattern of ours. A conga head is a membrane, so its modes are not harmonics, and an
    # open tone, a slap and a muffled bass are three different instruments really.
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

    sounds.rng=np.random.default_rng(71)
    def hit(dur,f,vel,r,kind=None):
        long=.8; t=t_of(secs(long)); x=np.zeros(len(t))
        modes=[(1,1,.42),(1.59,.55,.25),(2.14,.34,.16),(2.65,.20,.10),(3.42,.10,.06)]
        if kind=='slap': modes=[(1.6,.7,.08),(2.7,.8,.06),(4.2,.5,.04),(6.5,.25,.025)]
        if kind=='bass': modes=[(1,1.2,.28),(1.59,.3,.12)]
        for m,a,dec in modes: x+=np.sin(2*np.pi*f*m*t+r.uniform(0,3))*a*np.exp(-t/dec)
        x+=band(r.normal(0,1,(len(t),1)),500,9000)[:,0]*np.exp(-t/(.012 if kind=='slap' else .03))*(.7 if kind=='slap' else .3)
        return (x*np.clip(t/.002,0,1)*vel)[:,None]
    beat=60/108; seconds=beat*64; notes=[]
    pattern=[(0,45,'bass'),(1.5,50,None),(2,45,None),(2.5,50,'slap'),(3,50,None),(3.5,53,None),(4,50,None),(5.5,50,'slap'),(6,45,'bass'),(6.5,53,None),(7,53,None),(7.5,50,None)]
    for bar in range(8):
        at=bar*8*beat
        for s,m,k in pattern: notes.append((at+s*beat,.5,m,.9 if k!='slap' else .75,k))
        if bar%4==3:
            for i in range(6): notes.append((at+(6+i*.33)*beat,.4,50+(i%3)*3,.5+i*.07,'slap' if i%2 else None))
    x=render(seconds,human(notes,71,.007,.16),hit,71)
    return {'hand_drums_close.ogg':loop_file(in_tiles(x,seconds,.20),.18),'hand_drums_far.ogg':loop_file(shape(in_tiles(x,seconds,.85,3),low=3000),.18)}
