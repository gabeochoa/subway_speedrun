# Inside a car against the walks: low body through the floor and walls, not hiss. Trucks and
# motors under 300 hertz, with the car shell drumming a little over them.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *
def hear():
    sounds.rng=np.random.default_rng(142); seconds=11.0; t=t_of(secs(seconds))
    x=level(noise_loop(seconds,190,32,tilt=.5),.30)+level(noise_loop(seconds,620,140,tilt=.6),.10)
    x+=(np.sin(2*np.pi*58*t)+.45*np.sin(2*np.pi*116*t+1)+.14*np.sin(2*np.pi*174*t))[:,None]*.035
    x*=(1+.10*np.sin(2*np.pi*1.7*t)+.06*np.sin(2*np.pi*4.3*t+1))[:,None]
    return {'car_body.ogg':peak(np.tanh(x*2.4)/np.tanh(2.4),.72)}
