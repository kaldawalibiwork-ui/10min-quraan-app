# prep.sh تطبيق أصوات : يجهز اللقطات والخطوط والأصوات في public
node "$2/rec.js" tl.cjs shots && mkdir -p public && for i in 0 1 2 3 4 5 6 7 8; do cp shots/000$i.jpg public/s$i.jpg; done
python3 - "$1/quran.html" <<'P'
import re,sys,base64
t=open(sys.argv[1],encoding='utf8').read()
for n in('KU','UI'): open(f'public/{n}.woff2','wb').write(base64.b64decode(re.search(r'font-family:%s;[^}]*?base64,([^)]+)\)'%n,t)[1]))
P
node brand.cjs "$1"
cp node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-latin-500-normal.woff2 public/PX.woff2
