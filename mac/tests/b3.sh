# يبني نسختي الفحص والجوال، ثم يفحص فيض النص في صور «علّمه». يُشغّل من جذر المستودع
set -e; cd "$(dirname "$0")/../.."; mkdir -p out/web; cp -R quran-pics out/web/ 2>/dev/null || true
[ -d out/base ] || git worktree add -q out/base f0eb04b; python3 mac/build/merge.py out/base out/web/index.html dbg | tail -1; python3 mac/build/merge.py out/base out/quran-mac.html | tail -1
[ -x out/run ] || swiftc -O mac/tests/run.swift -o out/run
python3 - <<'P'
import re;t=open('out/web/index.html').read();a=',setCap(){},bars};';assert t.count(a)==1
open('out/web/idx3.html','w').write(re.sub(r'<meta[^>]*Content-Security-Policy[^>]*>','',t.replace(a,',setCap(){},bars,FA,fDraw};')))
P
mkdir -p out/shots; cd out; ./run web/idx3.html ../mac/tests/al3n.js shots 1320 900 </dev/null | tail -1
