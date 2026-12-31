// شاشة التطبيق على زمن المقطع نفسه: فجر، ظهر، غروب، ليل
const ID='94-1',ev=[
[0,'do',async a=>{await a.mode('day');await a.tab('today')}],
[3.6,'tap','.hero [data-open]'],[3.85,'go',async a=>{await a.open(ID,1,0)},{d:.45}],
[4.9,'scroll',150,{d:1.3}],[6.5,'go',async a=>{await a.open(ID,2,0)},{d:.4}],[7.2,'scroll',150,{d:1.5}],
[8.5,'go',async a=>{await a.open(ID,4,1)},{d:.4}],[9.6,'scroll',330,{d:2.4}],
[12.3,'go',async a=>{await a.E("S.mode='night';applyMode();0");await a.open(ID,5,0)},{k:'fade',d:.5}],
[15.7,'go',async a=>{await a.tab('today')},{k:'fade',d:.5}],[18.6,'tap','.hero [data-open]']];
module.exports={w:390,h:844,dpr:3,st:44,sb:20,sn:8,fps:30,dur:20,ev,over:t=>({clock:t<4.9?'5:12':t<8.7?'1:20':t<12.4?'5:48':'9:30'})};
