# A switching supply and a backlight. The whine wanders a few hertz as the picture changes,
# which keeps it from sounding like a test tone, and the mains harmonics sit far below it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def hear():
    sounds.rng=np.random.default_rng(60); seconds=10.0;t=t_of(secs(seconds));x=np.zeros((len(t),2))
    for c in range(2):
        f=7180+c*23+35*np.sin(2*np.pi*3*t/seconds+c)+12*np.sin(2*np.pi*11*t/seconds)
        x[:,c]=np.sin(2*np.pi*np.cumsum(f)/SR)*.55+np.sin(2*np.pi*np.cumsum(f/2)/SR)*.18
        x[:,c]+=(np.sin(2*np.pi*120*t)+.4*np.sin(2*np.pi*240*t)+.15*np.sin(2*np.pi*360*t))*.10
    x*= (1+.12*np.sin(2*np.pi*5*t/seconds))[:,None]
    x+=level(noise_loop(seconds,9000,3500,tilt=.1),.018)
    n=secs(.004);w=(.5-.5*np.cos(np.linspace(0,np.pi,n)))[:,None];x[:n]*=w;x[-n:]*=w[::-1]
    return {'screens_hum.ogg':level(x,.11)}
