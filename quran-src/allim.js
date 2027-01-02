/* ——— علّمه: درس قرآني صغير يُرسم صورةً ويُشارك، أو سؤالًا ثم جوابًا. النصوص من dars.txt ——— */
const FA=/*FAIDA*/[];
const FK={Q:['صحّح فهمك','كلمات تُفهم خطأ'],T:['رتّلها صحيحة','رتّلها صحيحة'],S:['سؤال في آية','أسئلة'],D:['موقف وآية','مواقف'],M:['خريطة سورة','خرائط السور'],H:['حديث وعمل','أحاديث']};
let FI={k:'',i:-1,f:null,c:0,msg:'',p:0};
const fL=x=>x.s&&L.find(l=>l.s===x.s&&x.a<=l.b&&(x.b||x.a)>=l.a),fPool=()=>FA.map((x,i)=>i).filter(i=>!FI.k||(FI.k==='me'?fL(FA[i])&&S.done[fL(FA[i]).id]:FA[i].k===FI.k));
const fDay=()=>{const p=fPool();return p[((dnum(day())*37)%p.length+p.length)%p.length]};
const fCur=()=>{if(!fPool().length)FI.k='';if(!fPool().includes(FI.i))FI.i=fDay();return FA[FI.i]};
const fOf=l=>FA.findIndex(x=>x.s===l.s&&x.a<=l.b&&(x.b||x.a)>=l.a);
const FSN={"2":"البقرة","3":"آل عمران","4":"النساء","5":"المائدة","7":"الأعراف","9":"التوبة","11":"هود","12":"يوسف","15":"الحجر","17":"الإسراء","18":"الكهف","19":"مريم","20":"طه","21":"الأنبياء","22":"الحج","24":"النور","28":"القصص","31":"لقمان","35":"فاطر","37":"الصافات","39":"الزمر","41":"فصلت","43":"الزخرف","49":"الحجرات"},fSn=s=>FSN[s]||sname(s);
const fSrc=x=>x.k==='H'?`${BK[x.r[0]][0]} ${ar(x.r.slice(1))}`:x.k==='M'?(x.s===113?'سورتا الفلق والناس':x.t):`سورة ${fSn(x.s)}، ${x.b?`${x.b-x.a===1?'الآيتان':'الآيات'} ${ar(x.a)}–${ar(x.b)}`:`${x.p?'من ':''}الآية ${ar(x.a)}`}`;
const fTxt=x=>x.k==='H'?`قال رسول الله ﷺ: ${x.v}. جرّبها اليوم: ${x.t}`:x.k==='M'?`${x.t}: ${x.x}. ${x.i.map(z=>z.join('، ')).join('. ')}`:x.k==='Q'?`${x.v}. قد نظن أن معنى ${x.z}: ${x.n}. ومعناها هنا: ${x.x}. ${x.m}`:x.k==='T'?`${x.v}. الخطأ: ${x.n}. الصواب: ${x.x}. ${x.m}`:`${x.q} ${x.v}. ${x.x} ${x.t||''}`;
const fBr2=s=>s.replace(/[{}]/g,m=>m==='{'?'﴿':'﴾');
/* الأشكال الستة: لون الورق، والحبر، والتمييز، والرسم */
const fGr=(g,w,h,c)=>{const q=g.createLinearGradient(0,0,0,h);c.forEach((x,i)=>q.addColorStop(i/(c.length-1),x));g.fillStyle=q;g.fillRect(0,0,w,h)};
const fArc=(g,x,y,w,h)=>{const r=w/2,k=Math.min(h*.5,r*1.18);g.beginPath();g.moveTo(x,y+h);g.lineTo(x,y+k);g.bezierCurveTo(x,y+k*.42,x+r*.62,y+k*.2,x+r,y);g.bezierCurveTo(x+w-r*.62,y+k*.2,x+w,y+k*.42,x+w,y+k);g.lineTo(x+w,y+h);g.closePath()};
const fBr=(g,x,y,s,a,c,n=7)=>{g.save();g.translate(x,y);g.rotate(a);g.scale(s,s);g.strokeStyle=g.fillStyle=c;g.lineWidth=3;g.lineCap='round';g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(150,-46,330,-20);g.stroke();
  for(let i=0;i<n;i++){const t=(i+.6)/n,px=300*t+30*t*t,py=-92*t*(1-t)-20*t*t;for(const d of[-1,1]){g.save();g.translate(px,py);g.rotate(d*(.85-.35*t));const l=62-22*t;g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(l*.5,-l*.24,l,0);g.quadraticCurveTo(l*.5,l*.24,0,0);g.fill();g.restore()}}g.restore()};
const FT=[
 {n:'ورق',c:['#f7f3e8','#efe8d6'],i:'#2b3a2d',k:'#7a6a00',q:'#35571d',a:'#9a6227',m:'#6b6b57',p(g,w,h){g.strokeStyle='#b98a4d66';g.lineWidth=2.5;const q=w*.07;if(h===w){for(const d of[.045,.06]){g.beginPath();g.roundRect(w*d,w*d,w*(1-2*d),w*(1-2*d),26);g.stroke()}return}fArc(g,q,q*1.2,w-q*2,h-q*2.4);g.stroke();g.lineWidth=1.2;fArc(g,q+16,q*1.2+22,w-q*2-32,h-q*2.4-38);g.stroke()}},
 {n:'ليل',c:['#101b1c','#1b2f2b','#294438'],i:'#f5f0e1',k:'#ecd66b',q:'#cbe08f',a:'#e8bf72',m:'#b9c5b1',p(g,w,h){for(let i=0;i<46;i++){const x=(i*397+113)%997/997*w,y=(i*631+71)%991/991*h*.62;g.globalAlpha=.18+(i*7%10)/18;g.fillStyle='#fff6da';g.beginPath();g.arc(x,y,1.2+(i%4)*.8,0,7);g.fill()}g.globalAlpha=1;const x=w*(h>w?.84:.12),y=h>w?h*.115:h*.1,r=w*(h>w?.05:.04);g.fillStyle='#f0d69a';g.beginPath();g.arc(x,y,r,.35,5.05);g.bezierCurveTo(x-r*.5,y-r*.75,x-r*.35,y+r*.75,x+r*Math.cos(.35),y+r*Math.sin(.35));g.fill()}},
 {n:'زيتون',c:['#e6ecd8','#d3dec0'],i:'#26371f',k:'#6d5d00',q:'#2f5a1e',a:'#8a5a1e',m:'#57664c',p(g,w,h){const s=w/1080;fBr(g,-20*s,h*.075,1.25*s,.12,'#6f8a5a70');fBr(g,w+20*s,h*.935,1.25*s,Math.PI+.12,'#6f8a5a70')}},
 {n:'رمال',c:['#f8ead6','#f3d9b8','#ecc79c'],i:'#4b3222',k:'#6a5200',q:'#42521a',a:'#a04f2a',m:'#7b5a42',p(g,w,h){[[.86,.05,'#e3b283'],[.905,-.045,'#d69d6c'],[.95,.035,'#c98a5a']].forEach(([y,d,c],i)=>{y+=h>w?0:.055;g.fillStyle=c;g.beginPath();g.moveTo(0,h);g.lineTo(0,h*(y-d*.4));g.bezierCurveTo(w*.3,h*(y-d),w*(.45+i*.1),h*(y+d*.9),w,h*(y-d*.5));g.lineTo(w,h);g.fill()});g.fillStyle='#fff3dc';g.beginPath();g.arc(w*.17,h>w?h*.115:h*.12,w*.045,0,7);g.fill()}},
 {n:'محراب',c:['#35523f','#223629'],i:'#2b3a2d',k:'#7a6a00',q:'#35571d',a:'#9a6227',m:'#6b6b57',s:'#e9ecd9',in:.115,p(g,w,h){const q=w*.075,b=h>w?h*.135:h*.13;g.fillStyle='#f6f1e3';fArc(g,q,q*(h>w?1.7:.6),w-q*2,h-q*(h>w?1.7:.6)-b);g.fill();g.strokeStyle='#d9b271';g.lineWidth=3;fArc(g,q-16,q*(h>w?1.7:.6)-20,w-q*2+32,h-q*(h>w?1.7:.6)-b+36);g.stroke()}},
 {n:'فجر',c:['#c9d3e6','#e6dbe3','#f7e0cc','#f9d3ad'],i:'#2c3452',k:'#6a5900',q:'#33541f',a:'#93502d',m:'#5b5f78',p(g,w,h){const y=h*.93,q=g.createRadialGradient(w/2,y,0,w/2,y,w*.62);q.addColorStop(0,'#fff4d8');q.addColorStop(.28,'#ffe6b880');q.addColorStop(1,'#ffe6b800');g.fillStyle=q;g.fillRect(0,0,w,h);g.fillStyle='#8b8fb0';g.beginPath();g.moveTo(0,h);g.lineTo(0,h*.952);g.bezierCurveTo(w*.25,h*.915,w*.4,h*.965,w*.6,h*.945);g.bezierCurveTo(w*.75,h*.93,w*.9,h*.95,w,h*.935);g.lineTo(w,h);g.fill()}}];
const fSt=()=>({t:(S.ft%24)>>2,r:S.ft>>1&1,q:S.ft&1,e:S.ft>23?1:0});
let fImg=null;
const fLogo=()=>fImg??=new Promise(r=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>{fImg=null;r(null)};i.src='data:image/png;base64,/*SHIAR*/'});
/* قِطع النص: كل قطعة خط وقياس ولون ومسافة قبلها */
function fParts(x,T,hook){const q=(v,z,o={})=>({t:v,f:'AQ',z,h:1.95,c:T.q,...o}),u=(v,z,o={})=>({t:fBr2(v),f:'UI',z,h:1.72,c:T.i,w:450,...o}),ku=(v,z,o={})=>({t:fBr2(v),f:'KU',z,h:1.55,c:T.i,w:700,g:30,...o}),k={t:FK[x.k][0],f:'KU',z:42,h:1.4,c:T.a,w:600},ln={ln:1,g:38},vs=(z,o)=>q(x.v+(x.e?'':' '+end(x.b||x.a)),x.v.length>190?z*.68:x.v.length>95?z*.82:z,{g:26,...o}),
  s={t:fSrc(x),f:'UI',z:30,h:1.5,c:T.m,w:500,g:34},c=x.c?[{t:x.k==='T'?x.c:'مستفاد من: '+x.c,f:'UI',z:25,h:1.5,c:T.m,g:4}]:[],bx=(ic,l,v,o={})=>({bx:ic,l,t:fBr2(v),f:'UI',z:42,h:1.6,w:600,c:T.i,g:18,...o}),nx={t:'الجواب في الصورة التالية',f:'UI',z:32,h:1.5,c:T.a,w:600,g:44};
  if(hook){const l={...k};
    if(x.k==='Q'){const o=[x.n,x.x];if((x.s+x.a)%2)o.reverse();l.t='اختبر فهمك';return[l,vs(76,{hl:x.w}),ln,ku(`ما معنى «${x.z}» هنا؟`,60),bx('أ','',o[0],{g:34}),bx('ب','',o[1]),nx,{...s,g:22}]}
    if(x.k==='T'){l.t='كيف تقرؤها؟';return[l,vs(84),ln,ku('في هذه الآية موضع يخطئ فيه بعض الناس عند التلاوة. هل تعرفه؟',54,{g:36}),nx,{...s,g:22}]}
    if(x.k==='M')return[k,ku(x.t,92,{g:40}),ln,u('اقرأها، وحاول أن تقسمها إلى أجزاء قبل أن ترى الجواب.',50,{g:40}),nx];
    if(x.k==='D')return[k,ku(`ماذا يعلّمك القرآن ${x.q}؟`,74,{g:40}),ln,nx];
    return[k,ku(x.q,64,{g:34}),ln,vs(68,{g:34}),nx,{...s,g:22}]}
  if(x.k==='Q'||x.k==='T')return[k,vs(76,{hl:x.w}),bx('x',x.k==='Q'?'قد نظن أن معناها':'خطأ شائع',x.n,{g:34}),bx('v',x.k==='Q'?'ومعناها هنا':'الصواب',x.x),u(x.m,40,{g:34}),s,...c];
  if(x.k==='S')return[k,ku(x.q,56),vs(66,{g:22}),ln,u(x.x,43,{g:32}),s,...c];
  if(x.k==='D')return[k,ku(x.q,60),vs(64,{g:20}),u(x.x,42,{g:24}),bx('t','جرّبها اليوم',x.t,{g:32}),s,...c];
  if(x.k==='M')return[k,ku(x.t,72,{g:18}),u(x.x,42,{g:8,c:T.a,w:600}),...x.i.map(([n,t],i)=>({st:n,t,f:'UI',z:39,h:1.55,w:450,c:T.i,g:i?16:34})),u(x.m,37,{g:34,c:T.m,w:500}),...c.map(y=>({...y,g:26}))];
  return[k,{t:'قال رسول الله ﷺ',f:'AT',z:46,h:1.7,c:T.m,g:30},{t:x.v,f:'AT',z:x.v.length>150?54:x.v.length>95?62:72,h:1.85,c:T.i,g:12},u(`عن ${x.n} رضي الله ${x.n==='عائشة'?'عنها':x.n==='عبد الله بن عمرو'?'عنهما':'عنه'}`,33,{g:24,c:T.m}),{...s,g:6,t:s.t+(x.g?'، '+x.g:'')},bx('t','جرّبها اليوم',x.t,{g:36})]}
function fDraw(c,x,st,hook){const T=FT[st.t],W=1080,H=st.q?1080:1920;if(c.width!==W)c.width=W;if(c.height!==H)c.height=H;const g=c.getContext('2d');if(!g)return;
  g.save();g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);fGr(g,W,H,T.c);g.save();T.p(g,W,H);g.restore();g.direction='rtl';g.textBaseline='middle';
  const pad=W*(T.in?T.in+.06:.11),mw=W-pad*2,y0=st.q?(T.in?190:85):T.in?400:!st.t&&st.r?430:290,y1=st.q?(T.in?905:885):T.in?1575:1525,P=fParts(x,T,hook),font=(p,k,z)=>{g.font=`${p.w||400} ${(z||p.z)*k}px ${p.f},UI,sans-serif`};
  const wrap=(t,w)=>{const ws=t.split(' '),ls=[];let l='';for(const x of ws){const n=l?l+' '+x:x;if(l&&g.measureText(n).width>w){ls.push(l);l=x}else l=n}ls.push(l);if(ls.length>1&&ls.at(-1).split(' ').length===1&&ls.at(-2).split(' ').length>2){const a=ls.at(-2).split(' '),z=a.pop();ls[ls.length-2]=a.join(' ');ls[ls.length-1]=z+' '+ls.at(-1)}return ls};
  /* قطع النص: سطر فاصل، أو صندوق (خطأ، صواب، تجربة، خيار)، أو خطوة مرقمة، أو نص */
  const lay=k=>{let y=0,o=[];P.forEach((p,i)=>{if(i)y+=(p.g||0)*k;if(p.ln){o.push({p,y});return}font(p,k);const iw=p.bx?mw-150*k:p.st?mw-190*k:mw,ls=wrap(p.t,iw),lh=p.z*k*p.h,ov=ls.some(t=>g.measureText(t).width>iw+2);let h=ls.length*lh;if(p.bx)h+=(p.l?46:0)*k+36*k;if(p.st)h=Math.max(h,58*k);o.push({p,ls,lh,y,h,ov});y+=h});return{o,h:y}};
  let k=st.q?1:1.24,z=lay(k);while((z.h>y1-y0||z.o.some(l=>l.ov))&&k>.4)z=lay(k-=.03);
  const top=y0+(y1-y0-z.h)/2,R=W-pad,X=st.r?R:W/2,al=()=>g.textAlign=st.r?'right':'center';al();
  const ring=(cx,cy,r,ic)=>{g.fillStyle=ic==='x'?T.m:T.a;g.beginPath();g.arc(cx,cy,r,0,7);g.fill();g.strokeStyle=g.fillStyle=T.b||T.c[0];g.lineWidth=r*.2;g.lineCap=g.lineJoin='round';const q=r*.36;g.beginPath();
    if(ic==='x'){g.moveTo(cx-q,cy-q);g.lineTo(cx+q,cy+q);g.moveTo(cx+q,cy-q);g.lineTo(cx-q,cy+q);g.stroke()}else if(ic==='v'){g.moveTo(cx+q*1.2,cy-q*.9);g.lineTo(cx-q*.3,cy+q*.9);g.lineTo(cx-q*1.2,cy);g.stroke()}
    else if(ic==='t'){g.moveTo(cx+q,cy);g.lineTo(cx-q,cy);g.moveTo(cx-q*.1,cy-q);g.lineTo(cx-q*1.1,cy);g.lineTo(cx-q*.1,cy+q);g.stroke()}else{g.font=`700 ${r*1.1}px UI,sans-serif`;g.textAlign='center';g.fillText(ic,cx,cy+r*.06)}};
  for(const l of z.o){const p=l.p,y=top+l.y;if(p.ln){g.fillStyle=T.a;g.globalAlpha=.75;const s=st.r?X-150:X-75;g.beginPath();g.roundRect(s,y-2,150,4,2);g.fill();g.globalAlpha=1;continue}
    if(p.bx){g.globalAlpha=p.bx==='x'?.1:.15;g.fillStyle=p.bx==='x'?T.m:T.a;g.beginPath();g.roundRect(pad,y,mw,l.h,26*k);g.fill();g.globalAlpha=1;ring(R-54*k,y+l.h/2,27*k,p.bx);g.textAlign='right';let yy=y+18*k;const tx=R-104*k;
      if(p.l){g.font=`600 ${28*k}px UI,sans-serif`;g.fillStyle=p.bx==='x'?T.m:T.a;g.fillText(p.l,tx,yy+22*k);yy+=46*k}font(p,k);g.fillStyle=p.bx==='x'?T.m:p.c;l.ls.forEach((t,i)=>g.fillText(t,tx,yy+l.lh*(i+.5)));al();continue}
    if(p.st){g.globalAlpha=.16;g.fillStyle=T.a;g.beginPath();g.roundRect(R-158*k,y,158*k,58*k,29*k);g.fill();g.globalAlpha=1;g.fillStyle=T.a;g.textAlign='center';g.font=`650 ${29*k}px UI,sans-serif`;g.fillText(p.st,R-79*k,y+30*k);g.textAlign='right';font(p,k);g.fillStyle=p.c;const o=l.ls.length===1?(58*k-l.lh)/2:0;l.ls.forEach((t,i)=>g.fillText(t,R-186*k,y+o+l.lh*(i+.5)));al();continue}
    font(p,k);l.ls.forEach((t,i)=>{const yy=y+l.lh*(i+.5);
      if(p.hl){const hs=p.hl.split(' '),ws=t.split(' '),sp=g.measureText(' ').width,tw=ws.reduce((a,w)=>a+g.measureText(w).width,0)+sp*(ws.length-1);let u=st.r?X:X+tw/2;g.textAlign='right';for(const w of ws){g.fillStyle=hs.includes(w)?T.k:p.c;g.fillText(w,u,yy);u-=g.measureText(w).width+sp}al()}else{g.fillStyle=p.c;g.fillText(t,X,yy)}})}
  /* التوقيع: صغير، فوق منطقة أزرار الستوري */
  const sy=st.q?T.in?1012:935:T.in?1765:1590;g.font='600 28px UI,sans-serif';g.fillStyle=T.s||T.m;const tx='عشر دقائق مع القرآن',tw=g.measureText(tx).width,iw=fDraw.im?46:0,all=tw+iw+(iw?12:0),r=st.r&&!T.in?X:W/2+all/2;g.textAlign='right';if(iw)g.drawImage(fDraw.im,r-iw,sy-iw/2,iw,iw);g.fillText(tx,r-iw-(iw?12:0),sy);g.restore();return k}
const fSer=x=>fSt().e&&x.k!=='H';
async function fRun(){const n=++FI.c,c=document.getElementById('fcv');if(!c)return;const x=fCur(),st=fSt(),se=fSer(x);FI.f=null;fBtn();
  try{const [im]=await Promise.all([fLogo(),...['80px AQ','70px AT','500 40px UI','600 40px KU'].map(f=>document.fonts.load(f,'قرآن ﷺ').catch(()=>0))]);if(n!==FI.c||!c.isConnected)return;fDraw.im=im;fDraw(c,x,st,se&&!FI.p);
    const o=document.createElement('canvas'),fs=[];for(const h of se?[1,0]:[0]){fDraw(o,x,st,h);const b=await new Promise(r=>o.toBlob(r,'image/png'));if(n!==FI.c)return;if(!b)throw Error('blob');fs.push(new File([b],se?`allimh-${fs.length+1}.png`:'allimh.png',{type:'image/png'}))}
    o.width=o.height=1;FI.f=fs;fBtn()}catch(e){FI.msg='تعذر رسم البطاقة. اختر شكلًا آخر.';fBtn()}}
const fBtn=()=>{const b=document.getElementById('fgo'),m=document.getElementById('fms');if(b)b.disabled=!FI.f;if(m)m.textContent=FI.msg};
async function fShare(){const f=FI.f;if(!f)return;FI.msg='';fBtn();
  try{if(!droid&&!navigator.canShare?.({files:f})){if(nat)throw Error('no');for(const x of f){const a=document.createElement('a');a.href=URL.createObjectURL(x);a.download=x.name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),6e4)}FI.msg='حُفظت الصورة في مجلد التنزيلات.';return fBtn()}await shareX({files:f});S.tch[day()]=Math.min(999,(S.tch[day()]||0)+1);save();FI.ok=1;if(tab==='allim'&&!ses&&!tl)draw()}
  catch(e){if(e.name==='AbortError')return;FI.msg='لم تفتح نافذة المشاركة. اضغط على البطاقة مطولًا لحفظها، أو أعد المحاولة.';fBtn()}}
const fWeek=()=>Array.from({length:7},(_,i)=>S.tch[plus(day(),-i)]||0).reduce((a,b)=>a+b,0);
/* كيف تعلّمها وجهًا لوجه: ثلاث خطوات لكل نوع */
const fHow=x=>x.k==='Q'?[`اقرأ الآية على من حولك، واسأله: ما معنى «${x.z}»؟`,'انتظر جوابه، ولا تستعجل عليه.',`ثم أخبره: معناها هنا: ${x.x}. ${x.m}`]:x.k==='T'?['استمع إلى الآية من القارئ، ثم اقرأها أمامه قراءة صحيحة.',`اطلب منه أن يقرأها، وانتبه إلى هذا: ${x.x}.`,`ثم أخبره بالسبب: ${x.m}`]:x.k==='M'?['اقرأ السورة معه كاملة.','اسأله: إلى كم جزء تقسمها؟','رتّبا الأجزاء معًا، ثم اطلب منه أن يعيدها دون نظر.']:x.k==='S'?['اقرأ الآية على من حولك.',`اسأله: ${x.q}`,`ثم أخبره: ${x.x}`]:x.k==='D'?[`اسأله: ماذا تفعل ${x.q}؟`,`اقرأ عليه الآية، ثم قل: ${x.x}`,`اتفقا على عمل اليوم: ${x.t}`]:['اقرأ الحديث على من حولك.','اسأله: ما نصيبك منه هذا الأسبوع؟',`اتفقا على عمل اليوم: ${x.t}`];
const fLis=x=>x.s?x.k==='M'?(x.s===113?[113,114]:[x.s]).flatMap(s=>Array.from({length:x.s===113?s-108:x.b},(_,i)=>[s,i+1])):Array.from({length:(x.b||x.a)-x.a+1},(_,i)=>[x.s,x.a+i]):0;
function vAllim(){const x=fCur(),s=fSt(),se=fSer(x),li=fLis(x),l=fL(x),n=fWeek(),me=FA.some(y=>fL(y)&&S.done[fL(y).id]);setTimeout(fRun);
  const ch=[['','الكل'],...(me?[['me','من دروسي']]:[]),...Object.entries(FK).map(([k,v])=>[k,v[1]])];
  return `<main class="pad alm"><div class="alt"><h1>علّمه</h1><p class="alq">«خيركم من تعلّم القرآن وعلّمه»</p><p class="mute">صحيح البخاري ٥٠٢٧</p></div>
  <div class="chp" role="group" aria-label="نوع الدرس">${ch.map(([k,t])=>`<button data-fk="${k}" aria-pressed="${FI.k===k}">${t}</button>`).join('')}</div>
  ${se?`<div class="fpr" role="group" aria-label="الصورة"><button data-fp="0" aria-pressed="${!FI.p}">١ السؤال</button><button data-fp="1" aria-pressed="${!!FI.p}">٢ الجواب</button></div>`:''}<div class="fbx"><button class="ic" data-fn="-1" aria-label="السابق">${IC.prev}</button><canvas id="fcv" class="${s.q?'sq':''}" width="1080" height="${s.q?1080:1920}" role="img" aria-label="${esc(fTxt(x))}"></canvas><button class="ic" data-fn="1" aria-label="التالي">${IC.next}</button></div>
  <p class="mid mute">${FI.i===fDay()&&!FI.k?'درس اليوم':FK[x.k][0]}، ${fSrc(x)}</p>
  <div class="mid"><button class="go" id="fgo" data-fs ${FI.f?'':'disabled'}>${se?'انشر السؤال وجوابه':'انشرها في الستوري'}</button><p id="fms" class="err" role="status">${FI.msg}</p><p class="mute">${se?'صورتان: انشر السؤال أولًا، ثم الجواب بعده. وإن لم يقبل برنامجك صورتين معًا، فاحفظهما ثم انشرهما.':'تفتح لك نافذة المشاركة: اختر برنامجك، أو احفظ الصورة في جوالك.'}</p></div>
  ${FI.ok?`<div class="tile st mid" role="status"><h2>تقبّل الله منك</h2><p>نسأل الله أن يرزقنا الإخلاص. ومن انتفع بما شاركته، نرجو لك مثل أجره.</p></div>`:''}
  <section class="tile st fhw">${hd('voice','علّمها وجهًا لوجه')}<p class="mute">أقرب الناس إليك أولى بعلمك. وهذه طريقة سهلة في دقيقة.</p><ol>${fHow(x).map(y=>`<li>${esc(fBr2(y))}</li>`).join('')}</ol>${li?`<button class="b" data-fl aria-pressed="${!!FI.l}">${FI.l?IC.pause+' أوقف':IC.play+' استمع أولًا'}</button>`:''}</section>
  <section class="st">${hd('brush','شكل البطاقة')}<div class="fth" role="group" aria-label="الشكل">${FT.map((t,i)=>`<button data-ft="${i}" aria-pressed="${s.t===i}"><i style="background:linear-gradient(${t.c.join()})"></i>${t.n}</button>`).join('')}</div>
  <div class="pick"><button data-fe="0" aria-pressed="${!s.e}">صورة واحدة</button><button data-fe="1" aria-pressed="${!!s.e}">سؤال ثم جواب</button><button data-fr="0" aria-pressed="${!s.r}">النص في الوسط</button><button data-fr="1" aria-pressed="${!!s.r}">النص من اليمين</button><button data-fq="0" aria-pressed="${!s.q}">ستوري طويل</button><button data-fq="1" aria-pressed="${!!s.q}">منشور مربع</button></div></section>
  <div class="tile st">${n?`<h3>بطاقاتك هذا الأسبوع: ${ar(n)}</h3>`:''}<p>اقرأ البطاقة وافهمها قبل أن تنشرها. ومن سألك عن حكم، فدلّه على أهل العلم.</p><p>نرجو أن يكون لك نصيب من حديث «خيركم من تعلّم القرآن وعلّمه». والمشاركة باب صغير، لا تغني عن تعلّم القرآن وتلاوته والعمل به.</p>${l?`<button class="b" data-tale="${L.indexOf(l)}">اقرأ قصة هذه الآية</button>`:''}</div></main>`}
function fTap(d,has){
  if(has('fal')){stop();visStop();ses=null;tab='allim';FI.k='';FI.i=+d.fal;FI.ok=0;FI.msg='';scrollTo(0,0);draw();return 1}
  if(has('fs')){fShare();return 1}
  if(has('fl')){if(FI.l){stop();FI.l=0}else{FI.l=1;const e=()=>{FI.l=0;if(tab==='allim'&&!ses&&!tl)draw()};play(fLis(fCur()),e,()=>{FI.msg='تعذر تشغيل التلاوة. تأكد من الإنترنت.';e()})}draw();return 1}
  if(has('fp')){FI.p=+d.fp;draw();return 1}
  if(FI.l&&(has('fk')||has('fn'))){stop();FI.l=0}
  const o=fSt();
  if(has('fk')){FI.k=d.fk;FI.i=-1}
  else if(has('fn')){const p=fPool(),j=p.indexOf(FI.i);FI.i=p[(j+ +d.fn+p.length)%p.length]}
  else if(has('ft')||has('fr')||has('fq')||has('fe')){if(has('ft'))o.t=+d.ft;if(has('fr'))o.r=+d.fr;if(has('fq'))o.q=+d.fq;if(has('fe'))o.e=+d.fe;S.ft=o.t*4+o.r*2+o.q+o.e*24;save()}
  else return 0;
  FI.ok=0;FI.msg='';FI.p=0;draw();return 1}
