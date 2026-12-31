// هاتف معدني بحواف مشطوفة: node glb.mjs الخرج
import * as T from 'three';import {mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';import fs from 'fs';
const rr=(w,h,r)=>{const s=new T.Shape(),x=-w/2,y=-h/2,k=.42;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.bezierCurveTo(x+w-r*k,y,x+w,y+r*k,x+w,y+r);s.lineTo(x+w,y+h-r);s.bezierCurveTo(x+w,y+h-r*k,x+w-r*k,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.bezierCurveTo(x+r*k,y+h,x,y+h-r*k,x,y+h-r);s.lineTo(x,y+r);s.bezierCurveTo(x,y+r*k,x+r*k,y,x+r,y);return s};
const ex=(w,h,r,d,b,z,x=0,y=0)=>{const g=new T.ExtrudeGeometry(rr(w-2*b,h-2*b,r-b),{depth:d-2*b,bevelEnabled:b>0,bevelThickness:b,bevelSize:b,bevelSegments:8,curveSegments:32});g.translate(x,y,z-d/2+b);g.deleteAttribute('uv');g.deleteAttribute('normal');const m=mergeVertices(g,.001).toNonIndexed();
 // نعومة الحواف: متوسط السواطح المتقاربة (<50°)
 const p=m.attributes.position,n=p.count,F=[],K=new Map();for(let i=0;i<n;i+=3){const a=new T.Vector3().fromBufferAttribute(p,i),b=new T.Vector3().fromBufferAttribute(p,i+1),c=new T.Vector3().fromBufferAttribute(p,i+2),f=b.sub(a).cross(c.sub(a));for(let j=0;j<3;j++){F.push(f);const k=[p.getX(i+j),p.getY(i+j),p.getZ(i+j)].map(v=>v.toFixed(2)).join();(K.get(k)||K.set(k,[]).get(k)).push(f)}}
 const N=new Float32Array(n*3);for(let i=0;i<n;i++){const k=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>v.toFixed(2)).join(),u=F[i].clone().normalize(),s=new T.Vector3();for(const f of K.get(k))if(f.clone().normalize().dot(u)>.64)s.add(f);s.normalize();N.set([s.x,s.y,s.z],i*3)}m.setAttribute('normal',new T.BufferAttribute(N,3));return m};
const W=632,H=1332,D=62;
const parts=[
 ['ti',[.80,.74,.62],1,.26,[ex(W,H,104,D,9,0),ex(7,120,3.4,20,2,0,W/2+2,230),ex(7,74,3.4,20,2,0,-W/2-2,300),ex(7,74,3.4,20,2,0,-W/2-2,210)]],
 ['glass',[.012,.014,.013],0,.08,[ex(W-14,H-14,97,6,2.4,D/2)]],
 ['back',[.13,.17,.12],.35,.42,[ex(W-14,H-14,97,6,2.4,-D/2),ex(270,280,66,22,8,-D/2-9,-150,480)]],
 ['ring',[.80,.74,.62],1,.22,[ex(112,112,55.9,18,4,-D/2-22,-212,540),ex(112,112,55.9,18,4,-D/2-22,-212,420),ex(112,112,55.9,18,4,-D/2-22,-92,480)]],
 ['lens',[.006,.007,.010],0,.12,[ex(94,94,46.9,18,3,-D/2-25,-212,540),ex(94,94,46.9,18,3,-D/2-25,-212,420),ex(94,94,46.9,18,3,-D/2-25,-92,480)]],
 ['core',[.05,.09,.16],1,.16,[ex(38,38,18.9,18,4,-D/2-27,-212,540),ex(38,38,18.9,18,4,-D/2-27,-212,420),ex(38,38,18.9,18,4,-D/2-27,-92,480)]],
 ['flash',[.95,.9,.78],0,.5,[ex(34,34,16.9,10,2,-D/2-19,-92,580)]]];
const bufs=[],views=[],acc=[],mats=[],prims=[];let off=0;
const put=(a,mm)=>{const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength);views.push({buffer:0,byteOffset:off,byteLength:b.length,target:34962});acc.push({bufferView:views.length-1,componentType:5126,count:a.length/3,type:'VEC3',...(mm||{})});bufs.push(b);off+=b.length;return acc.length-1};
for(const [name,c,m,r,gs] of parts){mats.push({name,pbrMetallicRoughness:{baseColorFactor:[...c,1],metallicFactor:m,roughnessFactor:r}});for(const g of gs){g.computeBoundingBox();const {min,max}=g.boundingBox;prims.push({attributes:{POSITION:put(g.attributes.position.array,{min:min.toArray(),max:max.toArray()}),NORMAL:put(g.attributes.normal.array)},material:mats.length-1})}}
const bin=Buffer.concat(bufs);let js=Buffer.from(JSON.stringify({asset:{version:'2.0'},scene:0,scenes:[{nodes:[0]}],nodes:[{mesh:0,name:'phone'}],meshes:[{primitives:prims}],materials:mats,accessors:acc,bufferViews:views,buffers:[{byteLength:bin.length}]}));js=Buffer.concat([js,Buffer.alloc((4-js.length%4)%4,32)]);
const h=Buffer.alloc(20);h.write('glTF',0);h.writeUInt32LE(2,4);h.writeUInt32LE(28+js.length+bin.length,8);h.writeUInt32LE(js.length,12);h.write('JSON',16);const h2=Buffer.alloc(8);h2.writeUInt32LE(bin.length,0);h2.write('BIN\0',4,'latin1');fs.writeFileSync(process.argv[2],Buffer.concat([h,js,h2,bin]));process.stdout.write([prims.length,'parts',acc.reduce((s,a,i)=>s+(i%2?0:a.count/3),0),'tris'].join(" ")+"\n");
