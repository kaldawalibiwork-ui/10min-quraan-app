"""يدمج تحديثات المستودع في نسخة الجوال. merge.py <مجلد المستودع> <الناتج> [dbg]"""
import re,sys,json,hashlib,base64,os
R,OUT=sys.argv[1:3];DBG=len(sys.argv)>3
rd=lambda p:open(p,encoding='utf8',newline='').read()
t=rd(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.html'));h=rd(R+'/quran.html')
def r(a,b,c=1):
    global t
    n=t.count(a);assert n==c,(n,a[:90]);t=t.replace(a,b)
DT=re.compile(r'(<script id="data" type="application/json">)(.*?)(</script>)',re.S)
# ١) الدروس: المستودع كله، بعد التثبت أن غير القصص لم يتغير فيما عندنا
o,n=json.loads(DT.search(t)[2]),json.loads(DT.search(h)[2])
for a,b in zip(o['lessons'],n['lessons']):
    # يُسمح بتغير ترتيب الكلمات وعلامة «موضع الشاهد» (h.c)، وما سواهما لا يتغير دون نظر
    nz=lambda l:{k:(sorted(v) if k=='g' else [{i:j for i,j in y.items() if i!='c'} for y in v] if k=='h' else v) for k,v in l.items() if k!='tad'}
    assert nz(a)==nz(b),(a['s'],a['a'])
assert all(n['alt'].get(k)==v for k,v in o['alt'].items()) and all(n['surahs'].get(k)==v for k,v in o['surahs'].items())
# قصص أعيدت كتابتها عندنا (tadabbur-new.txt)، بفحوص build.py نفسها
MK=re.compile('[\u0610-\u061a\u064b-\u065f\u06d6-\u06ed\u0640\u200e\u200f\ufeff]')
skel=lambda s:re.sub('[اأإآٱىيوؤئء ]','',re.sub(r'\s+',' ',MK.sub('',s).replace('\u0670','')).replace('ة','ه'))
tok=lambda x:' '.join(w for w in map(skel,x.replace('،',' ').replace('الليل','اليل').split()) if w)
NEW=0
for b in re.split(r'(?m)^T ',rd(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tadabbur-new.txt')))[1:]:
    head,*ps=b.strip().split('\n');ref,v,title,*keys=[x.strip() for x in head.split('|')]
    l=[x for x in n['lessons'] if [str(x['s']),str(x['a'])]==ref.split()];assert len(l)==1,ref
    l=l[0];cut=ps.index('--');inl=[x[2:] for x in ps if x[:2]=='@ '];bl=[x[2:] for x in ps if x[:2]=='> ']
    assert int(l['a'])<=int(v)<=int(l['b']) and len(keys)==2 and ps[cut-1][:2]=='= ' and ps[cut+1][:2]=='^ ' and ps[-1][:2]=='~ ' and len(bl)==1,ref
    assert len(set(keys+inl))==len(keys+inl) and set(keys+inl)<=set(n['alt']),(ref,keys+inl)
    here=tok(' '.join(re.sub(r'\s+',' ',MK.sub('',x)) for x in l['v']))
    left=[]
    def ay(m):
        if all(tok(x) and f' {tok(x)} ' in f' {here} ' for x in m[1].split('. ')):return '{'+m[1]+'}'
        left.append(m[1]);return m[0]
    waz=[re.sub('"([^"]+)"',ay,x) for x in ps[cut+2:-1] if x[:2]!='> '];st=[re.sub('"([^"]+)"',ay,x) for x in ps[:cut]]
    assert '{' in ''.join(st[:-1]),ref
    l['tad']=[int(v),title,keys,st[:-1],waz,ps[-1][2:],l['tad'][6],ps[cut+1][2:],bl[0],st[-1][2:]];NEW+=1
    if left:print('كلام عادي بين علامتي تنصيص',ref,left)
print('قصص معادة:',NEW)
# ١ب) تصحيحات المراجعة: tashih.jsonl، كل سطر {ref,q,f}. الموضع درس «سورة آية» أو T لنص الواجهة
def walk(x,q,f,c):
    if isinstance(x,str) and q[:1]=='=':c[0]+=x==q[1:];return f if x==q[1:] else x   # «=نص» يطابق الحقل كاملًا
    if isinstance(x,str):c[0]+=x.count(q);return x.replace(q,f)
    if isinstance(x,list):return [walk(y,q,f,c) for y in x]
    if isinstance(x,dict):return {k:(y if k=='v' else walk(y,q,f,c)) for k,y in x.items()}
    return x
TS=[json.loads(x) for x in rd(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tashih.jsonl')).split('\n') if x.strip()];BAD=[]
for x in TS:
    if x['ref'][0]=='T':continue
    s,a=map(int,x['ref'].split());i=next(i for i,l in enumerate(n['lessons']) if (l['s'],l['a'])==(s,a));c=[0]
    y=walk(n['lessons'][i],x['q'],x['f'],c)
    if c[0]!=x.get('n',1):BAD.append((c[0],x));continue
    n['lessons'][i]=y
# كلمات قبلها نفي أو نهي (nafy.txt): يظهر ما قبلها عند لمس الكلمة، g[3] = عدد الكلمات السابقة
_c=lambda x:re.sub('[\u0610-\u061a\u064b-\u065f\u06d6-\u06ed\u0640\u0670]','',x).replace('ٱ','ا')
for ln in rd(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nafy.txt')).split('\n'):
    if not ln.strip():continue
    rf,w,k=ln.split(' ');s,a=map(int,rf.split(':'));hit=[g for l in n['lessons'] if l['s']==s for g in l['g'] if l['a']+g[0]==a and _c(l['v'][g[0]].split(' ')[g[1]])==w]
    assert len(hit)==1 and hit[0][1]>=int(k),(ln,len(hit));hit[0].append(int(k))
for l in n['lessons']:
    here=tok(' '.join(re.sub(r'\s+',' ',MK.sub('',x)) for x in l['v']))
    for m in re.findall(r'\{([^}]*)\}',json.dumps(l['tad'],ensure_ascii=False)):
        if not all(tok(x) and f' {tok(x)} ' in f' {here} ' for x in m.split('. ')):BAD.append(('آية',l['s'],l['a'],m))
if BAD:json.dump(BAD,open('/dev/stderr','w'),ensure_ascii=False,indent=0);sys.exit('تصحيحات لم تطابق %d'%len(BAD))
print('تصحيحات:',len(TS))
SN={'الإنشقاق':'الانشقاق','الإنفطار':'الانفطار','الانسان':'الإنسان'}
n['surahs']=json.loads(re.sub('|'.join(SN),lambda m:SN[m[0]],json.dumps(n['surahs'],ensure_ascii=False)))
raw=json.dumps(n,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c');t=DT.sub(lambda m:m[1]+raw+m[3],t,1)
stg=lambda s:re.search(r"const STG=\[.*?\]\.filter",s)[0]
r(stg(t),stg(h))
# لوحات الدروس الجديدة
P=re.compile(r'^\.p-([\w-]+)\{background-image:url\(quran-pics/\1\.webp\)\}$',re.M)
mine=set(P.findall(t));new=[x for x in P.findall(h) if x not in mine]
r('.p-yard{background-image:url(quran-pics/yard.webp)}\n','.p-yard{background-image:url(quran-pics/yard.webp)}\n'+''.join(f'.p-{x}{{background-image:url(quran-pics/{x}.webp)}}\n' for x in new))
# إطار شجرة البستان .fr كان يصيب إطار رسم الشرح (.vis .fr) فتغطي الصورة الشاشة
r('.fr{position:absolute;inset:0;width:100%;height:100%;','.spot .fr{position:absolute;inset:0;width:100%;height:100%;')
t,k=re.subn(r'(?<=[}\n])\.fr\{filter:none\}','.spot .fr{filter:none}',t);assert k==1,k
# ٢) الشريط السفلي والهوامش
r('main,main.pad{padding-bottom:112px}','main,main.pad{padding-bottom:84px}')
r('gap:2px;padding:6px 6px calc(6px + env(safe-area-inset-bottom,0px))','gap:2px;padding:4px 6px calc(4px + env(safe-area-inset-bottom,0px))')
r('border-radius:16px;padding:6px 2px;font-size:13px;color:var(--mute);display:grid;justify-items:center;gap:1px;line-height:1.4}nav svg{width:31px;height:31px;','border-radius:14px;padding:4px 2px 3px;font-size:12px;color:var(--mute);display:grid;justify-items:center;gap:0;line-height:1.35}nav svg{width:26px;height:26px;')
r('nav [aria-current] svg{transform:scale(1.12)}','')
r('max(18px,4vw) 190px}.foot{','max(18px,4vw) calc(var(--ft,166px) + 24px)}.foot{')
r('background:var(--bg);padding:12px max(18px,4vw) calc(16px + env(','background:var(--bg);padding:10px max(18px,4vw) calc(10px + env(')
r('--sb:var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px))}','--sb:var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px));--sn:var(--sb)}\n/* خط الآيفون السفلي يشغل 13px من 34px، فيكفي أن تعلوه الأزرار */\n:root.ios{--sn:max(0px,calc(var(--sb) - 15px))}\nmain,main.pad{padding-bottom:calc(84px + var(--sn))}')
r('nav{padding-bottom:calc(6px + var(--sb))}','nav{padding-bottom:calc(4px + var(--sn))}')
r('.foot{padding-bottom:calc(16px + var(--sb))}','.foot{padding-bottom:calc(10px + var(--sn))}')
# أيقوناتنا المرسومة باليد باقية، أصغر قليلًا
r('nav button{font-size:12.5px;padding:7px 0 5px;gap:3px}nav .a{width:36px;height:36px;','nav .a{width:30px;height:30px;')
r('nav button{min-width:0;padding:7px 0 5px}nav .a{width:42px;height:42px}','nav button{min-width:0}nav .a{width:30px;height:30px}')
r('nav [aria-current] .a{transform:scale(1.1);filter:none}','nav [aria-current] .a{transform:none;filter:none}')
r('<main style="padding-bottom:70px">','<main>')
r('function draw(){const a=sig();paint();refocus(a)}',"/* ارتفاع الشريط السفلي كما هو على الشاشة، فلا يختفي تحته آخر النص */\nconst footH=()=>{const f=app.querySelector('.foot');if(f)document.documentElement.style.setProperty('--ft',f.offsetHeight+'px')};\naddEventListener('resize',footH);document.fonts?.ready.then(footH);\nfunction draw(){const a=sig();paint();footH();refocus(a)}")
r("const droid=Cap?.getPlatform?.()==='android'","document.documentElement.classList.toggle('ios',Cap?.getPlatform?.()==='ios');\nconst droid=Cap?.getPlatform?.()==='android'")
# ٣) الميكروفون
r("mr.ondataavailable=e=>ch.push(e.data)","mr.ondataavailable=e=>{if(e.data.size)ch.push(e.data)}")
r("recU=URL.createObjectURL(new Blob(ch,{type:mr.mimeType}));mr=null;if(ses?.step===6)draw()}","const bl=new Blob(ch,{type:mr.mimeType});recU=bl.size?URL.createObjectURL(bl):'';mr=null;if(ses?.step===6){if(!recU)ses.msg='انقطع التسجيل ولم يصل صوت. اضغط \"ابدأ التسجيل\" مرة أخرى.';draw()}}")
# ٤) العبارات
r('data-hush>اسكت معها نصف دقيقة','data-hush>تأملها نصف دقيقة')
r('لا تفوّت اللي جاء','لا تفوّت ما جاء')
r('القصص كُتبت باللهجة على لسان أشخاص متخيَّلين','القصص عن أشخاص متخيَّلين')
# ٥) السور: الفاتحة ثم من الناس رجوعًا، وكذلك زرا السابقة والتالية
r('<div class="surs">${MNM.map((x,i)=>{const n=i+1,has=SUR.includes(n);','<div class="surs">${SORD.map(n=>{const i=n-1,x=MNM[i],has=SUR.includes(n);')
r('على ترتيب مصحف المدينة النبوية، طبعة مجمع الملك فهد. والرقم تحت كل سورة صفحتها في المصحف.','الفاتحة، ثم من سورة الناس رجوعًا إلى البقرة. والرقم تحت كل سورة صفحتها في مصحف المدينة النبوية، طبعة مجمع الملك فهد.')
i=t.index('const surNav=n=>');j=t.index('\n',i)
t=t[:i]+"""const SORD=[1,...Array.from({length:113},(_,i)=>114-i)];
const surNav=n=>{const k=SORD.indexOf(n),a=SORD[k-1],b=SORD[k+1];return `<div class="row sb"><button class="b" data-su="${a||0}" ${a?'':'disabled'}>${a?'سورة '+MNM[a-1]:'السابقة'}</button><button class="b" data-su="${b||0}" ${b?'':'disabled'}>${b?'سورة '+MNM[b-1]:'التالية'}</button></div>`};"""+t[j:]
# ٦) مدينة النور: لوحة الصفحة الأولى
r('function vToday(){\n',rd(os.path.join(os.path.dirname(os.path.abspath(__file__)),'city.js'))+'function vToday(){\n')
r("<header class=\"hero tdy\">${cover(l,'ken')}${live(COV[l.id])}",'<header class="hero tdy">${city()}')
r('<p class="cap"><b>معنى اللوحة:</b> ${esc(l.tad[7])}</p>`}</div></div></header>\n  <main class="pad today">','${cityT()}`}</div></div></header>\n  <main class="pad today">')
# @@ ظل أخف فوق المدينة
r('.gbg{position:absolute;','.hero.tdy{min-height:max(min(72vh,650px),min(84vh,545px))!important;min-height:max(min(72dvh,650px),min(84dvh,545px))!important}.hero.tdy .fx.st{bottom:58%}.hero.tdy .fx.st i{width:2.5px;height:2.5px}.hero.tdy::after{background:linear-gradient(color-mix(in srgb,var(--dp) 46%,#0000),#0000 20%,#0000 42%,color-mix(in srgb,var(--dp) 60%,#0000) 57%,color-mix(in srgb,var(--dp) 88%,#0000) 76%,var(--dp))!important}@media(max-width:350px){.hero.tdy::after{background:linear-gradient(color-mix(in srgb,var(--dp) 72%,#0000),color-mix(in srgb,var(--dp) 55%,#0000) 30%,color-mix(in srgb,var(--dp) 90%,#0000) 62%,var(--dp))!important}}.cty{background:linear-gradient(#0f2146,#2a4468);position:absolute;inset:0;width:100%;height:100%;z-index:-2}.gbg{position:absolute;')
for x in TS:
    if x['ref'][0]=='T':r(x['q'],x['f'],x.get('n',1))
# ٧) علّمه: بنك الفوائد من faida.txt والدروس، والتبويب، والحفظ
r("${words(l.v[g[0]])[g[1]]}</b> ${esc(g[2])}</p>`","${words(l.v[g[0]])[g[1]]}</b> ${esc(g[2])}${g[3]?`<br><span class=\"mute\">وقبلها في الآية: <span class=\"q\">${words(l.v[g[0]]).slice(g[1]-g[3],g[1]).join(' ')}</span></span>`:''}</p>`")
def bank(L):
    """dars.txt + ayat.json: دروس صغيرة ستة أنواع، مرتبة بالتناوب بين الأنواع"""
    AY=json.loads(rd(os.path.join(BT,'ayat.json')));cl=lambda x:re.sub('[\u0610-\u061a\u064b-\u065f\u06d6-\u06ed\u0640\u0670]','',x);K={k:[] for k in 'QTSDMH'}
    SRC={'م':'التفسير الميسر','ج':'الجلالين','ب':'البغوي','و':'الوسيط'};num=lambda n:''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] for c in str(n))
    def verse(ref,hl):
        z=re.fullmatch(r'(\d+):(\d+)(?:-(\d+))?(?:\[(\d+)-(\d+)\])?',ref);s,a=int(z[1]),int(z[2]);b=int(z[3] or a);o=[];sm=[]
        for v in range(a,b+1):
            u,q=AY[f'{s}:{v}'];u,q=u.split(' '),q.split(' ');g=[];k=0      # g: كل كلمة عثمانية مع مواضعها في المبسط
            for w in u:
                n=2 if k<len(q) and q[k] in('يا','ها') and cl(w)!=q[k] else 1;g.append((w,range(k,k+n)));k+=n
            assert k==len(q),(ref,k,len(q))
            lo=int(z[4]) if z[4] and v==a else 0;hi=int(z[5]) if z[5] and v==b else len(q)-1
            assert lo<=hi<len(q),ref
            x=[w for w,r in g if r[0]>=lo and r[-1]<=hi];sm+=[(cl(q[r[0]]) if len(r)==1 else cl(q[r[-1]]),w) for w,r in g if r[0]>=lo and r[-1]<=hi]
            if v==b and hi<len(q)-1 and not cl(x[-1]).strip():x.pop()       # علامة وقف في آخر المقتطع
            o.append(' '.join(x).replace('۞','').strip()+(' \u06dd'+num(v) if v<b else ''))
            if v==b:full=hi>=len(q)-1
        y=dict(s=s,a=a,v=re.sub(' (?=[\u06d6-\u06dc])','',' '.join(o)))
        if b>a:y['b']=b
        if (z[4] and int(z[4])) or not full:y['p']=1
        if not full:y['e']=1
        if hl:
            h=hl.split(' ');ws=[w for w,_ in sm];at=[i for i in range(len(ws)-len(h)+1) if ws[i:i+len(h)]==h]
            ix=list(range(at[0],at[0]+len(h))) if at else [ws.index(x) for x in h]      # كلمات متجاورة، وإلا فكل كلمة في موضعها
            mk=lambda i:sm[i][1]+(sm[i+1][1] if i+1<len(sm) and not ws[i+1].strip() else '')
            y['w']=' '.join(mk(i) for i in ix);y['z']=hl
            assert set(y['w'].split(' '))<=set(y['v'].split(' ')),(ref,hl,y['w'],y['v'])
        return y
    src=lambda c:'، و'.join(SRC[x] for x in c)
    for ln in rd(os.path.join(BT,'dars.txt')).split('\n'):
        ln=ln.strip()
        if not ln or ln[0]=='#':continue
        k,q=ln.split(' ',1);p=[y.strip() for y in q.split('|')];n={'Q':6,'T':6,'M':5,'S':4,'D':5,'H':5}[k];assert len(p)==n and (k=='H' or all(p[:5])),ln
        for x in re.findall(r'\{([^}]*)\}',ln):
            assert any(tok(x) in tok(re.sub(r'\s+',' ',cl(y))) for l in L for y in l['v']) or any(tok(x) in tok(q) for _,q in AY.values()),('آية',x)
        if k=='Q':y={**verse(p[0],p[1]),'n':p[2],'x':p[3],'m':p[4],'c':src(p[5])}
        elif k=='T':y={**verse(p[0],p[1]),'n':p[2],'x':p[3],'m':p[4],'c':'رواية حفص عن عاصم'+('. المرجع: '+p[5] if p[5] else '')}
        elif k=='S':y={**verse(p[0],''),'q':p[1],'x':p[2],'c':src(p[3])}
        elif k=='D':y={**verse(p[0],''),'q':p[1],'x':p[2],'t':p[3],'c':src(p[4])}
        elif k=='M':
            y=dict(s=int(p[0].split()[0]),a=1,b={1:7,91:15,93:11,94:8,99:8,102:8,103:3,106:4,107:7,108:3,110:3,113:5}[int(p[0].split()[0])],t=p[1],x=p[2],i=[[z.strip() for z in st.split(' : ')] for st in p[3].split(' ; ')],m=p[4],c='التفسير الميسر')
            assert all(len(z)==2 for z in y['i']),ln
        else:y=dict(r=p[0],n=p[1],v=p[2],t=p[4],**({'g':p[3]} if p[3] else {}))
        K[k].append({'k':k,**y})
    N=sum(map(len,K.values()));out=[]
    for k,a in K.items():
        for i,y in enumerate(a):out.append(((i+.5)/len(a),'QTSDMH'.index(k),y))
    return [y for *_,y in sorted(out,key=lambda z:z[:2])]
BT=os.path.dirname(os.path.abspath(__file__));FAI=bank(n['lessons'])
r('function vMe(){',rd(os.path.join(BT,'allim.js')).replace('/*SHIAR*/',base64.b64encode(open(os.path.join(BT,'shiar.png'),'rb').read()).decode()).replace('/*FAIDA*/[]',json.dumps(FAI,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))+'function vMe(){')
r("me:['رحلتي',vMe],","allim:['علّمه',vAllim],me:['رحلتي',vMe],")
r('ART.pray=ART.sal;','ART.pray=ART.sal;ART.allim=ART.link;')
r("when:'',seen:false});","when:'',seen:false,tch:{},ft:0});")
r("f.at=num(o.at,","f.tch=map(o.tch,(v,k)=>D8.test(k)?Math.floor(num(v,0,999,0)):undefined);f.ft=Math.floor(num(o.ft,0,47,0));f.at=num(o.at,")
r("  S=r;\n}","  r.tch={...a.tch};for(const d in b.tch)r.tch[d]=Math.max(r.tch[d]||0,b.tch[d]||0);\n  S=r;\n}")
r("  if(has('grow'))return grow();","  if(has('grow'))return grow();\n  if(fTap(d,has))return;")
r("if(has('tab')){tab=d.tab;","if(has('tab')){tab=d.tab;FI.l=0;FI.p=0;FI.ok=0;FI.msg='';")
r("طبّق عملك في يومك، ثم عد وأخبرنا.</p>'}","طبّق عملك في يومك، ثم عد وأخبرنا.</p>'}${fOf(l)>=0?`<div class=\"tile row\" style=\"flex-wrap:nowrap;gap:16px\"><p style=\"flex:1\"><b>علّم غيرك ما تعلمته.</b> بطاقة جاهزة من هذا الدرس.</p><button class=\"b\" style=\"flex:none;background:var(--bg)\" data-fal=\"${fOf(l)}\">علّمه</button></div>`:''}")
r('.gbg{position:absolute;','.alm{display:grid;gap:20px;max-width:680px;margin:auto}.alt{text-align:center;display:grid;gap:2px;}.alq{font:400 27px/1.7 AT,serif;color:var(--acc)}.fpr{display:flex;justify-content:center;gap:8px}.fpr button{min-height:44px;border:0;border-radius:22px;padding:6px 20px;background:var(--soft);color:var(--ink);font-weight:600}.fpr [aria-pressed=true]{background:var(--pri);color:var(--on)}.fhw .b{margin-top:16px;background:var(--pri);color:var(--on)}.fhw ol{margin:0;padding:0;list-style:none;counter-reset:f;display:grid;gap:14px}.fhw li{counter-increment:f;position:relative;padding-inline-start:46px;line-height:1.85}.fhw li::before{content:counter(f,arabic-indic);position:absolute;inset-inline-start:0;top:0;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:var(--pri);color:var(--on);font-weight:650;line-height:1}.chp{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin-inline:calc(-1*max(18px,5vw));padding:2px max(18px,5vw)}.chp button,.fth button{flex:none;min-height:44px;border:0;border-radius:22px;padding:8px 18px;background:var(--soft);color:var(--ink);font-weight:550}.chp [aria-pressed=true]{background:var(--pri);color:var(--on)}.fbx{display:flex;align-items:center;justify-content:center;gap:clamp(6px,3vw,18px)}.fbx canvas{height:min(50vh,500px);aspect-ratio:9/16;border-radius:22px;box-shadow:0 10px 34px #1a241833;flex:none;background:var(--soft)}.fbx canvas.sq{height:auto;width:min(56vw,420px);aspect-ratio:1}.fbx .ic{flex:none;background:var(--soft);color:var(--ink);font-size:24px}.fth{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}.fth button{background:none;padding:4px 0;display:grid;justify-items:center;gap:6px;font-size:13px;border-radius:14px}.fth i{width:44px;height:60px;border-radius:12px;border:1px solid var(--line)}.fth [aria-pressed=true]{font-weight:750;color:var(--acc)}.fth [aria-pressed=true] i{outline:3px solid var(--acc);outline-offset:2px}#fgo{margin-bottom:14px}#fgo:disabled{opacity:.55}.gbg{position:absolute;')
if DBG: r('applyMode();draw();bars();\n}\n</script>','window.__app={get S(){return S},setS(o){S=tidy(o);applyMode()},setG(g){G=tidyG(g)},getG:()=>G,setTab(x){tab=x;ses=null;tl=null},draw,paint,open(i,p){open(i,p)},get ses(){return ses},set ses(v){ses=v},setTl(v){tl=v},plan,panel,half,L,STG,cards,recT,setCap(){},bars};\napplyMode();draw();bars();\n}\n</script>')
js=re.findall(r'<script>(.*?)</script>',t,re.S);assert len(js)==1
t,k=re.subn(r"'sha256-[^']+'","'sha256-"+base64.b64encode(hashlib.sha256(js[0].encode()).digest()).decode()+"'",t);assert k==1,k
open(OUT,'w',encoding='utf8',newline='').write(t);open('/dev/stdout','w').write(f"ok {len(n['lessons'])} درسًا، {len(new)} لوحة، {len(t)}\n")
