// تسجيل حي للتطبيق: قصة تنزلق، ولوحات الدروس، والخط يكبر، والسطوع والليل، ثم زر البدء
const ID='94-1',ev=[
[0,'do',async a=>{await a.E("S.done={};for(const l of L.slice(0,4))S.done[l.id]=day();0").catch(()=>{});await a.open(ID,4,1)}],[.35,'scroll',620,{d:1.6}],
[2.1,'go',async a=>{await a.E("S.done={};0");await a.tab('map')},{d:.25}],[2.25,'scroll',1500,{d:1.9}],
[4.2,'go',async a=>{await a.open(ID,2,0)},{d:.25}]];
for(let i=0;i<=9;i++)ev.push([4.75+i*.1,'do',a=>a.E(`S.fs=${1+i*.05};applyMode();draw();0`)]);
ev.push([6.3,'do',a=>a.E("S.fs=1.2;draw();panel();0")]);
for(let i=1;i<=10;i++)ev.push([6.5+i*.07,'do',a=>a.E(`S.dim=${i*4};applyMode();panel();0`)]);
ev.push([7.3,'tap',[60,300]],[7.45,'do',a=>a.E("S.mode='night';S.dim=10;applyMode();draw();panel();0")],[7.95,'go',a=>a.E("dlg.close();0"),{k:'fade',d:.25}],[8.1,'scroll',260,{d:1}],
[9.2,'do',async a=>{await a.E("S.fs=1;S.dim=0;S.min=5;0");await a.mode('day');await a.tab('today')}],[9.9,'scroll',430,{d:.9}],[11,'scroll',0,{d:.8}],[12.3,'tap','.hero [data-open]'],[12.55,'go',async a=>{await a.E("document.querySelector('.hero [data-open]').click();0")},{d:.35}]);
module.exports={w:390,h:844,dpr:2,st:44,sb:20,sn:8,fps:30,dur:14.3,ev};
