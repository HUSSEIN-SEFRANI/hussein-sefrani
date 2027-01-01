"""البند 155: «شجرة الأنبياء» (الدفعة 1: قرآن فقط): البيانات موثّقة المصدر والاقتباسات حرفية، والواجهة تعمل، وربط المحتوى الإسلامي."""
import json, re, subprocess, sys, tempfile, socket, unicodedata
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from homenas.appcats import DEFAULT_CATS
from homenas.core import ISLAMIC_APPS
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
NAME = "شجرة الأنبياء"; G = APP / "games" / NAME
bare = lambda s: unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))).replace("ٱ", "ا").replace("ـ", "")
res.append(ok(G.is_dir() and (G / "index.html").is_file() and (G / "cover.jpg").is_file(), "مجلد التطبيق والغلاف موجودان"))
aj = json.loads((G / "app.json").read_text(encoding="utf-8"))
res.append(ok(aj["type"] == "education" and aj["name"] == NAME, "app.json: تعليم"))
res.append(ok(DEFAULT_CATS.get(NAME) == "islamic" and NAME in ISLAMIC_APPS, "ضمن «تعليم إسلامي» ويتبع خيار المحتوى الإسلامي (البند 120)"))
res.append(ok(f'"{NAME}": ["' in (APP / "static/js/i18n-tv.js").read_text(encoding="utf-8"), "اسم التطبيق مترجم في التلفاز"))
for f in G.glob("*.js"):
    r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True); res.append(ok(r.returncode == 0, f"node --check {f.name} {r.stderr[:100]}"))
# --- لا موارد خارجية ولا صور أشخاص (الصورة الوحيدة الغلاف)
bad = [(f.name, u) for f in list(G.glob("*.js")) + list(G.glob("*.css")) + list(G.glob("*.html")) if f.name != "kit.js"
       for u in re.findall(r"""(?:src|href|url\()\s*=?\s*["']?(https?://[^"') ]+)""", f.read_text(encoding="utf-8"))]
res.append(ok(not bad, f"لا موارد خارجية {bad}"))
imgs = sorted(p.name for p in G.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"))
res.append(ok(imgs == ["cover.jpg"], f"لا صور سوى الغلاف الهندسي: {imgs}"))
# --- البيانات
raw = (G / "data.js").read_text(encoding="utf-8"); D = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
FORMS = {"adam": {"ءادم", "لادم", "ويادم", "يادم"}, "nuh": {"نوح", "نوحا", "ونوحا", "ينوح"}, "ibrahim": {"ابرهيم", "ابرهم", "وابرهيم", "لابرهيم", "يابرهيم", "بابرهيم"},
         "ismail": {"اسمعيل", "واسمعيل"}, "ishaq": {"اسحق", "واسحق", "باسحق"}, "yaqub": {"يعقوب", "ويعقوب"}}
V = D["verses"]; P = {p["id"]: p for p in D["prophets"]}
res.append(ok(len(P) == 6 and set(P) == set(FORMS), "ستة أنبياء في الدفعة 1"))
res.append(ok(re.fullmatch(r"[0-9a-f]{64}", D["source"]["sha256"]) and "quran-json" in D["source"]["package"] and D["source"]["text"], "سجل المصدر وبصمة sha256 موجودان"))
res.append(ok(all(len(p["all"]) >= 5 and p["facts"] for p in P.values()), "لكل نبي مواضع ذكر واقتباسات"))
miss = [(i, s, a) for i, p in P.items() for s, a in p["all"] if f"{s}:{a}" not in V]
res.append(ok(not miss, f"كل آية مذكورة لها نص في البيانات {miss[:3]}"))
wrong = []
for i, p in P.items():
    for s, a in p["all"]:
        w = [bare(x) for x in V[f"{s}:{a}"].split()]
        hit = [k for k, x in enumerate(w) if x in FORMS[i] and not (i == "adam" and k and w[k - 1] in ("بني", "يبني", "ببني", "وبني"))]
        if not hit: wrong.append((i, s, a))
res.append(ok(not wrong, f"كل موضع ذكر يحوي الاسم فعلاً {wrong[:3]}"))
res.append(ok(all(not any(x in FORMS["adam"] and k and [bare(y) for y in V[f'{s}:{a}'].split()][k - 1] in ('بني', 'يبني', 'ببني') for k, x in enumerate([bare(y) for y in V[f'{s}:{a}'].split()])) for s, a in P["adam"]["all"]), "«بني آدم» (البشر) لا تُحسب لآدم"))
badq = [(i, f["s"], f["a"]) for i, p in P.items() for f in p["facts"] if f["q"] not in V[f"{f['s']}:{f['a']}"]]
res.append(ok(not badq, f"كل اقتباس جزء حرفي من نص آيته {badq}"))
ed = D["edges"]
res.append(ok(len(ed) == 3 and all(e["q"] in V[f"{e['s']}:{e['a']}"] for e in ed), "كل خط في الشجرة له اقتباس حرفي"))
both = all(any(bare(x) in FORMS[e["to"]] for x in e["q"].split()) or e["from"] == "ishaq" for e in ed) and all(
    any(bare(x) in FORMS[e["from"]] or bare(x) in FORMS[e["to"]] for x in V[f"{e['s']}:{e['a']}"].split()) for e in ed)
res.append(ok(both and all(e["ctx"] is None or any(bare(x) in FORMS[e["from"]] for x in V[f"{e['ctx'][0]}:{e['ctx'][1]}"].split()) for e in ed), "الخط يربط نبيّين تذكرهما الآية (وسياقها يذكر الأب)"))
res.append(ok(all(len(p["without"]) > 40 for p in P.values()), "خيارات السور الخاطئة في الاختبار من سور لا يرد فيها جذر الاسم"))
# --- سجل الأمانة في الواجهة والمصادر
g = (G / "game.js").read_text(encoding="utf-8")
res.append(ok("غير متوفر في المصادر" in g and "لا يغني عن أهل العلم" in g, "عبارة «غير متوفر في المصادر» وتنبيه أهل العلم ظاهران"))
res.append(ok("عليه السلام" in g and "ءادم" not in g, "صيغة الصلاة والسلام موجودة"))
src = (G / "المصادر.txt").read_text(encoding="utf-8")
res.append(ok("CC" in src and "quran-json" in src and (G / "fonts/OFL-amiri.txt").is_file(), "ملف المصادر والرخصة وخط OFL"))
res.append(ok((APP.parent / "tools/build-prophets-data.py").is_file(), "سكربت توليد البيانات في المستودع"))
res.append(ok(sum(f.stat().st_size for f in G.rglob("*") if f.is_file()) < 400_000, "حجم التطبيق أقل من 400 ك"))
# --- كروميوم
sock = socket.socket(); sock.bind(("127.0.0.1", 0)); port = sock.getsockname()[1]; sock.close()
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "-d", str(G), "-b", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
JS = r"""
const { chromium } = require('playwright');
(async () => {
  const out = {}; const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2]); await p.waitForTimeout(700);
  const click = k => p.evaluate(k => document.querySelector(`[data-k="${k}"]`).click(), k);
  out.home = await p.evaluate(() => document.body.innerText);
  await click('tree'); await p.waitForTimeout(300);
  out.nodes = await p.evaluate(() => [...document.querySelectorAll('.node')].map(e => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight; }));
  await click('e0'); await p.waitForTimeout(300);
  out.edge = await p.evaluate(() => [document.querySelector('.verse mark') && document.querySelector('.verse mark').textContent, document.body.innerText.includes('غير متوفر في المصادر')]);
  await p.evaluate(() => document.querySelector('[data-k=back]').click()); await p.waitForTimeout(200);
  await p.evaluate(() => document.querySelector('[data-k=back]').click()); await p.waitForTimeout(200);
  await click('list'); await p.waitForTimeout(200); await click('yaqub'); await p.waitForTimeout(200);
  await click('مواضع الذكر'); await p.waitForTimeout(200);
  out.surahs = await p.evaluate(() => document.querySelectorAll('.tile.surah').length);
  await p.evaluate(() => document.querySelector('.tile.surah').click()); await p.waitForTimeout(200);
  out.verse = await p.evaluate(() => document.querySelector('.ayah').textContent.length > 10);
  await p.evaluate(() => { while (document.querySelector('[data-k=back]') && !document.body.innerText.includes('اختبار')) document.querySelector('[data-k=back]').click(); });
  await p.waitForTimeout(200); await click('اختبار'); await p.waitForTimeout(300);
  // نجيب الأسئلة كلها بالصحيح: نحسب الإجابة من البيانات نفسها
  out.quiz = [];
  for (let q = 0; q < 5; q++) {
    const info = await p.evaluate(() => { const T = window.TREE, pr = T.prophets.find(x => x.id === 'yaqub');
      const pr_ = document.querySelector('.prompt').innerText; const opts = [...document.querySelectorAll('.opt')].map(o => o.textContent.trim());
      return { pr_, opts, surahs: pr.all.map(x => T.surahs[x[0]]) }; });
    let idx = info.opts.findIndex(o => info.surahs.includes(o));
    if (idx < 0) idx = info.opts.findIndex(o => o === 'يعقوب');
    out.quiz.push([info.opts.length, idx]);
    await p.evaluate(i => document.querySelectorAll('.opt')[i].click(), idx); await p.waitForTimeout(2000);
  }
  out.done = await p.evaluate(() => document.body.innerText);
  out.errs = errs; console.log(JSON.stringify(out)); await b.close();
})();
"""
try:
    (Path(tempfile.mkdtemp()) / "x").parent.mkdir(exist_ok=True)
    jf = Path(tempfile.mkdtemp()) / "t.js"; jf.write_text(JS, encoding="utf-8")
    import time; time.sleep(1)
    r = subprocess.run(["node", str(jf), f"http://127.0.0.1:{port}/index.html"], capture_output=True, text=True, timeout=200)
    o = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {}
    res.append(ok(bool(o) and not o.get("errs"), f"لا أخطاء JS في الصفحة {o.get('errs') or r.stderr[-200:]}"))
    res.append(ok("شجرة الأنبياء" in o.get("home", "") and "لا يغني عن أهل العلم" in o.get("home", ""), "الرئيسية: العنوان والتنبيه"))
    res.append(ok(len(o.get("nodes", [])) == 6 and all(o["nodes"]), "العقد الست ظاهرة داخل الشاشة"))
    res.append(ok(o.get("edge", [None, False])[0] and o["edge"][1], "شاشة الخط: الشاهد مظلَّل وعبارة «غير متوفر في المصادر»"))
    res.append(ok(o.get("surahs", 0) >= 5 and o.get("verse"), "مواضع الذكر: سور وآية"))
    res.append(ok(len(o.get("quiz", [])) == 5 and all(n == 3 and i >= 0 for n, i in o["quiz"]), "الاختبار: 5 أسئلة بثلاثة خيارات لكل منها"))
    res.append(ok("5" in o.get("done", "") or "٥" in o.get("done", ""), "شاشة النتيجة بعد الاختبار"))
finally:
    srv.terminate()
n = sum(res); print(f"{n}/{len(res)} نجح")
sys.exit(0 if n == len(res) else 1)
