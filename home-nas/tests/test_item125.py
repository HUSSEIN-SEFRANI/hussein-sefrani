"""البند 125: تطبيق «الكسور» التعليمي: app.json، بلا موارد خارجية، المولّد صحيح رياضياً (يُتحقق منه بـ fractions.Fraction المستقلة)،
مفاتيح الأقسام فريدة وتعطي نجمة واحدة فقط (السيرفر الحقيقي)، والصفحة تعمل في Chromium بلا أخطاء، ويظهر في «التعليم» عبر bundled.seed."""
import json, os, re, shutil, subprocess, sys, tempfile, threading
from fractions import Fraction
from math import gcd
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
D = APP / "games" / "الكسور"
node = shutil.which("node")

# ---------------------------------------------------------------- الملفات
app_json = json.loads((D / "app.json").read_text(encoding="utf-8"))
res.append(ok(app_json.get("type") == "education" and app_json.get("name") == "الكسور", "app.json صالح ونوعه education"))
files = ["index.html", "game.js", "fractions-gen.js", "style.css", "kit.js", "kit.css"]
res.append(ok(all((D / f).is_file() for f in files), "الملفات الأساسية موجودة"))
ext = []
for f in files:
    t = (D / f).read_text(encoding="utf-8")
    ext += re.findall(r"""(?:src|href)=["'](https?:)?//[^"']+|url\((?:["'])?https?:|@import\s+["']?https?:|fetch\(\s*["']https?:""", t)
res.append(ok(not ext, "لا موارد خارجية (لا http في src/href/url/fetch)"))
res.append(ok((D / "kit.js").read_bytes() == (APP / "games/_kit/kit.js").read_bytes() and (D / "kit.css").read_bytes() == (APP / "games/_kit/kit.css").read_bytes(),
              "kit.js وkit.css نسخة _kit كما هي (لم تُعدَّل)"))
src = (D / "game.js").read_text(encoding="utf-8") + (D / "fractions-gen.js").read_text(encoding="utf-8")
res.append(ok("speechSynthesis" not in src and "K.tts" not in src and "new Audio" not in src, "لا صوت آلي (البند 58 ملغى)"))

# ---------------------------------------------------------------- المولّد: عينات من Node، والتحقق في Python بـ Fraction
SEEDS = 150
if not node:
    res.append(ok(False, "Node غير موجود"))
else:
    js = f"""
const G = require({json.dumps(str(D / 'fractions-gen.js'))});
const out = [];
for (const s of G.SECTIONS) {{
  for (let seed = 1; seed <= {SEEDS}; seed++) {{
    for (const L of G.LEVELS) out.push({{ set: 'p' + L, sec: s.id, qs: G.practice(s.id, L, seed * 7 + L) }});
    out.push({{ set: 't', sec: s.id, qs: G.test(s.id, seed * 13) }});
  }}
}}
console.log(JSON.stringify({{ keys: G.SECTIONS.map((s) => s.key), ids: G.SECTIONS.map((s) => s.id), sets: out }}));
"""
    r = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=240, cwd=str(D))
    try:
        data = json.loads(r.stdout)
    except Exception:
        print(r.stderr[-800:]); data = None
    res.append(ok(data is not None, "المولّد يولّد 3 تمارين واختبار لكل قسم × 150 بذرة بلا استثناء (تنوع كافٍ)"))
    if data:
        keys, ids = data["keys"], data["ids"]
        res.append(ok(len(ids) == 9 and len(set(ids)) == 9 and len(set(keys)) == 9 and all(len(k) <= 60 for k in keys), "9 أقسام بمفاتيح نجوم فريدة ثابتة (≤ 60 حرفاً)"))

        def val(o):
            t = o["t"]
            if t in ("f", "dec", "pct"): return Fraction(o["n"], o["d"])
            if t == "i": return Fraction(o["v"])
            return None
        def canon(o):
            t = o["t"]
            if t in ("f", "dec", "pct", "i"): return ("v", val(o))
            if t == "s": return ("s", o["s"])
            return ("q", tuple(Fraction(x["n"], x["d"]) for x in o["items"]), o["sep"])
        def fr(x): return Fraction(x["n"], x["d"])
        FW = {}
        def solve(q):
            """الجواب الصحيح محسوباً من المعطيات (params) بشكل مستقل، بصيغة canon."""
            k, p = q["kind"], q["params"]
            V = lambda x: ("v", Fraction(x))
            if k in ("name", "build", "read", "write"): return ("v", Fraction(p["n"], p["d"])) if k != "read" else None
            if k == "rest": return V(Fraction(p["d"] - p["n"], p["d"]))
            if k == "parts": return V(p["n"] if p["which"] == "num" else p["d"])
            if k in ("cmpSameDen", "cmpSameNum", "cmpAny"):
                a, b = fr(p["a"]), fr(p["b"]); return ("s", ">" if a > b else "<" if a < b else "=")
            if k == "bigger":
                a, b = fr(p["a"]), fr(p["b"]); return V(max(a, b) if p["big"] else min(a, b))
            if k == "order3":
                f = sorted((fr(x) for x in p["fr"]), reverse=not p["asc"]); return ("q", tuple(f), "<" if p["asc"] else ">")
            if k == "half":
                x = Fraction(p["n"], p["d"]); return ("s", "أصغر من النصف" if x < Fraction(1, 2) else "يساوي النصف" if x == Fraction(1, 2) else "أكبر من النصف")
            if k == "eqPic": return V(Fraction(p["n"] * p["k"], p["d"] * p["k"]))
            if k == "eqNum": return V(p["n"] * p["k"])
            if k == "eqDen": return V(p["d"] * p["k"])
            if k == "simplify": return V(Fraction(p["n"], p["d"]))
            if k in ("addSame", "eatSame"): return V(Fraction(p["a"] + p["b"], p["d"]))
            if k == "subSame": return V(Fraction(p["a"] - p["b"], p["d"]))
            if k == "addImproper": return V(Fraction(p["a"] + p["b"], p["d"]))
            if k == "missingTerm": return V(p["e"] - p["a"] if p["plus"] else p["a"] - p["e"])
            if k == "lcd":
                b, e = p["b"], p["e"]; return V(b * e // gcd(b, e))
            if k == "unify": return V(p["a"] * (p["D"] // p["b"]))
            if k in ("addDiff", "subDiff"):
                a, c = Fraction(p["a"], p["b"]), Fraction(p["c"], p["e"]); return V(a + c if p["add"] else a - c)
            if k in ("ofUnit", "ofFr", "wordOf"): return V(Fraction(p["total"] * p["n"], p["d"]))
            if k == "findWhole": return V(Fraction(p["part"] * p["d"], p["n"]))
            if k == "remain": return V(p["total"] - Fraction(p["total"] * p["n"], p["d"]))
            if k == "hens": return V(p["total"] - Fraction(p["total"] * p["n"], p["d"]))
            if k == "measure": return V(Fraction(p["base"] * p["n"], p["d"]))
            if k == "cakeLeft": return V(Fraction(p["d"] - p["a"] - p["b"], p["d"]))
            if k == "juice":
                a, b = fr(p["a"]), fr(p["b"]); return ("s", "الكوب الأول" if a > b else "الكوب الثاني" if a < b else "متساويان")
            if k in ("fracToDec", "decToFrac", "fracToPct", "pctToFrac", "decToPct", "pctToDec", "same"): return V(Fraction(p["n"], p["d"]))
            if k == "unitword": return ("s", {2: "نصف", 3: "ثلث", 4: "ربع", 5: "خمس", 6: "سدس", 7: "سبع", 8: "ثمن"}[p["d"]])
            if k == "meaning": return ("s", "عدد الأجزاء التي أخذناها" if p["which"] == "num" else "عدد الأجزاء المتساوية في الكل")
            raise KeyError(k)
        def words(n, d):
            sing = {2: "نصف", 3: "ثلث", 4: "ربع", 5: "خمس", 6: "سدس", 7: "سبع", 8: "ثمن", 9: "تسع", 10: "عشر"}
            dual = {3: "ثلثان", 4: "ربعان", 5: "خمسان", 6: "سدسان", 7: "سبعان", 8: "ثمنان", 9: "تسعان", 10: "عشران"}
            pl = {3: "أثلاث", 4: "أرباع", 5: "أخماس", 6: "أسداس", 7: "أسباع", 8: "أثمان", 9: "أتساع", 10: "أعشار"}
            nw = {3: "ثلاثة", 4: "أربعة", 5: "خمسة", 6: "ستة", 7: "سبعة", 8: "ثمانية", 9: "تسعة"}
            return sing[d] if n == 1 else dual[d] if n == 2 else nw[n] + " " + pl[d]

        total = bad_answer = bad_unique = bad_simple = bad_dupe = bad_count = bad_other = 0
        first_bad = []
        kinds = set(); per_set_unique = True
        SHADE_OK = True
        for st in data["sets"]:
            qs = st["qs"]
            if len(qs) != 8 or len({q["key"] for q in qs}) != 8:
                bad_dupe += 1
                if len(first_bad) < 3: first_bad.append(("dupe", st["sec"], st["set"]))
            for q in qs:
                total += 1; kinds.add(q["kind"])
                if q["fmt"] == "shade":
                    if not (1 <= q["n"] < q["d"] and q["answerCount"] == q["n"] and 2 <= q["d"] <= {"pizza": 8, "choc": 10, "cup": 8}[q["shape"]]): SHADE_OK = False
                    continue
                opts = q["opts"]
                if not (2 <= len(opts) <= 4 and 0 <= q["answer"] < len(opts)): bad_count += 1; continue
                cs = [canon(o) for o in opts]
                if len(set(cs)) != len(cs): bad_unique += 1; first_bad.append(("dupopt", q["kind"], q["text"])); continue
                right = opts[q["answer"]]
                if q["kind"] == "read":
                    p = q["params"]; exp = ("s", words(p["n"], p["d"]))
                else:
                    exp = solve(q)
                if canon(right) != exp:
                    bad_answer += 1
                    if len(first_bad) < 6: first_bad.append(("ans", q["kind"], q["text"], right, exp))
                    continue
                # لا خيار آخر يساوي الجواب بالقيمة (الجواب الصحيح وحده)
                if sum(1 for c in cs if c == exp) != 1: bad_unique += 1
                # لا كسور غير مبسّطة في الجواب إلا حيث يُسأل عن الصورة نفسها
                if right["t"] == "f" and q.get("simplest", True) is not False and gcd(right["n"], right["d"]) != 1: bad_simple += 1
                if right["t"] == "f" and q.get("simplest") is True and gcd(right["n"], right["d"]) != 1: bad_simple += 1
                # لا خيارات مستحيلة
                for o in opts:
                    if o["t"] == "f" and (o["n"] < 1 or o["d"] < 1): bad_other += 1
                    if o["t"] in ("dec", "pct") and (Fraction(o["n"] * 100, o["d"]).denominator != 1): bad_other += 1
                # الأسئلة التي فيها كسور: المقام ≥ 2 والبسط موجب
                for m in re.finditer(r"⟦([^/⟧]+)/([^⟧]+)⟧", q["text"]):
                    n_, d_ = m.group(1), m.group(2)
                    if d_ != "?" and int(d_) < 2: bad_other += 1
                    if n_ != "?" and int(n_) < 1: bad_other += 1
        print(f"   {total} سؤالاً، {len(kinds)} نوعاً")
        res.append(ok(total >= 9 * (3 + 1) * SEEDS * 8 - 1 and len(kinds) >= 40, f"عينات كثيرة ({total} سؤالاً) وأنواع متنوعة ({len(kinds)})"))
        res.append(ok(bad_answer == 0, f"الجواب الصحيح موافق للحساب المستقل بـ Fraction في كل الأسئلة ({bad_answer} خطأ) {first_bad[:2]}"))
        res.append(ok(bad_unique == 0 and bad_count == 0, f"الخيارات فريدة، والجواب الصحيح وحده بين الخيارات ({bad_unique}/{bad_count})"))
        res.append(ok(bad_simple == 0, f"لا كسور غير مبسّطة في الأجوبة إلا حيث يُطلب ({bad_simple})"))
        res.append(ok(bad_dupe == 0, f"لا تكرار داخل التمرين أو الاختبار (8 أسئلة مختلفة دائماً) ({bad_dupe})"))
        res.append(ok(bad_other == 0 and SHADE_OK, f"خيارات وكسور مقبولة (مقام ≥ 2، لا بسط صفر، عشريات منتهية) ({bad_other})"))
        # أنواع الاختبار: يمر على المستويات الثلاثة
        tests = [s for s in data["sets"] if s["set"] == "t"]
        res.append(ok(all([q["level"] for q in s["qs"]] == [1, 1, 2, 2, 2, 3, 3, 3] for s in tests), "اختبار القسم 8 أسئلة بتدرّج المستويات 1 ← 3"))
        gen_src = (D / "fractions-gen.js").read_text(encoding="utf-8")
        res.append(ok(not re.search(r"Math\.floor\(.*\/.*\)\s*===?\s*0\.", gen_src) and "toFixed" not in gen_src, "المولّد بالأعداد الصحيحة (لا toFixed ولا مقارنات عائمة)"))

# ---------------------------------------------------------------- السيرفر الحقيقي: التعليم + النجمة + Chromium
from homenas import create_app, bundled
from homenas.core import connect, Paths
from homenas import tv
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
db.execute("INSERT INTO users(username, password_hash, is_admin, created_at, tv_role) VALUES ('kid1', ?, 0, ?, 'kid')", (generate_password_hash("x"), now))
db.commit()
games, edu = tv.share_dir(db, P, "games"), tv.share_dir(db, P, "learn")
r = bundled.seed(db, P)
res.append(ok("الكسور" in r["added"] and (edu / "الكسور/index.html").is_file() and not (games / "الكسور").exists(), "bundled.seed يضع «الكسور» في مجلد «التعليم» لا «الألعاب»"))
res.append(ok(all((edu / "الكسور" / f).is_file() for f in ("game.js", "fractions-gen.js", "style.css", "app.json")), "ملفات التطبيق كلها وصلت إلى «التعليم»"))
row = db.execute("SELECT id FROM users WHERE username='kid1'").fetchone(); uid = row["id"]
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (?,'ألعاب','games',?, 'games','#000,#111',0,?)", (uid, tv.GAMES_PATH, now))
db.execute("DELETE FROM settings WHERE key='learn_shared_v1'"); db.commit(); tv.learn_migrate(db, P)
lid = next(t["id"] for t in db.execute("SELECT id,kind FROM tv_tiles WHERE user_id=?", (uid,)).fetchall() if t["kind"] == "learn")
c = app.test_client(); c.post("/api/tv/login", json={"id": uid})
r = c.get(f"/tv/game/{lid}/الكسور/index.html")
res.append(ok(r.status_code == 200 and "fractions-gen.js" in r.get_data(as_text=True), "الصفحة تُخدَّم من التلفاز (200)"))
r.close()
res.append(ok(c.get(f"/tv/game/{lid}/الكسور/fractions-gen.js").status_code == 200, "ملف المولّد يُخدَّم"))
bal = lambda: (db.execute("SELECT balance FROM stars WHERE user_id=?", (uid,)).fetchone() or [0])[0]

if node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0:
    import logging; logging.getLogger("werkzeug").setLevel(logging.ERROR)
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True); threading.Thread(target=srv.serve_forever, daemon=True).start()
    pjs = r"""
const { chromium } = require('playwright');
let STEP = '', PAGE = null;
(async () => {
  const b = await chromium.launch(); const o = { errs: [], earn: [], ext: [], done: {}, flow: {} };
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  await ctx.addInitScript(() => { const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms >= 500 ? 40 : ms, ...a); });   // يختصر انتظار الانتقال بين الأسئلة
  const p = await ctx.newPage(); PAGE = p;
  p.on('pageerror', (e) => o.errs.push(String(e)));
  p.on('console', (m) => { if (m.type() === 'error' && !/favicon|404/.test(m.text())) o.errs.push(m.text()); });
  p.on('request', (r) => { const u = r.url(); if (!u.startsWith(process.env.T_URL)) o.ext.push(u); if (u.endsWith('/api/tv/stars/earn')) o.earn.push(r.postDataJSON()); });
  const url = process.env.T_URL + 'tv/game/' + process.env.T_TILE + '/' + encodeURIComponent('الكسور') + '/index.html';
  await p.goto(url); await p.waitForSelector('.secs');
  await p.evaluate(() => { const G = window.FractionsGen, ps = G.practice, ts = G.test; window.__last = null;
    G.practice = (...a) => (window.__last = ps(...a)); G.test = (...a) => (window.__last = ts(...a)); });
  const press = (k) => { STEP += ' > ' + k; return press0(k); };
  const press0 = (k) => p.evaluate((k) => { const el = document.querySelector('#app .f[data-k="' + k + '"]'); if (!el) throw new Error('لا زر ' + k + ' في: ' + document.querySelector('#app').innerText.slice(0, 120)); el.dispatchEvent(new MouseEvent('click', { bubbles: true })); }, k);
  // يجيب عن كل أسئلة الشاشة الحالية؛ wrongFirst = يخطئ أولاً في أول n سؤالاً (خيار خاطئ أو تلوين خاطئ)
  async function answerAll(wrongQs) {
    const qs = await p.evaluate(() => window.__last); let n = 0;
    for (let i = 0; i < qs.length; i++) {
      const q = qs[i]; STEP = STEP.slice(-200) + ' | q' + i + ' ' + q.kind + ' ' + (q.fmt === 'shade' ? 'shade' : 'ans' + q.answer);
      await p.waitForSelector('.dots i.now', { timeout: 6000 });
      const idx = await p.$$eval('.dots i', (x) => x.findIndex((e) => e.classList.contains('now')));
      if (idx !== i) throw new Error('index ' + idx + ' != ' + i);
      const miss = wrongQs > i;
      if (q.fmt === 'shade') {
        if (miss) { await press('done'); n++; }
        for (let k = 0; k < q.n; k++) await press('p' + k);
        await p.waitForTimeout(280);   // kit يتجاهل نقرتين على الزر نفسه خلال 250ms
        await press('done');
      } else {
        if (miss) { const w = q.opts.findIndex((_, j) => j !== q.answer); await press('o' + w); n++; }
        await press('o' + q.answer);
      }
      if (i + 1 < qs.length) await p.waitForFunction((i) => document.querySelectorAll('.dots i')[i + 1].classList.contains('now'), i, { timeout: 8000 });
    }
    await p.waitForSelector('.stars', { timeout: 8000 });
    return n;
  }
  const home = async () => { await p.evaluate(() => K.home()); await p.waitForSelector('.secs'); };
  // 1) تمرين المستوى 1 من القسم 1 بلا نجمة
  await press('s0'); await p.waitForSelector('.menu'); await press('p1'); await p.waitForSelector('.dots');
  await answerAll(0);
  o.done.practiceMsg = await p.$eval('.sub', (e) => e.textContent);
  await p.waitForTimeout(600); o.flow.earnAfterPractice = o.earn.length;
  await home();
  // 2) اختبار القسم 1: يخطئ في 4 أسئلة أولاً ← 4 من 8 = رسوب: بلا نجمة
  await press('s0'); await p.waitForSelector('.menu'); await press('test'); await p.waitForSelector('.dots');
  await answerAll(4);
  o.done.failMsg = await p.$eval('h1', (e) => e.textContent); await p.waitForTimeout(700);
  o.flow.earnAfterFail = o.earn.length;
  // 3) يعيد الاختبار ويجتازه ← نجمة
  await press('again'); await p.waitForSelector('.dots');
  await p.evaluate(() => { window.__last = window.__last; });
  await answerAll(1);
  await p.waitForFunction(() => document.querySelector('.lesson-star') || true); await p.waitForTimeout(900);
  o.flow.earnAfterPass = o.earn.length; o.done.badge = !!(await p.$('.lesson-star'));
  // 4) إعادة الاختبار ← نجمة ثانية؟ لا
  await press('again'); await p.waitForSelector('.dots'); await answerAll(0); await p.waitForTimeout(900);
  o.flow.earnAfterRepeat = o.earn.length; o.done.badgeRepeat = !!(await p.$('.lesson-star'));
  await home();
  o.done.mark = await p.$$eval('.sec.done', (x) => x.length);
  // 5) كل الأقسام: تمرين لكل مستوى + اختبار (يجيب صحيحاً) بلا أخطاء JS
  for (let s = 1; s < 9; s++) {
    for (const L of [1, 2, 3]) { await press('s' + s); await p.waitForSelector('.menu'); await press('p' + L); await p.waitForSelector('.dots'); await answerAll(0); await home(); }
    await press('s' + s); await p.waitForSelector('.menu'); await press('learn'); await p.waitForSelector('.learn');
    await press('n'); await p.waitForSelector('.learn'); await p.waitForSelector('[data-k=n]'); await home();
    await press('s' + s); await p.waitForSelector('.menu'); await press('test'); await p.waitForSelector('.dots'); await answerAll(0); await home();
  }
  o.done.sections = await p.$$eval('.sec.done', (x) => x.length);
  o.flow.earnTotal = o.earn.length; o.earnKeys = o.earn.map((e) => e.lesson);
  // 6) السحب بالفأرة يلوّن عدة قطع
  await press('s0'); await p.waitForSelector('.menu'); await press('p1'); await p.waitForSelector('.dots');
  for (let t = 0; t < 8; t++) {
    const q = (await p.evaluate(() => window.__last))[t];
    if (q.fmt === 'shade') {
      const boxes = await p.$$eval('.piece', (x) => x.map((e) => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }));
      if (boxes.length >= 3) {
        await p.mouse.move(boxes[0][0], boxes[0][1]); await p.mouse.down(); await p.mouse.move(boxes[1][0], boxes[1][1], { steps: 6 }); await p.mouse.move(boxes[2][0], boxes[2][1], { steps: 6 }); await p.mouse.up();
        o.flow.dragged = await p.$$eval('.piece.on', (x) => x.length); break;
      }
    }
    const q2 = (await p.evaluate(() => window.__last))[t];
    if (q2.fmt === 'shade') { for (let k = 0; k < q2.n; k++) await press('p' + k); await press('done'); } else await press('o' + q2.answer);
    await p.waitForFunction((t) => document.querySelectorAll('.dots i')[t + 1] && document.querySelectorAll('.dots i')[t + 1].classList.contains('now'), t, { timeout: 8000 });
  }
  console.log(JSON.stringify(o)); await b.close();
})().catch(async (e) => { if (process.env.T_SHOT && PAGE) await PAGE.screenshot({ path: process.env.T_SHOT }); console.log(JSON.stringify({ errs: ['FATAL ' + e.message + ' @' + STEP], earn: [], flow: {}, done: {} })); process.exit(0); });
"""
    cookie = c.get_cookie("session").value
    import time
    stop = threading.Event()
    def ager():   # حماية «نجمتان خلال 20 ثانية» في السيرفر تعمل؛ نؤقدم سجل النجوم حتى لا يبطئ الاختبار السريع
        d2 = connect(P.db)
        while not stop.is_set():
            try:
                d2.execute("UPDATE stars_log SET ts=? WHERE kind='learn'", (time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - 120)),)); d2.commit()
            except Exception:
                pass
            stop.wait(0.15)
    threading.Thread(target=ager, daemon=True).start()
    pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=540,
                        env={**os.environ, "T_COOKIE": cookie, "T_URL": f"http://127.0.0.1:{srv.server_port}/", "T_TILE": str(lid), "T_SHOT": os.environ.get("T_SHOT", "")})
    srv.shutdown(); stop.set()
    try:
        o = json.loads(pr.stdout.strip().splitlines()[-1])
    except Exception:
        print(pr.stdout[-600:], pr.stderr[-900:]); o = {"errs": ["?"], "earn": [], "flow": {}, "done": {}}
    f, d = o.get("flow", {}), o.get("done", {})
    res.append(ok(not o["errs"], f"Chromium: تُحمَّل وتُنجَز فيها تمارين كل الأقسام بلا أخطاء JS ({o['errs'][:2]})"))
    res.append(ok(not o.get("ext"), f"لا طلبات إلى خارج السيرفر ({o.get('ext')})"))
    res.append(ok(f.get("earnAfterPractice") == 0, "التمرين المنفرد لا يطلب نجمة"))
    res.append(ok(f.get("earnAfterFail") == 0 and "تحتاج" in d.get("failMsg", ""), f"اختبار راسب (4 من 8) لا يطلب نجمة ويشرح ما يلزم ({d.get('failMsg')})"))
    res.append(ok(f.get("earnAfterPass") == 1 and d.get("badge"), "اجتياز الاختبار يطلب نجمة واحدة ويعرض «+1 ⭐»"))
    res.append(ok(f.get("earnAfterRepeat") == 2 and not d.get("badgeRepeat"), "إعادة القسم ترسل نفس المفتاح والسيرفر يرد 0 (بلا شارة)"))
    ks = o.get("earnKeys", [])
    res.append(ok(set(ks) == set(keys) and len(ks) == 2 + 8, f"مفتاح لكل قسم ({len(set(ks))} مفتاحاً فريداً من 9، و{len(ks)} طلباً)"))
    res.append(ok(d.get("mark") == 1 and d.get("sections") == 9, f"الخريطة تعلّم الأقسام المنجزة ({d.get('mark')} ثم {d.get('sections')})"))
    res.append(ok((f.get("dragged") or 0) >= 3, f"السحب بالفأرة/اللمس يلوّن عدة قطع ({f.get('dragged')})"))
    # السيرفر الحقيقي هو الحَكَم: 9 نجوم بالضبط رغم الإعادة
    got = db.execute("SELECT COALESCE(SUM(amount),0) FROM stars_log WHERE kind='learn' AND to_id=?", (uid,)).fetchone()[0]
    res.append(ok(got == 9, f"السيرفر منح 9 نجوم بالضبط (قسم واحد = نجمة واحدة مدى الحياة، رغم 10 طلبات) ← {got}"))
    n_lessons = db.execute("SELECT COUNT(*) FROM stars_lessons WHERE user_id=?", (uid,)).fetchone()[0]
    res.append(ok(n_lessons == 9, f"سجل الأقسام: 9 أقسام ({n_lessons})"))
else:
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص الخادم والمولّد فقط)"))

cl = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
# السطر يبقى في السجل بعد الإصدار (يتحول عنوانه من «قيد التحضير» إلى رقم الإصدار)، فنبحث في كل الأقسام
line = next((l for l in cl.splitlines() if l.startswith("- ") and "الكسور" in l), "")
res.append(ok(bool(line) and len(line) <= 220 and not re.search(r"\.(js|py|html)|البند", line), f"سطر CHANGELOG قصير بلغة المستخدم ({len(line)} حرفاً)"))
passed = sum(res)
print(f"{passed}/{len(res)} نجح")
sys.exit(0 if passed == len(res) else 1)
