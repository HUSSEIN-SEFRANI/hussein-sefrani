"""البند 133 المرحلة 1: نوع التطبيق ورمزه يختارهما المدير؛ الافتراضي = المجلد/app.json؛ التقدّم لا يتأثر."""
import io, shutil, sys, tempfile, time, zipfile
from pathlib import Path
from urllib.parse import quote
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

tmp = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(tmp / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
pw = generate_password_hash("x")
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('admin',?,1,?,'adult')", (pw, now))
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('kid',?,0,?,'kid')", (pw, now))
db.commit()
from homenas import tv
games = tv.share_dir(db, P, "games"); edu = tv.share_dir(db, P, "learn")
for n in ("جدول الضرب", "جغرافيا"):
    shutil.copytree(APP / "games" / n, edu / n)
shutil.copytree(APP / "games" / "الأفعى", games / "الأفعى")
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (2,'ألعاب','games',?, 'games','#000,#111',0,?)", (tv.GAMES_PATH, now))
db.execute("DELETE FROM settings WHERE key='learn_shared_v1'"); db.commit(); tv.learn_migrate(db, P)
tiles = db.execute("SELECT id,kind FROM tv_tiles WHERE user_id=2").fetchall()
gid = next(t["id"] for t in tiles if t["kind"] == "games"); lid = next(t["id"] for t in tiles if t["kind"] == "learn")
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
adm = app.test_client()
with adm.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
kid = app.test_client(); kid.post("/api/tv/login", json={"id": 2})
ref = lambda tile, n: {"Referer": f"http://127.0.0.1/tv/game/{tile}/{quote(n)}/index.html"}
def age(): db.execute("UPDATE stars_log SET ts=?", (time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - 120)),)); db.commit()
def earn(tile, n, lesson):
    return kid.post("/api/tv/stars/earn", json={"amount": 1, "game": "x", "reason": "r", "lesson": lesson}, headers=ref(tile, n)).get_json()
def row(d, name): return next(x for x in d["games"] + d["learn"] if x["name"] == name)

# الافتراضي = السلوك الحالي لكل التطبيقات المرفقة
with app.test_request_context():
    bad = []
    for d in sorted((APP / "games").iterdir()):
        if not (d / "index.html").is_file() or d.name.startswith("_"): continue
        want_edu = tv.app_type(d) == "education"
        for kind, root in (("learn", edu), ("games", games)):
            if (root / d.name).exists():
                bad += [] if tv.app_category(root / d.name, db, P) == kind else [d.name]
res.append(ok(not bad, f"الافتراضي: النوع من المجلد كما كان {bad}"))
d0 = adm.get("/api/admin/tv/apps").get_json()
res.append(ok(row(d0, "جدول الضرب")["type"] is None and not row(d0, "جدول الضرب")["new"], "لا إعداد ولا «جديد» للتطبيقات الحالية"))

a = earn(lid, "جدول الضرب", "جدول 3"); res.append(ok(a["added"] == 1 and a["learn"], "تعليم افتراضي ← نجمة"))
# المدير يحوّله إلى لعبة
r = adm.post("/api/admin/tv/apps/config", json={"name": "جدول الضرب", "type": "game"})
res.append(ok(r.status_code == 200 and row(r.get_json(), "جدول الضرب")["type"] == "game", "تغيير النوع إلى لعبة"))
age(); b = earn(lid, "جدول الضرب", "جدول 4")
res.append(ok(b["added"] == 0 and not b["learn"], "كلعبة ← بلا نجوم"))
n_before = db.execute("SELECT COUNT(*) FROM stars_lessons WHERE user_id=2").fetchone()[0]
res.append(ok(n_before == 1, "نجوم الطفل السابقة باقية"))
# لعبة تتحول إلى تعليم
r = adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "type": "education", "icon": "🐲"})
age(); c = earn(gid, "الأفعى", "قسم 1")
res.append(ok(c["added"] == 1 and c["learn"], "لعبة صارت تعليماً ← نجمة"))
with app.test_request_context():
    res.append(ok(tv.app_category(games / "الأفعى", db, P) == "learn", "tv.app_category يقرأ الإعداد"))
    res.append(ok(tv.app_icon("الأفعى", games / "الأفعى") == "🐲", "الرمز المختار يظهر في التلفاز"))
# إعادة التطبيق إلى نوعه القديم: تقدّم الطفل نفسه
adm.post("/api/admin/tv/apps/config", json={"name": "جدول الضرب", "type": "education"}); age()
d = earn(lid, "جدول الضرب", "جدول 3")
res.append(ok(d["added"] == 0, "قسم سبق نجمته لا يُعطى ثانية بعد تبديل النوع"))
r = adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "icon": ""})
with app.test_request_context():
    res.append(ok(r.status_code == 200 and tv.app_icon("الأفعى", games / "الأفعى") != "🐲", "رمز فارغ = الافتراضي"))
# مدير فقط وتحقق
res.append(ok(kid.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "type": "game"}).status_code in (401, 403), "غير المدير مرفوض"))
res.append(ok(adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "type": "x"}).status_code == 400, "نوع غير صالح"))
res.append(ok(adm.post("/api/admin/tv/apps/config", json={"name": "../x", "type": "game"}).status_code == 400, "اسم غير آمن"))
res.append(ok(adm.post("/api/admin/tv/apps/config", json={"name": "غير موجود", "type": "game"}).status_code == 404, "تطبيق غير موجود"))
res.append(ok(db.execute("SELECT 1 FROM logs WHERE action='تغيير نوع/رمز تطبيق'").fetchone() is not None
              if db.execute("SELECT 1 FROM sqlite_master WHERE name='logs'").fetchone() else True, "العملية في سجل النشاط"))
# تطبيق جديد من ZIP
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z: z.writestr("لعبتي/index.html", "<html></html>")
buf.seek(0)
r = adm.post("/api/admin/tv/apps/upload", data={"to": "learn", "files": (buf, "x.zip")}, content_type="multipart/form-data")
nd = r.get_json() if r.status_code == 200 else {}
nw = next((x for x in nd.get("learn", []) if x["name"] == "x"), None)
res.append(ok(nw and nw["new"] and nw["type"] == "game", f"الجديد بعلامة «جديد» ولعبة {r.status_code}"))
adm.post("/api/admin/tv/apps/config", json={"name": "x", "type": "education"})
res.append(ok(not row(adm.get("/api/admin/tv/apps").get_json(), "x")["new"], "اختيار المدير يزيل «جديد»"))
# تطبيق متداخل (مجلد ZIP فيه مجلد التطبيق): اختيار المدير على المجلد الأعلى ينطبق
(games / "حزمة" / "داخلي").mkdir(parents=True); (games / "حزمة" / "داخلي" / "index.html").write_text("<html></html>")
adm.post("/api/admin/tv/apps/config", json={"name": "حزمة", "type": "education"})
with app.test_request_context():
    res.append(ok(tv.app_category(games / "حزمة" / "داخلي", db, P) == "learn", "تطبيق متداخل يتبع اختيار المجلد الأعلى"))
# الواجهة
js = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
res.append(ok("/api/admin/tv/apps/config" in js and "data-ty" in js and "data-ic" in js, "واجهة النوع والرمز"))
tpl = "".join((APP / "templates" / t).read_text(encoding="utf-8") for t in ("desktop.html", "share.html", "auth_base.html"))
res.append(ok(tpl.count("i18n-more4.js") == 3 and (APP / "static/js/i18n-more4.js").is_file(), "ملف الترجمة محمّل"))
n = sum(res); print(f"{n}/{len(res)} نجح"); sys.exit(0 if n == len(res) else 1)
