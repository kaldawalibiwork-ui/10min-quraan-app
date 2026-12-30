"""python snd.py beat|day|paper: موسيقى مركبة ومؤثرات وتعليق لكل مقطع. القياس والأزمنة من الجدول أدناه"""
import sys,json,numpy as np,soundfile as sf,librosa,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
K=sys.argv[1]; R=48000; V={
'beat':dict(D=26.4,bpm=100,vo=[('f1_4',.45),('c2_4',3.75),('c3_3',7.35),('d4_6',10.95),('f5_0',14.55),('f6_7',18.3),('c7_3',22.0)]),
'day':dict(D=32.5,bpm=66,vo=[('a1_4',1.2),('a2_3',6.3),('a3_1',11.5),('a4_3',18.0),('a5_0',23.7),('a6_3',28.3)]),
'paper':dict(D=30,bpm=92,vo=[('b1_3',1.0),('e3_4',6.5),('b3_4',12.9),('b4_3',18.7),('b5_6',24.3)]),
'shatat':dict(D=45,bpm=60,vo=[('s1_0',1.1),('s2_4',4.5),('s3_7',10.7),('t4_3',16.3),('s5_3',20.4),('s6_7',26.3),('s7_2',32.9),('s8_0',41.0)]),
'ihya':dict(D=30,bpm=60,vo=[('h1_2',1.2),('h2_5',6.0),('h3_6',19.1),('h4_6',25.9)])}[K]
D,BPM=V['D'],V['bpm']; B=60/BPM; L=int(R*D); T=np.arange(L)/R; g=np.random.default_rng(5); hz=lambda m:440*2**((m-69)/12)
f_=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=R,output='sos'),x); ss=lambda a,b:(lambda u:u*u*(3-2*u))(np.clip((T-a)/(b-a),0,1))
mu=np.zeros((L,2)); fx=np.zeros((L,2)); wet=np.zeros((L,2))
def add(b,t,y,pan=.5,v=1):
    i=int(t*R); 
    if i>=L or i<0: return
    k=min(len(y),L-i); b[i:i+k,0]+=y[:k]*v*(1-pan)*1.4; b[i:i+k,1]+=y[:k]*v*pan*1.4
def oud(m,v=1,d=1.6):
    n=int(R/hz(m)); x=g.uniform(-1,1,n); x=np.convolve(x,np.ones(5)/5,'same'); N=int(d*R); y=np.zeros(N); y[:n]=x; a=.4982 if m<55 else .4965     # وتر كاربلس سترونغ
    for i in range(n,N,n):
        s=y[i-n:i]; k=min(n,N-i); y[i:i+k]=((s+np.roll(s,1))*a)[:k]
    y=f_(y,3600,'low'); y*=np.minimum(1,np.arange(N)/R/.002)*np.exp(-np.arange(N)/R*1.1)*np.minimum(1,(N-np.arange(N))/R/.05); return y*v
def mar(m,v=1,d=.9): t=np.arange(int(d*R))/R; return v*np.minimum(1,t/.002)*(np.sin(2*np.pi*hz(m)*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*hz(m)*3.93*t)*np.exp(-t*17)+.12*np.sin(2*np.pi*hz(m)*9.2*t)*np.exp(-t*40))
def felt(m,v=1,d=3.2): t=np.arange(int(d*R))/R; return v*np.minimum(1,t/.008)*sum(np.sin(2*np.pi*hz(m)*k*t*(1+.0003*k*k))*np.exp(-t*(1.0+.8*k))/k**1.7 for k in range(1,7))
import os
if os.environ.get('NOMUSIC'):
    _m,_z=mar,None
    mar=lambda m,v=1,d=.9: np.zeros(8)
def dum(v=1): t=np.arange(int(.5*R))/R; return v*(np.sin(2*np.pi*(74*t+7*(1-np.exp(-t*30))))*np.exp(-t*9)+.25*f_(g.normal(0,1,len(t)),900,'low')*np.exp(-t*60))
def tak(v=1): t=np.arange(int(.16*R))/R; return v*(f_(g.normal(0,1,len(t)),[1500,5200],'band')*np.exp(-t*48)+.4*np.sin(2*np.pi*410*t)*np.exp(-t*50))
def shk(v=1): t=np.arange(int(.07*R))/R; return v*f_(g.normal(0,1,len(t)),6500,'high')*np.sin(np.pi*np.minimum(1,t/.07))**2
def clap(v=1): t=np.arange(int(.2*R))/R; e=sum(np.exp(-np.maximum(t-q,0)*90)*(t>=q) for q in (0,.011,.023)); return v*f_(g.normal(0,1,len(t)),[900,3800],'band')*e*.5
def pad(a,d,ns,v=1):
    n=int((d+1.6)*R); t=np.arange(n)/R; e=np.minimum(1,t/.8)*np.clip((d+1.6-t)/1.5,0,1)
    for j,m in enumerate(ns):
        for s in (-1,1): p=2*np.pi*hz(m)*2**(s*5/1200)*t+g.random()*6; add(mu,max(0,a),f_(sum(np.sin(k*p)/k**1.5 for k in range(1,7)),900+90*j,'low')*e*v*.10,.5+s*.32)
def paperfx(v=1,d=.35,lo=1200,hi=7000): t=np.arange(int(d*R))/R; m=np.abs(f_(g.normal(0,1,len(t)),38,'low')); return v*f_(g.normal(0,1,len(t)),[lo,hi],'band')*np.sin(np.pi*t/d)**1.4*(m/m.max())
def whoosh(d,v=1,f0=400,f1=2600):
    n=int(d*R); x=g.normal(0,1,n); u=np.arange(n)/n; e=np.sin(np.pi*u**1.6)**2; a=f_(x,[f0*.6,f0*1.6],'band'); b=f_(x,[f1*.6,min(f1*1.5,15000)],'band'); return v*(a*(1-u)+b*u)*e
def tick(v=1,f=1900): t=np.arange(int(.05*R))/R; return v*(np.sin(2*np.pi*f*t)*np.exp(-t*140)+.3*f_(g.normal(0,1,len(t)),3000,'high')*np.exp(-t*200))
bell=lambda m,v=1:v*sum(np.sin(2*np.pi*hz(m)*r*(t:=np.arange(int(2.6*R))/R))*np.exp(-t*q)*a for r,q,a in ((1,2.2,1),(2.01,3.5,.4),(3.02,5,.2),(5.4,9,.08)))
if os.environ.get('NOMUSIC'): bell=lambda m,v=1: np.zeros(8)
if K=='beat':     # إيقاع دف وتصفيق وعود، نوتة على كل ضربة
    CH=[(38,57,62,65,69),(34,58,62,65,70),(41,57,60,65,72),(36,55,60,64,67)]
    end=IN=0; nb=int(D/B)
    for b in range(nb):
        t=b*B; bar=b//4; s=b%4; lvl=0 if b<1 else .6 if b<5 else 1 if b<35 else .85; last=t>24.2
        if last: continue
        if s in (0,): add(mu,t,dum(.95*lvl))
        if s==1: add(mu,t+B/2,dum(.6*lvl))
        if s==2: add(mu,t,dum(.8*lvl))
        if s in (1,3) and b>=5: add(mu,t,clap(.55*lvl),.52); add(mu,t,tak(.35*lvl),.4)
        for q in (0,.5): add(mu,t+q*B,shk((.10 if q else .16)*lvl),.66)
        if b>=5: add(mu,t+.75*B,shk(.08),.3); add(mu,t+.5*B,tak(.18),.64)
    for b in range(0,nb,4):
        c=CH[(b//4)%4]; t=b*B
        if t>24: break
        pad(t,4*B,c[1:],.55); rf=[(0,0),(.75,2),(1.5,3),(2,1),(2.5,4),(3.25,3)] if b>=4 else [(0,0),(1.5,3),(2.5,4)]
        for q,i in rf: add(mu,t+q*B,oud(c[i]+(0 if i==0 else 0),.62 if i==0 else .42),.38 if i%2 else .6)
        for q in (0,1.5,2.5): n=int(.42*R); tt=np.arange(n)/R; add(mu,t+q*B,np.sin(2*np.pi*hz(c[0])*tt)*np.exp(-tt*4)*np.minimum(1,tt/.004),.5,.42)
    pad(24.0,2.0,(38,57,62,66,69),.8); [add(mu,24.0+.07*i,oud(m,.5,2.2),.3+.1*i) for i,m in enumerate((50,57,62,66,69,74))]; add(mu,24.0,dum(1))
    for k in range(5): add(fx,3+k*3.6-.28,whoosh(.55,.20,500,3000),.3+.1*k); add(fx,3+k*3.6+.62,whoosh(.3,.07,900,2200))
    add(fx,20.7,whoosh(.6,.22)); [add(fx,.15+.06*i,tick(.05,1500+30*i)) for i in range(20)]
    for i in range(3): add(fx,6.6+1.05+i*.42,mar(74+(0,3,7)[i],.12))
    for i in range(3): add(fx,10.2+.7+.75*i,mar((69,72,76)[i],.12))
    for i in range(3): add(fx,13.8+1.35+.6*i,tick(.16,900))
    add(fx,17.4+2.25,bell(81,.07)); add(fx,17.4+2.33,bell(86,.06)); [add(fx,21.25+.12*i,mar((62,65,69,72,74)[i],.16),.75-.12*i) for i in range(5)]; [add(fx,23.3+.17*i,mar((74,76,78,81,86)[i],.10)) for i in range(5)]; add(fx,25.2,tick(.22,1500))
    MV,WET=.50,.22
if K=='day':      # بيانو لبّاد هادئ ومساحات، وأصوات صباح وليل
    seq=[(41,60,65,69,72),(38,57,65,69,74),(34,58,62,65,74),(36,55,64,67,72)]*4; d=4*B
    for i,c in enumerate(seq):
        t=.6+i*d
        if t>D-1.5: break
        ng=17.2<t<21.8; pad(t,d,c[1:],.8 if ng else 1.0); pad(t,d,(c[0],),1.1)
        for q,j,v in ((0,0,.5),(0,3,.42),(1,2,.26),(1.5,4,.34),(2,3,.24),(3,1,.24),(3.5,4,.2)):
            if t+q*B<D-1.2: add(mu,t+q*B+g.normal(0,.006),felt(c[j]+(12 if j>2 and not ng else 0),v*(.7 if ng else 1)),.35+.08*j)
    def chirp(t0,v,pan):
        for i in range(int(g.integers(2,5))): f=g.uniform(3200,4600); n=int(g.uniform(.05,.11)*R); t=np.arange(n)/R; add(fx,t0+i*g.uniform(.10,.16),np.sin(2*np.pi*(f*t+g.uniform(-6000,9000)*t*t))*np.sin(np.pi*t/t[-1])**2*v,pan)
    for t0 in (.3,1.9,3.4,5.6,8.7,10.6,13.2,23.4,25.0,27.2,29.8): chirp(t0,g.uniform(.010,.022),g.uniform(.15,.85))
    cr=np.sin(2*np.pi*4350*T)*(np.maximum(0,np.sin(2*np.pi*27*T))**2)*(np.sin(2*np.pi*.95*T)>.1)*ss(17,18.2)*(1-ss(21.8,22.8)); cr=f_(cr,[3500,5500],'band'); fx+=np.stack([cr*.010,np.roll(cr,700)*.006],1)
    air=f_(g.normal(0,1,L),900,'low'); fx+=np.stack([air,np.roll(air,999)],1)*.004
    for t0 in (4.75,5.95,10.0,12.55,15.3,18.35,19.55,20.75,25.3): add(fx,t0+.04,tick(.07,1150),.52)
    add(fx,15.6,whoosh(1.9,.10,300,1500)); add(fx,17.4,tick(.18,700),.7); add(fx,22.2,whoosh(1.4,.07,400,2200)); add(fx,24.2,bell(84,.035)); add(fx,28.0,bell(77,.04)); add(fx,28.25,bell(81,.035))
    MV,WET=.46,.42
if K=='paper':    # ماريمبا وعود خفيف، وحفيف ورق مع كل حركة
    CH=[(43,59,62,67,71),(40,59,64,67,71),(36,60,64,67,76),(38,57,62,66,74)]; nb=int(D/B)
    for b in range(0,nb,4):
        c=CH[(b//4)%4]; t=b*B
        if t>D-2.6: break
        pad(t,4*B,c[1:],.45); add(mu,t,oud(c[0],.7,2)); add(mu,t+2*B,oud(c[0]+7,.45,1.6))
        for q,j in zip((0,.5,1,1.5,2,2.5,3,3.5),(1,3,4,2,3,4,2,3)): add(mu,t+q*B,mar(c[j]+12,.30 if q%1==0 else .20),.3+.1*j)
        if b>=8:
            for q in (0,1,2,3): add(mu,t+q*B+B/2,shk(.10),.68)
            add(mu,t+B,tak(.14),.4); add(mu,t+3*B,tak(.16),.6)
    t=D-2.6; pad(t,1.6,(43,59,62,67,74),.8); [add(mu,t+.09*i,mar(m,.34,1.6),.3+.09*i) for i,m in enumerate((67,71,74,79,83))]; add(mu,t,oud(43,.8,2.4))
    P=json.load(open('paper.json')); S1,S2,S3,S4,S5=P['cue']
    for t0,v,d_ in ((S1-.2,.5,.3),(S1+P['lift'],1,1.0),(S2-.1,.5,.3),(S2+.5,.6,.35),(S3-.6,1,.6),(S3-.15,.7,.5),(S3+.35,.6,.35),(S3+2.2,.6,.35),(S4-.6,1,.6),(S4-.1,.7,.5),(S4+.9,.5,.3),(S5-.35,1,.9),(S5+.1,.5,.3),(P['end'],.6,.35),(P['end']+.2,.6,.35),(P['end']+.4,.5,.3)): add(fx,t0,paperfx(.55*v,d_),.35+.3*g.random())
    for i in range(5):
        for j,q in enumerate((0,.62,1.25,1.9)): add(fx,S4+.15+.32*i+q,mar((67,69,71,74,76)[i]+(0,0,12,12)[j],.10),.3+.1*i); add(fx,S4+.15+.32*i+q,paperfx(.10,.10),.5)
    for t0 in (S1+P['lift']-.55,P['tap2']): add(fx,t0,tick(.20,800))
    sea=f_(g.normal(0,1,L),[250,1400],'band')*(.55+.45*np.sin(2*np.pi*.17*T))*ss(S1+P['lift']+.3,S2)*(1-ss(S3-.9,S3-.2)); fx+=np.stack([sea,np.roll(sea,2200)],1)*.030
    MV,WET=.48,.25
if K=='shatat':   # أصوات طبيعية فقط: ساعة، وتمرير، وحفيف، وليل هادئ. لا نغمة ولا موسيقى
    def clk(v,f=1): t=np.arange(int(.09*R))/R; return v*(f_(g.normal(0,1,len(t)),[1500*f,5200*f],'band')*np.exp(-t*170)+.5*f_(g.normal(0,1,len(t)),[380,900],'band')*np.exp(-t*75))
    t=.35; k=0
    while t<14.55:        # الساعة تتسارع مع ركض العقارب
        add(fx,t,clk(.55 if t<7.4 else .55+.25*min(1,(t-7.4)/5),1 if k%2 else .86),.38); k+=1
        t+=1.0 if t<4 else .8 if t<7.4 else max(.075,.55-.075*(t-7.4))
    add(fx,14.58,clk(1.5,.6),.4)
    for i,t0 in enumerate((22.0,23.9,25.0,26.0,27.0,28.0,29.0,30.0,31.0,32.0,33.0,34.0,35.0,36.0,37.0,38.0,39.0,40.0,41.0,42.0,43.0,44.0)): add(fx,t0,clk(.24,1 if i%2 else .86),.38)
    for t0 in (4.55,5.15,5.70,6.15,6.55,6.90,7.20,8.1,8.8,9.4,9.9,10.8,11.7,12.7,13.6): add(fx,t0,f_(whoosh(.20,.55,700,2600),6000,'low'),.5); add(fx,t0+.15,tick(.05,900))
    for i in range(14): add(fx,7.5+.17*i,paperfx(.13,.28,900,5000),.2+.045*i)
    sw_=f_(g.normal(0,1,L),[260,1500],'band')*(.5+.5*np.sin(2*np.pi*(.5*T+.05*T*T)))*ss(8.5,14)*(T<14.6); fx+=np.stack([sw_,np.roll(sw_,-1500)],1)*.045
    add(fx,19.55,whoosh(.95,.75,350,2400),.45); [add(fx,19.8+.05*i,paperfx(.22,.3),.6-.05*i) for i in range(8)]; add(fx,23.05,tick(.30,850)); add(fx,23.35,whoosh(.45,.16,500,2200))
    for t0 in (26.2,29.15): add(fx,t0,whoosh(.6,.16,500,2600),.35)
    for t0 in (30.9,43.3): add(fx,t0,tick(.14,900))
    nt=np.sin(2*np.pi*4350*T)*(np.maximum(0,np.sin(2*np.pi*27*T))**2)*(np.sin(2*np.pi*.95*T)>.1)*ss(20.5,23.5); nt=f_(nt,[3500,5500],'band'); fx+=np.stack([nt*.008,np.roll(nt,700)*.005],1)
    air=f_(g.normal(0,1,L),700,'low')*(1-.85*ss(14.55,14.7)*(1-ss(19.3,19.8))); fx+=np.stack([air,np.roll(air,999)],1)*.004; MV,WET=0,.1; mu+=1e-9
if K=='ihya':    # أصوات طبيعية فقط: ريح، ثم سكون، فقطرة، فمطر، فحفيف نبات وطيور
    st_=lambda y,k=999:np.stack([y,np.roll(y,k)],1); nz=lambda:g.normal(0,1,L); slow=lambda f,p:.5+.5*np.sin(2*np.pi*f*T+p)
    w=f_(nz(),[180,620],'band')*(.35+.65*slow(.21,0)*slow(.13,1))+.5*f_(nz(),[620,1500],'band')*slow(.17,2)**2; fx+=st_(w*(1-ss(4.7,5.5)),2100)*.10
    fx+=st_(f_(nz(),[90,260],'band')*ss(5.2,8.4)*(1-ss(8.9,9.02)))*.10
    def plop(v,f0,f1,d): t=np.arange(int(d*R))/R; f=f0+(f1-f0)*np.exp(-t*34); return v*np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*15)*np.minimum(1,t/.0015)
    add(fx,9.02,plop(1.5,560,190,.5)); add(fx,9.02,f_(plop(1.2,95,70,.6),160,'low')*2); add(fx,9.10,plop(.55,980,420,.3),.58)
    for i in range(16): add(fx,9.2+g.uniform(0,.9)*g.random(),plop(g.uniform(.05,.16),g.uniform(1400,2600),g.uniform(700,1100),.12),g.uniform(.3,.7))
    for i in range(26): t0=9.7+2.2*i/26; add(fx,t0,paperfx(.05+.05*g.random(),.16,1800,6500),g.uniform(.4,.6))
    for i in range(8): add(fx,10.7+i*g.uniform(.10,.17),plop(.18,900+90*i,520,.14),.3+.05*i)
    ra=ss(11.4,13.0)*(1-ss(15.6,18.2)); fx+=st_(f_(nz(),[1400,9000],'band')*ra,3100)*.040; fx+=st_(f_(nz(),[350,1400],'band')*ra)*.030
    for i in range(420):
        t0=g.uniform(11.6,17.6); add(fx,t0,plop(g.uniform(.02,.10)*float(np.interp(t0,[11.6,13,15.6,17.6],[.3,1,1,.1])),g.uniform(1500,4200),g.uniform(700,1700),.07),g.uniform(.05,.95))
    gr=np.abs(f_(nz(),22,'low')); gr/=gr.max(); gz=ss(12,13)*(1-ss(17,18.5))+.8*ss(24.2,25.2)*(1-ss(27.2,28.6)); fx+=st_(f_(nz(),[2200,8000],'band')*gr*gz,1700)*.10
    fx+=st_(f_(nz(),[250,1300],'band')*slow(.19,1)*ss(16.5,19),2500)*.048
    def bird(t0,v,pan,kind):
        for i in range(int(g.integers(2,6))): f=g.uniform(2700,3300) if kind else g.uniform(3700,4900); n=int(g.uniform(.05,.12)*R); t=np.arange(n)/R; add(fx,t0+i*g.uniform(.11,.17),np.sin(2*np.pi*(f*t+g.uniform(-7000,9000)*t*t)+(1.2*np.sin(2*np.pi*42*t) if kind else 0))*np.sin(np.pi*t/t[-1])**2*v,pan)
    for t0 in (16.4,17.3,18.0,18.9,21.3,22.2,23.0,23.9,24.6,25.2,26.7,27.5,28.2,28.9,29.3): bird(t0,g.uniform(.018,.042),g.uniform(.1,.9),g.random()<.4)
    MV,WET=0,.1; mu+=1e-9
import os
NM=os.environ.get('NOMUSIC')
if NM or K in ('shatat','ihya'): MV=0
n=int(2.2*R); ir=np.stack([f_(g.normal(0,1,n),4500,'low')*np.exp(-np.arange(n)/R/.55) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
mu/=np.sqrt((mu**2).mean())/.09; mu=np.tanh(mu*1.1)/1.1; mu=mu+np.stack([fftconvolve(mu[:,c],ir[:,c])[:L] for c in (0,1)],1)*WET; fx=fx+np.stack([fftconvolve(fx[:,c],ir[:,c])[:L] for c in (0,1)],1)*.25
vo=np.zeros(L); spans=[]
for f,a in V['vo']:
    y,_=librosa.load(f'v/{f}.wav',sr=R); k=600; y[:k]*=np.linspace(0,1,k); y[-1800:]*=np.linspace(1,0,1800); i=int(a*R); y=y[:L-i]; lv=np.sqrt(np.maximum(sosfiltfilt(butter(1,7,fs=R,output='sos'),y**2),1e-7)); y=y*np.clip((lv/np.percentile(lv,80))**-.4,.7,2.2); vo[i:i+len(y)]+=y*.13/np.sqrt((y[np.abs(y)>.02*np.abs(y).max()]**2).mean()); spans.append((f,a,round(a+len(y)/R,2)))
print(K,spans)
v=f_(vo,65,'high'); v=v+f_(v,[110,260],'band')*.28+f_(v,[2600,5500],'band')*.10; m=int(1.0*R); r=f_(g.normal(0,1,m)*np.exp(-np.arange(m)/R/.22),[250,4500],'band'); r/=np.sqrt((r**2).sum()); v=v+fftconvolve(v,r)[:L]*.09
e=np.sqrt(np.maximum(sosfiltfilt(butter(1,1.6,fs=R,output='sos'),v**2),0)); du=1-.62*np.clip(e/.07,0,1); M=(mu*MV+fx*(.9 if K!='day' else 1))*du[:,None]; mix=v[:,None]+M; mix*=(ss(0,.05)*(1-ss(D-.9,D-.02)))[:,None]
s=e>.05; NM or print('الصوت فوق الموسيقى dB',round(10*np.log10((v[s]**2).mean()/(M[s]**2).mean()),1))
O=K+('_nm' if NM else ''); sf.write(f'{O}_mix.wav',mix/np.abs(mix).max()*.9,R); subprocess.run(f'ffmpeg -v error -y -i {O}_mix.wav -af loudnorm=I=-15:TP=-1.5:LRA=13 -ar 48000 -t {D} {O}.wav',shell=True,check=True)
