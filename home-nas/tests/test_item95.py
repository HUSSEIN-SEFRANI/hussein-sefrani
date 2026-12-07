"""البند 95: «إلغاء النسخ الاحتياطي»، ولا تنبيه عن النسخ الاحتياطي إن كان قرصه غير موصول الآن.
قال صاحب المشروع: «إذا وصلتُ قرصاً للنسخ وهو غير موجود الآن، لا داعي لتنبيه»."""
import os, sys, tempfile
from datetime import datetime, timedelta
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from werkzeug.security import generate_password_hash
from homenas import create_app, backup, health, readiness
from homenas.core import connect, Paths

tmp = Path(tempfile.mkdtemp()); cfg = {"secret_key": "t", "data_dir": str(tmp / "d"), "port": 80, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('admin',?,1,'x')", (generate_password_hash("p"),))
db.commit()
c = app.test_client()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
eng = app.extensions["nas_backup"]
old = (datetime.now() - timedelta(days=9)).isoformat(timespec="seconds")
ts = lambda a: [x for x in a if "نسخ" in x["title"]]


def setting(k, v):
    db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, v)); db.commit()


def alerts():
    with app.app_context():
        from homenas.core import get_db
        return ts(health.build_alerts(get_db(), [], []))


# قرص النسخ: مجلد جاهز (موصول) ثم يُحذف (فُصل)
usb = tmp / "usb"; usb.mkdir(); (usb / backup.MARKER).write_text("x")
setting("backup_target", str(usb)); setting("backup_enabled", "1")
setting("backup_last", '{"ok": false, "error": "قرص النسخ الاحتياطي غير موصول", "started": "%s", "finished": "%s"}' % (old, old))
setting("backup_last_success", old)

# 1) القرص موصول وآخر نسخة فشلت والنسخة قديمة ← تنبيه (السلوك المفيد باقٍ)
res.append(ok(len(alerts()) >= 1, "القرص موصول والنسخ فشل/قديم ← تنبيه"))

# 2) القرص غير موصول الآن ← لا تنبيه
os.remove(usb / backup.MARKER)
res.append(ok(alerts() == [], "القرص غير موصول الآن ← لا تنبيه (لا «فشل» ولا «أكثر من 3 أيام»)"))
with app.app_context():
    from homenas.core import get_db
    res.append(ok(backup.is_connected(get_db()) is False, "is_connected = False"))
h = c.get("/api/system/health").get_json()
res.append(ok(h["backup"]["connected"] is False and h["backup"]["canceled"] is False and not ts(h["alerts"]), "/api/system/health: connected=false ولا تنبيه"))

# 3) المجدول: القرص غير موصول وقت النسخ ← لا يسجّل «فشل» جديداً
src = (APP / "homenas/backup.py").read_text(encoding="utf-8")
sch = src.split("def scheduler", 1)[1].split("def run_async", 1)[0]
res.append(ok("قرص النسخ الاحتياطي غير موصول" not in sch and "save_result" not in sch, "المجدول يتخطى بصمت بلا حفظ «فشل»"))

# 4) «فحص الجاهزية»
def brow(b):
    return next(r for r in readiness.evaluate({"offline": True, "net": {}}, None, [], [], None, b, None) if r["key"] == "backup")
S = {"enabled": True, "connected": False, "last": {"ok": False}, "last_success": old}
r = brow(S)
res.append(ok(r["state"] == "none" and "غير موصول" in r["text"], f"الجاهزية مع القرص غير الموصول ← {r['state']}: {r['text']}"))
res.append(ok(brow({**S, "connected": True})["state"] == "bad", "الجاهزية مع القرص الموصول وفشل ← bad (كما كان)"))
r = brow({"enabled": False, "canceled": True})
res.append(ok(r["state"] == "none" and "ملغى" in r["text"], f"ملغى ← {r['state']}: {r['text']}"))
res.append(ok(brow({"enabled": False})["state"] == "warn", "لم يُضبط أصلاً ← تذكير warn كما كان"))

# 5) الإلغاء
(usb / backup.MARKER).write_text("x")
setting("backup_enabled", "1")
r = c.post("/api/backup/cancel")
st = c.get("/api/backup").get_json()["settings"]
res.append(ok(r.status_code == 200 and st["enabled"] is False and st["canceled"] is True and st["last"] is None, "POST /api/backup/cancel: يوقف، ويعلّم «ملغى»، ويمسح آخر فشل"))
res.append(ok(st["target"] == str(usb), "القرص المختار يبقى (للاسترجاع من نسخه)"))
res.append(ok(alerts() == [], "بعد الإلغاء ولو كان القرص موصولاً ← لا تنبيه"))
h = c.get("/api/system/health").get_json()
res.append(ok(h["backup"]["canceled"] is True and h["backup"]["enabled"] is False, "health: canceled=true"))
with app.app_context():
    from homenas.core import get_db
    n = get_db().execute("SELECT COUNT(*) FROM logs WHERE action='إلغاء النسخ الاحتياطي'").fetchone()[0]
res.append(ok(n == 1, "الإلغاء يُسجَّل في سجل النشاط"))

# 6) يعود بحفظ جدول جديد
c.post("/api/backup/settings", json={"enabled": True, "freq": "daily"})
st = c.get("/api/backup").get_json()["settings"]
res.append(ok(st["enabled"] is True and st["canceled"] is False, "حفظ «كل يوم» يفعّله ويرفع علامة «ملغى»"))

# 7) لا يُلغى والنسخ يعمل
eng.status["running"] = True
res.append(ok(c.post("/api/backup/cancel").status_code == 409, "أثناء نسخ جارٍ ← 409"))
eng.status["running"] = False

# 8) غير المدير ممنوع
c2 = app.test_client()
res.append(ok(c2.post("/api/backup/cancel").status_code in (401, 403), "بلا دخول ← مرفوض"))

# 9) الواجهة
js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok('data-b="cancel"' in js and "/api/backup/cancel" in js and "إلغاء النسخ الاحتياطي" in js, "الواجهة: زر «إلغاء النسخ الاحتياطي» بتأكيد"))
res.append(ok("القرص غير موصول الآن" in js and '<span class="badge err">القرص غير موصول</span>' not in js, "الواجهة: «غير موصول» ليس أحمر"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
