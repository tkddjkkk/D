import numpy as np, wave
SR=48000; DUR=25.8; BPM=116; B=60/BPM
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
def mtof(m): return 440*2**((m-69)/12)
def osc(kind,f,n,duty=.5):
    t=np.arange(n)/SR; ph=(f*t)%1
    if kind=='sq': return np.where(ph<duty,1.,-1.)
    if kind=='tri': return 4*np.abs(ph-.5)-1
    if kind=='sin': return np.sin(2*np.pi*ph)
def env(n,a=.004,d=.08,s=.5,r=.05):
    e=np.ones(n); a=int(a*SR); d=int(d*SR); r=min(int(r*SR),n)
    if a>0: e[:a]=np.linspace(0,1,a)
    if d>0 and a+d<n: e[a:a+d]=np.linspace(1,s,d); e[a+d:]=s
    if r>0: e[-r:]*=np.linspace(1,0,r)
    return e
def put(buf,start,sig,vol,pan=0):
    i=int(start*SR); 
    if i>=N: return
    sig=sig[:N-i]; buf[i:i+len(sig)]+=sig*vol
def note(m,start,length,kind,vol,duty=.5,pan=0,**e):
    n=int(length*SR); s=osc(kind,mtof(m),n,duty)*env(n,**e)
    put(L,start,s,vol*(1-max(pan,0))); put(R,start,s,vol*(1+min(pan,0)))
rng=np.random.default_rng(3)
def kick(start,vol=.55):
    n=int(.18*SR); t=np.arange(n)/SR; f=130*np.exp(-t*28)+45; s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*16)
    put(L,start,s,vol); put(R,start,s,vol)
def snare(start,vol=.28):
    n=int(.14*SR); t=np.arange(n)/SR; s=(rng.uniform(-1,1,n)*.8+np.sin(2*np.pi*190*t)*.4)*np.exp(-t*30)
    put(L,start,s,vol); put(R,start,s,vol)
def hat(start,vol=.09,open_=False):
    n=int((.12 if open_ else .035)*SR); t=np.arange(n)/SR; s=rng.uniform(-1,1,n)*np.exp(-t*(30 if open_ else 140))
    put(L,start,s,vol,); put(R,start,s,vol)
# chords: (root midi bass, chord tones for arp)
Am=(33,[57,60,64,69]);F=(29,[53,57,60,65]);C=(36,[55,60,64,67]);G=(31,[55,59,62,67]);E7=(40,[56,59,62,64])
prog=[Am,F,C,G,Am,F,G,E7]
bars=int(DUR/(B*4))+1
# playful lead motif (original), per 2 bars, in semitone offsets over A minor, 8th-note grid (16 steps per 2 bars) ; None = rest
motifA=[69,None,72,None,76,74,72,None, 71,None,72,74,72,None,69,None]
motifB=[72,None,76,None,79,77,76,None, 74,None,76,77,76,74,72,None]
motifC=[76,76,None,72,76,None,79,None, 77,None,74,None,71,72,74,None]
motifD=[69,72,76,72,69,72,76,None, 68,71,74,71,68,71,76,None]
motifs=[motifA,motifB,motifA,motifD,motifC,motifB,motifC,motifD]
for bar in range(bars):
    t0=bar*B*4; root,ch=prog[bar%8]
    # bass: bouncy octave pattern
    for k,(off,ln) in enumerate([(0,.9),(1,.45),(1.5,.45),(2,.9),(3,.45),(3.5,.45)]):
        m=root+(12 if k in(2,5) else 0)
        note(m,t0+off*B,ln*B,'sq',.17,duty=.25,pan=-.1,a=.003,d=.06,s=.6,r=.03)
    # arpeggio 16ths, soft, stereo ping-pong
    pat=[0,1,2,3,2,1,2,3]
    for i in range(16):
        m=ch[pat[i%8]]+(12 if i%8>=4 and bar%2 else 0)
        note(m,t0+i*B/4,B/4*.9,'sq',.045,duty=.125,pan=.5 if i%2 else -.5,a=.002,d=.05,s=.3,r=.02)
    # drums
    for beat in range(4):
        tb=t0+beat*B
        if beat in(0,2) or (beat==3 and bar%2): kick(tb)
        if beat in(1,3): snare(tb)
        hat(tb); hat(tb+B/2,.06,open_=(beat==3))
    # lead melody (starts bar 2, bar index for 2-bar phrases)
    if bar>=2:
        mo=motifs[(bar//2)%8]; half=(bar%2)*8
        for i in range(8):
            m=mo[half+i]
            if m: note(m,t0+i*B/2,B/2*.85,'sq',.10,duty=.5,pan=.15,a=.004,d=.05,s=.7,r=.04)
# sparkle bell on bar 0-1 + final chime
for i,m in enumerate([81,84,88,93]): note(m,i*B/2,B,'tri',.07,pan=.3,a=.002,d=.3,s=.1,r=.2)
end=DUR-1.6
for i,m in enumerate([69,72,76,81]): note(m,end+i*.1,1.4,'tri',.09,pan=.2,a=.002,d=.4,s=.2,r=.5)
# simple echo, master fade, normalize
def echo(x,d=.19,g=.28):
    k=int(d*SR); y=x.copy(); y[k:]+=x[:-k]*g; return y
L=echo(L); R=echo(R,.23)
fade=np.ones(N); fi=int(.5*SR); fo=int(1.6*SR); fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
L*=fade; R*=fade
m=max(abs(L).max(),abs(R).max()); L/=m; R/=m
st=(np.stack([L,R],1)*.9*32767).astype(np.int16)
with wave.open('audio/bgm.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print('ok',N/SR)
