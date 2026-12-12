"""البند 79: «تصدير تقرير للدعم» في «سجل النشاط»: ZIP للمدير فقط، فيه الأقسام، ولا أسرار فيه."""
import io, json, os, re, subprocess, sys, tempfile, zipfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, __version__
from homenas.core import connect, Paths
from homenas.support import redact
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
SECRET = "S3cr3t-Planted-79xyz"   # تجريبي: يجب ألا يظهر في التقرير
cfg = {"secret_key": "app-secret-key-79-planted", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm in (("baba", 1), ("sara", 0)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES (?,?,?,'x')", (n, generate_password_hash("p"), adm))
for d in (f"wifi psk={SECRET}", f'{{"password": "{SECRET}", "ok": true}}', f"token: {SECRET}", f"key={SECRET}",
          f"Authorization: Bearer {SECRET}", "hash pbkdf2:sha256:600000$abc$" + SECRET):
    db.execute("INSERT INTO logs(ts,username,ip,action,detail) VALUES ('2026-12-02','baba','1.2.3.4','اختبار',?)", (d,))
db.commit()
def login(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c
baba, sara = login(1), login(2)
r = baba.get("/api/admin/support-report")
cd = r.headers.get("Content-Disposition", "")
res.append(ok(r.status_code == 200 and r.mimetype == "application/zip" and f"HOME-ANAB-report-{__version__}-" in cd and cd.endswith('.zip"'),
              f"المدير ينزّل ZIP باسم HOME-ANAB-report-<الإصدار>-<التاريخ>.zip ← {cd}"))
z = zipfile.ZipFile(io.BytesIO(r.data)); names = set(z.namelist())
need = {"00-README.txt", "system.txt", "activity-log.txt", "update-status.json", "diag-network.json", "diag-gamepad.json",
        "diag-hardware.json", "diag-audio.json", "journal-warnings.txt", "kernel.txt", "update-log.txt"}
res.append(ok(need <= names, f"الأقسام كلها موجودة ({len(names)} ملفاً)" + ("" if need <= names else f" ناقص: {need - names}")))
allt = "\n".join(z.read(n).decode() for n in names)
res.append(ok(f"version: {__version__}" in allt and "اختبار" in z.read("activity-log.txt").decode() and "hostname:" in allt,
              "فيه الإصدار واسم الجهاز وسجل النشاط"))
res.append(ok(SECRET not in allt and "app-secret-key-79-planted" not in allt and "pbkdf2:" not in allt,
              "لا يحتوي السر المزروع (psk، password، token، key=، Bearer، بصمة كلمة المرور) ولا secret_key"))
res.append(ok("كلمات سر" in z.read("00-README.txt").decode(), "أول التقرير يقول ما فيه"))
res.append(ok(len(r.data) < 5_000_000, f"الحجم صغير ← {len(r.data)} بايت"))
res.append(ok(sara.get("/api/admin/support-report").status_code in (401, 403) and app.test_client().get("/api/admin/support-report").status_code in (401, 403),
              "غير المدير وبلا دخول ← يُرفض"))
res.append(ok(db.execute("SELECT COUNT(*) FROM logs WHERE action='تصدير تقرير للدعم'").fetchone()[0] == 1, "التصدير يُكتب في سجل النشاط"))
# الفلتر لا يمسّ النصوص العادية
keep = 'key pressed 44 · "connected": true · Link is Up - 1Gbps · signature: ok'
res.append(ok(redact(keep) == keep, "الفلتر لا يغيّر النصوص العادية"))
# الأمر في hsef-extras
o = subprocess.run([sys.executable, str(APP / "appliance/hsef-extras"), "support-report"], capture_output=True, text=True,
                   env={**os.environ, "HSEF_EXTRAS_FAKE": "1"})
d = json.loads(o.stdout or "{}")
src = (APP / "appliance/hsef-extras").read_text().split("def support_report", 1)[1].split("\ndef ", 1)[0]
res.append(ok(o.returncode == 0 and {"journal-warnings", "net-diag", "hw-diag"} <= set(d)
              and not re.search(r"config\.json|network\.json|wpa_supplicant/|WIFI_CONF|hsef-wifi\.conf|EMERG_FILE", src.split('"""', 2)[2]),
              "hsef-extras support-report يرجع JSON ولا يقرأ ملفات الإعدادات أو الأسرار"))
js = (APP / "static/js/apps/system.js").read_text()
res.append(ok("/api/admin/support-report" in js and "ولا يحتوي كلمات سر أو ملفات" in js, "زر «تصدير تقرير للدعم» وجملة الخصوصية في «سجل النشاط»"))
print(f"{sum(res)}/{len(res)} نجح")
