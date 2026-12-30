import React,{useEffect,useState} from 'react';
import * as THREE from 'three';
import {AbsoluteFill,Img,continueRender,delayRender,cancelRender,staticFile,useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import sb from '../storyboard.json';
import {Cam,Key,Words,mix,pop,ss,useT,useTex} from './kit';
import {Frame,Light,Phone,Tiles} from './world';
const at=(n:number)=>sb.scenes.slice(0,n-1).reduce((a,s)=>a+s.duration,0),S3=at(3),S4=at(4),S5=at(5),B=(sb.scenes[2] as any).beats.map((b:any)=>S3+b.at);
const K:Key[]=[[0,[1.2,20,11.5],[0,0,-1.2],38],[3.2,[0,18,12],[0,0,-1.4],38],[6.6,[1.6,7.2,9.6],[0,1.7,0],38],[11,[3.4,4.6,10.4],[0,2.75,0],38],[15.4,[-2.2,4.4,11.8],[0,3.1,0],38],[17,[0,4.6,15.2],[0,3.75,1.5],36],[30.6,[.5,4.5,14.6],[0,3.75,1.5],36],[34.6,[2.6,15.5,15.5],[0,.6,-1.6],38],[38.6,[0,22,13],[0,0,-1],38],[45,[0,24,12],[0,0,-1],38]];
const World:React.FC<{t:number}>=({t})=>{const tx=useTex(sb.scenes[2].assets);if(!tx)return null;
const n=ss(B[3]+.9,B[3]+1.7,t)*(1-ss(B[4]-.35,B[4]+.35,t)),bg=new THREE.Color('#f3eedd').lerp(new THREE.Color('#1a2340'),n);
const up=pop(16,16.9,t)*(1-ss(31,31.7,t)),two=ss(B[4],B[4]+.7,t),i=B.reduce((a:number,b:number,k:number)=>t>=b?k:a,0),l=t-B[i];
const A=[['s2.jpg'],['s0.jpg'],['s4.jpg','s5.jpg'],['s7.jpg','s6.jpg'],['s5.jpg']],cur=A[i],prev=A[Math.max(0,i-1)];const inn=ss(.05,.4,l);let a=tx[cur[0]],b:any,u=0;if(i&&inn<1){a=tx[prev[prev.length-1]];b=tx[cur[0]];u=inn}else if(cur[1]){b=tx[cur[1]];u=ss(i===3?1.1:1.0,i===3?1.6:1.3,l)}
const ry=[-.2,.24,-.12,.14,0][i],r0=i?[-.2,.24,-.12,.14,0][i-1]:-1.4,rot=mix(r0,ry,ss(0,.7,l))+Math.sin(t*.8)*.03,bump=i===2?.07*ss(1,1.3,l):0,fr=pop(B[1]+.35,B[1]+1.05,t)*(1-ss(B[2]-.4,B[2]-.05,t));
return <ThreeCanvas width={sb.width} height={sb.height} dpr={.75} shadows="percentage" gl={{antialias:true,toneMapping:THREE.NoToneMapping}} style={{background:bg.getStyle()}}><color attach="background" args={[bg]}/><fog attach="fog" args={[bg,24,58]}/><Cam k={K} t={t}/><Light n={n} c={[0,0,-.5]}/>
<mesh rotation-x={-Math.PI/2} position-y={-.72} receiveShadow><planeGeometry args={[200,200]}/><meshStandardMaterial color="#e9e0c8" roughness={1}/></mesh><Tiles t={t}/>
{up>0?<><group position={[mix(0,-.8,two),mix(-3.2,mix(2.95,2.6,two),up),3.4]} rotation-y={mix(rot,.16,two)} scale={mix(.98+bump,.76,two)}><Phone a={a} b={b} u={u}/></group>
{two>0?<group position={[1.18,mix(-3,1.9,two*up),3.9]} rotation-y={-.18} scale={.56}><Phone a={tx['s0.jpg']} c="#c8694a"/></group>:null}
{fr>0?<group position={[mix(0,.12,fr),mix(3.4,3.0,fr),mix(3.6,6.2,fr)]} rotation={[-.04,mix(.6,-.16,fr),.03*fr]} scale={fr*.82}><Frame m={tx['art.jpg']}/></group>:null}</>:null}
{n>0?[...Array(26)].map((_,k)=>{const h=k*2.399,q=6+k*.9;return <mesh key={k} position={[Math.cos(h)*q*1.1,7+((k*7)%11)*1.0,-14-(k%5)]}><sphereGeometry args={[.05+.03*(k%3),8,6]}/><meshBasicMaterial color="#ffe9b0" transparent opacity={n*(.6+.4*Math.sin(t*3+k))} fog={false}/></mesh>}):null}
{n>0?<mesh position={[4.3,mix(6,10.2,n),-14]}><sphereGeometry args={[1.05,32,24]}/><meshBasicMaterial color="#ffeec2" transparent opacity={n} fog={false}/></mesh>:null}</ThreeCanvas>};
export const Video:React.FC=()=>{const {fps,durationInFrames:N}=useVideoConfig(),t=useT();const [h]=useState(()=>delayRender('الخطوط')),[ok,set]=useState(false);
useEffect(()=>{Promise.all(['KU','UI','PX'].map(n=>new FontFace(n,`url(${staticFile(n+'.woff2')})`,n==='PX'?{}:{weight:'400 700'}).load().then(x=>(document.fonts as any).add(x)))).then(()=>{set(true);continueRender(h)}).catch(cancelRender)},[]);if(!ok)return null;
const [s1,s2,s3,s4,s5]=sb.scenes as any[],pg=ss(S5+.2,S5+1.2,t),nt=ss(B[3]+.9,B[3]+1.7,t)*(1-ss(B[4]-.35,B[4]+.1,t));const veil=Math.max(ss(2.6,3.2,t)*(1-ss(7.2,7.9,t)),ss(S4+.9,S4+1.5,t)*(1-ss(S5,S5+.5,t)));const lg=pop(S5+1,S5+1.7,t);
return <AbsoluteFill style={{background:'#f3eedd'}}><World t={t}/><AbsoluteFill style={{opacity:veil,background:'linear-gradient(#f3eedd 0,#f3eeddf2 22%,#f3eedd00 41%)'}}/>
<Words text={s1.text} at={2.9} out={7.3} style={{top:210}}/><Words text={s2.text} at={9.3} out={15.4} style={{top:190}}/><Words text={s2.sub} at={12.2} out={15.4} style={{top:490,fontSize:58,fontWeight:400,color:'#9a4a2f'}}/>
{B.map((b:number,k:number)=>t>=b-.1&&t<(B[k+1]??S4)+.05?<Words key={k} text={s3.beats[k].label} at={b} out={(B[k+1]??S4)-.4} style={{top:190,fontSize:96,...(k===3?{color:nt>.5?'#f6eedb':'#2b3a24'}:{})}}/>:null)}
<Words text={s4.text} at={S4+1.1} out={S5-.1} style={{top:200}}/>
{pg>0?<><div style={{position:'absolute',inset:`${mix(960,270,pg)}px ${mix(540,70,pg)}px ${mix(960,430,pg)}px`,borderRadius:mix(500,70,pg),background:'#f6f2e3',boxShadow:'0 30px 90px #4a3a1a55'}}/>
<Img src={staticFile('brand.png')} style={{position:'absolute',width:430,left:325,top:350,opacity:Math.min(1,lg),transform:`scale(${lg})`}}/><Words text={s5.text} at={S5+1.4} style={{top:845,insetInline:130}}/>
<div style={{position:'absolute',top:1240,insetInline:90,textAlign:'center',opacity:ss(S5+2.7,S5+3.3,t),transform:`translateY(${mix(24,0,ss(S5+2.7,S5+3.3,t))}px)`}}><div dir="ltr" style={{display:'inline-block',padding:'22px 28px',borderRadius:22,background:'#4d6a43',color:'#fff',font:'500 32px PX'}}>{sb.url}</div></div></>:null}
<AbsoluteFill style={{background:'#f6f2e3',opacity:1-ss(0,.35,t)}}/></AbsoluteFill>};
