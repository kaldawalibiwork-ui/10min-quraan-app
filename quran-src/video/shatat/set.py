cus=mat('cus',(0,0,0,1),0,.9); noise(cus,'#5b6b3f','#6f7f4e',40,(1,1,1),4,.15); wl=mat('wl',(0,0,0,1),0,.95); noise(wl,'#cfc6ae','#ddd5bf',1.4,(1,1,1),7,.1); rug=mat('rug',(0,0,0,1),0,.95); noise(rug,'#7a3a30','#8e4a3a',60,(1,1,1),4,.2)
st=slab('seat',3.4,.24,.95,.06,.03,cus); st.location=(0,.10,-.12); bk=slab('back',3.4,.62,.20,.08,.04,cus); bk.location=(0,.55,.30); w1=plane('wall',9,6,wl); w1.location=(0,.85,2); fl=plane('floor',9,9,rug); fl.rotation_euler=(-math.pi/2,0,0); fl.location=(0,0,-.30)
KEY=light('AREA','key',(-1.6,-1.8,1.9),(0,0,.5),60,lin('#ffe2b8'),1.2); FIL=light('AREA','fil',(1.9,-2.0,1.2),(0,0,.5),18,lin('#bcd0ee'),2); PHL=light('AREA','phl',(0,-.36,.52),(0,-.05,.86),1.2,lin('#a9c6ff'),.12)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; BG=w.node_tree.nodes['Background']; BG.inputs[0].default_value=lin('#c8d2dc'); BG.inputs[1].default_value=.35
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36
def look(p,t,l): co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=l

from PIL import ImageDraw
os.makedirs('tex',exist_ok=True)
def sadu():                 # شريط نسيج هندسي
    im=Image.new('RGB',(2400,150),'#8c2f2a'); d=ImageDraw.Draw(im)
    for y,h,c in ((0,12,'#1f1a18'),(12,8,'#efe6d2'),(130,8,'#efe6d2'),(138,12,'#1f1a18')): d.rectangle((0,y,2400,y+h),fill=c)
    for i in range(24): x=i*100; d.polygon([(x,75),(x+50,28),(x+100,75),(x+50,122)],fill='#efe6d2'); d.polygon([(x+16,75),(x+50,43),(x+84,75),(x+50,107)],fill='#1f1a18'); d.polygon([(x+34,75),(x+50,60),(x+66,75),(x+50,90)],fill='#c8923a')
    im.save('tex/sadu.png')
sadu(); sdm=mat('sadu',(1,1,1,1),0,.95); tx_=tex(sdm,'sadu.png'); sdm.node_tree.links.new(tx_.outputs[0],sdm.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
b1=plane('sd1',3.3,.17,sdm); b1.location=(0,.446,.43); b2=plane('sd2',3.3,.15,sdm); b2.location=(0,-.378,-.13)
brs=mat('brs',lin('#C9A45C'),1,.3); CL=empty('clk'); CL.location=(-.44,.80,1.36); CL.scale=(1.15,)*3
f_=lathe('cf',[(0,0),(.155,0),(.155,.02),(.150,.028)],mat('cfm',lin('#f4eedd'),0,.6),CL,64); f_.rotation_euler=(math.pi/2,0,0); torus('cr',.158,.013,brs,CL,80).location=(0,-.02,0); hm=mat('hm',lin('#26352c'),0,.4)
for i in range(12): a=i*math.pi/6; o=slab('tk',.008 if i%3 else .013,.022 if i%3 else .034,.004,.002,0,hm,CL,3); o.location=(.128*math.sin(a),-.030,.128*math.cos(a)); o.rotation_euler=(0,a,0)
def hand(l,w): e=empty('hd',CL); e.location=(0,-.036,0); o=slab('h',w,l,.005,w*.45,0,hm,e,4); o.location=(0,0,l/2-.015); return e
HH,HM_=hand(.085,.013),hand(.125,.009)
def clock(m): HH.rotation_euler=(0,m/720*2*math.pi,0); HM_.rotation_euler=(0,(m%60)/60*2*math.pi,0)
wood=mat('wood',(0,0,0,1),0,.4); noise(wood,'#5a3a26','#7a5236',14,(1,6,1),7,.05); TB=empty('tb'); TB.location=(.62,-.12,0); lathe('tt',[(0,.10),(.15,.10),(.155,.112),(.15,.125),(0,.125)],wood,TB,64); lathe('tl',[(.05,0),(.03,.03),(.03,.10)],wood,TB,32)
gls=mat('gls',lin('#8a3a12'),0,.08,coat=1); ist=lathe('ist',[(0,.128),(.026,.128),(.034,.14),(.026,.165),(.036,.20),(.033,.20),(0,.193)],gls,TB,48); lathe('sau',[(0,.126),(.05,.126),(.062,.136),(.058,.136),(0,.129)],mat('por',lin('#f3ecdc'),0,.25,coat=.5),TB,48)
LMP=empty('lmp'); LMP.location=(.66,.66,.56); gm=mat('gm',lin('#f4e6c8'),0,.6,lin('#ffc983'),0); sh_=lathe('shd',[(.15,.42),(.10,.66)],gm,LMP,64); lathe('lb',[(0,0),(.06,0),(.065,.02),(.02,.05),(.045,.16),(.05,.24),(.015,.36),(.015,.45)],brs,LMP,48); LPL=light('POINT','lpl',(.66,.60,1.10),(0,0,0),0,lin('#ffc27a'),.09)
def mood(k):                # صفر: ليل بارد مشتت. واحد: دفء
    L=lambda a,b:a+(b-a)*k
    KEY.data.energy=L(13,46); KEY.data.color=tuple(L(x,y) for x,y in zip(lin('#9fb6d6')[:3],lin('#ffdcaa')[:3])); FIL.data.energy=L(10,16); PHL.data.energy=L(1.15,.7); PHL.data.color=tuple(L(x,y) for x,y in zip(lin('#8fb4ff')[:3],lin('#ffeecb')[:3])); BG.inputs[1].default_value=L(.16,.34); LPL.data.energy=L(1.5,9); gm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=L(.5,2.6); scr.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.5
KEY.location=(-2.2,-1.5,1.7); KEY.rotation_euler=(Vector((0,-.1,.5))-KEY.location).to_track_quat('-Z','Y').to_euler(); KEY.data.size=.9
def P(p,t,l,fc,m,c): 
    def g(): look(p,t,l); face(*fc); mood(m); clock(c)
    return g
T_=(16,0,-.02,(0,.42),0,.6)
PANEL=dict(
 p1=P((.15,-4.0,1.0),(0,0,.74),50,(12,0,.18,(0,.30),0,.2),.35,20*60),
 p2=P((-.15,-3.1,1.12),(-.12,0,.86),50,(15,0,.06,(0,.42),0,.5),.12,21*60+25),
 p3=P((.10,-1.75,.86),(0,-.05,.90),62,(15,0,-.04,(0,.44),0,.8),0,22*60+20),
 p4=P((.05,-1.55,.93),(0,-.05,.88),66,(3,0,.52,(0,.0),0,1.2),.05,23*60+10),
 p5=P((1.15,-2.3,1.0),(.05,-.1,.72),55,(9,0,.30,(0,.22),.6,.4),.55,23*60+10),
 p6=P((-.9,-2.7,.95),(-.05,-.1,.74),55,(11,0,.25,(0,.30),.6,.3),.85,23*60+15),
 p7=P((.0,-4.3,1.25),(0,0,1.0),50,(8,0,.32,(0,.2),1,.3),1,23*60+20),
 p8=P((.18,-2.15,.98),(0,-.05,.92),62,(0,0,.42,(0,.0),1,.5),1,23*60+20))
