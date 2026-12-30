# SIM=1 python man.py: محاكاة ذيل الثوب وهو ينسدل على الساقين المتربعتين (قيود أطوال وتصادم مع دوال المسافة)، والناتج skirt.npz
from scipy.ndimage import map_coordinates
NA,NS=360,84; g_=np.random.default_rng(3); E_=lambda k,d:float(os.environ.get(k,d)); F_,X_,Bk,Zr=E_('FR',.345),E_('XR',.52),.33,E_('ZR',.285)
lo=A((-.72,-.62,-.06)); h=.008; ax=[np.arange(l,u,h) for l,u in zip(lo,(.72,.46,.40))]; V=np.empty([len(a) for a in ax],np.float32)
for i,x in enumerate(ax[0]):
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij'); P_=np.stack([np.full_like(Y,x),Y,Z],-1); V[i]=su(.02,legs(P_),torso(P_)+.006,feet(P_),Z-.002)
V=gaussian_filter(V,.7); G=np.gradient(V,h); smp=lambda F,p:map_coordinates(F,((p-lo)/h).reshape(-1,3).T,order=1,mode='nearest').reshape(p.shape[:-1])
def ring(a): d=A((math.sin(a),-math.cos(a),0)); rs=np.linspace(.02,.30,281); v=torso(A((0,.04,Zr))+rs[:,None]*d); return float(rs[np.argmax(v>0)])-.003
an=2*np.pi*np.arange(NA)/NA; r0=A([ring(a) for a in an]); s_,c_=np.sin(an),-np.cos(an); q=2.6; fy=np.where(c_<0,F_,Bk); ro=((abs(s_)/X_)**q+(abs(c_)/fy)**q)**(-1/q); u=np.linspace(0,1,NS)[None]; ph=g_.uniform(0,6,8)
r=r0[:,None]+(ro-r0)[:,None]*u; wv=E_('WV',.014)*u**.8*sum(k*np.sin(n*an+p) for n,k,p in ((11,1,ph[0]),(17,.8,ph[1]),(26,.45,ph[2]),(7,.6,ph[3])))[:,None]
X=np.stack([r*s_[:,None],.04+r*c_[:,None],Zr+wv],-1); R0=X.copy(); O=X.copy(); idx=np.arange(NA*NS).reshape(NA,NS)
pairs=[]
def addp(a,b,k):
    a,b=a.ravel(),b.ravel(); m=np.linalg.norm(R0.reshape(-1,3)[a]-R0.reshape(-1,3)[b],axis=1); pairs.append((a,b,m,k))
for st_,k in ((1,1.),(3,.10)):
    for o in range(2*st_):
        a=idx[[i for i in range(NA) if (i%(2*st_))==o and not (i+st_>=NA and (NA%(2*st_)))]]; addp(a,np.roll(idx,-st_,0)[a[:,0]//NS],k)
        js=[j for j in range(NS-st_) if (j%(2*st_))==o]; addp(idx[:,js],idx[:,[j+st_ for j in js]],k)
for o in (0,1):
    ii=np.arange(o,NA,2)
    for p in (0,1): jj=np.arange(p,NS-1,2); a=idx[np.ix_(ii,jj)]; b=idx[np.ix_((ii+1)%NA,jj+1)]; addp(a,b,.35); addp(idx[np.ix_((ii+1)%NA,jj)],idx[np.ix_(ii,jj+1)],.35)
X=X.reshape(-1,3); O=O.reshape(-1,3); W=np.ones((NA,NS)); W[:,:2]=0; W=W.ravel(); t0=time.time(); N_=int(E_('N',200)); TH_=.0045
for n in range(N_):
    v=(X-O)*.985; O=X.copy(); X=X+(v+A((0,0,-9.8*(1/110)**2)))*W[:,None]
    for it in range(9):
        for a,b,m,k in pairs:
            d=X[b]-X[a]; l=np.sqrt((d*d).sum(1))+1e-9; ws=W[a]+W[b]+1e-9; c=(k*(l-m)/l/ws)[:,None]*d; X[a]+=c*W[a][:,None]; X[b]-=c*W[b][:,None]
        if it%3==2:
            s=smp(V,X); hit=s<TH_; p=X[hit]; nn=np.stack([smp(q_,p) for q_ in G],-1); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; X[hit]+=nn*(TH_-s[hit])[:,None]*W[hit][:,None]
            if it==8: mv=X[hit]-O[hit]; mv-=nn*(mv*nn).sum(1)[:,None]; X[hit]-=mv*.55*W[hit][:,None]
    if n%100==99: print('F',n+1,round(time.time()-t0),X.min(0).round(3),X.max(0).round(3),round(float(np.abs(X-O).mean()*1e4),2),flush=True)
v=X.reshape(NA,NS,3); fs=[(i*NS+j,((i+1)%NA)*NS+j,((i+1)%NA)*NS+j+1,i*NS+j+1) for i in range(NA) for j in range(NS-1)]
v=v*.5+.25*(np.roll(v,1,0)+np.roll(v,-1,0)); np.savez_compressed(os.environ.get('SK',HD+'/skirt.npz'),v=np.round(v.reshape(-1,3)*20000).astype(np.int16),f=np.array(fs,np.int32))
