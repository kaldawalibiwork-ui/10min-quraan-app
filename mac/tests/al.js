const a=__app,L=a.L;const d={};L.slice(0,9).forEach(l=>d[l.id]='2026-12-30');a.setS({done:d,half:{},cards:{},notes:{},acts:{},mins:{},seen:true,mode:'day'});
a.setTab('allim');a.draw();await w(900);await shot('page');
const go=document.getElementById('fgo');log.push('زر النشر '+(go.disabled?'معطل':'جاهز'),'عرض '+document.documentElement.scrollWidth+'/'+innerWidth);
scrollTo(0,9999);await w(200);await shot('page2');
const c=document.getElementById('fcv');try{c.toDataURL();log.push('نظيفة')}catch(e){log.push('تلوث '+e.message)}log.push(q('#fms').textContent,typeof navigator.share);
const m=document.createElement('div');m.style.cssText='position:fixed;inset:0;z-index:99;background:#777;display:grid;grid-template-columns:repeat(6,1fr);gap:4px;align-content:start';document.body.append(m);
const ks=['Q','T','S','D','M','H'];window.__m=m;
