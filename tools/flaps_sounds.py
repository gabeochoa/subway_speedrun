"""A split-flap board: one row turning, the whole board turning, and the hall it hangs in."""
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
def clatter(x, start, seconds, many, seed=1):
    rng=random.Random(seed)
    for k in range(many):
        at=start+rng.random()*seconds*(1-k/many*.25)
        noise_burst(x,at,.05,rng.uniform(.12,.4),seed+k,rng.random(),.35,130)
        tone(x,at,rng.choice([1800,2400,3100,4200]),.05,.05,90,rng.random())
x=blank(.5); clatter(x,0,.22,46,3); thump(x,0,110,.18,.25); write("flaps_row",x)
x=blank(1.35); clatter(x,0,.82,340,17); thump(x,.86,88,.3,.5); tone(x,.9,660,.4,.1,7); write("flaps_board",x)
# A big room: air, a low hum, and somebody far away now and then.
x=blank(6); rng=random.Random(9); a=b=0
for i in range(len(x)):
    t=i/RATE; a=a*.94+rng.uniform(-1,1)*.06; b=b*.75+rng.uniform(-1,1)*.25
    x[i]=[a*.8+b*.08+math.sin(2*math.pi*60*t)*.035, a*.75+b*.07]
for at in (1.2,3.7,5.1): clatter(x,at,.3,26,int(at*10))
seam(x); write("flaps_hall",x,ogg=True)
