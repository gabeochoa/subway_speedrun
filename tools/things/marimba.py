
# A marimba: graduated bars, resonator tubes underneath, and four mallets.

def marimba_tip_case(m, x=.55, d=-.75, mat='soft_marimba_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_marimba_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_marimba_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def marimba_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_marimba_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_marimba_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_marimba_tip_bill':bill}

def build(m):
    for i in range(18):
        x=-.68+i*.08; long=.46-i*.012
        m.box(x,x+.062,-.35-long/2,-.35+long/2,.86,.90,'wood_marimba',r=(i/18,0,(i+1)/18,1))
        rod(m,(x+.03,-.35,.84),(x+.03,-.35,.84-(.58-i*.022)),.018,'brushed',9)
    for i in range(12):
        x=-.60+i*.10; m.box(x,x+.06,-.62,-.42,.94,.975,'car_dark',r=(0,0,1,1))
    for x in (-.72,.72):
        rod(m,(x,-.60,.86),(x,-.62,0),.016,'car_dark',7); rod(m,(x,-.12,.86),(x,-.10,0),.016,'car_dark',7)
        disc(m,(x,-.62,.035),.045,'car_dark',(0,0,1,1),10); disc(m,(x,-.10,.035),.045,'car_dark',(0,0,1,1),10)
    for x,h in ((-.20,1.08),(-.10,1.14),(.16,1.14),(.27,1.08)):
        rod(m,(x,-.22,h),(x*1.5,-.42,.93),.005,'wood',6); ball(m,(x*1.5,-.43,.925),(.026,.022,.022),'soft_marimba_yarn',(0,0,1,1),9,6)
    marimba_tip_case(m,.75,-.90)
def paint():
    a=np.zeros((256,128,3),'f4'); a[:]= (.46,.20,.08); a*=(.82+noise(256,128,[(24,1)],4)*.25)[...,None]
    out=marimba_tip_paint(); out.update({'wood_marimba':a,'soft_marimba_yarn':np.full((64,64,3),(.15,.30,.55),'f4')}); return out

def hear():
    # A tune of ours in F, four mallets. A marimba bar has its fundamental tuned with the fourth
    # and tenth partials, and the resonator under it keeps the bottom singing.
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

    sounds.rng=np.random.default_rng(65)
    def bar(dur,f,vel,r,_=None):
        t=t_of(secs(dur+1.6)); x=sum(np.sin(2*np.pi*f*m*t)*a*np.exp(-t/dec) for m,a,dec in [(1,1,.85),(4,.34,.30),(10,.10,.12),(2.7,.06,.08)])
        x+=band(r.normal(0,1,(len(t),1)),900,7000)[:,0]*np.exp(-t/.018)*.22
        return (x*np.clip(t/.003,0,1)*vel)[:,None]
    beat=60/96; seconds=beat*64; notes=[]
    chords=[[41,53,57,60],[38,50,53,57],[43,55,59,62],[41,53,57,60]]
    tune=[72,76,77,76,74,72,74,76,72,None,69,72,74,None,None,None,77,76,74,76,72,74,69,67,69,72,None,None,72,None,None,None]
    for bar_ in range(16):
        ch=chords[bar_%4]; at=bar_*4*beat
        notes.append((at,beat*3,ch[0]+12,.85))
        for i in range(8):
            notes.append((at+i*beat/2,beat,ch[1+(i%3)]+12,.34))
            m=tune[(bar_*2+i//4)%len(tune)] if i%4==0 else None
            if m: notes.append((at+i*beat/2,beat*2,m,.95))
    x=render(seconds,human(notes,65,.008,.13),bar,65)
    return {'marimba_close.ogg':loop_file(in_tiles(x,seconds,.22),.17),'marimba_far.ogg':loop_file(shape(in_tiles(x,seconds,.85,3.2),low=4200),.17)}
