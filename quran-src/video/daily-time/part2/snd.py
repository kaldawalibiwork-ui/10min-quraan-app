"""موسيقى الجزء الأول نفسها، ممتدة على ٤٨ ثانية، ومزج التعليق فوقها"""
import numpy as np, soundfile as sf, librosa, subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
R=48000; D=48; L=R*D; T=np.arange(L)/R; g=np.random.default_rng(3); hz=lambda m:440*2**((m-69)/12)
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=R,output='sos'),x); hp=lambda x,f:sosfilt(butter(2,f,'high',fs=R,output='sos'),x); ss=lambda a,b:(lambda u:u*u*(3-2*u))(np.clip((T-a)/(b-a),0,1))
def saw(f,vib=0,ph=0,t=T):
    p=np.cumsum(f*(1+vib*np.sin(2*np.pi*5.1*t+ph)*np.clip((t-t[0])/1.5,0,1)))/R+ph; k=int(min(14,7000/f)); return sum(np.sin(2*np.pi*n*p)/n for n in range(1,k+1))*.6
B=60/72
F1=(41,53,60,67,69,77);Dm=(38,50,57,62,65,69);Bb=(34,53,58,62,65,69);F=(41,53,60,65,69,72);Cc=(36,55,60,64,67,74);Gm=(43,55,58,62,65,70);Am=(45,52,57,60,64,72);FF=(41,53,60,69,72,77);BbH=(34,53,62,65,69,74);CH2=(36,55,64,67,72,76)
seq=[(4,F1),(4,Dm),(4,Bb),(3,Dm),(3,Bb),(3,F),(3,Cc),(4,Gm),(4,Dm),(4,Bb),(3,F),(3,Cc),(3,Dm),(3,BbH),(3,FF),(3,CH2),(3.6,FF)]; CH=[]; b=0
for n,c in seq: CH.append((b*B,n*B,c)); b+=n
print('نهاية المقاطع',round(b*B,2),[round(a,1) for a,_,_ in CH])
st=np.zeros((L,2)); low=np.zeros((L,2)); hrp=np.zeros((L,2))
for a,d,ns in CH:
    i0=max(0,int((a-.5)*R)); i1=min(L,int((a+d+1)*R)); t=T[i0:i1]; q=lambda x,y:(lambda u:u*u*(3-2*u))(np.clip((t-x)/(y-x),0,1)); e=q(a-.45,a+.75)*((1-q(a+d-.35,a+d+.85)) if a+d<D-.3 else 1)
    for j,n in enumerate(ns[1:]):
        for s in (-1,1):
            x=lp(saw(hz(n)*2**(s*4.5/1200),.0012,g.random(),t),620+130*j)*e*(.62-.05*j); pan=.5+s*.33; st[i0:i1,0]+=x*(1-pan); st[i0:i1,1]+=x*pan
        st[i0:i1,j%2]+=np.sin(2*np.pi*hz(n+12)*t+g.random()*6)*e*.09
    for s,n in ((-.2,ns[0]),(.2,ns[0]+12),(0,ns[0]+7 if ns[0]<40 else ns[0]+12)):
        x=lp(saw(hz(n),.0035,g.random(),t),520)*e*.75; low[i0:i1,0]+=x*(.5-s); low[i0:i1,1]+=x*(.5+s)
    low[i0:i1]+=(np.sin(2*np.pi*hz(ns[0])*t)*e*.55)[:,None]
def pluck(t0,m,v,pan):
    n=int(2.4*R); i=int(t0*R); 
    if i>=L: return
    t=np.arange(n)/R; y=sum(np.sin(2*np.pi*hz(m)*k*t*(1+.0004*k*k))*np.exp(-t*(1.6+1.5*k))/k**1.4 for k in range(1,6))*np.minimum(1,t/.004)*v; k=min(n,L-i); hrp[i:i+k,0]+=y[:k]*(1-pan); hrp[i:i+k,1]+=y[:k]*pan
chord=lambda t:[c for a,d,c in CH if t>=a-.01][-1]
LTt=[26.0,28.4,34.2,40.6,46.2]; PL=15.2; LT=[0,1.2,4.6,8.6,PL]
for i,s in enumerate(np.arange(.25,PL-.1,.62)):   # نغمة وتر مع كل درجة تضيء
    t=float(np.interp(s,LT,LTt)); c=chord(t); t=round(t/(B/2))*(B/2); pluck(t,c[1:][(0,2,1,3,4,2)[i%6]]+12,.16,.35+.3*(i%2))
for k in range(4): pluck(18.7+1.55*k,chord(18.7+1.55*k)[3]+12,.17,.5); pluck(18.82+1.55*k,chord(18.7+1.55*k)[5]+12,.08,.7)
up=.55+.25*ss(8,13)+.12*ss(17,20)+.30*ss(26,34)+.42*ss(38,44); sw=1+.07*np.sin(2*np.pi*T/(4*B)); mu=(st*.5*up[:,None]+low*.42*(.72+.2*ss(9,13)+.35*ss(28,42))[:,None])*sw[:,None]+hrp*1.5
air=sosfilt(butter(2,[2500,7500],'band',fs=R,output='sos'),g.normal(0,1,L)); sh=np.exp(-((T-1.4)/1.2)**2)*.022+np.exp(-((T-12.2)/1.3)**2)*.03+np.exp(-((T-20)/1.6)**2)*.014+np.exp(-((T-45.6)/1.3)**2)*.034+.003; mu+=np.stack([air*sh,np.roll(air,900)*sh],1)
n=int(2.6*R); ir=np.stack([lp(g.normal(0,1,n),4200)*np.exp(-np.arange(n)/R/.7) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); mu=mu+np.stack([fftconvolve(mu[:,c],ir[:,c])[:L] for c in (0,1)],1)*.42
mu=np.stack([hp(mu[:,c],32) for c in (0,1)],1); mu*=(ss(0,.5))[:,None]*(1-.55*ss(47.2,48.4))[:,None]; mu/=np.abs(mu).max()
env=lambda x,f:np.sqrt(np.maximum(sosfiltfilt(butter(1,f,fs=R,output='sos'),x**2),1e-9))
for c in (0,1): e=env(mu[:,c],.5); mu[:,c]*=np.minimum((np.median(e)/e)**.55,1.6)   # تسوية انتفاخ نغمة في جهة واحدة
mu*=(.75+.15*ss(9,14)+.25*ss(27,36)+.25*ss(39,45))[:,None]; mu*=.9/np.abs(mu).max()
vo=np.zeros(L)
for f,a in ((1,2.7),(2,11.0),(3,18.7),(4,26.2),(5,34.2),(6,39.3)):
    y,_=librosa.load(f'voice/{f}.wav',sr=R); k=600; y[:k]*=np.linspace(0,1,k); y[-1800:]*=np.linspace(1,0,1800); i=int(a*R); lv=np.sqrt(np.maximum(sosfiltfilt(butter(1,7,fs=R,output='sos'),y**2),1e-7)); y=y*np.clip((lv/np.percentile(lv,80))**-.4,.7,2.2); vo[i:i+len(y)]+=y*.13/np.sqrt((y[np.abs(y)>.02*np.abs(y).max()]**2).mean()); print(f,a,round(a+len(y)/R,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
v=hp(vo,65); v=v+bp(v,110,260)*.28+bp(v,2600,5500)*.10; m=int(1.1*R); r=bp(g.normal(0,1,m)*np.exp(-np.arange(m)/R/.26),250,4500); r/=np.sqrt((r**2).sum()); v=v+fftconvolve(v,r)[:L]*.11
e=np.sqrt(np.maximum(sosfiltfilt(butter(1,1.6,fs=R,output='sos'),v**2),0)); du=1-.55*np.clip(e/.07,0,1); M=mu*.40*du[:,None]; mix=v[:,None]+M
s=e>.05; print('الصوت فوق الموسيقى dB',round(10*np.log10((v[s]**2).mean()/(M[s]**2).mean()),1)); w=lambda a,b:round(20*np.log10(np.sqrt((M[int(a*R):int(b*R)]**2).mean())),1); print('الموسيقى وحدها',[w(a,b) for a,b in ((8,10.8),(14,18),(22,26),(30,34),(36,39),(42,47))])
sf.write('mix.wav',mix/np.abs(mix).max()*.9,R)
subprocess.run('ffmpeg -v error -y -i mix.wav -af loudnorm=I=-15:TP=-1.5:LRA=14 -ar 48000 -t 48 audio.wav',shell=True,check=True)
