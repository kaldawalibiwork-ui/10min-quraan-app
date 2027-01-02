const a=__app,L=a.L,base={done:{},half:{},cards:{},notes:{},acts:{},mins:{},seen:true,mode:'day',min:30};let n=0;const bad=new Set();a.setS(base);
for(let i=153;i<Math.min(204,L.length);i++)for(const p of[0,1,2]){a.setS(p===2?{...base,half:{[L[i].id]:'2026-12-01'}}:p===1?{...base,min:5}:base);
 try{a.open(i);let g=0;while(a.ses&&a.ses.step<8&&g++<80){a.draw();n++;const tx=q('#app').innerText;if(/undefined|NaN|\[object/.test(tx))bad.add(L[i].id+' نص تالف خطوة '+a.ses.step);
  const s=a.ses.step;if(s===4&&p===0&&a.ses.sec===0){}
  const nx=q('[data-next]');if(nx&&!nx.disabled)nx.click();else{const c=[...document.querySelectorAll('.foot [data-exn],.foot .go:not([disabled])')][0];if(c)c.click();else a.ses.step=a.ses.st.find(x=>x>s)||8}}
 if(!a.ses||a.ses.step<8)bad.add(L[i].id+' لم يكتمل '+p+' '+(a.ses&&a.ses.step))}catch(e){bad.add(L[i].id+' '+p+' '+e.message)}}
log.push('خطوات '+n,[...bad].slice(0,12),[...new Set(__e)].slice(0,5));
