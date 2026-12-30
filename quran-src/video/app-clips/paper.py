"""python paper.py عرض عينات إطار [من:إلى:خطوة]: مسرح ورقي داخل نافذة بشكل الهاتف، ١٢ إطارا في الثانية. القطع من tex/ (pics.js)"""
import os,json,time; HD=os.path.dirname(os.path.abspath(__file__)); P1=open(os.environ.get('PART1',HD+'/../daily-time/film.py'),encoding='utf-8').read().split('\n'); exec('\n'.join(P1[1:next(i for i,l in enumerate(P1) if l.startswith('# انكشاف'))]))
from PIL import ImageFilter
T1=json.load(open(HD+'/paper.json')); DUR=T1['dur']; S1,S2,S3,S4,S5=T1['cue']; sc.render.use_motion_blur=False; cy.transparent_max_bounces=40; cy.max_bounces=5; TX=os.environ.get('TEX','tex'); os.makedirs('texo',exist_ok=True)
def outline(k,e=6):
    """حافة ورق بيضاء حول كل قطعة"""
    o=f'texo/{k}.png'
    if not os.path.exists(o):
        a=Image.open(f'{TX}/{k}.png').convert('RGBA'); p=e+3; b=Image.new('RGBA',(a.width+2*p,a.height+2*p),(0,0,0,0)); b.paste(a,(p,p)); m=b.split()[3].point(lambda v:255 if v>110 else 0); d=m.filter(ImageFilter.GaussianBlur(e*.62)).point(lambda v:255 if v>14 else 0).filter(ImageFilter.GaussianBlur(.8)); w_=Image.new('RGBA',b.size,(250,245,232,255)); w_.alpha_composite(b); w_.putalpha(d); w_.save(o,compress_level=1)
    return o
def bump(m,s=.25,sc_=60):
    nt=m.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=6; nt.links.new(tc.outputs['Object'],n.inputs['Vector']); q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=s; q.inputs['Distance'].default_value=.004; nt.links.new(n.outputs[0],q.inputs['Height']); nt.links.new(q.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
def pap(k,line=True,e=6):
    m=mat(k,(1,1,1,1),0,.92); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.15; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(outline(k,e) if line else f'{TX}/{k}.png'),check_existing=True); t.extension='CLIP'; b=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],b.inputs['Base Color']); nt.links.new(t.outputs[1],b.inputs['Alpha']); bump(m,.2); return m,t.image.size
def edge(k):
    m=mat(k+'e',lin('#efe6d2'),0,.95); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(f'texo/{k}.png'),check_existing=True); t.extension='CLIP'; nt.links.new(t.outputs[1],nt.nodes['Principled BSDF'].inputs['Alpha']); return m
class Pc:
    """قطعة ورق: عرضها w، وموضع مركزها"""
    def __init__(s,k,w,y,e=6,line=True,thick=.012,org=(0,0)):
        s.e=empty(k); m,(iw,ih)=pap(k,line,e); h=w*ih/iw; s.w,s.h,s.y=w,h,y; s.o=[plane(k,w,h,m,s.e)]; s.o[0].location=(org[0]*w,0,org[1]*h)
        if line and thick: q=plane(k+'e',w,h,edge(k),s.e); q.location=(org[0]*w,thick,org[1]*h); s.o.append(q)
        s.sd=rng.random()*99
    def put(s,x,z,rot=0,sc_=1,y=None,show=True,ry=0,rx=0):
        for o in s.o: o.hide_render=not bool(show)
        k=int(FNOW//3); j=np.random.default_rng(int(s.sd*1000)+k).normal(0,1,3); s.e.location=(x+j[0]*.0016,s.y if y is None else y,z+j[1]*.0016); s.e.rotation_euler=Euler((rx,-rot+j[2]*.0035,ry)); s.e.scale=(max(sc_,1e-3),)*3
back=lambda u:(lambda v:1+2.1*(v-1)**3+1.1*(v-1)**2)(min(max(u,0),1)); ez=lambda t,a,b:float(sm(t,a,b)); pop=lambda t,a,d=.75:back((t-a)/d) if t>a else 0
# ——— جدار من ورق مقصوص فيه نافذة بشكل الهاتف
OW,OH,RD=1.04,2.18,.15; CZ=1.3
def rr(w,h,r,seg=12): return [(cx+r*math.cos(math.radians(a0+90*k/seg)),cz+r*math.sin(math.radians(a0+90*k/seg))) for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)) for k in range(seg+1)]
def frame(n,ow,oh,ro,iw,ih,ri,d,m,y):
    a,b=rr(ow,oh,ro),rr(iw,ih,ri); k=len(a); v=[(x,0,z) for x,z in a]+[(x,0,z) for x,z in b]+[(x,d,z) for x,z in a]+[(x,d,z) for x,z in b]; f=[]
    for i in range(k): j=(i+1)%k; f+=[(i,j,k+j,k+i),(k+i,k+j,3*k+j,3*k+i),(j,i,2*k+i,2*k+j),(2*k+j,2*k+i,3*k+i,3*k+j)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.validate(); o=obj(n,me,m); o.location=(0,y,CZ); return o
cream=mat('cream',lin('#e9dcc0'),0,.95); bump(cream,.35,22); grn=mat('grn',lin('#2d5a45'),0,.9); bump(grn,.3,40); gld=mat('gld',lin('#d9ab55'),0,.8); bump(gld,.3,40)
frame('wall',9,9,.01,OW,OH,RD,.05,cream,0); frame('f1',OW+.15,OH+.15,RD+.07,OW-.004,OH-.004,RD,.05,grn,-.055); frame('f2',OW+.035,OH+.035,RD+.016,OW-.012,OH-.012,RD-.004,.02,gld,-.072)
isl=slab('isl',.23,.052,.012,.026,.002,grn); isl.location=(0,-.085,CZ+OH/2-.07)
deep=mat('deep',lin('#d9c9a6'),0,.95); q=plane('bk',6,6,deep); q.location=(0,1.75,CZ)
Z0=CZ-OH/2; TOP=CZ+OH/2
sky={k:Pc('sky_'+k,2.25,1.55,line=False,thick=0) for k in ('sea','dawn','gar')}
c1,c2=Pc('cloud1',.66,1.05),Pc('cloud2',.54,.80); w1,w2,w3=Pc('wave1',2.3,.95),Pc('wave2',2.3,.55),Pc('wave3',2.3,.16); bt=Pc('boat',.92,.72,org=(0,.32)); bd=[Pc('bird',.16,.9,4),Pc('bird',.12,1.0,4),Pc('bird',.10,1.1,4)]
mt=Pc('mt',2.0,1.30); su=Pc('sun',.52,1.16); ra=Pc('rays',1.35,1.22); h1,h2,h3=Pc('hill1',2.2,.95),Pc('hill2',2.2,.60),Pc('hill3',2.2,.18); cg,ch=Pc('cloudg',.86,.78),Pc('cloudh',.72,.45)
so=Pc('soil',2.2,.46); so2=Pc('soil',2.2,.28); so3=Pc('soil',2.2,.09); su2=Pc('sun',.40,1.3); c3=Pc('cloud2',.62,1.15); c4=Pc('cloud1',.50,1.0); pal=[Pc('palmL',.55,.90,org=(0,.47)),Pc('palmL',.42,1.02,org=(0,.47))]
KP=[(3,-.27,.42),(6,.24,.44),(4,-.02,.24),(1,-.32,.05),(0,.27,.05)]; PL=[[Pc(f'pl{k}{s}',.60 if yy>.3 else .56 if yy>.1 else .54,yy-.02*s/5,5,org=(0,.40)) for s in (1,2,3,5)] for k,x,yy in KP]
tod=Pc('today',OW-.03,-.02,line=False,thick=0); BTN=(.243,CZ+.02)
crd=[Pc('card1',.98,-.30,8),Pc('card2',.98,-.30,8),Pc('card3',.92,-.30,8)]; ay=Pc('ayah',1.02,-.36,8); hd=[Pc(f'h{i}',.98,-.05,7) for i in range(5)]
lg,n1,n2=Pc('logo',.34,-.10,8),Pc('name',.92,-.08,9),Pc('name2',.72,-.07,8); sp=[Pc('spray',.62,-.07,8,org=(.42,.42)),Pc('spray',.62,-.12,8,org=(.42,.42)),Pc('spray',.55,-.09,8,org=(.42,.42)),Pc('spray',.55,-.14,8,org=(.42,.42))]
for i,h in enumerate(hd): h.k=min(1,.98*0+[.86,.86,.80,.80,.86][i])
dot=slab('dot',.13,.13,.008,.0648,.001,gld,None,14); dot.data.materials[0]=gld
def light(n,loc,to,e,col,size):
    d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.color=lin(col)[:3]; d.size=size; o=bpy.data.objects.new(n,d); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KEY=light('key',(-2.3,-3.4,4.4),(0,.4,1.2),165,'#fff3e2',.8); FILL=light('fill',(2.8,-3.6,1.6),(0,0,1.3),60,'#dfeaf2',3); IN=light('in',(0,.55,TOP+.95),(0,1.0,1.1),36,'#fff3dc',1.0); IN2=light('in2',(-1.5,.75,1.6),(0,1.2,1.3),16,'#ffe9c4',.8); IN3=light('in3',(1.5,.6,1.5),(0,1.1,1.2),12,'#e6f1f5',.8)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; BG=w.node_tree.nodes['Background']; BG.inputs[0].default_value=lin('#f3ead6'); BG.inputs[1].default_value=.42
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=52
FNOW=0
def seg(t,a,b,i=.7,o=.6): return pop(t,a,i)*(1-ez(t,b,b+o))
def setup(t,f):
    global FNOW; FNOW=f; pi=math.pi; W1,W2,W3,W4=S2-.55,S3-.55,S4-.55,S5-.35
    # المشهد الأول: ورقة شاشة اليوم، ثم ترتفع فيظهر ما خلفها
    LIFT=S1+T1['lift']; u=ez(t,LIFT,LIFT+1.1); r=ez(t,W4+.1,W4+1.1); y=-.02-.10*math.sin(pi*u)
    if t<LIFT+1.2: tod.put(0,CZ+2.6*u,.05*math.sin(pi*u),1,y,rx=-.25*math.sin(pi*u))
    else: tod.put(0,CZ+2.6*(1-r),0,1,-.02-.06*math.sin(pi*r),t>W4)
    tp=[(S1+T1['lift']-.55,),(T1['tap2'],)]; vis=0
    for (a,) in tp:
        if a-.25<t<a+.55: k=pop(t,a-.25,.3)*(1-ez(t,a+.3,a+.55)); dot.location=(BTN[0],-.10-.05*(1-ez(t,a-.05,a+.05))-.02,BTN[1]); dot.scale=(k*(1-.22*math.exp(-((t-a-.05)/.08)**2)),)*3; vis=1
    dot.hide_render=not vis
    # السماء والبحر
    a1,a2,a3,a4=t<W2+.7,W2-.1<t<W3+.7,t>W3-.1 and t<DUR+1,0
    sky['sea'].put(0,CZ+.05,show=t<W2+.35); sky['dawn'].put(0,CZ+.05,y=1.56,show=W2-.2<t<W3+.35 or t<0); sky['gar'].put(0,CZ+.05,y=1.57,show=t>W3-.2)
    d=ez(t,W2-.1,W2+.6); ws=math.sin
    for w_,z,am,sp_,k in ((w1,Z0+.42,.08,1.1,0),(w2,Z0+.28,.11,1.35,1.6),(w3,Z0+.10,.14,1.6,3.1)): w_.put(am*ws(t*sp_+k),z+.025*ws(t*sp_*1.3+k)-1.3*d,show=t<W2+.65)
    bx=-.10+.16*ez(t,S2,S3)+.05*ws(t*.8); bt.put(bx,Z0+.60+.045*ws(t*1.75+1.6)-1.6*d,.075*ws(t*1.4),show=t<W2+.65)
    for i,(b,x,z) in enumerate(zip(bd,(-.25,-.08,-.32),(1.72,1.84,1.90))): b.put(x+.05*t*.6-.1,z+.03*ws(t*2.2+i)+1.0*ez(t,W2-.2,W2+.4),.12*ws(t*5+i),show=t<W2+.5)
    c1.put(-.30+.02*t,TOP-.42+.8*d,.02*ws(t),show=t<W2+.65); c2.put(.34-.018*t,TOP-.62+.9*d,.02*ws(t+1),show=t<W2+.65)
    # الشروق والغيم حاضر
    p=lambda q:pop(t,W2+q,.8); d=ez(t,W3-.1,W3+.6); s_=W2-.1<t<W3+.65; up=ez(t,W2+.5,S3+2.4)
    for h,z,q in ((mt,Z0+.80,.15),(h1,Z0+.52,.28),(h2,Z0+.34,.42),(h3,Z0+.14,.56)): h.put(0,z-1.2*(1-p(q))-1.5*d,show=s_)
    su.put(0,Z0+.75+.62*up-1.6*d,show=s_); ra.put(0,Z0+.75+.62*up-1.6*d,.16*t,.35+.65*ez(t,S3,S3+1.6)+.03*ws(t*3),show=s_ and t>S3-.3)
    sp2=ez(t,S3+.4,S3+2.6); cg.put(-.10-.20*sp2-1.3*(1-p(.3))-1.4*d,TOP-.62,.015*ws(t),show=s_); ch.put(.12+.20*sp2+1.3*(1-p(.45))+1.4*d,TOP-.90,.015*ws(t+2),show=s_)
    # البستان: زرعة لكل يوم
    p=lambda q:pop(t,W3+q,.8); s_=t>W3-.1; so.put(0,Z0+.42-1.2*(1-p(.2)),show=s_); so2.put(.1,Z0+.14-1.2*(1-p(.32)),show=s_); so3.put(-.12,Z0-.16-1.2*(1-p(.44)),show=s_); su2.put(.16,Z0+1.42-.10*ez(t,S4,S5+2)-1.4*(1-p(.5)),show=s_); c3.put(-.28+.02*(t-S4),TOP-.40+.9*(1-p(.6)),show=s_); c4.put(.33-.02*(t-S4),TOP-.68+.9*(1-p(.7)),show=s_)
    for o,x,q in ((pal[0],-.43,.45),(pal[1],.45,.55)): o.put(x,Z0+.66,.03*ws(t*1.2+x),max(.001,p(q)),show=s_ and t>W3+q)
    for i,((k,x,yy),st) in enumerate(zip(KP,PL)):
        t0=S4+.15+.32*i; z=Z0+(.60 if yy>.3 else .30 if yy>.1 else .02); n=sum(t>t0+g for g in (0,.62,1.25,1.9))-1
        for j,o in enumerate(st): o.put(x,z,.02*ws(t*1.6+i),.82+.18*pop(t,t0+(0,.62,1.25,1.9)[j],.35),show=n==j)
    # البطاقات والعناوين
    for i,(c,a,b) in enumerate(((crd[0],S2+.5,W2-.25),(crd[1],S3+2.2,W3-.25),(crd[2],S4+.9,W4-.1))): k=seg(t,a,b,.7,.4); c.put(0,Z0-.02+.0*i-(.45*(1-k)),-.02+.04*(i%2),max(.001,k),show=k>.01)
    k=seg(t,S3+.35,S3+2.1,.6,.35) if T1.get('ay',1) else 0; ay.put(0,Z0-.02-.3*(1-k),0,max(.001,k),show=k>.01)
    for i,(h,a,b) in enumerate(zip(hd,(S1-.2,S2-.1,S3-.1,S4-.1,S5+.1),(S2-.75,S3-.75,S4-.75,S5-.5,T1['end']-.3))): k=seg(t,a,b,.6,.35); h.put(0,TOP+.225,(-.015,.018,-.012,.015,0)[i],max(.001,k)*h.k,show=k>.01)
    E=T1['end']
    for o,x,z,q in ((lg,0,TOP+.52,0),(n1,0,TOP+.26,.15),(n2,0,Z0-.24,.35)): k=pop(t,E+q,.7); o.put(x,z,0,max(.001,k),show=k>0)
    for i,(o,x,z,r_) in enumerate(zip(sp,(-1.02,-1.0,1.02,1.0),(Z0-.42,Z0-.5,TOP+.62,TOP+.70),(.10,-.45,3.24,2.7))): o.put(x,z,r_+.03*ws(t*.9+i))
    # الكاميرا
    q=ez(t,LIFT-.2,LIFT+2.2)*(1-ez(t,W4-.2,E+.6)); x=.42*ws(t*.42-.5)*(.55+.45*q); co.location=(x,-5.35+.78*q,CZ+.10+.10*ws(t*.33)-.02*q); tg=Vector((.06*x,.2,CZ+.06*(1-q)+.035*q)); co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in FR:
        t0=time.time(); setup(f/12,f); cy.seed=f; sc.render.filepath=os.path.abspath(f'{OUT}/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t0,1),flush=True)
