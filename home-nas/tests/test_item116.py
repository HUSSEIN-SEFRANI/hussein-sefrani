"""البند 116: لغة التلفاز لكل شخص (فارغ = تلقائي أي اللغة العامة)، وترحيل آمن، ورفض القيم الخاطئة."""
import os, re, sqlite3, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app
from homenas import tv as tvm
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm, role, pin in (("baba", 1, "adult", "1234"), ("sara", 0, "kid", None), ("omar", 0, "kid", None)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,tv_pin,created_at) VALUES (?,?,?,?,?,'x')",
               (n, generate_password_hash("p"), adm, role, generate_password_hash(pin) if pin else None))
db.commit()
def tv(uid=None):
    c = app.test_client()
    if uid:
        with c.session_transaction() as s:
            s["tv_uid"] = uid
    return c
def admin():
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
    return c
adm = admin()
page_lang = lambda c: re.search(r"window\.FORCE_LANG = \"(\w+)\"", c.get("/tv").get_data(as_text=True)).group(1)

# ترحيل: قاعدة قديمة بلا العمود لا تفقد بياناتها
old = sqlite3.connect(":memory:"); old.row_factory = sqlite3.Row
old.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT, is_admin INTEGER, disabled INTEGER DEFAULT 0, created_at TEXT, tv_pin TEXT)")
old.execute("CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT)")
old.execute("INSERT INTO users(username,password_hash,is_admin,tv_pin) VALUES ('x','h',0,'p')")
tvm.migrate(old); tvm.migrate(old)
r = old.execute("SELECT username,tv_pin,tv_lang FROM users").fetchone()
res.append(ok(r["username"] == "x" and r["tv_pin"] == "p" and r["tv_lang"] is None, "الترحيل يضيف العمود (مرتين بلا خطأ) ولا يفقد البيانات"))

# اللغة العامة
adm.post("/api/admin/tv/settings", json={"lang": "fr"})
res.append(ok(page_lang(tv()) == "fr", "بلا شخص: اللغة العامة (fr)"))
res.append(ok(page_lang(tv(2)) == "fr", "شخص بلا لغة (فارغ) يتبع العامة"))

# المدير يضبط لغة شخص
r = adm.patch("/api/admin/tv/users/2", json={"lang": "tr"})
res.append(ok(r.status_code == 200, "المدير يحفظ لغة الشخص"))
res.append(ok(page_lang(tv(2)) == "tr", "لغة الشخص (tr) تتفوق على العامة (fr)"))
res.append(ok(page_lang(tv(3)) == "fr", "شخص آخر بلا لغة يبقى على العامة"))
res.append(ok(page_lang(tv()) == "fr", "شاشة اختيار الأشخاص تعرض العامة"))
users = {u["id"]: u for u in adm.get("/api/admin/tv").get_json()["users"]}
res.append(ok(users[2]["lang"] == "tr" and users[3]["lang"] == "", "لوحة التحكم تعرض لغة كل شخص (فارغ = تلقائي)"))
res.append(ok(adm.patch("/api/admin/tv/users/2", json={"display_name": "سارة"}).status_code == 200
              and page_lang(tv(2)) == "tr", "تعديل حقل آخر لا يمسّ اللغة"))

# قيمة غير مسموحة
res.append(ok(adm.patch("/api/admin/tv/users/2", json={"lang": "xx"}).status_code == 400, "قيمة غير مسموحة تُرفض (لوحة التحكم)"))
res.append(ok(tv(2).post("/api/tv/lang", json={"lang": "zz"}).status_code == 400, "قيمة غير مسموحة تُرفض (التلفاز)"))
res.append(ok(page_lang(tv(2)) == "tr", "الرفض لا يغيّر الحفظ"))

# الدخول والخروج
c = tv()
r = c.post("/api/tv/login", json={"id": 2}).get_json()
res.append(ok(r["lang"] == "tr", "الدخول يعيد لغة الشخص"))
res.append(ok(c.get("/api/tv/settings").get_json()["settings"]["lang_eff"] == "tr", "الإعدادات تذكر اللغة الفعلية"))
res.append(ok(c.post("/api/tv/leave", json={}).get_json()["lang"] == "fr", "الخروج يعيد اللغة العامة"))
res.append(ok(c.get("/api/tv/settings").get_json()["settings"]["lang_eff"] == "fr", "بعد الخروج اللغة الفعلية عامة"))
r = tv().post("/api/tv/login", json={"id": 1, "pin": "1234"}).get_json()
res.append(ok(r["lang"] == "fr", "شخص بلا لغة بعد الدخول بالرمز: العامة"))

# الشخص يغيّر لغته لنفسه
c = tv(3)
r = c.post("/api/tv/lang", json={"lang": "nl"})
res.append(ok(r.status_code == 200 and r.get_json()["lang_eff"] == "nl" and page_lang(tv(3)) == "nl", "الشخص يغيّر لغته لنفسه"))
res.append(ok(page_lang(tv(2)) == "tr", "لا يؤثر في غيره"))
c.post("/api/tv/lang", json={"lang": ""})
res.append(ok(page_lang(tv(3)) == "fr", "«تلقائي» يعيده للعامة"))

# اللغة العامة تتغير فيتبعها من هو تلقائي لا من اختار
adm.post("/api/admin/tv/settings", json={"lang": "en"})
res.append(ok(page_lang(tv(3)) == "en" and page_lang(tv(2)) == "tr", "تغيير العامة يتبعه التلقائي فقط"))
s = tv(2).get("/api/tv/settings").get_json()["settings"]
res.append(ok(s["lang"] == "en" and s["lang_eff"] == "tr" and s["lang_user"] == "tr", "الإعدادات تحفظ العامة وتضيف الفعلية"))

# الواجهة
js = (APP / "static/js/tv.js").read_text(encoding="utf-8"); ad = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
res.append(ok("lang_eff" in js and "langSwitch" in js and "/api/tv/lang" in js, "tv.js: التبديل عند الدخول والخروج وإعدادات الشخص"))
res.append(ok('name="lang"' in ad and "[name=lang]" in ad, "لوحة التحكم: خانة اللغة بجانب الرمز"))
tr = (APP / "static/js/i18n-tv.js").read_text(encoding="utf-8")
res.append(ok("لغتي على التلفاز" in tr, "ترجمة نصوص الخانة الجديدة"))
print(f"{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
