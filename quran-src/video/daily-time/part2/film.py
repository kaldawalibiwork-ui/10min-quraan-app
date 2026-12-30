"""python film.py عرض عينات إطار [إطار…] أو من:إلى:خطوة. المكان والضوء والخامات من ../film.py"""
import sys,os
HD=os.path.dirname(os.path.abspath(__file__)); exec('\n'.join(open(os.environ.get('PART1',HD+"/../film.py"),encoding='utf-8').read().split('\n')[1:81]))
N=1152; sc.frame_end=N-1; D=48; rng=np.random.default_rng(11); f1=lambda t,a,b:float(sm(t,a,b)); lerp=lambda a,b,u:a+(b-a)*u
class NT:
    """اختصار لبناء عقد المواد"""
    def __init__(s,m): s.nt=m.node_tree; s.n=s.nt.nodes; s.L=s.nt.links; s.b=s.n.get('Principled BSDF')
    def put(s,x,i): s.L.new(x,i) if hasattr(x,'node') else setattr(i,'default_value',x)
    def M(s,op,a,b=0,c=0):
        q=s.n.new('ShaderNodeMath'); q.operation=op; [s.put(x,q.inputs[i]) for i,x in enumerate((a,b,c))]; return q.outputs[0]
    def val(s,v=0): q=s.n.new('ShaderNodeValue'); q.outputs[0].default_value=v; return q.outputs[0]
    def img(s,f,vec,ext='REPEAT'): t=s.n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{HERE}/tex/{f}',check_existing=True); t.image.colorspace_settings.name='Non-Color'; t.extension=ext; s.L.new(vec,t.inputs['Vector']); return t.outputs['Color']
    def xyz(s,src): q=s.n.new('ShaderNodeSeparateXYZ'); s.L.new(src,q.inputs[0]); return q.outputs
    def vec(s,x,y,z=0): q=s.n.new('ShaderNodeCombineXYZ'); [s.put(v,q.inputs[i]) for i,v in enumerate((x,y,z))]; return q.outputs[0]
    def co(s,k): return s.n.new('ShaderNodeTexCoord').outputs[k]
    def mix(s,f,a,b): q=s.n.new('ShaderNodeMix'); q.data_type='RGBA'; I=[x for x in q.inputs if x.type=='RGBA']; s.put(f,q.inputs[0]); s.put(a,I[0]); s.put(b,I[1]); return [x for x in q.outputs if x.type=='RGBA'][0]
    def noise(s,vec,sc_,det=3): q=s.n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc_; q.inputs['Detail'].default_value=det; s.L.new(vec,q.inputs['Vector']); return q.outputs[0]
    def bump(s,h,st=.4,d=.02): q=s.n.new('ShaderNodeBump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=d; s.L.new(h,q.inputs['Height']); s.L.new(q.outputs[0],s.b.inputs['Normal'])
# ——— الأرض: نقش هندسي مطعم، وأمواج تنبسط من المصحف
W=NT(fl); X,Y,_=W.xyz(W.co('Object')); tile=W.img('tile.png',W.vec(W.M('DIVIDE',X,1.15),W.M('DIVIDE',Y,1.15)))
R=W.M('SQRT',W.M('ADD',W.M('MULTIPLY',X,X),W.M('MULTIPLY',Y,Y))); WV=[]; tot=0; hh=0
for i in range(5):
    r,a=W.val(-9),W.val(0); d=W.M('DIVIDE',W.M('SUBTRACT',R,r),.17); g=W.M('EXPONENT',W.M('MULTIPLY',W.M('MULTIPLY',d,d),-1)); tot=W.M('ADD',tot,W.M('MULTIPLY',g,a)); d2=W.M('DIVIDE',W.M('SUBTRACT',R,r),.42); hh=W.M('ADD',hh,W.M('MULTIPLY',W.M('MULTIPLY',W.M('EXPONENT',W.M('MULTIPLY',W.M('MULTIPLY',d2,d2),-1)),W.M('SINE',W.M('MULTIPLY',W.M('SUBTRACT',R,r),21))),a)); WV.append((r,a))
rest,restR=W.val(0),W.val(0); q=W.n.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; W.L.new(R,q.inputs['Value']); W.L.new(restR,q.inputs['From Max']); q.inputs['From Min'].default_value=0; q.inputs['To Min'].default_value=1; q.inputs['To Max'].default_value=0
W.L.new(W.mix(W.M('MULTIPLY',tile,.55),lin('#103A30'),lin('#B08E4E')),W.b.inputs['Base Color']); W.L.new(W.M('MULTIPLY',tile,.8),W.b.inputs['Metallic'])
W.b.inputs['Emission Color'].default_value=lin('#E3B866'); W.L.new(W.M('ADD',W.M('MULTIPLY',W.M('ADD',tile,.045),W.M('MULTIPLY',tot,2.6)),W.M('MULTIPLY',tile,W.M('MULTIPLY',rest,q.outputs[0]))),W.b.inputs['Emission Strength']); W.bump(hh,.55,.03)
# ——— قاعدة رخامية وكرسي خشبي منقوش
st=empty('stand'); em=mat('stone',lin('#0F342B'),.1,.2,coat=.6)
def cyl(n,r,h,z,m,r2=None,bv=.012):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=96,radius1=r,radius2=r2 or r,depth=h); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',len(p.vertices)==4) for p in me.polygons]; o=obj(n,me,m,st); o.location=(0,0,z); q=o.modifiers.new('b','BEVEL'); q.width=bv; q.segments=3; q.limit_method='ANGLE'; return o
cyl('p1',1.16,.14,.07,em); cyl('p1g',1.175,.02,.145,gold,bv=.004); cyl('p2',.98,.30,.29,em); cyl('p2g',.995,.022,.445,gold,bv=.004); cyl('p3',.93,.03,.465,em)
Z0=.48; TH=math.radians(40); LL,UL=.80,.92; ZH=Z0+LL*math.sin(TH); wood=mat('wood',(1,1,1,1),0,.33,coat=.35); W=NT(wood); O=W.xyz(W.co('Object'))
gr=W.noise(W.vec(W.M('MULTIPLY',O[0],1.6),W.M('MULTIPLY',O[1],22),W.M('MULTIPLY',O[2],22)),1.3,6); fg=W.noise(W.vec(W.M('MULTIPLY',O[0],3),W.M('MULTIPLY',O[1],150),O[2]),1,2); col=W.mix(W.M('MULTIPLY',W.M('SUBTRACT',gr,.3),2.2),lin('#3E2212'),lin('#8C5A2C')); col=W.mix(W.M('MULTIPLY',fg,.35),col,lin('#2C170B'))
tl=W.img('tile2.png',W.vec(W.M('DIVIDE',W.M('SUBTRACT',O[0],.04),.29),W.M('DIVIDE',W.M('ADD',O[1],.435),.29))); inn=W.M('MULTIPLY',W.M('LESS_THAN',W.M('ABSOLUTE',O[1]),.435),W.M('LESS_THAN',W.M('ABSOLUTE',W.M('SUBTRACT',O[0],.44)),.40)); inl=W.M('MULTIPLY',tl,inn)
W.L.new(W.mix(inl,col,lin('#C9A45C')),W.b.inputs['Base Color']); W.L.new(inl,W.b.inputs['Metallic']); W.bump(W.M('ADD',W.M('MULTIPLY',inl,-.6),W.M('MULTIPLY',gr,.25)),.5,.01)
def board(s):
    ar=[(-LL,.30)]+[(-LL+.52*math.sin(u)**.75,.30*math.cos(u)) for u in np.linspace(.12,math.pi/2,12)]; ar+= [(x,-y) for x,y in ar[::-1][1:]]
    pts=[(-LL,-.5)]+[(-.12,-.5),(-.06,-.46),(0,-.5)]+[(UL-.12,-.5),(UL-.03,-.42),(UL,-.3),(UL-.02,-.16),(UL+.05,0),(UL-.02,.16),(UL,.3),(UL-.03,.42),(UL-.12,.5)]+[(0,.5),(-.06,.46),(-.12,.5),(-LL,.5)]+ar
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,-.045)) for x,y in pts]); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,.045)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('bd'); bm.to_mesh(me); bm.free(); o=obj('bd',me,wood,st); q=o.modifiers.new('b','BEVEL'); q.width=.007; q.segments=2; q.limit_method='ANGLE'; q.angle_limit=.9
    o.location=(0,0,ZH); o.rotation_euler=(0,-TH,0) if s>0 else (0,-(math.pi-TH),0)
    if s<0: o.scale=(1,1,-1)
    return o
board(1); board(-1)
# ——— المصحف: مغلق على شقه الأيسر، ثم يُفتح غلافه إلى اليمين
BW,BH,CT,PT=1.0,1.38,.026,.085; bk=empty('book'); bk.location=(0,0,ZH+.004)
cv=mat('cover',lin('#134438'),0,.36,coat=.25); W=NT(cv); O=W.xyz(W.co('Object')); t_=W.img('cover.png',W.vec(W.M('ADD',W.M('DIVIDE',O[0],BW),.5),W.M('ADD',W.M('DIVIDE',O[2],BH),.5)),'CLIP'); W.L.new(W.mix(t_,lin('#134438'),lin('#DDB667')),W.b.inputs['Base Color']); W.L.new(t_,W.b.inputs['Metallic']); W.bump(W.M('MULTIPLY_ADD',W.noise(W.co('Object'),90),.12,t_),.45,.02)
plain=mat('plain',lin('#134438'),0,.4,coat=.2); pg=mat('pages',lin('#EADBB8'),0,.6); W=NT(pg); O=W.xyz(W.co('Object')); ln=W.M('GREATER_THAN',W.M('SINE',W.M('MULTIPLY',O[2],900)),0); W.L.new(W.mix(ln,lin('#D9C48F'),lin('#F4EBD8')),W.b.inputs['Base Color']); sideE=W.b.inputs['Emission Strength']; W.b.inputs['Emission Color'].default_value=lin('#FFE7B8')
fp=mat('fpage',IV,0,.6); W=NT(fp); pi_=W.n.new('ShaderNodeTexImage'); pi_.image=bpy.data.images.load(f'{HERE}/tex/page.png'); W.L.new(W.co('UV'),pi_.inputs['Vector']); W.L.new(pi_.outputs['Color'],W.b.inputs['Base Color']); W.L.new(W.mix(1,(0,0,0,1),pi_.outputs['Color']),W.b.inputs['Emission Color']); pgE=W.b.inputs['Emission Strength']
hL,hR=empty('hL',bk),empty('hR',bk); PWd,PHt=BW-.035,BH-.06; NU=30; U=np.linspace(0,1,NU+1)
def prof(op): return PT*(1-float(sm(op,0,.45))*np.exp(-U*PWd/.045))*(1+.30*op*np.sin(math.pi*U**.8))
class Half:
    def __init__(s,sg,par,mt):
        s.sg=sg; c=slab('cov',BW,BH,CT,.03,.006,mt,par); c.rotation_euler=(math.pi/2,0,0); c.location=(sg*BW/2,0,CT/2)
        F=[(i,i+1,NU+1+i+1,NU+1+i) for i in range(NU)]; s.top=bpy.data.meshes.new('top'); s.top.from_pydata([(0,0,0)]*(2*NU+2),[],F); uv=s.top.uv_layers.new()
        for l in s.top.loops: i=l.vertex_index; uv.data[l.index].uv=(U[i%(NU+1)],i//(NU+1))
        [setattr(p,'use_smooth',True) for p in s.top.polygons]; obj('top',s.top,fp,par)
        k=NU+1; s.side=bpy.data.meshes.new('side'); s.side.from_pydata([(0,0,0)]*(4*k),[],[(i,i+1,k+i+1,k+i) for i in range(NU)]+[(2*k+i,2*k+i+1,3*k+i+1,3*k+i) for i in range(NU)]+[(k-1,3*k-1,4*k-1,2*k-1)]); obj('side',s.side,pg,par)
    def shape(s,op):
        h=CT+prof(op); x=s.sg*U*PWd; y=PHt/2; o=np.ones(NU+1); a=np.stack([x,-y*o,h],1); b=np.stack([x,y*o,h],1); a0=np.stack([x,-y*o,CT*o],1); b0=np.stack([x,y*o,CT*o],1)
        s.top.vertices.foreach_set('co',np.concatenate([a,b]).ravel().astype(np.float32)); s.side.vertices.foreach_set('co',np.concatenate([a0,a,b0,b]).ravel().astype(np.float32)); s.top.update(); s.side.update()
QL,QR=Half(-1,hL,plain),Half(1,hR,cv); spn=slab('spine',1,BH,.03,.0,0,plain,bk); spn.data.transform(Matrix.Rotation(math.pi/2,4,'X'))
nL=np.array([math.sin(TH),0,math.cos(TH)]); nR=np.array([-math.sin(TH),0,math.cos(TH)]); uL=np.array([-math.cos(TH),0,math.sin(TH)]); uR=np.array([math.cos(TH),0,math.sin(TH)])
LV=[]
for i in range(5):   # أوراق تتقلب وحدها
    me=bpy.data.meshes.new('leaf'); me.from_pydata([(0,0,0)]*(2*NU+2),[],[(j,j+1,NU+1+j+1,NU+1+j) for j in range(NU)]); uv=me.uv_layers.new()
    for l in me.loops: j=l.vertex_index; uv.data[l.index].uv=(U[j%(NU+1)],j//(NU+1))
    [setattr(p,'use_smooth',True) for p in me.polygons]; LV.append((obj('leaf',me,fp,bk),me))
def leafshape(i,tau):
    o,me=LV[i]; o.hide_render=bool(not 0<tau<1)
    if o.hide_render: return
    h=(CT+prof(1)+.004)[:,None]; A=U[:,None]*PWd*uL+h*nL; B=U[:,None]*PWd*uR+h*nR; e=float(sm(tau,0,1)); ph=math.pi-TH-(math.pi-2*TH)*e; bend=1.15*math.sin(math.pi*tau)
    an=ph+bend*(U-.35)*(1 if tau<2 else 1); dx=np.cumsum(np.concatenate([[0],np.cos(an[1:])]))*PWd/NU; dz=np.cumsum(np.concatenate([[0],np.sin(an[1:])]))*PWd/NU; C_=np.stack([dx,0*dx,dz+CT+.03],1); a=float(sm(tau,.16,0)) if tau<.16 else 0; b=float(sm(tau,.84,1)); a=1-float(sm(tau,0,.2)); P_=C_*(1-a-b)+A*a+B*b
    y=np.array([0,PHt/2,0]); me.vertices.foreach_set('co',np.concatenate([P_-y,P_+y]).ravel().astype(np.float32)); me.update()
def book(t):
    op=f1(t,9.9,14.0); ph=math.pi-TH-(math.pi-2*TH)*op; hL.rotation_euler=(0,TH,0); hR.rotation_euler=(0,-ph,0); T2=2*(CT+PT)+.004; k=1-f1(op,0,1) if 0 else max(0,math.cos(math.pi/2*min(1,op*1.0)))
    piv=nL*T2*k; hR.location=Vector(piv); QL.shape(op); QR.shape(op); d=Vector(piv); spn.location=d/2; spn.rotation_euler=(0,-math.atan2(d.z,d.x) if k>0 else 0,0); spn.scale=(max(d.length+.02*(k>0),1e-3),1,1); spn.hide_render=bool(k<.02)
    for i,(a,b) in enumerate(((10.9,14.3),(11.4,14.9),(12.1,15.5),(19.6,22.4),(21.9,24.7))): leafshape(i,min(1,max(0,(t-a)/(b-a))) if op>.35 or i>2 else 0)
    return op
inner=light('AREA','inner',(0,-.1,ZH+.75),(0,-.1,0),0,lin('#FFE9C2'),.9); up=light('POINT','up',(0,-.15,ZH+.42),(0,0,0),0,lin('#FFE3B0'),.28)
for o in (inner,up): o.visible_camera=False; o.visible_glossy=False
# ——— حُزم الضوء: سطوح مضافة الضوء تواجه الكاميرا
def beam(n,w0,w1,h,col,streak,core):
    m=bpy.data.materials.new(n); m.use_nodes=True; W=NT(m); W.n.remove(W.b); u,v,_=W.xyz(W.co('UV')); x=W.M('MULTIPLY',W.M('SUBTRACT',u,.5),2); g=W.M('EXPONENT',W.M('MULTIPLY',W.M('MULTIPLY',x,x),-core)); ed=W.M('SUBTRACT',1,W.M('POWER',W.M('ABSOLUTE',x),2.5)); tm=W.val(0); st_=W.val(0); top=W.val(1)
    ns=W.noise(W.vec(W.M('MULTIPLY',x,streak),W.M('MULTIPLY',tm,.55),W.M('SUBTRACT',W.M('MULTIPLY',v,.8),W.M('MULTIPLY',tm,.18))),1,2); s=W.M('POWER',W.M('MULTIPLY',W.M('MAXIMUM',W.M('SUBTRACT',ns,.22),0),1.9),2) if streak else 1
    q=W.n.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHERSTEP'; W.L.new(v,q.inputs['Value']); q.inputs['From Min'].default_value=0; W.L.new(top,q.inputs['From Max']); q.inputs['To Min'].default_value=1; q.inputs['To Max'].default_value=0; lo=W.n.new('ShaderNodeMapRange'); lo.interpolation_type='SMOOTHSTEP'; W.L.new(v,lo.inputs['Value']); lo.inputs['From Max'].default_value=.05
    e=W.n.new('ShaderNodeEmission'); e.inputs[0].default_value=lin(col); W.L.new(W.M('MULTIPLY',W.M('MULTIPLY',W.M('MULTIPLY',g,ed),W.M('MULTIPLY',s,lo.outputs[0])),W.M('MULTIPLY',q.outputs[0],st_)),e.inputs[1]); ad=W.n.new('ShaderNodeAddShader'); tr=W.n.new('ShaderNodeBsdfTransparent'); W.L.new(e.outputs[0],ad.inputs[0]); W.L.new(tr.outputs[0],ad.inputs[1]); W.L.new(ad.outputs[0],next(x for x in W.n if x.type=='OUTPUT_MATERIAL').inputs['Surface'])
    K=14; me=bpy.data.meshes.new(n); me.from_pydata([((i/K-.5)*(w0+(w1-w0)*j/K),0,h*j/K) for j in range(K+1) for i in range(K+1)],[],[(j*(K+1)+i,j*(K+1)+i+1,(j+1)*(K+1)+i+1,(j+1)*(K+1)+i) for j in range(K) for i in range(K)]); uv=me.uv_layers.new()
    for l in me.loops: i=l.vertex_index; uv.data[l.index].uv=((i%(K+1))/K,(i//(K+1))/K)
    o=obj(n,me,m); o.visible_shadow=False; o.visible_diffuse=False; return o,tm,st_,top
ST=beam('stream',.95,2.1,2.7,'#FBEBCB',5.5,1.6); BM=beam('beam',.34,1.7,6.5,'#E6BC6C',0,7.5); SW=beam('sweep',2.2,2.2,6,'#F2CF8C',2.2,3.2)
# ——— الطريق: درجات، كل درجة كآية، تضيء واحدة بعد واحدة
CP=np.array([(0,-1.55),(0,-2.6),(-.10,-4.2),(-.28,-5.9),(-.18,-7.4),(.55,-8.7),(1.9,-9.55),(3.6,-10.0),(5.6,-10.2),(8,-10.3)])
from scipy.interpolate import CubicSpline
_c=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(CP,axis=0),axis=1))]); _s=CubicSpline(_c,CP); _u=np.linspace(0,_c[-1],900); _p=_s(_u); _l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(_p,axis=0),axis=1))]); PL=_l[-1]
def path(s): s=np.clip(s,0,PL); return np.stack([np.interp(s,_l,_p[:,0]),np.interp(s,_l,_p[:,1])],-1)
def tang(s): d=path(np.asarray(s)+.05)-path(np.asarray(s)-.05); return d/np.maximum(np.linalg.norm(d,axis=-1,keepdims=True),1e-9)
LT=np.array([0,1.2,4.6,8.6,PL]); LTt=np.array([26.0,28.4,34.2,40.6,46.2]); tl_=lambda s:np.interp(s,LT,LTt); front=lambda t:float(np.interp(t,LTt,LT))
STEP=[]; sv=np.arange(.25,PL-.1,.62)
for i,s in enumerate(sv):
    m=mat(f'st{i}',lin('#14483B'),.1,.24,coat=.5); W=NT(m); O=W.xyz(W.co('Object')); t_=W.img('step.png',W.vec(W.M('ADD',W.M('DIVIDE',O[0],.82),.5),W.M('ADD',W.M('DIVIDE',O[2],.53),.5)),'CLIP'); up_=W.M('LESS_THAN',O[1],-.03); t_=W.M('MULTIPLY',t_,up_); W.L.new(W.mix(t_,lin('#14483B'),lin('#C9A45C')),W.b.inputs['Base Color']); W.L.new(t_,W.b.inputs['Metallic']); W.b.inputs['Emission Color'].default_value=lin('#F0C679'); g=W.val(0); W.L.new(W.M('MULTIPLY',W.M('ADD',t_,.05),g),W.b.inputs['Emission Strength'])
    o=slab('step',.82,.53,.08,.05,.008,m,None,5); p=path(s); d=tang(s); o.rotation_euler=Euler((-math.pi/2,0,math.atan2(d[1],d[0])+math.pi/2)); o.location=(p[0],p[1],-.06); r_=slab('rim',.835,.545,.02,.055,.004,gold,None,5); r_.rotation_euler=o.rotation_euler; STEP.append((o,r_,p,g,float(tl_(s)),s))
glow=[light('POINT','g',(0,0,0),(0,0,0),0,lin('#F2C777'),.25) for _ in range(3)]
for o in glow: o.visible_camera=False; o.visible_glossy=False
# ——— أقواس ترتسم حين يبلغها النور
GT=[]; gtm=mat('gate',lin('#D8B36A'),1,.24,lin('#D9A94F'),.16)
for s,w,h in ((1.7,1.28,3.7),(4.3,1.34,3.9),(6.7,1.42,4.1)):
    p=path(s); d=tang(s); e=empty('gate'); e.location=(p[0],p[1],0); e.rotation_euler=(0,0,math.atan2(d[1],d[0])+math.pi/2); cs=[]
    for off,rad in ((0,.026),(.13,.009)):
        for sg in (-1,1):
            cu=bpy.data.curves.new('g','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.use_fill_caps=True; sp_=cu.splines.new('POLY'); w_=w+off; pt=[(-w_,0),(-w_,(h-1.5)/2),(-w_,h-1.5)]+[(-w_*math.cos(u)**.9,h-1.5+(1.5+off)*math.sin(u)**.85) for u in np.linspace(.08,math.pi/2,22)]; sp_.points.add(len(pt)-1)
            for q,(a,b) in zip(sp_.points,pt): q.co=(sg*a,0,b,1)
            o=bpy.data.objects.new('gate',cu); C.objects.link(o); o.parent=e; cu.materials.append(gtm); cu.bevel_factor_mapping_end='SPLINE'; cs.append(o)
    GT.append((cs,float(tl_(s))))
# ——— شجيرات تنبت بعد أن تضيء الدرجة: علم يتبعه عمل
brk=mat('bark',lin('#A9803F'),.75,.38); lfm=[mat('lfE',lin('#2F7D63'),0,.35,lin('#2F7D63'),.16,coat=.4),mat('lfG',lin('#C9A45C'),.55,.3,lin('#C9A45C'),.12)]; bud=mat('bud',IV,0,.4,lin('#FFD892'),2.4); budE=NT(bud).b.inputs['Emission Strength']
class Tree:
    def __init__(s,x,y,h,seed,t0):
        r=np.random.default_rng(seed); s.t0=t0; s.A=[];s.O=[];s.S=[];F=[];mi=[];n=0; s.poly=[]
        def branch(p,d,L,rad,s0,lv):
            nonlocal n
            K=9; pts=[p]; dd=d/np.linalg.norm(d)
            for _ in range(K): dd=dd+r.normal(0,.10,3)+np.array([0,0,.07]); dd/=np.linalg.norm(dd); pts.append(pts[-1]+dd*L/K)
            pts=np.array(pts); ss=s0+np.linspace(0,L,K+1); bi=len(s.poly); s.poly.append((ss,pts)); base=n
            for k in range(K+1):
                t_=pts[min(k+1,K)]-pts[max(k-1,0)]; t_/=np.linalg.norm(t_); a=np.cross(t_,[.3,.9,.1]); a/=np.linalg.norm(a); b=np.cross(t_,a); R_=rad*(1-.72*k/K)
                for j in range(6): s.A.append(bi); s.S.append(ss[k]); s.O.append((a*math.cos(j*math.pi/3)+b*math.sin(j*math.pi/3))*R_); n+=1
            F.extend((base+k*6+j,base+k*6+(j+1)%6,base+(k+1)*6+(j+1)%6,base+(k+1)*6+j) for k in range(K) for j in range(6)); mi.extend([0]*(K*6))
            if lv>0:
                for k in r.choice(np.arange(3,K+1),4 if lv>1 else 3,replace=False):
                    a=r.uniform(0,6.28); branch(pts[k],np.array([math.cos(a),math.sin(a),r.uniform(.35,.9)]),L*r.uniform(.5,.68),rad*.5,ss[k],lv-1)
            if lv<2:
                for k in range(2,K+1):
                    for _ in range(3 if lv==0 else 1):
                        v=r.normal(0,1,3); v[2]+=.4; v/=np.linalg.norm(v); w=np.cross(v,r.normal(0,1,3)); w/=np.linalg.norm(w); nn=np.cross(v,w); l=.085*r.uniform(.7,1.25)*h; q=[v*0,v*l*.45+w*l*.24+nn*l*.05,v*l,v*l*.45-w*l*.24+nn*l*.05]
                        for z in q: s.A.append(bi); s.S.append(ss[k]+.05); s.O.append(z)
                        F.append((n,n+1,n+2,n+3)); mi.append(1 if r.random()<.72 else 2); n+=4
            if lv==0 and r.random()<.6:
                c=len(s.A)
                for z in OC: s.A.append(bi); s.S.append(ss[-1]+.35); s.O.append(np.array(z)*.019*h)
                F.extend(tuple(c+i for i in f) for f in OF); mi.extend([3]*len(OF)); n+=len(OC)
        branch(np.zeros(3),np.array([r.normal(0,.12),r.normal(0,.12),1.]),.62*h,.026*h,0,2)
        s.A=np.array(s.A); s.S=np.array(s.S); s.O=np.array(s.O); s.mx=s.S.max(); s.me=bpy.data.meshes.new('tree'); s.me.from_pydata(np.zeros((n,3)).tolist(),[],F); [s.me.materials.append(m) for m in (brk,*lfm,bud)]; s.me.polygons.foreach_set('material_index',mi); s.ob=obj('tree',s.me); s.ob.location=(x,y,0); s.sd=seed
    def grow(s,t):
        g=float(np.clip((t-s.t0)/5.2,0,1)); g=(1-(1-g)**2.2)*(s.mx+.3); s.ob.hide_render=bool(g<=0)
        if g<=0: return
        X_=np.empty_like(s.O); Sg=np.minimum(s.S,g)
        for i,(ss,p) in enumerate(s.poly):
            k=s.A==i; X_[k]=np.stack([np.interp(Sg[k],ss,p[:,c]) for c in range(3)],1)
        X_+=s.O*sm(g-s.S,-.02,.28)[:,None]; X_[:,0]+=.012*np.sin(t*1.1+s.sd+X_[:,2]*2)*X_[:,2]; s.me.vertices.foreach_set('co',X_.ravel().astype(np.float32)); s.me.update()
_b=bmesh.new(); bmesh.ops.create_icosphere(_b,subdivisions=1,radius=1); _b.verts.ensure_lookup_table(); OC=[tuple(v.co) for v in _b.verts]; OF=[tuple(v.index for v in f.verts) for f in _b.faces]; _b.free()
TR=[]
for i,(s,sd,off,h) in enumerate(((.95,1,.98,1.0),(1.5,-1,1.0,1.15),(2.9,1,.92,1.2),(3.5,-1,.90,1.05),(5.2,1,.95,1.2),(5.6,-1,.88,1.15),(7.3,-1,1.0,1.1),(8.3,1,1.05,1.1))):
    p=path(s); d=tang(s); nn=np.array([-d[1],d[0]]); q=p+nn*sd*off; TR.append(Tree(q[0],q[1],h,20+i,float(tl_(s))+.5))
# ——— الجسيمات
P1,P2,P3=1500,1500,1300; Rn=rng.random((8,P1)); CB=np.array([0,0,ZH+.55]); T0=rng.uniform(-1.6,3.6,P1); an=2*math.pi*Rn[0]; ro=1.22+rng.normal(0,.05,P1)+(Rn[1]<.15)*Rn[2]*.4; SZ=.0036*(.55+1.5*Rn[3]**2.5); grp=(Rn[4]*4).astype(int)
def wave_t(k): return 18.7+1.55*k
def wave_r(t,k): return 1.05+1.35*max(t-wave_t(k),0)**.95
def swarm(t):
    a=an+.55*(t-4); hal=np.stack([CB[0]+ro*np.cos(a),CB[1]+ro*np.sin(a),CB[2]-.18+.42*np.sin(a+.6)+.05*np.sin(a*3+t)+(Rn[2]-.5)*.10],1); u=(t-T0)/3.6; e=sm(u,0,1)
    x=-4.6+(hal[:,0]+4.6)*e; ins=np.stack([x,-.7+(hal[:,1]+.7)*e+(Rn[5]-.5)*.7*(1-e),CB[2]+.5*np.sin(x*1.35+.6)*(1-e)+(hal[:,2]-CB[2])*e+(Rn[6]-.5)*.55*(1-e)],1); s=SZ*np.where((u>0),1,0)*np.minimum(1,np.maximum(u,0)/.06)
    s=s*(1-.55*sm(t,7,11)); s=s*np.where(Rn[7]<.35,1-sm(t,5.5+3*Rn[2],7+3*Rn[2]),1)   # بعضها يذوب نورا في المصحف
    for k in range(4):   # ثم تركب الأمواج وتنبسط معها
        g=grp==k; v=float(sm(t,wave_t(k)-.5,wave_t(k)+.7))
        if v>0: rr=wave_r(t,k)+(ro-1.22)*.8; z=.10+(.5*Rn[2]+.02)*math.exp(-max(t-wave_t(k),0)*.8); w=np.stack([rr*np.cos(a),rr*np.sin(a),z+.0*a],1); ins[g]=(ins*(1-v)+w*v)[g]; s=np.where(g,s*(1-sm(t,wave_t(k)+2.6,wave_t(k)+4.6)),s)
    return ins,s
Q=rng.random((7,P2)); TE=26.0+20.5*Q[0]**.95; SZ2=.0052*(.6+1.6*Q[1]**2.5)
def flow(t):
    a=t-TE; s_=np.where(a>0,front_v(a,TE),0); p=path(s_); d=tang(s_); n=np.stack([-d[:,1],d[:,0]],1); w=(.10+.26*Q[2])*np.minimum(1,a.clip(0)/1.5); ph=6.28*Q[3]+a*(.8+.8*Q[4]); z0=.18+.42*Q[5]; b=sm(a,0,1.9); z=(ZH+.25)*(1-b)+z0*b+.09*np.sin(ph*1.3); off=w*np.cos(ph); st_=np.stack([p[:,0]*b,-.1+(p[:,1]+.1)*b],1); q=st_+n*off[:,None]; s=SZ2*(a>0)*np.minimum(1,a.clip(0)/.35)*(s_<PL-.1)
    return np.concatenate([q,z[:,None]],1),s
E=rng.random((6,P3)); TS=42.4+4.6*E[0]; s0=np.minimum(1.5+9.5*E[1],PL-.5); b0=path(s0); b0=np.concatenate([b0+(E[2:4].T-.5)*[.7,.5],.10*np.ones((P3,1))],1); SZ3=.0055*(.6+1.6*E[4]**2.5)
def rise(t):
    """ترتفع من الطريق ثم تنساب إلى الحافة اليمنى، ليبدأ منها الجزء الثالث"""
    a=np.clip(t-TS,0,None); e=a**1.75; q=b0.copy(); q[:,0]+=.42*e+.12*a; q[:,2]+=(.35+.95*E[5])*(1-np.exp(-a*.9))+.10*np.sin(q[:,0]*2.2-t*1.2); q[:,1]-=.12*a; return q,SZ3*(a>0)*np.minimum(1,a/.5)
def front_v(a,te):
    """لا تسبق الذرة نور الطريق"""
    fr=np.interp(te+a,LTt,LT); sp=np.interp(te,[26,34,46],[.9,1.25,1.9])*a**1.05; return np.minimum(sp,fr+.25+1.6*sm(te+a,43,47)*Q[6])
DN=520; d0=np.stack([rng.uniform(-3.2,3.2,DN),rng.uniform(-3.2,3.6,DN),rng.uniform(.1,4.6,DN)],1); d0[260:,1]=rng.uniform(-12,-3,260); dv=rng.normal(0,.04,(DN,3)); dv[:,2]=rng.uniform(-.01,.03,DN); ds=.0032+.0055*rng.random(DN)**3; dp=rng.random(DN)*6.28
def dust(t): p=d0+dv*(t-20)*.6+.05*np.stack([np.sin(t*.7+dp),np.cos(t*.5+dp),np.sin(t*.4+dp*2)],1); p[:,2]=np.abs(p[:,2])+.03; p[:,0]+=.6*f1(t,0,3)-.6+f1(t,44,48)*.5*(1+np.sin(dp)); return p,ds*(.65+.35*np.sin(t*1.8+dp*3))
QN=P1+P2+P3+DN; O_=np.array(OC); F_=np.array(OF); NV=len(O_); pm=bpy.data.meshes.new('pts'); pm.from_pydata(np.zeros((QN*NV,3)).tolist(),[],(F_[None]+np.arange(QN)[:,None,None]*NV).reshape(-1,3).tolist()); spm=mat('spark',lin('#E0B768'),0,.4,lin('#E8BF72'),4.2); po=obj('pts',pm,spm); po.visible_shadow=False; po.visible_diffuse=False
def setpts(t):
    h=.02; G_=(swarm,flow,rise,dust); a=[g(t) for g in G_]; p=np.concatenate([x[0] for x in a]); v=np.concatenate([g(t+h)[0] for g in G_])-p; s=np.concatenate([x[1] for x in a]); s=s*sm(np.linalg.norm(p-np.array(camera(t)[0]),axis=1),1.9,3.4); n=np.linalg.norm(v,axis=1); dr=np.where(n[:,None]>1e-6,v/np.maximum(n,1e-9)[:,None],[1,0,0]); st_=np.clip(n*.3,0,.018); al=(O_[None]*dr[:,None]).sum(2); X_=p[:,None]+O_[None]*s[:,None,None]+dr[:,None]*(al*(st_*(s>0))[:,None])[:,:,None]; pm.vertices.foreach_set('co',X_.reshape(-1).astype(np.float32)); pm.update()
# ——— الكاميرا: لقطة واحدة متصلة
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); sc.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.dof.use_dof=True
#     ث     سمت   بعد   ارتفاع  هدف: س  ص    ع     عدسة فتحة
KY=[(-2,   .98, 7.4, 2.25,   0,  0,  1.42, 52, 1.8),(5,  .78, 5.7, 2.75,  0,  0,  1.38, 52, 1.8),(10, .50, 4.7, 3.05,  0,  0, 1.36, 52, 2.0),(15, .02, 4.9, 3.0, 0,-.05, 1.62, 50, 2.0),(18.5,-.20, 5.3, 3.9, 0,-.1, 1.25, 48, 2.4),
    (23, -.42, 5.7, 5.0, 0,-.35, .82, 46, 2.8),(27.5,-.06, 6.6, 3.7, 0,-.9,.86, 45, 2.8),(33.5,.03, 9.2, 2.75, -.05,-2.0, .95, 44, 2.8),(40, .03, 12.3, 2.75, .02,-3.2, .98, 43, 3.2),(45, .0, 14.4, 2.95, .50,-4.2, .92, 42, 3.4),(50, -.03, 15.2, 3.05, 1.45,-4.9, .88, 42, 3.4)]
from scipy.interpolate import PchipInterpolator,make_interp_spline
_K=np.array(KY); _tt=np.linspace(-2,50,1041); _r=PchipInterpolator(_K[:,0],_K[:,1:])(_tt); _w=np.exp(-.5*(np.arange(-40,41)*.05/.75)**2); _w/=_w.sum(); _r=np.stack([np.convolve(np.pad(c,40,mode='edge'),_w,'valid') for c in _r.T],1); camv=lambda t:[float(np.interp(t,_tt,_r[:,i])) for i in range(8)]
def camera(t):
    az,r,z,lx,ly,lz,le,fs=camv(t); p=Vector((r*math.sin(az)+.03*math.sin(t*.5),-r*math.cos(az),z)); L=Vector((lx,ly,lz)); return p,(L-p).to_track_quat('-Z','Y').to_euler(),le,fs
def focus(t,p): b=(Vector((0,-.25,ZH+.45))-p).length; return b*(1-.28*f1(t,28,38))
for f in range(-1,N+1):
    t=f/FPS; p,e,le,fs=camera(t); cam.location=p; cam.rotation_euler=e; cd.lens=le; cd.dof.focus_distance=focus(t,p); cd.dof.aperture_fstop=fs; cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cd.keyframe_insert('lens',frame=f); cd.dof.keyframe_insert('focus_distance',frame=f); cd.dof.keyframe_insert('aperture_fstop',frame=f)
key.location=(3.0,-4.0,5.0); key.rotation_euler=(Vector((0,0,1.3))-key.location).to_track_quat('-Z','Y').to_euler(); rimL.location=(-3.2,2.8,4.0); rimL.rotation_euler=(Vector((0,0,1.3))-rimL.location).to_track_quat('-Z','Y').to_euler()
fil.visible_glossy=False
swp=light('SPOT','swp',(-6,-7,4.5),(0,-9,0),0,lin('#F6D797'),.8,spot_size=1.1,spot_blend=1); swp.visible_camera=False
def setup(t):
    op=book(t); arr=f1(t,.2,6.5); pr=f1(t,10.2,14.5); und=f1(t,12.2,16.2); aft=f1(t,17.2,20); ac=f1(t,26,31)
    pgE.default_value=.03+.15*pr; sideE.default_value=.10*pr; inner.data.energy=5.5*pr; up.data.energy=2.6*pr
    key.data.energy=95+235*arr; rimL.data.energy=(140+240*arr)*(1+1.3*ac); rimL.location=(-3.2-4.2*ac,2.8,4+1.6*ac); rimL.rotation_euler=(Vector((0,0,1.3))-rimL.location).to_track_quat('-Z','Y').to_euler(); fil.data.energy=35+65*arr+25*und+70*f1(t,40,47); topL.data.energy=60+200*arr+140*und; back.data.energy=40+80*arr+230*und; wlE.inputs[1].default_value=.42+.38*arr+.38*und-.10*aft+.12*ac
    c=cam.matrix_world.translation if 0 else camera(t)[0]
    for (o,tm,s,top),ba in ((ST,(0,-.05,ZH+.10)),(BM,(0,0,ZH+.06))): o.location=ba; o.rotation_euler=(0,0,math.atan2(c.y,c.x)+math.pi/2); tm.default_value=t
    ST[2].default_value=1.05*f1(t,10.6,13.4)*(1-.62*aft); ST[3].default_value=max(.02,f1(t,10.6,14.5)); BM[2].default_value=.62*und*(1-.70*aft)+.22*f1(t,39,43); BM[3].default_value=max(.02,1.15*f1(t,12.2,15.6))
    ST[0].hide_render=t<10.6; BM[0].hide_render=t<12.2
    for k,(r,a) in enumerate(WV): r.default_value=wave_r(t,k); u=t-wave_t(k); a.default_value=max(0,f1(u,-.1,.5)*(1-f1(u,2.6,5.6)))*(1 if k<5 else 0)
    restR.default_value=max(.1,1.0+1.25*max(0,t-18.7)); restR.default_value=min(restR.default_value,9); rest.default_value=.30*f1(t,18.7,21)*(1-.55*f1(t,25,30))
    fr=front(t)
    for o,r_,p,g,tl0,s in STEP:
        k=f1(t,tl0-.35,tl0+.45); z=-.075+.105*k; o.location=(p[0],p[1],z); r_.location=(p[0],p[1],z-.006); o.hide_render=r_.hide_render=bool(k<=0); u=t-tl0; g.default_value=k*(.62+2.1*math.exp(-max(u,0)*1.1)) if u>-.4 else 0
        g.default_value+=k*(2.4*math.exp(-((s-PL*1.05*f1(t,42.6,48.4))/1.3)**2)*f1(t,42.8,43.8)+.35*f1(t,43,47))
    for i,o in enumerate(glow): s=max(0,fr-(0,.9,2.4)[i]); p=path(s); o.location=(p[0],p[1],.38); o.data.energy=(16,9,6)[i]*f1(t,26,27.5)
    for cs,tl0 in GT:
        g=f1(t,tl0-.2,tl0+3.0)
        for o in cs: o.data.bevel_factor_end=max(g,.0001); o.hide_render=bool(g<=0)
    for x in TR: x.grow(t)
    budE.default_value=.5+2.0*f1(t,39.5,42.5)
    u=f1(t,43.6,48.6); SW[0].location=(-3.6+8.6*u,-6.2-2.6*u,-.3); SW[0].rotation_euler=(0,.30,0); SW[1].default_value=t; SW[2].default_value=.8*math.sin(math.pi*min(1,max(0,(t-43.6)/5.4))); SW[3].default_value=1; SW[0].hide_render=t<43.6
    swp.location=(-5+7*u,-8.5,4.2); swp.rotation_euler=(Vector((-3+9*u,-8.8,0))-swp.location).to_track_quat('-Z','Y').to_euler(); swp.data.energy=1500*math.sin(math.pi*min(1,max(0,(t-43)/6.4)))
    setpts(t)
if __name__=='__main__':
    import time; os.makedirs(OUT,exist_ok=True)
    for f in FR:
        fn=f'{HERE}/{OUT}/{f:04d}.png'; lk=fn+'.lk'
        if os.path.exists(fn) and not os.environ.get('OVER'): continue
        try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        t0=time.time(); sc.frame_set(f); setup(f/FPS); cy.seed=f; sc.render.filepath=fn; bpy.ops.render.render(write_still=True); os.path.exists(lk) and os.remove(lk); print('FR',f,round(time.time()-t0,1),flush=True)
