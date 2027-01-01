"""البند 154: تطبيق «السيرة النبوية» (الدفعة 1: ما قبل البعثة): نصوص منقولة من ابن هشام بمصدرها (الجزء والصفحة)، بلا نص مؤلَّف،
تجزئة sha256 للبيانات، يتبع «المحتوى الإسلامي» (120)، نجمة واحدة لقسم عند اجتياز الاختبار، واجهة en/fr، وتشغيل حقيقي في كروميوم."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
G = APP / "games" / "السيرة النبوية"
raw = (G / "seerah-data.js").read_text("utf-8")
D = json.loads(raw[len("window.SEERAH = "):].rstrip(";\n"))
man = json.loads((G / "MANIFEST.json").read_text("utf-8"))

# --- الأمانة: المصدر إلزامي في كل سجل، وبلا حقول مؤلَّفة
bk = D["books"]; bad = []; n = 0
for s in D["sections"]:
    last = (0, 0); seen = set()
    for e in s["events"]:
        n += 1
        src = e.get("source") or {}
        if src.get("book") not in bk or not all(isinstance(src.get(k), int) and src[k] > 0 for k in ("vol", "page", "vol_to", "page_to")): bad.append(e["id"] + ":source")
        if (src.get("vol"), src.get("page")) < last: bad.append(e["id"] + ":order")
        last = (src.get("vol"), src.get("page"))
        if not e.get("text") or any(not p.strip() or re.search(r"PageV|~~|\bms\d{3}\b|  ", p) for p in e["text"]): bad.append(e["id"] + ":text")
        if e["by"] not in ("book", "editor") or not e["heading"]: bad.append(e["id"] + ":heading")
        if e["id"] in seen: bad.append(e["id"] + ":dup")
        seen.add(e["id"])
        if set(e) - {"id", "heading", "by", "group", "text", "source"}: bad.append(e["id"] + ":extra")
res.append(ok(not bad and n == man["events"]["pre"] and n > 40, f"كل سجل له source (كتاب/جزء/صفحة) ونص نظيف بلا علامات ولا حقل مؤلَّف ({n}) {bad[:3]}"))
b = bk["ibn-hisham"]
res.append(ok(all(b.get(k) for k in ("title", "author", "edition", "digital")) and "السقا" in b["edition"], "سجل الكتاب: المؤلف والطبعة والنسخة الرقمية"))
res.append(ok(man["seerah-data.js"] == hashlib.sha256(raw.encode()).hexdigest() and re.fullmatch(r"[0-9a-f]{64}", man["source_sha256"]), "تجزئة sha256 لملف البيانات مطابقة وتجزئة المصدر مسجّلة"))
# مطابقة النص للمصدر حرفاً بحرف إن توفر ملف المصدر (SEERAH_SRC)؛ وإلا يُتجاوز
src = os.environ.get("SEERAH_SRC")
if src and Path(src).exists():
    tmp = Path(tempfile.mkdtemp()); r = subprocess.run([sys.executable, "-I", str(G / "dev" / "build_data.py"), src, str(tmp)], capture_output=True, text=True)
    res.append(ok(r.returncode == 0 and (tmp / "seerah-data.js").read_text("utf-8") == raw, "إعادة توليد البيانات من المصدر تطابق الملف المرفق " + r.stderr[-120:]))
else:
    print("… (تخطّي المطابقة مع المصدر: SEERAH_SRC غير مضبوط)")

# --- لا وجوه ولا رسوم أشخاص: الغلاف ملف نظيف والتطبيق بلا صور سوى الغلاف
res.append(ok(sorted(p.name for p in G.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp")) == ["cover.jpg"], "لا صور في التطبيق سوى الغلاف (لا رسوم أشخاص)"))
# --- نوع التطبيق والتكامل
res.append(ok(json.loads((G / "app.json").read_text("utf-8"))["type"] == "education", "نوعه education (نجمة لقسم)"))
from homenas.core import ISLAMIC_APPS
from homenas.appcats import DEFAULT_CATS
res.append(ok("السيرة النبوية" in ISLAMIC_APPS and DEFAULT_CATS.get("السيرة النبوية") == "islamic", "يتبع «المحتوى الإسلامي» (البند 120) وتصنيفه تعليم إسلامي"))
for f in ("static/js/i18n-more.js", "static/js/i18n-tv.js"):
    res.append(ok('"السيرة النبوية"' in (APP / f).read_text("utf-8"), "اسم التطبيق مترجم في " + f))
res.append(ok((G / "kit.js").read_bytes() == (APP / "static/kit/kit.js").read_bytes() and (G / "kit.css").read_bytes() == (APP / "static/kit/kit.css").read_bytes(), "kit مطابق لنسخة السيرفر"))
gj = (G / "game.js").read_text("utf-8")
res.append(ok("data-i18n" in (G / "index.html").read_text("utf-8") and "K.strings" in (G / "lang.js").read_text("utf-8") and "en:" in (G / "lang.js").read_text("utf-8") and "fr:" in (G / "lang.js").read_text("utf-8"), "الترجمة مفعّلة (en/fr) وواجهة فقط"))
res.append(ok("تطبيق تعليمي ولا يغني عن أهل العلم" in gj and "عنوان وضعه المحقق" in gj, "التنبيه الظاهر (تعليمي لا يغني عن أهل العلم) ووسم عنوان المحقق"))
res.append(ok("lessonDone" in gj and "learn: false" in gj and "PASS = 5" in gj, "النجمة بمفتاح ثابت عند الاجتياز فقط"))
node = shutil.which("node")
res.append(ok(node and subprocess.run([node, "--check", str(G / "game.js")], capture_output=True).returncode == 0, "game.js سليم النحو"))

# --- تشغيل حقيقي
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    print("… (تخطّي التشغيل: لا كروميوم)")
else:
    js = r"""
const { chromium } = require('playwright');
(async () => {
  let ev = null; const out = {}; const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + process.argv[2] + '/index.html'); await p.waitForSelector('.secs');
  out.cards = await p.$$eval('.sec', a => a.length); out.off = await p.$$eval('.sec.off', a => a.length);
  out.note = (await p.textContent('.note')).includes('لا يغني عن أهل العلم');
  await p.click('[data-k=spre]'); await p.click('[data-k=read]'); await p.click('[data-k=e0]');
  out.src = await p.textContent('.src'); out.tag = await p.textContent('.tag');
  await p.click('[data-k=back]'); await p.click('[data-k=back]'); await p.click('[data-k=back]');
  await p.click('[data-k=src]'); out.about = (await p.textContent('.about')).includes('السقا');
  await p.click('[data-k=back]');
  await p.click('[data-k=spre]'); await p.click('[data-k=test]');
  out.qs = 0;
  for (let q = 0; q < 8; q++) {
    await p.waitForSelector('.qopts .opt'); out.qs++;
    ev = ev || await p.evaluate(() => window.SEERAH.sections[0].events);
    const bare = h => h.replace(/^\(/, '').replace(/\)$/, '').trim();
    const qt = await p.textContent('.q'); const opts = await p.$$eval('.qopts .opt', a => a.map(x => x.textContent.trim()));
    let want;
    if (qt.includes('«')) { const sn = qt.split('«')[1].split('»')[0].replace(/ …$/, ''); const e = ev.find(x => x.text.join(' ').startsWith(sn)); want = opts.indexOf(bare(e.heading)); }
    else { const ix = opts.map(o => ev.findIndex(x => bare(x.heading) === o)); want = ix[0] < ix[1] ? 0 : 1; }
    await p.click('[data-k=o' + want + ']');
    out.line = out.line || (await p.textContent('.srcline'));
    await p.waitForTimeout(2700);
  }
  await p.waitForSelector('.stars'); out.result = await p.textContent('h1');
  const en = await b.newPage(); await en.goto('file://' + process.argv[2] + '/index.html?lang=en'); await en.waitForSelector('.secs');
  out.en = await en.textContent('.ttl'); out.dir = await en.evaluate(() => document.documentElement.dir);
  const fr = await b.newPage(); await fr.goto('file://' + process.argv[2] + '/index.html?lang=fr'); await fr.waitForSelector('.secs');
  out.fr = await fr.textContent('.ttl');
  out.errs = errs; console.log(JSON.stringify(out)); await b.close();
})().catch(e => { console.log(JSON.stringify({ err: String(e) })); process.exit(1); });
"""
    jf = Path(tempfile.mkdtemp()) / "t.js"; jf.write_text(js)
    r = subprocess.run([node, str(jf), str(G)], capture_output=True, text=True, timeout=200, env={**os.environ, "NODE_PATH": subprocess.run([node, "-e", "console.log(require.resolve('playwright').split('node_modules')[0]+'node_modules')"], capture_output=True, text=True).stdout.strip()})
    try: o = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: o = {"err": r.stdout[-200:] + r.stderr[-200:]}
    res.append(ok(o.get("cards") == 5 and o.get("off") == 3 and o.get("note"), f"الرئيسية: 4 أقسام (واحد مفعّل الآن) + المصادر + التنبيه {o.get('cards')}/{o.get('off')}"))
    res.append(ok(o.get("src", "").startswith("المصدر: ابن هشام، السيرة النبوية، ج1 ص") and "عنوان" in o.get("tag", ""), "صفحة القراءة تعرض الجزء والصفحة ووسم نوع العنوان: " + str(o.get("src"))))
    res.append(ok(o.get("about"), "شاشة المصادر تذكر الطبعة"))
    res.append(ok(o.get("qs") == 8 and o.get("line") and "ج1 ص" in o["line"], "8 أسئلة وبعد كل جواب صحيح يظهر مصدر الموضع: " + str(o.get("line"))[:60]))
    res.append(ok("ممتاز" in o.get("result", ""), "اجتياز الاختبار يصل إلى شاشة النتيجة: " + str(o.get("result"))))
    res.append(ok("Sira" in o.get("en", "") and o.get("dir") == "ltr" and "Sîra" in o.get("fr", ""), f"الإنجليزية والفرنسية للواجهة ({o.get('en')} / {o.get('fr')})"))
    res.append(ok(not o.get("errs") and not o.get("err"), f"بلا أخطاء في الصفحة {o.get('errs') or o.get('err')}"))
print(f"{sum(res)}/{len(res)} نجح")
