/* اختبار نسخة التطبيق في متصفح مع جسر أصلي مُحاكى:  node test.mjs
   يمشي في الدروس كلها، ويجرب التذكير والرجوع واستعادة التقدم وحواف الشاشة. */
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import http from 'node:http';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const page0 = readFileSync(new URL('./www/index.html', import.meta.url));
const N = JSON.parse(String(page0).match(/<script[^>]*id="?data"?[^>]*>([\s\S]*?)<\/script>/)[1]).lessons.length;
const srv = http.createServer((q, r) => {
  const pic = /^\/quran-pics\/((?:(?:i3|t3|ts|th)\/)?[a-z0-9_]+)\.webp$/.exec(q.url);
  if (pic) { r.setHeader('content-type', 'image/webp'); return r.end(readFileSync(new URL(`./www/quran-pics/${pic[1]}.webp`, import.meta.url))); }
  r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(q.url === '/' ? page0 : ''); }).listen(0);
await new Promise((r) => srv.once('listening', r));
const URL0 = `http://localhost:${srv.address().port}/`;
const b = await chromium.launch(), done = [];

const mock = ({ saved, deny, os }) => {
  const cb = {}, log = [], st = { pending: [], pref: saved || null };
  window.__n = { log, st, cb };
  window.Capacitor = { isNativePlatform: () => true, getPlatform: () => os || 'android', addListener: (p, e, f) => { cb[p + '.' + e] = f; }, nativePromise: async (p, m, o) => {
    log.push([p, m, o]);
    if (p === 'Preferences') { if (m === 'get') return { value: st.pref }; st.pref = o.value; return; }
    if (p === 'LocalNotifications') {
      if (m === 'requestPermissions') return { display: deny ? 'denied' : 'granted' };
      if (m === 'getPending') return { notifications: st.pending };
      if (m === 'cancel') { const x = o.notifications.map((n) => n.id); st.pending = st.pending.filter((n) => !x.includes(n.id)); return; }
      if (m === 'schedule') { st.pending.push(...o.notifications); return { notifications: o.notifications }; }
    }
    if (p === 'Geo') {
      if (m === 'status') return { state: deny ? 'denied' : 'granted', compass: true };
      if (m === 'locate') { if (deny) throw Object.assign(new Error('denied'), { code: 'denied' }); return { lat: 24.71, lon: 46.68, acc: 900 }; }
    }
    return {};
  } };
};
async function open(opt = {}, ctx = {}) {
  const c = await b.newContext({ viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true, locale: 'ar-SA', timezoneId: 'Asia/Riyadh', reducedMotion: 'reduce', ...ctx });
  await c.route(/everyayah/, (r) => r.abort());
  const p = await c.newPage(); p.errs = [];
  p.on('pageerror', (e) => p.errs.push(e.message)); p.on('console', (m) => m.type() === 'error' && !/ERR_FAILED|net::/.test(m.text()) && p.errs.push(m.text()));
  if (!opt.web) await p.addInitScript(mock, opt);
  if (opt.seed) await p.addInitScript((s) => { if (!localStorage.getItem('ashr-v1')) localStorage.setItem('ashr-v1', s); }, JSON.stringify(opt.seed));
  await p.goto(URL0); await p.waitForSelector('#app *'); return p;
}
const base = (o = {}) => ({ done: {}, cards: {}, notes: {}, acts: {}, mins: {}, rec: 'Husary_128kbps', fs: 1, at: 1, mode: 'auto', eve: false, dim: 0, rs: 1, goal: 5, min: 10, hif: {}, when: '', seen: true, ...o });
const fine = (p, n) => { assert.deepEqual(p.errs, [], n); done.push(n); };
const wide = (p) => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);

/* حواف الشاشة: لا زر تحت خط النظام، والشريط صغير، وآخر النص يظهر كاملا فوق الشريط */
const edge = async (os, room) => {
  const p = await open({ seed: base(), os });
  await p.evaluate(() => { for (const [k, v] of [['top', 40], ['bottom', 34]]) document.documentElement.style.setProperty('--safe-area-inset-' + k, v + 'px'); });
  for (const t of ['today', 'map', 'read', 'pray', 'allim', 'me']) {
    await p.locator(`nav [data-tab=${t}]`).click(); await p.evaluate(() => scrollTo(0, 0));
    const top = await p.evaluate(() => Math.min(...[...document.querySelectorAll('#app button,#app h1,#app h2,#app p')].filter((e) => e.offsetParent && e.getBoundingClientRect().height).map((e) => e.getBoundingClientRect().top)));
    assert.ok(top >= 40, `${t}: ${top}`);
    const r = await p.evaluate(() => { scrollTo(0, 1e6); const B = (s) => [...document.querySelectorAll(s)].filter((e) => e.checkVisibility() && e.getBoundingClientRect().height).map((e) => e.getBoundingClientRect().bottom), n = document.querySelector('nav').getBoundingClientRect(); return { btn: innerHeight - Math.max(...B('nav button')), last: n.top - Math.max(...B('.shell main :is(button,p,h2,h3,a,span)')), h: n.height }; });
    assert.ok(r.btn >= room && r.last >= 8 && r.h <= room + 62, `${os} ${t}: ${JSON.stringify(r)}`);
  }
  await p.locator('nav [data-tab=today]').click(); await p.locator('.hero [data-open]').first().click();
  assert.ok(await p.evaluate((room) => document.querySelector('.les .top button').getBoundingClientRect().top >= 40 && document.querySelector('.foot [data-next]').getBoundingClientRect().bottom <= innerHeight - room, room));
  fine(p, 'حواف الشاشة ' + os);
};

const tests = {
  /* أول لمسة يلغيها الآيفون: ينفذ الزر مرة واحدة، ولا ينفذ مع السحب ولا مع لمسة ثانية */
  async cancelled() {
    const go = async (seq) => {
      const p = await open({ seed: base(), os: 'ios' });
      const n = await p.evaluate(async (seq) => {
        const b = document.querySelector('nav [data-tab=map]'), r = b.getBoundingClientRect(); let n = 0;
        document.addEventListener('click', () => n++, true);
        for (const [e, dx] of seq) (document.querySelector('nav [data-tab=map]')).dispatchEvent(new PointerEvent(e, { bubbles: true, pointerType: 'touch', clientX: r.x + 9 + dx, clientY: r.y + 9 }));
        await new Promise((r) => setTimeout(r, 500)); return n;
      }, seq);
      assert.deepEqual(p.errs, []); await p.context().close(); return n;
    };
    const D = ['pointerdown', 0], C = ['pointercancel', 0];
    assert.equal(await go([D, C]), 1); assert.equal(await go([D, ['pointermove', 30], C]), 0); assert.equal(await go([D, ['click', 0], C]), 1);
    assert.equal(await go([D, ['pointerup', 0], ['click', 0], D, C]), 1); done.push('أول لمسة ملغاة في الآيفون');
  },
  async first() {
    const p = await open({}, { reducedMotion: 'no-preference' });
    await p.locator('.hero [data-hello]').click(); await p.locator('.hero [data-open]').first().click(); await p.waitForSelector('.les');
    assert.ok(await p.evaluate(() => __n.log.some((x) => x[0] === 'SplashScreen' && x[1] === 'hide')));
    fine(p, 'أول فتح');
  },
  async reminder() {
    const p = await open({ seed: base({ when: 'بعد الفجر' }) });
    await p.locator('.hero [data-panel]').first().click(); await p.locator('#rem').check(); await p.waitForSelector('#remt');
    let r = await p.evaluate(() => __n.st.pending.map((n) => ({ ...n.schedule, b: n.body, id: n.id, ex: n.isExactNotification })));
    assert.equal(r.length, 30); assert.equal(new Set(r.map((x) => x.id)).size, 30); assert.ok(r.every((x) => x.at instanceof Date && x.at > new Date() && x.ex === false));
    assert.ok(r.every((x) => new Date(x.at).toLocaleTimeString('en-GB', { timeZone: 'Asia/Riyadh' }) === '05:30:00'));
    await p.locator('#remt').fill('21:15'); await p.waitForTimeout(200);
    r = await p.evaluate(() => __n.st.pending.map((n) => n.schedule.at));
    assert.equal(r.length, 30); assert.ok(r.every((x) => new Date(x).toLocaleTimeString('en-GB', { timeZone: 'Asia/Riyadh' }) === '21:15:00'));
    assert.equal(await p.locator('#remt').inputValue(), '21:15');
    await p.locator('#rem').uncheck(); await p.waitForTimeout(200); assert.equal(await p.evaluate(() => __n.st.pending.length), 0);
    fine(p, 'التذكير: تفعيل وتغيير وقت وإيقاف');
  },
  async denied() {
    const p = await open({ deny: 1, seed: base() }); await p.locator('.hero [data-panel]').first().click(); await p.locator('#rem').click();
    await p.waitForFunction(() => /موقوفة/.test(document.querySelector('.rem').textContent)); assert.equal(await p.locator('#rem').isChecked(), false); assert.equal(await p.evaluate(() => __n.st.pending.length), 0);
    fine(p, 'التذكير مع رفض الإذن');
  },
  async restore() {
    const p = await open({ saved: JSON.stringify(base({ at: 9, done: { '1-1': '2026-01-01' } })) });
    await p.waitForFunction(() => __app.S.done['1-1']); assert.ok(await p.evaluate(() => localStorage.getItem('ashr-v1').includes('1-1')));
    const q = await open({ saved: '{"bad":1' }); await q.waitForTimeout(200); assert.ok(await q.locator('.hero').count());
    const z = await open({ saved: JSON.stringify(base({ at: 5 })), seed: base({ at: 50, done: { '1-1': '2026-01-01', '1-5': '2026-01-02' } }) }); await z.waitForTimeout(200);
    assert.equal(await z.evaluate(() => Object.keys(__app.S.done).length), 2);
    fine(p, 'استعادة التقدم من ذاكرة الجهاز'); fine(q, 'نسخة تالفة لا تكسر التطبيق'); fine(z, 'الأحدث لا يُستبدل بالأقدم');
  },
  async back() {
    const p = await open({ seed: base() }), back = () => p.evaluate(() => { __n.cb['App.backButton'](); }), min = () => p.evaluate(() => __n.log.filter((x) => x[1] === 'minimizeApp').length);
    for (const t of ['map', 'read', 'pray', 'allim', 'me']) { await p.locator(`nav [data-tab=${t}]`).click(); await back(); assert.equal(await p.locator('nav [aria-current]').getAttribute('data-tab'), 'today'); }
    await p.locator('.hero [data-panel]').first().click(); await back(); assert.equal(await p.evaluate(() => document.getElementById('dlg').open), false);
    await p.locator('.hero [data-open]').first().click(); await p.locator('[data-next]').click(); await back(); await back(); assert.equal(await p.locator('.les').count(), 0);
    await p.locator('nav [data-tab=read]').click(); await p.locator('[data-su="114"]').click(); await p.locator('[data-quiet="1"]').click(); await p.locator('.ay').first().click(); assert.equal(await p.locator('.sheet').count(), 1);
    await back(); assert.equal(await p.locator('.sheet').count(), 0); await back(); assert.equal(await p.locator('nav').count(), 1);
    await back(); assert.equal(await p.locator('.surs').count(), 1);
    assert.equal(await min(), 0); await back(); await back(); assert.ok(await min() >= 1);
    fine(p, 'زر الرجوع');
  },
  /* الموقع من الجهاز، ثم المواقيت الستة والقبلة، والبوصلة تدور. ومع الرفض تبقى قائمة المدن */
  async pray() {
    for (const os of ['android', 'ios']) {
      const p = await open({ seed: base(), os }); await p.locator('nav [data-tab=pray]').click(); await p.locator('[data-loc]').click(); await p.waitForSelector('.prs');
      assert.equal(await p.locator('.prs li').count(), 6); assert.match(await p.locator('.pry').innerText(), /الرياض/);
      const say = (deg, acc) => p.evaluate(([deg, acc]) => { __n.cb['Geo.heading']({ deg, acc }); return document.getElementById('qm').textContent; }, [deg, acc]);
      assert.match(await say(200, 5), /أدر جوالك يمينًا/); assert.match(await say(300, 5), /يسارًا/); assert.match(await say(244, 5), /أنت الآن باتجاه القبلة/); assert.match(await say(244, 30), /معايرة/);
      await p.locator('nav [data-tab=today]').click(); assert.equal(await p.evaluate(() => __n.log.filter((x) => x[1] === 'stopHeading').length), 1); assert.equal(await p.locator('.pill .kq').count(), 1);
      fine(p, 'المواقيت والقبلة ' + os); await p.context().close();
    }
    const q = await open({ seed: base(), deny: true }); await q.locator('nav [data-tab=pray]').click(); await q.locator('[data-loc]').click();
    await q.waitForFunction(() => /موقوف/.test(document.querySelector('.err').textContent)); assert.match(await q.locator('.err').first().innerText(), /إعدادات الجوال/);
    await q.locator('#city').first().selectOption({ label: 'مكة المكرمة' }); assert.equal(await q.locator('.prs li').count(), 6); fine(q, 'المواقيت مع رفض الموقع');
    const w = await open({ seed: base(), web: true }); await w.locator('nav [data-tab=pray]').click(); assert.equal(await w.locator('[data-loc]').count(), 0);
    await w.locator('#city').first().selectOption({ label: 'الرياض' }); assert.equal(await w.locator('.prs li').count(), 6); assert.equal(await w.locator('#pnote,[data-loc]').count(), 0); fine(w, 'المواقيت في المتصفح');
  },
  /* لا لوحة بلا نص في مجالس التدبر: النص ظاهر من أول نظرة تحت اللوحة، ولا يغطيه شيء. في ثلاثة جوالات وحاسب */
  async shown() {
    await Promise.all([[320, 640, 1.45], [360, 740, 1], [390, 844, 1.2], [1280, 800, 1]].map(async ([width, height, fs]) => {
      const p = await open({ seed: base({ fs }), web: true }, { viewport: { width, height }, isMobile: width < 900 });
      const { bad, pics } = await p.evaluate((n) => {
        const $ = (s) => document.querySelector(s), bad = []; let pics = 0;
        for (let i = 0; i < n; i++) {
          const x = document.createElement('button'); x.dataset.tale = i; $('#app').append(x); x.click();
          for (let k = 0; k < 20 && $('.les'); k++) {
            scrollTo(0, 0);
            const end = $('.foot').getBoundingClientRect().top, seen = [...document.querySelectorAll('.stg h1,.stg h2,.stg h3,.stg p,.stg .q')].filter((e) => !e.closest('.trl') && e.innerText.trim() && e.checkVisibility()).map((e) => [e, e.getBoundingClientRect()]).filter(([, r]) => r.height && r.top < end - 22);
            if ($('.stg .pnl,.stg .shot')) pics++;
            if ($('.stg .pnl,.stg .shot') && !seen.length) bad.push([i, k, 'لوحة بلا نص']);
            for (const [e, r] of seen) { const y = Math.min(r.top + r.height / 2, end - 8), o = document.elementFromPoint(r.left + r.width / 2, y); if (o && !e.contains(o) && !o.contains(e)) bad.push([i, k, 'نص مغطى', e.innerText.slice(0, 20), String(o.className)]); }
            const g = $('.foot [data-tlg="1"]'); if (!g) break; g.click();
          }
          $('[data-tlx]')?.click();
        }
        return { bad, pics };
      }, N);
      assert.ok(pics >= N * 3, `لوحات ${pics}`); assert.deepEqual(bad.slice(0, 6), [], `${width}: ${bad.length}`); fine(p, `لوحات مجالس التدبر ومعها نصها: ${pics}، ${width}×${height} وخط ${fs}`);
    }));
  },
  async ask() {
    const p = await open({ seed: base() }); await p.locator('.hero [data-open]').first().click();
    for (let i = 0; i < 60 && !(await p.locator('.foot [data-exit]').count()); i++) await p.locator('.foot [data-next]').click();
    await p.locator('.foot [data-exit]').click(); await p.waitForSelector('[data-remon]'); await p.locator('[data-remon]').click(); await p.waitForFunction(() => __n.st.pending.length === 30);
    assert.equal(await p.evaluate(() => document.getElementById('dlg').open), false);
    const f = await p.evaluate(() => __n.st.pending.map((n) => n.schedule.at).sort((a, b) => a - b)[0]);
    const d = (x) => new Date(x).toLocaleDateString('en-CA', { timeZone: 'Asia/Riyadh' }); assert.notEqual(d(f), d(Date.now()));
    fine(p, 'عرض التذكير بعد أول درس، ولا تذكير في يوم أُنجز');
  },
  async colours() {
    for (const [scheme, mode, bg] of [['light', 'auto', 'rgb(236, 239, 223)'], ['dark', 'auto', 'rgb(21, 27, 20)'], ['dark', 'day', 'rgb(236, 239, 223)'], ['light', 'dark', 'rgb(21, 27, 20)'], ['light', 'night', 'rgb(23, 17, 11)']]) {
      const p = await open({ seed: base({ mode }) }, { colorScheme: scheme }); assert.equal(await p.evaluate(() => getComputedStyle(document.body).backgroundColor), bg, scheme + mode); fine(p, `الألوان ${scheme}/${mode}`); await p.context().close();
    }
  },
  async audio() {
    const p = await open({ seed: base() }); await p.locator('.hero [data-open]').first().click(); await p.locator('[data-play]').click();
    await p.waitForFunction(() => /تحتاج التلاوة إلى الإنترنت/.test(document.querySelector('.les').textContent)); fine(p, 'رسالة الصوت بلا إنترنت');
  },
  /* ما يعرضه المقطع الدعائي موجود ويعمل: القصة واللوحة والخط والسطوع والقراءة الليلية وخمس الدقائق */
  async feats() {
    const p = await open({ seed: base() }), css = (f) => p.evaluate(f), sheet = () => p.locator('.hero [data-panel]').first().click(), shut = () => p.locator('#dlg [data-close]').first().click();
    const size = async () => { await p.locator('.hero [data-open]').first().click(); const n = await css(() => Math.max(...[...document.querySelectorAll('.les .q, .les .ay, .les [class*=ay]')].map((e) => parseFloat(getComputedStyle(e).fontSize)))); await p.locator('[data-exit]').first().click(); if (await p.locator('#dlg[open]').count()) await p.locator('#dlg [data-close]').first().click(); return n; };
    const a = await size(); await sheet(); const v = await p.locator('#fs2 option').evaluateAll((o) => o.map((x) => x.value)); await p.locator('#fs2').selectOption(v.at(-1)); await shut();
    const z = await size(); assert.ok(a > 10 && z > a * 1.2, `الخط ${a} ثم ${z}`);
    await sheet(); await p.locator('#dimr').fill('40'); assert.equal(await css(() => getComputedStyle(document.getElementById('dim')).opacity), '0.4');
    await p.locator('#dlg [data-mode-set=night]').click(); assert.equal(await css(() => getComputedStyle(document.body).backgroundColor), 'rgb(23, 17, 11)');
    await p.locator('#dlg [data-min="5"]').click(); await shut(); assert.equal(await css(() => __app.S.min), 5);
    await p.locator('.hero [data-open]').first().click(); let story = 0, pic = 0;
    for (let i = 0, half = 1; i < 90; i++) {
      if (await p.locator('.foot [data-exit]').count()) { if (!half--) break; await p.locator('.foot [data-exit]').click(); if (await p.locator('#dlg[open]').count()) await p.locator('#dlg [data-close]').first().click(); await p.locator('.hero [data-open]').first().click(); }
      const r = await css(() => { const t = document.querySelector('.stg').innerText, h = document.querySelector('.stg .ph'); return [!!document.querySelector('.stg .trl') && t.length > 200, !!h && /quran-pics/.test(getComputedStyle(h).backgroundImage) && h.offsetHeight > 60]; });
      story += r[0]; pic += r[1]; await p.locator('.foot [data-next]').click();
    }
    assert.ok(story >= 1 && pic >= 3, `قصة ${story} ولوحات ${pic}`); assert.ok(await css(() => Object.keys(__app.S.done).length) >= 1);
    fine(p, `مزايا المقطع: قصة، و${pic} لوحات، وخط ${a} إلى ${z}، وسطوع، وليل، وخمس دقائق`);
  },
  /* الميكروفون ينقطع بلا صوت: رسالة واضحة وزر يعمل، لا مشغل معطل. وبصوت: مشغل */
  async mic() {
    for (const n of [0, 900]) {
      const p = await open({ seed: base() });
      await p.evaluate((n) => { Object.defineProperty(navigator, 'mediaDevices', { value: { getUserMedia: async () => ({ getTracks: () => [{ stop() {} }] }) } });
        window.MediaRecorder = class { mimeType = 'audio/mp4'; start() { setTimeout(() => this.stop(), 60); } stop() { this.ondataavailable({ data: new Blob([new Uint8Array(n)]) }); this.onstop(); } }; }, n);
      await p.locator('.hero [data-open]').first().click();
      for (let i = 0; i < 60 && !(await p.locator('[data-rec]').count()); i++) await p.locator('.foot [data-next]').click();
      await p.locator('[data-rec]').click(); await p.waitForTimeout(400);
      assert.equal(await p.locator('.les audio').count(), n ? 1 : 0); assert.equal(/انقطع التسجيل/.test(await p.locator('.les').innerText()), !n);
      assert.match(await p.locator('[data-rec]').innerText(), n ? /سجّل من جديد/ : /ابدأ التسجيل/); fine(p, n ? 'التسجيل بصوت' : 'انقطاع الميكروفون');
    }
  },
  async edges() { await edge('android', 34); await edge('ios', 19); },
  async pics() {
    const p = await open({ seed: base() });
    const r = await p.evaluate(async () => {
      const ks = [...new Set([...document.querySelector('style').textContent.matchAll(/url\((quran-pics\/[^)]+)\)/g)].map((m) => m[1]))];
      const bad = (await Promise.all(ks.map((k) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(k.includes('/i3/') || k.endsWith('garden.webp') || i.naturalWidth === 960 ? '' : k); i.onerror = () => ok(k); i.src = k; })))).filter(Boolean);
      return { n: ks.length, bad };
    });
    assert.ok(r.n > 200); assert.deepEqual(r.bad, []); fine(p, `اللوحات: ${r.n}`);
  },
  async csp() {
    const p = await open({ seed: base({ notes: { '1-1': '<img src=x onerror="window.__x=1">' } }) }); await p.locator('nav [data-tab=me]').click(); await p.waitForTimeout(150);
    assert.equal(await p.evaluate(() => window.__x), undefined);
    assert.equal(await p.evaluate(() => new Promise((r) => { const s = document.createElement('script'); s.textContent = 'window.__y=1'; document.body.append(s); setTimeout(() => r(window.__y), 100); })), undefined); done.push('منع الحقن');
  },
};
/* الدروس كلها: كل محطة وكل بطاقة، بأربع حالات للشاشة والخط */
const all = (fs, w, h, mode, from, to) => async () => {
  const p = await open({ seed: base({ fs, mode }) }, { viewport: { width: w, height: h } });
  const n = await p.evaluate(async ([from, to]) => {
    const T = () => new Promise((r) => setTimeout(r)), $ = (s) => document.querySelector(s), bad = []; let cards = 0;
    for (let i = from, half = 0; i < to; half || i++) {
      $('nav [data-tab=map]').click(); const o = $(`#app [data-open="${i}"]`) || $('#app [data-open]'); const x = document.createElement('button'); x.dataset.open = i; if (!half) x.dataset.at = 1; o.closest('#app').append(x); x.click();
      for (let k = 0; k < 90; k++) {
        const W = document.documentElement.scrollWidth - innerWidth; if (W > 1) bad.push([i, k, W]); cards++;
        const ft = $('.foot'), sg = $('.stg'); if (ft && sg && parseFloat(getComputedStyle(sg).paddingBottom) < ft.offsetHeight + 8) bad.push([i, k, 'الشريط يغطي النص', ft.offsetHeight]);
        if (/undefined|NaN|\[object/.test($('#app').innerText)) bad.push([i, k, 'نص']);
        const f = $('.foot [data-exit]'); if (f) { f.click(); $('#dlg').open && $('#dlg').close(); half = half || Object.keys(__app.S.done).length > i - from ? 0 : 1; break; }
        const e = $('.stg .opt button:not([disabled])'), a = $('.foot [data-nx]'), m = $('.bank:not(.slot) button');
        if (a) a.click(); else if (e) e.click(); else if (m) m.click(); else { const l = [...document.querySelectorAll('.mt [data-ml]:not([disabled])')][0]; if (l) { l.click(); for (const r of document.querySelectorAll('.mt [data-mr]:not([disabled])')) { if (!$('.mt [aria-pressed=true]')) $('.mt [data-ml]:not([disabled])')?.click(); const id = r.dataset.mr; $(`.mt [data-mr="${id}"]:not([disabled])`)?.click(); } if (++window.__g > 40) { window.__g = 0; $('.foot [data-next]').click(); } } else $('.foot [data-next]').click(); }
        if (k === 89) { bad.push([i, 'لم يكتمل']); half = 0; } if (k % 10 === 0) await T();
      }
    }
    return { cards, bad, done: Object.keys(__app.S.done).length };
  }, [from, to]);
  assert.deepEqual(n.bad, []); assert.equal(n.done, to - from); fine(p, `الدروس ${from + 1}-${to}، خط ${fs}، عرض ${w}، ${n.cards} شاشة`);
};
for (const [i, [fs, w, h, m]] of [[1, 390, 844, 'day'], [1.45, 320, 568, 'dark'], [1.2, 820, 1180, 'night']].entries()) for (let k = 0; k < N; k += 28) tests[`all${i}-${k}`] = all(fs, w, h, m, k, Math.min(N, k + 28));

/* node test.mjs feats edges: فحوص مختارة. وبلا اسم: الكل */
const pick = process.argv.slice(2), run = Object.entries(tests).filter(([k]) => !pick.length || pick.some((x) => k.startsWith(x)));
const res = await Promise.allSettled(run.map(async ([k, f]) => { try { await f(); } catch (e) { throw new Error(k + ': ' + (e.message || e)); } }));
await b.close(); srv.close();
process.stdout.write(done.map((d) => '  سليم  ' + d).join('\n') + '\n');
const f = res.filter((r) => r.status === 'rejected'); f.forEach((r) => process.stdout.write('  خطأ  ' + r.reason.message.slice(0, 900) + '\n'));
process.stdout.write(`${done.length} فحصًا سليمًا، ${f.length} خطأ\n`); process.exit(f.length ? 1 : 0);
