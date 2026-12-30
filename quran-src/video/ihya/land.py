"""python land.py عرض عينات إطار|من:إلى:خطوة …: أرض ميتة تحييها قطرة. ٧٢٠ إطارا، ٢٤ في الثانية. المجسمات كلها حساب، بلا نماذج خارجية"""
import bpy,sys,os,math,time,numpy as np
from mathutils import Vector
from scipy.spatial import cKDTree
RW,SPP=int(sys.argv[1]),int(sys.argv[2]); OUT=os.environ.get('OUT','f'); HD=os.path.dirname(os.path.abspath(__file__)); N=720; SH=[0,5.2,8.6,12,18.6,30.01]
Q=float(os.environ.get('Q','1'))         # كثافة أقل للمعاينة
A=np.array; lin=lambda h:A([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (1,3,5)]); ss=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,u:a+(b-a)*u
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=sc.collection; sc.render.engine='CYCLES'; cy=sc.cycles
cy.samples=SPP; cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=5; cy.transparent_max_bounces=8; cy.caustics_reflective=cy.caustics_refractive=False
sc.render.resolution_x=RW; sc.render.resolution_y=RW*16//9; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.38; sc.render.image_settings.file_format='PNG'; sc.render.use_persistent_data=False
# ضجيج ناعم
_g=np.random.default_rng(3); _P=_g.permutation(512); _P=np.concatenate([_P,_P,_P]); _G=_g.uniform(-1,1,(512,))
def vn(x,y):
    xi,yi=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-xi,y-yi; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10); xi&=511; yi&=511; h=lambda a,b:_G[_P[_P[a]+b]&511]
    return mix(mix(h(xi,yi),h(xi+1,yi),u),mix(h(xi,yi+1),h(xi+1,yi+1),u),v)
fbm=lambda x,y,o=4:sum(vn(x*2**k+17*k,y*2**k-9*k)/2**k for k in range(o))
# ---- خامات: لون من الرؤوس، وضباب بحسب البعد
HZ=[]
def shader(name,rough=.8,trans=0,bump=0,rattr=False,spec=.3):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; o=n['Material Output']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    c=n.new('ShaderNodeVertexColor'); c.layer_name='Col'; l.new(c.outputs[0],b.inputs['Base Color']); out=b.outputs[0]
    if rattr: l.new(c.outputs[1],b.inputs['Roughness'])
    if bump:
        t=n.new('ShaderNodeTexCoord'); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=bump; z.inputs['Detail'].default_value=8; z.inputs['Roughness'].default_value=.68; l.new(t.outputs['Object'],z.inputs['Vector']); k=n.new('ShaderNodeBump'); k.inputs['Strength'].default_value=.55; k.inputs['Distance'].default_value=.01; l.new(z.outputs[0],k.inputs['Height']); l.new(k.outputs[0],b.inputs['Normal'])
    if trans:
        d=n.new('ShaderNodeBsdfTranslucent'); l.new(c.outputs[0],d.inputs[0]); x=n.new('ShaderNodeMixShader'); x.inputs[0].default_value=trans; l.new(out,x.inputs[1]); l.new(d.outputs[0],x.inputs[2]); out=x.outputs[0]
    e=n.new('ShaderNodeEmission'); cd=n.new('ShaderNodeCameraData'); mt=n.new('ShaderNodeMath'); mt.operation='MULTIPLY'; mt.inputs[1].default_value=-1/150; ex=n.new('ShaderNodeMath'); ex.operation='EXPONENT'; sb=n.new('ShaderNodeMath'); sb.operation='SUBTRACT'; sb.inputs[0].default_value=1
    l.new(cd.outputs['View Distance'],mt.inputs[0]); l.new(mt.outputs[0],ex.inputs[0]); l.new(ex.outputs[0],sb.inputs[1]); x=n.new('ShaderNodeMixShader'); l.new(sb.outputs[0],x.inputs[0]); l.new(out,x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); HZ.append((e,mt)); return m
GM=shader('ground',bump=26,rattr=True); BM=shader('blade',.55,.45); FM=shader('flower',.6,.4); WM=shader('bark',.9)
def solid(name,col,rough=.05,trans=1,ior=1.33):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value=(*col,1); b['Roughness'].default_value=rough; b['Transmission Weight'].default_value=trans; b['IOR'].default_value=ior; return m
WT=solid('water',(1,1,1),.0)
# ---- مجسم مدمج تتغير رؤوسه كل إطار
class Mesh:
    def __init__(s,n,nv,faces,mat,smooth=True):      # faces: قائمة مصفوفات (ن، ٣|٤)
        me=s.me=bpy.data.meshes.new(n); fs=[f for f in faces if len(f)]; li=np.concatenate([f.ravel() for f in fs]); ln=np.concatenate([np.full(len(f),f.shape[1]) for f in fs]); me.vertices.add(nv); me.loops.add(len(li)); me.polygons.add(len(ln)); me.loops.foreach_set('vertex_index',li.astype(np.int32)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(ln)[:-1]]).astype(np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(ln),smooth)); me.update(calc_edges=True)
        s.at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); s.o=bpy.data.objects.new(n,me); C.objects.link(s.o); me.materials.append(mat); s.nv=nv
    def set(s,P,col=None,a=None):
        s.me.vertices.foreach_set('co',P.astype(np.float32).ravel())
        if col is not None:
            c=np.ones((s.nv,4),np.float32); c[:,:3]=col
            if a is not None: c[:,3]=a
            s.at.data.foreach_set('color',c.ravel())
        s.me.update()
    def kill(s): me=s.me; bpy.data.objects.remove(s.o); bpy.data.meshes.remove(me)
def grid(xs,ys): X,Y=np.meshgrid(xs,ys); nx,ny=len(xs),len(ys); i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel(); return X.ravel(),Y.ravel(),np.stack([i,i+1,i+nx+1,i+nx],1)
def axis(a,b,st,far): n=int((b-a)/st/Q**.5); m=np.linspace(a,b,n); k=int(170*Q**.5); g=np.geomspace(st/Q**.5,far,k); return m,g
# ---- أرض متشققة: خلايا فورونوي
def cracks(X,Y,cell,seed=1):
    r=np.random.default_rng(seed); wx=X+cell*.28*fbm(X/cell*1.3,Y/cell*1.3,3); wy=Y+cell*.28*fbm(X/cell*1.3+50,Y/cell*1.3+9,3); near=(np.abs(X)<14)&(Y<24)&(Y>-9); d=np.full(len(X),.4*cell); idn=np.zeros(len(X)); 
    lo,hi=A([-15,-10]),A([15,25]); n=((hi-lo)/cell).astype(int); gx,gy=np.meshgrid(np.arange(n[0]),np.arange(n[1])); p=np.stack([gx.ravel(),gy.ravel()],1)*cell+lo+r.uniform(-.46,.46,(gx.size,2))*cell; q=np.stack([wx,wy],1)[near]; D,I=cKDTree(p).query(q,k=2,workers=-1); e=(D[:,1]**2-D[:,0]**2)/(2*np.maximum(np.linalg.norm(p[I[:,0]]-p[I[:,1]],axis=1),1e-6)); d[near]=e; idn[near]=r.uniform(-1,1,len(p))[I[:,0]]; return d,idn
def heart(x,y,s=1.42,cy_=.35): X=x/s; Y=(y-cy_)/s*1.06; f=(X*X+Y*Y-1)**3-X*X*Y**3; return -np.sign(f)*np.abs(f)**(1/3)    # موجب في الداخل
hill=lambda x,y:(lambda r:.10*fbm(x/5,y/5,3)*ss(r,1.5,9)+1.6*fbm(x/42+3,y/42,3)*ss(r,14,70)+(26+7*fbm(x/90,3+0*y,3))*ss(y+22*fbm(x/60+8,0*y+4,4),225,262)+5*fbm(x/25,y/25,4)*ss(y,235,270))(np.hypot(x,y))
MUD,MUD2,CR,WET,GR1,GR2=map(lin,('#b48f68','#94714f','#2a1a10','#6b4a30','#38551d','#6b8a30')); ROCK=lin('#9c7350')
class Ground:
    def __init__(s,xs,ys,cell,depth,so=1):
        s.x,s.y,f=grid(xs,ys); s.h=hill(s.x,s.y); s.d,s.id=cracks(s.x,s.y,cell); d2,_=cracks(s.x,s.y,cell*.33,7); s.cell=cell; w=cell*.055*(1+.5*vn(s.x/cell*2,s.y/cell*2)); s.c=1-ss(s.d,w*.35/so,w*1.25*so); s.c2=(1-ss(d2,.0,cell*.012))*.4*(s.d>w*1.4); s.curl=np.exp(-np.maximum(s.d-w,0)/(cell*.10))*.10*cell; s.dep=depth; s.n1=fbm(s.x/cell*.8,s.y/cell*.8,4); s.n2=fbm(s.x/cell*9,s.y/cell*9,3); s.m=Mesh('ground',len(s.x),[f],GM); s.far=ss(np.hypot(s.x,s.y),60,190)*(s.y>150)
    def up(s,g,wet,lift=0):          # g: ٠ يابسة، ١ حية
        z=s.h+(1-g)*(-s.dep*s.c-.12*s.dep*s.c2+s.curl+.018*s.cell*s.id+.012*s.cell*s.n2)+g*(.02*s.cell*s.n1); u=lambda q:q[:,None]
        c=mix(MUD,MUD2,u(np.clip(.5+.45*s.n1+.35*s.id,0,1)))*u(1+.12*s.n2); c=mix(c,CR,u(np.clip(s.c+.55*s.c2,0,1))); gc=mix(GR1,GR2,u(np.clip(.5+.7*fbm(s.x/3,s.y/3,3),0,1)))*u(1+.2*s.n2); c=mix(c,WET*u(1-.65*s.c),u(np.clip(wet,0,1)*(1-g))); gg=g*(1-.92*s.far); c=mix(c,gc,u(gg)); c=mix(c,ROCK*u(1+.35*fbm(s.x/30,s.h/3,3)),u(s.far*.9)); s.m.set(np.stack([s.x,s.y,z],1),c,np.clip(.93-.55*wet*(1-g),.2,1))
    def kill(s): s.m.kill()
# ---- عشب: كل نصلة سبع رؤوس
GA,GB,GC=map(lin,('#2f5416','#7fa23a','#b6bf5c'))
class Grass:
    def __init__(s,x,y,h,w,ta,r):
        n=s.n=len(x); s.x,s.y,s.H,s.w,s.ta=x,y,h,w,ta; s.z=hill(x,y)-.004; a=r.uniform(0,2*np.pi,n); s.dx,s.dy=np.cos(a),np.sin(a); s.b=r.uniform(.15,.75,n); s.ph=r.uniform(0,6.28,n); i=np.arange(n)[:,None]*7; s.m=Mesh('grass',n*7,[np.concatenate([i+A([0,1,3,2]),i+A([2,3,5,4])]),i+A([4,5,6])],BM); t=np.clip(.45+.32*r.normal(0,1,n)+.35*fbm(x/1.7,y/1.7,2),0,1)[:,None]; c=np.where(t<.6,mix(GA,GB,t/.6),mix(GB,GC,(t-.6)/.4)); s.c=np.stack([c*k for k in (.35,.35,.7,.7,1.05,1.05,1.3)],1).reshape(-1,3); s.first=True
    def up(s,t,wind):
        u=np.clip((t-s.ta)/1.15,0,1); k=1-(1-u)**3; k=k+.10*np.sin(np.pi*np.clip((t-s.ta-.6)/1.4,0,1)); H=s.H*k; W=s.w*np.minimum(1,k*1.4); gu=wind*(.5+.5*np.sin(1.9*t-s.x*.9-s.y*.55))+.12*np.sin(5*t+s.ph); P=np.empty((s.n,7,3),np.float32)
        for j,(f,wd) in enumerate(((0,1),(.4,.9),(.76,.6),(1,0))):
            L=H*(s.b*f*f*.75); cx=s.x+s.dx*L+gu*H*f*f*.42; cy_=s.y+s.dy*L+gu*H*f*f*.15; cz=s.z+H*f*(1-.22*s.b*f-.12*np.abs(gu)*f)
            for q,sg in (((0,1),(1,-1)) if j<3 else ((0,0),)): o=6 if j==3 else j*2+q; P[:,o,0]=cx-s.dy*W*wd*sg; P[:,o,1]=cy_+s.dx*W*wd*sg; P[:,o,2]=cz
        s.m.set(P.reshape(-1,3),s.c if s.first else None); s.first=False; s.m.o.hide_render=bool(not (u>0).any())
    def kill(s): s.m.kill()
# ---- زهور: قالب لكل نوع، يكبر من القاعدة
def tmpl(kind,r):
    V=[];F=[];K=[]
    def quad(p,c): i=len(V); V.extend(p); K.extend([c]*4); F.append((i,i+1,i+2,i+3))
    st=lin('#5c7a35')
    for a in (0,1.57): dx,dy=.007*math.cos(a),.007*math.sin(a); quad([(-dx,-dy,0),(dx,dy,0),(dx*.7,dy*.7,1 if kind else .96),(-dx*.7,-dy*.7,1 if kind else .96)],st)
    if kind==0:     # خزامى: سنبلة بنفسجية
        cs=[lin(h) for h in ('#7b57b8','#9a78d2','#6a48a6','#b79be4')]
        for k in range(26):
            z=.52+.48*(k/25); a=k*2.4; rr=.040*(1-.62*(k/25)); e=.040*(1-.4*k/25); cx,cy_=rr*math.cos(a),rr*math.sin(a); tx,ty=-math.sin(a)*e*.62,math.cos(a)*e*.62; ox,oy=math.cos(a)*e*.75,math.sin(a)*e*.75; c=cs[int(r.integers(0,4))]; quad([(cx-tx*.35,cy_-ty*.35,z-.02),(cx+tx*.35,cy_+ty*.35,z-.02),(cx+tx+ox,cy_+ty+oy,z+.022),(cx-tx+ox,cy_-ty+oy,z+.022)],c); quad([(cx-tx*.5,cy_-ty*.5,z-.018),(cx+tx*.5,cy_+ty*.5,z-.018),(cx+tx*.4,cy_+ty*.4,z+.034),(cx-tx*.4,cy_-ty*.4,z+.034)],c*.75)
    else:           # أقحوان أبيض، وحوذان أصفر
        pc=lin('#f6f1e2') if kind==1 else lin('#f2c02c'); ct=lin('#d9952a') if kind==1 else lin('#9a5a14'); np_=11 if kind==1 else 9
        for k in range(np_):
            a=6.283*k/np_; ca,sa=math.cos(a),math.sin(a); R=.145; w=.036; quad([(ca*.03-sa*w*.5,sa*.03+ca*w*.5,1),(ca*.03+sa*w*.5,sa*.03-ca*w*.5,1),(ca*R+sa*w,sa*R-ca*w,1.028),(ca*R-sa*w,sa*R+ca*w,1.028)],pc*(.92+.08*(k%2)))
        for k in range(6): a=6.283*k/6; b=6.283*(k+1)/6; quad([(0,0,1.03),(.042*math.cos(a),.042*math.sin(a),1.008),(.042*math.cos((a+b)/2),.042*math.sin((a+b)/2),1.008),(.042*math.cos(b),.042*math.sin(b),1.008)],ct)
    return A(V),A(F),A(K)
class Flowers:
    def __init__(s,kind,x,y,h,ta,r):
        s.V,F,K=tmpl(kind,r); n=s.n=len(x); m=len(s.V); s.kind=kind; s.x,s.y,s.h,s.ta=x,y,h,ta; s.z=hill(x,y); a=r.uniform(0,6.28,n); s.ca,s.sa=np.cos(a),np.sin(a); s.tl=r.uniform(-.28,.28,(n,2)); s.ph=r.uniform(0,6.28,n); s.m=Mesh('fl',n*m,[(F[None]+np.arange(n)[:,None,None]*m).reshape(-1,4)],FM); s.c=(K[None]*r.uniform(.8,1.15,(n,1,1))).reshape(-1,3); s.first=True
    def up(s,t,wind):
        u=np.clip((t-s.ta)/1.5,0,1); k=(1-(1-u)**3)[:,None]; o=(ss(t-s.ta,.75,1.75)*(1+.18*np.sin(np.pi*np.clip((t-s.ta-1)/1.2,0,1))))[:,None]; V=s.V; h=s.h[:,None]*k; x,y,z=V[None,:,0],V[None,:,1],V[None,:,2]; gu=(wind*(.5+.5*np.sin(1.9*t-s.x*.9-s.y*.55))+.10*np.sin(3.3*t+s.ph))[:,None]; rr=np.where(np.hypot(x,y)>.0075,o,1); q=h*rr
        lx=(x*s.ca[:,None]-y*s.sa[:,None])*q; ly=(x*s.sa[:,None]+y*s.ca[:,None])*q; bz=z*z; P=np.stack([s.x[:,None]+lx+h*bz*(s.tl[:,:1]+gu*.32),s.y[:,None]+ly+h*bz*(s.tl[:,1:]+gu*.12),s.z[:,None]+h*z*(1-.05*np.abs(gu))-(lx*s.tl[:,:1]+ly*s.tl[:,1:])*1.3],2); s.m.set(P.reshape(-1,3),s.c if s.first else None); s.first=False; s.m.o.hide_render=bool(not (u>0).any())
    def kill(s): s.m.kill()
# ---- شجرة طلح: عارية ثم تورق
class Tree:
    def __init__(s,pos,ta,seed=4):
        r=np.random.default_rng(seed); V=[];F=[];L=[]
        def br(p,d,l,w,dep):
            pts=[p]; 
            for i in range(4): d=d+r.normal(0,.16,3); d[2]+=.02 if dep<3 else -.12; d/=np.linalg.norm(d); pts.append(pts[-1]+d*l/4)
            i0=len(V)
            for i,q in enumerate(pts):
                ww=w*(1-.42*i/4); t=np.cross(d,[0,0,1.01]); t/=np.linalg.norm(t); b=np.cross(d,t)
                for k in range(6): V.append(q+ww*(math.cos(k*1.047)*t+math.sin(k*1.047)*b))
            for i in range(4):
                for k in range(6): F.append((i0+i*6+k,i0+i*6+(k+1)%6,i0+i*6+6+(k+1)%6,i0+i*6+6+k))
            if dep>=3: L.extend([pts[j]+r.normal(0,.035,3) for j in (1,2,3,4) for _ in range(9)])
            if dep<5:
                for k in range(3 if dep else 4): a=r.uniform(0,6.28); sp=.62 if dep else .55; nd=d+sp*A([math.cos(a),math.sin(a),.12]); br(pts[-1 if k<2 else 3],nd/np.linalg.norm(nd),l*r.uniform(.62,.8),w*.58,dep+1)
        br(A([0,0,-.05]),A([.10,.02,1.]),.95,.062,0); s.pos=A([*pos,hill(A([pos[0]]),A([pos[1]]))[0]]); P=A(V)+s.pos; s.b=Mesh('bark',len(P),[A(F)],WM); s.b.set(P,np.tile(lin('#5b4636'),(len(P),1))*r.uniform(.7,1.2,(len(P),1))); s.L=A(L)+s.pos; n=len(s.L); s.ta=ta+.9*r.random(n); a=r.normal(0,1,(n,2,3)); u=a[:,0]/np.linalg.norm(a[:,0],axis=1)[:,None]; v=np.cross(u,a[:,1]); v/=np.linalg.norm(v,axis=1)[:,None]; s.q=np.stack([-u*.5,v*.5,u*.5,-v*.5],1)*r.uniform(.045,.085,(n,1,1))*A([1,1,.6]); s.l=Mesh('leaf',n*4,[np.arange(n*4).reshape(-1,4)],BM); c=mix(lin('#3f6420'),lin('#88a845'),r.random((n,1))); s.c=np.repeat(c,4,0); s.ph=r.uniform(0,6.28,n)
    def up(s,t): k=ss(t,0,1)*0+ss((t-s.ta)/1.1,0,1); P=s.L[:,None]+s.q*k[:,None,None]; P[...,0]+=(.012*np.sin(2.2*t+s.ph))[:,None]; s.l.set(P.reshape(-1,3),s.c); s.l.o.hide_render=bool(not (k>0).any())
    def kill(s): s.b.kill(); s.l.kill()
# ---- سماء وشمس
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; wn,wl=W.node_tree.nodes,W.node_tree.links
def nd(t,**k):
    q=wn.new(t); [setattr(q,a,b) for a,b in k.items()]; return q
bg=wn['Background']; tc=nd('ShaderNodeTexCoord'); sp=nd('ShaderNodeSeparateXYZ'); wl.new(tc.outputs['Generated'],sp.inputs[0]); mr=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); mr.inputs[1].default_value=-.02; mr.inputs[2].default_value=.62; wl.new(sp.outputs[2],mr.inputs[0]); m1=nd('ShaderNodeMix',data_type='RGBA'); wl.new(mr.outputs[0],m1.inputs[0])
dt=nd('ShaderNodeVectorMath',operation='DOT_PRODUCT'); wl.new(tc.outputs['Generated'],dt.inputs[0]); pw=nd('ShaderNodeMath',operation='POWER',use_clamp=True); mx=nd('ShaderNodeMath',operation='MAXIMUM'); mx.inputs[1].default_value=0; wl.new(dt.outputs['Value'],mx.inputs[0]); wl.new(mx.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=26
mp=nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.1,1.1,5.5); wl.new(tc.outputs['Generated'],mp.inputs[0]); nz=nd('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=7; nz.inputs['Roughness'].default_value=.55; wl.new(mp.outputs[0],nz.inputs['Vector']); cr=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); cr.inputs[1].default_value=.50; cr.inputs[2].default_value=.72; wl.new(nz.outputs[0],cr.inputs[0]); cm=nd('ShaderNodeMath',operation='MULTIPLY'); wl.new(cr.outputs[0],cm.inputs[0]); m2=nd('ShaderNodeMix',data_type='RGBA'); wl.new(cm.outputs[0],m2.inputs[0]); wl.new(m1.outputs[2],m2.inputs[6]); m3=nd('ShaderNodeMix',data_type='RGBA',blend_type='ADD'); wl.new(pw.outputs[0],m3.inputs[0]); wl.new(m2.outputs[2],m3.inputs[6]); wl.new(m3.outputs[2],bg.inputs[0])
L_=bpy.data.lights.new('s','SUN'); L_.angle=.02; SUN=bpy.data.objects.new('s',L_); C.objects.link(SUN)
def sky(hor,top,cloud,cl,glow,es,sun,sc_,az,el,dens):
    m1.inputs[6].default_value=(*hor,1); m1.inputs[7].default_value=(*top,1); m2.inputs[7].default_value=(*cloud,1); cm.inputs[1].default_value=cl; m3.inputs[7].default_value=(*glow,1); bg.inputs[1].default_value=es; d=A([math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)]); dt.inputs[1].default_value=tuple(d); SUN.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); L_.energy=sun; L_.color=tuple(sc_)
    for e,mt in HZ: e.inputs[0].default_value=(*(hor*es),1); mt.inputs[1].default_value=-1/dens
DRY=dict(hor=lin('#b39673'),top=lin('#6d6660'),cloud=lin('#8b7a68'),cl=.7,glow=lin('#8a6a45'),es=.75,sun=1.5,sc_=lin('#ffd9ad'),az=-1.15,el=.33,dens=120)
RAIN=dict(hor=lin('#b9c2bd'),top=lin('#5f7280'),cloud=lin('#dfe3df'),cl=.6,glow=lin('#c9b083'),es=.95,sun=2.3,sc_=lin('#fff0d2'),az=-.95,el=.42,dens=170)
GOLD=dict(hor=lin('#f7dba6'),top=lin('#6f9cc0'),cloud=lin('#fff0d6'),cl=.75,glow=lin('#ffc46a'),es=1.05,sun=4.4,sc_=lin('#ffe0ac'),az=-.42,el=.36,dens=330)
def smix(a,b,u): sky(**{k:mix(a[k],b[k],u) for k in a})
ca=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',ca); C.objects.link(cam); sc.camera=cam; ca.clip_start=.004; ca.clip_end=2000
def look(p,t,lens,dof=None,fs=2.8):
    cam.location=p; cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); ca.lens=lens; ca.dof.use_dof=dof is not None
    if dof: ca.dof.focus_distance=dof; ca.dof.aperture_fstop=fs
if os.environ.get('VAL'): sc.render.resolution_x=sc.render.resolution_y=RW
def drops(n,name,seg=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16*seg,ring_count=10*seg,radius=1); b=bpy.context.object.data; V=np.empty(len(b.vertices)*3); b.vertices.foreach_get('co',V); V=V.reshape(-1,3); F4=[tuple(p.vertices) for p in b.polygons]; bpy.data.objects.remove(bpy.context.object); m=len(V); mk=lambda k:(A([f for f in F4 if len(f)==k])[None]+np.arange(n)[:,None,None]*m).reshape(-1,k); return V,Mesh(name,n*m,[mk(4),mk(3)],WT)
class Quads:      # غبار يعلو حول القطرة، أو خيوط مطر
    def __init__(s,n,name,a):
        m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(.82,.80,.74,1); tr=t.nodes.new('ShaderNodeBsdfTransparent'); x=t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=a; t.links.new(tr.outputs[0],x.inputs[1]); t.links.new(e.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],t.nodes['Material Output'].inputs[0]); s.n=n; s.m=Mesh(name,n*4,[np.arange(n*4).reshape(-1,4)],m); s.m.o.visible_shadow=False; s.m.o.visible_transmission=False; s.m.o.visible_diffuse=False
    def set(s,p,w,h): o=np.zeros((s.n,4,3)); o[:,0,2]=-h; o[:,2,2]=h; o[:,1,0]=w; o[:,3,0]=-w; s.m.set((p[:,None]+o).reshape(-1,3))
    def kill(s): s.m.kill()
# ---- المشاهد
R0=np.random.default_rng(11); st={}
def sample(n,cx,cy_,half,r0,r1,r): a=r.uniform(-half,half,n); q=np.exp(r.uniform(np.log(r0),np.log(r1),n)); return cx+q*np.sin(a),cy_+q*np.cos(a),q
O=A([.0,1.15]); T4=12.15
arr=lambda x,y:(lambda d:T4+5.0*np.log1p(d/.22)/np.log1p(320/.22)+.18*vn(x*2.1,y*2.1))(np.hypot(x-O[0],y-O[1]))
def build(i):
    [o.kill() for o in st.values() if hasattr(o,'kill')]; st.clear(); r=np.random.default_rng(21+i)
    if i in (0,3):
        m,g=axis(-1.5,1.5,.006,500); xs=np.concatenate([-1.5-g[::-1],m,1.5+g]); m,g=axis(-.8,4.2,.007,520); ys=np.concatenate([-.8-np.geomspace(.01,3,20)[::-1],m,4.2+g]); st['g']=Ground(xs,ys,.30,.075); st['ar']=arr(st['g'].x,st['g'].y); st['t']=Tree((.95,6.2),arr(A([.95]),A([6.2]))[0]+.5)
        if i==3:
            st['rn']=Quads(1300,'rain',.30); st['rp']=r.uniform((-3,.4,0),(3,9,1),(1300,3))
            n=int(230000*Q); x,y,q=sample(n,0,-1.6,.42,.7,75,r); st['gr']=Grass(x,y,r.uniform(.07,.21,n)*(1+q/60),.0026*(1+q/2.6),arr(x,y)+.1,r)
            for k,n,sd in ((0,5200,1),(1,1500,2),(2,1700,3)):
                n=int(n*Q); x,y,q=sample(n*3,0,-1.6,.42,1.5,42,r); ok=np.argsort(-(vn(x/1.6+31*sd,y/1.6)+.5*r.random(len(x))))[:n]; x,y,q=x[ok],y[ok],q[ok]; st[f'f{k}']=Flowers(k,x,y,r.uniform(.20,.36,n)*(1+q/40),arr(x,y)+r.uniform(.35,1.1,n),r)
    if i==2:
        m,g=axis(-.34,.34,.0011,30); xs=np.concatenate([-.34-g[::-1],m,.34+g]); m,g=axis(-.42,.45,.0012,40); ys=np.concatenate([m,.45+g]); st['g']=Ground(xs,ys,.17,.05,1.7); st['V'],st['d']=drops(150,'spl'); q=np.random.default_rng(5); a=q.uniform(0,6.28,150); e=q.uniform(.75,1.42,150); v_=.35+1.25*q.random(150)**1.8; st['v']=np.stack([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)],1)*v_[:,None]; st['rr']=.0007+.0026*q.random(150)**3
        G=st['g']; k=(np.hypot(G.x,G.y)<.05); j=np.where(k)[0][np.argmax(G.c[k]-3*np.hypot(G.x,G.y)[k])]; st['at']=A([G.x[j],G.y[j],G.h[j]-.02]); n=14*9; f=(np.arange(13)[:,None]*9+np.arange(8)).ravel(); lf=lambda o:np.stack([f,f+1,f+10,f+9],1)+o; ns=20*8; e=(np.arange(19)[:,None]*8); s1=np.concatenate([np.stack([e+k,e+(k+1)%8,e+8+(k+1)%8,e+8+k],2).reshape(-1,4) for k in range(8)]); st['sp']=Mesh('sprout',ns+4*n,[np.concatenate([s1]+[lf(ns+q_*n) for q_ in range(4)])],BM)
    if i==1:
        st['V'],st['d']=drops(1,'drop',6); im=bpy.data.images.load(HD+'/valley.jpg'); m=bpy.data.materials.new('v'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; tx=n.nodes.new('ShaderNodeTexImage'); tx.image=im; tx.extension='EXTEND'; e=n.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=1.6; n.links.new(tx.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],n.nodes['Material Output'].inputs[0]); me=bpy.data.meshes.new('v'); w,h=2.0*im.size[0]/im.size[1],2.0; xo=.27; me.from_pydata([(-w/2+xo,.55,-h/2),(w/2+xo,.55,-h/2),(w/2+xo,.55,h/2),(-w/2+xo,.55,h/2)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(l,'uv',c) for l,c in zip(uv.data,((1,1),(0,1),(0,0),(1,0)))]; o=st['pl']=bpy.data.objects.new('v',me); C.objects.link(o); me.materials.append(m); o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False; st['mt']=Quads(90,'motes',.55); st['mp']=r.uniform((-.6,.22,0),(.6,1.0,1),(90,3)); st['ms']=r.uniform(.002,.005,90)
    if i==4:
        m,g=axis(-3.0,3.0,.010,500); xs=np.concatenate([-3-g[::-1],m,3+g]); m,g=axis(-4.2,4.6,.011,520); ys=np.concatenate([-4.2-np.geomspace(.02,4,14)[::-1],m,4.6+g]); G=st['g']=Ground(xs,ys,.30,.075); T5=24.3; ins=lambda x,y:heart(x,y)+.07*vn(x*5,y*5); ta5=lambda x,y:T5+1.9*np.hypot(x,y-.25)/1.5+.12*vn(x*3,y*3); st['hz']=ins(G.x,G.y); st['ar']=np.where(st['hz']>-.02,ta5(G.x,G.y),0)
        n=int(300000*Q); x=r.uniform(-3.4,3.4,n); y=r.uniform(-4.4,6.5,n); n2=int(120000*Q); x2,y2,q2=sample(n2,0,-1,.5,6.5,90,r); q=np.concatenate([0*x+2,q2]); x=np.concatenate([x,x2]); y=np.concatenate([y,y2]); h=ins(x,y); v=np.where(h>.0,ta5(x,y)+.15,0.); st['gr']=Grass(x,y,r.uniform(.07,.19,len(x))*(1+q/60)*np.where(np.abs(h)<.12,.75,1),.0036*(1+np.maximum(q-3,0)/3.2),v,r)
        for k,n,sd in ((0,3800,1),(1,1700,2),(2,2300,3)):       # المرج حول القلب، ثم القلب خزامى
            n=int(n*Q); a=r.uniform(-3.4,3.4,n*2); b=r.uniform(-4.3,6.5,n*2); c,d,_=sample(n*2,0,-1,.5,6.5,50,r); x=np.concatenate([a,c]); y=np.concatenate([b,d]); w=vn(x/1.5+31*sd,y/1.5)+.5*r.random(len(x)); w[ins(x,y)>-.10]=-9
            if k==0: w[np.hypot(x,y)<2.6]-=1.2
            ok=np.argsort(-w)[:n]; ok=ok[w[ok]>-5]; x,y=x[ok],y[ok]; st[f'f{k}']=Flowers(k,x,y,r.uniform(.19,.32,len(x))*(1+np.maximum(np.hypot(x,y)-5,0)/40),np.zeros(len(x)),r)
        n=int(9000*Q); x=r.uniform(-1.9,1.9,n); y=r.uniform(-1.5,2.3,n); ok=ins(x,y)>.03; x,y=x[ok],y[ok]; st['fh']=Flowers(0,x,y,r.uniform(.22,.36,len(x)),ta5(x,y)+r.uniform(.1,.6,len(x)),r); st['t']=Tree((2.6,11.5),0,6)
def path(t,K):
    for (a,x),(b,y) in zip(K,K[1:]):
        if a<=t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); return [mix(A(p,float),A(q,float),u) for p,q in zip(x,y)]
    return [A(p,float) for p in (K[0][1] if t<K[0][0] else K[-1][1])]
cur=None
def setup(t):
    global cur; i=int(np.searchsorted(SH,t+1e-6)-1)
    if i!=cur: build(i); cur=i
    G=st.get('g')
    if i==0:
        G.up(0*G.x,0*G.x); st['t'].up(-9); smix(DRY,RAIN,0); u=t/5.2; look((.0,-1.75+.35*u,.62-.05*u),(.12,4.2,.62),30)
    if i==1:
        u=(t-5.2)/3.4; v=t-5.2; V=st['V'].copy(); z=V[:,2]; w=.05*math.sin(9*v)*math.exp(-.25*v); P=V*A([1+w,1+w,1-1.6*w])*.031; P[:,2]*=np.where(z>0,1.10,.93); P+=.0006*np.sin(V[:,[1,2,0]]*3+7*v); st['d'].set(P); dd=mix(.40,.205,ss(u,0,1)); look((.0,-dd,.011),(0,0,.011),62,dd-.02,5.6)
        p=st['mp']; z=((p[:,2]+.55*v)%1-.5)*1.5; k=np.where(p[:,1]<.03,0,st['ms']); st['mt'].set(np.stack([p[:,0],p[:,1],z],1),k,k*2.2); smix(DRY,RAIN,.10)
    if i==2:
        v=t-8.6; hit=.42; r=np.hypot(G.x,G.y)+.012*G.n1; R=.012+.30*(1-math.exp(-1.0*max(0,v-hit))); wet=(1-ss(r,R*.75,R))*(v>hit); G.up(0*G.x+0,wet)
        if v>hit: q=v-hit; k=(r<.09); z=G.m.me.vertices
        V=st['V']; q=v-hit; n=150; s_=.40       # بطء
        if q<0: c=np.tile([0,0,9.],(n,1)); c[0]=(0,0,.012+.62*(-q)*1.05); rr=np.where(np.arange(n)==0,.013,1e-5)
        else: tt=q*s_; c=st['v']*tt*.62+A([0,0,-4.9*tt*tt]); g0=c[:,2]<-.004; rr=np.where(g0,1e-5,st['rr']*1.25)
        st['d'].set((V[None]*rr[:,None,None]*A([1,1,1.2])+c[:,None]).reshape(-1,3))
        # النبتة: ساق تنحني ثم تستقيم، وورقتان ثم ورقتان
        g=ss(v,1.05,3.3); B=st['at']; H=.105*g; s=np.linspace(0,1,20); bend=(1-ss(v,1.9,3.2)); cx=B[0]+.022*np.sin(s*2.2)*g+.020*bend*s**3; cz=B[2]+H*(s-.30*bend*s**4)+.02*g; cy_=B[1]-.012*s*g; rad=.0030*(1-.45*s)*min(1,3*g)+1e-6; an=np.arange(8)*.7854; P=[np.stack([cx[:,None]+rad[:,None]*np.cos(an),cy_[:,None]+rad[:,None]*np.sin(an),np.repeat(cz[:,None],8,1)],2).reshape(-1,3)]; K=[mix(lin('#cfd79a'),lin('#6f9a35'),np.repeat(s,8)[:,None])]
        for j,(sd,at,sz,t0) in enumerate(((1,19,.046,1.75),(-1,19,.043,1.85),(.35,13,.026,2.4),(-.45,14,.024,2.5))):
            o=ss(v,t0,t0+1.3); a=np.linspace(0,1,14)[:,None]; b=np.linspace(-1,1,9)[None]; wd=.36*np.sin(np.pi*a**.8)**.85; L=sz*o+1e-6; el=mix(1.35,.42,o)+.05*math.sin(2.1*t+j); xx=a*L; yy=b*wd*L; zz=.10*L*b*b*np.sin(np.pi*a)-.38*L*a*a; X=xx*math.cos(el)-zz*math.sin(el); Z=xx*math.sin(el)+zz*math.cos(el); hd=(0 if sd>0 else math.pi)+(.5*sd if abs(sd)<1 else -.35*sd); P.append(np.stack([cx[at]+X*math.cos(hd)-yy*math.sin(hd),cy_[at]+X*math.sin(hd)+yy*math.cos(hd),cz[at]+Z],2).reshape(-1,3)); K.append(np.broadcast_to(mix(lin('#86c23e'),lin('#cdea7c'),np.clip(.35+.5*np.abs(b)-.5*(np.abs(b)<.06),0,1)[...,None]),(14,9,3)).reshape(-1,3))
        st['sp'].set(np.concatenate(P),np.concatenate(K)); st['sp'].o.hide_render=bool(g<=0); u=ss(v,.2,3.4); smix(DRY,GOLD,.15+.45*u); look((mix(.10,-.05,u),mix(-.46,-.37,u),mix(.17,.115,u)),(st['at'][0]*u,st['at'][1]*u,mix(.012,.066,u)),50,mix(.47,.375,u),5.6)
    if i==3:
        g=ss(t-st['ar'],0,1.0); G.up(g,ss(t-st['ar'],-.35,.1)); wd=.35+.15*math.sin(.8*t); st['t'].up(t); [st[k].up(t,wd) for k in ('gr','f0','f1','f2')]; p=st['rp']; w=.0009*(1+p[:,1].clip(0)/3)*(1-ss(t,14.6,16.6))*ss(t,12,12.5); st['rn'].set(np.stack([p[:,0],p[:,1],((p[:,2]-1.15*t)%1)*5],1),w,w*0+.10*(t<16.6)); smix(RAIN,GOLD,ss(t,14.2,18.4)*.85); p,q=path(t,[(12,((.0,-.1,.20),(.0,1.5,.06))),(13.4,((.0,-.65,.36),(.03,2.4,.42))),(16.2,((.0,-1.75,.70),(.12,4.2,1.10))),(18.6,((.0,-1.95,.92),(.12,4.2,1.42)))]); look(p,q,30)
    if i==4:
        hz=st['hz']; g=np.where(hz>-.02,ss(t-st['ar'],0,1.0),1.); g=np.minimum(1,g+0*g); G.up(g,ss(t-st['ar'],-.4,.1)*(hz>-.02)); wd=.30+.15*math.sin(.8*t); st['t'].up(t); [st[k].up(t,wd) for k in ('gr','f0','f1','f2','fh')]; smix(RAIN,GOLD,.75+.25*ss(t,24,28)); p,q=path(t,[(18.6,((.0,-1.0,5.6),(.0,1.62,.0))),(24.6,((.0,-1.55,5.0),(.0,1.52,.0))),(29.6,((.0,-4.9,4.1),(.0,2.6,1.25)))]); look(p,q,32)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in [f for a in sys.argv[3:] for f in (range(*map(int,a.split(':'))) if ':' in a else [int(a)])]:
        if f>=N: continue
        t0=time.time(); setup(f/24); t1=time.time(); cy.seed=f; sc.render.filepath=os.path.abspath(f'{OUT}/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FR',f,round(t1-t0,1),round(time.time()-t1,1),flush=True)
