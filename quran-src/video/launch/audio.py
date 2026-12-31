"""صوت المقطع: تعليق ومؤثرات مركبة بلا موسيقى. python audio.py مجلد_التعليق الخرج.wav"""
import sys,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
R=48000;D=20;L=D*R;T=np.arange(L)/R;g=np.random.default_rng(11)
f=lambda x,c,k,o=2:sosfilt(butter(o,c,k,fs=R,output='sos'),x)
M=np.zeros((L,2));W=np.zeros((L,2))
def add(b,t,y,v=1,p=.5):
    i=int(t*R);k=min(len(y),L-i)
    if k>0:b[i:i+k,0]+=y[:k]*v*(1-p)*1.4;b[i:i+k,1]+=y[:k]*v*p*1.4
def whoosh(d,a=250,c=1900,pk=.6):
    n=int(d*R);x=g.normal(0,1,n);u=np.arange(n)/n;e=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6);return (f(x,[a*.6,a*1.8],'band')*(1-u)+f(x,[c*.6,c*1.5],'band')*u)*e
def sub(d=1.1):
    t=np.arange(int(d*R))/R;return np.sin(2*np.pi*(44*t+3.4*(1-np.exp(-t*22))))*np.exp(-t*4.2)*np.minimum(1,t/.004)
def tap():
    t=np.arange(int(.09*R))/R;return np.sin(2*np.pi*1450*t)*np.exp(-t*120)*.6+f(g.normal(0,1,len(t)),[1800,7000],'band')*np.exp(-t*170)
def shim(d=1.8):
    n=int(d*R);u=np.arange(n)/n;return f(g.normal(0,1,n),[4200,11000],'band')*np.sin(np.pi*u**.5)**2*(.65+.35*np.sin(2*np.pi*7*u*d))
def bird():
    o=[]
    for _ in range(g.integers(2,5)):
        n=int(g.uniform(.06,.11)*R);t=np.arange(n)/R;u=t/t[-1];h=g.uniform(3000,4200);o+=[np.sin(2*np.pi*np.cumsum(h+g.uniform(-900,900)*u+260*np.sin(2*np.pi*28*t))/R)*np.sin(np.pi*u)**1.3,np.zeros(int(g.uniform(.03,.08)*R))]
    return np.concatenate(o)
def cricket(d):
    t=np.arange(int(d*R))/R;return np.sin(2*np.pi*4300*t)*np.clip(np.sin(2*np.pi*34*t),0,1)**2*(np.sin(2*np.pi*1.55*t)>.15)
seg=lambda a,b,k=.8:np.clip(np.minimum((T-a)/k,(b-T)/k),0,1)
wind=np.stack([f(g.normal(0,1,L),[90,520],'band') for _ in(0,1)],1)*(.7+.3*np.sin(2*np.pi*T/7.3))[:,None];M+=wind*.045
for t,p in((.35,.25),(1.5,.75),(2.6,.35),(4.1,.7),(6.1,.2)):add(W,t,bird(),.035,p)
c=f(cricket(D),[3500,5200],'band')*seg(12.3,20.4,.9);M+=np.stack([c*.022,c*.014],1)
add(M,.1,whoosh(1.6,140,900,.75),.4);add(M,1.55,sub(),.55);add(M,1.4,shim(),.08)
for t in(4.6,8.35,12.0,15.5):add(M,t,whoosh(1.0),.34,.3 if t in(4.6,12.0) else .7);add(M,t+.58,sub(.9),.42)
for t in(3.6,18.6):add(W,t,tap(),.3)
for t in(6.5,):add(W,t,whoosh(.4,500,2400),.12)
add(M,12.6,shim(2.2),.09,.6);add(M,16.0,shim(2.4),.1);add(M,17.2,sub(1.2),.35)
vo=np.zeros(L)
for k,a in(('y1_5',.5),('y2_1',5.4),('x3_6',9.2),('x4_1',12.85),('y5_6',16.25)):
    y,r=sf.read(f'{sys.argv[1]}/{k}.wav');y=resample_poly(y,R,r) if r!=R else y;y=f(y,75,'high');y/=np.sqrt((y[np.abs(y)>.02]**2).mean())/.13;i=int(a*R);vo[i:i+len(y)]+=y;print(k,a,round(a+len(y)/R,2))
n=int(1.6*R);ir=np.stack([f(g.normal(0,1,n),[250,5200],'band')*np.exp(-np.arange(n)/R*4) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
W+=vo[:,None]*.15;M+=np.stack([fftconvolve(W[:,c],ir[:,c])[:L] for c in(0,1)],1)*.9+(W-vo[:,None]*.15)*.6
e=f(np.abs(vo),4,'low');M=M*(1-.45*np.clip(e/.05,0,1))[:,None]+vo[:,None]*.95
M*=np.clip(np.minimum(T/.3,(D-T)/.6),0,1)[:,None];o=sys.argv[2];sf.write(o+'.raw.wav',M/np.abs(M).max()*.8,R)
subprocess.run(['ffmpeg','-v','error','-y','-i',o+'.raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',o],check=True)
