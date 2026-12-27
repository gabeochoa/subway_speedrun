"""A ticket machine: the touch beep, a card printing, and the hum of the cabinet."""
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
x=blank(.35); tone(x,0,1568,.25,.3,16); tone(x,0,3136,.12,.07,30); noise_burst(x,0,.03,.12,3,decay=90); write("ticket_touch",x)
x=blank(1.1); tone(x,0,1568,.2,.28,16)
rng=random.Random(6); last=0
for i in range(int(.08*RATE),int(.72*RATE)):
    t=i/RATE; last=last*.7+rng.uniform(-1,1)*.3
    v=last*.22*(1+math.sin(2*math.pi*34*t)*.7)+math.sin(2*math.pi*180*t)*.05
    x[i]=[v,v*.92]
tone(x,.76,1047,.3,.22,9); tone(x,.88,1568,.35,.18,9); write("ticket_card",x)
x=blank(4); rng=random.Random(12); a=0
for i in range(len(x)):
    t=i/RATE; a=a*.95+rng.uniform(-1,1)*.05; x[i]=[a*.5+math.sin(2*math.pi*120*t)*.06+math.sin(2*math.pi*60*t)*.05]*2
seam(x); write("ticket_hum",x,ogg=True)
