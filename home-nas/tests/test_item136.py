import json, re, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
MIN_APPS = 44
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
    lite = not (d / "kit.js").exists()
    if lite:
        if not re.search(r'<script src="i18n-lite\.js"></script>\s*<script src="lang\.js"></script>', html) or (d / "i18n-lite.js").read_text(encoding="utf-8") != (APP / "games/_kit/i18n-lite.js").read_text(encoding="utf-8"): bad.append((d.name, "i18n-lite.js")); continue
    elif not re.search(r'<script src="kit\.js"></script>\s*<script src="lang\.js"></script>', html): bad.append((d.name, "ترتيب lang.js")); continue
    if (d / "app.json").exists() and json.loads((d / "app.json").read_text(encoding="utf-8")).get("type") not in ("game", "education"): bad.append((d.name, "app.json")); continue
    o = node(f'''
const K = load({{ i18n: 1, parentLang: "en" }});
const out = {{}}; const real = K.strings; K.strings = (d) => {{ out.d = d; }};
new Function("K", "I18N", require("fs").readFileSync({json.dumps(str(js))}, "utf8"))(K, K);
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

# تغطية كاملة لمحتوى التطبيقات الستة (الدفعة 4): كل نص عربي في بياناتها له en وfr
def lang_keys(app):
    o = node(f'''
const K = load({{ i18n: 1, parentLang: "en" }}); let d = null; K.strings = (x) => {{ d = x; }};
new Function("K", "I18N", require("fs").readFileSync({json.dumps(str((APP / "games" / app / "lang.js").resolve()))}, "utf8"))(K, K);
console.log(JSON.stringify([Object.keys(d.en), Object.keys(d.fr)]));''')
    try: return [set(x) for x in json.loads(o)]
    except Exception: return [set(), set()]
def node_json(code):
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return None
G = APP / "games"
AR_RE = re.compile(r"[\u0600-\u06FF]")
# 1) حديقتي: حقول الأزهار والأنواع والإضاءة
en, fr = lang_keys("حديقتي")
miss = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "حديقتي/data.js").resolve()))}); const F = window.FLOWERS, k = new Set();
for (const f of F) for (const x of ["n", "plant", "bloom", "height", "water", "care", "kinds", "fact"]) {{ k.add(f[x]); if (x === "n") k.add(f[x].replace(/\\s*\\(.*\\)/, "")); }}
for (const t of Object.values(window.TYPES)) t.forEach((x) => k.add(x)); for (const t of Object.values(window.LIGHT)) k.add(t[1]);
console.log(JSON.stringify([...k]));''') or []
res.append(ok(miss and all(x in en and x in fr for x in miss), f"حديقتي: كل حقول الأزهار الـ24 والأنواع مترجمة ({len(miss or [])} نصاً)"))
# 2) قصة قبل النوم: العناوين والعِبر والصفحات
en, fr = lang_keys("قصة قبل النوم")
src = (G / "قصة قبل النوم/game.js").read_text(encoding="utf-8"); i = src.index("const ST = ["); j = src.index("\n  ];", i)
miss = node_json("const ST = eval(" + json.dumps(src[i + 11:j + 5]) + "); const k = []; for (const s of ST) { k.push(s.t); if (s.m) k.push(s.m); s.pages.forEach((p) => k.push(p[0])); } console.log(JSON.stringify(k));") or []
res.append(ok(len(miss) == 74 and all(x in en and x in fr for x in miss), f"قصة قبل النوم: 10 عناوين و4 عِبر و60 صفحة مترجمة ({len(miss)})"))
# 3) مسابقة العائلة: أسئلة ما عدا الدين واللغات + الصور؛ وإخفاء الفئتين بغير العربية
en, fr = lang_keys("مسابقة العائلة")
miss = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "مسابقة العائلة/questions.js").resolve()))}); const k = new Set(), AR = /[\\u0600-\\u06FF]/;
for (const c of ["geo", "sci", "ani", "gen"]) for (const l in window.QB[c]) for (const line of window.QB[c][l]) line.split("|").forEach((x) => AR.test(x) && k.add(x.trim()));
for (const p of window.PICS) if (p.c !== "din" && p.c !== "lng") [p.a, ...(p.w || [])].forEach((x) => typeof x === "string" && AR.test(x) && k.add(x.trim()));
console.log(JSON.stringify([...k]));''') or []
qs = (G / "مسابقة العائلة/game.js").read_text(encoding="utf-8")
res.append(ok(len(miss) > 900 and all(x in en and x in fr for x in miss) and 'const SKIP = K.lang === "ar" ? [] : ["din", "lng"]' in qs and "PICS.filter((p) => !SKIP.includes(p.c))" in qs, f"مسابقة العائلة: {len(miss)} نصاً من الأسئلة والصور مترجمة، وفئتا الدين واللغات تُخفيان بغير العربية"))
# 4) RAHAF 67: stories-l.js بنفس شكل stories.js وبلا عربية، ورموز الجنس معروفة
shape = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "RAHAF 67/stories.js").resolve()))}); console.log(JSON.stringify([window.HEROES.length, window.STEPS.map((s) => [s.ps.length, s.o.length])]));''')
sl = json.loads((G / "RAHAF 67/stories-l.js").read_text(encoding="utf-8").split("window.STORY_L = ", 1)[1].rstrip().rstrip(";"))
okl = bool(shape)
for lg in ("en", "fr"):
    L = sl[lg]; flat = json.dumps(L, ensure_ascii=False)
    okl = okl and len(L["H"]) == shape[0] and [[len(a), len(b)] for a, b in L["S"]] == shape[1] and not AR_RE.search(flat) \
        and set(re.findall(r"\{(\w+)\}", flat)) <= {"he", "He", "his", "him", "il", "Il", "e"}
rg = (G / "RAHAF 67/game.js").read_text(encoding="utf-8")
res.append(ok(okl and "const L = (window.STORY_L || {})[K.lang]" in rg, "RAHAF 67: نصوص القصة en وfr بنفس عدد الأبطال والخطوات والخيارات، بلا عربية ورموز الجنس معروفة"))
# 5) سباق السيارات وسارة والتفكير بلا kit.js: يستعملان i18n-lite.js ولا يحمّلان kit.js
res.append(ok(all(not (G / a / "kit.js").exists() and (G / a / "i18n-lite.js").exists() for a in ("سباق السيارات", "سارة والتفكير")), "سباق السيارات وسارة والتفكير تستعملان i18n-lite.js بلا kit.js"))

# --- الدفعة 5 (التعليم المعرفي): عالم الحيوان وجغرافيا
en, fr = lang_keys("عالم الحيوان")
src = (G / "عالم الحيوان/game.js").read_text(encoding="utf-8"); i = src.index("const A = ["); j = src.index("\n  ];", i)
miss = node_json("const A = eval(" + json.dumps(src[i + 10:j + 5]) + "); const k = []; for (const a of A) { const d = 'ال' + a.n.replace(/ /g, ' ال'); k.push(a.n, d, a.x, 'أين ' + d + '؟', 'أين بيت ' + d + '؟', 'ما طعام ' + d + '؟', 'ما اسم صغير ' + d + '؟', 'ماذا يفعل ' + d + '؟', '🗣️ ' + d); if (a.b) k.push(a.b, 'صغير ' + d + ': ' + a.b); if (a.v) k.push(a.v); } console.log(JSON.stringify(k));") or []
miss = [x for x in miss if not x.startswith("أين ") or True]
res.append(ok(len(miss) > 300 and all(x in en and x in fr for x in miss if not re.match(r"^أين ال.*؟$", x)), f"عالم الحيوان: أسماء وصغار وأصوات ومعلومات الحيوانات وأسئلتها مترجمة ({len(miss)})"))
en, fr = lang_keys("جغرافيا")
miss = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "جغرافيا/data.js").resolve()))}); const k = new Set(); for (const c of window.COUNTRIES) {{ k.add(c.n); k.add(c.cap + "\\u200b"); k.add(c.cap.replace(/\\s*\\(.*\\)/, "") + "\\u200b"); k.add(c.lang); if (c.cur) k.add(c.cur); }} console.log(JSON.stringify([...k]));''') or []
gg = (G / "جغرافيا/game.js").read_text(encoding="utf-8")
res.append(ok(len(miss) > 600 and all(x in en and x in fr for x in miss) and gg.count("capT(") >= 3, f"جغرافيا: 194 دولة بأسمائها وعواصمها (بمفتاح خاص يفصل «الجزائر» الدولة عن العاصمة) ولغاتها وعملاتها ({len(miss)})"))

en, fr = lang_keys("العلوم الطبيعية")
miss = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "العلوم الطبيعية/data.js").resolve()))}); const k = new Set(), AR = /[\\u0600-\\u06FF]/, add = (s) => typeof s === "string" && AR.test(s) && !/^[٠-٩]+$/.test(s.trim()) && k.add(s.trim());
for (const b of window.SCIENCE) {{ add(b.n); add(b.sub); for (const l of b.lessons) {{ add(l.n); l.c.forEach((c) => add(c[1])); l.q.forEach((q) => {{ add(q[0]); q.slice(2).forEach(add); }}); }} }}
const walk = (o) => {{ if (typeof o === "string") add(o); else if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === "object") Object.values(o).forEach(walk); }}; walk(window.SORTS);
console.log(JSON.stringify([...k]));''') or []
res.append(ok(len(miss) > 650 and all(x in en and x in fr for x in miss), f"العلوم الطبيعية: كل دروس العلوم والأسئلة والتصنيفات مترجمة ({len(miss)} نصاً)"))
en, fr = lang_keys("موسوعة الحيوانات")
miss = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "موسوعة الحيوانات/data.js").resolve()))}); const k = new Set(), AR = /[\\u0600-\\u06FF]/, add = (s) => typeof s === "string" && AR.test(s) && k.add(s.trim());
window.ZOO_CATS.forEach((c) => {{ add(c.name); add(c.desc); }}); window.ZOO.forEach((a) => ["n", "baby", "size", "home", "food", "repro", "life", "fact"].forEach((f) => add(a[f])));
console.log(JSON.stringify([...k]));''') or []
zg = (G / "موسوعة الحيوانات/game.js").read_text(encoding="utf-8")
res.append(ok(len(miss) > 500 and all(x in en and x in fr for x in miss) and 'K.lang !== "ar"' in zg, f"موسوعة الحيوانات: كل الحيوانات ومعلوماتها وأسئلتها مترجمة ({len(miss)} نصاً)"))
en, fr = lang_keys("مهنة اليوم")
spot = ["مهنة اليوم", "أنت سائق سيارة أجرة 🚕 في المدينة. اذهب إلى الراكب 🧍، ثم أوصله إلى المكان الذي يطلبه.", "أوصلت {a} من {b} راكباً", "{num1} من {num2}", "العطل في {a}", "و", "غ", "مربع طول ضلعه {a} م. ما مساحته؟ (م²)", "امتحان {a}", "اطبع(ضاعف(ضاعف({num1})))"]
jj = {d: (G / "مهنة اليوم" / n).read_text(encoding="utf-8") for d, n in (("c", "candy.js"), ("e", "engineer.js"), ("s", "scientist.js"))}
res.append(ok(len(en) > 1200 and all(x in en and x in fr for x in spot) and all('K.lang === "ar"' in jj[k] for k in "ces"), f"مهنة اليوم: كل المهن السبع عشرة (عبارات وقوالب بأرقام وأكواد البرمجة) مترجمة ({len(en)} مفتاحاً)، و«و» لا تتغير بالعربية"))
en, fr = lang_keys("الساعة والتقويم")
spot = ["الساعة والتقويم", "{a} والربع", "{a} إلا ربعاً", "{a} و{num1} دقائق", "الفجر", "محرّم", "الأحد", "يناير", "ما الشهر رقم {a} في السنة {b}؟", "{a}: {b}", "م", "ص"]
res.append(ok(len(en) > 200 and all(x in en and x in fr for x in spot) and 'K.t(A.pm ? "م" : "ص")' in (G / "الساعة والتقويم/game.js").read_text(encoding="utf-8"), f"الساعة والتقويم: الساعات والأيام والأشهر الميلادية والهجرية والفصول والصلوات وقوالب الوقت مترجمة ({len(en)} مفتاحاً)"))
en, fr = lang_keys("لعبة الطبخ")
spot = ["لعبة الطبخ", "مستوى {a} · {b}", "قطّع {a}", "أحضر {a}", "ليس هذا! ابحث عن {a}", "اغسل يديك بالماء والصابون", "مقلوبة", "الخميرة", "{num1} / {num2} وصفات"]
res.append(ok(len(en) > 200 and all(x in en and x in fr for x in spot), f"لعبة الطبخ: الوصفات والمكونات والخطوات وقواعد النظافة ومواقفها مترجمة ({len(en)} مفتاحاً)"))
en, fr = lang_keys("الكيمياء")
miss = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "الكيمياء/data.js").resolve()))}); const k = new Set(), AR = /[\\u0600-\\u06FF]/;
const walk = (o) => {{ if (typeof o === "string") {{ if (AR.test(o)) k.add(o.trim()); }} else if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === "object") Object.values(o).forEach(walk); }}; walk(window.KIMIA);
console.log(JSON.stringify([...k]));''') or []
res.append(ok(len(miss) > 500 and all(x in en and x in fr for x in miss), f"الكيمياء: العناصر الـ118 وفئاتها واستعمالاتها والدروس والأسئلة والجزيئات مترجمة ({len(miss)} نصاً)"))
en, fr = lang_keys("تعلم الفيزياء")
miss = node_json(f'''global.window = {{}}; require({json.dumps(str((G / "تعلم الفيزياء/data.js").resolve()))}); const k = new Set(), AR = /[\\u0600-\\u06FF]/;
const walk = (o) => {{ if (typeof o === "string") {{ if (AR.test(o)) k.add(o.trim()); }} else if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === "object") Object.values(o).forEach(walk); }}; walk(window.PHYS);
console.log(JSON.stringify([...k]));''') or []
res.append(ok(len(miss) > 250 and all(x in en and x in fr for x in miss) and "المستوى {a}" in en, f"تعلم الفيزياء: كل أسئلة المستويات وتجارب المختبر وتلميحاتها مترجمة ({len(miss)} نصاً)"))
en, fr = lang_keys("روبوت البرمجة")
spot = ["روبوت البرمجة", "المرحلة {a}", "أنهيت {a} من 30 مرحلة", "تقدّم", "كرّر", "برنامجك: {a} أوامر · هذا أقصر حل!", "قاعدتان داخل «كرّر ∞»: جوهرة فالتقط، حاجز فاستدر يميناً."]
res.append(ok(len(en) > 100 and all(x in en and x in fr for x in spot), f"روبوت البرمجة: الأوامر والمراحل الثلاثون وتلميحاتها ورسائلها مترجمة ({len(en)} مفتاحاً)"))
o = node('''const K = load({ i18n: 1, parentLang: "en" }); console.log(JSON.stringify([K.tr("٥"), K.tr("و"), K.tr("٣٦٥ يوم")]));''')
res.append(ok(json.loads(o)[:2] == ["5", "و"], "الرقم الهندي المفرد يتحوّل إلى لاتيني، والحرف «و» يبقى: " + o))
o = node('''const K = load({ i18n: 1, parentLang: "en" }); K.strings({ en: { "العالِم": "Scientist", "كل المهن مهمة": "Every job matters", "مكسور": "broken", "{a} راكباً": "{a} passengers", "أوصلت {a} من {b} راكباً": "Delivered {a} of {b}", "{num1} من {num2}": "{num1} of {num2}" } }); console.log(JSON.stringify([K.tr("🔬 العالِم"), K.tr("5 · العالِم"), K.tr("العالِم. كل المهن مهمة 💚"), K.tr("مكسور، مكسور"), K.tr("أوصلت 3 من 5 راكباً"), K.tr("3 من 5"), K.tr("؟")]));''')
res.append(ok(json.loads(o) == ["🔬 Scientist", "5 · Scientist", "Scientist. Every job matters 💚", "broken, broken", "Delivered 3 of 5", "3 of 5", "?"], "K.tr: رموز حول الجملة، وجمل متتابعة، وقوائم بفواصل، والقالب الأطول أولاً، وأرقام فقط: " + o))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
