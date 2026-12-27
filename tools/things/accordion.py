
# A piano accordion with its bellows part open, keys to one side and bass buttons to the other.

def accordion_tip_case(m, x=.55, d=-.75, mat='soft_accordion_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_accordion_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_accordion_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def accordion_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_accordion_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_accordion_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_accordion_tip_bill':bill}

def build(m):
    # Bellows: folded, so the sides zigzag rather than forming a box.
    for i in range(9):
        x=-.16+i*.04; grow=.018 if i%2 else 0
        m.box(x,x+.035,-.34-grow,-.16+grow,.78-grow,1.16+grow,'soft_accordion_bellows',r=(0,0,1,1))
    m.box(-.30,-.17,-.35,-.15,.76,1.18,'flat_accordion_red',r=(0,0,.5,1))   # bass side
    m.box(.19,.30,-.35,-.15,.76,1.18,'flat_accordion_red',r=(.5,0,1,1))    # treble side
    m.box(.295,.325,-.34,-.17,.79,1.15,'flat_accordion_keys',r=(0,0,1,1))
    for i in range(6):
        for j in range(4): disc(m,(-.305,-.30+j*.04,.84+i*.055),.008,'cream',(0,0,1,1),7)
    rod(m,(-.24,-.18,1.18),(-.10,-.05,1.38),.012,'car_dark',6); rod(m,(.24,-.18,1.18),(.12,-.05,1.38),.012,'car_dark',6)
    m.box(-.55,.05,-.95,-.70,0,.16,'soft_accordion_bellows',r=(0,0,1,1))    # its case, open flat
    accordion_tip_case(m,.45,-.82)
def paint():
    red=np.full((256,256,3),(.42,.05,.06),'f4')*(.8+.35*noise(256,256,[(24,1),(4,.4)],5))[...,None]
    keys=Image.new('RGB',(128,256),(232,230,220)); d=ImageDraw.Draw(keys)
    for i in range(25):
        d.line((0,i*10,128,i*10),fill=(90,86,80),width=2)
        if i%7 not in (0,3): d.rectangle((62,i*10-3,128,i*10+3),fill=(16,15,18))
    out=accordion_tip_paint(); out.update({'flat_accordion_red':red,'flat_accordion_keys':keys,'soft_accordion_bellows':np.full((128,128,3),(.12,.10,.09),'f4')*(.75+.4*noise(128,128,[(8,1)],2))[...,None]}); return out

def hear():
    # A waltz of ours in G. Free reeds in pairs a few cents apart, which is where the shimmer comes
    # from, bellows breathing in phrases, and the left hand keeping three in a bar.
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

    sounds.rng=np.random.default_rng(31)
    def reed(dur,f,vel,r,low=None):
        long=dur+.25; t=t_of(secs(long)); x=np.zeros(len(t))
        for det in (-.0022,.0022):
            ph=2*np.pi*f*(1+det)*t
            for k in range(1,14): x+=np.sin(k*ph)*(.9 if k%2 else .55)/k**1.15
        x+=band(r.normal(0,1,(len(t),1)),500,6000)[:,0]*.05
        env=np.clip(t/.045,0,1)**.8*np.clip((dur+.08-t)/.12,0,1)*(1+.10*np.sin(np.pi*np.clip(t/dur,0,1)))
        return (x*.42*env*vel)[:,None]
    beat=60/150; seconds=beat*3*24; notes=[]
    chords=[(43,[55,59,62]),(50,[57,62,66]),(43,[55,59,62]),(48,[55,60,64]),(43,[55,59,62]),(50,[57,62,66]),(47,[54,59,62]),(43,[55,59,62])]
    tune=[74,71,74,79,78,74,76,74,71,72,74,None,71,69,71,74,72,69,67,69,71,74,None,None,79,78,76,74,76,79,81,79,76,74,72,74,71,72,74,76,74,71,69,67,69,74,None,None]
    for bar in range(24):
        root,ch=chords[bar%8]; at=bar*3*beat
        notes.append((at,beat*.9,root,.95))
        for s in (1,2):
            for m in ch: notes.append((at+s*beat,beat*.72,m,.36))
        for i in range(3):
            m=tune[(bar*2+i)%len(tune)] if i<2 else None
            if m: notes.append((at+i*1.5*beat,beat*1.35,m,.92))
    x=render(seconds,human(notes,31,.010,.13),reed,31)
    return {'accordion_close.ogg':loop_file(in_tiles(x,seconds,.20),.17),'accordion_far.ogg':loop_file(shape(in_tiles(x,seconds,.85,3.2),low=3800),.17)}
