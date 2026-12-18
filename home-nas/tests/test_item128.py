"""البند 128: سؤال «المحتوى الإسلامي» في المثبّت يضبط خيار البند 120 نفسه (بلا منطق ثانٍ)."""
import json, os, re, subprocess, sys, tempfile, shutil
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
ins = (APP / "installer/hsef-installer").read_text()
ui = (APP / "installer/ui/app.js").read_text()
res.append(ok('"islamic": d.get("islamic") is not False' in ins, "المثبّت يقرأ الجواب والافتراضي نعم"))
res.append(ok(re.search(r'"islamic": cfg\.get\("islamic", True\)', ins), "الجواب يُكتب في install.json (مسار اسم الجهاز واللغة نفسه)"))
res.append(ok("islamic }" in ui and 'data-islamic' in ui and "let islamic = true" in ui, "الواجهة: خانة مفعّلة افتراضياً وتُرسل مع طلب التنصيب"))
if shutil.which("node"):
    res.append(ok(subprocess.run(["node", "--check", str(APP / "installer/ui/app.js")]).returncode == 0, "app.js سليم"))
for l in ("ar", "en", "fr", "tr", "nl"):
    blk = ui.split("\n    %s: {\n" % l)[1].split("\n    }")[0]
    res.append(ok(re.search(r'\bisl: "[^"]{8,}", isl_p: "[^"]{30,}"', blk), "السؤال وشرحه بلغة " + l))
res.append(ok("PKGS" not in subprocess.run(["git", "diff", "HEAD~0", "--stat"], capture_output=True, text=True).stdout, "لا حزم جديدة"))
rescue = (APP / "installer/hsef_rescue.py").read_text() + (APP / "installer/ui/rescue.js").read_text()
res.append(ok("islamic" not in rescue, "وضع الإنقاذ لا يتأثر"))

from homenas import create_app, install_islamic
from homenas.core import connect, Paths, set_setting, islamic_on
def mk(data):
    T = Path(tempfile.mkdtemp()); f = T / "install.json"
    if data is not None: f.write_text(json.dumps(data))
    os.environ["HSEF_INSTALL_JSON"] = str(f)
    cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
    return cfg, f
def val(cfg):
    return (connect(Paths(cfg["data_dir"]).db).execute("SELECT value FROM settings WHERE key='islamic_content'").fetchone() or [None])[0]
for d, name in ((None, "بلا install.json"), ({"lang": "fr"}, "جهاز قديم بلا حقل"), ({"islamic": True}, "نعم")):
    cfg, f = mk(d); app = create_app(cfg, start_indexer=False)
    with app.app_context(): on = islamic_on()
    res.append(ok(on and val(cfg) is None, name + ": يبقى المحتوى ظاهراً ولا يُكتب شيء"))
cfg, f = mk({"lang": "fr", "islamic": False}); app = create_app(cfg, start_indexer=False)
with app.app_context(): res.append(ok(not islamic_on() and val(cfg) == "0", "لا: الخيار نفسه (islamic_content) يصير 0 من أول إقلاع"))
c = app.test_client(); db = connect(Paths(cfg["data_dir"]).db)
from werkzeug.security import generate_password_hash
db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,created_at) VALUES ('baba',?,1,'adult','x')", (generate_password_hash("p"),)); db.commit()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]; s["tv_uid"] = 1
from homenas import tv as tvm
with app.test_request_context():
    st = tvm.tv_settings()
res.append(ok(st["islamic"] is False and st["prayer"] is False and st["adhan"]["on"] is False, "التلفاز: بلا صلاة ولا أذان"))
home = c.get("/api/tv/home").get_json()
res.append(ok(home["prayer"] is None, "الرئيسية بلا مواقيت"))
# المدير يغيّره لاحقاً ويبقى اختياره عند إعادة التشغيل
res.append(ok(c.post("/api/admin/tv/settings", json={"islamic": True}).status_code == 200, "المدير يشغّله من لوحة التحكم"))
app2 = create_app(cfg, start_indexer=False)
with app2.app_context(): res.append(ok(islamic_on() and val(cfg) == "1", "إعادة التشغيل لا تعيد الإطفاء فوق اختيار المدير"))
res.append(ok(install_islamic() is False, "الدالة تقرأ جواب المثبّت"))
n = sum(1 for r in res if r)
print(f"{n}/{len(res)} نجح"); sys.exit(0 if n == len(res) else 1)
