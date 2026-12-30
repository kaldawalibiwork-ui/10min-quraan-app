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
from PIL import Image as I2,ImageFilter as F2; I2.open('tex/tile.png').filter(F2.MaxFilter(17)).save('tex/tile2.png')   # خط أعرض لنقش الكرسي
