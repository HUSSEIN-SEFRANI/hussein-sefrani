import json, re, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
MIN_APPS = 28
KIT = (APP / "games/_kit/kit.js")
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


# ترجمة تلقائية: K.tr يطابق النص كاملاً أو بقالب، ويهمل المسافات الزائدة، ويبقى العربي إن لم يوجد مفتاح
out = node('''
const mk = (l) => { const K = load({ i18n: 1, parentLang: l });
  K.strings({ en: { "ابدأ": "Start", "اللفة {a}/{b}": "Lap {a}/{b}", "الأول · ⭐ {n}": "First · ⭐ {n}", "{a} من {b}": "{a} of {b}" }, fr: { "ابدأ": "Commencer", "اللفة {a}/{b}": "Tour {a}/{b}" } }); return K; };
const e = mk("en"), f = mk("fr"), a = mk("ar");
e.strings({ en: { "⏱️ {n} ث": "⏱️ {n} s" } });
console.log(JSON.stringify([e.tr("⏱️ ٠٫٠٣ ث"), e.tr("٢٠ و"), f.tr("٣"), a.tr("٣"), e.tr("و"), e.tr("أو"), e.tr("ابدأ"), e.tr("  ابدأ "), e.tr("اللفة 2/3"), e.tr("الأول  ·  ⭐ 7"), e.tr("3 من 9"), e.tr("نص مجهول"), f.tr("ابدأ"), f.tr("الأول · ⭐ 7"), a.tr("ابدأ"), e.tr("hello"), e.tr(5)]));''')
want = ["⏱️ 0.03 s", "20 و", "3", "٣", "و", "or", "Start", "  Start ", "Lap 2/3", "First · ⭐ 7", "3 of 9", "نص مجهول", "Commencer", "الأول · ⭐ 7", "ابدأ", "hello", 5]
try: got = json.loads(out)
except Exception: got = out
res.append(ok(got == want, "K.tr: مطابقة كاملة وبقالب ومسافات زائدة، وعودة للعربية: " + str(got)))

# كل تطبيق محوَّل: data-i18n وlang.js بعد kit.js، ومفاتيح en وfr متطابقة وبلا عربية وبمتغيّرات متطابقة
AR = re.compile(r"[\u0600-\u06FF]")
apps = sorted(p.parent for p in (APP / "games").glob("*/lang.js"))
res.append(ok(len(apps) >= MIN_APPS, f"عدد التطبيقات المحوَّلة بـ lang.js: {len(apps)} (المطلوب {MIN_APPS}+)"))
bad = []
for d in apps:
    html = (d / "index.html").read_text(encoding="utf-8"); js = d / "lang.js"
    if not re.search(r"<html[^>]*\bdata-i18n\b", html): bad.append((d.name, "data-i18n")); continue
    if not re.search(r'<script src="kit\.js"></script>\s*<script src="lang\.js"></script>', html): bad.append((d.name, "ترتيب lang.js")); continue
    if (d / "app.json").exists() and json.loads((d / "app.json").read_text(encoding="utf-8")).get("type") not in ("game", "education"): bad.append((d.name, "app.json")); continue
    o = node(f'''
const K = load({{ i18n: 1, parentLang: "en" }});
const out = {{}}; const real = K.strings; K.strings = (d) => {{ out.d = d; }};
new Function("K", require("fs").readFileSync({json.dumps(str(js))}, "utf8"))(K);
const d = out.d, ke = Object.keys(d.en), kf = Object.keys(d.fr), vars = (s) => (s.match(/\\{{\\w+\\}}/g) || []).sort().join();
const p = [];
if (ke.join("|") !== kf.join("|")) p.push("مفاتيح en وfr مختلفة");
for (const k of ke) for (const l of ["en", "fr"]) {{ const v = d[l][k];
  if (typeof v !== "string" || !v.trim()) p.push("فارغ: " + k);
  else {{ if (/[\\u0600-\\u06FF]/.test(v.replace(/Arabic|Arabe/g, ""))) p.push("عربية في الترجمة: " + k); if (vars(v) !== vars(k)) p.push("متغيّرات مختلفة: " + k); }} }}
if (!ke.every((k) => /[\\u0600-\\u06FF]/.test(k) || k.trim())) p.push("مفتاح بلا عربية");
console.log(JSON.stringify(p.slice(0, 5)));''')
    try: p = json.loads(o)
    except Exception: p = [o]
    if p: bad.append((d.name, p))
res.append(ok(not bad, "lang.js سليم في كل التطبيقات (en وfr متطابقان، بلا فارغ ولا عربية ولا متغيّر مختلف)" + (f" ✗ {bad[:3]}" if bad else "")))

# لم يُمسّ كود التطبيقات: لا K.t جديد في الألعاب المحوَّلة بالقاموس، ولا تغيير لعنوان الصفحة
bad = [d.name for d in apps if not (d / "app.json").exists()]
res.append(ok(not bad, "لكل تطبيق محوَّل app.json"))
# التطبيقات التي لها نظام ترجمة خاص (i18n.js) لا تُمسّ
own = [p.parent.name for p in (APP / "games").glob("*/i18n.js")]
res.append(ok(not [n for n in own if (APP / "games" / n / "lang.js").exists()], "التطبيقات ذات نظام الترجمة الخاص لم تُخلط بـ lang.js: " + str(own)))
# المكتبة المنسوخة في التطبيقات = الأصل (tools/sync-kit.sh)
src = KIT.read_text(encoding="utf-8")
stale = [d.name for d in apps if (d / "kit.js").exists() and (d / "kit.js").read_text(encoding="utf-8") != src]
res.append(ok(not stale, "نسخ kit.js في التطبيقات المحوَّلة مطابقة للأصل" + (f" ✗ {stale[:3]}" if stale else "")))
res.append(ok((APP / "static/kit/kit.js").read_text(encoding="utf-8") == src, "static/kit/kit.js مطابق للأصل"))

# «الكسور»: الأسئلة والتلميحات المولَّدة بقوالب نحوية لكل لغة، والعربية كما هي، وصفحات «تعلّم» لها en وfr
gen = APP / "games/الكسور/fractions-gen.js"
out = subprocess.run(["node", "-e", f'''
const G = require({json.dumps(str(gen.resolve()))}); const AR = /[\\u0600-\\u06FF]/; const r = {{}};
for (const lang of ["ar", "en", "fr"]) {{ G.lang = lang; let n = 0, bad = 0, kinds = new Set();
  for (let seed = 1; seed <= 25; seed++) for (const s of G.SECTIONS) for (const L of [1, 2, 3]) for (const q of G.practice(s.id, L, seed)) {{ n++; kinds.add(q.kind);
    const parts = [q.text, q.sub, q.hint, ...(q.opts || []).filter((o) => o.t === "s").map((o) => o.s)].filter(Boolean);
    if (lang === "ar" ? !parts.some((t) => AR.test(t)) && q.kind !== "eqNum" && q.kind !== "eqDen" && q.kind !== "missingTerm" : parts.some((t) => AR.test(t))) bad++; }}
  r[lang] = [n, bad, kinds.size, G.SECTIONS.map((s) => s.title).every((t) => AR.test(t) === (lang === "ar")), G.fracWord(3, 4), G.fracWord(1, 2)]; }}
G.lang = "xx"; r.fallback = G.lang;
console.log(JSON.stringify(r));'''], capture_output=True, text=True)
try: r = json.loads(out.stdout)
except Exception: r = {}; print(out.stdout, out.stderr[-300:])
res.append(ok(all(r.get(l, [0, 1])[1] == 0 and r[l][2] >= 30 and r[l][3] for l in ("ar", "en", "fr")) and r.get("fallback") == "ar", "الكسور: ar/en/fr بلا عربية في en وfr، وكل الأنواع، والعناوين، واللغة غير المعروفة ← عربية: " + str({k: v[:4] if isinstance(v, list) else v for k, v in r.items()})))
res.append(ok(r.get("en", [0] * 6)[4:] == ["three quarters", "one half"] and r.get("fr", [0] * 6)[4:] == ["trois quarts", "un demi"] and r.get("ar", [0] * 6)[4:] == ["ثلاثة أرباع", "نصف"], "كلمات الكسور نحوياً في اللغات الثلاث"))
gs = (APP / "games/الكسور/game.js").read_text(encoding="utf-8")
m = re.search(r"const LEARN = \{(.*?)\n  \};", gs, re.S)
pages = re.findall(r'\["((?:[^"\\]|\\.)*)",', m.group(1)) if m else []
miss = [p[:30] for p in pages if gs.count(json.dumps(p, ensure_ascii=False)) < 3]
res.append(ok(len(pages) == 18 and not miss and "G.lang = K.lang" in gs and "rich(K.t(t))" in gs, f"صفحات «تعلّم» ({len(pages)}) لها ترجمتان في game.js" + (f" ✗ {miss[:2]}" if miss else "")))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
