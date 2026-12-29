#!/usr/bin/env python3
"""يجهز مجلد النشر dist/: صفحة الموقع ولوحاتها مع ترويسات الأمان.   python3 tools/site.py"""
import pathlib, re, shutil

R = pathlib.Path(__file__).resolve().parent.parent
D = R / 'dist'
page = (R / 'quran.html').read_text('utf-8')
csp = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">', page)[1]
shutil.rmtree(D, ignore_errors=True)
D.mkdir()
(D / 'index.html').write_text(page, 'utf-8')
(D / '404.html').write_text(
    '<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>الصفحة غير موجودة</title><p>هذه الصفحة غير موجودة. <a href="/">عشر دقائق مع القرآن</a></p></html>', 'utf-8')
(D / '_headers').write_text(f"""/*
  Content-Security-Policy: {csp}; frame-ancestors 'none'
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: no-referrer
  Permissions-Policy: camera=(), geolocation=(), payment=(), microphone=(self)
  Strict-Transport-Security: max-age=31536000
  Cross-Origin-Opener-Policy: same-origin
/quran-pics/*
  Cache-Control: public, max-age=604800
""", 'utf-8')
shutil.copytree(R / 'quran-pics', D / 'quran-pics')
print('dist', sum(f.stat().st_size for f in D.rglob('*') if f.is_file()) // 1024, 'KB')
