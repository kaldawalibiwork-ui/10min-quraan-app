/* node make.mjs [--scene N] : ملف المشاهد JSON ← تصيير كل مشهد وحده ← صوت ← ضم ← تقرير جودة ← MP4
   المشهد الذي لم يتغير لا يعاد تصييره. ويعاد المحاولة مرة إن سقط مشهد. */
import {bundle} from '@remotion/bundler';import {renderMedia,selectComposition} from '@remotion/renderer';import path from 'path';import fs from 'fs';import crypto from 'crypto';import {spawnSync} from 'child_process';
const sb=JSON.parse(fs.readFileSync('storyboard.json','utf8')),arg=process.argv.indexOf('--scene'),only=arg>0?+process.argv[arg+1]:0,PY=process.env.PY||'python3';
const need=['n','template','duration','text','visual','type','camera','lighting','sfx','transition','assets','vo'],bad=[];
sb.scenes.forEach(s=>{need.forEach(k=>k in s||bad.push(`المشهد ${s.n}: ينقصه ${k}`));s.assets.forEach(a=>fs.existsSync('public/'+a)||bad.push('ملف ناقص '+a));s.vo.forEach(v=>fs.existsSync(`voice/${v.id}.wav`)||bad.push('صوت ناقص '+v.id))});if(bad.length){process.stderr.write(bad.join('\n')+'\n');process.exit(1)}
const o={browserExecutable:process.env.CHROME||'/opt/pw-browsers/chromium_headless_shell',chromiumOptions:{gl:'swangle'},timeoutInMilliseconds:180000,logLevel:'error'};
const src=fs.readFileSync('src/world.tsx','utf8')+fs.readFileSync('src/kit.tsx','utf8')+fs.readFileSync('src/Video.tsx','utf8');
const serveUrl=await bundle({entryPoint:path.resolve('src/index.tsx'),publicDir:path.resolve('public')}),composition=await selectComposition({serveUrl,id:'video',...o});fs.mkdirSync('parts',{recursive:true});let a=0;const files=[],log=[];
// كل مشهد في متصفح مستقل، وأطولها أولا، وأربعة في الوقت نفسه
const jobs=[];for(const s of sb.scenes){const f0=Math.round(a*sb.fps),f1=Math.round((a+s.duration)*sb.fps)-1;a+=s.duration;const h=crypto.createHash('sha256').update(src+JSON.stringify(sb.scenes)+s.assets.map(x=>fs.statSync('public/'+x).size)).digest('hex').slice(0,10),f=`parts/${s.n}-${h}.mp4`;files.push(f);
 if(fs.existsSync(f)&&only!==s.n)log.push({scene:s.n,state:'محفوظ'});else jobs.push({s,f,r:[f0,f1]})}
jobs.sort((x,y)=>y.s.duration-x.s.duration);
const worker=async()=>{for(let q;q=jobs.shift();){const {s,f,r}=q,t=Date.now(),tmp=`parts/tmp${s.n}.mp4`;
 for(let k=1;;k++)try{await renderMedia({composition,serveUrl,codec:'h264',crf:12,x264Preset:'veryfast',imageFormat:'jpeg',jpegQuality:95,muted:true,frameRange:r,outputLocation:tmp,concurrency:1,...o});break}catch(e){process.stderr.write(`إعادة المحاولة ${s.n} ${String(e).slice(0,300)}\n`);if(k>1)throw e}
 fs.renameSync(tmp,f);const d=Math.round((Date.now()-t)/1000);log.push({scene:s.n,seconds:d});process.stdout.write(`المشهد ${s.n} تم في ${d} ث\n`)}};
await Promise.all(Array.from({length:+(process.env.J||4)},worker));
fs.writeFileSync('parts/list.txt',files.map(f=>`file '${path.resolve(f)}'`).join('\n'));fs.writeFileSync('parts/jobs.json',JSON.stringify(log));
const run=(c,x)=>{const r=spawnSync(c,x,{stdio:'inherit'});if(r.status)process.exit(r.status)};
run(PY,['audio.py']);run('bash',['mux.sh']);run(PY,['qc.py']);
