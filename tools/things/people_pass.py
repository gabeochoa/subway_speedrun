# One person passing close, saying something to somebody else. Formants and syllables with no
# words in them, dark enough that there is nothing to understand.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *
def hear():
    out={}
    for k,f0 in enumerate([92,112,128,178,205,232]):
        r=np.random.default_rng(700+k); long=2.2; x=np.zeros((secs(long),1)); at=.05
        while at<long-.25:
            dur=r.uniform(.09,.22); t=t_of(secs(dur)); f=f0*r.uniform(.92,1.14)*(1+.08*np.sin(2*np.pi*2*t/dur))
            ph=2*np.pi*np.cumsum(f)/SR
            buzz=sum(np.sin(m*ph+r.uniform(0,6.28))*a for m,a in [(1,.5),(2,1),(3,.72),(4,.38),(6,.15),(8,.06)])
            y=band((buzz+r.normal(0,.22,len(t)))[:,None],220,1900)*np.sin(np.pi*t/dur)[:,None]**1.3
            i=secs(at); x[i:i+len(y)]+=y*r.uniform(.55,1)
            at+=dur+r.uniform(.02,.16) if r.random()>.18 else dur+r.uniform(.25,.45)
        out[f'people_pass{k}.wav']=peak(room(x,wet=.22,seconds=.7),.55)
    return out
