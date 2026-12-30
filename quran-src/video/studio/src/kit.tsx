// أدوات مشتركة: تحريك، وكاميرا، وخامات، وكتابة
import React,{useLayoutEffect,useRef,useState,useEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {delayRender,continueRender,cancelRender,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';
import gsap from 'gsap';
export const ss=(a:number,b:number,x:number)=>{const u=Math.min(1,Math.max(0,(x-a)/(b-a)));return u*u*(3-2*u)};
export const mix=(a:number,b:number,u:number)=>a+(b-a)*u;
// ظهور بارتداد خفيف، من دوال GSAP نفسها
const bk=gsap.parseEase('back.out(1.9)'),io=gsap.parseEase('power2.inOut');
export const pop=(a:number,b:number,x:number)=>x<=a?0:x>=b?1:bk((x-a)/(b-a));
export const useT=()=>useCurrentFrame()/useVideoConfig().fps;
export const rr=(w:number,h:number,r:number)=>{const s=new THREE.Shape(),x=w/2,y=h/2;s.moveTo(-x+r,-y);s.lineTo(x-r,-y);s.absarc(x-r,-y+r,r,-Math.PI/2,0,false);s.lineTo(x,y-r);s.absarc(x-r,y-r,r,0,Math.PI/2,false);s.lineTo(-x+r,y);s.absarc(-x+r,y-r,r,Math.PI/2,Math.PI,false);s.lineTo(-x,-y+r);s.absarc(-x+r,-y+r,r,Math.PI,Math.PI*1.5,false);return s};
// مسار كاميرا متصل: [زمن، موضع، نظر، زاوية]
export type Key=[number,number[],number[],number];
export const Cam:React.FC<{k:Key[],t:number}>=({k,t})=>{const c=useThree(s=>s.camera) as THREE.PerspectiveCamera;let i=0;while(i<k.length-2&&t>k[i+1][0])i++;const a=k[i],b=k[i+1],u=io(Math.min(1,Math.max(0,(t-a[0])/(b[0]-a[0])))),L=(x:number[],y:number[])=>x.map((v,j)=>mix(v,y[j],u)) as [number,number,number];
c.position.set(...L(a[1],b[1]));c.position.x+=Math.sin(t*.55)*.12;c.position.y+=Math.sin(t*.4)*.08;c.fov=mix(a[3],b[3],u);c.near=.5;c.far=140;c.lookAt(...L(a[2],b[2]));c.updateProjectionMatrix();return null};
export const useTex=(names:string[])=>{const [t,set]=useState<Record<string,THREE.Texture>|null>(null);const [h]=useState(()=>delayRender('لقطات'));useEffect(()=>{const L=new THREE.TextureLoader();Promise.all(names.map(n=>L.loadAsync(staticFile(n)))).then(a=>{const o:any={};a.forEach((x,i)=>{x.colorSpace=THREE.SRGBColorSpace;x.anisotropy=8;o[names[i]]=x});set(o);continueRender(h)}).catch(cancelRender)},[]);return t};
// الكتابة: كلمة كلمة، ولا تُفصل حروف العربية أبدا
export const Words:React.FC<{text:string,at:number,out?:number,style?:React.CSSProperties}>=({text,at,out,style})=>{const t=useT(),el=useRef<HTMLDivElement>(null),tl=useRef<any>(null);
useLayoutEffect(()=>{const q=el.current!.querySelectorAll('span');const x=gsap.timeline({paused:true});x.fromTo(q,{yPercent:55,opacity:0,scale:.86},{yPercent:0,opacity:1,scale:1,duration:.6,stagger:.13,ease:'back.out(1.6)'},at);if(out)x.to(el.current,{opacity:0,y:-26,duration:.35,ease:'power2.in'},out);tl.current=x;return()=>{x.kill()}},[]);
useLayoutEffect(()=>{tl.current.time(t)});
return <div ref={el} dir="rtl" lang="ar" style={{position:'absolute',insetInline:80,textAlign:'center',textWrap:'balance',fontFamily:'KU',fontWeight:700,color:'#2b3a24',fontSize:108,lineHeight:1.32,...style}}>{text.split(' ').map((w,i)=><React.Fragment key={i}><span style={{display:'inline-block'}}>{w}</span>{' '}</React.Fragment>)}</div>};
