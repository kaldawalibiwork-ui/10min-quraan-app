import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
S=2
def star(d,cx,cy,r1,r2,n,w,rot=0,fill=255):
    p=[(cx+(r1 if i%2==0 else r2)*math.cos(math.pi*i/n+rot),cy+(r1 if i%2==0 else r2)*math.sin(math.pi*i/n+rot)) for i in range(2*n+1)]; d.line(p,fill=fill,width=w,joint='curve')
def petal(d,cx,cy,r0,r1,a,wd,w):
    pts=[]
    for s in (1,-1):
        for k in range(21):
            u=k/20 if s==1 else 1-k/20; r=r0+(r1-r0)*u; o=s*wd*math.sin(math.pi*u)**.8*(1-.35*u); pts.append((cx+r*math.cos(a)-o*math.sin(a),cy+r*math.sin(a)+o*math.cos(a)))
    d.line(pts+pts[:1],fill=255,width=w,joint='curve')
W,H=1150*S,1600*S
im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
def fr(m,w,r): d.rounded_rectangle([m*S,m*S,W-m*S,H-m*S],r*S,outline=255,width=w*S)
fr(48,9,26); fr(66,3,18); fr(126,3,14); fr(138,8,10)
# شريط زخرفي هندسي بين الإطارين
def band(n,horizontal):
    L=(W if horizontal else H)-2*96*S; st=L/n
    for i in range(n+1):
        for side in (0,1):
            p=96*S+i*st; q=96*S if side==0 else (H if horizontal else W)-96*S; x,y=(p,q) if horizontal else (q,p); a=17*S
            d.line([(x-a,y),(x,y-a),(x+a,y),(x,y+a),(x-a,y)],fill=255,width=3*S); d.ellipse([x-4*S,y-4*S,x+4*S,y+4*S],fill=255)
band(18,True); band(27,False)
cx,cy=W//2,H//2
for r,w in ((318,7),(300,3),(196,4),(96,4)): d.ellipse([cx-r*S,cy-r*S,cx+r*S,cy+r*S],outline=255,width=w*S)
for i in range(16):
    a=2*math.pi*i/16; petal(d,cx,cy,196*S,296*S,a,34*S,4*S); petal(d,cx,cy,100*S,192*S,a+math.pi/16,22*S,3*S)
    x,y=cx+338*S*math.cos(a),cy+338*S*math.sin(a); d.ellipse([x-6*S,y-6*S,x+6*S,y+6*S],fill=255)
star(d,cx,cy,92*S,58*S,8,4*S); star(d,cx,cy,58*S,34*S,8,4*S,math.pi/8); d.ellipse([cx-16*S,cy-16*S,cx+16*S,cy+16*S],fill=255)
for sg in (-1,1):   # دلّايتا الشمسة
    y0=cy+sg*350*S; pts=[(cx,y0),(cx+36*S,y0+sg*50*S),(cx,y0+sg*130*S),(cx-36*S,y0+sg*50*S),(cx,y0)]; d.line(pts,fill=255,width=5*S,joint='curve'); d.ellipse([cx-9*S,y0+sg*52*S-9*S,cx+9*S,y0+sg*52*S+9*S],fill=255); d.ellipse([cx-7*S,y0+sg*150*S-7*S,cx+7*S,y0+sg*150*S+7*S],fill=255)
for qx in (0,1):
    for qy in (0,1):
        X=(150 if qx==0 else 1000)*S; Y=(150 if qy==0 else 1450)*S; a0=(0 if (qx,qy)==(0,0) else math.pi/2 if (qx,qy)==(1,0) else math.pi if (qx,qy)==(1,1) else -math.pi/2)
        for r,w in ((210,6),(194,3),(92,4)): d.arc([X-r*S,Y-r*S,X+r*S,Y+r*S],math.degrees(a0),math.degrees(a0)+90,fill=255,width=w*S)
        for k in range(5): petal(d,X,Y,94*S,190*S,a0+math.pi/2*(k+.5)/5,20*S,4*S)
im.resize((1150,1600),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)).save('tex/cover.png')
# صفحة بلا نص: إطار ذهبي على عاجي
E8=(244,235,216); G=(201,164,92)
p=Image.new('RGB',(W//2,H//2),E8); q=ImageDraw.Draw(p); w,h=p.size
for m,k in ((60,8),(76,2),(112,2),(122,6)): q.rounded_rectangle([m,m,w-m,h-m],12,outline=G,width=k)
for i in range(37): 
    for x in (94,w-94): y=94+i*(h-188)/36; q.regular_polygon((x,y,11),4,rotation=45,fill=G)
for i in range(26):
    for y in (94,h-94): x=94+i*(w-188)/25; q.regular_polygon((x,y,11),4,rotation=45,fill=G)
p.save('tex/page.png')
# شاشة الجوال: بطاقات مجردة متصلة، بلا كتابة ولا شعارات
rng=np.random.default_rng(4); sw,sh=720,3000
s=Image.new('RGB',(sw,sh),(10,34,28)); q=ImageDraw.Draw(s); y=20
for i in range(5):
    hh=580; q.rounded_rectangle([34,y,sw-34,y+hh-26],44,fill=[(24,74,62),(201,164,92),(30,88,74),(222,208,176),(40,100,84)][i]); c=(244,235,216) if i not in (1,3) else (18,56,47)
    q.ellipse([70,y+36,150,y+116],fill=c); q.rounded_rectangle([176,y+50,420,y+68],9,fill=c); q.rounded_rectangle([176,y+84,330,y+100],8,fill=c)
    a=[y+150,y+470]
    if i%3==0: q.polygon([(sw/2-60,a[0]+70),(sw/2-60,a[0]+250),(sw/2+95,a[0]+160)],fill=c)
    elif i%3==1: [q.rounded_rectangle([110+k*104,a[1]-60-v,170+k*104,a[1]-20],14,fill=c) for k,v in enumerate((90,170,120,230,190))]
    else: q.polygon([(80,a[1]-10),(260,a[0]+110),(380,a[0]+230),(480,a[0]+120),(sw-80,a[1]-10)],fill=c); q.ellipse([500,a[0]+20,580,a[0]+100],fill=c)
    y+=hh+20
s.save('tex/screen.png')
