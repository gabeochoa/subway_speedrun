# Dense wheel roar in a sharp curve: rumble under 210 hertz, steady roar to 1500, trucks
# passing, and a soft limiter so it is loud without the peaks doing it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng = np.random.default_rng(456); r = np.random.default_rng(456)
    roll = level(noise_loop(9, 210, 36, tilt=.15), .36) + level(noise_loop(9, 1500, 380, tilt=.35), .24) + level(noise_loop(9, 540, 150, tilt=.3), .19)
    t = t_of(len(roll)); roll *= (1 + .20*np.sin(2*np.pi*1.4*t) + .11*np.sin(2*np.pi*5.6*t+1))[:,None]
    for at in np.arange(0, 9, .75):
        for axle in (0, .12):
            k=secs(float(at+axle)); n=secs(.16); u=t_of(n)
            thump=np.repeat((np.sin(2*np.pi*(64-18*u)*u)*np.exp(-u/.045))[:,None]*.5,2,axis=1)
            thump+=shape(r.normal(0,1,(n,2)),low=900,high=85)*np.exp(-u/.025)[:,None]*.22
            roll[k:k+n]+=thump[:len(roll)-k]
    return {'lex_roll.ogg': peak(np.tanh(roll*3.2)/np.tanh(3.2), .78)}
