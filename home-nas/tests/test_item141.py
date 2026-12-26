"""البند 141: تلميحات النجمة في «الإنجليزية»: سطر ثابت في القسم، ⭐ أو «لم تُنجَز» لكل قسم، ورسالة الرسوب (60%)؛ بترجمة en/fr، وقواعد النجمة كما هي."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
G = APP / "games" / "الإنجليزية"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
src = (G / "game.js").read_text(encoding="utf-8")
NEW = ["تحتاج 60% لتأخذ النجمة، حاول مرة أخرى 💪", "النجمة من اختبار نهاية القسم (60% فأكثر)", "لم تُنجَز", "⭐ أخذتَ نجمة هذا القسم", "لم تأخذ نجمة هذا القسم بعد"]
blocks = {l: src[src.index(f"    {l}: {{"):] for l in ("en", "fr")}
res.append(ok(all(f'"{k}":' in blocks["en"].split("    fr: {")[0] and f'"{k}":' in blocks["fr"] for k in NEW), "كل نص جديد له ترجمة en وfr"))
res.append(ok(src.count("60%") >= 3 and "r.s < 2" in src and 'K.starsFor' not in src.split("const rs")[0], "قاعدة النجمة: s<2 (أقل من 60%) لا نجمة، كما كانت"))
res.append(ok("localStorage" not in src and 'K.store("en"' in src, "لا تخزين جديد: يُقرأ best من K.store الموجود"))
res.append(ok((G / "kit.js").read_bytes() == (APP / "games/_kit/kit.js").read_bytes(), "kit.js لم يُعدَّل"))
chg = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
line = [l for l in chg.splitlines() if l.startswith("- ") and "نجمة" in l and "الإنجليزية" in l]   # أي قسم: السطر ينتقل من «قيد التحضير» إلى قسم الإصدار
res.append(ok(line and all(len(l) <= 220 for l in line), "سطر في سجل التعديلات ≤ 220"))

node = shutil.which("node")
js = r"""
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const G = process.env.T_DIR, SH = process.env.T_SHOTS, out = { errs: [], earn: [], r: {} };
(async () => {
  const b = await chromium.launch();
  for (const lang of ['ar', 'en', 'fr']) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
    const pg = await ctx.newPage();
    pg.on('pageerror', (e) => out.errs.push(lang + ' ' + e.message));
    await pg.route('**/*', async (route) => {
      const u = new URL(route.request().url());
      if (u.hostname !== '127.0.0.1') return route.abort();
      if (u.pathname === '/api/tv/stars/earn') { out.earn.push(lang); return route.fulfill({ status: 200, contentType: 'application/json', body: '{"added":1}' }); }
      if (u.pathname.startsWith('/static/')) { const f = path.join(process.env.T_STATIC, u.pathname.slice(8)); if (fs.existsSync(f)) return route.fulfill({ status: 200, body: fs.readFileSync(f) }); }
      if (u.pathname.startsWith('/api/')) return route.fulfill({ status: 404, body: '' });
      const m = u.pathname.match(/^\/tv\/game\/7\/[^/]+\/(.*)$/); const f = m && path.join(G, decodeURIComponent(m[1] || 'index.html'));
      if (f && fs.existsSync(f)) return route.fulfill({ status: 200, body: fs.readFileSync(f), contentType: f.endsWith('.js') ? 'text/javascript' : f.endsWith('.css') ? 'text/css' : 'text/html' });
      return route.fulfill({ status: 404, body: '' });
    });
    const url = 'http://127.0.0.1:9/tv/game/7/' + encodeURIComponent('الإنجليزية') + '/index.html?lang=' + lang;
    await pg.addInitScript(() => { try { localStorage.setItem('en:/tv/game/7/' + encodeURIComponent('الإنجليزية') + '/index.html', JSON.stringify({ best: { alphabet: 3, numbers: 1 } })); } catch {} });
    await pg.goto(url); await pg.waitForTimeout(400);
    const txt = () => pg.evaluate(() => document.querySelector('#app').innerText);
    const click = (k) => pg.evaluate((k) => document.querySelector('[data-k="' + k + '"]').click(), k);
    const r = out.r[lang] = {};
    r.home = await pg.evaluate(() => [...document.querySelectorAll('.mode.f')].slice(0, 3).map((e) => e.querySelector('.st').innerText.trim()));
    await pg.screenshot({ path: SH + '/home-' + lang + '.png' });
    await click('t0'); await pg.waitForTimeout(150); r.topicA = await txt(); await pg.screenshot({ path: SH + '/topic-' + lang + '.png' });
    await pg.evaluate(() => K.home()); await click('t1'); await pg.waitForTimeout(150); r.topicB = await txt();
    // اختبار بكل الأسئلة خاطئة ← رسالة الرسوب بلا نجمة
    await pg.evaluate(() => { const q0 = K.quizScreen; window.__m = null; K.quizScreen = (o) => { const mk = o.make; o.make = () => (window.__m = mk()); return q0(o); }; });
    await click('test'); await pg.waitForTimeout(150);
    for (let i = 0; i < 10; i++) {
      const wrong = await pg.evaluate((i) => { const a = window.__m[i].answer; return [0, 1, 2].find((x) => x !== a && document.querySelector('[data-k="o' + x + '"]')); }, i);
      await click('o' + wrong);
      await click('o' + (await pg.evaluate((i) => window.__m[i].answer, i)));
      if (i < 9) await pg.waitForFunction((i) => document.querySelector('.dots i.now') && document.querySelectorAll('.dots i')[i + 1].classList.contains('now'), i, { timeout: 8000 });
    }
    await pg.waitForSelector('.stars', { timeout: 8000 }); await pg.waitForTimeout(300);
    r.fail = await txt(); await pg.screenshot({ path: SH + '/fail-' + lang + '.png' });
    await ctx.close();
  }
  await b.close(); console.log(JSON.stringify(out));
})().catch((e) => { console.log(JSON.stringify({ fatal: String(e) })); process.exit(1); });
"""
has_pw = node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0
if not has_pw:
    res.append(ok(False, "Playwright غير متاح"))
else:
    d = Path(tempfile.mkdtemp()); f = d / "t.js"; f.write_text(js, encoding="utf-8")
    shots = os.environ.get("T_SHOTS") or str(d); Path(shots).mkdir(exist_ok=True, parents=True)
    p = subprocess.run([node, str(f)], capture_output=True, text=True, timeout=600, env={**os.environ, "T_DIR": str(G), "T_STATIC": str(APP / "static"), "T_SHOTS": shots})
    try: r = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception: r = {"fatal": p.stdout[-300:] + p.stderr[-300:]}
    if "fatal" in r: res.append(ok(False, f"Chromium: {r['fatal']}"))
    else:
        R = r["r"]; AR = re.compile(r"[\u0600-\u06FF]")
        res.append(ok(not r["errs"], f"لا أخطاء JS ← {r['errs'][:2]}"))
        a = R["ar"]
        res.append(ok(a["home"][0] == "⭐" and "لم تُنجَز" in a["home"][1] and "لم تُنجَز" in a["home"][2], f"العربية: ⭐ للقسم المنجَز (best=3) و«لم تُنجَز» لغيره، حتى لو best=1 (رسب) ← {a['home']}"))
        res.append(ok("النجمة من اختبار نهاية القسم (60% فأكثر)" in a["topicA"] and "أخذتَ نجمة هذا القسم" in a["topicA"] and "لم تأخذ نجمة هذا القسم بعد" in a["topicB"], "العربية: سطر ثابت في القسم + حالته (أخذها / لم يأخذها)"))
        res.append(ok("تحتاج 60% لتأخذ النجمة، حاول مرة أخرى" in a["fail"], "العربية: رسالة الرسوب"))
        res.append(ok(r["earn"] == [], f"الرسوب لا يعطي نجمة (لا طلب earn) ← {r['earn']}"))
        for l, w in (("en", ["⭐", "Not done yet", "end-of-section test (60% or more)", "You earned this section's star", "haven't earned", "You need 60% to earn the star. Try again"]),
                     ("fr", ["⭐", "Pas encore fait", "test de fin de section (60 % ou plus)", "gagné l'étoile de cette section", "pas encore l'étoile", "Il faut 60 % pour gagner l'étoile"])):
            x = R[l]; allt = " | ".join(x["home"]) + " | " + x["topicA"] + " | " + x["topicB"] + " | " + x["fail"]
            res.append(ok(all(s in allt for s in w), f"{l}: كل النصوص الجديدة مترجمة"))
            res.append(ok(not AR.search(" | ".join(x["home"]) + x["topicA"].split("\n")[0] + x["fail"]), f"{l}: بلا عربية في الشاشة الرئيسية وعنوان القسم والرسوب"))
print(f"{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
