// brand.cjs تطبيق : شعار الموقع صورة شفافة
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage(),t=fs.readFileSync(process.argv[2]+'/quran.html','utf8');
await p.setContent(t.replace(/<meta http-equiv="Content-Security-Policy"[^>]*>/,'').replace(/applyMode\(\);draw\(\);\n\}\n<\/script>/,m=>'window.__e=s=>eval(s);'+m));const s=await p.evaluate(()=>__e('ART.brand'));
const u=await b.newPage({viewport:{width:900,height:900}});await u.setContent('<body style="margin:0;background:none">'+s.replace('<svg','<svg width="900" height="900"')+'</body>');await u.screenshot({path:'public/brand.png',omitBackground:true});await b.close()})();
