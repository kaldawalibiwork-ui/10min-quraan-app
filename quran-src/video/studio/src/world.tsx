// العالم: يوم من قطع صلصال، وشجرة، وهاتف. كل شيء دالة في الزمن t
import React,{useMemo} from 'react';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {random} from 'remotion';
import {mix,pop,rr,ss} from './kit';
const CLAY=new THREE.Color('#d6c8a4');
// لون الصلصال: g=0 باهت، g=1 بلونه
export const Clay:React.FC<{c:string,g?:number,r?:number}>=({c,g=1,r=.82})=><meshStandardMaterial color={CLAY.clone().lerp(new THREE.Color(c),g)} roughness={r} metalness={0}/>;
const geo:Record<string,THREE.BufferGeometry>={};
const G=(k:string,f:()=>THREE.BufferGeometry)=>geo[k]??=f();
const box=(x:number,y:number,z:number,r=.06)=>G(`b${x},${y},${z},${r}`,()=>new RoundedBoxGeometry(x,y,z,3,r));
const cyl=(a:number,b:number,h:number,n=28)=>G(`c${a},${b},${h},${n}`,()=>new THREE.CylinderGeometry(a,b,h,n));
const sph=(r:number)=>G(`s${r}`,()=>new THREE.SphereGeometry(r,24,18));
const tor=(r:number,w:number,a=6.2832)=>G(`t${r},${w},${a}`,()=>new THREE.TorusGeometry(r,w,12,32,a));
const M:React.FC<any>=({geo,c,g,r,...p})=><mesh geometry={geo} castShadow receiveShadow {...p}><Clay c={c} g={g} r={r}/></mesh>;
type O=React.FC<{g:number}>;
const mug:O=({g})=><><M geo={cyl(.42,.36,.78)} c="#c8694a" g={g} position-y={.39}/><M geo={cyl(.36,.36,.04)} c="#5b3a26" g={g} position-y={.785}/><M geo={tor(.24,.065)} c="#c8694a" g={g} position={[.45,.4,0]}/></>;
const laptop:O=({g})=><><M geo={box(1.25,.09,.85)} c="#8fa3a8" g={g} position={[0,.05,.15]}/><M geo={box(1.25,.85,.08)} c="#8fa3a8" g={g} position={[0,.46,-.36]} rotation-x={-.28}/><M geo={box(1.08,.66,.03,.01)} c="#33525e" g={g} position={[0,.48,-.31]} rotation-x={-.28}/><M geo={box(1.0,.03,.42,.01)} c="#5f7378" g={g} position={[0,.11,.1]}/></>;
const car:O=({g})=><group rotation-y={.5}><M geo={box(1.35,.36,.7,.15)} c="#4d86a8" g={g} position-y={.36}/><M geo={box(.75,.34,.6,.13)} c="#d8e6ea" g={g} position={[-.05,.66,0]}/>{[[-.42,.35],[.42,.35],[-.42,-.35],[.42,-.35]].map(([x,z],i)=><M key={i} geo={cyl(.17,.17,.12,20)} c="#3a3a36" g={g} position={[x,.18,z]} rotation-x={Math.PI/2}/>)}</group>;
const bag:O=({g})=><><M geo={box(.85,.95,.45,.05)} c="#e3a83e" g={g} position-y={.48}/><M geo={tor(.2,.035,Math.PI)} c="#8b5a22" g={g} position={[0,.94,.12]}/><M geo={tor(.2,.035,Math.PI)} c="#8b5a22" g={g} position={[0,.94,-.12]}/></>;
const alarm:O=({g})=><group position-y={.55} rotation-y={.2}><M geo={cyl(.46,.46,.28,36)} c="#b8432f" g={g} rotation-x={Math.PI/2}/><M geo={cyl(.38,.38,.04,36)} c="#fbf6e6" g={g} rotation-x={Math.PI/2} position-z={.14}/><M geo={box(.05,.26,.03,.01)} c="#2f2f2b" g={g} position={[0,.1,.18]}/><M geo={box(.05,.2,.03,.01)} c="#2f2f2b" g={g} position={[.08,-.03,.18]} rotation-z={-1.9}/><M geo={sph(.16)} c="#e3a83e" g={g} position={[-.3,.45,0]}/><M geo={sph(.16)} c="#e3a83e" g={g} position={[.3,.45,0]}/><M geo={cyl(.05,.05,.25,10)} c="#8b5a22" g={g} position={[-.25,-.45,0]} rotation-z={-.4}/><M geo={cyl(.05,.05,.25,10)} c="#8b5a22" g={g} position={[.25,-.45,0]} rotation-z={.4}/></group>;
const ball:O=({g})=><><M geo={sph(.5)} c="#d97b3c" g={g} position-y={.5}/><M geo={tor(.5,.022)} c="#5b3a26" g={g} position-y={.5} rotation-y={.5}/><M geo={tor(.5,.022)} c="#5b3a26" g={g} position-y={.5} rotation-x={1.4}/></>;
const mail:O=({g})=><>{[0,1,2,3].map(i=><M key={i} geo={box(1.05,.1,.72,.03)} c={i%2?'#e9d9b0':'#7fa7b5'} g={g} position={[i%2?.05:-.04,.06+i*.12,0]} rotation-y={[-.1,.16,-.2,.08][i]}/>)}<M geo={sph(.12)} c="#b8432f" position={[0,.5,0]} scale={[1,.35,1]}/></>;
const dumb:O=({g})=><group position-y={.36} rotation-y={.7}><M geo={cyl(.08,.08,1.1,14)} c="#8f8f88" g={g} rotation-z={Math.PI/2}/>{[-.5,-.34,.34,.5].map((x,i)=><M key={i} geo={cyl(i%3?.36:.27,i%3?.36:.27,.14,26)} c="#4a6b57" g={g} position-x={x} rotation-z={Math.PI/2}/>)}</group>;
const plate:O=({g})=><><M geo={cyl(.62,.42,.1,36)} c="#f3ead4" g={g} position-y={.06}/><M geo={sph(.38)} c="#d99a4e" g={g} position-y={.34} scale={[1,.62,1]}/><M geo={cyl(.4,.4,.08)} c="#6d8f45" g={g} position-y={.24}/><M geo={cyl(.37,.37,.12)} c="#7a4326" g={g} position-y={.17}/></>;
const phoneo:O=({g})=><><M geo={box(.75,.1,1.3,.05)} c="#34474e" g={g} position-y={.06} rotation-y={.2}/><M geo={sph(.22)} c="#c5402e" position={[.42,.35,-.45]}/><M geo={sph(.16)} c="#c5402e" position={[-.3,.28,-.2]}/></>;
const game:O=({g})=><group rotation-y={-.3}><M geo={box(1.15,.26,.62,.12)} c="#6b5a8e" g={g} position-y={.2}/><M geo={cyl(.1,.1,.14,16)} c="#2f2f2b" g={g} position={[-.3,.38,.03]}/><M geo={sph(.08)} c="#e3a83e" g={g} position={[.26,.36,.1]}/><M geo={sph(.08)} c="#b8432f" g={g} position={[.4,.36,-.05]}/></group>;
const chair:O=({g})=><><M geo={box(1.2,.34,.75,.12)} c="#8a9a5b" g={g} position={[0,.25,.05]}/><M geo={box(1.2,.62,.24,.1)} c="#8a9a5b" g={g} position={[0,.52,-.32]}/><M geo={box(.22,.46,.75,.09)} c="#76864b" g={g} position={[-.58,.34,.05]}/><M geo={box(.22,.46,.75,.09)} c="#76864b" g={g} position={[.58,.34,.05]}/></>;
const OBJ:O[]=[mug,laptop,car,bag,alarm,ball,mail,dumb,plate,phoneo,game,chair];

/* الشجرة: g من ٠ إلى ٣. بذرة، ثم ساق وورقتان، ثم شجرة، ثم ثمر */
const BL:[number,number,number,number][]=[[0,2.55,0,.95],[-.75,2.1,.2,.7],[.78,2.15,.05,.72],[.1,2.0,.72,.66],[-.15,2.05,-.7,.66],[-.42,2.95,.15,.62],[.5,2.95,-.12,.6]];
export const Tree:React.FC<{g:number,t:number,k?:number,leaf?:string,fruit?:string,seed?:string}>=({g,t,k=1,leaf='#6f9140',fruit='#e3a83e',seed='t'})=>{const a=pop(.15,.9,g),b=pop(1,1.9,g),w=Math.sin(t*1.3+random(seed)*6)*.025;const lv=useMemo(()=>Array.from({length:120},(_,i)=>{const q=BL[i%7],y=random(seed+i)*2-1,h=random(seed+'h'+i)*6.283,s=Math.sqrt(1-y*y),n=new THREE.Vector3(Math.cos(h)*s,y,Math.sin(h)*s);const m=new THREE.Matrix4();const qn=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,0,1),n);m.compose(new THREE.Vector3(q[0],q[1],q[2]).addScaledVector(n,q[3]*.97),qn,new THREE.Vector3(1,1,.32));return m}),[]);
const lg=G('leaf',()=>new THREE.SphereGeometry(.17,10,8));
return <group scale={k}>{a>0?<group scale={a} rotation-z={w}>{b<1?<group scale={1-ss(1.1,1.7,g)}><M geo={cyl(.05,.07,.7,12)} c="#7d9a4a" position-y={.35}/><M geo={sph(.3)} c={leaf} position={[-.28,.78,0]} scale={[1,.3,.55]} rotation-z={-.5}/><M geo={sph(.3)} c="#86a653" position={[.28,.84,0]} scale={[1,.3,.55]} rotation-z={.5}/></group>:null}
{b>0?<group scale={b}><M geo={cyl(.13,.24,1.9,14)} c="#8a5a35" position-y={.95}/><M geo={cyl(.07,.1,.9,10)} c="#8a5a35" position={[-.36,1.65,.08]} rotation-z={.75}/><M geo={cyl(.07,.1,.9,10)} c="#8a5a35" position={[.36,1.7,0]} rotation-z={-.75}/>{BL.map(([x,y,z,r],i)=>{const s=pop(1.25+i*.07,1.8+i*.07,g);return s>0?<M key={i} geo={sph(1)} c={i%3===1?'#7f9f4b':leaf} position={[x,y,z]} scale={r*s}/>:null})}
{g>1.9?<instancedMesh args={[lg,undefined as any,120]} castShadow receiveShadow scale={ss(1.9,2.3,g)} ref={(m:any)=>{if(m){lv.forEach((x,i)=>m.setMatrixAt(i,x));m.instanceMatrix.needsUpdate=true}}} position-y={(1-ss(1.9,2.3,g))*2.3} frustumCulled={false}><Clay c="#8db057"/></instancedMesh>:null}
{[[-.9,1.75,.75],[.75,1.7,.7],[.05,2.5,1.0],[-.45,2.75,.72],[.65,2.75,.55],[-1.35,2.2,.35],[1.4,2.3,.25],[.35,1.6,1.2]].map((p,i)=>{const s=pop(2.1+i*.09,2.5+i*.09,g);return s>0?<M key={'f'+i} geo={sph(.16)} c={fruit} position={p as any} scale={s} r={.5}/>:null})}</group>:null}</group>:null}</group>};

/* اللوح: ٩ صفوف في ٧ أعمدة. خمس وخمسون شغلا، ومكان واحد يفرغ */
const P=2.12,DAYS=[[0,1],[1,0],[0,-1],[-1,0],[1,1],[-1,-1],[1,-1]];
export const Tiles:React.FC<{t:number}>=({t})=>{const list=useMemo(()=>{const a:any[]=[];let n=0;for(let z=-5;z<=4;z++)for(let x=-4;x<=4;x++){a.push({x,z,o:OBJ[(n*5+(z+5)*2)%12],r:random('r'+n),q:random('q'+n)});n++}return a},[]);
const calm=ss(2.4,4.2,t);
return <>{list.map((b,i)=>{let x=b.x*P,z=b.z*P;const mid=b.z===0&&b.x>=0;if(mid)x+=P*ss(3.0+b.x*.05,4.2+b.x*.05,t)*1;// الصف الأوسط يفسح
const gone=b.x===0&&b.z>1?1-ss(37.3,37.9,t):1;const hop=Math.abs(Math.sin(t*(3.2+b.r*2.4)+b.q*9))*.34*(1-calm)*ss(0,.5,t),dist=Math.hypot(x,z),g=ss(0,1,(t-10.6)*2.3-dist*.55+1);
const d=DAYS.findIndex(q=>q[0]===(mid?b.x+1:b.x)&&q[1]===b.z),f0=d<0?99:32.4+d*.55,fl=ss(f0,f0+.55,t),lift=Math.sin(Math.PI*fl)*1.5,front=b.x===0&&b.z===1;const ob=front?1-ss(15.6,16.1,t):b.x===0&&(b.z===2||b.z===3)?1-ss(6.2,7,t)*(1-pop(31.6,32.3,t)):1;
return <group key={i} position={[x,hop-.35+lift,z]} rotation-x={front?0:-Math.PI*fl}><M geo={box(2,.7,2,.16)} c={d>=0&&fl>.5?'#a9bf74':['#efe6cf','#e9dfc6','#f2ead6'][i%3]} g={1}/>
{fl<.98&&ob*gone>.01?<group position-y={.35} rotation-y={(b.r-.5)*1.1} scale={ob*gone*1.08}><b.o g={g}/></group>:null}
{d>=0&&!front&&fl>.5?<group position-y={-.35} rotation-x={Math.PI}><Tree g={3*ss(f0+.35,f0+1.5,t)} t={t} k={.62+.1*(d%3)} seed={'d'+d} leaf={['#6f9140','#8a9a3f','#5f8a52','#7f9f4b'][d%4]} fruit={['#c8694a','#e3a83e','#b8432f'][d%3]}/></group>:null}
{front&&fl>0?<group position-y={.35}><Tree g={3*ss(f0+.35,f0+1.5,t)} t={t} k={.66} seed="fr" fruit="#c8694a"/></group>:null}</group>})}
{/* المكان الذي فرغ */}<group position={[0,-.35-.5*(1-ss(3.6,4.6,t)),0]}><M geo={box(2,.7,2,.16)} c="#a9bf74"/><M geo={cyl(.62,.72,.12,32)} c="#7a5136" position-y={.38}/></group>
<group position-y={.05}><Tree g={ss(7.6,8.6,t)+ss(9.6,11.2,t)+ss(11.8,13.4,t)} t={t} k={1.12}/></group>{t>5.2&&t<8.2?<M geo={sph(.17)} c="#8b5a22" position={[0,mix(7,.12,Math.min(1,((t-5.9)/.9)**2*(t>5.9?1:0))),0]} scale={[1,1.25,1]}/>:null}</>};

const W=2.32,H=5.02;
export const Phone:React.FC<{a:THREE.Texture,b?:THREE.Texture,u?:number,c?:string}>=({a,b,u=0,c='#2f3b34'})=>{const body=useMemo(()=>{const g=new THREE.ExtrudeGeometry(rr(W+.1,H+.1,.4),{depth:.2,bevelEnabled:true,bevelSize:.06,bevelThickness:.06,bevelSegments:5,curveSegments:16});g.translate(0,0,-.1);return g},[]),scr=useMemo(()=>{const g=new THREE.ShapeGeometry(rr(W,H,.35),16),p=g.attributes.position,v=g.attributes.uv;for(let i=0;i<p.count;i++)v.setXY(i,p.getX(i)/W+.5,p.getY(i)/H+.5);return g},[]);
return <group><mesh geometry={body} castShadow><Clay c={c} r={.45}/></mesh><mesh geometry={scr} position-z={.164}><meshBasicMaterial map={a} toneMapped={false}/></mesh>{b&&u>0?<mesh geometry={scr} position-z={.168}><meshBasicMaterial map={b} toneMapped={false} transparent opacity={u}/></mesh>:null}</group>};
// اللوحة تخرج من الشاشة بإطارها
export const Frame:React.FC<{m:THREE.Texture}>=({m})=><group><M geo={box(2.75,2.75,.16,.07)} c="#8a5a35"/><mesh position-z={.09}><planeGeometry args={[2.45,2.45]}/><meshBasicMaterial map={m} toneMapped={false}/></mesh></group>;
/* الضوء: شمس من ست نقاط متقاربة فتلين الظلال، وسماء من أربع جهات. n=1 ليل */
export const Light:React.FC<{n:number,c:number[]}>=({n,c})=>{const sun=useMemo(()=>[...Array(5)].map((_,i)=>[Math.cos(i*2.4)*Math.sqrt(i/5)*2.2,Math.sin(i*2.4)*Math.sqrt(i/5)*2.2]),[]);const S=(p:number[],I:number,col:string,k:any)=><directionalLight key={k} position={[c[0]+p[0],p[1],c[2]+p[2]]} intensity={I} color={col} castShadow shadow-mapSize={[1024,1024]} shadow-camera-left={-13} shadow-camera-right={13} shadow-camera-top={13} shadow-camera-bottom={-13} shadow-camera-far={60} shadow-bias={-.0008} shadow-normalBias={.03} ref={(l:any)=>{if(l){l.target.position.set(c[0],0,c[2]);l.target.updateMatrixWorld()}}}/>;
const col=new THREE.Color('#fff0d2').lerp(new THREE.Color('#7f9ad6'),n).getStyle();return <><hemisphereLight args={[new THREE.Color('#fffaf0').lerp(new THREE.Color('#33466f'),n),new THREE.Color('#d9c9a2').lerp(new THREE.Color('#161d33'),n),mix(1.25,.5,n)]}/>{sun.map((s,i)=>S([-9+s[0],15,8+s[1]],mix(.46,.09,n),col,i))}{[[14,16,-2],[1,17,-13],[-3,18,15]].map((p,i)=>S(p,mix(.24,.05,n),'#ffffff','k'+i))}</>};

/* حركة في الهواء: أوراق تدور حول الشجرة، ودفعات صلصال تتطاير من الهاتف عند كل ميزة */
const LC=['#8db057','#6f9140','#e3a83e','#c8694a','#4d86a8'];
export const Swirl:React.FC<{t:number,o:number}>=({t,o})=><>{o>.01?[...Array(34)].map((_,i)=>{const r=random('w'+i),s=1.1+r*.9,h=i*2.4+t*s,R=2.6+3.6*random('r'+i),y=.6+((random('y'+i)*7+t*(.5+r*.7))%7);return <M key={i} geo={sph(.15)} c={LC[i%5]} position={[Math.cos(h)*R,y,2.3-Math.abs(Math.sin(h))*R*.8]} rotation={[t*2+i,t*1.6*s,i]} scale={[o*(.7+r*.6),o*.22,o*.5]}/>}):null}</>;
export const Burst:React.FC<{l:number,p:number[],n?:number,id:string}>=({l,p,n=26,id})=><>{l>0&&l<1.3?[...Array(n)].map((_,i)=>{const h=random(id+i)*6.283,v=2.6+3.4*random(id+'v'+i),s=(1-ss(.75,1.3,l))*(.6+.9*random(id+'s'+i));return <M key={i} geo={i%3?sph(.13):box(.24,.24,.24,.05)} c={LC[i%5]} position={[p[0]+Math.cos(h)*(1.1+v*l*.8),p[1]+Math.sin(h)*(1.6+v*l*.6)+1.6*l-3.4*l*l,p[2]-.7-.8*l*random(id+'z'+i)]} rotation={[l*7+i,l*5,i]} scale={s}/>}):null}</>;
