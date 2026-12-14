import numpy as np, wave
SR=48000
rng=np.random.default_rng(7)
def save(n,x,st=False):
    x=np.asarray(x,dtype=np.float64); x=x/ (np.max(np.abs(x))+1e-9)*0.89
    if not st: x=np.stack([x,x],1)
    w=wave.open(f"sfx/{n}.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def t(d): return np.arange(int(SR*d))/SR
def bandnoise(d,f0,f1,q=0.25):
    n=rng.standard_normal(int(SR*d)); F=np.fft.rfft(n); fr=np.fft.rfftfreq(len(n),1/SR)
    # time-varying via STFT-ish chunks
    out=np.zeros(len(n)); hop=512; win=np.hanning(2048)
    for i in range(0,len(n)-2048,hop):
        p=i/len(n); fc=f0*(f1/f0)**p
        seg=n[i:i+2048]*win; S=np.fft.rfft(seg); fq=np.fft.rfftfreq(2048,1/SR)
        g=np.exp(-0.5*(np.log(fq+1)-np.log(fc))**2/q**2); out[i:i+2048]+=np.fft.irfft(S*g)
    return out
# whoosh
d=0.55; x=bandnoise(d,300,3500,0.45); tt=t(d)[:len(x)]; env=np.sin(np.pi*np.clip(tt/d,0,1))**2.2
save("whoosh",x*env)
# reverse whoosh (riser into cut)
d=0.9; x=bandnoise(d,200,6000,0.4); tt=t(d); env=(tt/d)**2.5*(tt<d*0.97)
save("riser",x*env)
# pop
d=0.14; tt=t(d); f=900*np.exp(-tt*28)+300; ph=2*np.pi*np.cumsum(f)/SR
save("pop",np.sin(ph)*np.exp(-tt*30))
# ding / sparkle
d=1.4; tt=t(d); x=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,a,k in [(1568,1,4),(2349,.5,5),(3136,.35,7),(4699,.2,9)])
save("ding",x)
# soft impact
d=0.6; tt=t(d); f=110*np.exp(-tt*6)+45; x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*7)+0.3*bandnoise(d,2000,300,0.6)[:len(tt)]*np.exp(-tt*20)
save("impact",x)
# tick
d=0.05; tt=t(d); save("tick",np.sin(2*np.pi*2500*tt)*np.exp(-tt*120))
# water spray
d=1.0; x=bandnoise(d,3000,4500,0.5); tt=t(d)[:len(x)]; save("water",x*np.minimum(1,tt*12)*np.minimum(1,(d-tt)*6))
# music: soft lofi pad + pluck, 92 bpm, Fmaj7 - Em7 - Dm9 - Cmaj7
D=24.0; N=int(SR*D); L=np.zeros(N); R=np.zeros(N); T=np.arange(N)/SR
def nf(m): return 440*2**((m-69)/12)
chords=[[53,57,60,64],[52,55,59,62],[50,53,57,60,64],[48,52,55,59]]
beat=60/92; bar=4*beat
for b in range(int(D/bar)+1):
    ch=chords[b%4]; s=int(b*bar*SR); e=min(N,int((b+1)*bar*SR)+int(0.5*SR))
    if s>=N: break
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/0.6)*np.exp(-tt*0.25)
    for m in ch:
        for det in (-0.08,0.08):
            v=np.sin(2*np.pi*nf(m)*(1+det/100)*tt)+0.25*np.sin(2*np.pi*nf(m)*2*tt)
            L[s:e]+=0.05*v*env*(1.2 if det<0 else .8); R[s:e]+=0.05*v*env*(.8 if det<0 else 1.2)
    # pluck arp 8ths
    arp=ch+[ch[1]+12,ch[2]+12]
    for k in range(8):
        ps=int((b*bar+k*beat/2)*SR)
        if ps>=N: break
        m=arp[(k*3)%len(arp)]+12; tt2=np.arange(min(int(0.5*SR),N-ps))/SR
        v=np.sin(2*np.pi*nf(m)*tt2)*np.exp(-tt2*9)*0.07
        pan=0.5+0.3*np.sin(k)
        L[ps:ps+len(v)]+=v*(1-pan)*2; R[ps:ps+len(v)]+=v*pan*2
    # soft kick on 1 & 3, shaker
    for k in range(4):
        ps=int((b*bar+k*beat)*SR)
        if ps>=N: break
        tt2=np.arange(min(int(0.3*SR),N-ps))/SR
        if k%2==0:
            kk=np.sin(2*np.pi*np.cumsum(50+80*np.exp(-tt2*30))/SR)*np.exp(-tt2*12)*0.25
            L[ps:ps+len(kk)]+=kk; R[ps:ps+len(kk)]+=kk
        hs=int(ps+beat/2*SR)
        if hs<N:
            h=rng.standard_normal(min(int(0.06*SR),N-hs))*np.exp(-np.arange(min(int(0.06*SR),N-hs))/SR*60)*0.03
            h=np.diff(h,prepend=0); L[hs:hs+len(h)]+=h; R[hs:hs+len(h)]+=h
# lowpass-ish warmth + fades
def lp(x,a=0.25):
    y=np.zeros_like(x); acc=0
    from scipy.signal import lfilter
    return lfilter([a],[1,a-1],x)
try:
    L=lp(L); R=lp(R)
except Exception as e: print("no scipy",e)
fade=np.minimum(1,T/1.0)*np.minimum(1,(D-T)/2.0)
save("music",np.stack([L*fade,R*fade],1),st=True)
print("done")
