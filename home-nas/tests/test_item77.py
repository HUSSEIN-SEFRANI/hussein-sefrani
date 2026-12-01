"""البند 77: التحديثات من صاحب النظام وحده.
مفتاح الطوارئ الجديد (باب الطوارئ، البند 3) لا يُقبل إلا إذا وقّعه أحد مفاتيح HOME ANAB المدمجة (UPDATE_KEYS)،
لا بمفتاح طوارئ آخر. النص الموقّع: "HOME-ANAB-NEWKEY v1\\nkey=<hex>"، والسطر في البطاقة: ANABKEY1:<hex>:<التوقيع base64>.
المفاتيح التي أُضيفت قبل البند 77 بلا توقيع تُهمَل. والبند 76: البطاقة مطوية تحت «متقدم» واختيارية.
المفاتيح هنا تجريبية تُصنع في كل تشغيل."""
import base64, importlib.machinery, importlib.util, json, os, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp()); EF = T / "update-emergency.json"
EXTRAS = APP / "appliance/hsef-extras"
PW = "test-SECURITY-key-1"   # تجريبي


def genkey(name):
    pem = T / f"{name}.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(pem)], check=True, capture_output=True)
    der = subprocess.run(["openssl", "pkey", "-in", str(pem), "-pubout", "-outform", "DER"], check=True, capture_output=True).stdout
    return pem, der[-32:].hex()


def sign(pem, msg: bytes) -> str:
    (T / "m").write_bytes(msg)
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(pem), "-rawin", "-in", str(T / "m"), "-out", str(T / "s")], check=True)
    return base64.b64encode((T / "s").read_bytes()).decode()


off_pem, off_pub = genkey("official")      # كأنه المفتاح المدمج في UPDATE_KEYS
new_pem, new_pub = genkey("new")           # المفتاح الجديد الذي يريد صاحب النظام إضافته
rog_pem, rog_pub = genkey("rogue")         # مفتاح صديق/عابث
rog2_pem, rog2_pub = genkey("rogue2")
ENV = {**os.environ, "HSEF_EXTRAS_FAKE": "1", "HSEF_EMERG_FILE": str(EF), "HSEF_UPDATE_KEYS": off_pub}
os.environ.update(HSEF_EXTRAS_FAKE="1", HSEF_EMERG_FILE=str(EF), HSEF_UPDATE_KEYS=off_pub)
loader = importlib.machinery.SourceFileLoader("hx77", str(EXTRAS)); spec = importlib.util.spec_from_loader("hx77", loader)
hx = importlib.util.module_from_spec(spec); loader.exec_module(hx)


def cli(cmd, payload=None):
    r = subprocess.run([sys.executable, str(EXTRAS), cmd], input=json.dumps(payload) if payload is not None else "",
                       capture_output=True, text=True, env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


def upd(pem, v="2.0.7"):
    d = {"version": v, "file": f"hsef-app-{v}.tar.gz", "sha256": "cd" * 32}
    return d | {"sig": sign(pem, hx.sig_message(d["version"], d["file"], d["sha256"]))}


# 0) النص الموقّع
res.append(ok(hx.newkey_message(new_pub.upper()) == f"HOME-ANAB-NEWKEY v1\nkey={new_pub}".encode(),
              "النص الموقّع: HOME-ANAB-NEWKEY v1 ثم key=<hex> بأحرف صغيرة، بلا سطر أخير"))
cli("update-emergency-set", {"new": PW, "hint": ""})

# 1) غير موقّع ← يُرفض (ولا تُحسب محاولة خاطئة لمفتاح الأمان)
rc1, out1 = cli("update-key-add", {"password": PW, "key": rog_pub, "by": "friend"})
rc1b, _ = cli("update-key-add", {"password": "wrong", "key": rog_pub, "by": "friend"})
fails = json.loads(EF.read_text()).get("fails", [])
res.append(ok(rc1 != 0 and "not signed by HOME ANAB" in out1 and rc1b != 0 and not fails and hx.sig_state(upd(rog_pem)) == "bad",
              "مفتاح غير موقّع يُرفض، والتحديث الموقّع به يُرفض، ولا يُحسب ذلك محاولة خاطئة لمفتاح الأمان"))

# 2) موقّع بمفتاح الصديق نفسه (لا بمفتاح رسمي) ← يُرفض
self_line = f"ANABKEY1:{rog_pub}:{sign(rog_pem, hx.newkey_message(rog_pub))}"
rc2, out2 = cli("update-key-add", {"password": PW, "key": self_line, "by": "friend"})
res.append(ok(rc2 != 0 and "signature of this key is wrong" in out2, "مفتاح وقّعه صاحبه بنفسه (لا مفتاح HOME ANAB) يُرفض"))

# 3) موقّع بالمفتاح الرسمي ← يُقبل، ثم التحديث الموقّع بالجديد يُقبل
line = f"ANABKEY1:{new_pub}:{sign(off_pem, hx.newkey_message(new_pub))}"
before = hx.sig_state(upd(new_pem))
rc3, out3 = cli("update-key-add", {"password": PW, "key": " " + line[:40] + "\n" + line[40:] + " ", "by": "baba"})
after = hx.sig_state(upd(new_pem))
st = json.loads(cli("update-emergency-status")[1])
res.append(ok(before == "bad" and rc3 == 0 and after == "ok" and st["keys"][0]["key"] == new_pub and st["keys"][0]["signed"] is True,
              f"السطر الموقّع بمفتاح HOME ANAB (ولو بمسافات وأسطر) يُقبل، فيقبل الجهاز التحديث الموقّع بالجديد ({before} ← {after})"))

# 4) مفتاح طوارئ مضاف لا يستطيع توقيع مفتاح آخر
chain = f"ANABKEY1:{rog2_pub}:{sign(new_pem, hx.newkey_message(rog2_pub))}"
rc4, out4 = cli("update-key-add", {"password": PW, "key": chain, "by": "x"})
res.append(ok(rc4 != 0 and "signature of this key is wrong" in out4 and hx.sig_state(upd(rog2_pem)) == "bad",
              "مفتاح موقّع بمفتاح طوارئ مضاف (لا مدمج) يُرفض"))

# 5) توقيع لمفتاح آخر لا يصلح لهذا المفتاح، وتوقيع تحديث لا يصلح توقيعاً لمفتاح
swap = f"ANABKEY1:{rog_pub}:{line.split(':')[2]}"
upd_sig = upd(off_pem)["sig"]
rc5a, _ = cli("update-key-add", {"password": PW, "key": swap})
rc5b, _ = cli("update-key-add", {"password": PW, "key": f"ANABKEY1:{rog_pub}:{upd_sig}"})
rc5c, _ = cli("update-key-add", {"password": PW, "key": f"ANABKEY1:{rog_pub}:not-base64!!"})
res.append(ok(rc5a != 0 and rc5b != 0 and rc5c != 0, "توقيع مفتاح آخر، أو توقيع تحديث، أو نص تالف: كلها تُرفض"))

# 6) المفاتيح القديمة (قبل البند 77) بلا توقيع تُهمَل، ولو كُتبت في الملف مباشرة
d = json.loads(EF.read_text())
d["keys"].append({"key": rog_pub, "added": 1, "by": "old"})                        # بلا sig
d["keys"].append({"key": rog2_pub, "sig": sign(rog2_pem, hx.newkey_message(rog2_pub)), "added": 1, "by": "old"})   # توقيع ذاتي
EF.write_text(json.dumps(d))
st = json.loads(cli("update-emergency-status")[1])
flags = {k["key"]: k["signed"] for k in st["keys"]}
res.append(ok(hx.sig_state(upd(rog_pem)) == "bad" and hx.sig_state(upd(rog2_pem)) == "bad" and hx.sig_state(upd(new_pem)) == "ok"
              and flags == {new_pub: True, rog_pub: False, rog2_pub: False} and len(hx.update_keys()) == 2,
              "المفاتيح المضافة بلا توقيع صحيح تُهمَل في التحقق (وتظهر «غير موقّع»)، والموقّع يبقى مقبولاً"))

# 7) إعادة إضافة مفتاح قديم غير موقّع، لكن بسطر موقّع ← يحل محله؛ والإزالة تعمل
line_r = f"ANABKEY1:{rog_pub}:{sign(off_pem, hx.newkey_message(rog_pub))}"
rc7, _ = cli("update-key-add", {"password": PW, "key": line_r})
n_rog = [k for k in json.loads(EF.read_text())["keys"] if k["key"] == rog_pub]
rc7b, _ = cli("update-key-remove", {"password": PW, "key": rog_pub})
res.append(ok(rc7 == 0 and len(n_rog) == 1 and n_rog[0].get("sig") and rc7b == 0 and hx.sig_state(upd(rog_pem)) == "bad",
              "سطر موقّع لمفتاح كان مضافاً بلا توقيع يحل محله (نسخة واحدة)، والإزالة تلغيه"))

# 8) الخادم: رسائل عربية
os.chdir(APP)
from homenas import create_app, system
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash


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
K = "/api/admin/update/emergency/key"
r_plain = c.post(K, json={"key": rog2_pub, "security_key": PW, "confirm": "123"})
r_self = c.post(K, json={"key": f"ANABKEY1:{rog2_pub}:{sign(rog2_pem, hx.newkey_message(rog2_pub))}", "security_key": PW, "confirm": "123"})
line2 = f"ANABKEY1:{rog2_pub}:{sign(off_pem, hx.newkey_message(rog2_pub))}"
r_noconf = c.post(K, json={"key": line2, "security_key": PW})
r_good = c.post(K, json={"key": line2, "security_key": PW, "confirm": "123"})
m_plain, m_self = (r_plain.get_json() or {}).get("error", ""), (r_self.get_json() or {}).get("error", "")
g = c.get("/api/admin/update/emergency").get_json()
res.append(ok(r_plain.status_code == 400 and "غير موقّع من HOME ANAB" in m_plain and r_self.status_code == 400 and "توقيع هذا المفتاح خاطئ" in m_self
              and r_noconf.status_code == 400 and r_good.status_code == 200 and any(k["key"] == rog2_pub and k["signed"] for k in g["keys"]),
              f"الخادم: غير الموقّع «{m_plain[:45]}…» والموقّع بغير HOME ANAB «{m_self[:35]}…»، والسطر الموقّع يُقبل"))

# 9) الواجهة (البند 76 مع 77)
sysjs = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
card = sysjs[sysjs.index("function emergencyCard()"):sysjs.index("const SIG_NOTE")]
res.append(ok('<details class="card ek"' in card and "متقدم: مفتاح الأمان للطوارئ" in card and "التحديث العادي لا يحتاج شيئاً هنا" in card
              and "لمدير هذا الجهاز فقط" in card and "أعد كتابة مفتاح الأمان" in card and "ANABKEY1" in card and "k.signed" in card
              and "احفظه الآن، فلا يمكن إضافة مفتاح طوارئ بدونه" not in card and "'أعد كتابته'" not in card,
              "البطاقة مطوية تحت «متقدم» واختيارية، و«أعد كتابة مفتاح الأمان» بجانب حقله، والحقل يأخذ السطر الموقّع"))

# 10) أداة التوقيع في المتصفح (WebCrypto) ← سطر يقبله الجهاز
tool = APP.parent / "tools/update-keys.html"
html = tool.read_text(encoding="utf-8")
res.append(ok(all(k in html for k in hx.UPDATE_KEYS) and "HOME-ANAB-NEWKEY v1\\nkey=" in html and "openssl pkeyutl -sign" in html,
              "الأداة فيها المفتاحان الرسميان والنص الموقّع نفسه وأمر openssl بديل"))
import shutil
node = shutil.which("node")
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحصت الأداة نصاً فقط)"))
else:
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const net = [];
  p.on('request', (r) => { if (!r.url().startsWith('file:')) net.push(r.url()); });
  await p.goto('file://' + process.env.T_TOOL);
  const r = await p.evaluate(([pem, pub]) => window.hsefSignKey(pem, pub), [process.env.T_PEM, process.env.T_PUB]);
  const bad = await p.evaluate(([pem]) => window.hsefSignKey(pem, 'xyz').then(() => 'ok', (e) => e.message), [process.env.T_PEM]);
  console.log(JSON.stringify({ r, bad, net })); await b.close();
})();
"""
    pr = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=120,
                        env={**os.environ, "T_TOOL": str(tool), "T_PEM": off_pem.read_text(), "T_PUB": rog_pub})
    try:
        o = json.loads(pr.stdout.strip().splitlines()[-1]); r = o["r"]
    except Exception:
        print(pr.stderr[-400:]); o, r = {"net": ["?"], "bad": ""}, {"line": ""}
    rc10, _ = cli("update-key-add", {"password": PW, "key": r["line"]})
    res.append(ok(r["line"].startswith("ANABKEY1:" + rog_pub + ":") and r.get("oldPub") == off_pub and r.get("official") == -1 and rc10 == 0
                  and "64" in o["bad"] and not o["net"] and hx.sig_state(upd(rog_pem)) == "ok",
                  "Chromium: الأداة توقّع بملف .pem القديم (بلا اتصال) فيقبل الجهاز السطر، وتعرف المفتاح القديم، وترفض مفتاحاً عاماً غير صالح"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
