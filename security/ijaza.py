#!/usr/bin/env python3
"""يتحقق أن محتوى الدروس هو الذي اعتمدته اللجنة العليا. الطريقة في docs/LAJNA.md.

  python3 security/ijaza.py                  يفشل إن تغير ملف محتوى بعد اعتماده
  python3 security/ijaza.py --sign "القرار"   يسجل اعتمادًا جديدًا بعد قرار اللجنة العليا
"""
import datetime, hashlib, json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
REG = os.path.join(ROOT, 'docs', 'lajna', 'ijaza.json')
FILES = ['lessons.txt', 'nuzul.txt', 'quotes.txt', 'scenes.txt', 'tadabbur.txt', 'pics.txt', 'nafy.txt', 'dars.txt', 'ayat.json']


def now():
    out = {}
    for f in FILES:
        with open(os.path.join(ROOT, 'quran-src', f), 'rb') as h:
            out[f] = hashlib.sha256(h.read()).hexdigest()
    return out


if __name__ == '__main__':
    if sys.argv[1:2] == ['--sign']:
        if len(sys.argv) != 3 or not sys.argv[2].strip():
            sys.exit('اكتب مرجع قرار اللجنة العليا بعد --sign')
        with open(REG, 'w', encoding='utf-8') as h:
            json.dump({'decision': sys.argv[2], 'date': datetime.date.today().isoformat(), 'files': now()}, h, ensure_ascii=False, indent=1)
            h.write('\n')
        print('سُجل الاعتماد:', sys.argv[2])
    else:
        with open(REG, encoding='utf-8') as h:
            reg = json.load(h)
        bad = [f for f, x in now().items() if reg['files'].get(f) != x]
        if bad:
            sys.exit('محتوى تغير بعد آخر اعتماد من اللجنة العليا: ' + '، '.join(bad))
        print('المحتوى مطابق لآخر اعتماد:', reg['decision'], reg['date'])
