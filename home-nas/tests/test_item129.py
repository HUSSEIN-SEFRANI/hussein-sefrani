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
others = [p.parent.name for p in (APP / "games").glob("*/index.html") if "data-i18n" in p.read_text(encoding="utf-8")]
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
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
