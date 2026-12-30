/* hook.js: يقرأ quran.html ويضيف إليه، في الذاكرة فقط، دوال مسماة يستعملها التسجيل. الملف المنشور لا يتغير */
const fs=require('fs'),path=require('path'),R=process.env.APP||path.resolve(__dirname,'../../..')+'/';
const show=`const top_=()=>{draw();scrollTo(0,0)};window.__q={ART,plant,end,
lesson:id=>L.find(l=>l.id===id),
start(){S.seen=true;S.min=10;S.mode='day';applyMode()},
mode(m){S.mode=m;applyMode()},
tab(t){tab=t;ses=null;top_()},
open(id,step,k){ses=null;open(L.findIndex(l=>l.id===id));ses.rn=0;ses.step=step;ses.c=k;top_()},
past(id){const n=L.findIndex(l=>l.id===id);for(let k=1;k<=n;k++)if(k%6)S.mins[plus(day(),-k)]=10;for(let i=0;i<n;i++){const d=plus(day(),-(n-i));S.done[L[i].id]=S.mins[d]?d:d===plus(day(),-1)?d:plus(d,1)}delete S.mins[day()];S.cards={};S.wk=undefined;tab='today';top_()},
done(id){S.done[id]=day();S.mins[day()]=10;tab='today';ses=null;top_()}};`;
exports.R=R;
exports.html=()=>{const s=fs.readFileSync(R+'quran.html','utf8'),o=s.replace(/<meta http-equiv="Content-Security-Policy"[^>]*>/,'').replace(/applyMode\(\);draw\(\);\n\}\n<\/script>/,m=>show+m);if(!o.includes('window.__q='))throw Error('تغير آخر سكربت الصفحة: حدث hook.js');return o};
