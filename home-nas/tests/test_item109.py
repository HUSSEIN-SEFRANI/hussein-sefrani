"""البند 109: «البحث عن تحديث» لا يعلّق لوحة التحكم: عناوين IPv4 أولاً (على وايفاي بعنوان IPv6 لا يخرج كان كل عنوان
يستهلك مهلته)، ومهلة كلية 40 ثانية بسبب واضح بالعربي، وفحص اتصال IPv4 وIPv6 في تقرير الدعم."""
import http.server, os, runpy, socket, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path

APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
src = Path(H).read_text(encoding="utf-8")

# 1) الترتيب: IPv4 أولاً ثم IPv6 احتياطاً، وتُعاد الدالة الأصلية بعد الخروج
real = socket.getaddrinfo
v6 = (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2606:50c0:8000::154", 443, 0, 0))
v4 = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("185.199.108.133", 443))
socket.getaddrinfo = lambda *a, **k: [v6, v4, v6]
try:
    with g["ipv4_first"]():
        inside = socket.getaddrinfo("x", 443)
    after = socket.getaddrinfo("x", 443)
finally:
    socket.getaddrinfo = real
res.append(ok([r[0] for r in inside] == [socket.AF_INET, socket.AF_INET6, socket.AF_INET6], "داخل ipv4_first: IPv4 أولاً ثم IPv6 احتياطاً (لا يُحذف)"))
res.append(ok(after == [v6, v4, v6], "بعد الخروج: ترتيب النظام كما كان"))

# 2) اتصال فعلي: الخادم على IPv4 والنظام يعرض IPv6 أولاً ← لا يُجرَّب IPv6 أصلاً
class Hd(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"hi")
    def log_message(self, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), Hd)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
tried = []
orig_connect = socket.socket.connect
def spy(self, addr):
    tried.append(self.family)
    if self.family == socket.AF_INET6:
        raise OSError("blackhole")           # IPv6 لا يخرج: لو جُرّب لضاعت المهلة
    return orig_connect(self, addr)
socket.socket.connect = spy
socket.getaddrinfo = lambda *a, **k: [(socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2606:50c0:8000::154", port, 0, 0)),
                                       (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))]
try:
    with g["ipv4_first"]():
        body = urllib.request.urlopen(f"http://example.test:{port}/", timeout=3).read()
finally:
    socket.socket.connect = orig_connect
    socket.getaddrinfo = real
    srv.shutdown()
res.append(ok(body == b"hi" and tried == [socket.AF_INET], f"الاتصال نجح بـIPv4 مباشرة ولم يُجرَّب IPv6 ← {tried}"))

# 3) المهلة الكلية: تطبع السبب وتنهي العملية بدل التعليق
code = ("import runpy,sys,time;g=runpy.run_path(sys.argv[1],run_name='nomain');"
        "g['deadline'](0.6,'cannot reach GitHub: timed out');time.sleep(30)")
t0 = time.time()
p = subprocess.run([sys.executable, "-c", code, H], capture_output=True, text=True, timeout=20)
res.append(ok(p.returncode == 1 and "hsef-extras: cannot reach GitHub: timed out" in p.stderr and time.time() - t0 < 10,
              f"deadline: تنتهي العملية خلال ثوانٍ مع السبب ← rc={p.returncode}"))

# 4) update_check والتنزيل يستعملان الاثنين
uc = src.split("def update_check():", 1)[1].split("\ndef ", 1)[0]
res.append(ok("deadline(40" in uc and "ipv4_first()" in uc and "wd.cancel()" in uc, "update_check: مهلة 40 ثانية وIPv4 أولاً وتُلغى المهلة عند النجاح"))
res.append(ok("with ipv4_first(), urllib.request.urlopen(r[\"url\"]" in src, "تنزيل الحزمة: IPv4 أولاً"))
res.append(ok("timeout=12).read())\n        v = str(d[\"version\"])" in src, "ملف latest.json الصغير: مهلة اتصال 12 ثانية لا 30"))

# 5) رسائل لوحة التحكم بالعربي
sysm = (APP / "homenas/system.py").read_text(encoding="utf-8")
ns = {}
exec(sysm.split("UPD_MSG = ", 1)[0].split("def _upd_msg", 1)[0][-0:] if False else "", ns)
m = sysm.split("UPD_MSG = ", 1)[1].split("\n}\n", 1)[0] + "\n}"
UPD = eval(m)
def upd_msg(out):
    msg = (out or "").split("hsef-extras:", 1)[-1].strip()
    for k, v in UPD.items():
        if k in msg:
            return v
    return msg or "error"
a = upd_msg("hsef-extras: cannot reach GitHub: timed out")
b = upd_msg("timeout")
res.append(ok("GitHub" in a and "فلاشة" in a and "timed out" not in a and "فلاشة" in b, "الأعطال تظهر بالعربي مع طريق «تحديث من فلاشة»"))
res.append(ok("error=_upd_msg(out)" in sysm.split("def update_info", 1)[1].split("\ndef ", 1)[0], "بطاقة التحديث تستعمل الرسالة العربية"))

# 6) تقرير الدعم
sr = src.split("def support_report", 1)[1].split("\ndef ", 1)[0]
res.append(ok('out["update-net"]' in sr and "update_net_probe()" in sr, "تقرير الدعم فيه قسم update-net"))
probe = g["update_net_probe"]
fam_seen = []
real_gai = socket.getaddrinfo
def fake_gai(host, port, fam=0, *a, **k):
    fam_seen.append(fam)
    raise socket.gaierror("no dns (test)")
socket.getaddrinfo = fake_gai
try:
    txt = probe()
finally:
    socket.getaddrinfo = real_gai
res.append(ok("IPv4:" in txt and "IPv6:" in txt and fam_seen == [socket.AF_INET, socket.AF_INET6], f"الفحص يجرّب IPv4 وIPv6 كلاً على حدة ويسجّل الفشل بلا انهيار ← {txt.splitlines()[0][:60]}"))

print(f"\n{sum(res)}/{len(res)} نجح")
