"""صوت الإعلان: التعليق في مواضعه من ملف المشاهد، ومؤثرات مركبة، بلا موسيقى"""
import json,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sb=json.load(open('storyboard.json'));R=48000;D=sum(s['duration'] for s in sb['scenes']);L=int(D*R);g=np.random.default_rng(7);T=np.arange(L)/R
f=lambda x,c,k,o=2:sosfilt(butter(o,c,k,fs=R,output='sos'),x)
M=np.zeros((L,2));W=np.zeros((L,2))
def add(b,t,y,v=1,p=.5):
    i=int(t*R);k=min(len(y),L-i)
    if k>0 and i>=0:b[i:i+k,0]+=y[:k]*v*(1-p)*1.4;b[i:i+k,1]+=y[:k]*v*p*1.4
def whoosh(d,a=300,c=2200):
    n=int(d*R);x=g.normal(0,1,n);u=np.arange(n)/n;e=np.sin(np.pi*u**1.5)**2;return (f(x,[a*.6,a*1.7],'band')*(1-u)+f(x,[c*.6,c*1.5],'band')*u)*e
def glow(d=2.2):
    n=int(d*R);u=np.arange(n)/n;return f(g.normal(0,1,n),[3800,9000],'band')*np.sin(np.pi*u**.6)**2*(.6+.4*np.sin(2*np.pi*9*u*d))
def tick(hz=1700):
    t=np.arange(int(.09*R))/R;return np.sin(2*np.pi*hz*t)*np.exp(-t*110)+.4*f(g.normal(0,1,len(t)),2500,'high')*np.exp(-t*190)
thump=lambda:(lambda t:np.sin(2*np.pi*(52*t+3*(1-np.exp(-t*25))))*np.exp(-t*5))(np.arange(int(.9*R))/R)
air=np.stack([f(g.normal(0,1,L),[120,620],'band') for _ in (0,1)],1);air*=(.75+.25*np.sin(2*np.pi*T/9))[:,None];M+=air*.035
a=0;vo=np.zeros(L);spans=[]
def pop_(hz=520):
    t=np.arange(int(.11*R))/R;return np.sin(2*np.pi*(hz*t+hz*2.2*t*t))*np.sin(np.pi*np.minimum(1,t/.11))**.7*np.exp(-t*18)
def clay(v=1):      # نقرة قطعة صلصال
    t=np.arange(int(.16*R))/R;h=g.uniform(150,260);return v*(np.sin(2*np.pi*h*t)*np.exp(-t*42)+.5*f(g.normal(0,1,len(t)),[300,1500],'band')*np.exp(-t*70))
def slide(d=1.2):
    n=int(d*R);u=np.arange(n)/n;return f(g.normal(0,1,n),[180,900],'band')*np.sin(np.pi*u)**.8*(.7+.3*np.abs(f(g.normal(0,1,n),30,'low'))/.05).clip(0,1.4)
for i,s in enumerate(sb['scenes']):
    X=s['sfx']
    if 'taps' in X:
        q=.1
        while q<2.2:add(M,a+q,clay(),.32*(1-.7*max(0,q-1.2)),g.uniform(.2,.8));q+=g.uniform(.05,.13)*(1+max(0,q-1))
    if 'slide' in X:add(M,a+1.0,slide(.9),.55,.62);add(M,a+1.75,clay(),.5);add(M,a+2.6,whoosh(.6,300,1700),.15);add(W,a+3.35,clay(),.6)
    if 'pops' in X:
        for q,h in ((.1,480),(.9,420),(2.15,620),(2.28,680),(2.41,740),(2.54,800),(2.67,860)):add(W,a+q,pop_(h),.20,g.uniform(.35,.65))
        add(M,a+.5,whoosh(1.2,900,5200),.14);add(M,a+1.6,whoosh(1.8,700,3000),.07)
    if 'spins' in X:
        for k,b in enumerate(s['beats']):
            add(M,a+b['at']-.12,whoosh(.6,400,2600),.22,.35+.3*(k%2))
            for z in range(4):add(W,a+b['at']+(1.1 if k==3 else .2)+z*.05,clay(),.22,g.uniform(.2,.8))
        for k in range(3):add(W,a+2.55+k*.14,pop_(480+90*k),.2,.4+.1*k)
        for k in range(8):add(M,a+4.75+k*.1,tick(1100+70*k),.07)
        add(M,a+7.3,tick(1300),.14);add(M,a+7.3,whoosh(.9,140,700),.2)
    if 'flips' in X:
        for k in range(7):add(M,a+.2+k*.25,whoosh(.3,400,1900),.10,.3+.07*k);add(W,a+.5+k*.25,clay(),.5,.3+.07*k);add(W,a+.7+k*.25,pop_(460+50*k),.17,.3+.07*k)
    if 'app' in X:add(M,a+.0,whoosh(.9,300,2600),.28);add(W,a+.85,pop_(420),.22);add(W,a+2.3,pop_(620),.14);add(M,a+3.1,tick(1300),.18);add(W,a+3.2,pop_(760),.2);add(M,a+3.35,whoosh(.4,500,2200),.12)
    for v in s['vo']:
        y,r=sf.read(f"voice/{v['id']}.wav");y=resample_poly(y,R,r) if r!=R else y;y=f(y,75,'high');y/=np.sqrt((y[np.abs(y)>.02]**2).mean())/.13
        i0=int((a+v['at'])*R);assert a+v['at']+len(y)/R<=a+s['duration'],('التعليق أطول من المشهد',v['id']);assert not vo[i0:i0+len(y)].any(),'تداخل تعليقين'
        vo[i0:i0+len(y)]+=y;spans.append([v['id'],round(a+v['at'],2),round(a+v['at']+len(y)/R,2)])
    a+=s['duration']
n=int(1.5*R);ir=np.stack([f(g.normal(0,1,n),[250,5200],'band')*np.exp(-np.arange(n)/R*4.2) for _ in (0,1)],1);ir/=np.sqrt((ir**2).sum(0))
W+=vo[:,None]*.16;M+=np.stack([fftconvolve(W[:,c],ir[:,c])[:L] for c in (0,1)],1)*.9+W*.35
e=f(np.abs(vo),4,'low');M=M*(1-.45*np.clip(e/.05,0,1))[:,None]+vo[:,None]*.95
M*=np.clip(np.minimum(T/.6,(D-T)/.7),0,1)[:,None];sf.write('parts/raw.wav',M/np.abs(M).max()*.8,R)
subprocess.run(['ffmpeg','-v','error','-y','-i','parts/raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','parts/audio.wav'],check=True);json.dump(spans,open('parts/vo.json','w'))
