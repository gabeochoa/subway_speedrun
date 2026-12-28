# A trumpet on another level. Concrete and distance take the edge off, so what arrives is the
# fundamental, a few harmonics and a very long tail of tile.
def hear():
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
    sounds.rng=np.random.default_rng(44)
    def trumpet(dur,f,vel,r,_=None):
        long=dur+.6; t=t_of(secs(long)); vib=1+.005*np.sin(2*np.pi*5.3*t)*np.clip((t-.3)/.5,0,1)
        ph=2*np.pi*np.cumsum(f*vib*(1-.004*np.exp(-t*9)))/SR
        x=sum(np.sin(k*ph+.2*np.sin(ph))*a for k,a in [(1,1),(2,.72),(3,.48),(4,.30),(5,.18),(6,.10),(7,.06),(8,.035)])
        x+=band(r.normal(0,1,(len(t),1)),700,6000)[:,0]*.06*np.exp(-t*4)
        return (x*.5*np.clip(t/.06,0,1)*np.clip((dur+.15-t)/.2,0,1)*vel)[:,None]
    beat=60/62; seconds=beat*32; notes=[]; line=[58,None,62,65,None,63,62,None,58,None,None,None,60,62,65,68,None,65,63,62,58,None,None,None,None,None,None,None,None,None,None,None]
    i=0
    while i<len(line):
        j=i+1
        while j<len(line) and line[j] is None: j+=1
        if line[i]: notes.append((i*beat,(j-i)*beat*.94,line[i],.9))
        i=j
    x=render(seconds,human(notes,44,.014,.09),trumpet,44)
    return {'trumpet_far_away.wav':peak(shape(room(x,wet=.92,seconds=3.8),low=2400),.66)}
