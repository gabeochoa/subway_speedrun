# The body of the station against the walks: ventilation and trains elsewhere at 125 to 250 Hz,
# never quite still and never an event. Two loops of different lengths, so their slow swells only
# line up again after half an hour.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sounds
from sounds import *

def layer(seconds, seed, top):
    sounds.rng = np.random.default_rng(seed)
    t = t_of(secs(seconds))
    x = level(noise_loop(seconds, top, 38, tilt=.8), .8) + level(noise_loop(seconds, 520, 160, tilt=.4), .22)
    # Ventilation machinery, felt more than heard, and swells that stay under two decibels.
    hum = sum(np.sin(2*np.pi*f*t+p)*a for f,a,p in [(60,.05,0),(120,.035,1.2),(180,.012,2.0)])
    swell = 1 + .07*np.sin(2*np.pi*3*t/seconds+1) + .045*np.sin(2*np.pi*7*t/seconds) + .025*np.sin(2*np.pi*13*t/seconds+2)
    return level((x+hum[:,None])*swell[:,None], .16)

def hear():
    return {'station_roar_a.ogg': layer(37, 125, 300), 'station_roar_b.ogg': layer(53, 250, 240)}
