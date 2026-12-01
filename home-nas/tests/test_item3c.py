"""البند 3 (المرحلة 2): الجهاز يرفض كل تحديث غير موقّع (SIG_ENFORCE = True).
- الإنترنت: غير الموقّع أو الخاطئ يُرفض قبل التنزيل، وsig_blocked للواجهة، والطريق الاحتياطي (صفحة الإصدار) مغلق،
  والموقّع بلا بصمة أو بإصدار أقدم يُرفض، والإصدار داخل الحزمة المنزَّلة = الإصدار الموقّع.
- الفلاشة: الحزمة ومعها latest.json الموقّع: التوقيع، وبصمة الملف، والإصدار داخل الحزمة؛ والفحص على نسخة root (بعد النسخ).
- الخادم: رسائل عربية واضحة، والملفان مطلوبان. «الرجوع إلى الإصدار السابق» نسخة محلية: بلا توقيع.
المفاتيح هنا تجريبية فقط (openssl)."""
import base64, hashlib, importlib.machinery, importlib.util, io, json, os, subprocess, sys, tarfile, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); ROOT = APP.parent; sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp())
EXTRAS = APP / "appliance/hsef-extras"
DATA = T / "data"; TMPD = DATA / "@system" / "tmp"; TMPD.mkdir(parents=True)


def genkey(name):
    pem = T / f"{name}.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(pem)], check=True, capture_output=True)
    der = subprocess.run(["openssl", "pkey", "-in", str(pem), "-pubout", "-outform", "DER"], check=True, capture_output=True).stdout
    return pem, der[-32:].hex()


pem1, pub1 = genkey("k1"); pem3, _ = genkey("other")
ENV = {**os.environ, "HSEF_EXTRAS_FAKE": "1", "HSEF_UPDATE_KEYS": pub1, "HSEF_EMERG_FILE": str(T / "emerg.json"),
       "HSEF_DATA_DIR": str(DATA), "HSEF_UPD_PKG": str(T / "root-pkg.tar.gz"), "HSEF_UPD_SIG": str(T / "update-signature")}
os.environ.update({k: v for k, v in ENV.items() if k.startswith("HSEF_")})
loader = importlib.machinery.SourceFileLoader("hx3c", str(EXTRAS)); spec = importlib.util.spec_from_loader("hx3c", loader)
hx = importlib.util.module_from_spec(spec); loader.exec_module(hx)


def sign(pem, msg: bytes) -> str:
    (T / "m").write_bytes(msg)
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(pem), "-rawin", "-in", str(T / "m"), "-out", str(T / "s")], check=True, capture_output=True)
    return base64.b64encode((T / "s").read_bytes()).decode()


def make_pkg(version: str, extra=b"") -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for name, data in [("./homenas/__init__.py", f'__version__ = "{version}"\n'.encode()),
                           ("./appliance/install.sh", b"#!/bin/bash\nexit 0\n" + extra)]:
            ti = tarfile.TarInfo(name); ti.size = len(data); t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def meta_for(pkg: bytes, version: str, pem=pem1, signed=True):
    m = {"version": version, "file": f"hsef-app-{version}.tar.gz", "sha256": hashlib.sha256(pkg).hexdigest()}
    if signed:
        m["sig"] = sign(pem, hx.sig_message(m["version"], m["file"], m["sha256"]))
    return m


src = EXTRAS.read_text(encoding="utf-8")
res.append(ok("\nSIG_ENFORCE = True\n" in src and hx.SIG_ENFORCE is True, "المرحلة 2: SIG_ENFORCE = True في hsef-extras"))

# 1) الإنترنت (update_check / update_apply / latest_release)
hx.FAKE = False
hx.current_version = lambda: "2.0.5"
for sig in ("missing", "bad", "ok"):
    hx.latest_release = (lambda s: lambda: {"version": "2.0.6", "url": "http://x/p", "notes": "", "page": "", "sha256": "ab" * 32, "signature": s})(sig)
    buf = io.StringIO(); old = sys.stdout; sys.stdout = buf
    try:
        hx.update_check()
    finally:
        sys.stdout = old
    r = json.loads(buf.getvalue())
    if sig == "ok":
        res.append(ok(r["available"] and not r["sig_blocked"], "update-check: الموقّع الصحيح متاح للتحديث"))
    else:
        res.append(ok(not r["available"] and r["sig_blocked"] and r["signature"] == sig, f"update-check: «{sig}» ← غير متاح وsig_blocked للواجهة"))

import urllib.request as _u
calls = []
_u.urlopen = lambda *a, **k: calls.append(a) or (_ for _ in ()).throw(OSError("no network in test"))


def apply_with(rel):
    hx.latest_release = lambda: rel
    calls.clear()
    try:
        hx.update_apply(); return "done"
    except SystemExit:
        return "refused"
    except OSError:
        return "download"


r_bad = apply_with({"version": "2.0.6", "url": "http://x/p", "sha256": "ab" * 32, "signature": "bad"}); n_bad = len(calls)
r_nosum = apply_with({"version": "2.0.6", "url": "http://x/p", "sha256": None, "signature": "ok"}); n_nosum = len(calls)
r_old = apply_with({"version": "2.0.4", "url": "http://x/p", "sha256": "ab" * 32, "signature": "ok"}); n_old = len(calls)
r_good = apply_with({"version": "2.0.6", "url": "http://x/p", "sha256": "ab" * 32, "signature": "ok"})
res.append(ok(r_bad == r_nosum == r_old == "refused" and n_bad == n_nosum == n_old == 0 and r_good == "download",
              f"update-apply: توقيع خاطئ، أو موقّع بلا بصمة، أو إصدار موقّع أقدم ← رفض قبل أي تنزيل؛ والموقّع الصحيح يُنزَّل ← {[r_bad, r_nosum, r_old, r_good]}"))

# الحزمة المنزَّلة: إصدارها في الداخل يجب أن يساوي الموقّع
inner = make_pkg("2.0.7")
installed = []
hx.install_pkg = lambda p: installed.append(p)


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


_u.urlopen = lambda *a, **k: Resp(inner)
r_mis = apply_with({"version": "2.0.6", "url": "http://x/p", "sha256": hashlib.sha256(inner).hexdigest(), "signature": "ok"})
r_match = apply_with({"version": "2.0.7", "url": "http://x/p", "sha256": hashlib.sha256(inner).hexdigest(), "signature": "ok"})
res.append(ok(r_mis == "refused" and r_match == "done" and len(installed) == 1,
              "update-apply: الإصدار داخل الحزمة المنزَّلة غير الموقّع ← رفض، والمطابق يُثبَّت"))

# الطريق الاحتياطي (صفحة الإصدار في GitHub، بلا بصمة ولا توقيع) مغلق
hx2 = importlib.util.module_from_spec(spec); loader.exec_module(hx2)
gh = []
_u.urlopen = lambda req, *a, **k: gh.append(getattr(req, "full_url", req)) or (_ for _ in ()).throw(OSError("offline"))
try:
    hx2.latest_release(); fb = "returned"
except SystemExit:
    fb = "refused"
res.append(ok(fb == "refused" and len(gh) == 1 and "latest.json" in gh[0], f"latest.json لا يُقرأ ← توقف، بلا الرجوع إلى صفحة الإصدار ← {gh}"))


# 2) الفلاشة: hsef-extras update-file <الحزمة> <latest.json> (كما يشغّله الخادم)
def cli(*args):
    r = subprocess.run([sys.executable, str(EXTRAS), *args], capture_output=True, text=True, env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


def put(pkg: bytes, meta):
    (TMPD / "hsef-update.tar.gz").write_bytes(pkg)
    mp = TMPD / "hsef-update.json"
    mp.write_text(json.dumps(meta) if not isinstance(meta, str) else meta)
    return str(TMPD / "hsef-update.tar.gz"), str(mp)


ROOTPKG = Path(ENV["HSEF_UPD_PKG"]); SIGF = Path(ENV["HSEF_UPD_SIG"])
p206 = make_pkg("2.0.6")
rc_good, out_good = cli("update-file", *put(p206, meta_for(p206, "2.0.6")))
rec = json.loads(SIGF.read_text()) if SIGF.exists() else {}
res.append(ok(rc_good == 0 and json.loads(out_good)["signature"] == "ok" and ROOTPKG.read_bytes() == p206 and rec.get("state") == "ok" and rec.get("from") == "file",
              "فلاشة: الحزمة مع latest.json الموقّع الخاص بها ← تُقبل، وتُسجَّل حالة التوقيع"))
ROOTPKG.unlink()

cases = {
    "بلا latest.json": cli("update-file", put(p206, {})[0]),
    "latest.json غير موقّع": cli("update-file", *put(p206, meta_for(p206, "2.0.6", signed=False))),
    "موقّع بمفتاح غريب": cli("update-file", *put(p206, meta_for(p206, "2.0.6", pem=pem3))),
    "إصدار مُعدَّل بعد التوقيع": cli("update-file", *put(p206, meta_for(p206, "2.0.6") | {"version": "2.0.9"})),
    "حزمة أخرى (البصمة)": cli("update-file", *put(make_pkg("2.0.6", b"# evil\n"), meta_for(p206, "2.0.6"))),
    "الإصدار داخل الحزمة غير الموقّع": cli("update-file", *put(make_pkg("2.0.5"), meta_for(make_pkg("2.0.5"), "2.0.6"))),
    "latest.json تالف": cli("update-file", *put(p206, "not json")),
}
bad = {k: v[1][-90:] for k, v in cases.items() if v[0] == 0 or "refused" not in v[1] and "not valid" not in v[1]}
res.append(ok(not bad and not ROOTPKG.exists(), f"فلاشة: كل حالة غير موقّعة أو غير مطابقة تُرفض ولا يبقى ملف للتثبيت ← {bad or 'كلها رُفضت'}"))
outside = T / "x.tar.gz"; outside.write_bytes(p206); (T / "x.json").write_text(json.dumps(meta_for(p206, "2.0.6")))
rc_out, _ = cli("update-file", str(outside), str(T / "x.json"))
rc_out2, _ = cli("update-file", put(p206, {})[0], str(T / "x.json"))
res.append(ok(rc_out != 0 and rc_out2 != 0, "فلاشة: الحزمة وlatest.json يجب أن يكونا في مجلد الرفع المؤقت فقط"))

# 3) الرجوع إلى الإصدار السابق: نسخة محلية، بلا توقيع، يعمل والمرحلة 2 مفعّلة
prev = T / "app.prev"; (prev / "homenas").mkdir(parents=True); (prev / "appliance").mkdir()
(prev / "homenas/__init__.py").write_text('__version__ = "2.0.5"\n'); (prev / "appliance/install.sh").write_text("exit 0\n")
hx.APP_PREV, hx.UPD_VERIFY, hx.UPD_ROLLED = prev, T / "verify", T / "rolled.json"
hx.current_version = lambda: "2.0.6"
hx.sig_state = lambda d: (_ for _ in ()).throw(AssertionError("rollback must not check signatures"))
try:
    hx.update_rollback(); rb = json.loads(hx.UPD_ROLLED.read_text())
except (SystemExit, AssertionError) as e:
    rb = {"err": str(e)}
res.append(ok(rb.get("ok") and rb.get("to") == "2.0.5", f"«الرجوع إلى الإصدار السابق» يعمل بلا توقيع (نسخة محلية على الجهاز) ← {rb}"))

# 4) الخادم: /api/admin/update/upload و/apply-file
os.chdir(APP)
from homenas import create_app, system, activation
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash


def fake_extras(*args, timeout=60, input=None):
    r = subprocess.run([sys.executable, str(EXTRAS), *args], input=input or "", capture_output=True, text=True, env=ENV)
    return r.returncode == 0, (r.stdout if r.returncode == 0 else (r.stderr or r.stdout)).strip()


system._extras = fake_extras; system.APPLIANCE = True
activation.require_active = lambda *a, **k: None
cfg = {"secret_key": "t", "data_dir": str(DATA), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('baba',?,1,'x')", (generate_password_hash("acc-pass-1"),)); db.commit()
u = db.execute("SELECT id, password_hash FROM users WHERE username='baba'").fetchone()
c = app.test_client()
with c.session_transaction() as s:
    s.update(uid=u["id"], pwv=u["password_hash"][-12:])
for f in TMPD.iterdir():
    f.unlink()


def up(pkg, meta=None, mname="latest.json"):
    d = {"pkg": (io.BytesIO(pkg), "hsef-app-2.0.6.tar.gz")}
    if meta is not None:
        d["meta"] = (io.BytesIO(json.dumps(meta).encode() if not isinstance(meta, bytes) else meta), mname)
    r = c.post("/api/admin/update/upload", data=d, content_type="multipart/form-data")
    return r.status_code, (r.get_json() or {})


s_none = up(p206); s_uns = up(p206, meta_for(p206, "2.0.6", signed=False)); s_other = up(p206, meta_for(p206, "2.0.6", pem=pem3))
s_sum = up(make_pkg("2.0.6", b"#x\n"), meta_for(p206, "2.0.6")); s_ver = up(make_pkg("2.0.5"), meta_for(make_pkg("2.0.5"), "2.0.6"))
errs = [x[1].get("error", "") for x in (s_none, s_uns, s_other, s_sum, s_ver)]
res.append(ok(all(x[0] == 400 for x in (s_none, s_uns, s_other, s_sum, s_ver)) and "latest.json" in errs[0] and "غير موقّع" in errs[1]
              and "غير موقّع" in errs[2] and "لا يطابق" in errs[3] and "رقم الإصدار" in errs[4] and not (TMPD / "hsef-update.json").exists(),
              f"الخادم: بلا latest.json، أو غير موقّع، أو بمفتاح غريب، أو لا يطابق الحزمة، أو إصدار آخر ← رسالة عربية واضحة ← {errs}"))
r_apply0 = c.post("/api/admin/update/apply-file", json={})
s_ok = up(p206, json.dumps(meta_for(p206, "2.0.6")).encode(), mname="latest (1).json")
r_apply = c.post("/api/admin/update/apply-file", json={})
res.append(ok(r_apply0.status_code == 400 and s_ok[0] == 200 and s_ok[1].get("version") == "2.0.6" and s_ok[1].get("signature") == "ok"
              and r_apply.status_code == 200 and ROOTPKG.read_bytes() == p206,
              f"الخادم: الملفان الصحيحان (ولو باسم «latest (1).json») ← «التوقيع صحيح» ثم التثبيت ← {s_ok}"))
# تبديل latest.json بعد الرفع (قبل «تحديث») لا ينفع: الجهاز يتحقق من جديد
ROOTPKG.unlink()
up(p206, meta_for(p206, "2.0.6"))
(TMPD / "hsef-update.json").write_text(json.dumps(meta_for(p206, "2.0.6", signed=False)))
r_swap = c.post("/api/admin/update/apply-file", json={})
res.append(ok(r_swap.status_code == 400 and "غير موقّع" in (r_swap.get_json() or {}).get("error", "") and not ROOTPKG.exists(),
              "الجهاز (root) يتحقق من جديد عند التثبيت: تبديل الملف بعد الرفع يُرفض برسالة عربية"))

# 5) الواجهة والنشر والسجل
sysjs = (APP / "static/js/apps/system.js").read_text(encoding="utf-8"); tvjs = (APP / "static/js/tv.js").read_text(encoding="utf-8")
i18n = (APP / "static/js/i18n-tv.js").read_text(encoding="utf-8")
res.append(ok("fd.append('meta'" in sysjs and "latest.json" in sysjs and "tree/updates" in sysjs and "st.why" in sysjs
              and all(f'"{t}"' in i18n for t in ("رُفض التحديث لأنه غير موقّع", "رُفض التحديث لأن توقيعه خاطئ", "جهازك سليم")) and "رُفض التحديث لأن توقيعه خاطئ" in tvjs,
              "الواجهة: «تحديث من فلاشة» يطلب الملفين ويشرح latest.json، وسبب الرفض بالعربي، والتلفاز مترجم"))
wf = (ROOT / ".github/workflows/homenas-iso.yml").read_text(encoding="utf-8")
res.append(ok("UPDATE_SIGNING_KEY is missing: the devices would refuse this update\"; exit 1" in wf and "UPDATE_KEYS is empty" in wf,
              "النشر: مع SIG_ENFORCE = True غياب السر أو المفاتيح العامة يوقف النشر (الاختبار الكامل في test_item3)"))
ch = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
sec = ch.split("## v2.0.6\n", 1)[1].split("\n## ", 1)[0] if "## v2.0.6\n" in ch else ch.split("\n## v", 1)[0]   # بعد النشر صار العنوان v2.0.6
res.append(ok(("## v2.0.6\n" in ch or "## قيد التحضير (الإصدار القادم 2.0.6)" in ch) and "latest.json" in sec, "CHANGELOG: «قيد التحضير (الإصدار القادم 2.0.6)» وسطر عن التوقيع الإلزامي والفلاشة"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
