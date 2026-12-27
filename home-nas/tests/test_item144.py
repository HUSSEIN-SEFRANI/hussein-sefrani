"""البند 144: «الألعاب والتعليم» على التلفاز: صفوف التصنيفات، وتبويبات الترتيب، وآخر استخدام لكل شخص."""
import json, re, shutil, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from homenas import create_app
from homenas.core import connect, Paths
from homenas.appcats import CATS, CAT_KEYS, DEFAULT_CATS, TWO_PLAYERS, SORTS
from werkzeug.security import generate_password_hash

ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
# --- الجدول الافتراضي يغطي كل مجلدات games/ (تطبيقات الإيزو) بلا نقص ولا تصنيف خارج القائمة
apps = sorted(d.name for d in (APP / "games").iterdir() if d.is_dir() and not d.name.startswith("_") and (d / "index.html").is_file())
res.append(ok(len(apps) >= 58, f"تطبيقات الإيزو: {len(apps)}"))
res.append(ok(not [a for a in apps if a not in DEFAULT_CATS], "كل تطبيق له تصنيف افتراضي: " + str([a for a in apps if a not in DEFAULT_CATS])))
res.append(ok(not [a for a in DEFAULT_CATS if a not in apps], "لا اسم في الجدول بلا تطبيق: " + str([a for a in DEFAULT_CATS if a not in apps])))
res.append(ok(set(DEFAULT_CATS.values()) <= set(CAT_KEYS) and len(set(CAT_KEYS)) == len(CAT_KEYS), "كل التصنيفات ضمن القائمة الثابتة"))
res.append(ok(all(c in {k for k, _, _ in CATS} for c in CAT_KEYS) and CAT_KEYS[-1] == "other", "«أخرى» آخر صف"))
res.append(ok(TWO_PLAYERS <= set(apps), "وسم لاعبين لتطبيقات موجودة"))
# --- قيم app.json: ألعاب في صفوف الألعاب وتعليم في صفوف التعليم
kinds = {k: g for k, _, g in CATS}
bad = []
for a in apps:
    t = json.loads((APP / "games" / a / "app.json").read_text(encoding="utf-8")).get("type")
    if t == "education" and a in ("لعبة الطبخ",): continue
    if (t == "education") != (kinds[DEFAULT_CATS[a]] == "learn"): bad.append(a)
res.append(ok(not bad, f"نوع الصف يوافق نوع التطبيق: {bad}"))

tmp = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(tmp / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
pw = generate_password_hash("x")
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('admin',?,1,?,'adult')", (pw, now))
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('mama',?,0,?,'adult')", (pw, now))
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('kid',?,0,?,'kid')", (pw, now)); db.commit()
from homenas import tv
games = tv.share_dir(db, P, "games")
for a in ("الأفعى", "سباق لشخصين", "الإنجليزية", "حفظ القرآن"):
    shutil.copytree(APP / "games" / a, games / a)
shutil.copytree(APP / "games" / "الأفعى", games / "تطبيق جديد")
for uid in (1, 2, 3):
    db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (?,'ألعاب','games',?, 'games','#000,#111',0,?)", (uid, tv.GAMES_PATH, now))
db.commit()
tile = lambda uid: db.execute("SELECT id FROM tv_tiles WHERE user_id=?", (uid,)).fetchone()[0]

def client(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    c.post("/api/tv/login", json={"id": uid})
    return c
adm, mama, kid = client(1), client(2), client(3)
items = lambda c, uid: {x["name"]: x for x in c.get(f"/api/tv/tile/{tile(uid)}/list").get_json()["items"]}
it = items(adm, 1)
res.append(ok(it["الأفعى"]["cat"] == "action" and it["سباق لشخصين"]["cat"] == "race" and it["الإنجليزية"]["cat"] == "lang", "القائمة تحمل cat الافتراضي"))
shutil.move(str(games / "تطبيق جديد"), str(games / "تطبيق مجهول"))
res.append(ok(items(adm, 1)["تطبيق مجهول"]["cat"] == "other", "تطبيق جديد غير مصنّف ← أخرى"))
res.append(ok(it["سباق لشخصين"]["two"] and not it["الأفعى"]["two"], "وسم لاعبين"))
# --- تغيير التصنيف من المدير
r = adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "cat": "puzzle"})
res.append(ok(r.status_code == 200 and items(adm, 1)["الأفعى"]["cat"] == "puzzle", "المدير يغيّر التصنيف"))
a = adm.get("/api/admin/tv/apps").get_json()
x = next(i for i in a["games"] if i["name"] == "الأفعى")
res.append(ok(x["cat"] == "puzzle" and x["cat_custom"] is True and [c[0] for c in a["cats"]] == list(CAT_KEYS), "اللوحة تعرض التصنيف والقائمة"))
res.append(ok(adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "cat": "zzz"}).status_code == 400, "تصنيف خارج القائمة ← 400"))
res.append(ok(mama.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "cat": "race"}).status_code == 403, "غير المدير ← 403"))
adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "cat": ""})
res.append(ok(items(adm, 1)["الأفعى"]["cat"] == "action", "الاختيار الفارغ ← الافتراضي"))
res.append(ok(adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "type": "game"}).status_code == 200, "تغيير النوع لا يكسر"))
# --- الترتيب وآخر استخدام لكل شخص
pi = lambda c: c.get("/api/tv/play-info").get_json()
res.append(ok(pi(adm)["sort"] == "cat" and pi(adm)["last"] == {} and len(pi(adm)["cats"]) == len(CATS), "الافتراضي: حسب التصنيف، بلا سجل"))
res.append(ok(mama.post("/api/tv/play-sort", json={"sort": "recent"}).status_code == 200 and pi(mama)["sort"] == "recent" and pi(adm)["sort"] == "cat", "حفظ التبويب لكل شخص"))
res.append(ok(adm.post("/api/tv/play-sort", json={"sort": "x"}).status_code == 400, "تبويب غير معروف ← 400"))
res.append(ok(adm.post("/api/tv/play-open", json={"name": "الأفعى"}).status_code == 200 and "الأفعى" in pi(adm)["last"] and pi(kid)["last"] == {}, "آخر فتح لكل شخص"))
res.append(ok(adm.post("/api/tv/play-open", json={"name": "../x"}).status_code == 404 and adm.post("/api/tv/play-open", json={"name": "لا يوجد"}).status_code == 404, "اسم غير موجود ← 404"))
res.append(ok(list(pi(adm)["last"].values())[0] > 1_700_000_000 and list(pi(adm)["last"]) == ["الأفعى"], "المخزَّن الاسم والوقت فقط"))
for i in range(210):
    (games / f"ت{i}").mkdir(exist_ok=True)
    adm.post("/api/tv/play-open", json={"name": f"ت{i}"})
res.append(ok(len(pi(adm)["last"]) <= 200, "السجل محدود 200 تطبيق"))
# --- المحتوى الإسلامي: التلفاز يخفي تطبيقاته (فيختفي الصف)
db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES ('islamic_content','0')"); db.commit()
res.append(ok("حفظ القرآن" not in items(adm, 1) and "الإنجليزية" in items(adm, 1), "«المحتوى الإسلامي» مطفأ ← تطبيقاته لا تصل التلفاز، فيختفي صف «تعليم إسلامي»"))
# --- الواجهة
js = (APP / "static/js/tv.js").read_text(encoding="utf-8")
i = js.index("async function playScreen")
ps = js[i:i + 9000]
res.append(ok("حسب التصنيف" in ps and "حسب الاسم" in ps and "حسب آخر استخدام" in ps, "تبويبات الترتيب الثلاثة"))
res.append(ok('class="prow"' in ps and 'class="ph"' in ps and "rows.has" in ps, "صف لكل تصنيف بعنوانه (ولا صف فارغ: الصفوف تُبنى من الموجود فقط)"))
res.append(ok("/api/tv/play-sort" in ps and "/api/tv/play-open" in ps, "الواجهة تحفظ التبويب وآخر فتح في السيرفر"))
res.append(ok("lastOf(b) - lastOf(a)" in ps, "آخر استخدام: الأحدث أولاً ثم الاسم"))
res.append(ok(".prow" in js[js.index("function ensureVisible"):js.index("function move")], "التمرير الأفقي داخل الصف مع التركيز"))
res.append(ok("x.icon_custom || !x.cover" in ps, "غلاف التطبيق كما في 138"))
css = (APP / "static/css/tv.css").read_text(encoding="utf-8")
res.append(ok(".prow" in css and ".p2" in css and "overflow-x: auto" in css, "تنسيق الصف والشارة"))
# --- الترجمة
dt = (APP / "static/js/i18n-tv.js").read_text(encoding="utf-8")
miss = [t for _, t, _ in CATS if f'"{t}"' not in dt] + [t for t in ("حسب التصنيف", "حسب الاسم", "حسب آخر استخدام", "👥 لاعبان") if f'"{t}"' not in dt]
res.append(ok(not miss, f"ترجمة التلفاز موجودة: {miss}"))
rows = [re.findall(r'"((?:[^"\\]|\\.)*)"', l) for l in dt.splitlines() if l.startswith(('"حسب', '"ألعاب السباق', '"تعليم اللغات', '"👥'))]
res.append(ok(all(len(r) == 5 for r in rows), "أربع لغات لكل عبارة جديدة (en/fr/tr/nl)"))
m4 = "".join((APP / f"static/js/i18n-{n}.js").read_text(encoding="utf-8") for n in ("more", "more3", "more4"))
res.append(ok(all(f'"{t}"' in m4 for _, t, _ in CATS) and '"تصنيف التطبيق"' in m4, "ترجمة لوحة التحكم (en/fr)"))
tva = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
res.append(ok("data-cat" in tva and "{ cat: sel.value }" in tva, "لوحة التحكم: قائمة التصنيف بجانب النوع والرمز"))
# ملحق: صفوف التطبيقات في لوحة التحكم تلتف والاسم سطر كامل (وإلا ضاق الاسم إلى صفر بعد إضافة قائمة التصنيف وزر الرمز)
_dcss = (APP / "static/css/desktop.css").read_text(encoding="utf-8")
_li = [l for l in _dcss.splitlines() if l.startswith(".tv-appcol li {")]
_nm = [l for l in _dcss.splitlines() if l.startswith(".tv-appcol li > span:first-child")]
res.append(ok(_li and "flex-wrap: wrap" in _li[0] and _nm and "flex: 1 1 100%" in _nm[0], "صف التطبيق في لوحة التحكم: يلتف والاسم على سطر كامل (لا يضيق إلى صفر)"))

print(f"{sum(res)}/{len(res)} نجح")
