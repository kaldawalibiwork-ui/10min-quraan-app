"""e/bin/python film.py عرض عينات إطار [إطار…]  أو  عرض عينات من:إلى:خطوة"""
import bpy, bmesh, math, sys, os, numpy as np
from mathutils import Vector, Matrix, Euler
from PIL import Image
RW,SPP=int(sys.argv[1]),int(sys.argv[2]); OUT=os.environ.get('OUT','f')
FR=[f for a in sys.argv[3:] for f in (range(*map(int,a.split(':'))) if ':' in a else [int(a)])]
FPS,N=24,360; HERE=os.getcwd(); rng=np.random.default_rng(7)
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (1,3,5))+(1,)
EM,GO,IV=lin('#12382F'),lin('#C9A45C'),lin('#F4EBD8')
sm=lambda x,a,b:(lambda u:u*u*u*(u*(u*6-15)+10))(np.clip((x-a)/(b-a),0,1))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=sc.collection
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.max_bounces=6; cy.glossy_bounces=3; cy.diffuse_bounces=2; cy.transmission_bounces=2; cy.transparent_max_bounces=48; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=3
sc.render.resolution_x=RW; sc.render.resolution_y=RW*16//9; sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=N-1; sc.render.use_persistent_data=True
sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.4
def mat(name,col,met=0,rough=.5,emis=None,es=0,alpha=1,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=col; I['Metallic'].default_value=met; I['Roughness'].default_value=rough; I['Alpha'].default_value=alpha; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.08
    if emis: I['Emission Color'].default_value=emis; I['Emission Strength'].default_value=es
    return m
def obj(n,me,m=None,parent=None):
    o=bpy.data.objects.new(n,me); C.objects.link(o)
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def slab(n,w,h,d,r,bev,m,parent=None,seg=10):
    """لوح مستدير الأركان في مستوى XZ، وسمكه على Y"""
    bm=bmesh.new(); vs=[]
    for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(seg+1): a=math.radians(a0+90*k/seg); vs.append(bm.verts.new((cx+r*math.cos(a),-d/2,cz+r*math.sin(a))))
    f=bm.faces.new(vs); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in e['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,d,0)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    o=obj(n,me,m,parent)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.7
    return o
def plane(n,w,h,m,parent=None,y=0):
    me=bpy.data.meshes.new(n); me.from_pydata([(-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new(); 
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    return obj(n,me,m,parent)
def torus(n,R,r,m,parent=None,seg=160):
    me=bpy.data.meshes.new(n); v=[];f=[];q=10
    for i in range(seg):
        a=2*math.pi*i/seg
        for j in range(q): b=2*math.pi*j/q; rr=R+r*math.cos(b); v.append((rr*math.cos(a),r*math.sin(b),rr*math.sin(a))); f.append((i*q+j,((i+1)%seg)*q+j,((i+1)%seg)*q+(j+1)%q,i*q+(j+1)%q))
    me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; return obj(n,me,m,parent)
empty=lambda n,p=None:(lambda o:(C.objects.link(o),setattr(o,'parent',p),o)[2])(bpy.data.objects.new(n,None))
def tex(m,path,sock='Base Color',cs='sRGB'):
    nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{HERE}/tex/{path}',check_existing=True); t.image.colorspace_settings.name=cs; return t
# انكشاف المادة من أسفل إلى أعلى بحافة ذهبية: reveal من ٠ إلى ١
def dissolve(m,z0,z1,edge=1.5):
    nt=m.node_tree; L=nt.links; nn=nt.nodes; out=next(x for x in nn if x.type=='OUTPUT_MATERIAL'); src=out.inputs['Surface'].links[0].from_socket
    g=nn.new('ShaderNodeNewGeometry'); s=nn.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); no=nn.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=24; L.new(g.outputs['Position'],no.inputs['Vector'])
    mr=nn.new('ShaderNodeMapRange'); L.new(s.outputs['Z'],mr.inputs['Value']); mr.inputs['From Min'].default_value=z0; mr.inputs['From Max'].default_value=z1; mr.clamp=False
    M=lambda op,a,b:(lambda q:(setattr(q,'operation',op),[L.new(x,q.inputs[i]) if hasattr(x,'node') else setattr(q.inputs[i],'default_value',x) for i,x in enumerate((a,b))],q.outputs[0])[2])(nn.new('ShaderNodeMath'))
    v=nn.new('ShaderNodeValue'); v.outputs[0].default_value=1
    h=M('ADD',mr.outputs[0],M('MULTIPLY',M('SUBTRACT',no.outputs[0],.5),.5)); d=M('SUBTRACT',M('MULTIPLY',v.outputs[0],1.7),M('ADD',h,.35))   # موجب = ظاهر
    vis=M('GREATER_THAN',d,0); rim=M('MULTIPLY',M('LESS_THAN',d,.035),M('LESS_THAN',v.outputs[0],.999))
    em=nn.new('ShaderNodeEmission'); em.inputs[0].default_value=lin('#E3BE74'); em.inputs[1].default_value=edge; a=nn.new('ShaderNodeMixShader'); L.new(rim,a.inputs[0]); L.new(src,a.inputs[1]); L.new(em.outputs[0],a.inputs[2])
    tr=nn.new('ShaderNodeBsdfTransparent'); b=nn.new('ShaderNodeMixShader'); L.new(vis,b.inputs[0]); L.new(tr.outputs[0],b.inputs[1]); L.new(a.outputs[0],b.inputs[2]); L.new(b.outputs[0],out.inputs['Surface']); return v.outputs[0]
CZ=1.95
# ——— المكان
fl=mat('floor',lin('#103A30'),0,.13,coat=.35); nt=fl.node_tree; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.1; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.07; mr.inputs['To Max'].default_value=.24; nt.links.new(no.outputs[0],mr.inputs['Value']); nt.links.new(mr.outputs[0],nt.nodes['Principled BSDF'].inputs['Roughness'])
me=bpy.data.meshes.new('fl'); me.from_pydata([(-30,-20,0),(30,-20,0),(30,16,0),(-30,16,0)],[],[(0,1,2,3)]); obj('fl',me,fl)
wl=mat('wall',EM,0,.75); nt=wl.node_tree; g=nt.nodes.new('ShaderNodeNewGeometry'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='DISTANCE'; vm.inputs[1].default_value=(0,8.5,3.0); nt.links.new(g.outputs['Position'],vm.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHERSTEP'; nt.links.new(vm.outputs['Value'],mr.inputs['Value']); mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=6.5; mr.inputs['To Min'].default_value=1.05; mr.inputs['To Max'].default_value=.26; nt.nodes['Principled BSDF'].inputs['Emission Color'].default_value=EM; wlE=nt.nodes.new('ShaderNodeMath'); wlE.operation='MULTIPLY'; nt.links.new(mr.outputs[0],wlE.inputs[0]); nt.links.new(wlE.outputs[0],nt.nodes['Principled BSDF'].inputs['Emission Strength']); me=bpy.data.meshes.new('wl'); k=48; me.from_pydata([(9*math.sin(a),-1+9.5*math.cos(a),z) for z in (-.1,14) for a in np.linspace(-2,2,k)],[],[(i,i+1,k+i+1,k+i) for i in range(k-1)]); [setattr(p,'use_smooth',True) for p in me.polygons]; obj('wl',me,wl)
arch=mat('arch',GO,1,.3)
for i,(x,h) in enumerate(((3.4,3.9),(4.6,4.7),(5.7,5.6))):   # أقواس بعيدة خافتة تعطي العمق
    for s in (-1,1):
        cu=bpy.data.curves.new('a','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.016; sp=cu.splines.new('POLY'); w=.62; pt=[(-w,0),(-w,h-1.05)]+[(-w+w*2*.5*(1-math.cos(u))*1.0,h-1.05+1.05*math.sin(u)**.8) for u in np.linspace(.12,math.pi/2,14)]; pt=pt+[(-p,q) for p,q in pt[::-1][1:]]; sp.points.add(len(pt)-1)
        for q,(a,b) in zip(sp.points,pt): q.co=(a,0,b,1)
        o=bpy.data.objects.new('arch',cu); C.objects.link(o); cu.materials.append(arch); o.location=(s*x*.72,4.2-i*.0+abs(x)*.45,0); o.rotation_euler=(0,0,-s*.5)
def light(kind,n,loc,to,e,col,size=1,**k):
    d=bpy.data.lights.new(n,kind); d.energy=e; d.color=col[:3]
    if kind=='AREA': d.size=size
    else: d.shadow_soft_size=size
    for a,b in k.items(): setattr(d,a,b)
    o=bpy.data.objects.new(n,d); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
Wm=lin('#FFE3B0'); key=light('AREA','key',(-3.2,-4.2,5.2),(0,0,1.9),330,Wm,2.2); rimL=light('AREA','rim',(3.4,2.6,4.2),(0,0,1.8),360,lin('#F2C777'),1.4); fil=light('AREA','fill',(3.6,-4.5,1.6),(0,0,1.6),110,lin('#A9D8C8'),3)
back=light('SPOT','back',(0,1.2,.25),(0,8.4,3.4),150,lin('#E9DDBC'),.6,spot_size=2.2,spot_blend=1); topL=light('SPOT','top',(0,-.4,8),(0,0,0),260,Wm,.5,spot_size=.75,spot_blend=1)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=EM; w.node_tree.nodes['Background'].inputs[1].default_value=.5
gold=mat('gold',GO,1,.24); goldp=mat('goldp',lin('#D8B36A'),1,.2)
# ——— الحلقة
ring=empty('ring'); ring.location=(0,.75,CZ); torus('r1',1.36,.013,gold,ring); torus('r2',1.25,.005,gold,ring)
for i in range(60):
    a=2*math.pi*i/60; big=i%5==0; o=slab(f't{i}',.022 if big else .008,.12 if big else .05,.02,.003,0,gold,ring,2); o.location=(1.305*math.cos(a),0,1.305*math.sin(a)); o.rotation_euler=(0,math.pi/2-a,0)
hd=slab('hand',.018,1.12,.018,.006,0,gold,ring,3); hd.location=(0,.02,.56); torus('hub',.05,.014,gold,ring,40)
# ——— الجوال
PW,PH=1.06,2.2; ph=empty('phone'); pb=mat('pbody',lin('#0B231D'),.7,.28,coat=.5); pf=mat('pframe',GO,1,.22); ps=mat('pscr',(0,0,0,1),0,.08,coat=.6)
A=slab('pb',PW,PH,.10,.17,.022,pf,ph); B=slab('pg',PW-.035,PH-.035,.108,.155,.008,pb,ph); scr=slab('ps',PW-.1,PH-.1,.004,.125,0,ps,ph); scr.location.y=-.056
nt=ps.node_tree; t=tex(ps,'screen.png'); g=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.pi/2,0,0); s2=nt.nodes.new('ShaderNodeSeparateXYZ'); cb=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(g.outputs['Object'],s2.inputs[0])
def mth(nt,op,a,b): q=nt.nodes.new('ShaderNodeMath'); q.operation=op; nt.links.new(a,q.inputs[0]); q.inputs[1].default_value=b; return q
u=mth(nt,'ADD',mth(nt,'DIVIDE',s2.outputs['X'],PW-.1).outputs[0],.5); vv=mth(nt,'DIVIDE',s2.outputs['Z'],(PW-.1)*3000/720); scroll=mth(nt,'ADD',vv.outputs[0],0); nt.links.new(u.outputs[0],cb.inputs[0]); nt.links.new(scroll.outputs[0],cb.inputs[1]); nt.links.new(cb.outputs[0],t.inputs['Vector']); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0; scrE=b.inputs['Emission Strength']
nt=scr.data.materials[0].node_tree; isl=slab('isl',.26,.07,.004,.034,0,mat('isl',(0.002,.006,.005,1),0,.2),ph); isl.location=(0,-.0605,PH/2-.15)
DP=[dissolve(m,CZ-1.2,CZ+1.2) for m in (pb,pf,ps,isl.data.materials[0])]
# ——— بلاطات التطبيقات
tg=[mat('tgE',lin('#2C7A66'),0,.12,lin('#1F5D4E'),.55,.42,.6),mat('tgG',lin('#C9A45C'),.2,.16,lin('#C9A45C'),.35,.5,.6),mat('tgI',lin('#F4EBD8'),0,.2,lin('#F4EBD8'),.28,.42,.6)]; gI=mat('glI',IV,0,.4,IV,1.3); gG=mat('glG',lin('#0C2A23'),0,.4)
def glyph(k,m,p):
    q=[]
    S=lambda w,h,x,z,r=.02,rot=0:(lambda o:(setattr(o,'location',(x,-.032,z)),setattr(o,'rotation_euler',(0,rot,0)),q.append(o)))(slab('g',w,h,.012,min(r,w/2.01,h/2.01),0,m,p,4))
    if k==0:
        me=bpy.data.meshes.new('tri'); me.from_pydata([(-.07,-.034,-.1),(-.07,-.034,.1),(.11,-.034,0)],[],[(0,1,2)]); q.append(obj('tri',me,m,p))
    if k==1: [S(.04,h,x,h/2-.1) for x,h in ((-.09,.1),(-.03,.2),(.03,.14),(.09,.23))]
    if k==2: S(.24,.16,0,.02,.04); S(.06,.06,-.05,-.075,.005,.8)
    if k==3: S(.09,.09,0,.06,.045); S(.2,.1,0,-.06,.05)
    if k==4: [S(.085,.085,x,z,.02) for x in (-.055,.055) for z in (-.055,.055)]
    if k==5: o=torus('g',.075,.014,m,p,32); o.location=(-.015,-.032,.015); S(.03,.1,.075,-.075,.012,-.785)
    if k==6: [S(.24 if i<2 else .15,.03,0 if i<2 else -.045,.07-i*.07,.014) for i in range(3)]
    return q
T=[]; NT=30
for i in range(NT):
    c=(0,0,0,1,0,2)[i%6]; e=empty(f'T{i}'); s=slab('tile',.44,.44,.045,.11,.012,tg[c],e,6); r=slab('tr',.456,.456,.012,.115,.003,gold,e,6); r.location.y=.03; gl=glyph(i%7,gI if c==0 else gG,e)
    lane=i%5; T.append(dict(e=e,parts=[s,r]+gl,rad=(1.0,1.18,1.42,1.62,1.3)[lane],sp=(1,-.8,1.15,-.95,.9)[lane],ph=2*math.pi*(i/NT)*1.0+lane*.9,z=(-1.35,-.7,.0,.72,1.4)[lane]+rng.uniform(-.2,.2),tilt=rng.uniform(-.25,.25),sc=rng.uniform(.68,1.0),die=5.0+1.25*rng.random()))
spin=lambda t:1.55*t if t<4.4 else 1.55*4.4+(lambda u:1.55*(u-u*u/3.4) if u<1.7 else 1.55*.85)(t-4.4)   # سرعة ثم تباطؤ
def tile(q,t):
    a=q['ph']+q['sp']*spin(t); x,y=q['rad']*math.sin(a),-q['rad']*.95*math.cos(a)*.9+.1; z=CZ+q['z']+.06*math.sin(t*2.2+q['ph']*3); s=q['sc']*float(sm(t,-.6,.5))
    return Vector((x*1.02,y,z)),Euler((q['tilt']*.6,.12*math.sin(t*1.7+q['ph']),math.sin(a)*.55)),max(s,1e-3)
# ——— المصحف على حامله
BW,BH,BD=1.12,1.56,.2; TL=math.radians(17); bk=empty('book'); bk.location=(0,-.05,CZ-.02); bk.rotation_euler=(-TL,0,0)
cv=mat('cover',lin('#0F3A30'),0,.38,coat=.25); nt=cv.node_tree; L=nt.links; t=tex(cv,'cover.png',cs='Non-Color'); g=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cb=nt.nodes.new('ShaderNodeCombineXYZ'); L.new(g.outputs['Object'],sx.inputs[0]); a1=mth(nt,'ADD',mth(nt,'DIVIDE',sx.outputs['X'],BW).outputs[0],.5); a2=mth(nt,'ADD',mth(nt,'DIVIDE',sx.outputs['Z'],BH).outputs[0],.5); L.new(a1.outputs[0],cb.inputs[0]); L.new(a2.outputs[0],cb.inputs[1]); L.new(cb.outputs[0],t.inputs['Vector'])
b=nt.nodes['Principled BSDF']; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; ci=[s for s in mx.inputs if s.type=='RGBA']; ci[0].default_value=lin('#134438'); ci[1].default_value=lin('#DDB667'); L.new(t.outputs['Color'],mx.inputs[0]); L.new([s for s in mx.outputs if s.type=='RGBA'][0],b.inputs['Base Color']); L.new(t.outputs['Color'],b.inputs['Metallic'])
bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=.45; bm.inputs['Distance'].default_value=.02; n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=90; ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(n2.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.12; L.new(t.outputs['Color'],ad.inputs[2]); L.new(ad.outputs[0],bm.inputs['Height']); L.new(bm.outputs[0],b.inputs['Normal'])
plain=mat('plain',lin('#134438'),0,.4,coat=.2); pg=mat('pages',lin('#EADBB8'),0,.6); nt=pg.node_tree; g=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction='Y'; wv.inputs['Scale'].default_value=26; wv.inputs['Distortion'].default_value=.6; nt.links.new(g.outputs['Object'],wv.inputs['Vector']); rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=lin('#C9A45C'); rp.color_ramp.elements[1].color=lin('#F4EBD8'); nt.links.new(wv.outputs['Color'],rp.inputs[0]); nt.links.new(rp.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
fp=mat('fpage',IV,0,.6); nt=fp.node_tree; t=tex(fp,'page.png'); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'],b.inputs['Base Color']); nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); pgE=b.inputs['Emission Strength']; pgE.default_value=0
lin_=mat('lining',lin('#C9A45C'),.3,.45)
slab('backc',BW,BH,.028,.03,.006,plain,bk).location=(0,BD/2,0); slab('spine',.028,BH,BD+.02,.008,.004,plain,bk).location=(BW/2+.006,0,0)
slab('blk',BW-.07,BH-.08,BD-.03,.012,.003,pg,bk).location=(.012,.002,0); plane('fp',BW-.08,BH-.09,fp,bk,-(BD/2-.0128)).location.x=.01
hin=empty('hinge',bk); hin.location=(BW/2,-BD/2,0); fc=slab('front',BW,BH,.028,.03,.006,cv,hin); fc.location=(-BW/2,0,0); li=slab('lin',BW-.06,BH-.06,.004,.02,0,lin_,hin); li.location=(-BW/2,.0165,0)
leaf=[]
for i in range(3):
    h=empty(f'lf{i}',bk); h.location=(BW/2-.03,-(BD/2-.018)-.001*i,0); p=plane('leaf',BW-.09,BH-.1,fp,h); p.location.x=-(BW-.09)/2; leaf.append(h)
st=empty('stand'); wd=mat('stand',lin('#C9A45C'),1,.3); wd2=mat('stand2',lin('#0F342B'),.2,.3,coat=.6)
sb=slab('board',BW*.74,BH*.72,.05,.07,.012,wd2,st); sb.location=(0,.13,CZ-.1); sb.rotation_euler=(-TL,0,0); ld=slab('ledge',BW*1.12,.07,.34,.03,.012,wd,st); ld.location=(0,-.335,CZ-.02-BH/2*math.cos(TL)-.055); ld.rotation_euler=(-TL,0,0)
lp=slab('lip',BW*1.12,.13,.03,.03,.008,wd,st); lp.location=(0,-.5,CZ-BH/2*math.cos(TL)-.055); lp.rotation_euler=(-TL,0,0)
def cyl(n,r,h,z,m,y=.0,r2=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=64,radius1=r,radius2=r2 or r,depth=h); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',len(p.vertices)==4) for p in me.polygons]; o=obj(n,me,m,st); o.location=(0,y,z); q=o.modifiers.new('b','BEVEL'); q.width=.012; q.segments=3; q.limit_method='ANGLE'; return o
cyl('post',.05,1.1,.55,wd,-.05); cyl('b1',.52,.05,.025,wd,-.05,.5); cyl('b2',.4,.05,.07,wd2,-.05,.37); cyl('kn',.09,.06,.92,wd,-.05); cyl('nk',.075,.05,.13,wd,-.05)
DB=[dissolve(m,.0,CZ+.85) for m in (cv,plain,pg,fp,lin_,wd,wd2)]
inner=light('AREA','inner',(0,0,0),(0,-1,0),0,lin('#FFE9C2'),.9); inner.parent=bk; inner.location=(-.05,-BD/2-.03,0); inner.rotation_euler=(math.pi/2,0,0); inner.data.shape='RECTANGLE'; inner.data.size=.8; inner.data.size_y=1.3; inner.visible_camera=False
halo=light('POINT','halo',(0,.55,CZ+.1),(0,0,0),0,lin('#F6D797'),.5); halo.visible_camera=False
# ——— الجسيمات
P=5200; dep=None
def sample(objs,n):
    """نقاط على أسطح أجسام في مواضعها"""
    bpy.context.view_layer.update(); V=[];A_=[]
    for o in objs:
        me=o.data; me.calc_loop_triangles(); v=np.array([o.matrix_world@x.co for x in me.vertices]); tr=np.array([q.vertices[:] for q in me.loop_triangles]); a,b,c=v[tr[:,0]],v[tr[:,1]],v[tr[:,2]]; V.append(np.stack([a,b,c],1)); A_.append(np.linalg.norm(np.cross(b-a,c-a),axis=1))
    V=np.concatenate(V); A_=np.concatenate(A_); k=rng.choice(len(V),n,p=A_/A_.sum()); u,w=rng.random((2,n,1)); f=u+w>1; u=np.where(f,1-u,u); w=np.where(f,1-w,w); return V[k,0]+(V[k,1]-V[k,0])*u+(V[k,2]-V[k,0])*w
p1=1500; phone_pts=sample([A],p1)+np.array([0,0,CZ]); T0=np.zeros(P); S0=np.zeros((P,3)); S0[:p1]=phone_pts; T0[:p1]=5.15+(phone_pts[:,2]-CZ+1.1)/2.2*1.0+rng.uniform(0,.35,p1)
for i in range(p1,P):
    q=T[i%NT]; T0[i]=q['die']+rng.uniform(-.1,.5); l,e,s=tile(q,min(T0[i],q['die']+.35)); S0[i]=l+Matrix.Rotation(e.z,3,'Z')@Vector((rng.uniform(-.22,.22)*s,rng.uniform(-.03,.03),rng.uniform(-.22,.22)*s))
BK=[o for o in bpy.data.objects if o.type=='MESH' and (o.parent in (bk,hin,st)) and o.name not in ('fp','lin')]; G0=sample(BK,P); G0=G0[np.argsort(G0[:,2]+rng.normal(0,.18,P))]; od=np.argsort(T0+rng.normal(0,.12,P)); G=np.empty_like(G0); G[od]=G0
T1=T0+rng.uniform(1.0,1.55,P)+(G[:,2]/2.9)*.55; R1,R2,R3=rng.random((3,P)); SZ=.0035*(.55+1.5*rng.random(P)**2.5); ang=2*math.pi*rng.random(P); rr=1.17+rng.normal(0,.045,P)+(R1<.12)*rng.uniform(0,.35,P); keep=R2<.6; TL0=13.0+1.7*((ang/(2*math.pi)+.1)%1)*.75+.35*R3
def swirl(S,Gx,u,k):
    m=S+(Gx-S)*u[:,None]; a=np.sin(math.pi*u); m=m.copy(); m[:,0]+=a*.42*np.sin(k*6.28+u*5); m[:,1]-=a*(.25+.35*R2); m[:,2]+=a*.42*np.cos(k*6.28+u*4); return m
CB=np.array([0,-.1,CZ])
def halo_pos(t,w=.62):
    a=ang+w*(t-9); yy=.18+.06*np.sin(a*3+t); return np.stack([CB[0]+rr*np.cos(a),CB[1]+yy*np.ones(P)-.32*np.sin(a),CB[2]+rr*np.sin(a)*1.0+.02*np.sin(t*3+R3*9)],1)
def parts(t):
    u=sm(t,T0,T1); p=swirl(S0,G,u,R1); s=SZ*np.where(t<T0,0,1)*np.minimum(1,(t-T0)/.12+.2)
    out=sm(t,T1+.1,T1+.7+.4*R3)                        # تذوب في المصحف
    s=s*(1-out*(~keep))
    h=halo_pos(t); v=sm(t,np.maximum(T1+.15,8.4+.9*R3),np.maximum(T1+.15,8.4+.9*R3)+1.7); v=np.where(keep,v,0); p=p+(h-p)*v[:,None]; mid=np.sin(math.pi*v); p[:,1]-=mid*.35
    # ثم تنساب إلى اليمين
    tt=np.clip(t-TL0,0,None)*keep; h1=halo_pos(np.minimum(t,TL0)); 
    if t>12.6:
        k=tt>0; e=tt**1.7; q=h1.copy(); q[:,0]+=1.15*e+.35*tt; tz=CZ+.12+.34*np.sin(q[:,0]*1.7-t*1.1)+(R1-.5)*.5; bl=sm(tt,0,1.0); q[:,2]=h1[:,2]+(tz-h1[:,2])*bl*.8+.12*np.sin(tt*3+R3*6)*np.minimum(tt,1); q[:,1]=np.maximum(h1[:,1],.3)*bl+h1[:,1]*(1-bl); p=np.where(k[:,None],q,p); s=s*(1+.35*np.minimum(tt,1))
    return p,s
D=520; d0=np.stack([rng.uniform(-3.2,3.2,D),rng.uniform(-3.4,4,D),rng.uniform(.1,4.6,D)],1); dv=rng.normal(0,.05,(D,3)); dv[:,2]=rng.uniform(.02,.09,D); ds=.0035+.006*rng.random(D)**3; dp=rng.random(D)*6.28
def dust(t): p=d0+dv*t+.05*np.stack([np.sin(t*.7+dp),np.cos(t*.5+dp),np.sin(t*.4+dp*2)],1); k=sm(t,13,15); p[:,0]+=k*.5*(1+np.sin(dp)); return p,ds*(.65+.35*np.sin(t*1.8+dp*3))
Q=P+D; _b=bmesh.new(); bmesh.ops.create_icosphere(_b,subdivisions=1,radius=1); _b.verts.ensure_lookup_table(); O=np.array([v.co for v in _b.verts]); F=np.array([[v.index for v in f.verts] for f in _b.faces]); NV=len(O); pm=bpy.data.meshes.new('pts'); pm.from_pydata(np.zeros((Q*NV,3)).tolist(),[],(F[None]+np.arange(Q)[:,None,None]*NV).reshape(-1,3).tolist())
sp=mat('spark',lin('#E0B768'),0,.4,lin('#E8BF72'),4.2); po=obj('pts',pm,sp); po.visible_shadow=False
def setpts(t):
    a,s=parts(t); b,q=dust(t); a2,_=parts(t+.02); b2,_=dust(t+.02); p=np.concatenate([a,b]); v=np.concatenate([a2-a,b2-b]); s=np.concatenate([s,q]); n=np.linalg.norm(v,axis=1); dr=np.where(n[:,None]>1e-6,v/np.maximum(n,1e-9)[:,None],[1,0,0]); st=np.clip(n*.3,0,.02)   # يمتد الجسيم مع حركته
    al=(O[None]*dr[:,None]).sum(2); X=p[:,None]+O[None]*s[:,None,None]+dr[:,None]*(al*(st*(s>0))[:,None])[:,:,None]; pm.vertices.foreach_set('co',X.reshape(-1).astype(np.float32)); pm.update()
# ——— الكاميرا والحركة المسجلة
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); sc.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=52; cd.dof.use_dof=True; cd.dof.aperture_fstop=1.6
def camera(t):
    r=8.0-1.25*float(sm(t,-1,5.6))-.35*float(sm(t,5,10))-1.3*float(sm(t,9.6,15.4)); az=-.05+.05*math.sin(t*.35)+(-.42*float(sm(t,4.4,6.6))+.72*float(sm(t,5.6,10.8))-.17*float(sm(t,10.4,14.6))); z=2.05+.28*float(sm(t,5,8))-.1*float(sm(t,10,15)); L=Vector((0,-.05,CZ-.14+.1*float(sm(t,10,15)))); p=Vector((r*math.sin(az),-r*math.cos(az),z)); return p,(L-p).to_track_quat('-Z','Y').to_euler(),r
for f in range(-1,N+1):
    t=f/FPS; p,e,r=camera(t); cam.location=p; cam.rotation_euler=e; cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cd.dof.focus_distance=r-.12; cd.dof.keyframe_insert('focus_distance',frame=f)
    for q in T:
        l,e,s=tile(q,t); s*=1-.999*float(sm(t,q['die']-.05,q['die']+.5)); q['e'].location=l; q['e'].rotation_euler=e; q['e'].scale=(s,)*3
        for k in ('location','rotation_euler','scale'): q['e'].keyframe_insert(k,frame=f)
def setup(t):
    ph.location=(0,-.02,CZ+.035*math.sin(t*1.5)); ph.rotation_euler=(.03*math.sin(t*.9),0,.2*math.sin(t*.55+.3)-.1); scroll.inputs[1].default_value=-(t*.62+.10*math.sin(t*6.5)) if t<4.6 else -(4.6*.62)-.1*(t-4.6)
    ring.rotation_euler=(0,t*.32,0); ring.scale=(1+.02*math.sin(t),)*3
    kp=1-float(sm(t,5.05,6.6)); kb=float(sm(t,6.5,8.9))
    for v in DP: v.default_value=kp if kp<1 else 1
    for v in DB: v.default_value=kb
    for o in [ph]+list(ph.children): o.hide_render=kp<=0
    for r_ in (bk,st,hin,*leaf):
        for o in r_.children: o.hide_render=kb<=0
    for q in T:
        for o in q['parts']: o.hide_render=t>q['die']+.5
    op=float(sm(t,10.1,13.2)); hin.rotation_euler=(0,0,math.radians(46)*op)   # ينفتح برفق إلى جهة اليمين
    for i,h in enumerate(leaf): h.rotation_euler=(0,0,math.radians((26,13,5)[i])*float(sm(t,10.5+.12*i,13.5)))
    gl=float(sm(t,7.6,9.8)); pgE.default_value=-.0*gl+.48*op+.12*gl; inner.data.energy=30*op+1*gl; halo.data.energy=60*gl+60*op; key.data.energy=330-45*float(sm(t,4.5,7))+60*op; back.data.energy=150+90*gl+260*op; wlE.inputs[1].default_value=.9+.2*gl+.35*op; topL.data.energy=260+160*gl; ring.location.y=.75
    hd.scale=(1,1,max(1e-3,1-float(sm(t,5.2,6.6)))); bpy.data.objects['hub'].scale=(max(1e-3,1-float(sm(t,5.4,6.6))),)*3
    setpts(t)
if __name__=='__main__':
    import time; os.makedirs(OUT,exist_ok=True)
    for f in FR:
        fn=f'{HERE}/{OUT}/{f:04d}.png'
        if os.path.exists(fn) and not os.environ.get('OVER'): continue
        t0=time.time(); sc.frame_set(f); setup(f/FPS); cy.seed=f; sc.render.filepath=fn; bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t0,1),flush=True)
