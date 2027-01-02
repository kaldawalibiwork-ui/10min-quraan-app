const a=__app;a.setS({done:{},half:{},cards:{},notes:{},acts:{},mins:{},seen:true,mode:'day'});a.setTab('allim');a.draw();await w(900);
const au=document.querySelector('audio');log.push('عنصر الصوت '+!!au);
const go=async k=>{document.querySelector(`[data-fk="${k}"]`).click();await w(400);document.querySelector('[data-fl]').click();await w(3500);const x=au||{};log.push(k+' زر:'+document.querySelector('[data-fl]').textContent.trim()+' src '+(x.src||'').split('/').slice(-2).join('/')+' موضع '+(x.currentTime||0).toFixed(1)+' متوقف '+x.paused+' رسالة '+document.getElementById('fms').textContent);};
await go('Q');await go('M');
document.querySelector('[data-fl]').click();await w(400);log.push('بعد الإيقاف متوقف '+(au&&au.paused)+' زر:'+document.querySelector('[data-fl]').textContent.trim());
document.querySelector('[data-fl]').click();await w(1500);document.querySelector('[data-tab="today"]').click();await w(600);log.push('بعد ترك الصفحة متوقف '+(au&&au.paused));
