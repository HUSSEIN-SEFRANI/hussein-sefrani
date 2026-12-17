"""البند 124: تطبيق «الإنجليزية» التعليمي للأطفال: بيانات سليمة، نجمة واحدة لكل قسم من «اختبار القسم» فقط، بلا موارد خارجية،
ويعمل في Chromium حقيقي (بطاقات، اختيار، توصيل، ترتيب حروف وجمل، إكمال، ردّ، اختبار) ويُزرع في مجلد «التعليم»."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
G = APP / "games" / "الإنجليزية"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []

# ---------- الملفات والنوع
need = ["app.json", "index.html", "kit.js", "kit.css", "words.js", "game.js", "style.css"]
res.append(ok(all((G / f).is_file() for f in need), "ملفات التطبيق كلها موجودة"))
meta = json.loads((G / "app.json").read_text(encoding="utf-8"))
res.append(ok(meta.get("type") == "education" and meta.get("name") == "الإنجليزية", f"app.json صالح ونوعه education ← {meta}"))
html = (G / "index.html").read_text(encoding="utf-8")
refs = re.findall(r'(?:src|href)="([^"]+)"', html)
res.append(ok(all((G / r).is_file() for r in refs) and html.index("kit.js") < html.index("words.js") < html.index("game.js"), f"كل ما يحمّله index.html موجود وبالترتيب ← {refs}"))
ext = [(f.name, m) for f in G.glob("*") if f.suffix in (".html", ".js", ".css") and f.name not in ("kit.js",)
       for m in re.findall(r"https?://[^\s\"')]+|@import|//fonts\.", f.read_text(encoding="utf-8"))]
res.append(ok(not ext, f"لا موارد خارجية (لا خطوط ولا صور من الشبكة) ← {ext[:3]}"))
kit_same = all((G / n).read_bytes() == (APP / "games/_kit" / n).read_bytes() for n in ("kit.js", "kit.css")) and (APP / "static/kit/kit.js").read_bytes() == (G / "kit.js").read_bytes()
res.append(ok(kit_same, "kit.js وkit.css نسخة مطابقة من _kit (لم يُعدَّل)"))
src = (G / "game.js").read_text(encoding="utf-8")
res.append(ok("localStorage" not in src and 'K.store("en"' in src and "speechSynthesis" not in src and "/api/tv/tts" not in src, "التقدّم بـ K.store ولا صوت آلي من السيرفر ولا localStorage"))
res.append(ok(not any(p.suffix in (".mp3", ".ogg", ".m4a", ".wav") for p in G.rglob("*")), "لا ملفات صوت مرفقة"))

# ---------- سلامة البيانات (تُحمَّل words.js في Node)
node = shutil.which("node")
dump = subprocess.run([node, "-e", "global.window={};require(process.argv[1]);console.log(JSON.stringify(window.EN_TOPICS))", str(G / "words.js")], capture_output=True, text=True)
T = json.loads(dump.stdout)
ids = [t["id"] for t in T]
res.append(ok(len(T) >= 17 and len(set(ids)) == len(ids), f"{len(T)} قسماً بمعرّفات فريدة (= مفاتيح النجوم قسم:<id>)"))
want = {"alphabet", "numbers", "colors", "family", "body", "food", "animals", "home", "school", "clothes", "time", "weather", "verbs", "greetings", "questions", "sentences", "dialogs"}
res.append(ok(want <= set(ids), f"الأقسام المطلوبة كلها موجودة ← ناقص: {sorted(want - set(ids)) or 'لا شيء'}"))
bad = []
for t in T:
    its = t["items"]
    pics = t.get("pics") is not False
    if len(its) < 12 and t["id"] != "dialogs": bad.append(f"{t['id']}: قليل ({len(its)})")
    for k in ("en", "ar", "p"):
        vals = [(i["q"] if False else i.get(k)) for i in its]
        if any(not (v and v.strip()) for v in vals): bad.append(f"{t['id']}: {k} فارغ")
        if k != "p" and len(set(v.lower() for v in vals if v)) != len(vals): bad.append(f"{t['id']}: {k} مكرر")
    if pics:
        vis = [i.get("e") or i.get("c") for i in its]
        if any(not v for v in vis): bad.append(f"{t['id']}: صورة ناقصة")
        elif len(set(vis)) != len(vis): bad.append(f"{t['id']}: صورة مكررة")
    if t["id"] == "dialogs" and any(not (i.get("q") and i.get("qa")) for i in its): bad.append("dialogs: سؤال ناقص")
    if not re.search(r"[A-Za-z]", "".join(i["en"] for i in its)): bad.append(f"{t['id']}: لا إنجليزية")
    if any(re.search(r"[\u0600-\u06FF]", i["en"]) for i in its): bad.append(f"{t['id']}: عربي داخل en")
res.append(ok(not bad, f"البيانات سليمة: لا فراغ ولا تكرار ولا صورة مكررة ← {bad[:5] or 'سليمة'}"))
res.append(ok(sum(len(t["items"]) for t in T) >= 300, f"مئات العناصر ({sum(len(t['items']) for t in T)})"))

# ---------- في Chromium حقيقي
js = r"""
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const G = process.env.T_DIR, FOLDER = process.env.T_FOLDER;
const out = { errs: [], earn: [] };
const PORT = 'http://127.0.0.1:9';   // مضيف وهمي: كل شيء يُخدَم عبر route
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  const pg = await ctx.newPage();
  pg.on('pageerror', (e) => out.errs.push('PAGEERR ' + e.message));
  pg.on('console', (m) => { if (m.type() === 'error' && !/favicon|Failed to load resource/.test(m.text())) out.errs.push('CONSOLE ' + m.text()); });
  const ext = []; out.missing = [];
  pg.on('response', (x) => { const u = new URL(x.url()); if (x.status() === 404 && !u.pathname.startsWith('/api/')) out.missing.push(u.pathname); });
  await pg.route('**/*', async (route) => {
    const u = new URL(route.request().url());
    if (u.hostname !== '127.0.0.1') { ext.push(u.href); return route.abort(); }
    if (u.pathname === '/api/tv/stars/earn') {
      out.earn.push(JSON.parse(route.request().postData()));
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, added: 1, balance: 5 }) });
    }
    if (u.pathname.startsWith('/static/') && fs.existsSync(path.join(process.env.T_STATIC, u.pathname.slice(8)))) {
      const sf = path.join(process.env.T_STATIC, u.pathname.slice(8));
      return route.fulfill({ status: 200, body: fs.readFileSync(sf) });
    }
    if (u.pathname.startsWith('/api/')) return route.fulfill({ status: 404, body: '' });
    const m = u.pathname.match(/^\/tv\/game\/7\/[^/]+\/(.*)$/);
    const f = m && path.join(G, decodeURIComponent(m[1] || 'index.html'));
    if (f && fs.existsSync(f)) return route.fulfill({ status: 200, body: fs.readFileSync(f), contentType: f.endsWith('.js') ? 'text/javascript' : f.endsWith('.css') ? 'text/css' : 'text/html' });
    return route.fulfill({ status: 404, body: '' });
  });
  const URL0 = PORT + '/tv/game/7/' + encodeURIComponent(FOLDER) + '/index.html';
  const load = async () => {
    await pg.goto(URL0); await pg.waitForTimeout(350);
    // نلتقط أسئلة كل اختبار لنعرف الجواب الصحيح
    await pg.evaluate(() => { const q0 = K.quizScreen; window.__made = []; K.quizScreen = (o) => { const mk = o.make; o.make = () => { const q = mk(); window.__made.push({ key: o.key, qs: q }); return q; }; return q0(o); }; });
  };
  const home = () => pg.evaluate(() => K.home());
  const click = (k) => pg.evaluate((k) => { const e = document.querySelector('[data-k="' + k + '"]'); if (e) e.click(); return !!e; }, k);
  const keys = () => pg.evaluate(() => [...document.querySelectorAll('#app .f')].map((e) => e.dataset.k));
  const text = () => pg.evaluate(() => document.querySelector('#app').innerText);
  await load();
  const topics = await pg.evaluate(() => window.EN_TOPICS.map((t) => t.id));
  out.homeCards = (await keys()).filter((k) => /^t\d+$/.test(k)).length;

  // ---- 1) كل قسم: يُفتح، وكل تمرين فيه يُفتح ويُجاب عنه كله (أو يُعبَّأ) بلا أخطاء
  out.modes = {}; out.qCheck = { total: 0, bad: [] };
  for (let ti = 0; ti < topics.length; ti++) {
    await load();
    await click('t' + ti); await pg.waitForTimeout(150);
    const modes = (await keys()).filter((k) => k !== 'back');
    out.modes[topics[ti]] = modes;
    for (const m of modes) {
      await home(); await click('t' + ti); await pg.waitForTimeout(40);
      await click(m); await pg.waitForTimeout(80);
      if (m === 'cards') {                      // بطاقات: التالي حتى «تم»
        let n = 0; while ((await keys()).includes('next') && !/تم ✓/.test(await text()) && n++ < 60) { await click('next'); await pg.waitForTimeout(20); }
        const t0 = await text(); if (/تم ✓/.test(t0)) await click('next');
      } else if (m === 'match' || m === 'spell' || m === 'order') { /* تُفحص أدناه */ }
      else {                                   // اختيار من متعدد: افحص كل سؤال ثم أجب بالصحيح
        const made = await pg.evaluate(() => window.__made[window.__made.length - 1]);
        const full = ['dialogs:reply'].includes(topics[ti] + ':' + m);
        for (const q of made.qs) {
          out.qCheck.total++;
          const uniq = new Set(q.opts).size === q.opts.length;
          if (!(q.answer >= 0 && q.answer < q.opts.length) || !uniq || q.opts.length < 3) out.qCheck.bad.push(topics[ti] + ':' + m + ':' + JSON.stringify(q.opts).slice(0, 80));
        }
        const upto = full ? made.qs.length : 1;
        for (let i = 0; i < upto; i++) {
          await click('o' + made.qs[i].answer);
          if (full) await pg.waitForFunction(() => !document.querySelector('.opt.ok'), null, { timeout: 5000 });
        }
        if (full) { await pg.waitForTimeout(300); out.practiceEnd = (out.practiceEnd || 0) + (/مرة أخرى/.test(await text()) ? 1 : 0); }
      }
    }
  }
  out.earnAfterPractice = out.earn.length;

  // ---- 2) اختبار القسم بإجابات صحيحة كلها ← نجمة واحدة بمفتاح القسم
  const runTest = async (tid, ti, correct) => {
    await home(); await click('t' + ti); await pg.waitForTimeout(60); await click('test'); await pg.waitForTimeout(100);
    const made = await pg.evaluate(() => window.__made[window.__made.length - 1]);
    for (let i = 0; i < made.qs.length; i++) {
      const q = made.qs[i], right = q.answer, wrong = (right + 1) % q.opts.length;
      if (!correct && i < 6) await click('o' + wrong);
      await click('o' + right);
      await pg.waitForFunction(() => !document.querySelector('.opt.ok'), null, { timeout: 5000 });
    }
    await pg.waitForTimeout(500);
    return { key: made.key, n: made.qs.length, txt: await text() };
  };
  const ti = topics.indexOf('colors');
  const before = out.earn.length;
  const r1 = await runTest('colors', ti, true);
  out.test1 = { key: r1.key, n: r1.n, earned: out.earn.slice(before), result: /مرة أخرى/.test(r1.txt) };
  const before2 = out.earn.length;
  const r2 = await runTest('colors', ti, false);       // كل الأسئلة بخطأ أول ← بلا نجمة
  out.test2 = { earned: out.earn.slice(before2).length, txt: /اقتربت/.test(r2.txt) };

  // ---- 3) التوصيل (صور وعربي)
  const solveMatch = async (tid, withPics) => {
    const ti2 = topics.indexOf(tid); await home(); await click('t' + ti2); await pg.waitForTimeout(60); await click('match'); await pg.waitForTimeout(100);
    const pairs = await pg.evaluate((withPics) => {
      const T = window.EN_TOPICS.find((x) => x.id === document.title && 0) || null;
      const ls = [...document.querySelectorAll('.mcol')[0].querySelectorAll('.m')], rs = [...document.querySelectorAll('.mcol')[1].querySelectorAll('.m')];
      return { l: ls.map((e) => [e.dataset.k, e.innerText.trim()]), r: rs.map((e) => [e.dataset.k, e.innerText.trim(), e.innerHTML]) };
    }, withPics);
    const topic = await pg.evaluate((tid) => window.EN_TOPICS.find((x) => x.id === tid), tid);
    // خطأ واحد ثم الصحيح
    let wrongDone = false;
    for (const [lk, en] of pairs.l) {
      const it = topic.items.find((x) => x.en === en);
      const rights = pairs.r.filter(([k, tx, h]) => (withPics ? h.includes(it.e || '@@') : tx === it.ar));
      if (!wrongDone) { const w = pairs.r.find((r) => !rights.includes(r)); await click(lk); await click(w[0]); wrongDone = true; await pg.waitForTimeout(60); }
      await click(lk); await click(rights[0][0]); await pg.waitForTimeout(40);
    }
    await pg.waitForTimeout(1300);
    return { txt: await text() };
  };
  const eb = out.earn.length;
  const m1 = await solveMatch('animals', true); const m2 = await solveMatch('greetings', false);
  out.match = { pics: /مرة أخرى/.test(m1.txt), ar: /مرة أخرى/.test(m2.txt), earned: out.earn.length - eb };

  // ---- 4) ترتيب الحروف والجمل
  const solveBuild = async (tid, mode) => {
    const ti2 = topics.indexOf(tid); await home(); await click('t' + ti2); await pg.waitForTimeout(60); await click(mode); await pg.waitForTimeout(100);
    const topic = await pg.evaluate((tid) => window.EN_TOPICS.find((x) => x.id === tid), tid);
    let rounds = 0, firstWrong = false;
    for (let r = 0; r < 6; r++) {
      const ar = await pg.evaluate(() => (document.querySelector('.prompt .arbig') || {}).innerText);
      const it = topic.items.find((x) => x.ar === ar);
      if (!it) return { rounds, err: 'لم يوجد العنصر: ' + ar };
      const target = mode === 'spell' ? it.en.toLowerCase().split('') : it.en.split(/\s+/);
      if (r === 0 && !firstWrong) {           // محاولة خاطئة أولاً (ترتيب معكوس) ثم تُعاد
        const tilesTxt = await pg.evaluate(() => [...document.querySelectorAll('.tl')].map((e) => [e.dataset.k, e.innerText]));
        const rev = [...target].reverse();
        if (rev.join('|') !== target.join('|')) {
          const pool = tilesTxt.slice();
          for (const w of rev) { const i = pool.findIndex((p) => p[1] === w); await click(pool[i][0]); pool.splice(i, 1); }
          await pg.waitForFunction(() => !document.querySelector('.slot.bad'), null, { timeout: 4000 }); firstWrong = true;
        }
      }
      for (const w of target) {
        const k = await pg.evaluate((w) => { const e = [...document.querySelectorAll('.tl')].find((e) => e.innerText === w); return e && e.dataset.k; }, w);
        if (!k) return { rounds, err: 'لا قطعة ' + w };
        await click(k); await pg.waitForTimeout(15);
      }
      rounds++; await pg.waitForFunction(() => !document.querySelector('.slot.good'), null, { timeout: 5000 });
    }
    await pg.waitForTimeout(400);
    return { rounds, txt: await text() };
  };
  const b1 = await solveBuild('colors', 'spell'); const b2 = await solveBuild('sentences', 'order');
  out.build = { spell: b1.rounds, order: b2.rounds, e1: b1.err, e2: b2.err, spellDone: /مرة أخرى/.test(b1.txt || ''), orderDone: /مرة أخرى/.test(b2.txt || ''), earned: out.earn.length - eb };

  // ---- 5) أزرار اليد والأسهم: Enter واختيار، Backspace رجوع
  await load();
  await pg.keyboard.press('ArrowRight'); await pg.keyboard.press('Enter'); await pg.waitForTimeout(200);
  const inTopic = await pg.evaluate(() => !!document.querySelector('[data-k="cards"]'));
  await pg.keyboard.press('Enter'); await pg.waitForTimeout(200);
  const inCards = await pg.evaluate(() => !!document.querySelector('.card'));
  await pg.keyboard.press('Backspace'); await pg.keyboard.press('Backspace'); await pg.waitForTimeout(200);
  const backHome = await pg.evaluate(() => !!document.querySelector('[data-k="t0"]'));
  out.keys = { inTopic, inCards, backHome };

  out.ext = ext; out.errs = out.errs.slice(0, 6); out.missing = out.missing.slice(0, 5);
  await b.close();
  console.log(JSON.stringify(out));
})().catch((e) => { console.log(JSON.stringify({ fatal: String(e.stack || e) })); process.exit(0); });
"""
has_pw = node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0
if not has_pw:
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص الكود والبيانات فقط)"))
else:
    tmp = Path(tempfile.mkdtemp()); f = tmp / "t.js"; f.write_text(js, encoding="utf-8")
    p = subprocess.run([node, str(f)], capture_output=True, text=True, timeout=900, env={**os.environ, "T_DIR": str(G), "T_FOLDER": "الإنجليزية", "T_STATIC": str(APP / "static")})
    line = (p.stdout.strip().splitlines() or ["{}"])[-1]
    try: r = json.loads(line)
    except Exception: r = {"fatal": (p.stdout + p.stderr)[-600:]}
    if "fatal" in r:
        res.append(ok(False, f"فشل تشغيل المتصفح ← {r['fatal'][:500]}"))
    else:
        res.append(ok(r["homeCards"] == len(T), f"الشاشة الرئيسية فيها كل الأقسام ← {r['homeCards']}"))
        allm = r["modes"]
        res.append(ok(all("cards" in m and "test" in m and "match" in m for m in allm.values()) and "spell" in allm["colors"] and "order" in allm["sentences"] and "fill" in allm["sentences"] and "reply" in allm["dialogs"] and "toPic" in allm["animals"] and "toPic" not in allm["greetings"],
                      f"كل قسم له بطاقات وتوصيل واختبار، وتمارين النوع المناسب فقط ← {sum(len(m) for m in allm.values())} تمريناً"))
        res.append(ok(r["qCheck"]["total"] >= 150 and not r["qCheck"]["bad"], f"{r['qCheck']['total']} سؤالاً: الجواب الصحيح ضمن الخيارات والخيارات فريدة ← {r['qCheck']['bad'][:3] or 'سليمة'}"))
        res.append(ok(r["earnAfterPractice"] == 0 and r["practiceEnd"] == 1, f"فتح كل التمارين وإنهاء واحد منها (تدريب) لا يعطي أي نجمة ← {r['earnAfterPractice']} (أُنهي {r['practiceEnd']})"))
        t1 = r["test1"]
        res.append(ok(t1["key"] == "قسم:colors" and len(t1["earned"]) == 1 and t1["earned"][0]["lesson"] == "قسم:colors" and t1["earned"][0]["amount"] == 1,
                      f"اختبار القسم بنتيجة جيدة ← نجمة واحدة بمفتاح ثابت ← {t1['earned']}"))
        res.append(ok(r["test2"]["earned"] == 0 and r["test2"]["txt"], "اختبار القسم بنتيجة ضعيفة ← لا نجمة (يعاد)"))
        res.append(ok(r["match"]["pics"] and r["match"]["ar"] and r["match"]["earned"] == 0, f"التوصيل (بالصور وبالعربي) يكتمل بلا نجمة ← {r['match']}"))
        bd = r["build"]
        res.append(ok(bd["spell"] == 6 and bd["order"] == 6 and bd["spellDone"] and bd["orderDone"] and bd["earned"] == 0, f"ترتيب الحروف والجمل: 6 جولات لكل منهما، بلا نجمة ← {bd}"))
        res.append(ok(all(r["keys"].values()), f"الأسهم وEnter وBackspace تتنقل ← {r['keys']}"))
        res.append(ok(not r["ext"], f"لا طلبات إلى الشبكة الخارجية ← {r['ext'][:3]}"))
        res.append(ok(not r["errs"] and not r["missing"], f"لا أخطاء JS ولا ملفات ناقصة ← {(r['errs'] + r['missing'])[:3]}"))

# ---------- يظهر في «التعليم» عبر bundled.seed
from homenas import create_app, tv, bundled
from homenas.core import connect, Paths
tmp2 = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(tmp2 / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db)
out = bundled.seed(db, P)
edu = tv.share_dir(db, P, "learn"); games = tv.share_dir(db, P, "games")
res.append(ok("الإنجليزية" in out["added"] and (edu / "الإنجليزية" / "game.js").is_file() and (edu / "الإنجليزية" / "words.js").is_file() and not (games / "الإنجليزية").exists(),
              "bundled.seed يضعه في مجلد «التعليم» (لا «الألعاب») بكل ملفاته"))
print(f"{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
