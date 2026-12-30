import math
from PIL import Image,ImageDraw,ImageFilter
# بلاطة هندسية متكررة: نجمة ثمانية وصليب، بخط مزدوج
N=1024;S=2;M=N*S;im=Image.new('L',(M*3,M*3),0);d=ImageDraw.Draw(im)
def star(cx,cy,r,w):
    p=[]
    for i in range(16): a=math.pi*i/8; q=r if i%2==0 else r*.7654; p.append((cx+q*math.cos(a),cy+q*math.sin(a)))
    d.line(p+p[:2],fill=255,width=w*S,joint='curve')
for i in range(-1,4):
    for j in range(-1,4):
        cx,cy=(i+.5)*M,(j+.5)*M; star(cx,cy,M*.5,13); star(cx,cy,M*.42,5); star(cx,cy,M*.2,6); d.ellipse([cx-M*.06,cy-M*.06,cx+M*.06,cy+M*.06],outline=255,width=6*S)
        for k in range(8):
            a=math.pi*k/4; d.line([(cx+M*.2*math.cos(a),cy+M*.2*math.sin(a)),(cx+M*.42*math.cos(a),cy+M*.42*math.sin(a))],fill=255,width=5*S)
        for x,y in ((cx+M/2,cy+M/2),): d.regular_polygon((x,y,M*.09),4,rotation=45,outline=255,width=6*S)
im.crop((M,M,2*M,2*M)).resize((N,N),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.7)).save('tex/tile.png')
# وردة فاصلة الآية بلا رقم ولا كتابة، على وجه كل درجة
W,H=1200,800; im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im); cx,cy=W,H
d.rounded_rectangle([70,70,2*W-70,2*H-70],60,outline=255,width=22); d.rounded_rectangle([120,120,2*W-120,2*H-120],40,outline=255,width=8)
for r,w in ((430,16),(392,7),(210,9)): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=255,width=w)
for i in range(16):
    a=math.pi*i/8; pts=[]
    for s in (1,-1):
        for k in range(21):
            u=k/20 if s==1 else 1-k/20; r=214+(384-214)*u; o=s*44*math.sin(math.pi*u)**.8; pts.append((cx+r*math.cos(a)-o*math.sin(a),cy+r*math.sin(a)+o*math.cos(a)))
    d.line(pts+pts[:1],fill=255,width=8); x,y=cx+470*math.cos(a),cy+470*math.sin(a); d.ellipse([x-11,y-11,x+11,y+11],fill=255)
p=[(cx+(196 if i%2==0 else 130)*math.cos(math.pi*i/8),cy+(196 if i%2==0 else 130)*math.sin(math.pi*i/8)) for i in range(18)]; d.line(p,fill=255,width=9,joint='curve'); d.ellipse([cx-46,cy-46,cx+46,cy+46],outline=255,width=10)
im.resize((W,H),Image.LANCZOS).save('tex/step.png')
from PIL import Image as I2,ImageFilter as F2; I2.open('tex/tile.png').filter(F2.MaxFilter(17)).save('tex/tile2.png')   # خط أعرض لنقش الكرسي
