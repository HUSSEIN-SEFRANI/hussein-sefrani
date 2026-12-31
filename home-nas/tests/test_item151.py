"""البند 151: «منهاج اللغة العربية» (العربي لغير العرب): المجموعة الجديدة، بيانات المستوى 1، الترجمة، اختبار تحديد المستوى، وتشغيل كروميوم."""
import json, re, subprocess, sys, tempfile, time, socket, os
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from homenas.appcats import CATS, DEFAULT_CATS, CAT_KEYS
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
NAME = "منهاج اللغة العربية"
G = APP / "games" / NAME
res.append(ok(G.is_dir() and (G / "index.html").is_file(), "مجلد التطبيق موجود"))
aj = json.loads((G / "app.json").read_text(encoding="utf-8"))
res.append(ok(aj["type"] == "education" and aj["name"] == NAME, "app.json: تعليم والاسم صحيح"))
res.append(ok(DEFAULT_CATS.get(NAME) == "curriculum" and ("curriculum", NAME, "learn") in CATS, "مجموعة «منهاج اللغة العربية» في صفوف التعليم"))
tv = (APP / "static/js/i18n-tv.js").read_text(encoding="utf-8")
m = re.search(r'"' + NAME + r'": \[("[^"]+"(?:, )?){4}\]', tv)
res.append(ok(bool(m), "اسم المجموعة مترجم إلى 4 لغات في التلفاز (الإنجليزية والفرنسية والتركية والهولندية)"))
res.append(ok(f'"{NAME}": ["' in (APP / "static/js/i18n-more4.js").read_text(encoding="utf-8"), "اسم المجموعة مترجم في لوحة التحكم"))
res.append(ok((G / "cover.jpg").stat().st_size < 60000, "غلاف التطبيق موجود وصغير"))
size = sum(f.stat().st_size for f in G.rglob("*") if f.is_file())
res.append(ok(size < 600_000, f"حجم التطبيق صغير: {size // 1024} كيلوبايت"))
# --- لا موارد خارجية
bad = []
for f in list(G.glob("*.js")) + list(G.glob("*.css")) + list(G.glob("*.html")):
    if f.name in ("kit.js",): continue
    for u in re.findall(r"""(?:src|href|url\()\s*=?\s*["']?(https?://[^"') ]+)""", f.read_text(encoding="utf-8")):
        bad.append((f.name, u))
res.append(ok(not bad, f"لا موارد خارجية: {bad}"))
res.append(ok(json.loads((G / "audio/index.json").read_text()) == {}, "خانة الصوت الاختيارية فارغة (لا ملفات صوت مولَّدة)"))
# --- ملفات JS سليمة النحو
for f in G.glob("*.js"):
    r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
    res.append(ok(r.returncode == 0, f"node --check {f.name} {r.stderr[:120]}"))
# --- كل مفاتيح الترجمة موجودة بالإنجليزية والفرنسية
lang = (G / "ui-strings.js").read_text(encoding="utf-8")
keys = set()
def tkeys(src):
    out, i = [], 0
    while True:
        m = re.search(r"\bT\(", src[i:])
        if not m: break
        st = i + m.end(); depth = 1; j = st; instr = None
        while j < len(src) and depth:
            ch = src[j]
            if instr:
                if ch == "\\": j += 1
                elif ch == instr: instr = None
            elif ch in "\"'`": instr = ch
            elif ch == "(": depth += 1
            elif ch == ")": depth -= 1
            j += 1
        out += re.findall(r'"((?:[^"\\]|\\.)*[\u0600-\u06FF](?:[^"\\]|\\.)*)"', src[st:j - 1]); i = j
    return out
for f in ("game.js", "level1.js", "level2.js", "level3.js", "level4.js", "level5.js", "level6.js", "level7.js", "level8.js", "level9.js", "dialects.js", "grammar.js", "placement.js", "vocab.js", "reading.js"):
    s = (G / f).read_text(encoding="utf-8")
    keys |= {k for k in tkeys(s) if len(k) > 1}
    for m in re.finditer(r'G\.explain\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"', s): keys |= {x for x in m.groups() if x}
    keys |= set(re.findall(r'(?:ti|gr): "([^"]+)"', s)) | set(re.findall(r'\bS\("[a-z]+", "[^"]+", "([^"]+)"', s)) | set(re.findall(r'add\(\d, "story", "📖", "([^"]+)"', s))
keys |= {"في الشام", "في الشام والعراق", "جملة اسمية", "جملة فعلية", "نفي الجملة الاسمية", "نفي الفعل في الحاضر", "نفي الماضي", "نفي المستقبل", "نفي الماضي أو الحاضر", "ما أداة نفي المستقبل؟", "ما أداة نفي الماضي؟", "ما أداة نفي الجملة الاسمية؟", "في السوق", "موعد عند الطبيب"}
for k in ["بلا نقاط", "نقطة واحدة فوقه", "نقطة واحدة تحته", "نقطتان فوقه", "نقطتان تحته", "ثلاث نقاط فوقه", "في أول الكلمة", "في وسط الكلمة", "في آخر الكلمة", "منفصل", "أول", "وسط", "آخر"]: keys.add(k)
parts = lang.split("  fr: {")
miss = [k for k in keys if f'"{k}"' not in parts[0] or f'"{k}"' not in parts[1]]
res.append(ok(not miss, f"{len(keys)} نصاً مترجماً بلغتين، الناقص: {miss}"))
res.append(ok(parts[0].count('": "') == parts[1].count('": "'), "عدد ترجمات en = fr"))

# --- كروميوم: بيانات وتدفّق
sock = socket.socket(); sock.bind(("127.0.0.1", 0)); port = sock.getsockname()[1]; sock.close()
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "-d", str(APP), "-b", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
JS = r"""
const { chromium } = require('playwright');
(async () => {
  const out = {}; const b = await chromium.launch(); const base = process.argv[2];
  const mk = async (lang) => { const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.errs = [];
    p.on('pageerror', e => p.errs.push(String(e))); await p.goto(base + '?lang=' + lang); await p.waitForFunction(() => window.__ar9ready); return p; };
  let p = await mk('ar');
  out.data = await p.evaluate(() => {
    const L = AR9.letters, r = {};
    r.n = L.length; r.uniq = new Set(L.map(x => x.c)).size; r.nonjoin = AR9.nonJoin.join('');
    const strip = s => s.replace(/[\u064B-\u065F\u0670]/g, '').replace(/[أإآ]/g, 'ا');
    r.badStart = L.filter(x => strip(x.w.a)[0] !== x.c).map(x => x.c);
    r.noFields = L.filter(x => !(x.n && x.nt && x.sd && x.s.en && x.s.fr && x.w.en && x.w.fr && x.w.e && x.w.t)).map(x => x.c);
    r.sd = new Set(L.map(x => x.sd)).size;
    r.exBad = []; for (const x of L) { if (!x.ex || x.ex.length !== 3) { r.exBad.push(x.c + ':n'); continue; } for (const e of x.ex) { if (AR9.markIndex(e.a, x.c, e.pos) < 0 || !(e.en && e.fr && e.e && e.t)) r.exBad.push(x.c + ':' + e.pos); } }
    r.groupsBad = AR9.groups.flat().filter(c => !AR9.byChar[c]);
    // الأسئلة: كل سؤال له إجابة واحدة صحيحة ضمن خيارات غير مكررة
    const bad = []; let total = 0;
    for (const lv of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) for (const s of AR9.sec[lv]) for (let i = 0; i < (s.story ? 0 : 150); i++) {
      const qs = (s.test || s.quiz)(8); total += qs.length;
      if (!qs.length) bad.push(s.id + ':empty');
      for (const q of qs) { if (!(q.answer >= 0 && q.answer < q.opts.length) || new Set(q.opts).size !== q.opts.length || q.opts.length < 2) bad.push(s.id + ':' + q.sig); }
    }
    r.bad = bad.slice(0, 8); r.total = total; r.sections = AR9.sectionCount(); r.lv = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(n => AR9.sec[n].length).join(',');
    r.verses = [AR9.verses.length, new Set(AR9.verses.map(v => v.a1)).size, AR9.verses.every(v => v.p && v.e && v.a1 && v.a2 && v.en && v.fr && v.src), AR9.proverbs.length].join(':');
    r.stories = AR9.stories.map(s => [s.qs.length, s.qs.every(q => q.o.length === 4 && q.k >= 0 && q.k < 4 && new Set(q.o.map(x => x.a)).size === 4 && q.en && q.fr && q.o.every(x => x.en && x.fr)), s.gloss.length, s.paras.length].join(':'));
    r.bankBad = AR9.bank.filter(w => !(w.a && w.t && w.en && w.fr && w.e)).length + AR9.sentences.filter(w => !(w.a && w.t && w.en && w.fr && w.e)).length; r.bankN = AR9.bank.length + ':' + AR9.sentences.length;
    const pl = AR9.placement(); r.pl = pl.length; r.plLv = pl.map(q => q.lv).join('');
    r.plBad = pl.filter(q => !(q.answer >= 0 && q.answer < q.opts.length) || new Set(q.opts).size !== q.opts.length).map(q => q.sig);
    return r; });
  // تدفّق كامل: تخطّي ← مستوى 1 ← اختبار قسم بإجابات صحيحة ← نجمة محفوظة
  const click = async (k) => { await p.click('[data-k=' + k + ']'); await p.waitForTimeout(120); };
  await click('skip'); await click('lv1'); await click('snames'); await click('test');
  for (let i = 0; i < 8; i++) { const a = await p.evaluate(() => { const o = AR9.cur; const q = [...document.querySelectorAll('.dots,.pill')]; const n = +document.querySelector('.top .pill').textContent.split('/')[0].replace(/\D/g,''); return o.qs[n - 1].answer; });
    await p.click('[data-k=o' + a + ']'); await p.waitForTimeout(1550); }
  out.done = await p.evaluate(() => Object.keys(AR9.S.done));
  out.resultStars = await p.locator('.stars').count();
  // خطأ ثم صحيح ← يدخل المراجعة ويُعاد في آخر التمرين
  await p.evaluate(() => AR9.home()); await p.waitForTimeout(150);
  await click('lv1'); await click('sdots'); await click('prac');
  const ans = await p.evaluate(() => AR9.cur.qs[0].answer);
  await p.click('[data-k=o' + (ans === 0 ? 1 : 0) + ']'); await p.waitForTimeout(100);
  out.wrongSaved = await p.evaluate(() => Object.keys(AR9.S.wrong).length);
  await p.click('[data-k=o' + ans + ']'); await p.waitForTimeout(1500);
  out.retryAppended = await p.evaluate(() => document.querySelector('.top .pill').textContent.trim());
  // اختبار تحديد المستوى بإجابات كلها صحيحة
  await p.evaluate(() => AR9.home()); await p.waitForTimeout(150);
  await click('pl2'); await click('go');
  for (let i = 0; i < 20; i++) { const a = await p.evaluate(() => { const n = +document.querySelector('.top .pill').textContent.split('/')[0].replace(/\D/g,''); return AR9.cur.qs[n - 1].answer; });
    await p.click('[data-k=o' + a + ']'); await p.waitForTimeout(760); }
  out.placed = await p.evaluate(() => [AR9.S.placed, AR9.S.start]);
  // الإعدادات: التشكيل يُخفى
  await p.evaluate(() => { AR9.S.set.tashkeel = false; });
  out.noTash = await p.evaluate(() => AR9.V('أَسَد'));
  // قصة: اقرأ ثم 10 أسئلة بإجابات صحيحة ← نجمة
  await p.evaluate(() => AR9.home()); await p.waitForTimeout(150);
  await click('lv4'); await click('sstory'); await click('read'); await p.waitForTimeout(150);
  out.storyText = await p.evaluate(() => document.querySelector('.story').textContent.length);
  await click('gl'); out.gloss = await p.evaluate(() => document.querySelectorAll('.gloss > div').length);
  await click('q');
  for (let i = 0; i < 10; i++) { const a = await p.evaluate(() => { const n = +document.querySelector('.top .pill').textContent.split('/')[0].replace(/\D/g,''); return AR9.cur.qs[n - 1].answer; });
    if (i === 3) { await click('peek'); out.peek = await p.evaluate(() => !!document.querySelector('.peekov')); await click('peek'); }
    await p.click('[data-k=o' + a + ']'); await p.waitForTimeout(1500); }
  out.storyDone = await p.evaluate(() => Object.keys(AR9.S.done).filter(k => k.includes('story')));
  // الأشهر الهجرية تُخفى عند إطفاء المحتوى الإسلامي
  out.hijri = await p.evaluate(() => { const has = () => AR9.sec[4].filter(s => !(s.islamic && !AR9.islamic)).some(s => s.id === 'hijri'); const a = has(); AR9.islamic = false; const b = has(); AR9.islamic = true; return [a, b]; });
  // مستوى 8: أبيات بلا شعراء معاصرين؛ المستوى 9: شهادة؛ اللهجات: قسم خاص
  out.cert = await p.evaluate(async () => { AR9.home(); await new Promise(r => setTimeout(r, 150)); document.querySelector('[data-k=lv9]').click(); await new Promise(r => setTimeout(r, 200));
    document.querySelector('[data-k=cert]').click(); await new Promise(r => setTimeout(r, 200)); return [!!document.querySelector('.cert'), document.querySelectorAll('.cr').length]; });
  out.final = await p.evaluate(() => { const s = AR9.sec[9].find(x => x.id === 'final'); const qs = s.test(); return [qs.length, new Set(qs.map(x => x.sig)).size]; });
  out.dia = await p.evaluate(() => { AR9.home(); return !!document.querySelector('[data-k=lv10].dia'); });
  out.zones = await p.evaluate(() => { const s = AR9.sec[2].find(x => x.id === 'zones'); const cards = s.learn(); const svg = cards.filter(c => c.html.includes('<svg')).length;
    const letters = new Set(); document.createElement('div'); const qs = []; for (let i = 0; i < 60; i++) qs.push(...s.quiz(6)); return [cards.length, svg, qs.length > 200]; });
  out.roots = await p.evaluate(() => { const s = AR9.sec[6].find(x => x.id === 'roots'); const qs = []; for (let i = 0; i < 60; i++) qs.push(...s.quiz(6)); return [s.learn().length, qs.length > 200]; });
  // بحث القاموس: بالعربية بلا تشكيل، وبالنطق اللاتيني، وبالمعنى
  await p.evaluate(() => AR9.home()); await p.waitForTimeout(150); await click('dc');
  const dsearch = async (v) => { await p.fill('.dsearch', v); await p.waitForTimeout(500); return p.evaluate(() => [...document.querySelectorAll('.drow .dw')].map(x => x.textContent.trim())); };
  out.dArabic = await dsearch('كتاب'); out.dLatin = await dsearch('kitaab'); out.dMean = await dsearch('library');
  out.dFocus = await p.evaluate(() => document.activeElement && document.activeElement.className.includes('dsearch'));
  await p.evaluate(() => { document.querySelector('.dsearch').dispatchEvent(new KeyboardEvent('keydown', { key: 'Backspace', bubbles: true })); }); out.dStay = await p.evaluate(() => !!document.querySelector('.dsearch'));
  out.delay = await p.evaluate(() => [AR9.earnDelay(100000, 0), AR9.earnDelay(100000, 95000), AR9.earnDelay(100000, 70000)]);
  out.timer = await p.evaluate(async () => { AR9.S.set.timer = 1; AR9.home(); await new Promise(r => setTimeout(r, 120)); document.querySelector('[data-k=lv1]').click(); await new Promise(r => setTimeout(r, 150));
    document.querySelector('[data-k=sdots]').click(); await new Promise(r => setTimeout(r, 150)); document.querySelector('[data-k=prac]').click(); await new Promise(r => setTimeout(r, 200));
    const hasBar = !!document.querySelector('.tbar'); await new Promise(r => setTimeout(r, 1350)); const okShown = !!document.querySelector('.opt.ok'); const txt = document.querySelector('.cheer').textContent;
    await new Promise(r => setTimeout(r, 2000)); const n = document.querySelector('.top .pill').textContent.trim(); const wrongSaved = Object.keys(AR9.S.wrong).length; AR9.S.set.timer = 10; return [hasBar, okShown, txt.length > 0, n, wrongSaved]; });
  out.errsAr = p.errs;
  // اللغات: en وfr وtr (تعرض الإنجليزية) وnl
  for (const l of ['en', 'fr', 'tr', 'nl']) { const q = await mk(l); await q.waitForTimeout(150);
    out['lang_' + l] = await q.evaluate(() => [document.documentElement.dir, document.documentElement.lang, document.querySelector('.ttl').textContent.trim()]);
    out['err_' + l] = q.errs; }
  // اللغة الأم عند أول تشغيل: بلا ?lang تظهر الشاشة، والاختيار يُحفظ
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 } }); const f = await ctx.newPage(); f.errs = []; f.on('pageerror', e => f.errs.push(String(e)));
  await f.goto(base); await f.waitForFunction(() => window.__ar9ready);
  out.pick1 = await f.evaluate(() => [...document.querySelectorAll('[data-k^=nl-]')].map(x => x.dataset.k));
  await f.click('[data-k=nl-fr]'); await f.waitForTimeout(200);
  out.fr1 = await f.evaluate(() => [K.lang, document.documentElement.dir, document.querySelector('.ttl').textContent.trim(), AR9.S.nl]);
  await f.goto(base); await f.waitForFunction(() => window.__ar9ready); await f.waitForTimeout(150);
  out.fr2 = await f.evaluate(() => [!!document.querySelector('[data-k^=nl-]'), K.lang, document.querySelector('.ttl').textContent.trim()]);
  await f.click('[data-k=skip]'); await f.waitForTimeout(150); await f.click('[data-k=st]'); await f.waitForTimeout(150); await f.click('[data-k=nl]'); await f.waitForTimeout(150);
  out.cycle = await f.evaluate(() => [K.lang, AR9.S.nl]);
  out.errPick = f.errs;
  // الشعر مخفي افتراضياً (لم يراجعه صاحب المشروع) ويظهر بمعامل ?poetry=1 للمراجعة
  out.poetryDef = await p.evaluate(() => { const ids = AR9.levels.find(l => l.n === 8) && [...document.querySelectorAll('x')]; const vis = (AR9.sec[8] || []).filter(s => !(s.islamic && !AR9.islamic) && !(s.hold && !AR9.poetryOn)).map(s => s.id);
    const leak = []; for (let i = 0; i < 80; i++) { const q = AR9.sec[9].find(s => s.id === 'final').test(); q.forEach(x => { if (/^(pq|eq|lq|vm):(iq|tr|zu|an|ha|ka|mu|at|iz|sh|hf|sb)[0-9]/.test(x.sig)) leak.push(x.sig); }); }
    return [AR9.poetryOn, vis.join(','), leak.length, AR9.words.some(w => w.a.includes('…') && w.lv === 8)]; });
  const pp = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await pp.goto(base + '?lang=en&poetry=1'); await pp.waitForFunction(() => window.__ar9ready);
  out.poetryOn = await pp.evaluate(() => [AR9.poetryOn, AR9.sectionCount(), AR9.words.some(w => w.a.includes('…') && w.lv === 8)]);
  console.log(JSON.stringify(out)); await b.close();
})().catch(e => { console.log(JSON.stringify({ crash: String(e) })); process.exit(1); });
"""
try:
    time.sleep(1)
    npm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    jsf = Path(tempfile.mkdtemp()) / "t.js"; jsf.write_text(JS)
    url = f"http://127.0.0.1:{port}/games/" + __import__("urllib.parse").parse.quote(NAME) + "/index.html"
    r = subprocess.run(["node", str(jsf), url], capture_output=True, text=True, env={**os.environ, "NODE_PATH": npm}, timeout=200)
    try: o = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: o = {"crash": r.stdout[-300:] + r.stderr[-300:]}
finally:
    srv.terminate()
if "crash" in o:
    res.append(ok(False, "تعذّر تشغيل كروميوم: " + o["crash"]))
else:
    d = o["data"]
    res.append(ok(d["n"] == 28 and d["uniq"] == 28 and d["sd"] == 28, "28 حرفاً فريداً بأصوات لاتينية متمايزة"))
    res.append(ok(d["nonjoin"] == "ادذرزو", "الحروف التي لا تتصل: ادذرزو (" + d["nonjoin"] + ")"))
    res.append(ok(not d["badStart"], f"كلمة المثال تبدأ بحرفها: {d['badStart']}"))
    res.append(ok(not d["exBad"], f"لكل حرف 3 كلمات بصور (أول/وسط/آخر) والحرف موجود في موضعه فيلوَّن: {d['exBad']}"))
    res.append(ok(not d["noFields"] and not d["groupsBad"], "كل حرف له اسم وصوت ومعنى بالإنجليزية والفرنسية وغيرها"))
    res.append(ok(d["sections"] == aj["sections"] == 73 and d["lv"] == "7,7,4,11,8,13,7,10,7,4" and d["verses"] == "37:37:true:8" and d["bankBad"] == 0 and d["stories"] == ["10:true:10:2"] * 6, f"عدد الأقسام (7+7+4+11+8+13+7+10+7+4) = app.json، وبنك الكلمات والجمل كامل {d['bankN']}"))
    res.append(ok(not d["bad"] and d["total"] > 15000, f"{d['total']} سؤالاً مولَّداً: إجابة واحدة صحيحة وخيارات فريدة {d['bad']}"))
    res.append(ok(d["pl"] == 20 and d["plLv"] == "11222334455566778899" and not d["plBad"], f"اختبار المستوى: 20 سؤالاً موزعة {d['plLv']} {d['plBad']}"))
    res.append(ok(o["done"] == ["مستوى1:names"], f"اجتياز اختبار القسم يحفظ النجمة: {o['done']}"))
    res.append(ok(o["resultStars"] == 1, "شاشة النتيجة ظهرت"))
    res.append(ok(o["wrongSaved"] == 1 and o["retryAppended"].endswith("9"), f"الخطأ يُحفظ للمراجعة ويُعاد في آخر التمرين ({o['wrongSaved']}، {o['retryAppended']})"))
    res.append(ok(o["placed"] == [True, 9], f"اختبار تحديد المستوى يحفظ المستوى المقترح (الأعلى المتاح 9): {o['placed']}"))
    res.append(ok(o["noTash"] == "أسد", "إخفاء التشكيل يعمل"))
    res.append(ok(o["lang_en"][:2] == ["ltr", "en"] and o["lang_fr"][:2] == ["ltr", "fr"] and o["lang_tr"][:2] == ["ltr", "en"] and o["lang_nl"][:2] == ["ltr", "en"], "الاتجاه واللغة: en وfr، والتركية والهولندية تعرضان الإنجليزية"))
    res.append(ok(o["lang_en"][2] == "Arabic Language Curriculum" and o["lang_fr"][2] == "Programme de langue arabe", "العنوان مترجم"))
    res.append(ok(o["storyText"] > 200 and o["gloss"] == 10 and o["peek"] and o["storyDone"] == ["مستوى4:story"], f"قراءة النص: النص كامل والكلمات المساعدة (10) والنص أثناء الأسئلة وحفظ النجمة {o['storyDone']}"))
    res.append(ok(o["cert"] == [True, 9] and o["final"][0] == 20 and o["final"][0] == o["final"][1] and o["dia"], f"شهادة التقدّم (9 مستويات)، واختبار الإتقان 20 سؤالاً فريداً، وبطاقة اللهجات: {o['cert']} {o['final']} {o['dia']}"))
    res.append(ok(o["zones"][0] == 11 and o["zones"][1] == 10 and o["zones"][2] and o["roots"][0] == 7 and o["roots"][1], f"مخارج الحروف (10 رسوم SVG) والجذر الثلاثي (6 جذور): {o['zones']} {o['roots']}"))
    strip = lambda L: [re.sub("[\u064B-\u065F\u0670]", "", x) for x in L]
    res.append(ok("كتاب" in strip(o["dArabic"]) and "كتاب" in strip(o["dLatin"]) and "مكتبة" in strip(o["dMean"]) and o["dFocus"] and o["dStay"], f"بحث القاموس بالعربية والنطق والمعنى، ويبقى المؤشر في الحقل: {o['dArabic'][:2]} {o['dLatin'][:2]} {o['dMean'][:2]}"))
    res.append(ok(o["poetryDef"] == [False, "proverbs,poets,rhet,story,test", 0, False] and o["poetryOn"] == [True, 78, True], f"الشعر مخفي افتراضياً ولا يتسرب للمراجعة والاختبار النهائي، ويظهر بـ?poetry=1: {o['poetryDef']} {o['poetryOn']}"))
    res.append(ok(o["timer"][0] and o["timer"][1] and o["timer"][2] and o["timer"][3].startswith("2") and o["timer"][4] >= 1, f"مؤقّت الإجابة: شريط الوقت، وعند انتهائه يظهر الصحيح ويُحفظ الخطأ وينتقل للتالي: {o['timer']}"))
    res.append(ok(o["delay"] == [0, 16000, 0], f"التطبيق يؤخّر طلب النجمة حتى تمضي 21 ثانية على آخر طلب: {o['delay']}"))
    res.append(ok(o["hijri"] == [True, False], "قسم الأشهر الهجرية يُخفى عند إطفاء المحتوى الإسلامي"))
    res.append(ok(o["pick1"] == ["nl-fr", "nl-en", "nl-ar"], "أول تشغيل: اختيار اللغة الأم (فرنسية، إنجليزية، عربية)"))
    res.append(ok(o["fr1"][:2] == ["fr", "ltr"] and o["fr1"][2] == "Programme de langue arabe" and o["fr1"][3] == "fr", f"اختيار الفرنسية يغيّر الواجهة ويُحفظ: {o['fr1']}"))
    res.append(ok(o["fr2"] == [False, "fr", "Programme de langue arabe"], f"بعد إعادة الفتح لا تظهر الشاشة وتبقى الفرنسية: {o['fr2']}"))
    res.append(ok(o["cycle"] == ["en", "en"], f"تغيير اللغة من «العرض»: {o['cycle']}"))
    errs = [e for k in ("errsAr", "errPick", "err_en", "err_fr", "err_tr", "err_nl") for e in o[k]]
    res.append(ok(not errs, f"لا أخطاء في وحدة التحكم: {errs[:3]}"))

# --- السيرفر الحقيقي: نجمة لكل قسم (مرة واحدة) من تطبيق التعليم، والتصنيف في قائمة التلفاز
import shutil as _sh, tempfile as _tf
from urllib.parse import quote as _q
from werkzeug.security import generate_password_hash as _gp
from homenas import create_app
from homenas.core import connect, Paths
_tmp = Path(_tf.mkdtemp()); _cfg = {"secret_key": "t", "data_dir": str(_tmp / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
_app = create_app(_cfg, start_indexer=False); _P = Paths(_cfg["data_dir"]); _db = connect(_P.db); _now = "2026-01-01T00:00:00"
_db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('kid',?,0,?,'adult')", (_gp("x"), _now)); _db.commit()
from homenas import tv as _tv
_edu = _tv.share_dir(_db, _P, "learn"); _sh.copytree(G, _edu / NAME)
_db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (1,'ألعاب','games',?, 'games','#000,#111',0,?)", (_tv.GAMES_PATH, _now))
_db.execute("DELETE FROM settings WHERE key='learn_shared_v1'"); _db.commit(); _tv.learn_migrate(_db, _P)
try:
    _tid = _db.execute("SELECT id FROM tv_tiles WHERE user_id=1 AND kind='learn'").fetchone()[0]
    _c = _app.test_client(); _c.post("/api/tv/login", json={"id": 1})
    def _earn(lesson): return _c.post("/api/tv/stars/earn", json={"amount": 1, "game": NAME, "reason": "r", "lesson": lesson}, headers={"Referer": f"http://127.0.0.1/tv/game/{_tid}/{_q(NAME)}/index.html"}).get_json()
    import time as _time
    def _age():   # كما في test_item121: نؤخّر سجل النجوم دقيقتين فلا تعمل حماية الـ20 ثانية
        lt = _time.localtime(); mid = _time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
        _db.execute("UPDATE stars_log SET ts=? WHERE kind='learn'", (_time.strftime("%Y-%m-%dT%H:%M:%S", _time.localtime(max(_time.time() - 120, mid))),)); _db.commit()
    a = _earn("مستوى1:names"); _age(); b = _earn("مستوى1:names"); _age(); c2 = _earn("مستوى4:story")
    res.append(ok(a and a.get("added") == 1 and a.get("learn"), f"اجتياز قسم في السيرفر الحقيقي ← نجمة واحدة: {a}"))
    quick = _earn("مستوى2:vowels")
    res.append(ok(quick and quick.get("added") == 0 and quick.get("capped"), "حماية الـ20 ثانية في السيرفر تمنع النجمة الفورية الثانية (لذلك يؤخّر التطبيق الطلب)"))
    res.append(ok(b and b.get("added") == 0, f"إعادة القسم نفسه ← لا نجمة ثانية: {b}"))
    res.append(ok(c2 and c2.get("added") == 1, f"قسم آخر (قراءة) ← نجمة: {c2}"))
    items = {x["name"]: x for x in _c.get(f"/api/tv/tile/{_tid}/list").get_json()["items"]}
    res.append(ok(items.get(NAME, {}).get("cat") == "curriculum", f"التصنيف في قائمة التلفاز: {items.get(NAME, {}).get('cat')}"))
except Exception as e:
    res.append(ok(False, f"اختبار السيرفر الحقيقي فشل: {e!r}"))

print(f"{sum(res)}/{len(res)} نجح")
