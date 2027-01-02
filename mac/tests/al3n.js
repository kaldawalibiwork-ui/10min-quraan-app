const a=__app;a.setS({done:{},half:{},cards:{},notes:{},acts:{},mins:{},seen:true,mode:'day'});a.setTab('allim');a.draw();await w(1200);
const F=a.FA||FA,D=a.fDraw||fDraw,c=document.createElement('canvas');const o=[];
for(let i=0;i<F.length;i++)for(const q of[0,1])for(const t of[0,4])for(const h of F[i].k==='H'?[0]:[0,1]){const k=D(c,F[i],{t,r:i&1,q},h);o.push([k,i+1,F[i].k+(h?'س':''),q,t])}
o.sort((x,y)=>x[0]-y[0]);log.push('عدد '+o.length,'فائضة '+o.filter(x=>x[0]<.43).length,o.filter(x=>x[0]<.7).map(x=>x[0].toFixed(2)+' G'+x[1]+x[2]+(x[3]?' مربع':' طويل')+x[4]).join(' ; '));
const m=document.createElement('div');m.style.cssText='position:fixed;inset:0;z-index:99;background:#777;display:grid;grid-template-columns:repeat(6,1fr);gap:4px;align-content:start';document.body.append(m);
const pick=k=>F.findIndex(x=>x.k===k);const P=[['Q',0,0],['Q',1,0],['T',0,0],['T',1,0],['S',0,0],['S',1,0],['D',0,0],['D',1,0],['M',0,0],['M',1,0],['H',0,0],['Q',0,1]];
for(const [j,[k,h,q]] of P.entries()){D(c,F[pick(k)],{t:(j>>1)%6,r:0,q},h);const s=document.createElement('canvas');s.width=c.width/2.4;s.height=c.height/2.4;s.getContext('2d').drawImage(c,0,0,s.width,s.height);s.style.width='100%';m.append(s)}
await w(200);await shot('hard');
