"""البند 111: «فحص الجاهزية» كان يقول «الإنترنت سليم» وصفحة التحديث معلّقة، لأنه يطلب github.com (لا IPv6 له) ولا يختبر
مصدر التحديث الفعلي raw.githubusercontent.com. الآن سطر «مصدر التحديث» يجرّب IPv4 وIPv6 كلاً على حدة ويشرح الحالة."""
import http.server, json, os, runpy, socket, subprocess, sys, tempfile, threading, time
from pathlib import Path

APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
HX = APP / "appliance/hsef-extras"
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(str(HX), run_name="nomain")
src = HX.read_text(encoding="utf-8")
from homenas import readiness

# خادم محلي على IPv4 يلعب دور المصدر
class Hd(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), Hd)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

real_gai, real_connect = socket.getaddrinfo, socket.socket.connect
local4 = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))
dead = socket.socket(); dead.bind(("127.0.0.1", 0)); dead_port = dead.getsockname()[1]; dead.close()   # منفذ مغلق
closed4 = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", dead_port))


def gai_returning(info):
    def f(host, p, fam=0, *a, **k):
        return [info]
    return f


# 1) probe_family: كل حالة بنوعها
pf = g["probe_family"]
socket.getaddrinfo = gai_returning(local4)
try:
    r_ok = pf("x", socket.AF_INET)
finally:
    socket.getaddrinfo = real_gai
res.append(ok(r_ok["ok"] and r_ok["kind"] == "ok" and "dns" in r_ok and "connect" in r_ok, f"اتصال ناجح ← kind=ok ({r_ok})"))

socket.getaddrinfo = gai_returning(closed4)
try:
    t0 = time.time(); r_ref = pf("x", socket.AF_INET); d_ref = time.time() - t0
finally:
    socket.getaddrinfo = real_gai
res.append(ok(not r_ref["ok"] and r_ref["kind"] == "fail" and d_ref < 2, f"منفذ مغلق ← يُرفض فوراً kind=fail ({d_ref:.2f}s)"))


def gai_none(*a, **k):
    raise socket.gaierror(-5, "No address associated with hostname")
socket.getaddrinfo = gai_none
try:
    r_no = pf("x", socket.AF_INET6)
finally:
    socket.getaddrinfo = real_gai
res.append(ok(not r_no["ok"] and r_no["kind"] == "noaddr", "لا عنوان IPv6 للاسم ← kind=noaddr (غير متاح، ليس عطلاً)"))

# يعلّق: الاتصال لا يعود (يُحاكى بانتهاء المهلة)
def hang_connect(self, addr):
    raise socket.timeout("timed out")
socket.getaddrinfo = gai_returning(local4)
socket.socket.connect = hang_connect
try:
    r_to = pf("x", socket.AF_INET)
finally:
    socket.socket.connect = real_connect
    socket.getaddrinfo = real_gai
res.append(ok(not r_to["ok"] and r_to["kind"] == "timeout", "الاتصال يعلّق ← kind=timeout (الحالة التي تبطّئ التحديث)"))

# 2) source_probe: العائلتان معاً (على التوازي) ويعود ضمن الحد الأقصى حتى لو علقت إحداهما.
#    البيئة قد تخلو من IPv6 في النواة، فيُحاكى مقبس IPv6 (الحالة الحقيقية على الوايفاي: الاتصال يعلّق ولا يعود).
real_sock = socket.socket
class FakeV6:
    def __init__(self, delay, exc):
        self.delay, self.exc = delay, exc
    def settimeout(self, t): pass
    def connect(self, addr):
        time.sleep(self.delay)
        raise self.exc
    def close(self): pass
def mk_sock(delay6, exc6):
    def mk(fam, *a, **k):
        if fam == socket.AF_INET6 and not k:
            return FakeV6(delay6, exc6)
        return real_sock(fam, *a, **k)
    return mk
def gai_by_family(host, p, fam=0, *a, **k):
    return [local4 if fam == socket.AF_INET else (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("::1", port, 0, 0))]
def slow_connect(self, addr):
    time.sleep(0.6)
    return real_connect(self, addr)
g["source_probe"].__globals__["https_probe"] = lambda *a, **k: {"ok": True, "kind": "ok"}   # البند 122: طلب HTTPS تختبره test_item122؛ هنا التوازي فقط
socket.getaddrinfo = gai_by_family
socket.socket.connect = slow_connect
socket.socket = mk_sock(0.6, socket.timeout("timed out"))
try:
    t0 = time.time(); sp = g["source_probe"](timeout=2, total=5); d_par = time.time() - t0
finally:
    socket.socket = real_sock
    socket.socket.connect = real_connect
    socket.getaddrinfo = real_gai
res.append(ok(sp["IPv4"]["ok"] and sp["IPv6"]["kind"] == "timeout" and d_par < 1.15,
              f"source_probe: IPv4 ينجح وIPv6 يعلّق، والعائلتان معاً ({d_par:.2f}s وليس مجموع الاثنتين)"))

def stuck_connect(self, addr):
    time.sleep(4)
    raise socket.timeout("timed out")
socket.getaddrinfo = gai_by_family
socket.socket.connect = stuck_connect
socket.socket = mk_sock(4, socket.timeout("timed out"))
try:
    t0 = time.time(); sp2 = g["source_probe"](timeout=9, total=1.0); d_cap = time.time() - t0
finally:
    socket.socket = real_sock
    socket.socket.connect = real_connect
    socket.getaddrinfo = real_gai
res.append(ok(d_cap < 2.2 and sp2["IPv4"]["kind"] == "timeout" and sp2["IPv6"]["kind"] == "timeout" and "error" in sp2["IPv6"],
              f"لو علقت العائلتان يعود الفحص ضمن الحد الأقصى ({d_cap:.1f}s) بنتيجة «لم يُجب»، لا انتظار بلا نهاية"))

# جهاز بلا IPv6 في النواة: إنشاء المقبس نفسه يفشل، ولا يجوز أن يسقط الفحص ولا تقرير الدعم
def no_v6(fam, *a, **k):
    if fam == socket.AF_INET6:
        raise OSError(97, "Address family not supported by protocol")
    return real_sock(fam, *a, **k)
socket.getaddrinfo = gai_by_family
socket.socket = no_v6
try:
    r_nov6 = g["probe_family"]("x", socket.AF_INET6)
    txt_nov6 = g["update_net_probe"]()
finally:
    socket.socket = real_sock
    socket.getaddrinfo = real_gai
res.append(ok(not r_nov6["ok"] and r_nov6["kind"] == "fail" and "IPv6:" in txt_nov6 and "Address family" in txt_nov6,
              "نواة بلا IPv6 ← kind=fail (غير متاح)، وتقرير الدعم لا يسقط ويكتب السبب"))

# 3) تقرير الدعم ما زال يحمل النص القديم (البند 109)
txt = g["update_net_probe"]()
res.append(ok("IPv4:" in txt and "IPv6:" in txt, "قسم update-net في تقرير الدعم بقي بصيغته"))

# 4) أمر readiness: يطلب المصدر الفعلي عند نجاح DNS، وطلب HTTPS وDNS كما كانا
body = src.split("def readiness():", 1)[1].split("\ndef ", 1)[0]
res.append(ok('out["source"] = source_probe()' in body and body.count("urlopen(") == 1 and "getaddrinfo(READY_HOST" in body,
              "الأمر يفحص المصدر الفعلي بعد DNS، ولا يزيد طلبات HTTPS"))
base = json.loads(subprocess.run([sys.executable, str(HX), "readiness"], capture_output=True, text=True,
                                 env={**os.environ, "HSEF_EXTRAS_FAKE": "1"}).stdout)
res.append(ok(isinstance(base.get("source"), dict) and "IPv4" in base["source"], "الوضع التجريبي يرجع «source» (للاختبار)"))

# 5) سطر «مصدر التحديث» في اللوحة
OK4 = {"ok": True, "kind": "ok", "dns": 0.0, "connect": 0.1}
rows = lambda s, upd=None: {r["key"]: r for r in readiness.evaluate({**base, "source": s}, upd or {"current": "2.1.5", "latest": "2.1.5", "signature": "ok", "available": False})}

r = rows({"IPv4": OK4, "IPv6": OK4})
res.append(ok(r["source"]["state"] == "ok" and "IPv4 وIPv6" in r["source"]["text"] and not r["source"]["fix"], "الاثنان يصلان ← ✅"))

r = rows({"IPv4": OK4, "IPv6": {"ok": False, "kind": "noaddr", "s": 0.0, "error": "x"}})
res.append(ok(r["source"]["state"] == "ok" and "IPv6 غير متاح" in r["source"]["text"], "IPv6 غير متاح (لا عنوان) ← ✅ ولا يُعدّ عطلاً"))

r = rows({"IPv4": OK4, "IPv6": {"ok": False, "kind": "fail", "s": 0.0, "error": "OSError Network is unreachable"}})
res.append(ok(r["source"]["state"] == "ok", "IPv6 يُرفض فوراً (الشبكة بلا IPv6) ← ✅"))

r = rows({"IPv4": OK4, "IPv6": {"ok": False, "kind": "timeout", "s": 4.0, "error": "timeout"}})
res.append(ok(r["source"]["state"] == "warn" and "يعلّق" in r["source"]["text"] and "IPv4 أولاً" in r["source"]["fix"]
              and r["internet"]["state"] == "ok",
              "IPv6 يعلّق وIPv4 يصل ← ⚠️ بشرح وحل، بينما «الإنترنت» ✅ (وهذا ما كان يضلّل)"))

r = rows({"IPv4": {"ok": False, "kind": "timeout", "s": 4.0, "error": "timeout"}, "IPv6": OK4})
res.append(ok(r["source"]["state"] == "bad" and "IPv4" in r["source"]["text"] and "فلاشة" in r["source"]["fix"], "IPv4 لا يصل ← ❌ مع «حدّث من فلاشة»"))

r = {x["key"]: x for x in readiness.evaluate({k: v for k, v in base.items() if k != "source"}, {"current": "2.1.5", "latest": "2.1.5", "signature": "ok", "available": False})}
res.append(ok("source" not in r and r["internet"]["state"] == "ok", "مساعد قديم بلا «source» ← لا سطر ولا خطأ"))

nodns = {**base, "dns": {"ok": False, "host": "raw.githubusercontent.com", "error": "Temporary failure"}, "https": None}
r = {x["key"]: x for x in readiness.evaluate(nodns)}
res.append(ok("source" not in r and r["dns"]["state"] == "bad", "DNS لا يعمل ← لا يُفحص المصدر (السبب الأول ظاهر)"))

off = {**base, "offline": True}; off.pop("dns"); off.pop("https")
r = {x["key"]: x for x in readiness.evaluate(off)}
res.append(ok("source" not in r, "وضع «بدون إنترنت» ← لا سطر للمصدر"))

# 6) سطر «التحديث» يعرض سبب الفشل
r = rows({"IPv4": OK4, "IPv6": OK4}, {"error": "انتهت مهلة البحث عن تحديث. تحقق من الإنترنت، أو حدّث من فلاشة."})
res.append(ok(r["update"]["state"] == "warn" and "انتهت مهلة" in r["update"]["text"] and r["update"]["fix"], "تعذّر فحص التحديث ← يُظهر السبب بالعربي لا عبارة عامة"))

# 7) كل ⚠️ و❌ بجملة حل، ولا حل بجانب ✅
allr = list(rows({"IPv4": OK4, "IPv6": {"ok": False, "kind": "timeout", "s": 4.0, "error": "t"}}).values())
res.append(ok(all(x["fix"] for x in allr if x["state"] in ("warn", "bad")) and not any(x["fix"] for x in allr if x["state"] == "ok"),
              "جملة حل بجانب كل ⚠️ و❌ فقط"))

srv.shutdown()
print(f"\n{sum(res)}/{len(res)} نجح")
