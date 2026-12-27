# Only what each room gives back, never the shoe itself. A big tiled hall has sparse early bounces
# and a diffuse tail that gets duller as it dies. Parallel walls on the ramp make a regular flutter.
# Lower, narrower passages keep the low thump and lose nearly everything else.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(42); r = np.random.default_rng(42); out = {}
    rooms = {
      'big': (1.25, .28, [(180,900,.9),(700,2600,.75),(2200,6500,.42)], [(.045,.65),(.089,.52),(.141,.42),(.218,.30),(.34,.20)]),
      'platform': (.75, .16, [(170,800,.9),(650,2200,.55),(1900,4800,.22)], [(.032,.45),(.071,.30),(.128,.18)]),
      'passage': (.42, .09, [(150,650,1.0),(550,1500,.38)], [(.025,.35),(.058,.18)]),
    }
    for name,(long,decay,bands,early) in rooms.items():
        for k in range(3):
            t=t_of(secs(long)); x=np.zeros((len(t),2))
            for lo,hi,how in bands:
                # high bands die first, because tile and coats keep taking the top off every bounce
                life=decay*(.45 if lo>1500 else .75 if lo>500 else 1.0)
                x += band(r.normal(0,1,(len(t),2)),lo,hi)*(how*np.exp(-np.maximum(t-.025,0)/life)*np.minimum(1,np.maximum(t-.018,0)/.025))[:,None]
            for when,how in early:
                for c in range(2):
                    y=band(r.normal(0,1,(secs(.09),1)),220,5500)[:,0]*np.exp(-t_of(secs(.09))/.025)
                    at=secs(when+c*.006+r.uniform(-.003,.003)); x[at:at+len(y),c]+=y*how*2.2
            out[f'halls_by_size_{name}{k}.wav']=peak(fade(x,.001,.25),.58 if name=='big' else .46)
    for k in range(3):
        parts=[]
        for n in range(12):
            when=.024+n*.0285; y=band(r.normal(0,1,(secs(.055),2)),300,7000/(1+n*.10))
            y*=np.exp(-t_of(secs(.055))/.016)[:,None]
            parts.append((when,y*(.84**n)*1.7))
        x=mix(*parts); t=t_of(len(x)); x+=band(r.normal(0,1,x.shape),180,1800)*(.22*np.exp(-t/.13))[:,None]
        out[f'halls_by_size_ramp{k}.wav']=peak(fade(x,.001,.15),.56)
    return out
