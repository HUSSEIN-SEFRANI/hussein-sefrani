"""البند 145: تثبيت العنوان يحفظ خوادم DNS الراوتر الفعلية، وشريط تأكيد بعدّاد، وتأكيد تلقائي صارم، وDNS وحده بلا مؤقت."""
import json, os, re, runpy, sys, tempfile, types
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
g = g["net_set"].__globals__
tmp = Path(tempfile.mkdtemp())
for k, name in (("IFACES", "interfaces"), ("IFACES_BAK", "interfaces.bak"), ("WIFI_FILE", "hsef-wifi"), ("WIFI_BAK", "hsef-wifi.bak"),
                ("WIFI_CONF", "hsef-wifi.conf"), ("WIFI_CONF_BAK", "wc.bak"), ("RESOLV", "resolv.conf"), ("RESOLV_BAK", "resolv.bak"),
                ("NET_PENDING", "pending.json"), ("DNS_FILE", "dns.json"), ("DNS_BAK", "dns.bak"), ("DHCPCD_DNS", "dhcpcd-dns")):
    g[k] = tmp / name
(tmp / "dhcpcd-dns").mkdir()
g["wired_iface"] = lambda: "eno1"
g["iface_kind"] = lambda n: "wired"
g["arp_probe"] = lambda i, a: []
g["ensure_dns_hook"] = lambda: None
g["net_snapshot"] = lambda k: None
g["net_up_cmd"] = lambda *a: "true"
calls = []
g["run"] = lambda *a, **k: calls.append(a)
g["subprocess"] = types.SimpleNamespace(run=lambda *a, **k: calls.append(a) or types.SimpleNamespace(stdout="", stderr="", returncode=0))
apply_calls = []
g["dns_apply"] = lambda *a, **k: apply_calls.append(1) or []
g["_time"] = types.SimpleNamespace(time=lambda: 1000.0, sleep=lambda s: None)
DOC_R1, DOC_R2, GW = "198.51.100.53", "198.51.100.54", "192.0.2.1"
dns = lambda: json.loads((tmp / "dns.json").read_text()) if (tmp / "dns.json").exists() else {}
reset = lambda: [f.unlink() for f in tmp.iterdir() if f.is_file()]

# ١) DHCP حالياً + ثابت مع «من الراوتر» ← خوادم DHCP لا البوابة
(tmp / "interfaces").write_text("auto lo\niface lo inet loopback\n\nallow-hotplug eno1\niface eno1 inet dhcp\n")
(tmp / "dhcpcd-dns" / "eno1.dhcp").write_text(f"nameserver {DOC_R1}\nnameserver {DOC_R2}\n")
g["net_set"]("static", "192.0.2.50", "24", GW, "@router", "eno1")
d = dns()
res.append(ok(d.get("@router") == {"eno1": [DOC_R1, DOC_R2]} and "eno1" not in d, f"ثابت + «من الراوتر» ← يحفظ خوادم DHCP لا البوابة: {d}"))
pend = json.loads((tmp / "pending.json").read_text())
res.append(ok(pend["mode"] == "static" and pend["ip"] == "192.0.2.50" and pend["ts"] == 1000 and pend["wait"] == 180, "المؤقت المعلَّق فيه وقت البدء والمهلة (للعدّاد)"))
res.append(ok(g["dns_effective"]("eno1") == [DOC_R1, DOC_R2], "dns_apply يستعمل المحفوظ (من الراوتر) عند غياب DHCP"))
ports = g["net_ports"]([{"ifname": "eno1", "flags": ["UP"], "operstate": "UP", "addr_info": [{"family": "inet", "local": "192.0.2.50", "prefixlen": 24}]}],
                       [{"gateway": GW, "dev": "eno1"}])
p = ports[0]
res.append(ok(p["mode"] == "static" and p["dns_mode"] == "pinned" and p["dns"] == [DOC_R1, DOC_R2], f"العرض: dns_mode=pinned (غير «manual»): {p['dns_mode']}"))

# ٢) إعادة الحفظ (ثابت أصلاً بالعنوان نفسه) لا تستبدل المحفوظ، ولا تبدأ مؤقتاً (DNS وحده)
(tmp / "dhcpcd-dns" / "eno1.dhcp").unlink()
calls.clear(); (tmp / "pending.json").unlink()
g["net_set"]("static", "192.0.2.50", "24", GW, "@router", "eno1")
res.append(ok(dns().get("@router") == {"eno1": [DOC_R1, DOC_R2]}, "إعادة الحفظ لا تستبدل المحفوظ بالبوابة"))
# ٣) تغيير DNS وحده بلا مؤقت ولا ifdown
res.append(ok(not (tmp / "pending.json").exists() and not calls and apply_calls, "DNS وحده: لا NET_PENDING ولا systemd-run ولا إعادة تشغيل منفذ، ويُطبَّق فوراً"))
g["net_set"]("static", "192.0.2.50", "24", GW, "203.0.113.9", "eno1")
d = dns()
res.append(ok(d.get("eno1") == ["203.0.113.9"] and "@router" not in d and not (tmp / "pending.json").exists(), f"DNS يدوي على الثابت نفسه ← يدوي بلا مؤقت: {d}"))
# ٤) تغيير العنوان فعلاً ← مؤقت كما كان، واليدوي كما كان
g["net_set"]("static", "192.0.2.60", "24", GW, "203.0.113.9", "eno1")
res.append(ok((tmp / "pending.json").exists() and dns().get("eno1") == ["203.0.113.9"], "تغيير العنوان فعلاً ← مؤقت الرجوع كما كان، وDNS اليدوي كما كان"))
# ٥) لا DHCP ولا محفوظ ← البوابة
reset()
(tmp / "interfaces").write_text("allow-hotplug eno1\niface eno1 inet dhcp\n")
g["net_set"]("static", "192.0.2.70", "24", GW, "@router", "eno1")
res.append(ok(dns().get("@router") == {"eno1": [GW]}, "لا خوادم من DHCP ← الرجوع إلى البوابة"))
# ٦) الرجوع الآمن يعيد ملف DNS كله (وفيه المحفوظ)
reset()
(tmp / "interfaces").write_text("allow-hotplug eno1\niface eno1 inet dhcp\n")
(tmp / "dns.json").write_text(json.dumps({"eno1": ["203.0.113.1"]}))
(tmp / "dhcpcd-dns" / "eno1.dhcp").write_text(f"nameserver {DOC_R1}\n")
g["net_set"]("static", "192.0.2.80", "24", GW, "@router", "eno1")
g["net_restore_files"]()
res.append(ok(dns() == {"eno1": ["203.0.113.1"]} and not (tmp / "pending.json").exists(), "الرجوع التلقائي يعيد DNS القديم كما كان (البنود 91/108)"))
# ٧) ملف قديم: ثابت + DNS بوابة (يدوي) يبقى يعمل ويقرأ كما كان
reset()
(tmp / "dns.json").write_text(json.dumps({"eno1": [GW]}))
res.append(ok(g["dns_manual"]() == {"eno1": [GW]} and g["dns_pinned"]() == {} and g["dns_effective"]("eno1") == [GW], "الملف القديم يُقرأ كما كان"))
g["dns_set_manual"]("wlan0", ["203.0.113.5"])
res.append(ok(dns() == {"eno1": [GW], "wlan0": ["203.0.113.5"]}, "dns_set_manual لا يكسر الملف القديم"))
(tmp / "interfaces").write_text(f"allow-hotplug eno1\niface eno1 inet static\n    address 192.0.2.50/24\n    gateway {GW}\n")
g["net_set"]("static", "192.0.2.50", "24", GW, "@router", "eno1")
res.append(ok(dns().get("@router") == {"eno1": [GW]} and "eno1" not in dns(), "ثابت قديم + DNS بوابة، وأعاد المدير الحفظ ← يتحوّل «مثبَّتاً» دون فقد"))
# ٨) DHCP أصلاً: DNS وحده بلا مؤقت
reset(); calls.clear(); apply_calls.clear()
(tmp / "interfaces").write_text("allow-hotplug eno1\niface eno1 inet dhcp\n")
g["net_set"]("dhcp", dns="203.0.113.7", iface="eno1")
res.append(ok(dns().get("eno1") == ["203.0.113.7"] and not (tmp / "pending.json").exists() and not calls, "DHCP بلا تغيير في الطريقة + DNS ← بلا مؤقت"))
# ٩) من ثابت إلى DHCP ← مؤقت كما كان
(tmp / "interfaces").write_text(f"allow-hotplug eno1\niface eno1 inet static\n    address 192.0.2.50/24\n    gateway {GW}\n")
g["net_set"]("dhcp", dns="", iface="eno1")
res.append(ok((tmp / "pending.json").exists(), "تغيير الطريقة (ثابت←DHCP) يبدأ مؤقت الرجوع"))

# ---------------------------------------------------------------- التأكيد التلقائي (السيرفر)
os.environ["HOMENAS_NET_PENDING"] = str(tmp / "srv-pending.json")
import homenas.sysadmin as sa
adm, kid = {"is_admin": 1}, {"is_admin": 0}
P = {"mode": "static", "ip": "192.0.2.60", "iface": "eno1", "left": 100}
res.append(ok(sa.net_auto_confirm_ok(P, "192.0.2.60", "192.0.2.10", adm), "مدير + العنوان الجديد نفسه + جهاز في الشبكة ← يؤكَّد"))
res.append(ok(sa.net_auto_confirm_ok(P, "192.0.2.60:8080", "192.0.2.10", adm), "مع رقم منفذ ← يؤكَّد"))
res.append(ok(not sa.net_auto_confirm_ok(P, "192.0.2.50", "192.0.2.10", adm), "الطلب إلى العنوان القديم ← لا"))
res.append(ok(not sa.net_auto_confirm_ok(P, "homeanab.local", "192.0.2.10", adm), "الطلب باسم الجهاز لا بالعنوان ← لا"))
res.append(ok(not sa.net_auto_confirm_ok(P, "192.0.2.60", "192.0.2.10", kid), "غير مدير ← لا"))
res.append(ok(not sa.net_auto_confirm_ok(P, "192.0.2.60", "192.0.2.10", None), "بلا جلسة ← لا"))
res.append(ok(not sa.net_auto_confirm_ok(P, "192.0.2.60", "127.0.0.1", adm), "من loopback ← لا"))
res.append(ok(not sa.net_auto_confirm_ok(P, "192.0.2.60", "192.0.2.10", adm, proxied=True), "عبر وسيط (X-Forwarded-For) ← لا"))
res.append(ok(not sa.net_auto_confirm_ok({**P, "mode": "dhcp", "ip": None}, "192.0.2.60", "192.0.2.10", adm), "تغيير بلا عنوان ثابت معلَّق ← لا"))
res.append(ok(not sa.net_auto_confirm_ok({**P, "mode": "band", "ip": None}, "192.0.2.60", "192.0.2.10", adm), "تغيير نطاق الوايفاي ← لا"))
res.append(ok(not sa.net_auto_confirm_ok(None, "192.0.2.60", "192.0.2.10", adm), "لا شيء معلَّق ← لا"))

# تدفق كامل عبر Flask
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
import time as _t
dd = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(dd / "d"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('admin',?,1,'2026-01-01T00:00:00','adult')", (generate_password_hash("x"),))
db.commit()
helper_calls = []
sa.available = lambda: True
sa.helper = lambda *a, **k: helper_calls.append(a) or ""
pf = tmp / "srv-pending.json"
with app.test_client() as c:
    with app.app_context():
        from homenas.core import get_db
        row = get_db().execute("SELECT id, password_hash FROM users WHERE is_admin=1 LIMIT 1").fetchone()
    for hst in ("192.0.2.99", "192.0.2.60", "localhost"):   # الكوكي لكل عنوان (كما في المتصفح)
        with c.session_transaction(base_url=f"http://{hst}/") as s_:
            s_["uid"] = row["id"]; s_["pwv"] = row["password_hash"][-12:]
    pf.write_text(json.dumps({"iface": "eno1", "kind": "wired", "mode": "static", "ip": "192.0.2.60", "ts": int(_t.time()), "wait": 180}))
    r = c.get("/api/admin/net/pending", base_url="http://192.0.2.99/", environ_overrides={"REMOTE_ADDR": "192.0.2.10"})
    j = r.get_json() or {}
    res.append(ok(r.status_code == 200 and j.get("pending", {}).get("ip") == "192.0.2.60" and 0 < j["pending"]["left"] <= 180, f"نقطة العدّاد: {j}"))
    res.append(ok(helper_calls == [], "الطلب إلى عنوان آخر (القديم) لا يؤكد"))
    c.get("/api/admin/net/pending", base_url="http://192.0.2.60/", environ_overrides={"REMOTE_ADDR": "127.0.0.1"})
    res.append(ok(helper_calls == [], "من loopback لا يؤكد"))
    c.get("/api/admin/net/pending", base_url="http://192.0.2.60/", environ_overrides={"REMOTE_ADDR": "192.0.2.10"}, headers={"X-Forwarded-For": "198.51.100.9"})
    res.append(ok(helper_calls == [], "عبر وسيط لا يؤكد"))
    c.get("/api/admin/net/pending", base_url="http://192.0.2.60/", environ_overrides={"REMOTE_ADDR": "192.0.2.10"})
    res.append(ok(helper_calls == [("net-confirm",)], f"المدير بجلسة صالحة من العنوان الجديد ← net-confirm: {helper_calls}"))
with app.test_client() as c2:
    helper_calls.clear()
    c2.get("/api/admin/net/pending", base_url="http://192.0.2.60/", environ_overrides={"REMOTE_ADDR": "192.0.2.10"})
    res.append(ok(helper_calls == [], "بلا جلسة (لم يسجّل دخولاً) ← لا تأكيد"))
pf.unlink()
with app.test_client() as c3:
    r = c3.get("/api/admin/net/pending")
    res.append(ok(r.status_code in (401, 403), "نقطة العدّاد للمدير فقط"))

# ---------------------------------------------------------------- الواجهة: الشريط في كل الأقسام + تسميات
dev = (APP / "static/js/apps/device.js").read_text(encoding="utf-8")
sysjs = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok("export async function netPendingBar" in dev and "/api/admin/net/pending" in dev and "setInterval" in dev and "np-left" in dev,
              "شريط التأكيد بعدّاد تنازلي"))
res.append(ok("netPendingBar(el)" in sysjs and "import { deviceSection, netPendingBar }" in sysjs, "الشريط في رأس كل قسم من لوحة التحكم (ومنها كل تبويبات الشبكة)"))
res.append(ok("data-x=\"confirm\"" in dev and dev.count('data-x="confirm"') == 1, "زر التأكيد في الشريط وحده (لا نسخة ثانية في «الاتصال»)"))
res.append(ok("مثبَّت" in dev and "pinned" in dev, "العرض يميّز «من الراوتر، مثبَّت» عن «يدوي»"))
src = (APP / "homenas/sysadmin.py").read_text(encoding="utf-8")
res.append(ok('dns = "@router"' in src and "net_pending_info" in src, "الخلفية ترسل «@router» لا البوابة"))
ch = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
# السطر في «قيد التحضير» قبل الإصدار، ثم ينتقل إلى قسم الإصدار نفسه (v2.1.15): نقبل أيّاً منهما
sec = ch[ch.index("## قيد التحضير"):].split("\n## ", 1)[0] if "## قيد التحضير" in ch else ""
sec += ch[ch.index("## v2.1.15"):].split("\n## ", 1)[0] if "## v2.1.15" in ch else ""
res.append(ok("DNS" in sec and "تأكيد" in sec, "سطر في سجل التعديلات"))
n = sum(res); print(f"{n}/{len(res)} نجح"); sys.exit(0 if n == len(res) else 1)
