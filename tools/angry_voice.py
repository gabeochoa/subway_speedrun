# Wordless angry talking, made with the preacher's formant syllables but without his bullhorn.
import numpy as np, wave, struct
SR=44100; VOWELS=[(730,1090,2440),(570,840,2410),(530,1840,2480),(440,1020,2240)]
def syl(dur,f0,vel,v):
 t=np.arange(int((dur+.06)*SR))/SR; f=f0*(1+.08*np.sin(np.pi*np.clip(t/dur,0,1))+.12*np.clip((t-dur*.5)/max(dur*.5,.01),0,1)); ph=2*np.pi*np.cumsum(f)/SR; x=np.zeros(len(t))
 for k in range(1,34):
  fk=f0*k
  if fk>7500:break
  amp=1/k**1.2*(.2+sum(g*np.exp(-.5*(np.log2(fk/fc)/.32)**2) for fc,g in zip(VOWELS[v%4],(1.5,.95,.4))));x+=amp*np.sin(k*ph+.4*k)
 env=np.clip(t/.012,0,1)**.7*np.clip((dur+.035-t)/.06,0,1)**1.1;return x/max(abs(x).max(),1e-9)*env*vel
def make(name,f0,seconds,seed):
 r=np.random.default_rng(seed);x=np.zeros(int(seconds*SR));t=0.;v=0
 while t<seconds-.18:
  d=float(r.uniform(.09,.15));y=syl(d,f0*r.uniform(.95,1.12)*(1+.08*t/seconds),.9,v);v+=1;i=int(t*SR);x[i:i+len(y)]+=y[:len(x)-i];t+=d+float(r.uniform(.02,.07))
 x=np.tanh(x*1.4)/1.4*.55
 with wave.open(f'resources/sounds/{name}.wav','wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((x*32767).astype('<i2').tobytes())
for i,f0 in enumerate([105,150,205,260]):
 make(f'angry{ i}',f0,2.5,i+1);make(f'angry_short{i}',f0*1.08,.45,i+9)
