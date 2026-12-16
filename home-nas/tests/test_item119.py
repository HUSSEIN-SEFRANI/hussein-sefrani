"""البند 119: وضع «إنقاذ» في فلاشة التنصيب: القائمتان، القراءة فقط، التأكيد المكتوب، كلمة المدير بخوارزمية النظام، والمحلية فقط."""
import importlib.machinery, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, threading, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp())
MNT, OUT = T / "mnt", T / "out"
os.environ.update(HSEF_INSTALLER_FAKE="1", HSEF_RESCUE="1", HSEF_RESCUE_MNT=str(MNT), HSEF_RESCUE_OUT=str(OUT),
                  HSEF_RESCUE_LOG=str(T / "log"), HSEF_INSTALLER_UI=str(APP / "installer/ui"))
os.environ["HSEF_RESCUE_FAKE_USB"] = json.dumps([
    {"disk": "/dev/sdx", "model": "USB", "size": 64e9, "part": "/dev/sdx1", "fs": "exfat", "label": "BK", "whole": False},
    {"disk": "/dev/sdy", "model": "NEW", "size": 32e9, "part": "/dev/sdy", "fs": "", "label": "", "whole": True}])

# ---- 1) قائمتا الإقلاع والسكربتات
b = (APP / "installer/build-installer-iso.sh").read_text()
res.append(ok(subprocess.run(["bash", "-n", str(APP / "installer/build-installer-iso.sh")]).returncode == 0, "bash -n للبناء سليم"))
res.append(ok(re.search(r"menuentry 'Rescue HOME ANAB[^']*' \{\n\s+linux /live/vmlinuz \$RESCUE_ARGS", b), "خيار الإنقاذ في قائمة GRUB (UEFI)"))
res.append(ok(re.search(r"label rescue\n.*Rescue HOME ANAB.*\n\s+kernel /live/vmlinuz\n\s+append initrd=/live/initrd.img \$RESCUE_ARGS", b), "خيار الإنقاذ في isolinux (BIOS)"))
res.append(ok('RESCUE_ARGS="$ARGS hsef_rescue"' in b and "hsef_installer" in b.split("RESCUE_ARGS=")[0].split("ARGS=")[1], "معامل الإقلاع hsef_rescue فوق hsef_installer (خدمات النظام تبقى مطفأة)"))
res.append(ok("exfatprogs" in b.split("log \"HOME ANAB\"")[0] and "hsef_rescue.py" in b, "exfatprogs في الصورة الحية فقط (smartmontools موجود أصلاً من PKGS)"))
ps = (APP / "appliance/install.sh").read_text()
res.append(ok(subprocess.run(["git", "diff", "--quiet", "HEAD~0", "--", "home-nas/appliance/install.sh"], cwd=APP.parent).returncode == 0, "PKGS الجهاز لم تتغيّر"))
res.append(ok(subprocess.run(["node", "--check", str(APP / "installer/ui/rescue.js")]).returncode == 0 if shutil.which("node") else True, "rescue.js سليم"))
res.append(ok("rescue.js" in (APP / "installer/ui/index.html").read_text(), "الصفحة تحمّل rescue.js"))

# ---- 2) قرص وهمي: نظام HOME ANAB حقيقي الشكل (قاعدة بيانات بمدير)
from homenas import create_app
from homenas.core import connect, Paths
from homenas.system import check_password_strength
from werkzeug.security import generate_password_hash
data = MNT / "srv/homenas/data"
(MNT / "etc/homenas").mkdir(parents=True)
(MNT / "etc/homenas/config.json").write_text(json.dumps({"data_dir": "/srv/homenas/data"}))
(MNT / "etc/homenas/install.json").write_text(json.dumps({"version": "2.1.9", "installed": "2026-12-01 10:00"}))
cfg = {"secret_key": "t", "data_dir": str(data), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm in (("baba", 1), ("sara", 0), ("mama", 1)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES (?,?,?,'x')", (n, generate_password_hash("old123"), adm))
db.commit(); db.close()
for u in ("baba", "sara"):
    (data / "homes" / u).mkdir(parents=True, exist_ok=True); (data / "homes" / u / "a.txt").write_text("x")
(data / "shares/Photos").mkdir(parents=True, exist_ok=True)

hr = importlib.machinery.SourceFileLoader("hsef_installer_mod", str(APP / "installer/hsef-installer")).load_module()
R = hr.hsef_rescue
H = lambda m, p, d=None: R.handle(m, p, d or {})
def waitjob():
    import time
    for _ in range(100):
        if not R.job["running"]: return dict(R.job)
        time.sleep(0.05)
    return dict(R.job)

c, s = H("GET", "/api/rescue/scan")
res.append(ok(c == 200 and s["systems"][0]["dev"] == "/dev/sda3", "يعثر على قرص HOME ANAB"))
c, i = H("POST", "/api/rescue/mount", {"dev": "/dev/sda3"})
res.append(ok(c == 200 and i["version"] == "2.1.9" and i["ro"] is True, "يعرض الإصدار ويركّب للقراءة فقط"))
res.append(ok({"homes/baba", "homes/sara", "shares/Photos", "@system"} <= {f["id"] for f in i["folders"]}, "مجلدات الأشخاص والمشتركة من data_dir في config.json"))
res.append(ok(any(x[:3] == ["mount", "-o", "ro,noload"] for x in R.CALLS), "التركيب للقراءة فقط (ro,noload)"))
c, e = H("POST", "/api/rescue/mount", {"dev": "/dev/evil"})
res.append(ok(c == 400 and e["error"] == "bad dev", "لا يركّب قرصاً خارج قائمة HOME ANAB"))
res.append(ok(not any("remount,rw" in " ".join(x) for x in R.CALLS), "لم يُركَّب شيء للكتابة بعد"))

# ---- 3) كلمة المدير
c, a = H("GET", "/api/rescue/admins")
ids = {x["username"]: x["id"] for x in a["admins"]}
res.append(ok(set(ids) == {"baba", "mama"}, "حسابات المدراء فقط (بلا الأطفال)"))
def hashof(u):
    d = connect(Paths(cfg["data_dir"]).db); h = d.execute("SELECT password_hash FROM users WHERE username=?", (u,)).fetchone()[0]; d.close(); return h
h0 = hashof("baba"); n0 = len(R.CALLS)
c, e = H("POST", "/api/rescue/password", {"id": ids["baba"], "password": "new-pass-9", "confirm": ""})
res.append(ok(c == 400 and e["error"] == "confirm" and hashof("baba") == h0 and not any("remount" in " ".join(x) for x in R.CALLS[n0:]), "بلا تأكيد مكتوب: رفض ولا كتابة ولا إعادة تركيب"))
c, e = H("POST", "/api/rescue/password", {"id": ids["baba"], "password": "12345", "confirm": "123"})
res.append(ok(c == 400 and e["error"] == "weak" and hashof("baba") == h0, "كلمة ضعيفة (أقل من 6) تُرفض"))
c, e = H("POST", "/api/rescue/password", {"id": 2, "password": "new-pass-9", "confirm": "123"})
res.append(ok(c == 400 and e["error"] == "bad user", "غير المدير (sara) لا تُغيَّر"))
# القاعدة نفسها قاعدة النظام
agree = True
with app.test_request_context():
    for pw in ("", "12345", "123456", "abcdef", "ك" * 6):
        try: check_password_strength(pw); sysok = True
        except Exception: sysok = False
        agree &= (sysok == R.pw_ok(pw))
res.append(ok(agree, "قوة الكلمة تطابق check_password_strength للنظام"))
n0 = len(R.CALLS)
c, r = H("POST", "/api/rescue/password", {"id": ids["baba"], "password": "new-pass-9", "confirm": "123"})
calls = [" ".join(x) for x in R.CALLS[n0:]]
rw = [k for k, x in enumerate(calls) if "remount,rw" in x]; ro = [k for k, x in enumerate(calls) if "remount,ro" in x]
res.append(ok(c == 200 and rw and ro and rw[0] < ro[-1] and R.cur["ro"] is True, "يُركَّب للكتابة عند التأكيد فقط ثم يعود للقراءة فقط"))
cl = app.test_client()
bad = cl.post("/login", data={"username": "baba", "password": "old123"}, follow_redirects=False)
good = app.test_client().post("/login", data={"username": "baba", "password": "new-pass-9"}, follow_redirects=False)
res.append(ok(hashof("baba") != h0 and hashof("baba").startswith(hashof("mama")[:7]) and good.status_code == 302 and bad.status_code != 302,
              "الكلمة الجديدة تدخل عبر create_app والقديمة لا (نفس خوارزمية werkzeug)"))
d = connect(Paths(cfg["data_dir"]).db)
lg = d.execute("SELECT username, ip, action FROM logs WHERE ip='rescue' ORDER BY id DESC LIMIT 1").fetchone(); d.close()
res.append(ok(lg and lg[0] == "baba" and lg[1] == "rescue", "سطر في سجل النشاط"))
res.append(ok(hashof("mama") != "" and app.test_client().post("/login", data={"username": "mama", "password": "old123"}).status_code == 302, "مدير آخر لم يتغيّر"))

# ---- 4) نسخ الملفات
n0 = len(R.CALLS)
def cp(**k): return H("POST", "/api/rescue/copy", k)
c, e = cp(folders=["../../etc"], part="/dev/sdx1", format=False, confirm="")
res.append(ok(c == 400 and e["error"] == "bad folder", "مجلد خارج القائمة (../) يُرفض"))
c, e = cp(folders=["homes/baba"], part="/dev/sda3", format=False, confirm="")
res.append(ok(c == 400 and e["error"] == "bad target", "الوجهة ليست قرص USB معروفاً (قرص النظام مرفوض)"))
c, e = cp(folders=["homes/baba"], part="/dev/sdy", format=False, confirm="")
res.append(ok(c == 400 and e["error"] == "confirm", "قرص بلا أقسام لا يُستعمل بلا تأكيد التهيئة"))
c, e = cp(folders=["homes/baba"], part="/dev/sdx1", format=True, confirm="yes")
res.append(ok(c == 400 and e["error"] == "confirm" and not any(x[0].startswith("mkfs") or x[0] == "parted" for x in R.CALLS[n0:]), "التهيئة بلا تأكيد 123 مرفوضة ولا مسح"))
c, e = cp(folders=["homes/baba", "@system"], part="/dev/sdx1", format=False, confirm="")
j = waitjob()
cs = R.CALLS[n0:]
res.append(ok(c == 200 and j["error"] is None and j["result"]["dest"].startswith("HOME-ANAB-rescue-"), "نسخ إلى قسم USB موجود بلا تهيئة"))
res.append(ok(not any(x[0].startswith("mkfs") or x[0] in ("parted", "wipefs", "sgdisk") for x in cs), "لا مسح ولا تهيئة في النسخ العادي"))
rs = [x for x in cs if x[0] == "rsync"]
res.append(ok(len(rs) == 2 and all(x[-2].startswith(str(data)) for x in rs) and any("--exclude=/cache/" in x for x in rs), "rsync من مجلدات القرص المركّب (مع استثناء الكاش)"))
res.append(ok(any(x[:2] == ["umount", str(OUT)] for x in cs), "فكّ تركيب الوجهة بعد النسخ"))
n0 = len(R.CALLS)
c, e = cp(folders=["homes/sara"], part="/dev/sdy", format=True, confirm="123"); j = waitjob()
cs = R.CALLS[n0:]
res.append(ok(c == 200 and any(x[0] == "parted" for x in cs) and any(x[0].startswith("mkfs") for x in cs), "التهيئة (قرص جديد) بعد 123 فقط"))
c, e = H("POST", "/api/rescue/boot", {"confirm": ""})
res.append(ok(c == 400 and e["error"] == "confirm", "إصلاح الإقلاع بتأكيد"))

# ---- 5) فحص القرص
sm = R.parse_smart("SMART overall-health self-assessment test result: PASSED\n  5 Reallocated_Sector_Ct   0x0033   100   100   010    Pre-fail  Always       -       0\n194 Temperature_Celsius     0x0022   030   040   000    Old_age   Always       -       30\n")
sb = R.parse_smart("SMART overall-health self-assessment test result: PASSED\n  5 Reallocated_Sector_Ct   0x0033   100   100   010    Pre-fail  Always       -       12\n")
sf = R.parse_smart("SMART overall-health self-assessment test result: FAILED!\n")
res.append(ok(sm["health"] == "ok" and sm["temp"] == 30 and sb["health"] == "warn" and sf["health"] == "bad", "قراءة SMART: سليم/تحذير/فاشل"))
res.append(ok(R.fsck_cmd("/dev/x", False)[1] == "-fn" and R.fsck_cmd("/dev/x", True)[1] == "-fp", "الفحص -n للقراءة فقط والإصلاح -p"))
if shutil.which("e2fsck") and shutil.which("mke2fs"):
    img = T / "disk.img"; subprocess.run(["mke2fs", "-q", "-t", "ext4", "-L", "hsef-root", "-F", str(img), "8M"], check=True)
    r = subprocess.run(R.fsck_cmd(str(img), False), capture_output=True, text=True)
    res.append(ok(r.returncode == 0, "e2fsck -fn على قرص ext4 حقيقي (صورة) يمرّ"))
c, e = H("POST", "/api/rescue/fsck", {"repair": True, "confirm": ""})
res.append(ok(c == 400 and e["error"] == "confirm", "الإصلاح بتأكيد مكتوب"))
c, e = H("POST", "/api/rescue/fsck", {"repair": False}); j = waitjob()
res.append(ok(c == 200 and j["result"]["state"] == "clean", "فحص القراءة فقط لا يحتاج تأكيداً"))
c, e = H("POST", "/api/rescue/smart", {}); j = waitjob()
res.append(ok(c == 200 and j["error"] is None, "فحص SMART يعمل"))

# ---- 6) محلي فقط
srv_src = (APP / "installer/hsef-installer").read_text()
res.append(ok('ThreadingHTTPServer(("127.0.0.1", port), H)' in srv_src and "0.0.0.0" not in srv_src and "0.0.0.0" not in (APP / "installer/hsef_rescue.py").read_text(), "الخدمة تستمع على 127.0.0.1 فقط"))
res.append(ok(re.search(r"if not RESCUE:\n\s+threading.Thread\(target=wired_up", srv_src) is not None, "لا تُشغَّل الشبكة في الإنقاذ"))
srv = ThreadingHTTPServer(("127.0.0.1", 0), hr.H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
def get(path, host=None):
    rq = urllib.request.Request(f"http://127.0.0.1:{port}{path}", headers={"Host": host} if host else {})
    try:
        with urllib.request.urlopen(rq, timeout=5) as r: return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e: return e.code, {}
def post(path, d):
    rq = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(d).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(rq, timeout=5) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
st = get("/api/state")[1]
res.append(ok(st.get("mode") == "rescue", "حالة الخدمة mode=rescue"))
res.append(ok(get("/api/rescue/scan")[0] == 200 and get("/api/rescue/scan", "evil.example")[0] == 403, "طلب بعنوان غير محلي يُرفض (403)"))
res.append(ok(post("/api/install", {"disk": "/dev/sda"}) == 403 and get("/api/net")[0] == 403 and get("/api/disks")[0] == 403, "لا تنصيب ولا شبكة ولا قائمة أقراص في الإنقاذ"))
srv.shutdown()
out = subprocess.run([sys.executable, "-c", "import importlib.machinery as m;h=m.SourceFileLoader('x',r'%s').load_module();print(h.state['mode'])" % (APP / "installer/hsef-installer")],
                     capture_output=True, text=True, env={**os.environ, "HSEF_RESCUE": "0"}).stdout.strip()
res.append(ok(out == "install", "بلا الخيار: وضع التنصيب العادي كما كان"))

# ---- 7) السجل
cl = (APP / "CHANGELOG.md").read_text()
# السطر يبقى في السجل بعد الإصدار (يتحول عنوانه من «قيد التحضير» إلى رقم الإصدار)، فنبحث في كل الأقسام
line = [x for x in cl.splitlines() if x.startswith("- ") and "إنقاذ" in x]
res.append(ok(line and len(line[0]) <= 220, "سطر CHANGELOG قصير يذكر الإنقاذ"))
n = sum(res); print(f"{n}/{len(res)} نجح"); sys.exit(0 if n == len(res) else 1)
