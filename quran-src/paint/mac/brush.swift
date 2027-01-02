import AppKit
typealias C3=SIMD3<Float>
typealias P2=SIMD2<Float>
struct Rn{var s:UInt64;init(_ a:Int){s=(UInt64(bitPattern:Int64(a))&*0x9E3779B97F4A7C15)|1;for _ in 0..<4{_=u()}};mutating func u()->Float{s^=s<<13;s^=s>>7;s^=s<<17;return Float(s>>40)/Float(1<<24)};mutating func r(_ a:Float,_ b:Float)->Float{a+(b-a)*u()};mutating func g()->Float{(u()+u()+u()-1.5)*0.82}}
@inline(__always) func hs(_ x:Int32,_ y:Int32)->Float{var h=UInt32(bitPattern:x)&*374761393 &+ UInt32(bitPattern:y)&*668265263;h=(h^(h>>13))&*1274126177;return Float((h^(h>>16))&0xffff)/65535}
@inline(__always) func vn(_ x:Float,_ y:Float)->Float{let xf=x.rounded(.down),yf=y.rounded(.down);var a=x-xf,b=y-yf;a=a*a*(3-2*a);b=b*b*(3-2*b);let i=Int32(xf),j=Int32(yf);let p=hs(i,j)*(1-a)+hs(i+1,j)*a,q=hs(i,j+1)*(1-a)+hs(i+1,j+1)*a;return p*(1-b)+q*b}
func cx(_ h:Int)->C3{C3(Float(h>>16&255),Float(h>>8&255),Float(h&255))/255}
func mix(_ a:C3,_ b:C3,_ t:Float)->C3{a+(b-a)*min(1,max(0,t))}
func ramp(_ r:[C3],_ t:Float)->C3{let x=min(0.9999,max(0,t))*Float(r.count-1);let i=Int(x);return mix(r[i],r[i+1],x-Float(i))}
func len(_ a:P2)->Float{(a.x*a.x+a.y*a.y).squareRoot()}
final class Canvas{let W:Int,H:Int;var c:[C3],a:[Float],h:[Float];var clip:[Float]?=nil
 init(_ w:Int,_ hh:Int){W=w;H=hh;c=Array(repeating:C3(0,0,0),count:w*hh);a=Array(repeating:0,count:w*hh);h=Array(repeating:0,count:w*hh)}
 /// ضربة فرشاة: مسار، وعرض، ولون. الشعيرات تترك أخاديد، والطرف يجف
 func stroke(_ p:[P2],_ w:Float,_ col:C3,op:Float=0.94,dry:Float=0.5,tip:Float=0.35,seed:Int,vary:Float=0.12,thick:Float=1){
  guard p.count>1 else{return};var L:[Float]=[0];for i in 1..<p.count{L.append(L[i-1]+len(p[i]-p[i-1]))};let T=max(0.01,L.last!)
  var lo=p[0],hi=p[0];for q in p{lo=pointwiseMin(lo,q);hi=pointwiseMax(hi,q)};let r=w/2+1.5;let x0=max(0,Int(lo.x-r)),x1=min(W-1,Int(hi.x+r)+1),y0=max(0,Int(lo.y-r)),y1=min(H-1,Int(hi.y+r)+1);if x0>x1||y0>y1{return}
  let sd=Float(seed&4095)*3.17;let n=p.count-1
  for y in y0...y1{for x in x0...x1{let q=P2(Float(x)+0.5,Float(y)+0.5);var bd:Float=1e9,bs:Float=0,sg:Float=1
   for i in 0..<n{let ab=p[i+1]-p[i],aq=q-p[i];let l2=ab.x*ab.x+ab.y*ab.y;var t=(aq.x*ab.x+aq.y*ab.y)/max(l2,1e-6);t=min(1,max(0,t));let d=aq-ab*t;let dd=d.x*d.x+d.y*d.y;if dd<bd{bd=dd;bs=L[i]+t*(L[i+1]-L[i]);sg=(ab.x*aq.y-ab.y*aq.x)<0 ? -1:1}}
   let d=bd.squareRoot();if d>r{continue};let t=bs/T
   var hw=w/2*(1-0.22*vn(bs*0.16+sd,sd));if t>1-tip{let k=(t-(1-tip))/tip;hw*=(1-k*k*0.75)};if t<0.12{hw*=0.72+0.28*t/0.12}
   let e=min(1,max(0,hw-d+0.5));if e<=0{continue}
   let u=sg*d;let b=vn(u*0.75+sd,bs*0.045+sd*0.3);let f=vn(u*1.6+sd*1.7,bs*0.12)
   var al=op*e;if t>0.5{let k=(t-0.5)*2*dry;al*=min(1,max(0,(b*0.7+f*0.5+0.35-k*0.8)*3))}
   let i=y*W+x;if let m=clip{al*=m[i]};if al<0.01{continue}
   let cc=col*(1-vary+2*vary*(b*0.65+f*0.35));let a0=a[i],ao=al+a0*(1-al);c[i]=(c[i]*(a0*(1-al))+cc*al)/ao;a[i]=ao
   let ridge=min(1,d/max(hw,0.5));h[i]=h[i]*(1-al*0.85)+(0.35+0.5*b+0.25*f+0.28*ridge*ridge)*al*0.85*thick}}}
 /// ثمرة: كرة تُلوَّن بضربات منحنية، نورها من أعلى اليسار
 func ball(_ o:P2,_ r:Float,_ fy:Float,_ f:[C3],seed:Int){let ry=r*fy;let sd=Float(seed&1023)*1.7;for y in max(0,Int(o.y-ry-2))...max(0,min(H-1,Int(o.y+ry+2))){for x in max(0,Int(o.x-r-2))...max(0,min(W-1,Int(o.x+r+2))){let u=(Float(x)+0.5-o.x)/r,v=(Float(y)+0.5-o.y)/ry;let q=(u*u+v*v).squareRoot();let e=min(1,max(0,(1.0+0.05*(vn(atan2(v,u)*2+sd,sd)-0.5)-q)*r+0.5));if e<=0{continue};let z=max(0,1-q*q).squareRoot();let b=vn((u*u+v*v)*r*0.35+sd,atan2(v,u)*1.4+sd);var t=0.42-0.42*u*0.8-0.5*v*0.8+0.18*z+(b-0.5)*0.22;if (u+0.36)*(u+0.36)+(v+0.42)*(v+0.42)<0.055{t=1};let i=y*W+x,a0=a[i],ao=e+a0*(1-e);let cc=ramp([f[0]*0.8,f[0],f[1],f[1],mix(f[1],f[2],0.6),f[2]],t);c[i]=(c[i]*(a0*(1-e))+cc*e)/ao;a[i]=ao;h[i]=0.4+0.4*b}}}
 func dab(_ o:P2,_ ang:Float,_ l:Float,_ w:Float,_ col:C3,bend:Float=0.15,seed:Int,op:Float=0.94,dry:Float=0.35,vary:Float=0.12,tip:Float=0.45,thick:Float=1){let d=P2(cos(ang),sin(ang)),n=P2(-d.y,d.x);stroke([o-d*l*0.5,o+n*l*bend*0.5,o+d*l*0.5],w,col,op:op,dry:dry,tip:tip,seed:seed,vary:vary,thick:thick)}
 func out(_ path:String,_ OW:Int,_ OH:Int,jpg:Bool=false,relief:Float=0.55,weave:Float=0.03){var px=[UInt8](repeating:0,count:W*H*4)
  for y in 0..<H{for x in 0..<W{let i=y*W+x;let al=a[i];if al<0.004{continue};let xl=h[y*W+max(0,x-1)],xr=h[y*W+min(W-1,x+1)],yu=h[max(0,y-1)*W+x],yd=h[min(H-1,y+1)*W+x]
   var s=1+relief*((h[i]-xl)*0.6+(xr-xl)*0.35+(h[i]-yu)*0.6+(yd-yu)*0.35);let we=sin(Float(x)*1.55)*sin(Float(y)*1.55);s+=weave*we+0.035*(vn(Float(x)*0.35,Float(y)*0.35)-0.5);s=min(1.28,max(0.74,s))
   var q=c[i]*s;if s>1{q+=C3(repeating:(s-1)*0.13)};q=q.clamped(lowerBound:C3(0,0,0),upperBound:C3(1,1,1));px[i*4]=UInt8(q.x*al*255);px[i*4+1]=UInt8(q.y*al*255);px[i*4+2]=UInt8(q.z*al*255);px[i*4+3]=UInt8(al*255)}}
  let cs=CGColorSpace(name:CGColorSpace.sRGB)!;let im=px.withUnsafeMutableBytes{CGContext(data:$0.baseAddress,width:W,height:H,bitsPerComponent:8,bytesPerRow:W*4,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!.makeImage()!}
  let g=CGContext(data:nil,width:OW,height:OH,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:(jpg ? CGImageAlphaInfo.noneSkipLast:CGImageAlphaInfo.premultipliedLast).rawValue)!;g.interpolationQuality = .high;g.draw(im,in:CGRect(x:0,y:0,width:OW,height:OH));let rep=NSBitmapImageRep(cgImage:g.makeImage()!)
  try! rep.representation(using:jpg ? .jpeg:.png,properties:jpg ? [.compressionFactor:0.82]:[:])!.write(to:URL(fileURLWithPath:path))}}
