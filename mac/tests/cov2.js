/* هل يغطي شيءٌ نص الدرس؟ كل خطوات الدروس، الجزء 2 من ٣ */
const a=__app,bad=[];let n=0;const cs=new CSSStyleSheet();cs.replaceSync('*,*::before,*::after{transition:none!important;animation:none!important}');document.adoptedStyleSheets=[cs];
a.setS({done:{},half:{},cards:{},notes:{},acts:{},mins:{},seen:true,mode:'day',min:30});
for(let i=2;i<a.L.length;i+=3){a.open(i);let g=0;while(a.ses&&a.ses.step<8&&g++<40){a.draw();scrollTo(0,0);const m=q('#app main'),bar=(q('.foot')||{getBoundingClientRect:()=>({top:innerHeight})}).getBoundingClientRect().top;
 if(m)for(const e of m.querySelectorAll('h1,h2,h3,p,.q')){if(!e.innerText?.trim()||!e.checkVisibility({checkOpacity:true}))continue;const r=e.getBoundingClientRect();if(r.top<160||r.bottom>bar-4||!r.width)continue;n++;const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(t&&!e.contains(t)&&!t.contains(e)){bad.push(a.L[i].id+' خ'+a.ses.step+' '+e.innerText.slice(0,20)+' تحت '+t.className);break}}
 const s=a.ses.step,nx=q('[data-next]')||q('.foot .go:not([disabled])');if(nx&&!nx.disabled)nx.click();else a.ses.step=a.ses.st.find(x=>x>s)||8}a.ses=null}
log.push('نصوص '+n,bad.length,bad.slice(0,8));
