"""بطاقات "علّمه" من dars.txt. الآيات من نسخة المصحف التي يطابقها البناء، والأحاديث تُقابل بنصوصها."""
import json, os, re
from unicodedata import normalize

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = {'م': 'التفسير الميسر', 'ب': 'تفسير البغوي'}
END = {1: 7, 91: 15, 93: 11, 94: 8, 99: 8, 102: 8, 103: 3, 106: 4, 107: 7, 108: 3, 110: 3, 113: 5}     # خرائط السور
cl = lambda x: re.sub('[\u0610-\u061a\u064b-\u065f\u06d6-\u06ed\u0640\u0670]', '', x)
ar = lambda n: str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def bank(T, H, skel, find_plain, grade, errors):
    """دروس صغيرة ستة أنواع، مرتبة بالتناوب بين الأنواع"""
    AY = json.load(open(os.path.join(HERE, 'ayat.json'), encoding='utf-8'))
    for k, (u, q) in AY.items():
        s, a = map(int, k.split(':'))
        if u != T[s, a] or skel(re.sub('[\u06d6-\u06ed۞]', '', q)) != skel(u):
            errors.append(f'ayat.json {k}: يخالف نص المصحف')

    def verse(ref, hl):
        z = re.fullmatch(r'(\d+):(\d+)(?:-(\d+))?(?:\[(\d+)-(\d+)\])?', ref)
        s, a = int(z[1]), int(z[2])
        b = int(z[3] or a)
        o, sm = [], []
        for v in range(a, b + 1):
            u, q = (x.split(' ') for x in AY[f'{s}:{v}'])
            g, k = [], 0                                # كل كلمة عثمانية مع مواضعها في المبسط
            for w in u:
                n = 2 if k < len(q) and q[k] in ('يا', 'ها') and cl(w) != q[k] else 1
                g.append((w, range(k, k + n)))
                k += n
            assert k == len(q), (ref, k, len(q))
            lo = int(z[4]) if z[4] and v == a else 0
            hi = int(z[5]) if z[5] and v == b else len(q) - 1
            assert lo <= hi < len(q), ref
            x = [w for w, r in g if r[0] >= lo and r[-1] <= hi]
            sm += [(cl(q[r[-1]]), w) for w, r in g if r[0] >= lo and r[-1] <= hi]
            if v == b and hi < len(q) - 1 and not cl(x[-1]).strip():
                x.pop()                                 # علامة وقف في آخر المقتطع
            o.append(' '.join(x).replace('۞', '').strip() + (' \u06dd' + ar(v) if v < b else ''))
            full = hi >= len(q) - 1
        y = dict(s=s, a=a, v=re.sub(' (?=[\u06d6-\u06dc])', '', ' '.join(o)))
        if b > a:
            y['b'] = b
        if (z[4] and int(z[4])) or not full:
            y['p'] = 1
        if not full:
            y['e'] = 1
        if hl:
            h, ws = hl.split(' '), [w for w, _ in sm]
            at = [i for i in range(len(ws) - len(h) + 1) if ws[i:i + len(h)] == h]
            ix = list(range(at[0], at[0] + len(h))) if at else [ws.index(x) for x in h]     # متجاورة، وإلا فكل كلمة في موضعها
            y['w'] = ' '.join(sm[i][1] + (sm[i + 1][1] if i + 1 < len(sm) and not ws[i + 1].strip() else '') for i in ix)
            y['z'] = hl
            assert set(y['w'].split(' ')) <= set(y['v'].split(' ')), (ref, hl)
        return y

    src = lambda c: '، و'.join(SRC[x] for x in c)
    K = {k: [] for k in 'QTSDMH'}
    allq = ' '.join(skel(v) for v in T.values())
    for ln in open(os.path.join(HERE, 'dars.txt'), encoding='utf-8'):
        ln = ln.strip()
        if not ln or ln[0] == '#':
            continue
        k, q = ln.split(' ', 1)
        p = [y.strip() for y in q.split('|')]
        n = {'Q': 6, 'T': 6, 'M': 5, 'S': 4, 'D': 5, 'H': 5}[k]
        assert len(p) == n and (k == 'H' or all(p[:5])), ln
        for x in re.findall(r'\{([^}]*)\}', ln):
            if skel(x) not in allq:
                errors.append(f'dars.txt: ليست آية: {x}')
        if k in 'QT':
            y = {**verse(p[0], p[1]), 'n': p[2], 'x': p[3], 'm': p[4],
                 'c': src(p[5]) if k == 'Q' else 'رواية حفص عن عاصم' + ('. المرجع: ' + p[5] if p[5] else '')}
        elif k == 'S':
            y = {**verse(p[0], ''), 'q': p[1], 'x': p[2], 'c': src(p[3])}
        elif k == 'D':
            y = {**verse(p[0], ''), 'q': p[1], 'x': p[2], 't': p[3], 'c': src(p[4])}
        elif k == 'M':
            s = int(p[0].split()[0])
            y = dict(s=s, a=1, b=END[s], t=p[1], x=p[2], i=[[z.strip() for z in st.split(' : ')] for st in p[3].split(' ; ')], m=p[4], c='التفسير الميسر')
            assert all(len(z) == 2 for z in y['i']) and (s, END[s]) in T and (s, END[s] + 1) not in T, ln
        else:
            hit = [t[f[0]:f[1]] for t in H.get((p[0][0], p[0][1:]), []) for f in [find_plain(t, p[2])] if f]
            lt = lambda x: re.sub('[^\u0621-\u0652\u0670]', '', normalize('NFC', x))
            if not any(lt(x) == lt(p[2]) for x in hit):
                errors.append(f'dars.txt: {p[0]}: اللفظ يخالف المصدر')
            if (grade(H, p[0]) or '') != p[3]:
                errors.append(f'dars.txt: {p[0]}: الدرجة {grade(H, p[0])}')
            y = dict(r=p[0], n=p[1], v=p[2], t=p[4], **({'g': p[3]} if p[3] else {}))
        K[k].append({'k': k, **y})
    out = [((i + .5) / len(a), 'QTSDMH'.index(k), y) for k, a in K.items() for i, y in enumerate(a)]
    return [y for *_, y in sorted(out, key=lambda z: z[:2])]
