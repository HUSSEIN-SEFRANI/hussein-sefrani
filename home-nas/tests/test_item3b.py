"""البند 3 (باب الطوارئ): إن ضاع مفتاحا التوقيع معاً، يضيف المدير على جهازه مفتاحاً عاماً جديداً بـ«مفتاح الأمان».
- hsef-extras: مفتاح الأمان يُحفظ مشفّراً (PBKDF2) في ملف 0600، وتغييره يحتاج القديم، و5 محاولات خاطئة في الساعة ثم قفل،
  والمفتاح العام الجديد يجب أن يكون نقطة صحيحة، ويُقبل بعدها في التحقق من التوقيع، والإزالة تلغيه.
- الخادم: الحفظ يحتاج كلمة مرور الحساب والمفتاح مرتين وتلميحاً لا يكشفه، والإضافة تحتاج «123»، وكل شيء في سجل النشاط.
مفتاح أمان صاحب المشروع لا يكون في أي ملف من المستودع: هنا مفتاح تجريبي فقط.
منذ البند 77 المفتاح الجديد يجب أن يكون موقّعاً بمفتاح مدمج: هنا مفتاح «رسمي» تجريبي في HSEF_UPDATE_KEYS."""
import base64, importlib.machinery, importlib.util, json, os, stat, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp()); EF = T / "update-emergency.json"
EXTRAS = APP / "appliance/hsef-extras"
ENV = {**os.environ, "HSEF_EXTRAS_FAKE": "1", "HSEF_EMERG_FILE": str(EF)}   # HSEF_UPDATE_KEYS يُضاف بعد صنع المفتاح الرسمي التجريبي
PW = "test-SECURITY-key-1"   # تجريبي


def cli(cmd, payload=None):
    r = subprocess.run([sys.executable, str(EXTRAS), cmd], input=json.dumps(payload) if payload is not None else "",
                       capture_output=True, text=True, env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


def genkey(name):
    pem = T / f"{name}.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(pem)], check=True, capture_output=True)
    der = subprocess.run(["openssl", "pkey", "-in", str(pem), "-pubout", "-outform", "DER"], check=True, capture_output=True).stdout
    return pem, der[-32:].hex()


# 1) الحفظ
rc, out = cli("update-emergency-status")
res.append(ok(rc == 0 and json.loads(out)["set"] is False, "قبل الحفظ: «غير محفوظ»"))
rc1, out1 = cli("update-emergency-set", {"new": "short", "hint": "x"})
rc2, out2 = cli("update-emergency-set", {"new": PW, "hint": "تلميح تجريبي"})
raw = EF.read_text()
res.append(ok(rc1 != 0 and rc2 == 0 and stat.S_IMODE(EF.stat().st_mode) == 0o600 and PW not in raw and '"iter": 600000' in raw and "تلميح تجريبي" in json.loads(raw)["hint"],
              "مفتاح الأمان (8 أحرف على الأقل) يُحفظ مشفّراً بـ PBKDF2 (600000) في ملف 0600، ولا يظهر نصه في الملف"))
rc3, _ = cli("update-emergency-set", {"new": "another-key-2", "hint": "", "old": "wrong-old-key"})
rc4, _ = cli("update-emergency-set", {"new": PW, "hint": "تلميح تجريبي", "old": PW})
res.append(ok(rc3 != 0 and rc4 == 0, "تغيير مفتاح الأمان يحتاج القديم الصحيح"))

# 2) إضافة مفتاح عام جديد ← يُقبل في التحقق من التوقيع
loader = importlib.machinery.SourceFileLoader("hx3b", str(EXTRAS)); spec = importlib.util.spec_from_loader("hx3b", loader)
off_pem, off_pub = genkey("official"); ENV["HSEF_UPDATE_KEYS"] = off_pub
os.environ.update(HSEF_EXTRAS_FAKE="1", HSEF_EMERG_FILE=str(EF), HSEF_UPDATE_KEYS=off_pub); hx = importlib.util.module_from_spec(spec); loader.exec_module(hx)
pem, pub = genkey("emerg")
(T / "nk").write_bytes(hx.newkey_message(pub))
subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(off_pem), "-rawin", "-in", str(T / "nk"), "-out", str(T / "nks")], check=True)
LINE = f"ANABKEY1:{pub}:{base64.b64encode((T / 'nks').read_bytes()).decode()}"   # البند 77: السطر الموقّع
d = {"version": "2.0.5", "file": "hsef-app-2.0.5.tar.gz", "sha256": "ab" * 32}
(T / "m").write_bytes(hx.sig_message(d["version"], d["file"], d["sha256"]))
subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(pem), "-rawin", "-in", str(T / "m"), "-out", str(T / "s")], check=True)
signed = d | {"sig": base64.b64encode((T / "s").read_bytes()).decode()}
before = hx.sig_state(signed)
rc_bad, out_bad = cli("update-key-add", {"password": PW, "key": "ff" * 32, "by": "baba"})
rc_add, out_add = cli("update-key-add", {"password": PW, "key": LINE, "by": "baba"})
rc_dup, _ = cli("update-key-add", {"password": PW, "key": LINE, "by": "baba"})
after = hx.sig_state(signed)
st = json.loads(cli("update-emergency-status")[1])
res.append(ok(before == "bad" and rc_bad != 0 and "not a valid public key" in out_bad and rc_add == 0 and rc_dup != 0 and after == "ok"
              and st["keys"][0]["key"] == pub and st["keys"][0]["by"] == "baba",
              f"مفتاح عام صحيح يُضاف فيقبل الجهاز التحديث الموقّع به ({before} ← {after})، والنص غير الصالح أو المكرر يُرفض"))

# 3) المحاولات الخاطئة: 5 في الساعة ثم قفل حتى للمفتاح الصحيح
outs = [cli("update-key-remove", {"password": "nope", "key": pub})[1] for _ in range(5)]
rc_locked, out_locked = cli("update-key-remove", {"password": PW, "key": pub})
locked = json.loads(cli("update-emergency-status")[1])["locked"]
res.append(ok("4 attempts left" in outs[0] and rc_locked != 0 and "too many" in out_locked and locked,
              "5 محاولات خاطئة في الساعة، ثم يُرفض حتى المفتاح الصحيح ساعة كاملة"))
data = json.loads(EF.read_text()); data["fails"] = []; EF.write_text(json.dumps(data))   # كأن الساعة مرّت
rc_rm, _ = cli("update-key-remove", {"password": PW, "key": pub})
res.append(ok(rc_rm == 0 and hx.sig_state(signed) == "bad", "الإزالة بمفتاح الأمان تلغي المفتاح المضاف (يُرفض توقيعه من جديد)"))

# 4) الخادم: لوحة التحكم ← عام (منذ البند 93: الأمان والخصوصية ← مفتاح الأمان للطوارئ)
os.chdir(APP)
from homenas import create_app, system
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
EF.unlink()


def fake_extras(*args, timeout=60, input=None):
    r = subprocess.run([sys.executable, str(EXTRAS), *args], input=input or "", capture_output=True, text=True, env=ENV)
    return r.returncode == 0, (r.stdout if r.returncode == 0 else (r.stderr or r.stdout)).strip()


system._extras = fake_extras; system.APPLIANCE = True
cfg = {"secret_key": "t", "data_dir": str(T / "data"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('baba',?,1,'x')", (generate_password_hash("acc-pass-1"),)); db.commit()
u = db.execute("SELECT id, password_hash FROM users WHERE username='baba'").fetchone()
c = app.test_client()
with c.session_transaction() as s:
    s.update(uid=u["id"], pwv=u["password_hash"][-12:])
S = "/api/admin/update/emergency"
r_wrongacc = c.post(S + "/set", json={"account_password": "x", "new": PW, "new2": PW, "hint": "h"})
r_mismatch = c.post(S + "/set", json={"account_password": "acc-pass-1", "new": PW, "new2": PW + "x", "hint": "h"})
r_hint = c.post(S + "/set", json={"account_password": "acc-pass-1", "new": PW, "new2": PW, "hint": "هو " + PW})
r_same = c.post(S + "/set", json={"account_password": "acc-pass-1", "new": "acc-pass-1", "new2": "acc-pass-1", "hint": ""})
r_set = c.post(S + "/set", json={"account_password": "acc-pass-1", "new": PW, "new2": PW, "hint": "رقم تجريبي"})
g = c.get(S).get_json()
res.append(ok(r_wrongacc.status_code == 403 and r_mismatch.status_code == 400 and r_hint.status_code == 400 and r_same.status_code == 400
              and r_set.status_code == 200 and g["set"] and g["hint"] == "رقم تجريبي" and PW not in json.dumps(g),
              "الحفظ يحتاج كلمة مرور الحساب والمفتاح مرتين، ويرفض تلميحاً يكشف المفتاح أو مفتاحاً = كلمة مرور الحساب، ولا يُرجَع المفتاح أبداً"))
r_noconf = c.post(S + "/key", json={"key": LINE, "security_key": PW})
r_wrong = c.post(S + "/key", json={"key": LINE, "security_key": "nope", "confirm": "123"})
r_add = c.post(S + "/key", json={"key": LINE, "security_key": PW, "confirm": "١٢٣"})
g2 = c.get(S).get_json()
wrong_msg = (r_wrong.get_json() or {}).get("error", "")
res.append(ok(r_noconf.status_code == 400 and r_wrong.status_code == 403 and "مفتاح الأمان خطأ" in wrong_msg and "بقي 4" in wrong_msg
              and r_add.status_code == 200 and g2["keys"][0]["key"] == pub and g2["keys"][0]["date"],
              f"الإضافة تحتاج «123» ومفتاح الأمان الصحيح (رسالة عربية بعدد المحاولات الباقية: «{wrong_msg}»)"))
logs = [r["action"] for r in db.execute("SELECT action FROM logs ORDER BY id").fetchall()]
res.append(ok(any("مفتاح الأمان" in x for x in logs) and any("مفتاح توقيع جديد" in x for x in logs), "الحفظ والإضافة مكتوبان في سجل النشاط"))

# 5) الواجهة
sysjs = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok("function emergencyCard()" in sysjs and ("p.appendChild(emergencyCard());" in sysjs or "applianceOnly(section(sc, 'مفتاح الأمان للطوارئ', ''), emergencyCard)" in sysjs) and "/api/admin/update/emergency/key" in sysjs,
              "بطاقة «مفتاح الأمان للطوارئ» تحت «تحديث النظام» في لوحة التحكم ← عام"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
