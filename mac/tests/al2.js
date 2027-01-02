const a=__app,L=a.L;const d={};L.slice(0,9).forEach(l=>d[l.id]='2026-12-30');a.setS({done:d,half:{},cards:{},notes:{},acts:{},mins:{},seen:true,mode:'day'});
a.setTab('allim');a.draw();await w(900);await shot('page');
const go=document.getElementById('fgo');log.push('زر النشر '+(go.disabled?'معطل':'جاهز'),'عرض '+document.documentElement.scrollWidth+'/'+innerWidth);
scrollTo(0,9999);await w(200);await shot('page2');
const c=document.getElementById('fcv');try{c.toDataURL();log.push('نظيفة')}catch(e){log.push('تلوث '+e.message)}log.push(q('#fms').textContent,typeof navigator.share);
const m=document.createElement('div');m.style.cssText='position:fixed;inset:0;z-index:99;background:#777;display:grid;grid-template-columns:repeat(6,1fr);gap:4px;align-content:start';document.body.append(m);
const ks=['Q','T','S','D','M','H'];window.__m=m;

const pick=async(k,t,r,sq)=>{m.style.display='none';q(`[data-fk="${k}"]`).click();q(`[data-ft="${t}"]`).click();q(`[data-fr="${r}"]`).click();q(`[data-fq="${sq}"]`).click();await w(120);const s=document.getElementById('fcv'),o=document.createElement('canvas');o.width=s.width/3;o.height=s.height/3;o.getContext('2d').drawImage(s,0,0,o.width,o.height);o.style.width='100%';m.append(o)};
for(let t=0;t<6;t++)await pick(ks[t],t,0,0);for(let t=0;t<6;t++)await pick(ks[(t+3)%6],t,1,0);for(let t=0;t<6;t++)await pick(ks[(t+1)%6],t,t%2,1);
m.style.display='grid';await w(200);await shot('styles');
