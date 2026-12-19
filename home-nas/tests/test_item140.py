"""البند 140: حسابات العائلة (بالغ/طفل/صغير، غير المدير) تفتح وضع التلفاز من متصفحها بملفها هي فقط، بلا رفع صلاحية."""
import sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from werkzeug.security import generate_password_hash
from homenas import create_app
from homenas.core import connect, Paths

tmp = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(tmp / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
pw = generate_password_hash("x")
rows = [("admin", 1, "adult"), ("sara", 0, "kid"), ("lina", 0, "little"), ("mama", 0, "adult"), ("guest", 0, "none"), ("gone", 0, "kid")]
for n, adm, role in rows:
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES (?,?,?,?,?)", (n, pw, adm, now, role))
db.execute("UPDATE users SET tv_pin=? WHERE username='admin'", (generate_password_hash("1234"),))
db.execute("UPDATE users SET disabled=1 WHERE username='gone'"); db.commit()
ID = {n: db.execute("SELECT id FROM users WHERE username=?", (n,)).fetchone()[0] for n, _, _ in rows}
ph = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]

def client(who=None, addr="192.168.0.50", stale=None):
    c = app.test_client(); c.environ_base["REMOTE_ADDR"] = addr
    if who:
        with c.session_transaction() as s:
            s["uid"] = ID[who]; s["pwv"] = ph
            if stale: s["tv_uid"] = ID[stale]
    return c

ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
prof = lambda c: [p["id"] for p in c.get("/api/tv/profiles").get_json()["profiles"]]

for who in ("sara", "lina", "mama"):
    c = client(who)
    res.append(ok(c.get("/tv").status_code == 200, f"{who}: يفتح /tv من متصفحه"))
    j = c.get("/api/tv/profiles").get_json()
    res.append(ok([p["id"] for p in j["profiles"]] == [ID[who]] and j["current"] == ID[who], f"{who}: ملفه وحده ويدخل به مباشرة"))
for who, other in (("sara", "lina"), ("mama", "sara")):
    c = client(who)
    res.append(ok(c.post("/api/tv/login", json={"id": ID["admin"]}).status_code == 403, f"{who}: لا يدخل بملف المدير"))
    res.append(ok(c.post("/api/tv/login", json={"id": ID[other]}).status_code == 403, f"{who}: ولا بملف {other}"))
    res.append(ok(c.post("/api/tv/login", json={"id": ID[who]}).status_code == 200, f"{who}: يدخل بملفه بلا رمز"))
    res.append(ok(c.get("/api/tv/home").status_code == 200, f"{who}: صفحته الرئيسية تعمل"))

# جلسة قديمة بملف المدير (كان يعاين في المتصفح نفسه): لا ترفع صلاحية الطفل
for who in ("sara", "mama"):
    c = client(who, stale="admin")
    res.append(ok(c.get("/api/tv/admin/net").status_code == 403, f"{who}: جلسة قديمة بملف المدير ← لا يصل لإجراءات المدير على التلفاز"))
    res.append(ok(c.get("/api/cameras").status_code in (401, 403), f"{who}: ولا للكاميرات بصفة المدير"))

# أدوات الجهاز الحقيقي
for who in ("sara", "mama"):
    c = client(who)
    res.append(ok(c.post("/api/tv/padmaps", json={"id": "x", "map": None}).status_code == 403, f"{who}: لا يغيّر ترتيب قبضات التلفاز"))
    res.append(ok(c.post("/api/tv/pads/off", json={}).status_code == 403, f"{who}: ولا يطفئ قبضات التلفاز"))

# من لا يشملهم البند
for who, why in (("guest", "بلا دور في التلفاز"), ("gone", "حساب معطّل")):
    res.append(ok(client(who).get("/tv").status_code == 403, f"{why} ← يبقى ممنوعاً"))
res.append(ok(client().get("/tv").status_code == 403, "زائر بلا دخول ← ممنوع"))

# بقية الأحوال كما كانت
tvs = sorted([ID["admin"], ID["sara"], ID["lina"], ID["mama"]])
res.append(ok(sorted(prof(client(addr="127.0.0.1"))) == tvs, "شاشة التلفاز نفسها: كل الملفات كما كانت"))
res.append(ok(sorted(prof(client("sara", addr="127.0.0.1"))) == tvs and sorted(prof(client("mama", addr="127.0.0.1"))) == tvs, "ومن التلفاز نفسه لا يتغير شيء حتى لو سُجّل دخول فرد"))
a = client("admin")
res.append(ok(sorted(prof(a)) == tvs and a.post("/api/tv/login", json={"id": ID["sara"]}).status_code == 200, "معاينة المدير: كل الملفات كما كانت"))
res.append(ok("**وضع التلفاز من جهازك:**" in (APP / "CHANGELOG.md").read_text(encoding="utf-8"), "سطر في سجل التعديلات"))
print(f"{sum(res)}/{len(res)} نجح")
