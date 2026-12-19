"""البند 115: لغة اللوحة الافتراضية من لغة التنصيب، وتتمة الترجمة (إنجليزي/فرنسي) على مراحل، واختبار لا يسمح بعودة النقص.
المرحلة 1 (أقسام الأصدقاء): نظرة عامة، الشبكة، المستخدمون، الملفات والمشاركة، النسخ الاحتياطي، الأمان، الدعم.
المرحلة 2: التلفاز والشاشة والصوت (tvadmin.js وشاشات التلفاز tv.js وtv.py).
المرحلة 3: الجهاز والتخزين والكاميرات والتطبيقات والعائلة والملفات (i18n-more3.js)."""
import ast, json, os, re, sys, tempfile
from pathlib import Path

APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
os.environ["HSEF_INSTALL_JSON"] = str(Path(tempfile.mkdtemp()) / "none.json")
from homenas import create_app, device_lang

ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp())
RUN = re.compile(r'[؀-ۿ](?:[؀-ۿً-ٟ«»،؛؟\s\-]*[؀-ۿً-ٟ»])?')
LETTER = re.compile(r'[ء-ي]')


def keys_of(path):
    src = path.read_text(encoding="utf-8")
    return {re.sub(r"\s+", " ", json.loads('"' + m.group(1) + '"')): m.group(0)
            for m in re.finditer(r'^"((?:[^"\\]|\\.)*)":\s*\[[^\n]*\]', src, re.M)}


DICT = keys_of(APP / "static/js/i18n-dict.js")
MORE = keys_of(APP / "static/js/i18n-more.js")
MORE3 = keys_of(APP / "static/js/i18n-more3.js")
MORE4 = keys_of(APP / "static/js/i18n-more4.js")   # البند 133
KNOWN = set(DICT) | set(MORE) | set(MORE3) | set(MORE4)

# ── ١) لغة الجهاز من التنصيب ────────────────────────────────────────────
res.append(ok(device_lang() == "ar", "بلا install.json ← العربية"))
for lang in ("fr", "en", "tr", "nl"):
    f = T / f"i{lang}.json"; f.write_text(json.dumps({"lang": lang, "version": "x"}))
    os.environ["HSEF_INSTALL_JSON"] = str(f)
    res.append(ok(device_lang() == lang, f"install.json lang={lang}"))
f = T / "bad.json"; f.write_text(json.dumps({"lang": "xx"})); os.environ["HSEF_INSTALL_JSON"] = str(f)
res.append(ok(device_lang() == "ar", "لغة غير مسموحة ← العربية"))
f.write_text("not json")
res.append(ok(device_lang() == "ar", "ملف تالف ← العربية"))

f = T / "fr.json"; f.write_text(json.dumps({"lang": "fr"})); os.environ["HSEF_INSTALL_JSON"] = str(f)
app = create_app({"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}, start_indexer=False)
html = app.test_client().get("/setup").get_data(as_text=True)
res.append(ok('window.DEFAULT_LANG = "fr"' in html, "صفحة الإعداد الأول تحمل لغة الجهاز"))
res.append(ok("js/i18n-more.js" in html and html.index("i18n-more.js") > html.index("i18n-dict.js") and html.index("i18n-more.js") < html.index("js/i18n.js"),
              "i18n-more.js يُحمَّل بعد القاموس وقبل i18n.js"))
for t in ("desktop", "share", "auth_base"):
    s = (APP / f"templates/{t}.html").read_text(encoding="utf-8")
    res.append(ok("DEFAULT_LANG" in s and "i18n-more.js" in s, f"قالب {t}: لغة الجهاز والتتمة"))
    res.append(ok("i18n-more3.js" in s and s.index("i18n-more.js") < s.index("i18n-more3.js") < s.index("js/i18n.js"), f"قالب {t}: i18n-more3.js بعد i18n-more.js وقبل i18n.js"))

js = (APP / "static/js/i18n.js").read_text(encoding="utf-8")
i_ls, i_ck, i_df = js.index("localStorage.getItem('lang')"), js.index("document.cookie.match"), js.index("window.DEFAULT_LANG")
res.append(ok(i_ls < i_ck < i_df, "ترتيب الاختيار: المحفوظ في المتصفح ثم الكوكي ثم لغة الجهاز (حسابي تتفوق)"))

# ── ٢) سلامة ملف التتمة ─────────────────────────────────────────────────
more = (APP / "static/js/i18n-more.js").read_text(encoding="utf-8")
body = more[more.index("{\n") + 1: more.rindex("});")]
arr = json.loads("{" + body + "}")
res.append(ok(len(arr) > 700, f"i18n-more.js فيه {len(arr)} عبارة"))
res.append(ok(all(isinstance(v, list) and len(v) >= 2 and all(isinstance(x, str) and x.strip() for x in v[:2]) for v in arr.values()), "كل عبارة لها إنجليزية وفرنسية غير فارغتين"))
res.append(ok(not [k for k in arr if re.sub(r"\s+", " ", k) in DICT], "لا تكرار مع i18n-dict.js"))
res.append(ok(not [k for k, v in arr.items() if LETTER.search(v[0]) or LETTER.search(v[1])], "الترجمات بلا حروف عربية"))
fr_bad = [k for k, v in arr.items() if " ?" in v[1].replace(" ?", "") or " :" in v[1].replace(" :", "")]
res.append(ok(not fr_bad, "الفرنسية: مسافة غير منفصلة قبل ؟ و:"))

# ── ٣) لا عبارة عربية بلا ترجمة في أقسام المرحلة 1 ───────────────────────
def js_blocks(path):
    out, name = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(?:  (?:async )?(\w+)\(.*\{\s*$|(?:export )?(?:async )?function (\w+)\(|(?:export )?const (\w+) =)", line)
        if m: name = next(g for g in m.groups() if g)
        if name and not re.match(r"\s*//", line): out[name] = out.get(name, "") + line + "\n"
    return out


def missing(text):
    return sorted({re.sub(r"\s+", " ", m.group(0)).strip() for m in RUN.finditer(text)
                   if len(LETTER.findall(m.group(0))) >= 2 and re.sub(r"\s+", " ", m.group(0)).strip() not in KNOWN})


SYS = js_blocks(APP / "static/js/apps/system.js")
DEV = js_blocks(APP / "static/js/apps/device.js")
P1_SYS = "overview transfer account network remote support phone users folders backup photos logs guide readyCard themeCard usbIphoneCard aboutCard emergencyCard updateCard editUser editFolder hostname".split()
P1_DEV = "cableCard netCard portBox wifiCard privacyCard netPorts deviceSection".split()
for nm in P1_SYS + P1_DEV:
    res.append(ok(nm in SYS or nm in DEV, f"القسم موجود في الكود: {nm}"))
gaps = {}
for nm in P1_SYS:
    if nm in SYS: gaps.update({k: "system.js:" + nm for k in missing(SYS[nm])})
for nm in P1_DEV:
    if nm in DEV: gaps.update({k: "device.js:" + nm for k in missing(DEV[nm])})
res.append(ok(not gaps, f"أقسام المرحلة 1 (JS): بلا عبارة عربية ناقصة ({len(gaps)} ناقصة)"))
for k, w in list(gaps.items())[:400]: print("   ناقص:", w, k)


def py_strings(path):
    t = ast.parse(path.read_text(encoding="utf-8")); doc = set()
    for n in ast.walk(t):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant):
            doc.add(id(n.body[0].value))
    return [n.value for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc]


pgaps = {}
for fn in ("readiness", "remote_support", "backup", "transfer", "system"):
    for s in py_strings(APP / f"homenas/{fn}.py"):
        for k in missing(s): pgaps[k] = fn
res.append(ok(not pgaps, f"رسائل الخادم لأقسام المرحلة 1: بلا عبارة ناقصة ({len(pgaps)} ناقصة)"))
for k, w in list(pgaps.items())[:400]: print("   ناقص:", w, k)

# ── ٤) المرحلة 2: التلفاز والشاشة والصوت (لوحة التحكم + شاشات التلفاز نفسها) ─────────
def code_only(path):
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"\s*(//|/\*|\*)", line): continue
        out.append(re.sub(r"\s//\s.*$", "", line))
    return "\n".join(out)


res.append(ok("بلغة اللوحة" in (APP / "static/js/apps/system.js").read_text(encoding="utf-8") and "(PDF) بالعربية" not in (APP / "static/js/apps/system.js").read_text(encoding="utf-8"),
              "وصف «دليل الاستخدام» لا يقول «بالعربية» (يصح مع كل اللغات)"))
g2 = missing(code_only(APP / "static/js/apps/tvadmin.js"))
res.append(ok(not g2, f"قسم التلفاز في لوحة التحكم (tvadmin.js): بلا عبارة ناقصة ({len(g2)})"))
for k in g2[:400]: print("   ناقص: tvadmin.js", k)
TVK = set(DICT) | set(keys_of(APP / "static/js/i18n-tv.js")) | set(keys_of(APP / "static/js/i18n-tv-more.js"))
TVM = code_only(APP / "static/js/tv.js")
g3 = sorted({re.sub(r"\s+", " ", m.group(0)).strip() for m in RUN.finditer(TVM) if len(LETTER.findall(m.group(0))) >= 2} - TVK)
res.append(ok(not g3, f"شاشات التلفاز (tv.js مع i18n-tv): بلا عبارة ناقصة ({len(g3)})"))
for k in g3[:400]: print("   ناقص: tv.js", k)
tvh = (APP / "templates/tv.html").read_text(encoding="utf-8")
res.append(ok("i18n-tv-more.js" in tvh and tvh.index("i18n-tv-more.js") > tvh.index("i18n-tv.js") and tvh.index("i18n-tv-more.js") < tvh.index("js/i18n.js"), "tv.html يحمّل i18n-tv-more.js بعد i18n-tv.js وقبل i18n.js"))
tvm = json.loads("{" + (APP / "static/js/i18n-tv-more.js").read_text(encoding="utf-8").split("{\n", 1)[1].rsplit("});", 1)[0] + "}")
res.append(ok(len(tvm) > 80 and all(isinstance(v, list) and len(v) >= 2 and all(isinstance(x, str) and x.strip() and not LETTER.search(x) for x in v[:2]) for v in tvm.values()), f"i18n-tv-more.js: {len(tvm)} عبارة صالحة"))
res.append(ok(not [k for k in tvm if re.sub(r"\s+", " ", k) in keys_of(APP / "static/js/i18n-tv.js")], "لا تكرار بين i18n-tv-more.js وi18n-tv.js"))
pg2 = {}
for fn in ("tv", "tvvideo"):
    for st in py_strings(APP / f"homenas/{fn}.py"):
        for k in missing(st): pg2[k] = fn
res.append(ok(not pg2, f"رسائل الخادم للتلفاز (tv.py وtvvideo.py): بلا عبارة ناقصة ({len(pg2)})"))
for k, w in pg2.items(): print("   ناقص:", w, k)

# ── ٥) المرحلة 3: الجهاز والتخزين والكاميرات والتطبيقات والعائلة والملفات (i18n-more3.js) ─────
m3 = (APP / "static/js/i18n-more3.js").read_text(encoding="utf-8")
arr3 = json.loads("{" + m3[m3.index("{\n") + 1: m3.rindex("});")] + "}")
res.append(ok(len(arr3) > 800, f"i18n-more3.js فيه {len(arr3)} عبارة"))
res.append(ok(all(isinstance(v, list) and len(v) >= 2 and all(isinstance(x, str) and x.strip() for x in v[:2]) for v in arr3.values()), "المرحلة 3: كل عبارة لها إنجليزية وفرنسية غير فارغتين"))
res.append(ok(not [k for k in arr3 if re.sub(r"\s+", " ", k) in DICT or re.sub(r"\s+", " ", k) in MORE], "لا تكرار بين i18n-more3.js وبقية القواميس"))
res.append(ok(not [k for k, v in arr3.items() if LETTER.search(v[0]) or LETTER.search(v[1])], "ترجمات المرحلة 3 بلا حروف عربية"))
res.append(ok(not [k for k, v in arr3.items() if re.search(r"\S [?:;!»]", v[1])], "المرحلة 3 الفرنسية: مسافة غير منفصلة قبل ؟ : ; ! »"))
IGNORE3 = {"أإآ"}   # أحرف في تعبير نمطي للبحث لا نص ظاهر
P3_JS = "apps/device.js apps/system.js apps/cameras.js apps/appstore.js apps/family.js apps/files.js apps/media.js apps/stars.js desktop.js icon-art.js".split()
for fn in P3_JS:
    g = [k for k in missing(code_only(APP / "static/js" / fn)) if k not in IGNORE3]
    res.append(ok(not g, f"المرحلة 3 ({fn}): بلا عبارة ناقصة ({len(g)})"))
    for k in g[:200]: print("   ناقص:", fn, k)
# أفعال شريط العمليات (core.js: «جارٍ ال» + فعل)
core_missing = [f"{a}{v}" for a in ("جارٍ ال", "تم ال", "أُوقف ال", "فشل ال") for v in ("نسخ", "نقل", "حذف") if f"{a}{v}" not in KNOWN]
res.append(ok(not core_missing and "عملية تعمل على السيرفر" in KNOWN, f"شريط العمليات (core.js): كل الأفعال مترجمة ({len(core_missing)} ناقصة)"))
for k in core_missing: print("   ناقص: core.js", k)
pg3 = {}
for fn in ("storage", "cameras", "appstore", "addons", "hwdb", "stars", "files"):
    for st in py_strings(APP / f"homenas/{fn}.py"):
        for k in missing(st): pg3[k] = fn
res.append(ok(not pg3, f"رسائل الخادم للمرحلة 3 (storage, cameras, appstore, addons, hwdb, stars, files): بلا عبارة ناقصة ({len(pg3)})"))
for k, w in pg3.items(): print("   ناقص:", w, k)

print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
