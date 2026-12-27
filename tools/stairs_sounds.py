"""Stairs: shoes on concrete, and the street getting louder at the top."""
import math, random, struct, subprocess, wave
from pathlib import Path
RATE = 48000; OUT = Path(__file__).resolve().parent.parent / "resources/sounds"
def write(name, x, ogg=False):
    peak = max(1e-6, max(abs(v) for s in x for v in s)); path = OUT / f"{name}.wav"
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes(b"".join(struct.pack("<hh", int(max(-1,min(1,a/peak*.88))*32767), int(max(-1,min(1,b/peak*.88))*32767)) for a,b in x))
    if ogg: subprocess.run(["ffmpeg","-v","error","-y","-i",str(path),"-c:a","vorbis","-q:a","5","-strict","-2",str(path.with_suffix('.ogg'))],check=True); path.unlink()
def blank(s): return [[0.0,0.0] for _ in range(int(s*RATE))]
def add(x,i,v,pan=.5):
    if 0 <= i < len(x): x[i][0]+=v*(1.2-pan*.4); x[i][1]+=v*(.8+pan*.4)
def tone(x,at,hz,length,loud,decay=5.5,pan=.5,shape="sine"):
    for i in range(int(at*RATE),min(len(x),int((at+length)*RATE))):
        t=i/RATE-at
        if shape=="square": v=(1 if math.sin(2*math.pi*hz*t)>0 else -1)*.6+.25*(1 if math.sin(2*math.pi*hz*2*t)>0 else -1)
        elif shape=="tri": v=2*abs(2*(hz*t-math.floor(hz*t+.5)))-1
        else: v=math.sin(2*math.pi*hz*t)+.3*math.sin(2*math.pi*hz*2*t)+.08*math.sin(2*math.pi*hz*3.02*t)
        add(x,i,v*loud*math.exp(-t*decay)*min(1,t/.005),pan)
def noise_burst(x,at,length,loud,seed=3,pan=.5,soft=.55,decay=60):
    rng=random.Random(seed); last=0
    for i in range(int(at*RATE),min(len(x),int((at+length)*RATE))):
        t=i/RATE-at; last=last*soft+rng.uniform(-1,1)*(1-soft)
        add(x,i,last*2.2*loud*math.exp(-t*decay)*min(1,t/.0015),pan)
def thump(x,at,hz,length,loud,pan=.5):
    for i in range(int(at*RATE),min(len(x),int((at+length)*RATE))):
        t=i/RATE-at; add(x,i,math.sin(2*math.pi*hz*(1-t*1.4)*t)*loud*math.exp(-t*18)*min(1,t/.003),pan)
def seam(x):
    n=RATE//4
    for i in range(n):
        k=i/n; x[i]=[x[i][0]*k+x[-n+i][0]*(1-k),x[i][1]*k+x[-n+i][1]*(1-k)]
def step(x,at,loud=1,seed=3,pan=.5):
    noise_burst(x,at,.09,.55*loud,seed,pan,soft=.62,decay=55)
    thump(x,at,86,.22,.5*loud,pan)
    noise_burst(x,at+.16,.14,.18*loud,seed+4,1-pan,soft=.85,decay=18)  # the echo up the flight
x=blank(.8); step(x,0,1,3,.42); step(x,.24,.85,9,.58); write("stairs_step",x)
x=blank(1.4)
for k in range(5): step(x,k*.17,.7+k*.08,k*3+1,.42 if k%2 else .58)
rng=random.Random(19); a=0
for i in range(len(x)):
    a=a*.93+rng.uniform(-1,1)*.07; t=i/RATE
    if t>.6: x[i][0]+=a*.5*(t-.6); x[i][1]+=a*.45*(t-.6)
tone(x,.95,1047,.4,.1,9); write("stairs_street",x)
x=blank(6); rng=random.Random(27); a=b=0
for i in range(len(x)):
    a=a*.94+rng.uniform(-1,1)*.06; b=b*.8+rng.uniform(-1,1)*.2; x[i]=[a*.7+b*.07,a*.66+b*.06]
for at in (.8,2.9,4.6): step(x,at,.35,int(at*10))
seam(x); write("stairs_hall",x,ogg=True)
