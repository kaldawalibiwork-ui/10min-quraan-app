"""python day.py عرض عينات إطار [من:إلى:خطوة]: هاتف على طاولة يمر عليه ضوء يوم كامل. الشاشة من scr/%04d.jpg"""
import os,json,time; HD=os.path.dirname(os.path.abspath(__file__)); P1=open(os.environ.get('PART1',HD+'/../daily-time/film.py'),encoding='utf-8').read().split('\n'); exec('\n'.join(P1[1:next(i for i,l in enumerate(P1) if l.startswith('# انكشاف'))]))
from scipy.interpolate import PchipInterpolator,CubicSpline
SCR=os.environ.get('SCR','scr'); T1=json.load(open(HD+'/day.json'))
DUR=T1['dur']; sc.frame_end=round(DUR*24)
def light(kind,n,loc,to,e,col,size=1,**k):
    d=bpy.data.lights.new(n,kind); d.energy=e; d.color=col[:3]
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    for a,b in k.items(): setattr(d,a,b)
    o=bpy.data.objects.new(n,d); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def lathe(n,pr,m,parent=None,seg=72):
    v=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z) for i in range(seg) for r,z in pr]; k=len(pr); f=[(i*k+j,((i+1)%seg)*k+j,((i+1)%seg)*k+j+1,i*k+j+1) for i in range(seg) for j in range(k-1)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; me.validate(); return obj(n,me,m,parent)
def tube(n,pts,r,m,parent=None):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for q,(p,rr) in zip(s.points,zip(pts,np.broadcast_to(r,len(pts)))): q.co=(*p,1); q.radius=rr
    o=bpy.data.objects.new(n,cu); C.objects.link(o); cu.materials.append(m)
    if parent: o.parent=parent
    return o
def noise(m,a,b,scale,stretch=(1,1,1),detail=8,bump=0,rough=None):
    nt=m.node_tree; N=nt.nodes; L=nt.links; bs=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L.new(tc.outputs['Object'],mp.inputs[0]); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; t.inputs['Distortion'].default_value=.6; L.new(mp.outputs[0],t.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.70; r.color_ramp.elements[0].color=lin(a); r.color_ramp.elements[1].color=lin(b); L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],bs.inputs['Base Color'])
    if bump: q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.02; L.new(t.outputs[0],q.inputs['Height']); L.new(q.outputs[0],bs.inputs['Normal'])
# ——— المكان: طاولة جوز، وجدار جص عاجي
wood=mat('wood',(0,0,0,1),0,.42,coat=.15); noise(wood,'#4a2d1c','#8a5a38',2.2,(.55,6,6),10,.12)
tb=slab('table',7,2.9,.16,.06,.02,wood); tb.rotation_euler=(math.pi/2,0,0); tb.location=(0,-.05,-.08)
wall=mat('wall',(0,0,0,1),0,.9); noise(wall,'#d9ccb2','#eee4cf',1.6,(1,1,1),9,.18); wp=plane('wall',16,11,wall); wp.location=(0,1.75,2.5)
fl=mat('floor',lin('#6b5a48'),0,.8); fp=plane('floor',20,20,fl); fp.rotation_euler=(-math.pi/2,0,0); fp.location=(0,0,-3)
# ——— الهاتف على حامل خشبي
ph=empty('ph'); LEAN=math.radians(-11); ph.rotation_euler=(LEAN,0,0); W,H=.74,.74*844/390; ph.location=(0,0,.10+H/2*math.cos(LEAN))
body=mat('body',lin('#23302a'),.85,.3); blk=mat('blk',(.003,.003,.003,1),0,.12); slab('body',W+.052,H+.052,.085,.135,.012,body,ph,12); fr=slab('bez',W+.034,H+.034,.012,.126,.003,blk,ph,12); fr.location=(0,-.042,0)
sm_=mat('scr',(0,0,0,1),0,.09); nt=sm_.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(-math.pi/2,0,0); mp.vector_type='POINT'; sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cx=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(tc.outputs['Object'],sx.inputs[0])
for a,s in (('X',W),('Z',H)):
    d=nt.nodes.new('ShaderNodeMath'); d.operation='MULTIPLY_ADD'; d.inputs[1].default_value=1/s; d.inputs[2].default_value=.5; nt.links.new(sx.outputs[a],d.inputs[0]); nt.links.new(d.outputs[0],cx.inputs['X' if a=='X' else 'Y'])
ti=nt.nodes.new('ShaderNodeTexImage'); ti.extension='EXTEND'; ti.interpolation='Cubic'; nt.links.new(cx.outputs[0],ti.inputs[0]); b_=nt.nodes['Principled BSDF']; nt.links.new(ti.outputs[0],b_.inputs['Emission Color']); b_.inputs['Specular IOR Level'].default_value=.32
sr=slab('screen',W,H,.004,.108,0,sm_,ph,14); sr.location=(0,-.0505,0); cam_h=lathe('hole',[(0,0),(.0165,0),(.0165,.002)],blk,ph,24); cam_h.rotation_euler=(math.pi/2,0,0); cam_h.location=(0,-.053,H/2-.047)
for s in (-1,1): k=slab('key',.012,.16 if s<0 else .10,.03,.005,.003,body,ph); k.location=(s*(W/2+.030),0,.34)
sd=slab('stand',.62,.20,.42,.03,.012,wood); sd.location=(0,.03,.10); lp=slab('lip',.62,.09,.03,.014,.004,wood); lp.location=(0,-.175,.225); bk=slab('back',.36,.95,.05,.05,.01,wood); bk.rotation_euler=(LEAN,0,0); bk.location=(0,.145,.60)
ph.location=(0,-.01,.205+(H/2+.026)*math.cos(LEAN))
# ——— غصن زيتون في إناء خزف
cer=mat('cer',(0,0,0,1),0,.5); noise(cer,'#2f5a48','#4b7a62',5,(1,1,2),6,.1); vz=empty('vz'); vz.location=(-.74,.52,0); lathe('vase',[(0,0),(.17,0),(.24,.10),(.27,.26),(.22,.44),(.12,.56),(.095,.66),(.125,.72),(.10,.72),(.075,.66),(.1,.5),(0,.4)],cer,vz)
brk=mat('brk',lin('#6e5a43'),0,.8); LV=[mat(f'lf{i}',lin(c),0,.5) for i,c in enumerate(('#5f7a4a','#7d9560','#93a878','#4d6a41'))]
def leaf():
    v=[];f=[];n=8
    for i in range(n+1):
        u=i/n; w=.030*math.sin(math.pi*u)**.75*(1-.25*u); z=-.10*u*u*.35
        v+=[(u*.26,-w,z+.006),(u*.26,0,z),(u*.26,w,z+.006)]
    for i in range(n): f+=[(3*i,3*i+3,3*i+4,3*i+1),(3*i+1,3*i+4,3*i+5,3*i+2)]
    me=bpy.data.meshes.new('leaf'); me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; return me
LM=[]
for m in LV: me=leaf(); me.materials.append(m); LM.append(me)
BR=[]; 
for i,(ax,ay,ln) in enumerate(((-.34,.05,1.45),(.20,-.12,1.7),(-.02,.22,1.95),(.42,.10,1.25),(-.55,-.12,1.05))):
    e=empty('br',vz); e.location=(0,0,.62); BR.append(e); u=np.linspace(0,1,14); pts=np.stack([ax*u**1.5*ln*.9+.02*np.sin(u*9+i),ay*u**1.5*ln,ln*u*(1-.18*u)],1); tube('b',[tuple(p) for p in pts],.011*(1-.7*u)+.002,brk,e)
    for k in range(int(ln*17)):
        w=.16+.84*k/(ln*17); p=[np.interp(w,u,pts[:,j]) for j in range(3)]; o=bpy.data.objects.new('l',LM[int(rng.integers(4))]); C.objects.link(o); o.parent=e; o.location=p; a=(k%2)*math.pi+rng.normal(0,.55)+i; o.rotation_euler=Euler((rng.normal(0,.4),-.75-rng.random()*.5,a)); o.scale=(s_:=.62+.45*rng.random(),)*3
# ——— فنجان قهوة سعودية ومصباح نحاسي
por=mat('por',lin('#f3ecdc'),0,.25,coat=.4); brs=mat('brs',lin('#C9A45C'),1,.28); cp=empty('cup'); cp.location=(.60,-.46,0); lathe('fin',[(0,.012),(.055,.012),(.062,0),(.075,.0),(.09,.03),(.125,.10),(.145,.19),(.150,.215),(.143,.215),(.135,.185),(.11,.10),(0,.05)],por,cp); lathe('band',[(.1465,.176),(.1485,.176),(.1512,.196),(.1492,.196)],brs,cp); cof=lathe('cof',[(0,.165),(.13,.165)],mat('cof',lin('#b98a3c'),0,.08),cp); lathe('sau',[(0,.004),(.17,.004),(.235,.03),(.24,.036),(.17,.012),(0,.010)],por,cp)
lm=empty('lm'); lm.location=(.80,.62,0); lathe('lb',[(0,0),(.24,0),(.25,.02),(.24,.04),(.04,.055),(.022,.09),(.022,1.25),(.05,1.28),(.10,1.30),(0,1.31)],brs,lm); gm=mat('globe',lin('#f6ecd6'),0,.4,lin('#ffcf8a'),0); gl=lathe('globe',[(.23*math.sin(a),1.52-.23*math.cos(a)) for a in np.linspace(.05,math.pi,26)],gm,lm); LP=light('POINT','lp',(.80,.62,1.52),(0,0,0),0,lin('#ffc27a'),.22); gl.visible_shadow=False
# ——— النافذة: ضوء الشمس يمر من بين عوارضها. لا تظهر للكاميرا
wm=mat('win',lin('#4a3a2c'),0,.8); w0=empty('win'); w0.location=(-4.4,-1.9,2.6); w0.rotation_euler=(0,0,math.radians(-52))
for (x,z,ww,hh) in [(0,0,.10,3.2),(0,.45,2.6,.09),(0,-.75,2.6,.09),(-4.3,0,6,12),(4.3,0,6,12),(0,4.6,2.7,6),(0,-4.6,2.7,6)]:
    q=slab('w',ww,hh,.06,.001,0,wm,w0,1); q.location=(x,0,z); q.visible_camera=False; q.visible_glossy=False; q.visible_diffuse=False
SUN=light('SUN','sun',(0,0,5),(0,0,0),0,lin('#fff1d8'),.02); SKY=light('AREA','sky',(-3.6,-2.6,3.2),(0,.3,.8),0,lin('#cfe2ee'),2.6); FIL=light('AREA','fil',(2.6,-3.8,2.6),(0,0,.8),0,lin('#ffeacb'),3); FIL.visible_glossy=False; SKY.visible_glossy=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; BG=w.node_tree.nodes['Background']
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.dof.use_dof=True; cam.dof.aperture_fstop=.42
cv=lambda K:(lambda a:PchipInterpolator(a[:,0],a[:,1:]))(np.array(K,float))
CAM=cv(T1['cam']); LT=cv(T1['light']); hexk=lambda K,t:np.array([np.interp(t,[k[0] for k in K],[lin(k[1])[c] for k in K]) for c in range(3)])
def setup(t,f):
    c=CAM(t); co.location=c[:3]; tg=Vector(c[3:6]); d=tg-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.lens=c[6]; cam.dof.focus_distance=c[7] if c[7]>0 else d.length
    az,el,sun,sky,fil,amb,lamp=LT(t); a,e=math.radians(az),math.radians(el); v=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),-math.sin(e))); SUN.rotation_euler=v.to_track_quat('-Z','Y').to_euler(); SUN.data.energy=max(0,sun); SUN.data.color=hexk(T1['sunc'],t); SKY.data.energy=sky; SKY.data.color=hexk(T1['skyc'],t); FIL.data.energy=fil; BG.inputs[1].default_value=amb; BG.inputs[0].default_value=(*hexk(T1['skyc'],t),1); LP.data.energy=34*lamp; gm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.6*lamp
    for i,e_ in enumerate(BR): e_.rotation_euler=(.018*math.sin(t*.9+i),.022*math.sin(t*.7+i*1.7),0)
    fn=f'{os.path.abspath(SCR)}/{f:04d}.jpg'; old=ti.image; ti.image=bpy.data.images.load(fn); 
    if old: bpy.data.images.remove(old)
    b_.inputs['Emission Strength'].default_value=float(np.interp(t,*zip(*T1['scr'])))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in FR:
        t0=time.time(); setup(f/24,f); cy.seed=f; sc.render.filepath=os.path.abspath(f'{OUT}/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t0,1),flush=True)
