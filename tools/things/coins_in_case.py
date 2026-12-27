# Two coins, not a cash register. Each is struck metal with inharmonic partials, a soft landing
# in cloth first, then a smaller bounce against the coins that were already there.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng=np.random.default_rng(25)
    def coin(f):
        long=.7;t=t_of(secs(long));x=sum(tone(long,f*m,decay=.22/m**.5,attack=.001)*a for m,a in [(1,1),(1.48,.7),(2.09,.48),(2.94,.25),(4.2,.10)])
        return x+band(noise(long),3000,12000)*np.exp(-t/.012)[:,None]*.5
    x=mix((0,band(noise(.08),180,1800)*np.exp(-t_of(secs(.08))/.025)[:,None]*.5),(.012,coin(3420)),(.11,coin(4180)*.55),(.19,coin(3420)*.28),(.27,coin(5100)*.12))
    return {'coins_in_case.wav':peak(room(x,wet=.30,seconds=1.2),.62)}
