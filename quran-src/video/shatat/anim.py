# التحريك: ٤٥ ثانية، ٢٤ إطارا. الأزمنة بالثواني. يشغله man.py مع ANIM=1، والإطارات من:إلى:خطوة أو أرقام
sc.render.use_motion_blur=False; sc.frame_end=1079; cy.max_bounces=5
SH_=[0,4.0,7.4,10.4,14.6,19.4,21.7,26.0,32.6,40.8,45.0]           # بدايات اللقطات
sw=[4.55,5.15,5.70,6.15,6.55,6.90,7.20]                            # حركات التمرير
sx=lambda t,a,b:float(sm(np.array(t,float),a,b)); mixv=lambda a,b,u:tuple(x+(y-x)*u for x,y in zip(a,b))
def imgmat(n,es=1.0):
    m=mat(n,(0,0,0,1),0,.35); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); u=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(u.outputs['UV'],t.inputs[0]); b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=es; b.inputs['Specular IOR Level'].default_value=.2; t.extension='EXTEND'; return m,t,b
def rimg(p): return bpy.data.images.load(os.path.abspath(p),check_existing=True)
def rcard(n,w,h,m,back,parent=None,r=.10):      # بطاقة مستديرة الأركان بصورة
    bm=bmesh.new(); vs=[]; R=w*r
    for cx,cz,a0 in ((w/2-R,h/2-R,0),(-w/2+R,h/2-R,90),(-w/2+R,-h/2+R,180),(w/2-R,-h/2+R,270)):
        for k in range(9): a=math.radians(a0+90*k/8); vs.append(bm.verts.new((cx+R*math.cos(a),0,cz+R*math.sin(a))))
    f=bm.faces.new(vs); uv=bm.loops.layers.uv.new(); 
    for l in f.loops: l[uv].uv=(l.vert.co.x/w+.5,l.vert.co.z/h+.5)
    f.normal_update(); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); e=empty(n+'e',parent); o=obj(n,me,m,e); o.location=(0,-.0045,0); b=slab(n+'b',w*1.045,h*1.022,.007,R*1.08,.002,back,e,8); return e,[o,b]
def show(L,v): [setattr(o,'hide_render',not v) for o in L]
bkm=mat('cardb',lin('#eef0ea'),0,.5); pbk=mat('pbk',lin('#17211c'),.3,.35)
# شاشة الجوال الحقيقية
SM,ST_,SB=imgmat('scr2',1.15); sp.data.materials.clear(); sp.data.materials.append(SM); sp.location=(0,.0074,0)
_e,_L=rcard('scx',.0935,.1965,SM,phm,None,.15); sp.data=_L[0].data; [bpy.data.objects.remove(o) for o in _L]
# بطاقات المقاطع: ١٤ بطاقة تخرج من الجوال ثم تدور حول الرأس
NC=14; CARDS=[]; r_=np.random.default_rng(11)
for i in range(NC):
    m,t,b=imgmat(f'c{i}',.62); t.image=rimg(f'tex/c{i%8}.png'); w=.150+.035*r_.random(); hs=m.node_tree.nodes.new('ShaderNodeHueSaturation'); m.node_tree.links.new(t.outputs[0],hs.inputs['Color']); m.node_tree.links.new(hs.outputs[0],b.inputs['Emission Color'])
    e,L=rcard(f'k{i}',w,w*2.0,m,bkm); CARDS.append((e,L,hs,b,2*math.pi*i/NC+r_.normal(0,.10),r_.uniform(-.20,.26),r_.uniform(-.25,.25),r_.uniform(.9,1.2)))
def orbit(i,t):             # الموضع والاتجاه في الدوران
    e,L,hs,b,a0,dz,rl,sp_=CARDS[i]; a=a0+.55*(t-8.0)+.10*(t-8)**2*.12; R=.53+.05*math.sin(i*2.1); x=R*math.sin(a)*1.0; y=.02-R*.80*math.cos(a); y=min(y,.36); z=.86+dz+.03*math.sin(1.7*t+i); return Vector((x,y,z)),(.12*math.sin(t+i),rl+.10*math.sin(1.3*t+i*1.7),.55*math.sin(a))
def cards(t):
    for i,(e,L,hs,b,a0,dz,rl,sp_) in enumerate(CARDS):
        t0=7.5+.17*i; u=sx(t,t0,t0+.75); v=t>t0 and t<20.9
        if not v: show(L,False); continue
        T=min(t,14.6); T_e=T
        if t>14.0: T_e=14.0+.6*(1-math.exp(-(min(t,14.6)-14.0)/.18))*.5      # يتوقف الدوران فجأة
        p,rot=orbit(i,T_e); src=Vector((0,-.44,.60)); p=src.lerp(p,u); s=.15+.85*u; gray=sx(t,14.5,15.2); hs.inputs['Saturation'].default_value=1-gray*.92; hs.inputs['Value'].default_value=1-.45*gray; b.inputs['Emission Strength'].default_value=.62-.34*gray
        if t>19.75:         # مسحة واحدة تبعدها كلها
            k=max(0,t-19.75-.02*i); p=p+Vector((-3.4*k*k-1.2*k,-.25*k,.35*k)); rot=(rot[0]+1.5*k,rot[1]-3.2*k,rot[2]-2*k)
        # لا تقترب بطاقة من وجهه أمام الكاميرا
        if p.y<-.20 and abs(p.x)<.36 and u>.7 and t<19.8: p.x=math.copysign(.36,p.x if abs(p.x)>1e-3 else (1 if i%2 else -1)); 
        p.z-=max(0,p.z-.84)*sx(-p.x,.04,.24); show(L,True); e.location=p; e.rotation_euler=rot; e.scale=(s,)*3
# وجه الساعة: أرقام واضحة وعقارب عريضة، وتظهر كاملة في كل لقطة. الهدف بالبكسل: س، ص، نصف القطر
DM,_t,DB=imgmat('dial',.30); _t.image=rimg('tex/dial.png'); DM.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=lin('#8d8a80'); [setattr(o,'hide_render',True) for o in CL.children if o.name.startswith('tk')]
_e,_L=rcard('dl',.302,.302,DM,DM,CL,.4999); _L[1].hide_render=True; _e.location=(0,-.0245,0); hm2=mat('hm2',lin('#17231c'),0,.5); hm3=mat('hm3',lin('#b8322a'),0,.5)
for e_,w_,l_,m_ in ((HH,.021,.092,hm2),(HM_,.014,.138,hm3)): [bpy.data.objects.remove(o) for o in list(e_.children)]; o=slab('h2',w_,l_,.005,w_*.45,0,m_,e_,4); o.location=(0,0,l_/2-.018)
HM_.location.y=-.043; o=lathe('pin',[(0,.006),(.013,.006),(.013,0),(0,0)],hm3,CL,24); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.044,0)
CPX={0:(235,590,140),2:(230,640,155),3:(215,620,165),4:(190,590,150),5:(200,620,150),7:(190,530,145),8:(285,800,140),9:(185,330,150)}
def place(i,a):
    if i not in CPX: return
    p,t,l=[mixv(a[k],a[k+3],.5) for k in (0,1)]+[(a[2]+a[5])/2]; x,y,R=CPX[i]; q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y'); f=36/l/1920; d=q@Vector(((x-540)*f,(960-y)*f,-1)); k=(.80-p[1])/d.y; CL.location=Vector(p)+d*k; CL.scale=(R*f*k/.171,)*3; CL.scale.y=1
# شاشتا الدرس في الهواء
PM=[imgmat(f'ph{i}',.95) for i in range(2)]; PH=[rcard(f'pp{i}',.30,.30*818/390,PM[i][0],pbk) for i in range(2)]
def phones(t):
    v=26.0<=t<32.6
    for i,((e,L),(m,ti_,b)) in enumerate(zip(PH,PM)):
        a=(26.25,29.2)[i]; u=sx(t,a,a+.8); show(L,v and u>.002)
        if not v: continue
        e.location=mixv((.02,-.50,.62),((.315,-.52,.70),(-.315,-.52,.70))[i],u); e.location.z+=.008*math.sin(1.6*t+i*2); e.rotation_euler=(.02*math.sin(t+i),(-.05,.05)[i],(.16,-.16)[i]); e.scale=((.12+.88*u)*.92,)*3
        ti_.image=rimg(f'tex/pl{min(7,max(0,int((t-26.9)/.45)))}.png' if i==0 else ('tex/un.png' if t<30.9 else 'tex/do.png'))
BK=[1.3,3.1,6.2,9.0,11.6,13.3,15.9,17.4,20.6,24.4,27.6,29.9,31.4,34.8,37.6,39.6,42.4,44.0]    # رمشات
def key(t,K): return [float(np.interp(t,[k[0] for k in K],[k[1][j] for k in K])) for j in range(len(K[0][1]))]
def sk(t,K):                 # استيفاء ناعم بين المفاتيح
    for (a,x),(b,y) in zip(K,K[1:]):
        if a<=t<=b: u=sx(t,a,b); return [p+(q-p)*u for p,q in zip(x,y)]
    return list(K[0][1] if t<K[0][0] else K[-1][1])
#            ميل، التفات، جفن، نظر أفقي، نظر رأسي، حاجب
FACE=[(0,(6,-6,.40,-.10,.05,.2)),(.8,(6,-6,.40,-.10,.05,.2)),(1.6,(12,0,.18,0,.30,.2)),(4,(13,0,.12,0,.34,.2)),(7.4,(15,0,.08,0,.42,.5)),(10.4,(16,0,.00,0,.44,.7)),(14.5,(18,0,-.06,0,.46,.9)),(15.2,(18,0,-.06,0,.46,.9)),(15.9,(2,0,.50,0,.02,1.2)),(17.0,(2,0,.52,0,.02,1.2)),(17.5,(0,14,.46,.30,-.12,1.3)),(18.6,(0,14,.46,.30,-.12,1.3)),(19.3,(6,0,.38,0,.15,.6)),(20.2,(9,-3,.34,0,.2,.4)),(26,(12,0,.24,0,.30,.3)),(29,(11,10,.28,.18,.22,.4)),(32.6,(10,0,.30,0,.24,.3)),(36,(9,0,.30,0,.22,.3)),(40.8,(8,0,.32,0,.20,.4)),(41.6,(8,0,.32,0,.20,.4)),(42.4,(-1,0,.40,0,.0,.6)),(45,(-1,0,.40,0,.0,.6))]
CLK=[(0,1200),(4,1202),(7.4,1225),(10.4,1310),(14.5,1390),(26,1390),(32.6,1400),(45,1400)]
CAMS=[((.15,-4.15,1.0),(0,0,.76),50,(.12,-3.75,1.0),(0,0,.76),50),
 ((.035,-.06,.90),(.0,-.43,.505),58,(.02,-.085,.875),(.0,-.43,.505),62),
 ((-.15,-3.35,1.12),(-.10,0,.88),50,(-.12,-2.95,1.08),(-.10,0,.90),50),
 ((.14,-2.65,.92),(0,-.05,.93),60,(.05,-2.25,.90),(0,-.05,.94),60),
 ((.05,-1.95,.95),(0,-.05,.93),66,(.03,-1.70,.95),(0,-.05,.93),66),
 ((.80,-2.75,1.0),(-.02,-.1,.80),52,(.70,-2.60,1.0),(-.02,-.1,.80),52),
 ((-.035,-.06,.90),(.0,-.43,.505),56,(-.01,-.095,.86),(.0,-.43,.505),64),
 ((-.25,-3.05,1.0),(0,-.15,.83),52,(.15,-2.90,1.0),(0,-.15,.83),52),
 ((.0,-4.35,1.25),(0,0,1.02),50,(.0,-4.05,1.22),(0,0,1.03),50),
 ((.18,-2.45,.98),(.0,-.05,.95),62,(.12,-2.25,.98),(0,-.05,.95),62)]
wfi=None
def setup(t,f):
    i=min(9,int(np.searchsorted(SH_,t+1e-6)-1)); u=(t-SH_[i])/(SH_[i+1]-SH_[i]); a=CAMS[i]; u=u*u*(3-2*u)*.5+u*.5; look(mixv(a[0],a[3],u),mixv(a[1],a[4],u),a[2]+(a[5]-a[2])*u); cam.clip_start=.02; place(i,a)
    pi,ya,li,gx,gy,br=sk(t,FACE)
    if t<14.5: gx+=.05*math.sin(3.1*t)*math.sin(1.3*t); gy+=.03*math.sin(5.3*t)                  # عين تتنقل بلا تركيز
    bl=max([0]+[1-abs(t-b)/.11 for b in BK]); lid=li+(-.75-li)*min(1,1.3*bl) if bl>0 else li
    br_=math.sin(2*math.pi*t/3.6); face(pi+.5*br_,ya,lid,(gx,gy),1 if (26<=t) else 0,br); HE.location.z=.722+.0022*br_
    MAN.scale=(1,1+.006*br_,1+.003*br_); HP.location=(0,-.430,.475+.002*br_)
    # الإبهام
    r=0; l=0
    for s in sw+[8.1,8.8,9.4,9.9,10.8,11.7,12.7,13.6]:
        k=(t-s)/.26; 
        if -.6<k<1.6: q=sx(k,0,1); r=-.30+.75*q if k<=1 else .45-.75*sx(k,1,1.6); l=.004 if k>1 else 0
    if 22.4<t<23.8: k=sx(t,22.4,22.95); z=sx(t,23.3,23.7); r=1.42*k*(1-z); l=.006*(1-math.sin(math.pi*np.clip((t-23.0)/.3,0,1)))*k*(1-z)
    o_=1.0 if 21.7<=t<26 else 0.0; TH[0].rotation_euler=(-l*18*(1-o_*.5),r-.72*o_,0); TH[1].rotation_euler=(0,.04*math.sin(t)+.72*o_,0)
    mood(sx(t,19.6,21.2)*.55+sx(t,23.5,24.6)*.45); b=(1-sx(t,14.55,14.75)*.0)
    clock(float(np.interp(t,[k[0] for k in CLK],[k[1] for k in CLK])) if not 7.4<t<14.5 else float(PchipInterpolator([k[0] for k in CLK[:5]],[k[1] for k in CLK[:5]])(t)))
    DB.inputs['Emission Strength'].default_value=.34+.10*sx(t,19.6,24); cards(t); phones(t); fn=f'tex/scr/{f:04d}.jpg'
    if not os.path.exists(fn): fn='tex/app.png' if t>24 else f'tex/c{int(t*1.6)%8}.png' if t<14.6 else 'tex/c3.png'
    global wfi; im=rimg(fn); old=wfi; ST_.image=im; wfi=im
    if old and old!=im and '/scr/' in old.filepath: bpy.data.images.remove(old)
    ov=i in (1,6); [setattr(o,'hide_render',True) for o in HE.children_recursive] if ov else [setattr(o,'hide_render',False) for o in HE.children_recursive if o not in mouth.values()]; SB.inputs['Emission Strength'].default_value=1.0 if ov else 2.2; PHL.hide_render=ov; bk.hide_render=False
from scipy.interpolate import PchipInterpolator
CLKF=lambda t: float(np.interp(t,[k[0] for k in CLK],[k[1] for k in CLK])) if not 7.4<t<14.5 else float(PchipInterpolator([k[0] for k in CLK[:5]],[k[1] for k in CLK[:5]])(t))
if os.environ.get('CLKJ'): json.dump([int(CLKF(f/24)+1e-6) for f in range(1080)],open('clk.json','w')); sys.exit()
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in [f for a in sys.argv[3:] for f in (range(*map(int,a.split(':'))) if ':' in a else [int(a)])]:
        if f>=1080: continue
        t0=time.time(); setup(f/24,f); cy.seed=f; sc.render.filepath=os.path.abspath(f'{OUT}/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t0,1),flush=True)
