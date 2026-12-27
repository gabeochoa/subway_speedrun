
# A boom box with two speakers, a handle, an aerial and a hat for tips.

def boom_box_dancer_tip_case(m, x=.55, d=-.75, mat='soft_boom_box_dancer_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_boom_box_dancer_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_boom_box_dancer_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def boom_box_dancer_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_boom_box_dancer_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_boom_box_dancer_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_boom_box_dancer_tip_bill':bill}

def build(m):
    m.box(-.34,.34,-.62,-.42,.04,.36,'flat_boom_box',r=(0,0,1,1))
    for x in (-.20,.20):
        disc(m,(x,-.635,.20),.115,'car_dark',(0,0,1,1),22); disc(m,(x,-.645,.20),.045,'steel',(0,0,1,1),16)
    m.box(-.07,.07,-.64,-.60,.14,.28,'car_dark',r=(0,0,1,1))
    rod(m,(-.24,-.52,.36),(-.24,-.52,.46),.008,'steel',6); rod(m,(.24,-.52,.36),(.24,-.52,.46),.008,'steel',6); rod(m,(-.24,-.52,.46),(.24,-.52,.46),.008,'steel',6)
    rod(m,(.30,-.45,.36),(.72,-.35,1.05),.004,'steel',6)
    disc(m,(-.55,-.80,.025),.17,'soft_boom_hat',(0,0,1,1),18); ball(m,(-.55,-.80,.06),(.10,.10,.06),'soft_boom_hat',(0,0,1,1),14,8,flat=.4)
    ball(m,(.58,-.75,.12),(.18,.12,.13),'soft_boom_bag',(0,0,1,1),12,7,wobble=.07,seed=1,flat=.6)
def paint():
    pic=Image.new('RGB',(256,128),(42,44,50)); d=ImageDraw.Draw(pic)
    d.rectangle((88,10,168,34),fill=(90,140,120))
    for i in range(8): d.ellipse((16+i*28,92,34+i*28,110),fill=(190,190,190))
    out=boom_box_dancer_tip_paint(); out.update({'flat_boom_box':pic,'soft_boom_hat':np.full((64,64,3),(.55,.08,.08),'f4'),'soft_boom_bag':np.full((64,64,3),(.10,.12,.18),'f4')}); return out

def hear():
    # A breakbeat of ours through two small speakers. The kick is mostly implied, the hats are too
    # bright, and a bass line keeps trying to be bigger than the box.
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

    sounds.rng=np.random.default_rng(101)
    def voice(dur,f,vel,r,kind=None):
        t=t_of(secs(.7)); n=r.normal(0,1,len(t))
        if kind=='kick': x=np.sin(2*np.pi*np.cumsum(150*np.exp(-t*18)+55)/SR)*np.exp(-t*10)+n*np.exp(-t*300)*.4
        elif kind=='snare': x=band(n[:,None],1400,10000)[:,0]*np.exp(-t*28)+np.sin(2*np.pi*190*t)*np.exp(-t*35)*.5
        elif kind=='hat': x=band(n[:,None],6500,15000)[:,0]*np.exp(-t*90)
        else: x=sum(np.sin(2*np.pi*f*m*t)*a for m,a in [(1,1),(2,.45),(3,.18)])*np.clip(t/.01,0,1)*np.exp(-t*2.2)
        return (x*vel)[:,None]
    beat=60/112; seconds=beat*64; notes=[]
    bass=[33,33,36,33,31,31,36,38]
    for bar in range(16):
        at=bar*4*beat
        for i in range(16):
            notes.append((at+i*beat/4,.2,69,.34 if i%2 else .5,'hat'))
            if i in (0,7,10): notes.append((at+i*beat/4,.4,33,1.0,'kick'))
            if i in (4,12): notes.append((at+i*beat/4,.4,45,.85,'snare'))
        for i,s in enumerate((0,1.5,2.5,3.5)): notes.append((at+s*beat,beat*.8,bass[(bar+i)%8]+12,.8))
        if bar>=8:
            for s,m in [(0,69),(1.5,72),(2.5,67)]: notes.append((at+s*beat,beat,m,.30))
    x=render(seconds,human(notes,101,.005,.1),voice,101)
    x=shape(np.tanh(x*1.4)/1.4,low=9000,high=90)
    return {'boom_box_dancer_close.ogg':loop_file(in_tiles(x,seconds,.08,1),.18),'boom_box_dancer_far.ogg':loop_file(shape(in_tiles(x,seconds,.35,1.4),low=3800),.18)}
