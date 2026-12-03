"""البند 81: المساعدة عن بعد: مفتاح الدعوة من المدير فقط وعبر stdin، والرمز، و«(دعم عن بعد)» في السجل، والإنهاء والانتهاء وحدها."""
import json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app
from homenas import remote_support as rs
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

KEY = "tskey-auth-kPLANTED81-Zz9yX8wV7uT6sR5qP4"   # تجريبي: يجب ألا يظهر في أي سجل
EXTRAS = str(APP / "appliance/hsef-extras")
calls = []
def fake_helper(*args, input=None, timeout=300):
    calls.append({"argv": list(args), "stdin": input})
    r = subprocess.run([sys.executable, EXTRAS, *args], capture_output=True, text=True, input=input,
                       env={**os.environ, "HSEF_EXTRAS_FAKE": "1"})
    return r.returncode == 0, (r.stdout if r.returncode == 0 else (r.stderr or r.stdout)).strip()
rs.helper = fake_helper
rs.available = lambda: True
Path("/tmp/hsef-support-fake.json").unlink(missing_ok=True)

T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "k81", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm in (("baba", 1), ("sara", 0)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,api_token) VALUES (?,?,?,'x',?)",
               (n, generate_password_hash("p"), adm, f"apitoken-{n}-0123456789"))
db.commit()
def login(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c
baba, sara, anon = login(1), login(2), app.test_client()
def wait_on(t=10):
    for _ in range(t * 10):
        st = baba.get("/api/support").get_json()
        if st.get("state") != "starting":
            return st
        time.sleep(0.1)
    return st

# البدء: المدير فقط، والمفتاح صحيح الشكل
res.append(ok(sara.post("/api/support/start", json={"key": KEY}).status_code == 403
              and anon.post("/api/support/start", json={"key": KEY}).status_code == 401
              and not calls, "غير المدير وبلا دخول ← لا يبدأ شيء"))
r = baba.post("/api/support/start", json={"key": "hello"})
res.append(ok(r.status_code == 400 and "tskey-" in r.get_json()["error"] and not calls, "مفتاح بشكل خاطئ ← رسالة بالعربي، ولا يصل إلى root"))
r = baba.post("/api/support/start", json={"key": KEY[:20] + "\n " + KEY[20:]})   # لصق من الواتساب بسطر جديد
st = wait_on()
res.append(ok(r.status_code == 200 and st.get("active") and st.get("state") == "on" and re.fullmatch(r"\d{6}", st.get("code") or "")
              and st.get("address") == "100.90.1.2" and 7100 < st["remaining"] <= 7200,
              f"المدير يبدأ ← جلسة مفتوحة، رمز 6 أرقام، العنوان، ساعتان ← {st.get('code')} {st.get('address')}"))
start = [c for c in calls if c["argv"][:1] == ["support-start"]]
res.append(ok(start and start[0]["argv"] == ["support-start", "7200"] and KEY in (start[0]["stdin"] or ""),
              "المفتاح يصل إلى hsef-extras عبر stdin، لا في الأوامر"))
res.append(ok(baba.post("/api/support/start", json={"key": KEY}).status_code == 409, "جلسة ثانية أثناء الأولى ← تُرفض"))

# الدخول بالرمز
code = st["code"]
res.append(ok(anon.get("/support").status_code == 200 and "/support" in anon.get("/login").get_data(as_text=True),
              "صفحة الرمز تعمل، ورابطها يظهر في صفحة الدخول أثناء الجلسة"))
for _ in range(5):
    anon.post("/support", data={"code": "000000" if code != "000000" else "111111"})
code2 = baba.get("/api/support").get_json()["code"]
res.append(ok(code2 != code and anon.get("/api/me").status_code == 401, "5 رموز خاطئة ← الرمز يتغيّر، ولا دخول"))
helper_c = app.test_client()
r = helper_c.post("/support", data={"code": " ".join(code2[:3]) + code2[3:]})   # بمسافات أو أرقام عربية
me = helper_c.get("/api/me").get_json()
res.append(ok(r.status_code == 302 and me.get("username") == "baba" and me.get("api_token") is None,
              "الرمز الصحيح ← يدخل بحساب المدير الذي بدأ الجلسة، ولا يرى رمز API"))
res.append(ok(helper_c.get("/api/admin/users").status_code == 200 and helper_c.get("/api/files/roots").status_code == 200,
              "جلسة الدعم ترى كل شيء (قرار صاحب المشروع)"))
helper_c.get("/api/admin/support-report")
res.append(ok(helper_c.post("/api/support/start", json={"key": KEY}).status_code == 403
              and helper_c.post("/api/me/token").status_code == 403, "من جلسة الدعم: لا جلسة جديدة ولا رمز API جديد"))
logs = [tuple(x) for x in db.execute("SELECT action, detail FROM logs")]
res.append(ok(("دخول الدعم عن بعد (دعم عن بعد)",) in [(a,) for a, _ in logs] and ("تصدير تقرير للدعم (دعم عن بعد)",) in [(a,) for a, _ in logs]
              and ("تصدير تقرير للدعم",) not in [(a,) for a, _ in logs], "ما يفعله الدعم يُكتب في السجل مع «(دعم عن بعد)»"))
res.append(ok(baba.get("/api/me").get_json().get("api_token") == "apitoken-baba-0123456789", "جلسة الصديق العادية كما هي"))

# الإنهاء بالزر
baba.post("/api/support/stop")
res.append(ok(helper_c.get("/api/me").status_code == 401 and not baba.get("/api/support").get_json()["active"]
              and any(c["argv"] == ["support-stop"] for c in calls) and not Path("/tmp/hsef-support-fake.json").exists()
              and anon.get("/support").status_code == 403, "«إنهاء» ← support-stop، وجلسة الدعم تبطل فوراً، وصفحة الرمز مغلقة"))

# الانتهاء وحدها
rs.DURATION = 2
n0 = sum(c["argv"] == ["support-stop"] for c in calls)
baba.post("/api/support/start", json={"key": KEY}); st = wait_on()
h2 = app.test_client(); h2.post("/support", data={"code": st["code"]})
alive = h2.get("/api/me").status_code == 200
time.sleep(3.5)
res.append(ok(alive and h2.get("/api/me").status_code == 401 and not baba.get("/api/support").get_json()["active"]
              and sum(c["argv"] == ["support-stop"] for c in calls) > n0
              and db.execute("SELECT COUNT(*) FROM logs WHERE action='انتهت جلسة المساعدة عن بعد' AND detail LIKE 'انتهت المدة%'").fetchone()[0] == 1,
              "بعد المدة ← تُغلق وحدها (support-stop) وتبطل جلسة الدعم، وتُكتب في السجل"))

# المفتاح لا يظهر في أي سجل
dump = json.dumps([tuple(x) for x in db.execute("SELECT * FROM logs")] + [tuple(x) for x in db.execute("SELECT * FROM settings")], ensure_ascii=False)
argv = json.dumps([c["argv"] for c in calls])
res.append(ok(KEY not in dump and "PLANTED81" not in dump and "PLANTED81" not in argv, "المفتاح ليس في سجل النشاط ولا في الإعدادات ولا في الأوامر"))

# hsef-extras نفسه
o = subprocess.run([sys.executable, EXTRAS, "support-start"], input="not-a-key", capture_output=True, text=True, env={**os.environ, "HSEF_EXTRAS_FAKE": "1"})
src = (APP / "appliance/hsef-extras").read_text()
body = src.split("def support_start", 1)[1].split("\ndef ", 1)[0]
exec(src.split("def sup_scrub", 1)[1].split("\ndef ", 1)[0].join(["def sup_scrub", ""]), g := {})
res.append(ok(o.returncode != 0 and "--state=mem:" in body and "--tun=userspace-networking" in body and "--socket={SUP_SOCK}" in body
              and 'Path("/run/hsef-support")' in src and "keyf.unlink" in body and '"--http=80"' in body and "--on-active" in body
              and "tskey-***" in g["sup_scrub"](f"error: {KEY} invalid"),
              "hsef-extras: مفتاح خاطئ يُرفض، وtailscaled ثانٍ بحالة في الذاكرة ومقبس في /run، والمفتاح يُحذف، ولا يظهر في الأخطاء"))
stop_src = src.split("def support_stop", 1)[1].split("\ndef ", 1)[0]
res.append(ok('sup_ts("logout"' in stop_src and '["tailscale", "logout"]' not in stop_src and "rmtree(SUP_DIR" in stop_src,
              "الإنهاء يخرج من حساب صاحب المشروع فقط (مقبس الدعم)، ولا يمس Tailscale العائلة"))
js = (APP / "static/js/apps/system.js").read_text() + (APP / "static/js/desktop.js").read_text()
res.append(ok("async support(sc)" in js and "/api/support/start" in js and "support-bar" in js and "جلسة مساعدة مفتوحة الآن" in js,
              "قسم «مساعدة عن بُعد» وشريط الجلسة في لوحة التحكم"))
print(f"{sum(res)}/{len(res)} نجح")
