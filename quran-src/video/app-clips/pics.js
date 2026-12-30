/* pics.js مجلد: قطع المسرح الورقي بمحرك رسم التطبيق، وقطع واجهته الحقيقية */
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const out=process.argv[2],R=require('./hook').R,b=await chromium.launch();
const src=fs.readFileSync(R+'quran-src/paint/brush.js','utf8').replace('const W=1200,H=800;','let W=1200,H=800;')+`
const curl=(y0,amp,n,cs,s)=>{const p=new Path2D();p.moveTo(0,H);p.lineTo(0,y0);const w=W/n;for(let i=0;i<n;i++){const x=i*w;p.bezierCurveTo(x+w*.30,y0+amp*.2,x+w*.42,y0-amp,x+w*.72,y0-amp*.9);p.bezierCurveTo(x+w*.92,y0-amp*.8,x+w*.86,y0-amp*.25,x+w*.70,y0-amp*.42);p.bezierCurveTo(x+w*.78,y0+amp*.1,x+w*.92,y0+amp*.1,x+w,y0)}p.lineTo(W,H);p.closePath();paint(p,cs,[0,y0-amp,W,H-y0+amp],{n:150,len:.12,wd:.02,k:.22});X.save();X.clip(p);for(let r=0;r<4;r++){X.strokeStyle='rgba(255,255,245,.35)';X.lineWidth=7;X.beginPath();for(let x=0;x<=W;x+=10)X.lineTo(x,y0+amp*.55+r*70+Math.sin(x/w*6.283+s+r)*12);X.stroke()}X.restore()};
const hill=(y,amp,c,s,n)=>{ridge(y,amp,c,s,{hz:.18,haze:'#24463c',n:150})};
const T={
sky_sea:[1100,1500,()=>{wash('day',1300)}],sky_dawn:[1100,1500,()=>{wash('dawn',1300)}],sky_gar:[1100,1500,()=>{wash('gold',1500)}],
cloud1:[620,300,()=>cloud(310,190,1.35,['#ffffff','#f1dccb'],1)],cloud2:[520,250,()=>cloud(260,165,1.15,['#fffaf0','#f6d5bf'],1)],cloudg:[720,340,()=>cloud(360,215,1.55,['#d5dbe0','#8d9fb0'],1)],cloudh:[620,300,()=>cloud(310,190,1.3,['#c5ced8','#7e90a6'],1)],
sun:[420,420,()=>{ov(210,210,150,150,['#ffeeb0','#f5b84a'],{n:40})}],
rays:[1000,1000,()=>{for(let i=0;i<20;i++){const a=i*Math.PI/10,l=i%2?480:400,w=i%2?.075:.055;const p=new Path2D();p.moveTo(500+190*Math.cos(a-w*1.4),500+190*Math.sin(a-w*1.4));p.lineTo(500+l*Math.cos(a),500+l*Math.sin(a));p.lineTo(500+190*Math.cos(a+w*1.4),500+190*Math.sin(a+w*1.4));p.closePath();paint(p,i%2?['#ffdf94','#f7bf5c']:['#fff0c4','#ffd98a'],[0,0,1000,1000],{n:10})}}],
wave1:[1500,700,()=>curl(170,95,6,['#a5dad3','#5fabb6'],1)],wave2:[1500,700,()=>curl(170,110,5,['#6fbcc4','#3d8ba0'],2)],wave3:[1500,700,()=>curl(170,130,4,['#4497ab','#1f5f78'],3)],
boat:[640,640,()=>at(300,560,1.75,()=>{paint(P('M-150-34C-110 24 100 26 150-44Q0-20-150-34Z'),['#c08e62','#855c4c'],[-150,-44,300,64],{n:20});box(-5,-260,9,232,'#8f6a55',{n:4});paint(P('M12-250C110-190 130-100 96-52H12Z'),['#fffaf0','#ecd0ae'],[12,-250,120,200],{n:20,a:1.2});paint(P('M-12-230C-70-170-96-100-90-56H-12Z'),['#f6c3a4','#dd8f76'],[-96,-230,90,176],{n:16,a:1.2})})],
hill1:[1500,900,()=>{hill(260,120,'#9dbf9c',3)}],hill2:[1500,900,()=>{hill(260,100,'#6c9f80',6)}],hill3:[1500,900,()=>{hill(260,80,'#3f7560',9)}],
soil:[1500,800,()=>{const p=P('M0 150Q400 90 750 140T1500 120V800H0Z');paint(p,['#a9775a','#5e3a2b'],[0,100,1500,700],{n:160});X.save();X.clip(p);for(let i=0;i<9;i++){X.strokeStyle=i%2?'rgba(255,214,170,.22)':'rgba(60,30,30,.2)';X.lineWidth=12+i*3;X.beginPath();X.moveTo(0,210+i*56);X.quadraticCurveTo(750,170+i*60,1500,215+i*56);X.stroke()}X.restore()}],
palmL:[560,900,()=>palm(280,860,3)],mt:[1500,700,()=>{peak(420,690,900,520,'#d9a98f','#b98a86',2);peak(1080,690,980,600,'#e3b795','#c4978c',5)}],
bird:[220,120,()=>bird(110,70,1.9,'#4d6b7c')],
spray:[620,900,()=>{X.strokeStyle='#5c6f45';X.lineWidth=12;X.lineCap='round';X.stroke(P('M60 860Q180 480 520 90'));for(let i=0;i<13;i++){const t=i/13,x=60+(180-60)*2*t*(1-t)+(520-60)*t*t,y=860-(860-480)*2*t*(1-t)-(860-90)*t*t;leafp(x,y,170-60*t,-1.15+(i%2?.95:-.95),i%3?['#a9c27f','#5d8a58']:['#c5d69a','#7d9f68'])}}],
};
window.go=k=>{const [w,h,f]=T[k];W=w;H=h;const c=document.createElement('canvas');c.width=w;c.height=h;X=c.getContext('2d');sd=[...k].reduce((a,x)=>a*31+x.charCodeAt(0)|0,7)&0xffffff|1;f();return c.toDataURL('image/png')};window.keys=Object.keys(T);`;
const p=await b.newPage();p.on('pageerror',e=>console.error(e.message));await p.setContent('<script>'+src+'</script>');
const paint=async()=>{for(const k of await p.evaluate(()=>keys))fs.writeFileSync(`${out}/${k}.png`,Buffer.from((await p.evaluate(k=>go(k),k)).split(',')[1],'base64'))};
const ui=async()=>{const html=require('./hook').html();
 const http=require('http'),srv=http.createServer((q,r)=>{try{if(q.url==='/'){r.setHeader('content-type','text/html; charset=utf-8');return r.end(html)}r.setHeader('content-type','image/webp');r.end(fs.readFileSync(R+q.url.slice(1)))}catch(e){r.statusCode=404;r.end()}}).listen(0);await new Promise(r=>srv.once('listening',r));
 const c=await b.newContext({viewport:{width:390,height:822},deviceScaleFactor:3,reducedMotion:'reduce'}),g=await c.newPage();await g.goto('http://localhost:'+srv.address().port+'/');
 await g.addStyleTag({content:'*{animation:none!important;transition:none!important}::-webkit-scrollbar{display:none}'});await g.evaluate(()=>{__q.start();__q.tab('today')});await g.waitForTimeout(500);await g.screenshot({path:out+'/today.png'});
 const D=await g.evaluate(()=>({brand:__q.ART.brand,plants:[0,1,2,3,4,5,6].map(k=>[1,2,3,4,5].map(s=>__q.plant(s,k))),v:__q.lesson('94-1').v[5],n:__q.end(6)}));
 await g.evaluate(()=>{document.body.innerHTML='<div id="z"></div>';document.documentElement.style.background=document.body.style.background='transparent'});await g.addStyleTag({content:'html,body{background:transparent!important}body::before,body::after{display:none!important}#z{position:absolute;left:0;top:0;display:inline-block;padding:14px}'});
 const cut=async(n,h,st='')=>{await g.evaluate(([h,st])=>{const z=document.getElementById('z');z.style.cssText=st;z.innerHTML=h},[h,st]);await g.waitForTimeout(60);await g.locator('#z').screenshot({path:`${out}/${n}.png`,omitBackground:true})};
 for(let k=0;k<7;k++)for(let s=1;s<=5;s++)await cut(`pl${k}${s}`,`<div style="width:180px">${D.plants[k][s-1].replace('<svg','<svg style="width:180px;display:block"')}</div>`);
 const card=(t,x)=>`<div style="width:300px;background:#f6f0de;border-radius:22px;padding:16px 18px;color:#24382c;font:600 17px/1.75 UI,sans-serif">${t?`<b style="display:block;font:700 19px/1.5 KU,UI;color:#8a5a14">${t}</b>`:''}${x}</div>`;
 await cut('card1',card('معنى اللوحة','مركب بلغ به الله البر. كل نعمة عندك مركب مثله، حُملت فيه وأنت لا ترى الموج.'));
 await cut('card2',card('معنى اللوحة','شمس وسحاب في سماء واحدة. لم ينتظر الضوء ذهاب الغيم، جاء معه.'));
 await cut('ayah',`<div style="background:#24463c;border-radius:22px;padding:10px 26px 16px;color:#fdf8e8;text-align:center"><div style="font:30px/2 AQ,AT">${D.v} ${D.n}</div><div style="font:600 14px/1.2 UI;opacity:.85;padding-top:8px">سورة الشرح</div></div>`);
 await cut('card3',card('','<b style="font:700 21px KU,UI">بستان أسبوعك</b>، زرعة لكل يوم'),'');
 await cut('btn',`<div style="background:#f7f8ea;border-radius:18px;padding:13px 34px;color:#1f3d2b;font:700 22px UI">ابدأ الدرس</div>`);
 await cut('logo',`<div style="width:130px">${D.brand.replace('<svg','<svg style="width:130px;display:block"')}</div>`);
 await cut('name',`<div style="font:700 58px/1.15 KU;color:#2c5a3a;text-align:center;white-space:nowrap;padding:6px 8px 12px">عشر دقائق</div>`);await cut('name2',`<div style="font:700 44px/1.15 KU;color:#a8432b;text-align:center;white-space:nowrap;padding:6px 8px 12px">مع القرآن</div>`);
 for(const [i,t] of ['خلف كل درس لوحة','نعمة حُملت فيها','الضوء جاء معه','بذرة كل يوم','افتح لوحة اليوم'].entries())await cut('h'+i,`<div style="font:700 40px/1.2 KU;color:${['#2c5a3a','#1f5f78','#a8432b','#6d4a2c','#2c5a3a'][i]};white-space:nowrap;padding:4px 8px 12px">${t}</div>`);
 srv.close()};
await Promise.all([paint(),ui()]);await b.close()})().catch(e=>{console.error(e);process.exit(1)})
