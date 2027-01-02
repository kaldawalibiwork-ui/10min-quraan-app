const a=__app,L=a.L;const d={};L.slice(0,9).forEach(l=>d[l.id]='2026-12-30');a.setS({done:d,half:{},cards:{},notes:{},acts:{},mins:{},seen:true,mode:'day'});
const cl=async s=>{const e=document.querySelector(s);if(!e){log.push('مفقود '+s);return}e.click();await w(700)};
a.setTab('allim');a.draw();await w(900);await shot('p1');log.push('عرض '+document.documentElement.scrollWidth+'/'+innerWidth);
for(const k of ['Q','T','S','D','M','H']){await cl(`[data-fk="${k}"]`);const g=document.getElementById('fgo');log.push(k+(g.disabled?' معطل':' جاهز')+' خطوات'+document.querySelectorAll('.fhw li').length+' استماع'+!!document.querySelector('[data-fl]'))}
await cl('[data-fk="Q"]');await cl('[data-fe="1"]');await w(500);log.push('زر: '+document.getElementById('fgo').textContent.trim(),'وجهان '+document.querySelectorAll('[data-fp]').length);await shot('p2');
await cl('[data-fp="1"]');await shot('p3');
document.querySelector('.fhw').scrollIntoView();await w(300);await shot('p4');scrollTo(0,99999);await w(300);await shot('p5');log.push('محفوظ ft '+a.S?.ft);
