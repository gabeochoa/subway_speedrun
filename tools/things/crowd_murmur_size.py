# Formant syllables with no words in them, at two densities. Near voices leave gaps between
# people. The packed layer has too many to follow, plus shoes, coats and bags underneath.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng=np.random.default_rng(45)
    def crowd(seconds,people,feet):
        r=np.random.default_rng(people);x=np.zeros((secs(seconds),2))
        for i in range(people):
            at=r.uniform(0,seconds-.4);long=r.uniform(.08,.24);f0=r.uniform(82,245);t=t_of(secs(long))
            buzz=sum(np.sin(2*np.pi*(f0*m+r.uniform(-7,7))*t+r.uniform(0,6.28))*a for m,a in [(1,.45),(2,1),(3,.78),(4,.42),(6,.18),(8,.08)])
            y=band((buzz+r.normal(0,.38,len(t)))[:,None],240,3600)[:,0]*np.sin(np.pi*t/long)**1.4
            pan=r.uniform(.05,.95);x[secs(at):secs(at)+len(y)]+=y[:,None]*np.array([pan,1-pan])*r.uniform(.3,1.05)
        x=level(x,.17)
        if feet:
            x+=level(noise_loop(seconds,4800,180,tilt=.55),.055)
            r=np.random.default_rng(9)
            for i in range(260):
                at=r.uniform(0,seconds-.1);y=band(r.normal(0,1,(secs(.07),1)),180,4200)[:,0]*np.exp(-t_of(secs(.07))/.022)
                pan=r.uniform(.1,.9);x[secs(at):secs(at)+len(y)]+=y[:,None]*np.array([pan,1-pan])*.10
        n=secs(.004);w=(.5-.5*np.cos(np.linspace(0,np.pi,n)))[:,None];x[:n]*=w;x[-n:]*=w[::-1];return x
    return {'crowd_near_voices.ogg':crowd(18,150,False),'crowd_packed.ogg':crowd(18,1100,True)}
