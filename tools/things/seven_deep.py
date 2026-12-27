# A train through eleven metres of concrete is mostly pressure: wheel rumble and motor hum with
# the top taken off, joints still faintly countable. The escalator is a chain of real steps, so
# its clanks repeat at the chain's own rate over a motor and a handrail hum.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng=np.random.default_rng(7); seconds=12.0; t=t_of(secs(seconds))
    x=level(noise_loop(seconds,260,24,tilt=.8),.30)+level(noise_loop(seconds,90,20,tilt=.4),.22)
    x+= (np.sin(2*np.pi*58*t)+.5*np.sin(2*np.pi*116*t)+.2*np.sin(2*np.pi*174*t))[:,None]*.075
    for when in np.arange(0,seconds,.72):
        y=band(noise(.16),55,420)*np.exp(-t_of(secs(.16))/.055)[:,None]
        for off in (0,.11): at=secs((when+off)%seconds); x[at:at+len(y)]+=np.repeat(y,2,axis=1)*.55 if at+len(y)<=len(x) else 0
    rumble=level(shape(x,low=420,high=18),.20)
    seconds=8.0; t=t_of(secs(seconds)); esc=level(noise_loop(seconds,900,55,tilt=.6),.10)+level(noise_loop(seconds,6500,1600,tilt=.25),.025)
    esc+=(np.sin(2*np.pi*96*t)+.45*np.sin(2*np.pi*192*t)+.16*np.sin(2*np.pi*288*t))[:,None]*.045
    for when in np.arange(0,seconds,.81):
        for off,how in ((0,1),(.09,.55),(.41,.7)):
            y=(band(noise(.11),240,5200)+tone(.11,118,decay=.05,attack=.002)*.7)*np.exp(-t_of(secs(.11))/.035)[:,None]
            at=secs(when+off)
            if at+len(y)<=len(esc): esc[at:at+len(y)]+=np.repeat(y,2,axis=1)*how*.22
    for z in (rumble,esc):
        n=secs(.004);w=(.5-.5*np.cos(np.linspace(0,np.pi,n)))[:,None];z[:n]*=w;z[-n:]*=w[::-1]
    return {'seven_rumble.ogg':rumble,'seven_escalator.ogg':level(esc,.16)}
