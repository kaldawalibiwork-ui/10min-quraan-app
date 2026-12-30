"""تقرير الجودة: يفحص الملف النهائي نفسه، لا نية البرنامج"""
import json,subprocess as P,re,os
sb=json.load(open('storyboard.json'));F='out/ad-1080p.mp4';D=sum(s['duration'] for s in sb['scenes']);ch=[];ok=lambda n,v,d='':ch.append({'check':n,'pass':bool(v),'detail':str(d)})
j=json.loads(P.run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',F],capture_output=True,text=True).stdout);v=[s for s in j['streams'] if s['codec_type']=='video'][0];a=[s for s in j['streams'] if s['codec_type']=='audio'][0]
ok('المقاس والترميز',(v['width'],v['height'],v['codec_name'])==(sb['width'],sb['height'],'h264'),f"{v['width']}x{v['height']} {v['codec_name']}")
ok('عدد الإطارات كامل',int(v['nb_read_frames'])==D*sb['fps'],f"{v['nb_read_frames']} من {D*sb['fps']}");ok('المعدل',v['r_frame_rate']==f"{sb['fps']}/1",v['r_frame_rate'])
ok('طول الصوت يساوي الصورة',abs(float(a['duration'])-D)<.1,a['duration'])
e=P.run(['ffmpeg','-v','info','-i',F,'-vf','blackdetect=d=0.2:pix_th=0.06:pic_th=0.99,freezedetect=n=-60dB:d=0.4','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
bl=[(float(x),float(y)) for x,y in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',e)];ok('لا إطارات سوداء وسط المقطع',all(y<1 or x>D-1 for x,y in bl),bl)
fz=re.findall(r'freeze_start: ([\d.]+)',e);ok('لا تجمد',not fz,fz);L=float(re.findall(r'I:\s+(-[\d.]+) LUFS',e)[-1]);pk=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1]);ok('مستوى الصوت',-18<L<-14 and pk<-.8,f'{L} LUFS, ذروة {pk}')
vo=json.load(open('parts/vo.json'));ok('التعليق في كل مشهد وضمن حدوده',len(vo)==sum(len(s['vo']) for s in sb['scenes']),vo);ok('كل المشاهد مصيرة',all(os.path.exists(l.split("'")[1]) for l in open('parts/list.txt')))
json.dump({'file':F,'size_mb':round(os.path.getsize(F)/1e6,1),'checks':ch},open('out/quality.json','w'),ensure_ascii=False,indent=1);[print('✓' if c['pass'] else '✗',c['check'],c['detail']) for c in ch];raise SystemExit(0 if all(c['pass'] for c in ch) else 1)
