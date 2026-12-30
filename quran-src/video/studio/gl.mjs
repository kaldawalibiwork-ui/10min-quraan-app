import {openBrowser} from '@remotion/renderer';
for (const gl of ['swangle','angle-egl','egl','swiftshader']) try{const b=await openBrowser('chrome',{browserExecutable:'/opt/pw-browsers/chromium_headless_shell',chromiumOptions:{gl}});console.log(gl,'ok');await b.close({silent:true})}catch(e){console.log(gl,e.message.slice(0,200))}
