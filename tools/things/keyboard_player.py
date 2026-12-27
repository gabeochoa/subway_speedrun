
# A portable keyboard on an X stand, a little amp, a cable, and a stool he does not use much.

def keyboard_player_tip_case(m, x=.55, d=-.75, mat='soft_keyboard_player_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_keyboard_player_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_keyboard_player_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def keyboard_player_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_keyboard_player_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_keyboard_player_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_keyboard_player_tip_bill':bill}

def build(m):
    slab(m,(-.52,-.48,.82),(1.04,0,0),(0,.30,.05),(0,0,-.07),'flat_keyboard_top',r=(0,0,1,1))
    for x in (-.42,.42):
        rod(m,(x,-.50,.80),(x,-.12,0),.012,'car_dark',7); rod(m,(x,-.14,.80),(x,-.52,0),.012,'car_dark',7)
    rod(m,(-.42,-.32,.40),(.42,-.32,.40),.008,'steel',6)
    m.box(.55,.88,-.55,-.30,0,.30,'flat_keyboard_amp',r=(0,0,1,1))
    pts=[(.45,-.30,.78),(.58,-.25,.45),(.50,-.38,.10),(.66,-.42,.03),(.72,-.40,.22)]
    for p,q in zip(pts,pts[1:]): rod(m,p,q,.006,'car_dark',6)
    stool(m,-.65,-.15,.48); keyboard_player_tip_case(m,0,-.95)
def paint():
    pic=Image.new('RGB',(512,256),(28,28,32)); d=ImageDraw.Draw(pic)
    d.rectangle((0,0,512,70),fill=(18,18,22))
    for i in range(36):
        x=i*14+4; d.rectangle((x,78,x+12,246),fill=(232,230,220),outline=(90,86,80))
        if i%7 not in (0,3): d.rectangle((x+8,78,x+17,170),fill=(12,12,14))
    d.rectangle((190,14,322,48),fill=(70,110,90))
    for i in range(12): d.ellipse((20+i*13,20,30+i*13,32),fill=(180,60,50) if i%4==0 else (200,200,200))
    amp=Image.new('RGB',(256,256),(32,30,28)); q=ImageDraw.Draw(amp)
    for i in range(46): q.line((0,58+i*4,256,58+i*4),fill=(66,60,50),width=2)
    q.rectangle((0,0,256,52),fill=(18,17,16))
    for i in range(5): q.ellipse((28+i*44,13,52+i*44,37),fill=(190,180,160))
    out=keyboard_player_tip_paint(); out.update({'flat_keyboard_top':pic,'flat_keyboard_amp':amp}); return out

def hear():
    # A soul ballad of ours on a cheap portable keyboard. The piano sound is sampled-bright and a
    # little too even, the strings underneath are the keyboard's own, and the amp adds its hiss.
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

    sounds.rng=np.random.default_rng(61)
    def key(dur,f,vel,r,kind=None):
        long=dur+1.6; t=t_of(secs(long))
        if kind=='pad':
            x=sum(np.sin(2*np.pi*f*m*t*(1+.0015*np.sin(2*np.pi*.4*t)))*a for m,a in [(1,1),(2,.4),(3,.15)])
            return (x*.3*np.clip(t/.4,0,1)*np.clip((dur+.3-t)/.4,0,1)*vel)[:,None]
        x=sum(np.sin(2*np.pi*f*m*t)*a*np.exp(-t/dec) for m,a,dec in [(1,1,1.2),(2,.5,.7),(3,.28,.4),(4,.14,.22),(5,.07,.12),(6,.035,.07)])
        x+=band(r.normal(0,1,(len(t),1)),1200,9000)[:,0]*np.exp(-t/.02)*.22
        return (x*.55*np.clip(t/.004,0,1)*vel)[:,None]
    beat=60/72; seconds=beat*64; notes=[]
    chords=[(41,[53,57,60]),(38,[50,53,57]),(43,[55,59,62]),(40,[52,55,59])]
    tune=[69,72,76,74,72,69,67,69,72,None,74,72,69,67,69,None,76,74,72,74,69,72,67,64,67,69,None,None,69,None,None,None]
    for bar in range(16):
        root,ch=chords[bar%4]; at=bar*4*beat
        notes.append((at,beat*3.6,root,.9))
        for m in ch: notes.append((at,beat*4,m,.34,'pad'))
        for i,s in enumerate((0,1.5,2,3.5)): notes.append((at+s*beat,beat,ch[i%3]+12,.42))
        for i in range(2):
            m=tune[(bar*2+i)%len(tune)]
            if m: notes.append((at+i*2*beat,beat*1.8,m,.92))
    x=render(seconds,human(notes,61,.010,.12),key,61)
    x+=band(noise(seconds),2500,10000)*.006
    return {'keyboard_player_close.ogg':loop_file(in_tiles(x,seconds,.18),.17),'keyboard_player_far.ogg':loop_file(shape(in_tiles(x,seconds,.82,3),low=3600),.17)}
