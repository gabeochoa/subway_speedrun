"""What the track of words sounds like: rail joints under the train, and the rolling that goes with them."""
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
def joint(x, at, loud=1.0, seed=3, pan=.5):
    rng=random.Random(seed); last=0
    # Two axles over the same joint, which is the sound everybody knows.
    for off,gain in ((0,1),(.085,.82)):
        for i in range(int((at+off)*RATE), min(len(x), int((at+off+.32)*RATE))):
            t=i/RATE-at-off; last=last*.55+rng.uniform(-1,1)*.45
            v=(last*1.8*math.exp(-t*95) + math.sin(2*math.pi*118*t)*math.exp(-t*26)*.9 + math.sin(2*math.pi*1240*t)*math.exp(-t*70)*.22 + math.sin(2*math.pi*2870*t)*math.exp(-t*120)*.1)*loud*gain*min(1,t/.0015)
            x[i][0]+=v*(1-pan*.4); x[i][1]+=v*(.6+pan*.4)
def tone(x,at,hz,length,loud):
    for i in range(int(at*RATE),min(len(x),int((at+length)*RATE))):
        t=i/RATE-at; v=(math.sin(2*math.pi*hz*t)+.3*math.sin(2*math.pi*hz*2*t)+.08*math.sin(2*math.pi*hz*3.02*t))*loud*math.exp(-t*5.5)*min(1,t/.006)
        x[i][0]+=v; x[i][1]+=v
x=blank(.55); joint(x,0,1,5); joint(x,.19,.55,9); write("rally_rail",x)
# Picking is the train arriving: joints slowing down, brakes, then the two notes of the doors.
x=blank(1.15)
for at,loud in ((0,.9),(.13,.8),(.29,.66),(.48,.45)): joint(x,at,loud,int(at*100)+2)
rng=random.Random(21); last=0
for i in range(len(x)):
    t=i/RATE; last=last*.93+rng.uniform(-1,1)*.07
    v=last*.5*math.exp(-max(0,t-.1)*4)*(1 if t<.55 else math.exp(-(t-.55)*14))
    x[i][0]+=v; x[i][1]+=v*.9
tone(x,.58,659,.5,.22); tone(x,.74,523,.45,.2); write("rally_pick",x)
# Rolling, four seconds of it, made to go round: the joints come at a walking pace and the ends meet.
x=blank(4); rng=random.Random(31); a=b=0
for i in range(len(x)):
    t=i/RATE; a=a*.90+rng.uniform(-1,1)*.10; b=b*.55+rng.uniform(-1,1)*.45
    v=a*.75+b*.10+math.sin(2*math.pi*58*t)*.05
    x[i]=[v,v*.94]
for k in range(8): joint(x,k*.5+.02,.42,k*7+1,.5)
for i in range(RATE//4):  # the seam
    k=i/(RATE//4); x[i]=[x[i][0]*k+x[-RATE//4+i][0]*(1-k), x[i][1]*k+x[-RATE//4+i][1]*(1-k)]
write("rally_rolling",x,ogg=True)
