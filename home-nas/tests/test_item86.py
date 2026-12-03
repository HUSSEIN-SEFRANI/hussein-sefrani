"""البند 86: أذان افتراضي مع النظام (في الإيزو والتحديث): «صوت الأذان» لكل الصلوات و«أذان الفجر» للفجر.
ملف يرفعه المدير يحل محل الافتراضي، و«الرجوع للأذان الافتراضي» يحذف ملفه فيعود الافتراضي."""
import io, shutil, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
SND = APP / "static/sounds"
main_f, fajr_f = SND / "adhan-main.mp3", SND / "adhan-fajr.mp3"

# 1) الملفان مع النظام، صغيران، وبلا بيانات المصدر (ID3)
sizes = [f.stat().st_size if f.exists() else 0 for f in (main_f, fajr_f)]
res.append(ok(all(0 < s <= 1_500_000 for s in sizes), f"الملفان في static/sounds وحجم كل واحد ≤ 1.5 ميغا ← {sizes}"))
raw = b"".join(f.read_bytes() for f in (main_f, fajr_f) if f.exists())
res.append(ok(raw and not any(m in raw for m in (b"ID3", b"TAG", b"www.", b"http")), "بلا وسوم ID3 ولا أسماء أو روابط داخل الملفين"))
if shutil.which("ffprobe"):
    durs = []
    for f in (main_f, fajr_f):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True)
        durs.append(float(r.stdout.strip() or 0))
    res.append(ok(all(d > 120 for d in durs), f"ملفا صوت صالحان (المدة بالثواني) ← {[round(d) for d in durs]}"))

# 2) الخادم
import os
os.chdir(APP)
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('baba',?,1,'x')", (generate_password_hash("p"),)); db.commit()
u = db.execute("SELECT id, password_hash FROM users WHERE username='baba'").fetchone()
c = app.test_client()
with c.session_transaction() as s:
    s.update(uid=u["id"], pwv=u["password_hash"][-12:])

files = c.get("/api/admin/tv").get_json()["adhan_files"]
m, f = c.get("/api/tv/adhan/main"), c.get("/api/tv/adhan/fajr")
res.append(ok(files.get("main") and files.get("fajr") and files.get("custom") == {"main": False, "fajr": False}
              and m.status_code == 200 and m.data == main_f.read_bytes() and f.status_code == 200 and f.data == fajr_f.read_bytes(),
              "بلا ملف من المدير: الأذان والفجر يعملان بالملفين الافتراضيين"))

mine = b"ID3-test-adhan-from-admin" + b"\0" * 200
r = c.post("/api/admin/tv/adhan/main", data={"file": (io.BytesIO(mine), "adhan.mp3")}, content_type="multipart/form-data")
files2 = r.get_json()["files"]
m2, f2 = c.get("/api/tv/adhan/main"), c.get("/api/tv/adhan/fajr")
res.append(ok(r.status_code == 200 and files2["custom"] == {"main": True, "fajr": False} and m2.data == mine and f2.data == fajr_f.read_bytes(),
              "ملف المدير يحل محل «صوت الأذان»، والفجر يبقى على أذان الفجر الافتراضي"))

d = c.delete("/api/admin/tv/adhan/main").get_json()["files"]
m3 = c.get("/api/tv/adhan/main")
res.append(ok(d["custom"]["main"] is False and d["main"] and m3.data == main_f.read_bytes(), "«الرجوع للأذان الافتراضي» يحذف ملف المدير فيعود الافتراضي"))
res.append(ok(c.get("/api/tv/adhan/other").status_code == 404, "اسم غير معروف ← 404"))

# 3) الواجهة والتلفاز
js = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
tv = (APP / "static/js/tv.js").read_text(encoding="utf-8")
res.append(ok("files.custom" in js and "الرجوع للأذان الافتراضي" in js and "(اختياري)" not in js.split("adFiles")[1][:2000]
              and 't.key === "fajr" && a.files.fajr ? "/api/tv/adhan/fajr"' in tv,
              "لوحة التحكم: «الافتراضي» أو «ملفك» مع استماع ورفع ورجوع، والتلفاز يختار أذان الفجر للفجر"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
