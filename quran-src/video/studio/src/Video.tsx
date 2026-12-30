import React,{useEffect,useState} from 'react';
import * as THREE from 'three';
import {AbsoluteFill,Img,continueRender,delayRender,cancelRender,staticFile,useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import sb from '../storyboard.json';
import {Cam,Key,Words,mix,pop,ss,useT} from './kit';
import {Burst,Frame,Light,Phone,Swirl,Tiles} from './world';
const S=sb.scenes as any[],at=(n:number)=>S.slice(0,n-1).reduce((a,s)=>a+s.duration,0),S2=at(2),S3=at(3),S4=at(4),S5=at(5),END=S5+S[4].duration,B:number[]=S[2].beats.map((b:any)=>S3+b.at);
// زمن العالم أسرع من زمن المقطع: [زمن المقطع، زمن العالم]
const WT=[[0,.9],[1.5,3.9],[2.9,5.9],[4,7.3],[4.5,8.3],[7.3,13.5],[8,15.6],[16.7,31.4],[17.2,32.4],[19.7,37.4],[25,42]];
const wt=(t:number)=>{let i=0;while(i<WT.length-2&&t>WT[i+1][0])i++;const [a,x]=WT[i],[b,y]=WT[i+1];return x+(y-x)*(t-a)/(b-a)};
const K:Key[]=[[0,[5,21,8],[0,0,-1],40],[1.7,[-1.6,14,11],[0,0,-1.2],38],[3.2,[.6,6.2,8.6],[0,.6,0],40],[4.3,[3.8,3,7.4],[0,1.3,0],40],[6.3,[-3.6,4.4,10],[0,2.85,0],38],[7.7,[2.6,4.8,12.6],[0,3.2,.6],37],[8.5,[-.9,4.6,14.9],[0,3.75,1.5],36],[10,[.8,4.4,14.1],[0,3.75,1.5],36],[10.6,[-1.7,4.7,14.8],[0,3.75,1.5],36],[12.1,[-.5,4.5,14.4],[0,3.75,1.5],36],[12.7,[1.4,4.2,14.6],[0,3.75,1.5],35],[14.1,[.3,4.5,14.5],[0,3.7,1.5],35],[14.8,[-1.5,3.9,14.9],[0,3.8,1.5],36],[16.5,[-.4,4.5,14.3],[0,3.75,1.5],36],[17.5,[4.4,14.5,14.5],[0,.4,-1.4],38],[19.7,[-3.4,16.5,14],[0,.2,-1.3],38],[20.7,[-1.1,5,15.6],[0,3.65,1.5],36],[25,[1.1,4.6,14.6],[0,3.65,1.5],36]];
// شاشات الهاتف: تسجيل حي، ٣٠ إطارا في الثانية. يحمل كل مشهد إطاراته وحدها
const LIVE5=276,name=(f:number)=>`live/${String(f).padStart(4,'0')}.jpg`,liveAt=(t:number)=>Math.max(0,Math.min(428,t>=S5?LIVE5+Math.round((t-S5)*30):Math.min(LIVE5-1,Math.round((t-S3)*30))));
const useLive=(t:number)=>{const k=t>=S5?5:t>=S4-1/60&&t<S5?4:t>=S3?3:1;const [m,set]=useState<{k:number,m:Record<string,THREE.Texture>}|null>(null);
useEffect(()=>{const h=delayRender('لقطات '+k,{timeoutInMilliseconds:170000}),L=new THREE.TextureLoader(),n=[...(k===3?[...Array(LIVE5)].map((_,i)=>name(i)):k===5?[...Array(429-LIVE5)].map((_,i)=>name(i+LIVE5)):[name(LIVE5-1)]),...S[2].assets];let off=false;
Promise.all(n.map(x=>L.loadAsync(staticFile(x)))).then(a=>{if(off)return continueRender(h);const o:any={};a.forEach((x,i)=>{x.colorSpace=THREE.SRGBColorSpace;x.anisotropy=8;o[n[i]]=x});set({k,m:o});/* يُنتظر حتى يُرسم العالم فعلا، وإلا التُقط إطار فارغ */const w=()=>document.querySelector('canvas')?requestAnimationFrame(()=>requestAnimationFrame(()=>continueRender(h))):setTimeout(w,20);w()}).catch(cancelRender);return()=>{off=true}},[k]);return m&&m.k===k?m.m:null};
let last:THREE.Texture|null=null;
const night=(t:number)=>ss(B[3]+1.05,B[3]+1.6,t)*(1-ss(S4-.15,S4+.45,t));
const World:React.FC<{t:number}>=({t})=>{const tx=useLive(t);if(!tx)return null;const w=wt(t),n=night(t),bg=new THREE.Color('#f3eedd').lerp(new THREE.Color('#1a2340'),n);
const scr=tx[name(liveAt(t))]??tx[name(LIVE5-1)];if(last&&last!==scr)last.dispose();last=scr;
const i=B.reduce((a,b,k)=>t>=b?k:a,0),l=t-B[i],R=[-.2,.24,-.16,.2],spin=t<S5?(i===0?mix(-2*Math.PI+.4,R[0],pop(S3-.05,S3+.75,t)):mix(R[i-1]+(i%2?-2:2)*Math.PI*0,R[i]+(i===2?0:(i%2?1:-1)*2*Math.PI),pop(B[i]-.02,B[i]+.62,t))):mix(-4*Math.PI+.5,-.1,pop(S5+.05,S5+1.15,t));
const bob=Math.sin(t*2.1)*.09,punch=i===2&&t<S4?.02*ss(.5,1.5,l):0,tap=t>S5?-.035*ss(S5+3.1,S5+3.2,t)*(1-ss(S5+3.2,S5+3.45,t)):0;
const up=t<S5?pop(S3-.15,S3+.55,t)*(1-ss(S4-.3,S4+.2,t)):pop(S5+.05,S5+.9,t),fin=t>=S5,fr=(k:number)=>pop(B[1]+.35+k*.14,B[1]+.95+k*.14,t)*(1-ss(B[2]-.35,B[2]-.05,t));
return <ThreeCanvas width={sb.width} height={sb.height} dpr={.75} shadows="percentage" gl={{antialias:true,toneMapping:THREE.NoToneMapping}} style={{background:bg.getStyle()}}><color attach="background" args={[bg]}/><fog attach="fog" args={[bg,24,58]}/><Cam k={K} t={t}/><Light n={n} c={[0,0,-.5]}/>
<mesh rotation-x={-Math.PI/2} position-y={-.72} receiveShadow><planeGeometry args={[200,200]}/><meshStandardMaterial color="#e9e0c8" roughness={1}/></mesh><Tiles t={w}/>
<Swirl t={t} o={ss(5,6.4,t)*(1-ss(S4,S4+.5,t))+ss(S5+.4,S5+1.2,t)}/>
{up>0?<><group position={[Math.sin(t*1.3)*.07,mix(-3.4,fin?3.12:2.95,up)+bob,3.4]} rotation={[Math.sin(t*1.7)*.025,spin+Math.sin(t*1.1)*.05,Math.sin(t*1.5)*.02]} scale={(fin?.84:.96)+punch+tap}><Phone a={scr}/></group>
{[[1.12,4.75,.44,-.3],[-1.2,3.35,.46,.3],[1.08,1.75,.42,-.25]].map(([x,y,s,r],k)=>{const f=fr(k);return f>0?<group key={k} position={[mix(0,x,f),mix(3,y,f)+Math.sin(t*2.4+k*2)*.07,mix(3.7,4.7+k*.15,f)]} rotation={[0,mix(3,r,f),.05*(k-1)]} scale={f*s}><Frame m={tx[S[2].assets[k]]}/></group>:null})}</>:null}
{[S3+.15,B[1]+.2,B[2]+.2,B[3]+1.1,S5+.55,S5+3.2].map((b,k)=><Burst key={k} id={'b'+k} l={t-b} p={[0,2.9,3.4]} n={k===4?40:26}/>)}
{n>0?[...Array(26)].map((_,k)=>{const h=k*2.399,q=6+k*.9;return <mesh key={k} position={[Math.cos(h)*q*1.1,7+((k*7)%11)*1.0,-14-(k%5)]}><sphereGeometry args={[.05+.03*(k%3),8,6]}/><meshBasicMaterial color="#ffe9b0" transparent opacity={n*(.6+.4*Math.sin(t*5+k))} fog={false}/></mesh>}):null}
{n>0?<mesh position={[4.3,mix(5,10.2,n),-14]}><sphereGeometry args={[1.05,32,24]}/><meshBasicMaterial color="#ffeec2" transparent opacity={n} fog={false}/></mesh>:null}</ThreeCanvas>};
export const Video:React.FC=()=>{useVideoConfig();const t=useT();const [h]=useState(()=>delayRender('الخطوط')),[ok,set]=useState(false);
useEffect(()=>{Promise.all(['KU','UI','PX'].map(n=>new FontFace(n,`url(${staticFile(n+'.woff2')})`,n==='PX'?{}:{weight:'400 700'}).load().then(x=>(document.fonts as any).add(x)))).then(()=>{set(true);continueRender(h)}).catch(cancelRender)},[]);if(!ok)return null;
const [s1,s2,s3,s4,s5]=S,nt=night(t),veil=Math.max(ss(.1,.5,t)*(1-ss(3.5,4,t)),ss(S4+.1,S4+.5,t)*(1-ss(S5-.1,S5+.4,t))),u=pop(S5+2.1,S5+2.6,t);
return <AbsoluteFill style={{background:'#f3eedd'}}><World t={t}/><AbsoluteFill style={{opacity:veil,background:'linear-gradient(#f3eedd 0,#f3eeddf2 22%,#f3eedd00 41%)'}}/>
<Words text={s1.text} at={.45} out={3.6} style={{top:210}}/><Words text={s2.text} at={S2+.55} out={S3-.35} style={{top:190}}/><Words text={s2.sub} at={S2+1.9} out={S3-.35} style={{top:490,fontSize:58,fontWeight:400,color:'#9a4a2f'}}/>
{B.map((b,k)=>t>=b-.1&&t<(B[k+1]??S4)+.05?<Words key={k} text={s3.beats[k].label} at={b+.1} out={(B[k+1]??S4)-.3} style={{top:190,fontSize:96,...(k===3?{color:nt>.5?'#f6eedb':'#2b3a24'}:{})}}/>:null)}
<Words text={s4.text} at={S4+.3} out={S5-.25} style={{top:200}}/><Words text={s4.sub} at={S4+1.2} out={S5-.25} style={{top:490,fontSize:58,fontWeight:400,color:'#9a4a2f'}}/>
{t>S5-.2?<><Words text={s5.text} at={S5+.65} style={{top:110,fontSize:100}}/><Words text={s5.sub} at={S5+2.3} style={{top:385,fontSize:92,color:'#9a4a2f'}}/>
<div style={{position:'absolute',top:1752,insetInline:60,textAlign:'center',opacity:Math.min(1,u),transform:`translateY(${mix(50,0,u)}px)`}}><div dir="ltr" style={{display:'inline-block',padding:'22px 30px',borderRadius:24,background:'#4d6a43',color:'#fff',font:'500 34px PX',boxShadow:'0 12px 30px #2b3a2440'}}>{sb.url}</div></div></>:null}
<AbsoluteFill style={{background:'#f6f2e3',opacity:1-ss(0,.2,t)}}/></AbsoluteFill>};
