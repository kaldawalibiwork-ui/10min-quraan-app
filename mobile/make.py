#!/usr/bin/env python3
"""يحوّل quran.html إلى www/index.html للتطبيق، ويفشل إن تغيّر شيء مما يعتمد عليه.

python3 make.py            يبني مجلد www
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'security'))
from check import set_hash  # noqa: E402

read = lambda *p: open(os.path.join(HERE, *p), encoding='utf-8').read()


def rep(s, a, b, n=1):
    if s.count(a) != n:
        sys.exit(f'توقعت {n} من هذا النص ووجدت {s.count(a)}: {a[:80]}')
    return s.replace(a, b)


h = read('..', 'quran.html')
h = rep(h, 'initial-scale=1,viewport-fit=cover', 'initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover')
h = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', h)
h = rep(h, 'applyMode();draw();bars();\n}\n</script>', 'window.__app={get S(){return S},remList,goBack,panel,nat};\napplyMode();draw();bars();\n}\n</script>')     # للفحوص
h = set_hash(h)
os.makedirs(os.path.join(HERE, 'www'), exist_ok=True)
open(os.path.join(HERE, 'www', 'index.html'), 'w', encoding='utf-8').write(h)
shutil.rmtree(os.path.join(HERE, 'www', 'quran-pics'), ignore_errors=True)
shutil.copytree(os.path.join(HERE, '..', 'quran-pics'), os.path.join(HERE, 'www', 'quran-pics'))
if lost := set(re.findall(r'url\(quran-pics/([\w-]+\.webp)\)', h)) - set(os.listdir(os.path.join(HERE, 'www', 'quran-pics'))):
    sys.exit(f'لوحات ناقصة: {lost}')
open(os.path.join(HERE, 'www', 'old.html'), 'w', encoding='utf-8').write(read('old.html'))
print('www/index.html', len(h.encode()) // 1024, 'KB')
