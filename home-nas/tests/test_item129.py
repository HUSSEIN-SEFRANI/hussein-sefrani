import json, re, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]); REPO = APP.parent
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
KIT = (APP / "games/_kit/kit.js")
CONVERTED = ["الإنجليزية", "الكسور", "لعبة الذاكرة", "رقصة التجميد"]
HARNESS = r'''
const fs = require("fs");
function load(opts) {
  const els = {};
  const doc = { getElementById: () => ({ appendChild() {}, querySelector: () => null, addEventListener() {}, innerHTML: "", querySelectorAll: () => [], contains: () => false }),
    documentElement: { hasAttribute: (a) => !!opts.i18n && a === "data-i18n", set lang(v) { this._l = v; }, set dir(v) { this._d = v; }, get dir() { return this._d; } },
    addEventListener() {}, createElement: () => ({ style: {}, remove() {} }) };
  const store = opts.ls || {};
  const win = { addEventListener() {}, parent: null };
  win.parent = opts.parentLang ? { FORCE_LANG: opts.parentLang } : win;
  const ctx = { window: win, document: doc, location: { pathname: "/x", search: opts.search || "" }, URLSearchParams,
    localStorage: { getItem: (k) => (k in store ? store[k] : null), setItem() {}, length: 0, key: () => null },
    navigator: {}, performance: { now: () => 0 }, requestAnimationFrame() {}, setTimeout, clearTimeout, setInterval, clearInterval, console };
  win.document = doc; Object.assign(win, ctx);
  new Function(...Object.keys(ctx), fs.readFileSync(process.argv[2], "utf8"))(...Object.values(ctx));
  return win.K;
}
module.exports = load;
'''
def node(js):
    d = tempfile.mkdtemp(); h = Path(d) / "h.js"; h.write_text(HARNESS)
    t = Path(d) / "t.js"; t.write_text(f'const load = require("{h}");\n' + js)
    r = subprocess.run(["node", str(t), str(KIT)], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "ERR " + r.stderr[-400:]

# اللغة: افتراضي عربي بلا data-i18n، ثم المعامل، ثم الصفحة الأم، ثم لغة اللوحة
out = node('''
const L = (o) => load(o).lang;
console.log(JSON.stringify([L({}), L({ i18n: 1 }), L({ i18n: 1, parentLang: "fr" }), L({ i18n: 1, parentLang: "en", search: "?lang=fr" }),
  L({ i18n: 1, ls: { lang: "en" } }), L({ i18n: 1, parentLang: "tr" }), L({ i18n: 1, parentLang: "nl", ls: { lang: "fr" } }), L({ parentLang: "fr" })]));''')
res.append(ok(out == '["ar","ar","fr","fr","en","ar","fr","ar"]', "اللغة تُختار صحيحاً (بلا data-i18n عربية؛ معامل ثم الأم ثم اللوحة؛ لغة غير مدعومة ← عربية): " + out))

# مفاتيح المكتبة في اللغات الثلاث، والرجوع للعربية
KEYS = ["→ رجوع", "حاول مرة أخرى 💪", "مرة أخرى", "القائمة", "ممتاز! أنت بطل 🏆", "أحسنت! 👏", "جيد! لنحاول مرة أخرى 💪",
        "أجبت {score} من {total} من أول محاولة", "+{n} ⭐ في رصيدك", "GOOD",
        "<b>الأسهم</b> للتنقل · <b>Enter</b> أو <b>✕</b> للاختيار · <b>Backspace</b> أو <b>○</b> للرجوع · <b>PS</b> للخروج من اللعبة"]
out = node(f'''
const KEYS = {json.dumps(KEYS, ensure_ascii=False)};
const r = {{}};
for (const l of ["en", "fr", "ar"]) {{
  const K = load({{ i18n: 1, parentLang: l }});
  r[l] = KEYS.map((k) => K.t(k)).filter((v, i) => l === "ar" || (Array.isArray(v) ? v.length === 6 : v !== KEYS[i] && !/[ء-ي]/.test(v)) ).length;
}}
const K = load({{ i18n: 1, parentLang: "en" }});
r.fallback = K.t("نص لا ترجمة له") + "|" + K.t("{{n}} لعبة", {{ n: 3 }}) + "|" + K.t("ارقص {{x}}", {{}});
K.strings({{ en: {{ "نص": "text {{n}}" }} }}); r.add = K.t("نص", {{ n: 2 }});
r.arGood = load({{ i18n: 1 }}).t("GOOD");
r.dir = [load({{ i18n: 1, parentLang: "fr" }}).dir, load({{ i18n: 1 }}).dir, load({{ i18n: 1, parentLang: "fr" }}).arrow(), load({{ i18n: 1 }}).arrow()];
console.log(JSON.stringify(r));''')
try: r = json.loads(out)
except Exception: r = {}; print(out)
res.append(ok(r.get("en") == len(KEYS) and r.get("fr") == len(KEYS), "كل مفاتيح المكتبة مترجمة إلى الإنجليزية والفرنسية (بلا عربية متبقية)"))
res.append(ok(r.get("fallback") == "نص لا ترجمة له|3 لعبة|ارقص {x}", "مفتاح ناقص يرجع إلى العربية كما هو، والمتغيّر غير الممرَّر يبقى: " + str(r.get("fallback"))))
res.append(ok(r.get("add") == "text 2" and r.get("arGood") == "GOOD", "K.strings تضيف ترجمة وتبدّل المتغيّرات؛ العربية تبقى كما هي"))
res.append(ok(r.get("dir") == ["ltr", "rtl", "→", "←"], "الاتجاه والسهم يتبعان اللغة: " + str(r.get("dir"))))

# التطبيقات المحوّلة تعمل بالثلاث: مفاتيح K.t الحرفية كلها لها ترجمة، وdata-i18n في html
for g in CONVERTED:
    d = APP / "games" / g
    src = (d / "game.js").read_text(encoding="utf-8"); html = (d / "index.html").read_text(encoding="utf-8")
    m = re.search(r"K\.strings\((\{.*?\n  \})\);", src, re.S)
    lits = set(re.findall(r'K\.t\("((?:[^"\\]|\\.)+)"', src)) | set(re.findall(r"K\.t\(`([^`]+)`", src))
    lits = {json.loads('"' + x + '"') if "\\" in x else x for x in lits}
    out = node(f'''
const K = load({{ i18n: 1, parentLang: "en" }});
const body = {json.dumps(m.group(1) if m else "{}", ensure_ascii=False)};
const d = eval("(" + body + ")");
const lits = {json.dumps(sorted(lits), ensure_ascii=False)};
const miss = {{ en: lits.filter((k) => !(d.en && k in d.en) && !(k in {{}})), fr: lits.filter((k) => !(d.fr && k in d.fr)) }};
// المكتبة نفسها تغطّي بعض المفاتيح
const kit = load({{ i18n: 1, parentLang: "fr" }});
const lib = (k) => kit.t(k) !== k;
miss.fr = miss.fr.filter((k) => !lib(k)); const kitEn = load({{ i18n: 1, parentLang: "en" }}); miss.en = miss.en.filter((k) => kitEn.t(k) === k);
const same = Object.keys(d.en || {{}}).filter((k) => !(k in (d.fr || {{}})));
console.log(JSON.stringify({{ miss, same, n: lits.length }}));''')
    try: r = json.loads(out)
    except Exception: r = {"miss": {"en": [out], "fr": []}, "same": [], "n": 0}
    good = 'data-i18n' in html and m and not r["miss"]["en"] and not r["miss"]["fr"] and not r["same"] and r["n"] > 3
    res.append(ok(bool(good), f"«{g}»: data-i18n ومفاتيح الإنجليزية والفرنسية كاملة ({r['n']} نصاً)" + ("" if good else f" ✗ {r}")))
    res.append(ok(subprocess.run(["node", "--check", str(d / "game.js")], capture_output=True).returncode == 0, f"«{g}»: game.js سليم نحوياً"))


# النصوص التي تُمرَّر إلى K.t بمتغيّر (عناوين التمارين والمستويات والحركات) مترجمة أيضاً
def dict_keys(src):
    body = re.search(r"K\.strings\((\{.*?\n  \})\);", src, re.S).group(1)
    return json.loads(node("const K = load({ i18n: 1, parentLang: 'en' }); const d = eval('(' + " + json.dumps(body, ensure_ascii=False) + " + ')'); console.log(JSON.stringify({ en: Object.keys(d.en), fr: Object.keys(d.fr) }));"))
DYN = {"الإنجليزية": [r'title: "([^"]+)", en: "'],
       "لعبة الذاكرة": [r'name: "([^"]+)"'],
       "رقصة التجميد": [r'\["([^"]+)", "[^"A-Za-z]{1,4}"\]', r'\["([^"]+)", \[\[']}
for g, rxs in DYN.items():
    src = (APP / "games" / g / "game.js").read_text(encoding="utf-8"); d = dict_keys(src)
    items = {k for rx in rxs for k in re.findall(rx, src)}
    miss = [k for k in items if k not in d["en"] or k not in d["fr"]]
    res.append(ok(len(items) >= 4 and not miss, f"«{g}»: النصوص الديناميكية ({len(items)}) كلها مترجمة" + (f" ✗ {miss[:5]}" if miss else "")))

# ما لم يُحوَّل لا يتغيّر: لا data-i18n في أي لعبة غير المحوّلة
# (البند 136 حوّل تطبيقات أخرى بقاموس lang.js، وهي مفحوصة في test_item136)
others = [p.parent.name for p in (APP / "games").glob("*/index.html") if "data-i18n" in p.read_text(encoding="utf-8") and not (p.parent / "lang.js").exists()]
res.append(ok(sorted(others) == sorted(CONVERTED), "غير المحوّلة بلا data-i18n (تبقى عربية كما هي): " + str(others)))

# النسخ متطابقة
kit = KIT.read_bytes(); css = (APP / "games/_kit/kit.css").read_bytes()
res.append(ok((APP / "static/kit/kit.js").read_bytes() == kit and (APP / "static/kit/kit.css").read_bytes() == css, "static/kit مطابقة لـ games/_kit"))
bad = [p.parent.name for p in (APP / "games").glob("*/kit.js") if p.parent.name != "_kit" and p.read_bytes() != kit]
res.append(ok(not bad, "نسخة kit.js في كل مجلد لعبة مطابقة" + (": " + str(bad) if bad else "")))
# العتاد: مفاتيح النجوم لم تتغير
src = kit.decode("utf-8")
res.append(ok('lesson: String(key || reason)' in src and 'r.key || r.title || "الدرس"' in src and 'K.t(r.key' not in src and 'K.t(key' not in src, "lessonDone/resultScreen: مفتاح القسم لا يمرّ بالترجمة"))
res.append(ok('game: document.title || "تطبيق"' in src, "اسم اللعبة في سجل النجوم لا يُترجم"))

# ---- الألعاب والتعليم في مجلد واحد على التلفاز (المجلدان يبقيان على القرص)
sys.path.insert(0, str(APP))
import shutil
from homenas import create_app, tv
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
tmp = Path(tempfile.mkdtemp()); cfg = {"secret_key": "t", "data_dir": str(tmp / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('kid',?,0,'x','kid')", (generate_password_hash("x"),))
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (1,'ألعاب','games',?, 'games','#000,#111',0,'x')", (tv.GAMES_PATH,))
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (1,'التعليم','learn',?, 'letters','#000,#111',1,'x')", (tv.EDU_PATH,))
db.commit()
edu = tv.share_dir(db, P, "learn"); gm = tv.share_dir(db, P, "games")
for n in ("الإنجليزية", "الكسور"): shutil.copytree(APP / "games" / n, edu / n, dirs_exist_ok=True)
shutil.copytree(APP / "games/لعبة الذاكرة", gm / "لعبة الذاكرة", dirs_exist_ok=True)
db.execute("INSERT INTO stars_lessons(user_id,app,lesson,ts) VALUES (1,'الإنجليزية','قسم:a','x'),(1,'الإنجليزية','قسم:b','x')"); db.commit()
c = app.test_client(); c.post("/api/tv/login", json={"id": 1})
home = c.get("/api/tv/home").get_json()
kinds = [t["kind"] for t in home["tiles"]]
gt = next((t for t in home["tiles"] if t["kind"] == "games"), {})
res.append(ok("learn" not in kinds and gt.get("learn_tile") == 2 and gt.get("title") == "الألعاب والتعليم", "الرئيسية: مربع واحد «الألعاب والتعليم» ومربع التعليم مخفي (معرّفه في learn_tile)"))
res.append(ok(c.get("/api/tv/tile/2/list?sub=").status_code == 200 and c.get("/api/tv/tile/1/list?sub=").status_code == 200, "المجلدان ما زالا قائمين ولكل منهما قائمته"))
pi = c.get("/api/tv/play-info").get_json()
res.append(ok(pi["done"].get("الإنجليزية") == 2 and pi["sections"].get("الإنجليزية") == 17 and pi["sections"].get("الكسور") == 9, "play-info: تقدّم الشخص وعدد الأقسام من app.json: " + str(pi)))
db.execute("DELETE FROM tv_tiles WHERE kind='games'"); db.commit()
kinds = [t["kind"] for t in c.get("/api/tv/home").get_json()["tiles"]]
res.append(ok("learn" in kinds, "من ليس له مربع ألعاب يبقى له مربع التعليم كما هو"))
res.append(ok(json.loads((APP / "games/الإنجليزية/app.json").read_text(encoding="utf-8")).get("type") == "education", "app.json يبقى بنوعه (النجوم تتبع النوع لا الشاشة)"))
js = (APP / "static/js/tv.js").read_text(encoding="utf-8"); css = (APP / "static/css/tv.css").read_text(encoding="utf-8")
res.append(ok('t.kind === "games" && t.learn_tile) playScreen(t)' in js and "gameScreen(x.tile," in js, "التلفاز يفتح الشاشة المدمجة ويشغّل كل تطبيق من مربع مجلده الأصلي"))
res.append(ok("backdrop-filter: blur(22px)" in css and ".pglass" in css and ".pbar" in css, "تصميم زجاجي مع شريط تقدّم"))

# رمز لكل تطبيق في الشاشة المدمجة
from homenas.appicons import APP_ICONS
names = [p.parent.name for p in (APP / "games").glob("*/app.json")]
miss = [n for n in names if n not in APP_ICONS]
res.append(ok(not miss, f"لكل تطبيق مرفق رمز ({len(names)} تطبيقاً)" + (f" ✗ {miss}" if miss else "")))
res.append(ok(all(0 < len(v) <= 8 for v in APP_ICONS.values()), "كل الرموز قصيرة"))
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (1,'ألعاب','games',?, 'games','#000,#111',0,'x')", (tv.GAMES_PATH,)); db.commit()
tid = db.execute("SELECT id FROM tv_tiles WHERE kind='games'").fetchone()[0]
items = c.get(f"/api/tv/tile/{tid}/list?sub=").get_json()["items"]
ic = {i["name"]: i.get("icon") for i in items}
res.append(ok(ic.get("لعبة الذاكرة") == "🃏", "قائمة المجلد تعطي رمز كل تطبيق: " + str(ic)))
(gm / "لعبة جديدة").mkdir(); (gm / "لعبة جديدة/index.html").write_text("x"); (gm / "لعبة جديدة/app.json").write_text(json.dumps({"type": "game", "icon": "🦄"}))
ic = {i["name"]: i.get("icon") for i in c.get(f"/api/tv/tile/{tid}/list?sub=").get_json()["items"]}
res.append(ok(ic.get("لعبة جديدة") == "🦄", "icon في app.json لتطبيق جديد يتقدّم على القائمة"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
