
# A five-string banjo: round pot, pale head, long neck.

def banjo_player_tip_case(m, x=.55, d=-.75, mat='soft_banjo_player_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_banjo_player_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_banjo_player_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def banjo_player_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_banjo_player_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_banjo_player_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_banjo_player_tip_bill':bill}

def build(m):
    ball(m,(0.02,-.34,.82),(.17,.045,.17),'wood_banjo',(0,0,1,1),22,11)
    ring=[(.02+.15*math.cos(a),-.40,.82+.15*math.sin(a)) for a in [i*math.pi/12 for i in range(24)]]; m.capped(ring,'soft_banjo_head',(0,0,1,1),up=False)
    rod(m,(0.08,-.36,.94),(0.58,-.28,1.24),.018,'wood_banjo',8,r2=.012)
    rod(m,(0.08,-.40,.94),(0.58,-.32,1.24),.012,'car_dark',8,r2=.009)
    slab(m,(0.66,-.35,1.20),(-0.11,0,.04),(0,0,.055),(-0,.025,0),'car_dark',r=(0,0,1,1))
    for k in range(5): rod(m,(-0.02,-.43,.78+k*.012),(0.62,-.35,1.22+k*.007),.001,'steel',4)
    m.box(-0.08,-0,-.43,-.40,.76,.80,'bench_wood',r=(0,0,1,1))
    banjo_player_tip_case(m,-0.45,-.80)
def paint():
    out=banjo_player_tip_paint(); out.update({'wood_banjo':np.full((128,128,3),(.38,.18,.07),'f4')*(.85+.25*noise(128,128,[(20,1)],3))[...,None],'soft_banjo_head':np.full((128,128,3),(.82,.78,.68),'f4')*(.85+.2*noise(128,128,[(16,1)],5))[...,None]}); return out

def hear():
    # Forward rolls of ours in G. The strings are plucked delay lines with a bright head under them,
    # so the fifth string keeps ringing through the changes.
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

    sounds.rng=np.random.default_rng(55)
    def pluck(dur,f,vel,r,_=None):
        n=max(2,int(SR/f)); x=np.zeros(secs(dur+1.0)); x[:n]=r.normal(0,1,n)
        for i in range(n,len(x)): x[i]=.994*.5*(x[i-n]+x[i-n+1])
        return shape(x[:,None],low=9000,high=180)*vel*1.5
    beat=60/132; seconds=beat*64; notes=[]
    chords=[[43,47,50,55,59],[48,52,55,60,59],[43,47,50,55,59],[50,54,57,62,59]]
    for bar in range(16):
        ch=chords[bar%4]; at=bar*4*beat; order=[0,1,2,4,3,2,4,1,0,2,3,4,2,1,4,2]
        for i,k in enumerate(order): notes.append((at+i*beat/4,beat,ch[k]+12,.9 if i%4==0 else .68))
        notes.append((at,beat*2,ch[0],.7))
    x=render(seconds,human(notes,55,.006,.14),pluck,55)
    return {'banjo_player_close.ogg':loop_file(in_tiles(x,seconds,.10,1.2),.17),'banjo_player_far.ogg':loop_file(shape(in_tiles(x,seconds,.45,1.6),low=4200),.17)}
