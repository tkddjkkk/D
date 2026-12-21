import numpy as np, wave, sys
# usage: python3 bgm_epic.py out.wav DUR BPM preset(epic|hollow)
out,DUR,BPM,PRE=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
SR=48000;B=60/BPM;N=int(SR*DUR);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(5)
mt=lambda m:440*2**((m-69)/12)
def osc(k,f,n,duty=.5):
    t=np.arange(n)/SR;ph=(f*t)%1
    return {'sq':np.where(ph<duty,1.,-1.),'tri':4*np.abs(ph-.5)-1,'sin':np.sin(2*np.pi*ph),'saw':2*ph-1}[k]
def env(n,a,d,s,r):
    e=np.ones(n);a=int(a*SR);d=int(d*SR);r=min(int(r*SR),n)
    if a>0:e[:min(a,n)]=np.linspace(0,1,min(a,n))
    if d>0 and a+d<n:e[a:a+d]=np.linspace(1,s,d);e[a+d:]=s
    if r>0:e[-r:]*=np.linspace(1,0,r)
    return e
def put(buf,st,sig,v):
    i=int(st*SR)
    if i>=N:return
    sig=sig[:N-i];buf[i:i+len(sig)]+=sig*v
def note(m,st,ln,k,v,pan=0,a=.01,d=.1,s=.6,r=.1,duty=.5,det=0):
    n=int(ln*SR);x=osc(k,mt(m),n,duty)
    if det:x=(x+osc(k,mt(m)*(1+det),n,duty)+osc(k,mt(m)*(1-det),n,duty))/3
    x=x*env(n,a,d,s,r);put(L,st,x,v*(1-max(pan,0)));put(R,st,x,v*(1+min(pan,0)))
def drum(st,v=.5,f0=90,dec=14,ln=.5):
    n=int(ln*SR);t=np.arange(n)/SR;f=f0*np.exp(-t*3)+38;x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec)+rng.uniform(-1,1,n)*np.exp(-t*60)*.25
    put(L,st,x,v);put(R,st,x,v)
if PRE=='epic':
    prog=[(38,[62,65,69]),(34,[58,62,65]),(41,[60,65,69]),(36,[60,64,67]),(38,[62,65,69]),(34,[58,62,65]),(43,[55,62,67]),(45,[57,61,64])]  # Dm Bb F C Dm Bb Gm A
    lead=[74,None,77,None,81,None,79,77, 77,None,74,None,70,72,74,None, 72,None,77,None,81,None,84,81, 80,None,81,None,76,None,73,None]
    cl=lambda b:min(1,b/4)
    nb=int(DUR/(B*4))+1
    for bar in range(nb):
        t0=bar*B*4;root,ch=prog[bar%8];lv=.4+.6*min(1,bar/10)
        note(root,t0,B*4,'saw',.10,a=.5,d=.5,s=.8,r=.6,det=.006)  # low pad
        for m in ch:note(m,t0,B*4.05,'saw',.05*lv,a=.6,d=.6,s=.7,r=.8,det=.01,pan=(m%3-1)*.4)
        for i in range(8):note(ch[i%3]+12*(i//3%2),t0+i*B/2,B*.9,'tri',.06*lv,pan=.4 if i%2 else -.4,a=.003,d=.4,s=.05,r=.2)  # harp arp
        if bar%2==0 or bar>=6:drum(t0,.55*lv,70,9,.8)
        if bar>=4:drum(t0+B*2,.4*lv,60,10,.7);drum(t0+B*3.5,.25*lv,110,16,.4)
        if bar>=2:
            for i in range(8):
                m=lead[(bar%4)*8+i]
                if m:note(m,t0+i*B/2,B*.95,'sq',.05*lv,duty=.25,pan=.2,a=.01,d=.2,s=.5,r=.25)
    for i,m in enumerate([62,69,74,81]):note(m,DUR-3.2+i*.15,3,'tri',.09,a=.01,d=.6,s=.2,r=1.2)
else: # hollow: sparse, music-box + cello-like drone, minor key, slow
    prog=[(33,[57,60,64]),(29,[53,57,60]),(36,[55,60,64]),(31,[55,59,62])]  # Am F C G
    mel=[76,None,72,None,69,None,72,None, 74,None,69,None,65,None,69,None, 72,None,67,None,64,None,67,None, 71,None,67,None,62,None,67,None]
    nb=int(DUR/(B*4))+1
    for bar in range(nb):
        t0=bar*B*4;root,ch=prog[bar%4];lv=.6+.4*min(1,bar/8)
        note(root,t0,B*4.1,'saw',.07,a=.9,d=.5,s=.7,r=1.0,det=.005)
        note(root+12,t0,B*4.1,'sin',.08,a=.8,d=.5,s=.7,r=1.0)
        for i in range(8):note(ch[i%3]+12,t0+i*B/2,B,'sin',.06*lv,pan=.3 if i%2 else -.3,a=.002,d=.5,s=.02,r=.3)
        if bar>=1:
            for i in range(8):
                m=mel[(bar%4)*8+i]
                if m:note(m+12,t0+i*B/2,B*1.6,'tri',.075*lv,pan=.15,a=.004,d=.9,s=.05,r=.5)
        if bar>=4 and bar%2==0:drum(t0,.35*lv,60,7,.9)
        if bar>=6:drum(t0+B*2,.2*lv,55,8,.8)
    for i,m in enumerate([57,64,69,76]):note(m,DUR-3.2+i*.2,3,'sin',.09,a=.01,d=.8,s=.2,r=1.4)
def echo(x,d,g):
    k=int(d*SR);y=x.copy();y[k:]+=x[:-k]*g;y[2*k:]+=x[:-2*k]*g*g;return y
L=echo(L,.31,.35);R=echo(R,.37,.35)
fi=int(1.2*SR);fo=int(2.4*SR);f=np.ones(N);f[:fi]=np.linspace(0,1,fi);f[-fo:]=np.linspace(1,0,fo);L*=f;R*=f
m=max(abs(L).max(),abs(R).max());st=(np.stack([L,R],1)/m*.9*32767).astype(np.int16)
with wave.open(out,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(st.tobytes())
print('ok',out)
