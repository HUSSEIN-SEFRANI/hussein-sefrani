"""البند 122: كشف سبب فشل «البحث عن تحديث» (الخطأ الحقيقي، فحص HTTPS كامل، مقارنة الساعة) + خيار «وقت الإنترنت»."""
import http.server, io, json, os, runpy, socket, ssl, subprocess, sys, tempfile, threading, time, contextlib, urllib.request
from pathlib import Path

APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
G = g["latest_release"].__globals__   # run_path يعيد نسخة؛ التعديل يجب أن يكون في قاموس الوحدة الحقيقي
T = Path(tempfile.mkdtemp())

# شهادة موقّعة ذاتياً لخادم TLS محلي مزيف
subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", str(T / "k.pem"), "-out", str(T / "c.pem"), "-days", "2",
                "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1"], capture_output=True, check=True)
trust = ssl.create_default_context(cafile=str(T / "c.pem"))
BODY = json.dumps({"version": "9.9", "file": "x.tar.gz", "sha256": "ab", "sig": "zz"}).encode()
MODE = {"status": 200, "body": BODY, "date": None, "garbage": False}


class Hd(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(MODE["status"])
        if MODE["date"]:
            self.send_header("Date", MODE["date"])
        self.send_header("Content-Length", str(len(MODE["body"])))
        self.end_headers()
        self.wfile.write(MODE["body"])

    def log_message(self, *a): pass


def serve(tls):
    srv = http.server.HTTPServer(("127.0.0.1", 0), Hd)
    if tls:
        cx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); cx.load_cert_chain(str(T / "c.pem"), str(T / "k.pem"))
        srv.socket = cx.wrap_socket(srv.socket, server_side=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


tls_srv, plain_srv = serve(True), serve(False)
tport, pport = tls_srv.server_address[1], plain_srv.server_address[1]

# 1) تصنيف الأخطاء الحقيقية
import urllib.error
mk = lambda **k: urllib.error.HTTPError("u", k["code"], "msg", {}, None)
kinds = {
    "cert": ssl.SSLCertVerificationError("CERTIFICATE_VERIFY_FAILED certificate is not yet valid"),
    "tls": ssl.SSLError("handshake failure"),
    "http403": mk(code=403), "http429": mk(code=429), "http": mk(code=500),
    "timeout": socket.timeout("timed out"),
    "dns": urllib.error.URLError(socket.gaierror(-2, "Name or service not known")),
    "refused": ConnectionRefusedError(111, "Connection refused"),
    "badfile": json.JSONDecodeError("bad", "x", 0), "other": RuntimeError("boom"),
}
bad = [k for k, e in kinds.items() if g["err_kind"](e) != k]
res.append(ok(not bad, f"err_kind يصنّف كل الأنواع التسعة ← {bad or 'سليم'}"))
res.append(ok(g["err_kind"](urllib.error.URLError(ssl.SSLCertVerificationError("CERTIFICATE_VERIFY_FAILED"))) == "cert", "URLError يُفتح للوصول إلى سبب الشهادة"))
t = g["err_text"](kinds["cert"])
res.append(ok(t.startswith("SSLCertVerificationError:") and "\n" not in t, f"نص الخطأ: النوع ثم الرسالة بسطر واحد ← {t[:50]}"))

# 2) latest_release يُظهر السبب الحقيقي لكل حالة (لا يبتلعه)
G["SIG_ENFORCE"] = True


def run_latest(url):
    G["UPDATES"] = url
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            g["latest_release"]()
            return None
        except SystemExit:
            return err.getvalue()


MODE.update(status=403, body=b"no")
o = run_latest(f"http://127.0.0.1:{pport}")
res.append(ok(o and "[http403]" in o and "HTTPError 403" in o and "cannot read the signed update file" in o, "رد 403 ← [http403] ويُذكر HTTPError 403"))
MODE.update(status=429)
o = run_latest(f"http://127.0.0.1:{pport}")
res.append(ok(o and "[http429]" in o, "رد 429 ← [http429]"))
MODE.update(status=200, body=b"<html>not json")
o = run_latest(f"http://127.0.0.1:{pport}")
res.append(ok(o and "[badfile]" in o, "ملف غير صالح ← [badfile]"))
MODE.update(status=200, body=BODY, date=time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime(time.time() - 7200)))
o = run_latest(f"https://127.0.0.1:{tport}")
res.append(ok(o and "[cert]" in o and "SSLCertVerificationError" in o and "clock=+" in o and 7000 < int(o.split("clock=+")[1].split()[0]) < 7400,
              "شهادة مرفوضة ← [cert] مع فرق الساعة عن ترويسة Date (متقدمة ساعتين)"))
s = socket.socket(); s.bind(("127.0.0.1", 0)); dead = s.getsockname()[1]; s.close()
o = run_latest(f"http://127.0.0.1:{dead}")
res.append(ok(o and "[refused]" in o, "اتصال مرفوض ← [refused]"))
srv_to = socket.socket(); srv_to.bind(("127.0.0.1", 0)); srv_to.listen(1); tp = srv_to.getsockname()[1]
import urllib.request as ur
real_open = ur.urlopen
ur.urlopen = lambda req, timeout=None: real_open(req, timeout=0.5)
o = run_latest(f"http://127.0.0.1:{tp}")
ur.urlopen = real_open; srv_to.close()
res.append(ok(o and "[timeout]" in o, "مهلة ← [timeout]"))

# 3) فحص HTTPS الكامل بالخادم المحلي المزيف
G["sig_state"] = lambda d: "ok"
MODE.update(status=200, body=BODY, date=time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime(time.time() - 90)))
r = g["https_probe"]("127.0.0.1", "/latest.json", socket.AF_INET, 5, tport, trust, verify_sig=True)
res.append(ok(r["ok"] and r["status"] == 200 and r["tls"] and r["bytes"] == len(BODY) and r["sig"] == "ok", f"HTTPS كامل: حالة 200 وTLS وحجم {r['bytes']} وتوقيع ok"))
res.append(ok(r["skew"] is not None and 80 <= r["skew"] <= 100, f"فرق الساعة من ترويسة Date = {r['skew']} ث (الخادم متأخر 90 ث)"))
r = g["https_probe"]("127.0.0.1", "/latest.json", socket.AF_INET, 5, tport, None)
res.append(ok(not r["ok"] and r["kind"] == "cert" and not r["tls"], "شهادة غير موثوقة ← kind=cert وTLS فشل"))
MODE.update(status=403, body=b"x")
r = g["https_probe"]("127.0.0.1", "/", socket.AF_INET, 5, tport, trust)
res.append(ok(not r["ok"] and r["kind"] == "http403" and r["status"] == 403 and r["tls"], "رد 403 بمصافحة ناجحة ← kind=http403 وTLS نجح"))
G["sig_state"] = lambda d: "bad"
MODE.update(status=200, body=BODY)
r = g["https_probe"]("127.0.0.1", "/", socket.AF_INET, 5, tport, trust, verify_sig=True)
res.append(ok(r["ok"] and r["sig"] == "bad", "توقيع خاطئ يظهر sig=bad"))
r = g["https_probe"]("127.0.0.1", "/", socket.AF_INET6, 2, dead, None)
res.append(ok(not r["ok"] and "error" in r, "عائلة بلا مسار: يعيد الفشل بلا استثناء"))
res.append(ok("متقدمة 120" in g["skew_text"](120) and "مطابقة" in g["skew_text"](2) and "متأخرة 30" in g["skew_text"](-30), "نص مقارنة الساعة (متقدمة/متأخرة/مطابقة)"))

# 4) تقرير الدعم وفحص الجاهزية يستعملان الفحص الكامل لكل عائلة
fake_h = {"ok": True, "kind": "ok", "status": 200, "tls": True, "bytes": 321, "sig": "ok", "skew": 45, "ms": 12}
G["probe_family"] = lambda host, fam, timeout=4.0: {"ok": True, "kind": "ok", "dns": 0.1, "connect": 0.1}
G["https_probe"] = lambda *a, **k: dict(fake_h)
txt = g["update_net_probe"]()
res.append(ok("IPv4 HTTPS: الحالة 200" in txt and "IPv6 HTTPS: الحالة 200" in txt and "TLS نجح" in txt and "321 بايت" in txt and "التوقيع ok" in txt, "update-net: سطر HTTPS كامل لكل من IPv4 وIPv6"))
res.append(ok("الساعة: ساعة الجهاز متقدمة 45 ث" in txt, "update-net: سطر مقارنة الساعة"))
sp = g["source_probe"]()
res.append(ok(sp["IPv4"]["https"]["status"] == 200 and sp["IPv6"]["https"]["bytes"] == 321, "source_probe يرفق https لكل عائلة"))
from homenas import readiness
row = readiness._source({"IPv4": {**sp["IPv4"]}, "IPv6": {**sp["IPv6"]}})
res.append(ok(row["state"] == "ok" and "HTTPS 200" in row["text"] and "321 بايت" in row["text"], f"الجاهزية: سليم ← {row['text'][:60]}"))
v4 = {"ok": True, "dns": .1, "connect": .1, "https": {"ok": False, "kind": "http403", "status": 403, "tls": True, "bytes": 2}}
row = readiness._source({"IPv4": v4, "IPv6": {"ok": False, "kind": "noaddr"}})
res.append(ok(row["state"] == "bad" and "403" in row["text"] and "المصافحة الآمنة نجحت" in row["text"], f"الجاهزية: 403 رغم نجاح الاتصال ← bad ({row['text'][:50]})"))
v4 = {"ok": True, "dns": .1, "connect": .1, "https": {"ok": False, "kind": "cert", "tls": False, "bytes": 0}}
row = readiness._source({"IPv4": v4, "IPv6": {"ok": False, "kind": "noaddr"}})
res.append(ok(row["state"] == "bad" and "شهادة" in row["text"] and "فشلت" in row["text"], "الجاهزية: شهادة مرفوضة ← bad مع سبب"))
v4 = {"ok": True, "dns": .1, "connect": .1, "https": {"ok": True, "status": 200, "tls": True, "bytes": 9, "sig": "bad"}}
row = readiness._source({"IPv4": v4, "IPv6": {"ok": False, "kind": "noaddr"}})
res.append(ok(row["state"] == "warn" and "توقيعه غير صحيح" in row["text"], "الجاهزية: توقيع غير صحيح ← warn"))

# 5) رسائل المستخدم والتفاصيل التقنية في الخادم
from homenas import system
raw = "hsef-extras: cannot read the signed update file (latest.json) [%s] X: y"
msgs = {k: system._upd_msg(raw % k) for k in ("cert", "tls", "http403", "http429", "http", "timeout", "dns", "refused", "badfile")}
res.append(ok(len(set(msgs.values())) == 9 and all(m and "cannot" not in m for m in msgs.values()), "رسالة عربية مفهومة مختلفة لكل نوع من الأنواع التسعة"))
res.append(ok("ساعة" in msgs["cert"] and "403" in msgs["http403"] and "429" in msgs["http429"], "رسائل الشهادة والـ403 والـ429 تسمّي السبب"))
m = system._upd_msg((raw % "cert") + " clock=+7200")
res.append(ok("ساعة الجهاز خاطئة" in m, "شهادة مع فرق ساعة كبير ← «ساعة الجهاز خاطئة»"))
m2 = system._upd_msg((raw % "cert") + " clock=+3")
res.append(ok(m2 == system.UPD_KIND_MSG["cert"], "فرق ساعة صغير لا يلوم الساعة"))
res.append(ok(system._upd_msg("hsef-extras: cannot read the signed update file (latest.json)").startswith("تعذّرت قراءة"), "الصيغة القديمة (بلا تصنيف) ما زالت تعمل"))
d = system._upd_detail((raw % "cert") + " clock=-45")
res.append(ok(d["clock_skew"] == -45 and "[cert]" in d["detail"] and "hsef-extras" not in d["detail"], "التفاصيل التقنية: الخطأ الحقيقي وفرق الساعة"))
sj = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok("r.detail || e" in sj and "r.clock_skew" in sj, "بطاقة التحديث تعرض detail وفرق الساعة"))

# 6) وقت الإنترنت: تشغيل/إيقاف/الحالة/مزامنة (hsef-extras في وضع الاختبار)
env = {**os.environ, "HSEF_EXTRAS_FAKE": "1", "HSEF_NTP_FILE": str(T / "ntp.json")}
ex = lambda *a: subprocess.run([sys.executable, H, *a], capture_output=True, text=True, env=env)
st = json.loads(ex("sys-status").stdout)
res.append(ok(st["ntp"] is False and st["ntp_synced"] is False and st["ntp_available"] is True, "الحالة الأولى: مطفأ (الافتراضي لم يتغيّر)"))
res.append(ok(ex("ntp-sync").returncode != 0, "«زامن الآن» والمزامنة مطفأة ← رفض"))
res.append(ok(ex("ntp", "on").returncode == 0, "تشغيل وقت الإنترنت"))
st = json.loads(ex("sys-status").stdout)
res.append(ok(st["ntp"] is True and st["ntp_synced"] is True and st["ntp_last"], f"بعد التشغيل: مفعّل ومتزامن وآخر مزامنة {st['ntp_last']}"))
res.append(ok(ex("ntp-sync").returncode == 0, "«زامن الآن» والمزامنة مفعّلة ← ينجح"))
res.append(ok(ex("ntp", "off").returncode == 0 and json.loads(ex("sys-status").stdout)["ntp"] is False, "إيقاف وقت الإنترنت"))
src = Path(H).read_text(encoding="utf-8")
res.append(ok('die("offline mode is on")' in src and "OFFLINE_FLAG.exists()" in src[src.index("def ntp_set"):src.index("def ntp_sync")], "وضع «بدون إنترنت» يمنع تشغيل وقت الإنترنت (البند 57)"))
res.append(ok("set-ntp" in src and src.count('"timedatectl", "set-ntp", "false"') >= 2, "ضبط الوقت يدوياً وتشغيل وضع بدون إنترنت ما زالا يوقفان NTP"))

# 7) الخادم: المسارات (helper مزيف)
from werkzeug.security import generate_password_hash
from homenas import create_app, sysadmin
from homenas.core import connect, Paths
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('baba',?,1,'x')", (generate_password_hash("p"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
calls = []
sysadmin.helper = lambda *a, **k: calls.append(a) or ""
sysadmin.is_offline = lambda: False
r = c.post("/api/admin/ntp", json={"on": True}); r2 = c.post("/api/admin/ntp", json={"on": False}); r3 = c.post("/api/admin/ntp/sync", json={})
res.append(ok(r.status_code == r2.status_code == r3.status_code == 200 and calls == [("ntp", "on"), ("ntp", "off"), ("ntp-sync",)], f"المسارات تستدعي المساعد بالأوامر الصحيحة ← {calls}"))
sysadmin.is_offline = lambda: True
r = c.post("/api/admin/ntp", json={"on": True})
res.append(ok(r.status_code == 400 and "بدون إنترنت" in r.get_json()["error"] and len(calls) == 3, "في وضع «بدون إنترنت» يُرفض التشغيل برسالة"))
res.append(ok(c.post("/api/admin/ntp", json={"on": False}).status_code == 200, "إيقاف الوقت مسموح في وضع «بدون إنترنت»"))

# 8) الواجهة واللغات الثلاث
dv = (APP / "static/js/apps/device.js").read_text(encoding="utf-8")
res.append(ok("name=ntp" in dv and "/api/admin/ntp'" in dv and "/api/admin/ntp/sync" in dv and "ntp_synced" in dv and "ntp_last" in dv and "data-x=sync" in dv
              and "يتصل الجهاز بخوادم الوقت" in dv, "بطاقة الوقت: مفتاح وحالة وآخر مزامنة وزر مزامنة وشرح الاتصال الخارجي"))
node = subprocess.run(["node", "-e", "global.window={};require('./static/js/i18n-more.js');console.log(JSON.stringify(window.I18N_DICT))"],
                      capture_output=True, text=True)
D = json.loads(node.stdout)
need = ["وقت الإنترنت", "زامن الآن", "الساعة متزامنة الآن", "لم تتزامن بعد", "آخر مزامنة:", *system.UPD_KIND_MSG.values(),
        "عند تشغيله يتصل الجهاز بخوادم الوقت على الإنترنت ليضبط ساعته وحده (لا يُرسل أي بيانات عنك). وهو مطفأ ما لم تشغّله، ولا يعمل في وضع «بدون إنترنت».",
        "ساعة الجهاز متقدمة عن ساعة الخادم بـ", "ساعة الجهاز متأخرة عن ساعة الخادم بـ"]
miss = [n[:30] for n in need if not (isinstance(D.get(n), list) and len(D[n]) >= 2 and D[n][0] and D[n][1])]
res.append(ok(not miss, f"كل النصوص الجديدة لها ترجمة إنجليزية وفرنسية ← {miss or 'كاملة'}"))
res.append(ok(D["وقت الإنترنت"][0] == "Internet time" and D["وقت الإنترنت"][1] == "Heure par Internet", "عيّنة: وقت الإنترنت بالإنجليزية والفرنسية"))
cl = [k for k in D if k.startswith("ساعة الجهاز خاطئة (")]
res.append(ok(len(cl) == 1 and "5 minutes" in D[cl[0]][0] and "5 minutes" in D[cl[0]][1], "رسالة «الساعة خاطئة» مترجمة"))

print(f"\n{sum(res)}/{len(res)} نجح")
