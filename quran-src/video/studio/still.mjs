import {bundle} from '@remotion/bundler';import {renderStill,selectComposition} from '@remotion/renderer';import path from 'path';
const o={browserExecutable:'/opt/pw-browsers/chromium_headless_shell',chromiumOptions:{gl:'swangle'},timeoutInMilliseconds:120000,onBrowserLog:l=>l.type==='error'&&process.stderr.write(l.text.slice(0,300)+'\n')};
const serveUrl=await bundle({entryPoint:path.resolve('src/index.tsx'),publicDir:path.resolve('public')});const c=await selectComposition({serveUrl,id:'video',...o});
for(const t of process.argv.slice(2)){const a=Date.now();await renderStill({composition:c,serveUrl,frame:Math.round(t*30),output:`${process.env.OUT||'st'}/${String(t).padStart(5,'0')}.jpg`,imageFormat:'jpeg',...o});process.stdout.write(`${t} ${Date.now()-a}\n`)}
