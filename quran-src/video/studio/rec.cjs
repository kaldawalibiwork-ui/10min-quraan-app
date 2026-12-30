/* rec.js زمن.js مجلد_الخرج: يسجل التطبيق الحقيقي إطارًا بإطار حسب جدول أحداث */
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');(async()=>{const [tl,out,only]=process.argv.slice(2);const Q=require(path.resolve(tl));fs.mkdirSync(out,{recursive:true});
const R=process.env.APP||'/home/user/10min-quraan-app/',html=fs.readFileSync(R+'quran.html','utf8').replace(/<meta http-equiv="Content-Security-Policy"[^>]*>/,'').replace(/applyMode\(\);draw\(\);\n\}\n<\/script>/,m=>'window.__e=s=>eval(s);'+m);
const srv=http.createServer((q,r)=>{try{if(q.url==='/'){r.setHeader('content-type','text/html; charset=utf-8');return r.end(html)}r.setHeader('content-type','image/webp');r.end(fs.readFileSync(R+q.url.slice(1)))}catch(e){r.statusCode=404;r.end()}}).listen(0);await new Promise(r=>srv.once('listening',r));
const b=await chromium.launch(),c=await b.newContext({viewport:{width:Q.w,height:Q.h},deviceScaleFactor:Q.dpr,reducedMotion:'reduce'}),g=await c.newPage();g.on('pageerror',e=>process.stderr.write(e.message+'\n'));
await g.goto('http://localhost:'+srv.address().port+'/');await g.addStyleTag({content:fs.readFileSync(R+'mobile/app.css','utf8').replace(/:root\{[^}]*\}/,`:root{--st:${Q.st}px;--sb:${Q.sb}px;--sn:${Q.sn??Q.sb}px}`)+'*{animation:none!important;transition:none!important}#up{display:none!important}::-webkit-scrollbar{display:none}#zs{position:fixed;inset:0;z-index:99999;pointer-events:none;overflow:hidden}#zs .zsb{position:absolute;inset:0 0 auto;height:44px;display:flex;justify-content:space-between;align-items:center;padding:4px 30px 0;font:700 16px UI,sans-serif;direction:ltr}#zs img{position:absolute;inset:0;width:100%;height:100%}#zs i{position:absolute;border-radius:50%;background:rgba(255,255,255,.55);box-shadow:0 0 0 2px rgba(60,70,40,.25);transform:translate(-50%,-50%)}#zk{position:absolute;inset:0;background:#0b0f0c}'});
await g.evaluate(()=>{const z=document.createElement('div');z.id='zs';document.documentElement.append(z)});
const E=s=>g.evaluate(s=>__e(s),s),A={E,g,open:(id,st,k)=>E(`ses=null;open(L.findIndex(l=>l.id==='${id}'));ses.rn=0;ses.step=${st};ses.c=${k};draw();scrollTo(0,0);0`),tab:t=>E(`tab='${t}';ses=null;draw();scrollTo(0,0);0`),mode:m=>E(`S.mode='${m}';applyMode();0`)};
await E("S.seen=true;S.min=10;S.mode='day';applyMode();0").catch(()=>{});await Q.init?.(A);
const ev=[...Q.ev].sort((a,b)=>a[0]-b[0]);let i=0,ov=null,tap=null,sc=null;const N=Math.round(Q.dur*Q.fps),ss=u=>(u=Math.max(0,Math.min(1,u)),u*u*(3-2*u));
for(let f=0;f<N;f++){const t=f/Q.fps;
 while(i<ev.length&&ev[i][0]<=t+1e-6){const [t0,k,a,o={}]=ev[i++];
  if(k==='go'){const im=(await g.screenshot({type:'jpeg',quality:92,style:'#zs{display:none}'})).toString('base64');ov={im,t0,d:o.d||.42,k:o.k||'slide'};sc=null;await a(A);await g.evaluate(()=>document.fonts.ready)}
  if(k==='do')await a(A);
  if(k==='tap'){const p=typeof a==='string'?await g.evaluate(([s,n])=>{const b=document.querySelectorAll(s)[n].getBoundingClientRect();return[b.x+b.width/2,b.y+b.height/2]},[a,o.n||0]):a;tap={p,t0}}
  if(k==='scroll'){const y0=await g.evaluate(()=>scrollY),y1=typeof a==='string'?await g.evaluate(([s,d])=>{const e=[...document.querySelectorAll(s)][d.n||0];return e.getBoundingClientRect().top+scrollY-(d.off||120)},[a,o]):a;sc={y0,y1,t0,d:o.d||1.2}}}
 const S=Q.over?.(t)||{};
 await g.evaluate(({sc,ov,tap,S})=>{if(sc!==null)scrollTo(0,sc);const z=document.getElementById('zs');let h='';
  if(ov){const u=ov.u;if(!window.__ov||window.__ov!==ov.t0){window.__ov=ov.t0;window.__im='data:image/jpeg;base64,'+ov.im}h+=`<img src="${window.__im}" style="${ov.k==='fade'?`opacity:${1-u}`:`transform:translateX(${u*100}%);box-shadow:0 0 40px rgba(0,0,0,${.35*(1-u)})`}">`}
  if(tap)h+=`<i style="left:${tap.p[0]}px;top:${tap.p[1]}px;width:${tap.r}px;height:${tap.r}px;opacity:${tap.o}"></i>`;
  const bg=S.ink||(document.querySelector('.hero')&&scrollY<200?'#fff':getComputedStyle(document.body).color);
  h+=`<div class="zsb" style="color:${bg}"><span>${S.clock||'5:12'}</span><svg width="64" height="16" viewBox="0 0 64 16" fill="currentColor"><rect x="0" y="9" width="3" height="5" rx="1"/><rect x="5" y="6" width="3" height="8" rx="1"/><rect x="10" y="3" width="3" height="11" rx="1"/><rect x="15" y="0" width="3" height="14" rx="1"/><rect x="33" y="1.500" width="25" height="12" rx="3.500" fill="none" stroke="currentColor" stroke-width="1.500"/><rect x="35.500" y="4" width="17" height="7" rx="1.500"/><rect x="60" y="5" width="2" height="5" rx="1"/></svg></div>`;
  h+=S.html||'';if(S.k)h+=`<div id="zk" style="opacity:${S.k}"></div>`;z.innerHTML=h},{sc:sc?sc.y0+(sc.y1-sc.y0)*ss((t-sc.t0)/sc.d):null,ov:ov&&t-ov.t0<ov.d?{...ov,im:f&&ov.sent?'':(ov.sent=1,ov.im),u:ss((t-ov.t0)/ov.d)}:(ov=null),tap:tap&&t-tap.t0<.6?{p:tap.p,r:34+44*ss((t-tap.t0)/.5),o:t-tap.t0<.12?.9:.9*(1-ss((t-tap.t0-.12)/.45))}:(tap=null),S});
 if(sc&&t>sc.t0+sc.d)sc=null;
 if(!only||f%+only===0)await g.screenshot({path:`${out}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:94})}
await b.close();srv.close()})().catch(e=>{process.stderr.write(String(e)+'\n');process.exit(1)})
