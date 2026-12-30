// لقطات ثابتة من التطبيق الحقيقي، لقطة لكل ثانية
const ID=process.env.ID||'94-1';
module.exports={w:390,h:844,dpr:3,st:44,sb:20,fps:1,dur:9,ev:[
[0,'do',a=>a.tab('today')],
[1,'do',a=>a.open(ID,4,0)],[2,'do',a=>a.open(ID,4,1)],[3,'do',a=>a.open(ID,4,2)],
[4,'do',async a=>{await a.open(ID,2,0);await a.E("S.fs=1;applyMode();draw();0")}],
[5,'do',async a=>{await a.E("S.fs=1.45;applyMode();draw();0")}],
[6,'do',async a=>{await a.E("S.fs=1;0");await a.mode('night');await a.E("draw();0")}],
[7,'do',async a=>{await a.mode('day');await a.tab('today');await a.E("panel();0")}],
[8,'do',async a=>{await a.E("dlg.close();S.min=5;0");await a.tab('today')}]]};
