/* مدينة النور: لوحة الصفحة الأولى. كل درس تام يضيء نافذة، والسماء على ساعة القارئ، والقمر على يومه الهجري */
const cityH=()=>{const n=new Date(),h=n.getHours()+n.getMinutes()/60;let a=[5,6.3,12,15.3,17.8,19.2];if(G)try{a=times(ymd()).map(t=>{const d=new Date(+t);return d.getHours()+d.getMinutes()/60})}catch(e){}return[h,a]};
const CKEY=[['#050b1f','#0f2146','#2a4468','#1b2c4c',1],['#101a44','#4a4a86','#e39a86','#3a3c68',.55],['#3d6296','#e8ab86','#ffd9a0','#8a6d78',.06],['#3f86b8','#8fc1d6','#f0e2c0','#7e9aa4',0],['#3c7fae','#a9c9cd','#f6d79c','#93917f',0],['#2b2e66','#c0586a','#ffb35c','#5e3f63',.2],['#050b1f','#0f2146','#2a4468','#1b2c4c',1]];
const cityP=()=>{const [h,a]=cityH(),k=[a[0]-.9,a[0]+.25,a[1]+.2,a[1]+2,a[3],a[4],a[5]];let i=k.findIndex(x=>h<x);if(i<1)return[...CKEY[0]];const f=(h-k[i-1])/(k[i]-k[i-1]),A=CKEY[i-1],B=CKEY[i];return A.map((x,j)=>j<4?cmx(x,B[j],f):x+(B[j]-x)*f)};
const cmx=(a,b,f)=>{const p=(c,i)=>parseInt(c.slice(i,i+2),16);return'#'+[1,3,5].map(i=>Math.round(p(a,i)+(p(b,i)-p(a,i))*f).toString(16).padStart(2,'0')).join('')},cal=(c,a)=>c+Math.round(Math.max(0,Math.min(1,a))*255).toString(16).padStart(2,'0');
const cityN=()=>cityP()[4]>.5,hijD=()=>{try{return +new Intl.DateTimeFormat('en-u-ca-islamic-umalqura-nu-latn',{day:'numeric'}).format(new Date())||10}catch(e){return 10}};
let cityC=null,cityK='';
function cityDraw(cv){
  const W=cv.clientWidth,H=cv.clientHeight;if(!W||!H)return;const q=Math.min(3,devicePixelRatio||2),P=cityP(),N=nDone(),lo=cv.parentNode.querySelector('.low'),WL=Math.round(Math.min(H*.56,Math.max(H*.42,(lo?.offsetTop||H)-5))),u=Math.min(1.4,Math.max(.72,(WL-(cv.parentNode.querySelector('.row')?.getBoundingClientRect().bottom+scrollY||110)+6)/206)),key=[W,H,WL,u.toFixed(3),P,N].join();
  if(key===cityK&&cityC&&cv.dataset.k===key)return;cv.dataset.k=key;cv.width=W*q;cv.height=H*q;const out=cv.getContext('2d');if(key===cityK&&cityC)return out.drawImage(cityC,0,0);
  const mk=()=>{const c=document.createElement('canvas');c.width=W*q;c.height=H*q;const x=c.getContext('2d');x.scale(q,q);return[c,x]};
  const [C,g]=mk(),[K,t]=mk();let sd=77;const R=(a=1,b)=>{sd=(sd*16807)%2147483647;const v=sd/2147483647;return b===undefined?v*a:a+v*(b-a)};
  const [top,mid,low,far,nt]=P,cx=W*.5;
  const lin=(x,y0,y1,s)=>{const l=x.createLinearGradient(0,y0,0,y1);s.forEach(([o,c])=>l.addColorStop(o,c));return l},glow=(x,X,Y,r,c,a)=>{const l=x.createRadialGradient(X,Y,0,X,Y,r);l.addColorStop(0,cal(c,a));l.addColorStop(.35,cal(c,a*.4));l.addColorStop(1,cal(c,0));x.fillStyle=l;x.fillRect(X-r,Y-r,2*r,2*r)};
  g.fillStyle=lin(g,0,WL,[[0,top],[.55,mid],[1,low]]);g.fillRect(0,0,W,H);
  if(nt>.05){for(let i=0;i<260;i++){const x=R(W),y=R(WL*.8),b=R();g.fillStyle=cal('#fff6de',nt*(.15+b*b*.8)*(1-y/WL));g.beginPath();g.arc(x,y,.35+b*b*1.1,0,7);g.fill()}
    for(let i=0;i<46;i++){const f=i/45,x=W*(1.05-f*1.1),y=WL*(.02+f*.5)+R(-14,14);glow(g,x,y,R(26,60)*u,'#9db4ea',nt*.05)}}
  /* الشمس أو القمر */
  const mx=W*(W<600?.115:.3),my=WL-172*u,mr=21*u;
  if(nt>.5){glow(g,mx,my,mr*5.5,'#cfdcff',.38*nt);const a=2*Math.PI*(hijD()-.4)/29.53,k=Math.cos(a),wx=a<Math.PI;g.save();g.translate(mx,my);g.rotate(wx?.35:-.35);if(!wx)g.scale(-1,1);g.fillStyle=cal('#8fa3cf',.13);g.beginPath();g.arc(0,0,mr,0,7);g.fill();g.fillStyle='#fdf3d6';g.beginPath();g.arc(0,0,mr,-Math.PI/2,Math.PI/2);g.ellipse(0,0,mr*Math.max(.02,Math.abs(k>.86?.86:k)),mr,0,Math.PI/2,-Math.PI/2,k>0);g.fill();g.restore()}
  else{const [h,a]=cityH(),f=Math.max(0,Math.min(1,(h-a[1])/(a[4]-a[1]))),sx=W*(.14+.72*f),sy=WL*(.8-.36*Math.sin(Math.PI*f)),lo=1-Math.sin(Math.PI*f);glow(g,sx,sy,W*.62,lo>.4?'#ffc277':'#fff3cf',.6);glow(g,sx,sy,mr*2.6,'#fff7df',.95);g.fillStyle='#fffbea';g.beginPath();g.arc(sx,sy,mr*.72,0,7);g.fill()}
  /* غيم رقيق */
  for(let i=0;i<9;i++){const x=R(W),y=WL*R(.28,.66),w=R(60,150)*u;for(let j=0;j<7;j++){g.save();g.translate(x+R(-w,w)*.5,y+R(-4,4));g.scale(1,.13);glow(g,0,0,w*R(.4,.8),cmx(low,'#ffffff',.35),.17*(1-nt*.72));g.restore()}}
  /* جبال بعيدة */
  [[.8,40,.72],[.87,30,.45],[.94,20,.2]].forEach(([b,h,z],k)=>{const c=cmx(far,low,z);g.beginPath();g.moveTo(0,WL+4);const s=R(9);for(let x=0;x<=W+4;x+=4){const v=Math.sin(x*.011/u+s)*.55+Math.sin(x*.027/u+s*2)*.3+Math.sin(x*.071/u+s*3)*.1;g.lineTo(x,WL*b-v*h*u)}g.lineTo(W+4,WL+4);g.fillStyle=lin(g,WL*b-h*u,WL,[[0,c],[1,cmx(c,low,.45)]]);g.fill()});
  glow(g,cx,WL*.92,W*.6,cmx(low,'#ffcf8a',.4),.4);
  /* المدينة على ربوة، من البعيد إلى القريب */
  const day=1-nt,wall=cmx('#33344f','#dcb98c',day),shade=cmx('#1d2140','#a47a5e',day),ink=cmx('#0b1026','#5a3f38',day),rim=cmx('#7f94c9','#ffe9c2',day),win=[],box=[],v=Math.min(u,W/490);
  const arch=(x,X,Y,w,h)=>{x.beginPath();x.moveTo(X-w/2,Y);x.lineTo(X-w/2,Y-h*.55);x.quadraticCurveTo(X-w/2,Y-h*.86,X,Y-h);x.quadraticCurveTo(X+w/2,Y-h*.86,X+w/2,Y-h*.55);x.lineTo(X+w/2,Y);x.closePath()};
  const house=(x,y,w,h,z)=>{box.push([x,y-h-3*u,x+w,y+4]);const o=box.length;const c=cmx(cmx(wall,shade,R(.32)),low,z*.5),d=cmx(shade,low,z*.45),sw=w*R(.22,.36);
    t.fillStyle=lin(t,y-h,y,[[0,cmx(c,rim,.16)],[1,cmx(c,ink,.3)]]);t.fillRect(x,y-h,w,h);t.fillStyle=lin(t,y-h,y,[[0,d],[1,cmx(d,ink,.35)]]);t.fillRect(x+w-sw,y-h,sw,h);
    const n=Math.max(3,Math.round(w/(6*u))),s=w/n;for(let i=0;i<n;i++){t.fillStyle=(i+.5)*s>w-sw?d:cmx(c,rim,.16);t.beginPath();t.moveTo(x+i*s,y-h+.4);t.lineTo(x+(i+.5)*s,y-h-4.2*u);t.lineTo(x+(i+1)*s,y-h+.4);t.fill()}
    t.fillStyle=cal(rim,.5);t.fillRect(x,y-h,w-sw,.7);
    const nc=Math.max(1,Math.floor((w-sw)/(6.6*v))),nr=Math.max(1,Math.floor((h-3*u)/(10*v)));for(let r=0;r<nr;r++)for(let k=0;k<nc;k++)if(R()<.94)win.push([x+(k+.5)*(w-sw)/nc,y-h+(10+r*10)*v,3.3*v,6*v,z,o])};
  const palm=(x,y,h,l)=>{const X=x+l;t.lineCap='round';t.strokeStyle=cmx(ink,'#4a3a2a',day*.5);t.lineWidth=2.6*u;t.beginPath();t.moveTo(x,y);t.quadraticCurveTo(x+l*.2,y-h*.55,X,y-h);t.stroke();const c=cmx('#0d1f2a','#476b3a',day),e=cmx('#27455a','#8fae5b',day);for(let i=0;i<13;i++){const a=-Math.PI*(i/12)*1.24+.38,L=h*R(.36,.46),ex=X+Math.cos(a)*L,ey=y-h+Math.sin(a)*L*.62+L*.34,qx=X+Math.cos(a)*L*.55,qy=y-h+Math.sin(a)*L*.95;for(let j=1;j<=13;j++){const f=j/13,b=1-f,px=b*b*X+2*b*f*qx+f*f*ex,py=b*b*(y-h)+2*b*f*qy+f*f*ey,z=L*.27*Math.sin(Math.PI*Math.min(1,f*.82+.13));t.strokeStyle=i%3?c:e;t.lineWidth=.95*u;t.beginPath();t.moveTo(px,py);t.lineTo(px+Math.cos(a)*z*.55-z*.16,py+z*.8);t.moveTo(px,py);t.lineTo(px+Math.cos(a)*z*.6+z*.16,py+z*.45);t.stroke()}}};
  const hill=x=>Math.exp(-(((x-cx)/(W<600?W*.36:300*u))**2));
  t.beginPath();t.moveTo(0,WL);for(let x=0;x<=W+6;x+=6)t.lineTo(x,WL-6*u-hill(x)*62*u);t.lineTo(W+6,WL);t.fillStyle=lin(t,WL-70*u,WL,[[0,cmx(shade,far,.4)],[1,ink]]);t.fill();
  for(let r=0;r<4;r++){const z=(3-r)/3*.62;
    if(r===1){/* المسجد */
      const y=WL-46*u;box.push([cx-57*u,y-38*u,cx+57*u,y],[cx-55*u,y-72*u,cx+55*u,y-36*u],[cx-30*u,y-98*u,cx+30*u,y],[cx-72*u,y-150*u,cx-60*u,y],[cx+60*u,y-150*u,cx+72*u,y]);const m=cmx('#59618f','#f7ead0',day),d=cmx('#2f3763','#cda983',day),hx=cmx('#4fa3a0','#3f9a8c',day*.6),dh=cmx('#1d5560','#1f6157',day);
      const min=x=>{const w=9*u,h=122*u;t.fillStyle=(()=>{const l=t.createLinearGradient(x-w/2,0,x+w/2,0);l.addColorStop(0,m);l.addColorStop(1,d);return l})();t.fillRect(x-w/2,y-h,w,h);[.42,.74].forEach(f=>{t.fillRect(x-w*.85,y-h*f,w*1.7,3*u);t.fillStyle=cal('#ffd58a',.3+nt*.5);t.fillRect(x-w*.7,y-h*f-2.6*u,w*1.4,1.5*u);t.fillStyle=d});t.fillStyle=d;t.fillRect(x-w*.85,y-h,w*1.7,3*u);t.fillStyle=cal('#ffdc96',.45+nt*.5);arch(t,x,y-h,w*.62,12*u);t.fill();t.fillStyle=dh;t.beginPath();t.moveTo(x-w*.55,y-h-11*u);t.quadraticCurveTo(x-w*.6,y-h-20*u,x,y-h-28*u);t.quadraticCurveTo(x+w*.6,y-h-20*u,x+w*.55,y-h-11*u);t.fill();fin(x,y-h-28*u,.75)};
      const fin=(x,Y,s)=>{t.strokeStyle='#f3cf7d';t.lineWidth=1.3*u*s;t.beginPath();t.moveTo(x,Y+1);t.lineTo(x,Y-8*u*s);t.stroke();t.beginPath();t.arc(x,Y-12*u*s,3.8*u*s,Math.PI*-.32,Math.PI*1.32);t.stroke()};
      const dome=(x,Y,r)=>{const l=t.createRadialGradient(x-r*.4,Y-r*.8,r*.1,x,Y-r*.3,r*1.35);l.addColorStop(0,cmx(hx,'#ffffff',.5));l.addColorStop(.45,hx);l.addColorStop(1,dh);t.fillStyle=l;t.beginPath();t.moveTo(x-r*.93,Y);t.bezierCurveTo(x-r*1.3,Y-r*.75,x-r*.55,Y-r*1.15,x,Y-r*1.5);t.bezierCurveTo(x+r*.55,Y-r*1.15,x+r*1.3,Y-r*.75,x+r*.93,Y);t.fill();t.save();t.clip();t.strokeStyle=cal('#fff1c9',.17);t.lineWidth=.8;for(let i=-4;i<5;i++){t.beginPath();t.moveTo(x+i*r*.23,Y);t.quadraticCurveTo(x+i*r*.33,Y-r*.8,x,Y-r*1.5);t.stroke()}t.restore();fin(x,Y-r*1.5,r/(28*u))};
      if(nt>.2)glow(t,cx,y-50*u,120*u,'#ffc772',.34*nt);min(cx-66*u,0);min(cx+66*u,0);
      dome(cx-39*u,y-37*u,13*u);dome(cx+39*u,y-37*u,13*u);dome(cx,y-54*u,28*u);
      t.fillStyle=lin(t,y-56*u,y,[[0,m],[1,cmx(m,d,.6)]]);t.fillRect(cx-29*u,y-55*u,58*u,55*u);t.fillRect(cx-56*u,y-37*u,112*u,37*u);t.fillStyle=cal('#fff6dd',.5);t.fillRect(cx-56*u,y-37*u,112*u,1);t.fillRect(cx-29*u,y-55*u,58*u,1.2);
      const L=(x,Y,w,h)=>{t.fillStyle=lin(t,Y-h,Y,[[0,cal('#ffe6a8',.6+nt*.4)],[1,cal('#f2a24a',.7+nt*.3)]]);arch(t,x,Y,w,h);t.fill();t.strokeStyle=cal(dh,.7);t.lineWidth=.9;t.stroke()};
      L(cx,y-4*u,17*u,32*u);[-48,-36,36,48].forEach(k=>L(cx+k*u,y-7*u,7*u,18*u));[-20,20].forEach(k=>L(cx+k*u,y-10*u,7*u,19*u));for(let k=-3;k<4;k++)L(cx+k*7.4*u,y-44*u,3.4*u,6.5*u)}
    const st=W<600?r*R(3,9):0;for(let x=-12-st;x<W+10;){const w=R(24,42)*u,c=x+w/2,near=Math.abs(c-cx),b=WL-(3-r)*(13+hill(c)*13)*u+2*u;let h=R(30,50)*u*(1-z*.12);if(r>1&&near<72*u)h=Math.min(h,(r===2?20:22)*u);if(!(r===1&&near<74*u))house(x,b,w,h+(r===3?2*u:0),z);x+=w+R(-3,r>1?5:1)*u}
    if(r===2){palm(W*.13,WL-14*u,52*u,5*u);palm(W*.86,WL-16*u,56*u,-6*u);palm(cx-84*u,WL-22*u,40*u,-4*u);palm(cx+88*u,WL-22*u,42*u,4*u)}}
  palm(W*.045,WL+3*u,86*u,9*u);palm(W*.955,WL+3*u,96*u,-9*u);palm(W*.2,WL+2*u,50*u,-5*u);palm(W*.79,WL+2*u,46*u,5*u);
  t.fillStyle=ink;t.fillRect(0,WL-1.5*u,W,3.5*u);
  /* النوافذ: واحدة لكل درس، والأخيرة أوضحها */
  const ok=win.filter(w=>w[0]>10&&w[0]<W-10&&w[1]<WL-3*u&&!box.some((b,i)=>i>=w[5]&&w[0]+w[2]*.6>b[0]&&w[0]-w[2]*.6<b[2]&&w[1]>b[1]&&w[1]-w[3]<b[3]));for(let i=ok.length-1;i>0;i--){const j=Math.floor(R(i+1));[ok[i],ok[j]]=[ok[j],ok[i]]}
  ok.sort((a,b)=>Math.floor(Math.abs(a[0]-cx)/(W*.17))-Math.floor(Math.abs(b[0]-cx)/(W*.17)));cv.dataset.win=ok.length;
  const lit=ok.length>=L.length?N:Math.ceil(ok.length*N/L.length);ok.forEach(([x,y,w,h,z],i)=>{const on=i<lit;if(!on){t.fillStyle=cal(ink,.62-z*.3);arch(t,x,y,w,h);t.fill();return}
    const l=i===lit-1;t.globalCompositeOperation='lighter';glow(t,x,y-h/2,(l?24:11)*u,'#ffa53e',(l?.85:.5)*(.35+.65*nt));t.globalCompositeOperation='source-over';t.fillStyle=lin(t,y-h,y,[[0,'#fff3c4'],[1,'#ffb64d']]);arch(t,x,y,w*1.12,h*1.06);t.fill()});
  g.drawImage(K,0,0,W,H);
  /* الماء وانعكاس المدينة فيه */
  const y0=WL+2*u,wh=H-y0;const [F,f]=mk();f.save();f.translate(0,2*y0);f.scale(1,-1);f.drawImage(C,0,0,W,H);f.restore();
  g.fillStyle=lin(g,y0,H,[[0,cmx(low,far,.5)],[.4,cmx(mid,top,.4)],[1,top]]);g.fillRect(0,y0,W,wh);
  for(let y=0;y<Math.min(wh,y0);y+=1){const d=y/wh,s=Math.sin(y*.62+Math.sin(y*.11)*3)*(.6+d*7);g.globalAlpha=.74*(1-d*.75);g.drawImage(F,0,(y0+y)*q,W*q,q,s,y0+y,W,1.2)}
  g.globalAlpha=1;for(let i=0;i<120;i++){const d=R()**1.6,y=y0+3+d*wh*.8,w=(5+d*36)*R(.5,1.2)*u;g.fillStyle=cal(cmx(low,'#ffffff',.45),R(.05,.2)*(1-d*.6));g.beginPath();g.ellipse(R(W),y,w,.45+d*.6,0,0,7);g.fill()}
  if(nt<.4)for(let i=0;i<7;i++){const x=W*.83+R(-30,30)*u,y=WL-165*u+R(-16,16)*u,s=R(2.6,4.6)*u;g.strokeStyle=cal(ink,.6);g.lineWidth=1.1;g.beginPath();g.moveTo(x-s,y-s*.4);g.quadraticCurveTo(x-s*.4,y-s*.7,x,y);g.quadraticCurveTo(x+s*.4,y-s*.7,x+s,y-s*.4);g.stroke()}
  /* ذاكرة الرسم محدودة في الجوال، فنحررها فورًا */
  if(cityC)cityC.width=cityC.height=0;K.width=K.height=F.width=F.height=0;cityC=C;cityK=key;out.drawImage(C,0,0);
}
const cityRun=()=>{const c=document.getElementById('city');if(c)try{cityDraw(c)}catch(e){cityC=null}};
addEventListener('resize',cityRun);document.addEventListener('visibilitychange',()=>{if(!document.hidden)cityRun()});
const city=()=>{[0,350,1500].forEach(m=>setTimeout(cityRun,m));return `<canvas id="city" class="cty" aria-hidden="true"></canvas>${live(cityN()?'stars':'')}`};
const cityT=()=>{const n=nDone();return `<p class="cap"><b>مدينة النور:</b> ${n?`أضأت ${n===1?'نافذة واحدة':n===2?'نافذتين':pl(n,'نافذة','نافذتين','نوافذ','نافذة')} من ${ar(L.length)}.`:'لم تُضأ نوافذها بعد.'} لكل درس نافذة.</p>`};
