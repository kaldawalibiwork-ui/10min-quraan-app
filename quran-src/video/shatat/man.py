"""python man.py عرض عينات لوحة…: شخصية كرتونية قريبة من الواقع، رجل بثوب أبيض وشماغ متربع على جلسة عربية. الأشكال دوال مسافة تتحول إلى مجسمات"""
import os,json,time; HD=os.path.dirname(os.path.abspath(__file__)); P1=open(HD+'/../daily-time/film.py',encoding='utf-8').read().split('\n'); exec('\n'.join(P1[1:next(i for i,l in enumerate(P1) if l.startswith('# انكشاف'))]).replace("FR=[f for a in sys.argv[3:]","FR=[f for a in []"))
D_=open(HD+'/../app-clips/day.py',encoding='utf-8').read().split('\n'); a_=next(i for i,l in enumerate(D_) if l.startswith('def light')); b_=next(i for i,l in enumerate(D_) if l.startswith('tb=slab')); exec('\n'.join(l for l in D_[a_:b_] if l.startswith((' ','def'))))
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; cy.max_bounces=5
A=np.array; ln=lambda v:np.sqrt((v**2).sum(-1))
def ell(P,c,r): q=(P-A(c))/A(r); k=ln(q); g=ln(q/A(r)); return k*(k-1)/np.maximum(g,1e-9)
def cap(P,a,b,ra,rb): a,b=A(a,float),A(b,float); d=b-a; h=np.clip(((P-a)@d)/(d@d),0,1); return ln(P-a-h[...,None]*d)-(ra+(rb-ra)*h)
def box(P,c,h,r): q=np.abs(P-A(c))-A(h)+r; return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def su(k,*d):
    x=d[0]
    for y in d[1:]: h=np.clip(.5+.5*(y-x)/k,0,1); x=y+(x-y)*h-k*h*(1-h)
    return x
ss_=lambda k,x,y:-su(k,-x,y)          # طرح ناعم
def mesh(n,fn,lo,hi,res,m,parent=None,uv=None,smooth=0):
    ax=[np.arange(l,h,res) for l,h in zip(lo,hi)]; V=np.empty([len(a) for a in ax],np.float32)
    for i,x in enumerate(ax[0]): Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij'); V[i]=fn(np.stack([np.full_like(Y,x),Y,Z],-1))
    if smooth: V=gaussian_filter(V,smooth)
    v,f,_,_=marching_cubes(V,0); v=v*res+A(lo); me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],f[:,::-1].tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv:
        u=uv(v); at=me.attributes.new('chk','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.asarray(u,np.float32).ravel())
    me.update(); return obj(n,me,m,parent)
# ——— خامات
white=mat('thobe',lin('#f3f1ea'),0,.75); white.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.25
skin=mat('skin',lin('#b98d6e'),0,.52); q=skin.node_tree.nodes['Principled BSDF'].inputs; q['Subsurface Weight'].default_value=.18; q['Subsurface Radius'].default_value=(.02,.008,.004); q['Specular IOR Level'].default_value=.35
hair=mat('hair',(0,0,0,1),0,.7); noise(hair,'#30282a','#8a8078',90,(1,1,.25),4,.5); brow=mat('brow',lin('#453c38'),0,.9); lip=mat('lip',lin('#a5644f'),0,.45); eyeW=mat('eyeW',lin('#f2ece2'),0,.12,coat=.6); iris=mat('iris',lin('#3a2415'),0,.1,coat=1); blk=mat('blk',(.006,.006,.006,1),0,.55); phm=mat('phm',lin('#1d2320'),.5,.3); lens=mat('lens',(.004,.004,.006,1),0,.05,coat=1); btn=mat('btn',lin('#e4e0d4'),0,.3)
def check(m):            # نقشة الشماغ: مربعات حمراء وبيضاء من إحداثيات القماش
    nt=m.node_tree; N=nt.nodes; L=nt.links; at=N.new('ShaderNodeAttribute'); at.attribute_name='chk'; sx=N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'],sx.inputs[0])
    def ma(op,a,b=None): x=N.new('ShaderNodeMath'); x.operation=op; [L.new(p,x.inputs[i]) if hasattr(p,'node') else setattr(x.inputs[i],'default_value',p) for i,p in enumerate((a,b)) if p is not None]; return x.outputs[0]
    S=1/.0135; u,v=ma('MULTIPLY',sx.outputs[0],S),ma('MULTIPLY',sx.outputs[1],S); fu,fv=ma('FRACT',u),ma('FRACT',v)
    a=ma('LESS_THAN',fu,.56); b=ma('LESS_THAN',fv,.56); sq=ma('MULTIPLY',a,b); br=ma('MULTIPLY',ma('LESS_THAN',ma('FRACT',ma('ADD',u,v)),.30),ma('SUBTRACT',1.0,ma('MULTIPLY',ma('SUBTRACT',1.0,a),ma('SUBTRACT',1.0,b)))); k=ma('MAXIMUM',sq,br)
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=lin('#f1ece4'); mx.inputs[7].default_value=lin('#b5222b'); L.new(k,mx.inputs[0]); L.new(mx.outputs[2],N['Principled BSDF'].inputs['Base Color'])
shm=mat('shemagh',(1,1,1,1),0,.85); check(shm)
# ——— الجسم: ساقان متربعتان، وجذع مائل قليلا إلى الأمام، وذيل ثوب ينسدل بمحاكاة قماش (sit.py)
def legs(P,g=0):             # السروال الأبيض: الفخذان إلى الجانبين، والساق اليمنى أمام اليسرى
    Q=P.copy(); Q[...,0]=np.abs(P[...,0])
    th=su(.05,cap(Q,(.085,.07,.105),(.350,-.150,.092),.098,.068),ell(P,(0,.09,.10),(.175,.125,.10)))
    r_=cap(P,(.352,-.158,.080),(-.075,-.292,.052),.060,.040); l_=cap(P,(-.352,-.158,.080),(.085,-.225,.050),.060,.042)
    return su(.025,th,su(.012,r_,l_))-g
def feet(P):
    def foot(s,ax,ay,az,tx,ty,tz):      # كاحل ثم مشط ثم أصابع
        A_,B_=A((ax,ay,az)),A((tx,ty,tz)); d=B_-A_; n=A((0,0,1.)); w_=np.cross(d/np.linalg.norm(d),n)
        f=su(.022,ell(P,A_-.10*d,(.036,.031,.031)),cap(P,A_,A_+.62*d,.027,.026),cap(P,A_+.62*d+w_*.012,A_+.66*d-w_*.012,.022,.020))
        t=[cap(P,A_+.66*d+w_*(o),A_+(e)*d+w_*(o*1.12),.0112*q,.0100*q) for o,e,q in ((.027,.99,1.25),(.011,1.0,.92),(-.003,.97,.86),(-.016,.92,.82),(-.027,.86,.78))]
        return su(.007,f,*t)
    return np.minimum(foot(1,-.105,-.300,.047,-.262,-.292,.034),foot(-1,.115,-.236,.044,.262,-.268,.034))
def torso(P,arms=1):
    x,y,z=P[...,0],P[...,1],P[...,2]; Q=P.copy(); Q[...,0]=np.abs(x); ax=np.abs(x)
    tor=su(.07,cap(P,(0,.095,.15),(0,.045,.44),.155,.145),ell(P,(0,.035,.555),(.195,.105,.105)),ell(P,(0,-.005,.27),(.145,.130,.12)))
    arm=su(.03,cap(Q,(.175,.03,.572),(.255,-.065,.295),.066,.056),cap(Q,(.255,-.065,.295),(.110,-.372,.351),.055,.047))
    b=su(.035,tor,arm); neck=cap(P,(0,.03,.60),(0,.0,.685),.075,.068); b=su(.03,b,neck)
    g=lambda u,p=3:(1-np.abs(np.sin(u)))**p
    f=-.011*g(24*z+9*ax+14*y,2.5)*np.exp(-((ax-.262)/.07)**2-((z-.35)/.085)**2)-.009*g(19*z-9*ax+.6,2.5)*np.exp(-((z-.27)/.09)**2-(x/.19)**2)-.007*g(13*ax+6*z,3)*np.exp(-((z-.45)/.12)**2)-.007*g(30*(y*.8+ax*.6)+4*z,2.5)*np.exp(-((ax-.17)/.08)**2-((y+.28)/.10)**2)*(z>.26)
    pl=np.maximum(np.abs(x)-.0165,-(z-.36)); b=b+1.55*f-.0035*np.clip(1-np.maximum(pl,0)/.003,0,1)*(y<0)
    e_=A((.118,-.345,.340)); d_=e_-A((.255,-.065,.295)); d_=d_/np.linalg.norm(d_); b=np.maximum(b,np.where((y<-.2)&(ax>.05),(Q-e_)@d_,-1)); b=np.maximum(b,-cap(Q,e_-.035*d_,e_+.05*d_,.034,.036)); return np.maximum(b,-z+.03)
MAN=empty('man'); mesh('thobe',torso,(-.40,-.50,-.02),(.40,.32,.74),.0050,white,MAN,smooth=.6)
mesh('legs',legs,(-.50,-.42,-.02),(.50,.32,.24),.0050,white,MAN,smooth=.6); mesh('feet',feet,(-.32,-.36,-.02),(.32,-.16,.12),.0026,skin,MAN)
SKT=None
if os.path.exists(os.environ.get('SK',HD+'/skirt.npz')) and not os.environ.get('SIM'):
    z_=np.load(os.environ.get('SK',HD+'/skirt.npz')); me=bpy.data.meshes.new('skt'); me.from_pydata((z_['v'].astype(float)/20000).tolist(),[],z_['f'].tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(z_['f']),bool)); me.update(); SKT=obj('skt',me,white,MAN); m_=SKT.modifiers.new('s','SOLIDIFY'); m_.thickness=.0035; m_.offset=1; m_=SKT.modifiers.new('u','SUBSURF'); m_.levels=m_.render_levels=1
col=torus('col',.066,.010,white,MAN,64); col.rotation_euler=(math.pi/2-.10,0,0); col.location=(0,-.002,.688)
# ——— الهاتف واليدان، مجموعة واحدة
HP=empty('hp',MAN); HP.location=(0,-.430,.475); HP.rotation_euler=(math.radians(20),0,0)
pb=slab('phone',.100,.205,.013,.018,.003,phm,HP,8); cb=slab('cam',.040,.044,.004,.012,.001,phm,HP,8); cb.location=(.024,-.0082,.072)
for i,(a,b) in enumerate(((-.009,.010),(-.009,-.010),(.010,0))): c_=lathe('ln',[(0,0),(.0072,0),(.0072,.003),(0,.003)],lens,HP,24); c_.rotation_euler=(math.pi/2,0,0); c_.location=(.024+a,-.010,.072+b)
scr=mat('scr',(0,0,0,1),0,.2,lin('#bcd4ff'),3); sp=plane('sc',.094,.197,scr,HP); sp.location=(0,.0072,0); sp.rotation_euler=(0,0,math.pi)
def hands(P):
    Q=P.copy(); Q[...,0]=np.abs(P[...,0]); d=[ell(Q,(.071,.016,-.052),(.027,.026,.046))]
    d+=[cap(Q,(.073,.004,-.022-.0215*i),(.057,-.0175,-.018-.0215*i),.0118,.0112) for i in range(4)]+[cap(Q,(.057,-.0175,-.018-.0215*i),(.024+.004*abs(i-1),-.0165,-.014-.0215*i),.0110,.0096) for i in range(4)]
    d+=[ell(Q,(.072,.028,-.036),(.018,.016,.020)),cap(Q,(.076,.018,-.070),(.118,.036,-.160),.028,.028),cap(Q,(.118,.036,-.160),(.134,.075,-.185),.028,.028)]
    return su(.007,*d)
mesh('hands',hands,(-.18,-.06,-.23),(.18,.13,.06),.0030,skin,HP)
TH=[]
for s in (-1,1):             # الإبهام مجسم وحده ليمرر على الشاشة
    e=empty('th',HP); e.location=(s*.070,.029,-.032); mesh('thumb',lambda P,s=s:su(.006,cap(P,(0,0,0),(-s*.020,.004,.040),.0142,.0122),cap(P,(-s*.020,.004,.040),(-s*.043,-.004,.060),.0122,.0102)),(-.075,-.03,-.03),(.075,.03,.085),.0026,skin,e); TH.append(e)
# ——— الرأس، ووجهه إلى ناقص ص
HE=empty('he',MAN); HE.location=(0,-.005,.722); HE.scale=(1.17,)*3
def headf(P):
    Q=P.copy(); Q[...,0]=np.abs(P[...,0])
    h=su(.03,ell(P,(0,.012,.145),(.112,.128,.128)),ell(P,(0,-.012,.075),(.092,.098,.088)),ell(P,(0,-.052,.022),(.052,.048,.036)))
    h=su(.022,h,ell(Q,(.055,-.075,.078),(.036,.030,.030)))                               # الخد
    h=ss_(.016,h,ell(Q,(.046,-.128,.134),(.033,.027,.026)))                              # محجر العين
    h=su(.016,h,cap(Q,(.018,-.110,.168),(.072,-.092,.170),.0095,.0085))                   # عظم الحاجب
    h=su(.010,h,cap(P,(0,-.112,.138),(0,-.137,.096),.0105,.0165)); h=su(.008,h,ell(Q,(.0150,-.126,.090),(.0115,.012,.0095)))
    return su(.02,h,cap(P,(0,.02,.02),(0,.03,-.09),.058,.062))
mesh('head',headf,(-.15,-.18,-.10),(.15,.17,.30),.0030,skin,HE)
def beard(P):
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); d=headf(P)-.0062-.0014*np.sin(210*x+60*z)*np.sin(150*z)
    top=.052+2.6*np.maximum(ax-.030,0)**1.25*1.6-.0; ch=z-np.where(ax<.03,.036,.036+np.clip((ax-.03)/.052,0,1)**1.7*.030+np.clip((ax-.080)/.012,0,1)*.075); low=-(z+.022)
    ch=np.maximum(np.maximum(d,ch*.6),np.maximum(low,y-.03)); 
    ms=np.maximum(headf(P)-.0082-.0010*np.sin(260*x),np.maximum(np.abs(z-.0690+.20*ax)-.0066,ax-.036)); ms=np.maximum(ms,-(ln(np.stack([x,(z-.052)*1.5],-1))-.0025)) ; mo=ell(P,(0,-.112,.0475),(.036,.04,.0085)); return su(.006,np.maximum(ch,-mo),ms)
mesh('beard',beard,(-.14,-.17,-.045),(.14,.05,.15),.0026,hair,HE,smooth=.6)
def front(fn,x,z):          # موضع سطح الوجه عند نقطة
    ys=np.linspace(-.19,-.02,341); d=fn(np.stack([np.full_like(ys,x),ys,np.full_like(ys,z)],-1)); k=np.argmax(d<0); return float(ys[k])
mouth={}
for k,cv_,mw in (('flat',-.003,.026),('smile',.020,.040)):
    o=tube('lip',[(x,front(headf,x,z:=(.047 if k=='flat' else .043)+cv_*((x/mw)**2-.3))-(.003 if k=='flat' else .0055),z) for x in np.linspace(-mw,mw,17)],[.0020+(.0024 if k=='flat' else .0016)*math.sin(math.pi*i/16) for i in range(17)],lip,HE); mouth[k]=o
EY=[]
for s in (-1,1):
    e=empty('ey',HE); e.location=(s*.0455,-.0915,.1335); e.scale=(1.2,)*3; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0215,segments=40,ring_count=24); o=bpy.context.object; o.data.materials.append(eyeW); o.parent=e; [setattr(p,'use_smooth',True) for p in o.data.polygons]
    ir=empty('ir',e); i1=lathe('ir1',[(0,.0004),(.0045,.0004),(.0100,-.0012),(.0108,-.0032)],iris,ir,32); i1.rotation_euler=(math.pi/2,0,0); i1.location=(0,-.0216,0); gl=lathe('gl',[(0,0),(.0022,0)],mat('gl',(1,1,1,1),0,.2,(1,1,1,1),1.5),ir,16); gl.rotation_euler=(math.pi/2,0,0); gl.location=(-.0035,-.0223,.004)
    def lid(n,a0,a1):
        v=[];f=[];U,W_=20,8
        for i in range(U+1):
            for j in range(W_+1): t=math.pi*i/U; a=a0+(a1-a0)*j/W_; v.append((-.0236*math.cos(t),-.0236*math.sin(t)*math.cos(a),.0236*math.sin(t)*math.sin(a)))
        for i in range(U):
            for j in range(W_): k=i*(W_+1)+j; f.append((k,k+1,k+W_+2,k+W_+1))
        me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; o=obj(n,me,skin,e); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.0022; m.offset=1; return o
    EY.append((ir,lid('up',0,1.9),lid('lo',-1.7,0)))
    BW=tube('brow',[(s*x,front(headf,x,z:=.1765+.0050*math.sin((x-.020)/.056*math.pi)-.13*(x-.02)-1.6*max(0,x-.055)**1.5)-.0028,z) for x in np.linspace(.020,.076,14)],[.0034+.0036*math.sin(math.pi*(i+2)/17) for i in range(14)],brow,HE); EY[-1]+=(BW,)
# ——— الشماغ والعقال
def cloth(P,t=0):
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); Q=P.copy(); Q[...,0]=ax
    top=ell(P,(0,.014,.148),(.133,.150,.150))
    side=su(.03,cap(Q,(.112,.01,.13),(.128,.0,.02),.034,.040),cap(Q,(.128,.0,.02),(.148,-.035,-.100),.040,.044),ell(Q,(.150,-.080,-.150),(.056,.026,.080)))
    back=su(.05,ell(P,(0,.080,.05),(.135,.085,.15)),ell(P,(0,.085,-.10),(.185,.060,.13)))
    c=su(.035,top,side,back); c=c+.0055*np.sin(62*ax+24*z+34*y)*np.clip((.10-z)*8,0,1)+.0030*np.sin(110*z+30*ax)*np.exp(-((z-.02)/.06)**2)
    c=su(.012,c,cap(P,(0,-.128,.232),(0,-.02,.298),.006,.004))                            # المرزام
    op=su(.02,ell(P,(0,-.16,.122),(.093,.13,.114)),box(P,(0,-.17,-.12),(.080,.13,.20),.03)); c=ss_(.012,c,op)
    return ss_(.004,c,headf(P)-.004)
def cuv(v):
    x,y,z=v.T; a=np.arctan2(x,-(y-.02)); r=np.hypot(x,y-.02); th=np.arctan2(r,np.maximum(z-.148,-1e9)); up=z>.148; w=np.where(up,.142*(th-math.pi/2),.148-z); k=np.clip((z+.02)/.10,0,1); k=k*k*(3-2*k); s_=np.sign(x); return np.stack([k*a*.142+(1-k)*(x-s_*y*.8),w,0*x],1)
SH=mesh('shemagh',cloth,(-.23,-.17,-.27),(.23,.20,.32),.0036,shm,HE,cuv,smooth=.6)
for i,(z,r) in enumerate(((.2240,.0080),(.2385,.0080))):
    o=torus('agal',.1,r,blk,HE,120); o.rotation_euler=(math.pi/2+.10,0,0); k=math.sqrt(1-((z-.148)/.150)**2); o.location=(0,.014,z); o.scale=(1.31*k,1,1.485*k)
for i in range(3): b=lathe('bt',[(0,.003),(.0055,.003),(.0068,0),(.0,0)],btn,MAN,20); b.rotation_euler=(math.pi/2,0,0); b.location=(0,-.076-.012*i,.615-.055*i)
def face(pitch,yaw=0,lid=.5,gaze=(0,-.35),smile=0,br=0):
    HE.rotation_euler=(math.radians(pitch),0,math.radians(yaw)); mouth['flat'].hide_render=smile>.5; mouth['smile'].hide_render=smile<=.5
    for s,(ir,up,lo,bw) in zip((-1,1),EY): ir.rotation_euler=(gaze[1],0,gaze[0]); up.rotation_euler=(-lid,0,0); lo.rotation_euler=(.52-.14*smile,0,0); bw.rotation_euler=(0,0,0); bw.location=(0,0,br*.004+.003*smile)
if os.environ.get('SIM'): exec(open(HD+'/sit.py',encoding='utf-8').read()); sys.exit()
exec(open(HD+'/set.py',encoding='utf-8').read())
if os.environ.get('ANIM'): exec(open(HD+'/anim.py',encoding='utf-8').read())
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for n in ([] if os.environ.get('ANIM') else sys.argv[3:]):
        t0=time.time(); PANEL[n](); sc.render.filepath=os.path.abspath(f'{OUT}/{n}.png'); bpy.ops.render.render(write_still=True); print('FR',n,round(time.time()-t0,1),flush=True)
