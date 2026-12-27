"""البند 143: جدول المسجد من Mawaqit: الموقع صار يشفّر الجدول داخل الصفحة ويفكّه جافاسكربت المتصفح، فالرابط يُفتح بكروميوم الجهاز
بلا واجهة (أمر mawaqit-fetch) ويُقرأ window.confData؛ وبلا إنترنت يُرفع ملف JSON بحقول الجدول. كل البيانات هنا مولّدة مزيفة."""
import json, os, runpy, subprocess, sys, tempfile, threading, time
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
os.environ.pop("HSEF_EXTRAS_FAKE", None)
from homenas import mawaqit

ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []

# بيانات مزيفة بنفس الشكل: 12 شهراً، 366 يوماً
DAYS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
cal = [{str(d): ["05:10", "06:30", "12:20", "15:40", "18:05", "19:25"] for d in range(1, n + 1)} for n in DAYS]
iq = [{str(d): ["+10", "", "+10", "+10", "+5", "+10"] for d in range(1, n + 1)} for n in DAYS]
conf = {"name": "مسجد تجريبي", "calendar": cal, "iqamaCalendar": iq, "jumua": "13:30",
        "latitude": 1.5, "wifi": {"ssid": "x", "password": "secret"}, "screenSettings": {"a": 1}}

# 1) المحلل: JSON وHTML مقروء
d = mawaqit.parse(json.dumps(conf))
res.append(ok(sum(len(m) for m in d["calendar"]) == 366 and d["name"] == "مسجد تجريبي" and d["jumua"] == "13:30", "JSON بحقول الجدول يُقبل (366 يوماً)"))
res.append(ok(set(d) == {"name", "calendar", "iqama", "jumua", "fetched", "year"}, "لا يُحفظ إلا حقول الجدول (لا wifi ولا إعدادات الشاشة)"))
res.append(ok("secret" not in json.dumps(d) and "latitude" not in d, "الحقول الزائدة تُهمَل"))
d2 = mawaqit.parse("<html><script>var confData = " + json.dumps(conf) + ";</script></html>")
res.append(ok(d2["calendar"] == d["calendar"], "HTML فيه var confData مقروءاً ما زال يُقبل"))
nn = dict(conf); nn.pop("name")
res.append(ok(mawaqit.parse(json.dumps(nn))["name"] == "المسجد", "ملف بلا اسم ← «المسجد»"))

def bad(c, msg):
    try:
        mawaqit.parse(c if isinstance(c, str) else json.dumps(c)); return ok(False, msg)
    except ValueError:
        return ok(True, msg)
res.append(bad({**conf, "calendar": cal[:11]}, "شهر مفقود (11 شهراً) يُرفض"))
res.append(bad({**conf, "calendar": cal[:6] + [{}] * 6}, "أيام ناقصة (< 300) تُرفض"))
res.append(bad({**conf, "calendar": [{k: ["25:99" if i == 0 else v for i, v in enumerate(r)] for k, r in m.items()} for m in cal]}, "قيم وقت خاطئة تُرفض"))
res.append(bad({"name": "x"}, "JSON بلا calendar يُرفض"))
res.append(bad("<html><script type='application/octet-stream' id='screen-payload'>QUJD</script></html>", "الصفحة المشفّرة وحدها تُرفض برسالة واضحة"))
res.append(bad("{not json", "ملف تالف يُرفض"))

# 2) check_url
good = "https://mawaqit.net/fr/mosque-test"
res.append(ok(mawaqit.check_url(good) == good, "check_url يقبل رابط mawaqit.net"))
for u in ("http://mawaqit.net/fr/x", "https://evil.example/mawaqit.net/x", "https://mawaqit.net.evil.com/x", "https://cdn.mawaqit.net/x", "https://mawaqit.net/a b", "file:///etc/passwd"):
    try:
        mawaqit.check_url(u); res.append(ok(False, f"check_url يرفض {u}"))
    except ValueError:
        res.append(ok(True, f"check_url يرفض {u}"))

# 3) times_for كما قبل
t = mawaqit.times_for(d, date(2028, 2, 29))
res.append(ok(t == dict(zip(mawaqit.KEYS, ["05:10", "06:30", "12:20", "15:40", "18:05", "19:25"])) and mawaqit.times_for(None, date.today()) is None,
              "times_for يعطي الأوقات كما قبل (ويقبل 29 فبراير)"))
sd = Path(tempfile.mkdtemp()); mawaqit.save(sd, {**d, "url": good}); s = mawaqit.summary(mawaqit.load(sd))
res.append(ok(s["days"] == 366 and s["url"] == good, "الحفظ والملخص كما قبل"))

# 4) أمر المساعد
H = str(APP / "appliance/hsef-extras")
g = runpy.run_path(H, run_name="nomain")
for u in ("https://evil.example/x", "http://mawaqit.net/x", "", "https://mawaqit.net/x; id"):
    r = subprocess.run([sys.executable, H, "mawaqit-fetch", u], capture_output=True, text=True, env={**os.environ, "HSEF_EXTRAS_FAKE": "0"})
    if r.returncode == 0 or "bad Mawaqit URL" not in r.stderr:
        res.append(ok(False, f"المساعد يرفض الرابط {u!r}")); break
else:
    res.append(ok(True, "المساعد يعيد التحقق من الرابط (نطاق mawaqit.net وhttps فقط)"))

# مهلة: كروميوم مزيف ينام ← TimeoutError، لا عمليات متبقية، ومجلد التعريف يُحذف
tmp = Path(tempfile.mkdtemp())
fake = tmp / "fakechrome"; fake.write_text("#!/bin/sh\nsleep 300 &\nsleep 300\n"); fake.chmod(0o755)
before = set(Path(tempfile.gettempdir()).glob("hsef-mq-*"))
t0 = time.time()
try:
    g["mq_chromium_read"]("https://mawaqit.net/x", timeout=2, binary=str(fake), user=None); got = None
except TimeoutError:
    got = "timeout"
res.append(ok(got == "timeout" and time.time() - t0 < 8, "مهلة صريحة: كروميوم لا يرد ← TimeoutError خلال ثوانٍ"))
left = subprocess.run(["pgrep", "-f", str(fake)], capture_output=True, text=True).stdout.split()
res.append(ok(not left, "لا تبقى عمليات (قُتلت مجموعة العملية بما فيها الأبناء)"))
res.append(ok(set(Path(tempfile.gettempdir()).glob("hsef-mq-*")) == before, "مجلد ملف التعريف المؤقت يُحذف"))

# 5) كروميوم حقيقي (Playwright) مع صفحة محلية تضع window.confData متأخرة
CH = next(iter(sorted(Path("/opt/pw-browsers").glob("chromium-*/chrome-linux*/chrome"))), None)
if CH:
    page = ("<html><head><meta property='og:title' content='مسجد تجريبي'></head><body><script>setTimeout(function(){window.confData="
            + json.dumps(conf) + "},1500)</script></body></html>").encode()
    class H1(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(page)
        def log_message(self, *a): pass
    srv = HTTPServer(("127.0.0.1", 0), H1); threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        out = g["mq_chromium_read"](f"http://127.0.0.1:{srv.server_port}/", timeout=60, binary=str(CH), user=None, extra=("--no-sandbox",))
        dd = mawaqit._clean_conf(out)
        res.append(ok(sum(len(m) for m in dd["calendar"]) == 366 and dd["name"] == "مسجد تجريبي" and dd["jumua"] == "13:30",
                      "كروميوم حقيقي بلا واجهة يقرأ window.confData المتأخر: 366 يوماً والاسم من og:title"))
        res.append(ok(set(out) == {"name", "calendar", "iqamaCalendar", "jumua"}, "الناتج حقول الجدول فقط"))
    finally:
        srv.shutdown()
    res.append(ok(not subprocess.run(["pgrep", "-f", "hsef-mq-"], capture_output=True, text=True).stdout.strip(), "لا كروميوم متبقٍّ بعد القراءة"))
else:
    print("(لا كروميوم Playwright هنا: تخطي التجربة الحقيقية)")

# 6) الواجهة والمسار
js = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
res.append(ok("copy(JSON.stringify(confData))" in js and "Ctrl+S" not in js and ".json" in js, "الإرشاد الجديد (F12 ← copy(JSON.stringify(confData)))، لا «Ctrl+S»، ورفع .json"))
src = (APP / "homenas/mawaqit.py").read_text(encoding="utf-8")
res.append(ok("urllib" not in src and "mawaqit-fetch" in src, "الرابط يمر بالمساعد (كروميوم الجهاز) لا بطلب urllib"))
ex = Path(H).read_text(encoding="utf-8")
res.append(ok("--remote-debugging-pipe" in ex and "killpg" in ex and "rmtree(prof" in ex and "mawaqit-fetch" in ex.split('"""')[1], "المساعد: أنبوب DevTools، قتل المجموعة، حذف الملف المؤقت، وموثّق"))

# 7) حارس عام: كل ملفات واجهة المتصفح (ES modules) سليمة النحو؛ خطأ واحد يعطّل الصفحة كلها (تكرار `const` في tvadmin.js أسقط لوحة التحكم)
import shutil as _sh, subprocess as _sp, tempfile as _tf
_node = _sh.which("node")
if _node:
    _bad = []
    with _tf.TemporaryDirectory() as _d:
        for _f in sorted(list((APP / "static/js").rglob("*.js")) + list((APP / "static/tvapps").rglob("*.js"))):
            _m = Path(_d) / "x.mjs"; _m.write_bytes(_f.read_bytes())
            _r = _sp.run([_node, "--check", str(_m)], capture_output=True, text=True)
            if _r.returncode: _bad.append((_f.name, _r.stderr.strip().splitlines()[-1][:90] if _r.stderr.strip() else "?"))
    res.append(ok(not _bad, f"كل ملفات static/js سليمة النحو (ES module) ← {_bad}"))
else:
    print("(لا node هنا: تخطي فحص النحو)")

print(f"{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
