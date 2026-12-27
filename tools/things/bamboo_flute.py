
# A bamboo flute held across the face, with a cloth roll and a second flute beside the case.

def bamboo_flute_tip_case(m, x=.55, d=-.75, mat='soft_bamboo_flute_tip_case'):
    m.box(x-.24, x+.24, d-.16, d+.16, 0, .07, mat, r=(0,0,1,1))
    m.box(x-.21, x+.21, d-.13, d+.13, .07, .085, 'soft_bamboo_flute_tip_velvet', r=(0,0,1,1))
    rr=np.random.default_rng(11)
    for _ in range(16): disc(m,(float(x+rr.uniform(-.17,.17)),float(d+rr.uniform(-.09,.09)),.09),.013,'brushed',(0,0,1,1),9)
    for a,b in ((x-.08,d), (x+.09,d+.04)): m.box(a-.07,a+.07,b-.03,b+.03,.088,.093,'flat_bamboo_flute_tip_bill',r=(0,0,1,1))
def stool(m, x=0, d=.08, h=.45):
    disc(m,(x,d,h),.17,'car_dark',(0,0,1,1),16)
    for a,b in ((-.14,-.14),(.14,-.14),(-.14,.14),(.14,.14)): rod(m,(x+a*.8,d+b*.8,h-.02),(x+a,d+b,0),.012,'steel',7)
def bamboo_flute_tip_paint():
    bill=Image.new('RGB',(128,128),(196,204,186)); q=ImageDraw.Draw(bill)
    q.rectangle((4,20,124,108),outline=(90,112,92),width=3); q.ellipse((46,38,82,90),outline=(90,112,92),width=3); q.text((10,26),'5',font=font(22),fill=(70,92,74))
    return {'soft_bamboo_flute_tip_case':np.full((128,128,3),(.09,.08,.07),'f4')*(.85+.25*noise(128,128,[(14,1)],3))[...,None],
            'soft_bamboo_flute_tip_velvet':np.full((128,128,3),(.22,.08,.12),'f4')*(.8+.35*noise(128,128,[(9,1)],7))[...,None],'flat_bamboo_flute_tip_bill':bill}

def build(m):
    rod(m,(.10,-.18,1.415),(-.50,-.18,1.40),.014,'wood_bamboo',10,r2=.012)
    for x in (-.42,-.26,-.10,.04): rod(m,(x,-.20,1.405),(x,-.16,1.41),.016,'car_dark',8)
    for i in range(6): disc(m,(-.38+i*.07,-.198,1.415),.008,'car_dark',(0,0,1,1),7)
    rod(m,(-.48,-.18,1.40),(-.44,-.16,1.28),.006,'red_steel',6)   # tassel
    bamboo_flute_tip_case(m,.35,-.80)
    ball(m,(-.48,-.55,.06),(.24,.07,.06),'soft_bamboo_cloth',(0,0,1,1),12,7,flat=.6)
    rod(m,(-.65,-.42,.10),(-.20,-.50,.10),.011,'wood_bamboo',8)
def paint():
    a=np.zeros((128,128,3),'f4'); a[:]= (.72,.58,.34); a*=(.86+noise(128,128,[(20,1)],3)*.2)[...,None]
    out=bamboo_flute_tip_paint(); out.update({'wood_bamboo':a,'soft_bamboo_cloth':np.full((128,128,3),(.18,.24,.20),'f4')}); return out

def hear():
    # A pentatonic tune of ours with room between phrases. Breath is half the instrument: an air
    # column, edge noise on every attack, and fingers shading the pitch.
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

    sounds.rng=np.random.default_rng(91)
    def flute(dur,f,vel,r,_=None):
        long=dur+.5; t=t_of(secs(long)); vib=1+.006*np.sin(2*np.pi*5.1*t)*np.clip((t-.3)/.4,0,1)
        freq=f*vib*(1-.008*np.exp(-t*12)); ph=2*np.pi*np.cumsum(freq)/SR
        x=np.sin(ph)+.22*np.sin(2*ph)+.06*np.sin(3*ph)+.018*np.sin(4*ph)
        air=band(r.normal(0,1,(len(t),1)),1800,11000)[:,0]*(.16*np.exp(-t*6)+.045)
        return ((x*.65+air)*np.clip(t/.07,0,1)*np.clip((dur+.12-t)/.18,0,1)*vel)[:,None]
    beat=60/76; seconds=beat*64; notes=[]
    line=[74,79,81,79,76,None,74,76,79,None,None,76,74,72,74,None,69,72,74,None,None,None,74,79,84,81,79,76,81,79,76,74,76,None,74,72,69,72,74,None,None,None,74,None,None,None]
    i=0
    while i<len(line):
        j=i+1
        while j<len(line) and line[j] is None: j+=1
        if line[i]:
            notes.append((i*beat*1.35,(j-i)*beat*1.2,line[i],.9))
            if i%8==0: notes.append((i*beat*1.35-.16,.18,line[i]+2,.45))
        i=j
    x=render(seconds,human(notes,91,.018,.13),flute,91)
    return {'bamboo_flute_close.ogg':loop_file(in_tiles(x,seconds,.22),.16),'bamboo_flute_far.ogg':loop_file(shape(in_tiles(x,seconds,.9,3.6),low=4200),.16)}
