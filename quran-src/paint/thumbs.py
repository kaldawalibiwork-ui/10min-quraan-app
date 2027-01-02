#!/usr/bin/env python3
"""نسخ مصغرة للوحات تبويب السور: quran-pics/th. يُشغَّل بعد تغيير MPC في القالب أو لوحة من لوحاته."""
import os, re
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
names = re.search(r"MPC='([^']+)'", open(os.path.join(R, 'quran-src', 'template.html'), encoding='utf-8').read())[1].split()
out = os.path.join(R, 'quran-pics', 'th')
os.makedirs(out, exist_ok=True)
for n in names:
    Image.open(os.path.join(R, 'quran-pics', n + '.webp')).convert('RGB').resize((360, 240), Image.LANCZOS).save(
        os.path.join(out, n + '.webp'), 'WEBP', quality=78, method=6)
print(len(names))
