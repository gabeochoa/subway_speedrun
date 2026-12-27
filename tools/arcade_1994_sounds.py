"""A cabinet in 1994: blips, an arpeggio, and a tune that goes round."""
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
Hz=lambda n:440*2**((n-69)/12)
x=blank(.35); tone(x,0,Hz(88),.18,.22,18,shape="square"); tone(x,.035,Hz(95),.15,.14,22,shape="square"); write("arcade_move",x)
x=blank(.9)
for k,n in enumerate((72,76,79,84,88)): tone(x,k*.065,Hz(n),.5,.2,8,shape="square")
tone(x,.36,Hz(96),.5,.16,7,shape="square"); write("arcade_pick",x)
# Eight bars at a walking pace: a bass line that hurries, a melody over it, and hats.
x=blank(8); bass=(45,45,52,45,43,43,50,43,41,41,48,41,43,43,50,52)
melody=(76,0,79,81,79,76,72,0,74,0,76,74,72,69,72,0,76,0,79,81,84,81,79,76,79,76,74,72,74,0,0,0)
for bar in range(4):
    for k in range(16):
        at=bar*2+k*.125
        if k%2==0: tone(x,at,Hz(bass[(bar*4+k//4)%16]-12),.2,.3,10,shape="tri")
        n=melody[(bar*8+k//2)%32] if k%2==0 else 0
        if n: tone(x,at,Hz(n),.26,.14,7,shape="square")
        if k%4==2: noise_burst(x,at,.05,.16,bar*20+k,soft=.2,decay=90)
        if k%8==0: thump(x,at,72,.18,.5)
write("arcade_tune",x,ogg=True)
