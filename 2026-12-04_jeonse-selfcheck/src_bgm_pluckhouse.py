import numpy as np, json, wave
import sys
SR=44100; DUR=float(sys.argv[1]) if len(sys.argv)>1 else 49.0; N=int(SR*DUR)
rng=np.random.default_rng(7)
mix=np.zeros((N,2))
bpm=112; beat=60/bpm; bar=beat*4
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*g
    mix[i:j,0]+=s*(1-pan)/1.0 if pan>0 else s
    mix[i:j,1]+=s*(1+pan) if pan<0 else s
def env(n,a=0.005,d=0.2):
    t=np.arange(n)/SR; e=np.minimum(1,t/a)*np.exp(-t/d); return e
def tone(f,l,kind='saw',a=0.005,d=0.3):
    n=int(l*SR); t=np.arange(n)/SR
    if kind=='sine': w=np.sin(2*np.pi*f*t)
    elif kind=='tri': w=2/np.pi*np.arcsin(np.sin(2*np.pi*f*t))
    else:
        w=sum(np.sin(2*np.pi*f*k*t)/k*(0.9**k) for k in range(1,9))*0.6
    return w*env(n,a,d)
def nt(m): return 440*2**((m-69)/12)
# progression (Dmaj-ish bright): D - Bm - G - A
prog=[[62,66,69,73],[59,62,66,69],[55,59,62,66],[57,61,64,69]]
roots=[38,35,31,33]
nbars=int(DUR/bar)+1
kick=None
kn=int(0.35*SR); kt=np.arange(kn)/SR
kick=np.sin(2*np.pi*(45*kt+60*(1-np.exp(-kt*30))/30*1))*np.exp(-kt*9)
kick=np.sin(2*np.pi*np.cumsum(50+90*np.exp(-kt*35))/SR)*np.exp(-kt*8)
hat=rng.standard_normal(int(0.05*SR)); hat=np.diff(np.concatenate([[0],hat]))*env(len(hat),0.001,0.012)
clap=rng.standard_normal(int(0.2*SR))*env(int(0.2*SR),0.002,0.06); clap=np.convolve(clap,np.ones(6)/6,'same')
for b in range(nbars):
    t0=b*bar; c=prog[b%4]; r=roots[b%4]
    intro = t0<bar*1-0.01
    # pad
    for m in c: add(tone(nt(m),bar,'tri',0.25,1.8)*0.05,t0,0,1)
    # pluck arp 16ths
    pat=[0,2,1,3,2,1,3,2, 0,2,1,3,2,3,1,2]
    for k,ix in enumerate(pat):
        m=c[ix]+12
        add(tone(nt(m),0.25,'saw',0.002,0.09)*0.07,t0+k*beat/4,0.3 if k%2 else -0.3)
    if not intro:
        for q in range(4):
            add(kick*0.55,t0+q*beat)
            add(hat*0.22,t0+q*beat+beat/2,0.2)
            add(hat*0.10,t0+q*beat+beat*0.25,-0.2)
            add(hat*0.10,t0+q*beat+beat*0.75,-0.2)
        add(clap*0.25,t0+beat); add(clap*0.25,t0+3*beat)
    # bass
    for q in [0,1.5,2,3,3.5]:
        add(tone(nt(r),beat*0.45,'saw',0.003,0.18)*0.16,t0+q*beat)
        add(tone(nt(r),beat*0.45,'sine',0.003,0.25)*0.25,t0+q*beat)
# lowpass-ish smoothing of music
from numpy.fft import rfft, irfft
# master fade
fade=np.ones(N); fi=int(0.3*SR); fo=int(2.2*SR)
fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
music=mix*fade[:,None]
music/=np.max(np.abs(music)); music*=0.55
# SFX
sfx=np.zeros((N,2)); mix=sfx
def ding():
    a=tone(nt(88),0.5,'sine',0.002,0.18); b=tone(nt(93),0.6,'sine',0.002,0.25)
    o=np.zeros(int(0.7*SR)); o[:len(a)]+=a; s=int(0.08*SR); o[s:s+len(b)]+=b; return o*0.5
def buzz():
    n=int(0.45*SR); t=np.arange(n)/SR; f=220-120*t
    w=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.5+np.sin(2*np.pi*np.cumsum(f/2)/SR)
    return w*env(n,0.003,0.2)*0.35
def pop():
    n=int(0.12*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*np.cumsum(900-600*t*8)/SR)*np.exp(-t*40)*0.5
def swoosh():
    n=int(0.35*SR); w=rng.standard_normal(n); w=np.convolve(w,np.ones(18)/18,'same')
    t=np.linspace(0,1,n); return w*np.sin(np.pi*t)**2*0.5
S={'ok':ding,'bad':buzz,'go':pop,'swoosh':swoosh}
for t,k in json.load(open('sfx.json')):
    add(S[k](),t)
out=music+sfx*0.9
out=np.clip(out,-1,1)
pcm=(out*32767).astype(np.int16)
with wave.open('audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
