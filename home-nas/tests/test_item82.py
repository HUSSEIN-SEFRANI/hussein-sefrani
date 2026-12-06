"""البند 82: «فحص الجاهزية» في أعلى «نظرة عامة»: سطر لكل شيء (✅/⚠️/❌) وجملة حل لكل مشكلة،
ولا اتصال خارجي إلا عند الضغط، ودعوة بعد التنصيب الأول."""
import json, os, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
from email.utils import formatdate
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, readiness
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
HX = APP / "appliance/hsef-extras"
T = Path(tempfile.mkdtemp())


def extras(state=None):
    env = {**os.environ, "HSEF_EXTRAS_FAKE": "1"}
    if state is not None:
        f = T / "ready.json"; f.write_text(json.dumps(state)); env["HSEF_READY_FAKE"] = str(f)
    r = subprocess.run([sys.executable, str(HX), "readiness"], capture_output=True, text=True, env=env)
    return json.loads(r.stdout) if r.returncode == 0 else None


# 1) الأمر في hsef-extras
base = extras()
res.append(ok(base and {"net", "dns", "https", "ntp", "offline", "wifi", "bt", "usb", "pads", "monitors", "audio", "now"} <= set(base),
              "hsef-extras readiness يرجع الشبكة وDNS وHTTPS والساعة والوضع والراديو وUSB والقبضات والصوت"))
src = HX.read_text(encoding="utf-8").split("def readiness():", 1)[1].split("\ndef ", 1)[0]
res.append(ok('if not out["offline"] and dev:' in src and src.count("urlopen(") == 1 and "getaddrinfo(READY_HOST" in src,
              "الاتصال الخارجي: اسم DNS واحد وطلب HTTPS واحد، ولا شيء في وضع «بدون إنترنت»"))
st = lambda rows: {r["key"]: r for r in rows}
good = st(readiness.evaluate(base, {"current": "2.0.8", "latest": "2.0.8", "signature": "ok", "available": False}))
need = ["net", "dns", "internet", "clock", "offline", "update", "wifi", "bt", "pads", "audio", "disks", "backup", "activation"]
res.append(ok(all(k in good for k in need) and all(good[k]["state"] in ("ok", "none") for k in need if k != "backup"),
              f"جهاز سليم: {len(good)} سطراً، كلها ✅ (ما عدا النسخ الاحتياطي غير المضبوط)"))
res.append(ok(all(r["fix"] for r in good.values() if r["state"] in ("warn", "bad")) and not any(r["fix"] for r in good.values() if r["state"] == "ok"),
              "جملة حل بجانب كل ⚠️ و❌ فقط"))

# 2) DNS لا يعمل والشبكة تعمل (ما حدث في تنصيب جديد عند صديق)
s = dict(base); s["dns"] = {"ok": False, "host": "raw.githubusercontent.com", "error": "Temporary failure"}; s["https"] = None
r = st(readiness.evaluate(extras(s)))
res.append(ok(r["net"]["state"] == "ok" and r["dns"]["state"] == "bad" and "1.1.1.1" in r["dns"]["fix"] and ("عنوان السيرفر في الشبكة" in r["dns"]["fix"] or "«الشبكة» ← «الاتصال»" in r["dns"]["fix"])
              and r["internet"]["state"] == "none" and r["update"]["state"] == "none",
              f"DNS لا يعمل ← ❌ DNS مع الحل «{r['dns']['fix'][:40]}…»، والإنترنت والتحديث «لم يُفحص»"))
# 3) وضع بدون إنترنت
s = dict(base); s["offline"] = True; s.pop("dns"); s.pop("https")
r = st(readiness.evaluate(extras(s)))
res.append(ok(r["offline"]["state"] == "warn" and r["dns"]["state"] == "none" and "بدون إنترنت" in r["update"]["text"],
              "وضع «بدون إنترنت» ← ⚠️ مع الحل، ولا فحص للإنترنت أو التحديث"))
# 4) الساعة متأخرة ساعتين (من تاريخ HTTPS)، وشهادة مرفوضة
s = dict(base); s["now"] = time.time(); s["https"] = {"ok": True, "status": 200, "date": formatdate(time.time() + 7200, usegmt=True)}
r = st(readiness.evaluate(extras(s)))
s2 = dict(base); s2["https"] = {"ok": False, "cert": True, "error": "CERTIFICATE_VERIFY_FAILED"}
r2 = st(readiness.evaluate(extras(s2)))
res.append(ok(r["clock"]["state"] == "bad" and "متأخرة" in r["clock"]["text"] and r2["internet"]["state"] == "bad" and "الساعة" in r2["internet"]["fix"],
              f"الساعة: «{r['clock']['text']}»، والشهادة المرفوضة ← الحل «الساعة خطأ»"))
# 5) لا شبكة أبداً
s = dict(base); s["net"] = {"iface": None, "gateway": None, "dns": []}; s.pop("dns"); s.pop("https"); s["wifi"] = []
r = st(readiness.evaluate(extras(s)))
res.append(ok(r["net"]["state"] == "bad" and r["wifi"]["state"] == "bad" and "كابل" in r["net"]["fix"], "بلا كابل ولا وايفاي ← ❌ الشبكة والوايفاي"))
# 6) التحديث: متاح، ومرفوض التوقيع
up = st(readiness.evaluate(base, {"current": "2.0.7", "latest": "2.0.8", "signature": "ok", "available": True}))["update"]
bl = st(readiness.evaluate(base, {"current": "2.0.7", "latest": "2.0.8", "signature": "bad", "available": False, "sig_blocked": True}))["update"]
res.append(ok(up["state"] == "warn" and "2.0.8" in up["text"] and "حدّث الآن" in up["fix"] and bl["state"] == "bad" and "جهازك سليم" in bl["fix"],
              "التحديث: «يوجد تحديث 2.0.8» مع الحل، والتوقيع الخاطئ ← ❌ «جهازك سليم»"))
# 7) الصوت والأقراص والنسخ والتفعيل
s = dict(base); s["audio"] = {"outputs": [{"name": "Analog", "active": True, "plugged": False}]}
au = st(readiness.evaluate(extras(s)))["audio"]
from collections import namedtuple
DU = namedtuple("DU", "total used free")
r = st(readiness.evaluate(None, None, [{"name": "md0", "healthy": False}], [{"name": "sda", "passed": True, "smart": True}], DU(100, 50, 50),
                          {"enabled": True, "last": {"ok": False}}, {"state": "trial", "days_left": 9}))
res.append(ok(au["state"] == "bad" and r["disks"]["state"] == "bad" and r["backup"]["state"] == "bad" and r["activation"]["state"] == "warn"
              and "9" in r["activation"]["text"] and "net" not in r,
              "التلفاز بلا صوت ← ❌، وRAID متدهور ← ❌، وفشل النسخ ← ❌، والتجربة ← ⚠️؛ وخارج جهاز HOME ANAB لا أسطر للشبكة"))

# 8) الواجهة البرمجية: GET بلا فحص (دعوة)، وPOST يفحص ويحفظ، وللمدير فقط
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm in (("baba", 1), ("sara", 0)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES (?,?,?,'x')", (n, generate_password_hash("p"), adm))
db.commit()
calls = []
FAKE_RAW = dict(base); FAKE_RAW["dns"] = {"ok": False, "host": "raw.githubusercontent.com"}; FAKE_RAW["https"] = None
FAKE_RAW["usb"] = [{"id": "a69c:5721", "name": "aicsemi Aic MSC", "drivers": ["usb-storage"]}]
readiness._raw = lambda: (calls.append("raw"), FAKE_RAW)[1]
readiness._update_info = lambda: (calls.append("update"), {"current": "2.0.8", "latest": "2.0.8", "signature": "ok"})[1]


def login(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c


baba, sara = login(1), login(2)
g0 = baba.get("/api/admin/readiness").get_json()
p = baba.post("/api/admin/readiness", json={}).get_json()
g1 = baba.get("/api/admin/readiness").get_json()
rows = st(p["rows"])
res.append(ok(g0 == {"last": None} and calls == ["raw"] and rows["dns"]["state"] == "bad" and g1["last"]["t"] == p["t"] and p["bad"] >= 2,
              f"GET قبل أول فحص ← last=null (دعوة)؛ POST يفحص ويحفظ ({p['bad']} ❌، {p['warn']} ⚠️)، والتحديث لا يُفحص بلا إنترنت"))
res.append(ok(sara.get("/api/admin/readiness").status_code == 403 and sara.post("/api/admin/readiness", json={}).status_code == 403,
              "غير المدير ← 403"))
res.append(ok(db.execute("SELECT COUNT(*) FROM logs WHERE action='فحص الجاهزية'").fetchone()[0] == 1, "الفحص يُكتب في سجل النشاط"))

# 9) الواجهة: البطاقة في أعلى «نظرة عامة» (Chromium)
js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
# البند 93: «نظرة عامة» الجديدة تضع البطاقة بعد الشريط العلوي والأزرار والدوائر، وزر «افحص الجاهزية» يشغّلها
ovjs = js[js.index("  async overview(sc, go)"):js.index("  // البند 6 و15 و29")]
res.append(ok("const rc = readyCard(go);" in ovjs and "$('[data-x=run]', rc).click()" in ovjs
              and "api.post('/api/admin/readiness'" in js and "نسخ النتيجة" in js and "افحص جاهزية الجهاز" in js,
              "البطاقة أول «نظرة عامة»، بزرّي «افحص الآن» و«نسخ النتيجة» ودعوة «افحص جاهزية الجهاز»"))
node = shutil.which("node")
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحصت الواجهة نصاً فقط)"))
else:
    db.execute("DELETE FROM settings WHERE key='readiness_last'"); db.commit()
    import logging; logging.getLogger('werkzeug').setLevel(logging.ERROR)
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    cookie = baba.get_cookie("session").value
    calls.clear()
    pjs = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', (e) => errs.push(String(e)));
  await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle');
  await p.evaluate(() => import('/static/js/core.js').then((m) => m.openApp('control', { section: 'overview' })));
  await p.waitForSelector('.ready-card'); await p.waitForTimeout(600);
  const o = { invite: await p.$eval('.ready-card', (e) => e.classList.contains('invite') && e.textContent.includes('افحص جاهزية الجهاز')),
              first: await p.$eval('.ready-card', (e) => !e.previousElementSibling || !e.previousElementSibling.classList.contains('ov-grid')) };
  await p.click('.ready-card [data-x=run]');
  await p.waitForSelector('.rd-row'); await p.waitForTimeout(300);
  o.rows = await p.$$eval('.rd-row', (r) => r.map((x) => [x.dataset.k, x.className.split(' ')[1], !!x.querySelector('.rd-fix'), !!x.querySelector('[data-go]')]));
  o.sum = await p.$eval('.rd-sum', (e) => e.textContent);
  o.copy = await p.$eval('[data-x=copy]', (e) => !e.classList.contains('hidden'));
  o.width = await p.$eval('.ready-card', (e) => e.scrollWidth <= e.clientWidth + 1);
  if (process.env.T_SHOT) await p.locator('.ready-card').screenshot({ path: process.env.T_SHOT });
  o.errs = errs; console.log(JSON.stringify(o)); await b.close();
})();
"""
    pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=120,
                        env={**os.environ, "T_COOKIE": cookie, "T_URL": f"http://127.0.0.1:{srv.server_port}/", "T_SHOT": os.environ.get("T_SHOT", "")})
    try:
        o = json.loads(pr.stdout.strip().splitlines()[-1])
    except Exception:
        print(pr.stdout[-400:], pr.stderr[-600:]); o = {"rows": [], "errs": ["?"]}
    srv.shutdown()
    rk = {x[0]: x for x in o["rows"]}
    res.append(ok(o.get("invite") and o.get("first") and calls == ["raw"], "Chromium: قبل الضغط دعوة «افحص جاهزية الجهاز»، والفحص مرة واحدة فقط عند الضغط"))
    res.append(ok(calls == ["raw"] and rk.get("dns", [0, ""])[1] == "bad" and rk["dns"][2] and rk["dns"][3] and rk.get("hw", [0, ""])[1] == "bad"
                  and all(x[2] == (x[1] in ("warn", "bad")) for x in o["rows"]) and o.get("copy") and o.get("width") and "❌" in o.get("sum", "") and not o["errs"],
                  f"Chromium: بعد «افحص الآن» {len(o['rows'])} سطراً، ❌ DNS وقطعة AIC8800 مع الحل وزر «فتح»، و«نسخ النتيجة»، بلا أخطاء ← «{o.get('sum', '')}»"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
