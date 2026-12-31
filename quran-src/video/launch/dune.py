import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as GF,map_coordinates as MC
# كثبان: حقل ارتفاعات بقمم حادة، يُنظر إليه بمنظور ويُضاء من الجانب
N=2048;g=np.random.default_rng(5);v,u=np.mgrid[0:N,0:N]/N
def wn(s,seed):
    r=np.random.default_rng(seed).normal(0,1,(N,N));r=GF(r,s,mode='wrap');return r/r.std()
w1,w2=wn(150,1),wn(70,2)
def ridge(f,ang,warp,seed):
    p=(u*np.cos(ang)+v*np.sin(ang))*f+warp*w1+.10*w2;s=p%1;return np.where(s<.72,(s/.72)**1.7,((1-s)/.28)**1.15)
h=ridge(5,1.25,.55,0)*(.55+.45*np.clip(wn(120,3)*.5+.5,0,1))+.18*ridge(13,1.05,.7,1);h=GF(h,1.6,mode='wrap')*62
rip=np.sin((u*.35+v)*N*.55+3*w2)*.10
gy,gx=np.gradient(h+rip*1.2);n=np.dstack([-gx,-gy,np.full_like(h,.55)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
L=np.array([-.86,-.18,.48]);L/=np.linalg.norm(L);lit=np.clip((n@L),0,1)
W,H=1500,900
def view(z0,cam,hor,out,near,far,x0):
    im=np.zeros((H,W));al=np.zeros((H,W));top=np.full(W,H);X=(np.arange(W)-W/2)/W
    z=near
    while z<far:
        xx=(x0+X*z*1.25)%N;zz=np.full(W,(z0+z)%N);hh=MC(h,[zz,xx],order=1,mode='wrap');y=((cam-hh)/z*950+hor);sh=MC(lit,[zz,xx],order=1,mode='wrap')
        fog=1-np.clip(z/far,0,1)**1.6*.55;yi=np.clip(y,0,H).astype(int)
        for x in np.nonzero(yi<top)[0]:im[yi[x]:top[x],x]=(.10+.9*sh[x])*fog;al[yi[x]:top[x],x]=1
        top=np.minimum(top,yi);z*=1.0045
    a=GF(al,.7);c=GF(im*al,.8)/np.maximum(GF(al,.8),1e-3)
    Image.fromarray((np.dstack([np.clip(c,0,1)]*3+[a])*255).astype('uint8'),'RGBA').save(out)
view(300,112,190,'w/dune1.png',150,1500,700);view(1200,96,330,'w/dune2.png',90,330,1500)
