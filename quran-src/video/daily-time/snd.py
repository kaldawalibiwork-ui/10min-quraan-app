"""موسيقى أصلية مركبة ٧٢ نبضة، ومزج التعليق فوقها"""
import numpy as np, soundfile as sf, librosa, subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
R=48000; D=15; L=R*D; T=np.arange(L)/R; g=np.random.default_rng(3); hz=lambda m:440*2**((m-69)/12)
lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=R,output='sos'),x); hp=lambda x,f:sosfilt(butter(2,f,'high',fs=R,output='sos'),x); ss=lambda a,b:(lambda u:u*u*(3-2*u))(np.clip((T-a)/(b-a),0,1))
def saw(f,vib=0,ph=0):
    p=np.cumsum(f*(1+vib*np.sin(2*np.pi*5.1*T+ph)*ss(.5,2)))/R+ph; k=int(min(14,7000/f)); return sum(np.sin(2*np.pi*n*p)/n for n in range(1,k+1))*.6
B=60/72
# ري صغير، ثم سي بيمول، ثم فا، ثم دو، ثم فا مفتوحة: يرتفع اللحن حين يظهر المصحف
CH=[(0,3*B*2,(38,50,57,62,65,69)),(6*B,3*B,(34,53,58,62,65,69)),(9*B,3*B,(41,53,60,65,69,72)),(12*B,3*B,(36,55,60,64,67,74)),(15*B,4*B,(41,53,60,67,69,77))]
st=np.zeros((L,2)); low=np.zeros((L,2))
for a,d,ns in CH:
    e=ss(a-.45,a+.75)*(1-ss(a+d-.35,a+d+.85)) if a+d<14.9 else ss(a-.45,a+.75)
    for j,n in enumerate(ns[1:]):
        for s in (-1,1):
            x=lp(saw(hz(n)*2**(s*4.5/1200),.0012,g.random()),620+130*j+500*0)*e*(.62-.05*j); pan=.5+s*.33; st[:,0]+=x*(1-pan); st[:,1]+=x*pan
        st[:,j%2]+=np.sin(2*np.pi*hz(n+12)*T+g.random()*6)*e*.09
    for s,n in ((-.2,ns[0]),(.2,ns[0]+12),(.0,ns[0]+7 if ns[0]<40 else ns[0]+12)):   # تشيللو خفيض
        x=lp(saw(hz(n),.0035,g.random()),520,2)*e*.75; low[:,0]+=x*(.5-s); low[:,1]+=x*(.5+s)
    low+=(np.sin(2*np.pi*hz(ns[0])*T)*e*.55)[:,None]
up=.62+.5*ss(5.2,9.5)+.22*ss(10,13); sw=1+.07*np.sin(2*np.pi*T/(4*B)); mu=(st*.5*up[:,None]+low*.42*(.8+.3*ss(5,9))[:,None])*sw[:,None]
air=sosfilt(butter(2,[2500,7500],'band',fs=R,output='sos'),g.normal(0,1,L)); sh=np.exp(-((T-6.4)/1.0)**2)*.03+np.exp(-((T-14.3)/.8)**2)*.028+.003; mu+=np.stack([air*sh*(1-.25*np.clip((T-13.2)/1.8,0,1)),np.roll(air,900)*sh],1)
n=int(2.6*R); ir=np.stack([lp(g.normal(0,1,n),4200)*np.exp(-np.arange(n)/R/.7) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); mu=mu+np.stack([fftconvolve(mu[:,c],ir[:,c])[:L] for c in (0,1)],1)*.42
mu=np.stack([hp(mu[:,c],32) for c in (0,1)],1); mu*=(ss(0,.9))[:,None]; mu/=np.abs(mu).max()
vo=np.zeros(L); W=[]
for f,a in (('1',.42),('2',5.62),('3',10.15)):
    y,_=librosa.load(f'voice/{f}.wav',sr=R); k=600; y[:k]*=np.linspace(0,1,k); y[-1800:]*=np.linspace(1,0,1800); i=int(a*R); vo[i:i+len(y)]+=y*.12/np.sqrt((y**2).mean()); W.append((a,round(a+len(y)/R,2)))
print(W); bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
v=hp(vo,65); v=v+bp(v,110,260)*.28+bp(v,2600,5500)*.10; m=int(.9*R); r=bp(g.normal(0,1,m)*np.exp(-np.arange(m)/R/.2),250,4500); r/=np.sqrt((r**2).sum()); v=v+fftconvolve(v,r)[:L]*.09
e=np.sqrt(np.maximum(sosfiltfilt(butter(1,2.2,fs=R,output='sos'),v**2),0)); du=1-.52*np.clip(e/.07,0,1); M=mu*.27*du[:,None]; mix=v[:,None]+M
s=e>.05; print('الصوت فوق الموسيقى dB',round(10*np.log10((v[s]**2).mean()/(M[s]**2).mean()),1))
sf.write('mix.wav',mix/np.abs(mix).max()*.9,R)
subprocess.run('ffmpeg -v error -y -i mix.wav -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 -t 15 audio.wav',shell=True,check=True)
