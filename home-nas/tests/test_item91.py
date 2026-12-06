"""البند 91: خصائص الشبكة (عنوان ثابت للوايفاي أيضاً)، و«الشبكة والأجهزة» بتبويبات، و«معلومات الجهاز» مع الرامات."""
import json, os, runpy, struct, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
env = {**os.environ, "HSEF_EXTRAS_FAKE": "1"}
run = lambda *a: subprocess.run([sys.executable, H, *a], capture_output=True, text=True, env=env)

# ---------------------------------------------------------------- الأمر: الوايفاي بالحمايات نفسها، والكابل كما كان
r = run("net-set", "static", "192.168.1.200", "24", "192.168.1.1", "192.168.1.1", "wlan0")
res.append(ok(r.returncode == 0, "عنوان ثابت حر للوايفاي ← مقبول"))
r = run("net-set", "static", "192.168.1.77", "24", "192.168.1.1", "192.168.1.1", "wlan0")
res.append(ok(r.returncode != 0 and "يستعمله جهاز آخر" in r.stderr, "الوايفاي: عنوان مستعمل ← مرفوض (فحص ARP)"))
r = run("net-set", "static", "192.168.1.1", "24", "192.168.1.1", "192.168.1.1", "wlan0")
res.append(ok(r.returncode != 0 and "الراوتر" in r.stderr, "الوايفاي: عنوان الراوتر ← مرفوض"))
r = run("net-set", "dhcp", "wlan0")
res.append(ok(r.returncode == 0, "الوايفاي ← تلقائي"))
r1, r2 = run("net-set", "dhcp", "wlan0", "1.1.1.1,8.8.8.8"), run("net-set", "dhcp", "wlan0", "abc")
res.append(ok(r1.returncode == 0 and r2.returncode != 0, "الوايفاي تلقائي مع DNS يدوي ← مقبول، وDNS خاطئ ← مرفوض"))
r1, r2 = run("net-set", "dhcp", "foo0"), run("net-set", "dhcp", "wl;rm")
res.append(ok(r1.returncode != 0 and r2.returncode != 0, "منفذ غير معروف أو اسم خطير ← مرفوض"))
r = run("net-set", "static", "192.168.1.200", "24", "192.168.1.1", "192.168.1.1")
res.append(ok(r.returncode == 0, "الكابل بلا منفذ (الطلب القديم) ← كما كان"))
st = json.loads(run("net-status").stdout)
w = next((p for p in st.get("ports", []) if p["kind"] == "wifi"), {})
res.append(ok(st["ip"] and w.get("ssid") and w.get("signal") and w.get("mac") and w.get("mask") == "255.255.255.0",
              f"net-status: الحقول القديمة + ports (الوايفاي: {w.get('ssid')}، {w.get('signal')} dBm)"))

# ---------------------------------------------------------------- الملفات: كتابة الوايفاي الثابت، والرجوع
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
g = g["net_write_files"].__globals__   # الدوال تقرأ هذا القاموس (run_path يرجع نسخة)
tmp = Path(tempfile.mkdtemp())
for k, name in (("IFACES", "interfaces"), ("IFACES_BAK", "interfaces.bak"), ("WIFI_FILE", "hsef-wifi"), ("WIFI_BAK", "hsef-wifi.bak"),
                ("WIFI_CONF", "hsef-wifi.conf"), ("RESOLV", "resolv.conf"), ("RESOLV_BAK", "resolv.bak"), ("NET_PENDING", "pending.json"),
                ("DNS_FILE", "dns.json"), ("DNS_BAK", "dns.bak"), ("DHCPCD_DNS", "dhcpcd-dns")):
    g[k] = tmp / name
g["wired_iface"] = lambda: "eno1"
g["configured_wifi_iface"] = lambda: "wlx00c0ca"
(tmp / "interfaces").write_text("auto lo\niface lo inet loopback\n\nallow-hotplug eno1\niface eno1 inet dhcp\n")
old_wifi = g["wifi_stanza"]("wlx00c0ca")
(tmp / "hsef-wifi").write_text(old_wifi)
(tmp / "hsef-wifi.conf").write_text('network={\n    ssid="Home"\n    psk="secret123"\n}\n')
(tmp / "resolv.conf").write_text("nameserver 192.168.1.1\n")
g["net_write_files"]("wlx00c0ca", "wifi", {"ip": "192.168.1.60", "prefix": 24, "gateway": "192.168.1.1"}, ["1.1.1.1"])
wt = (tmp / "hsef-wifi").read_text()
res.append(ok("iface wlx00c0ca inet static" in wt and "address 192.168.1.60/24" in wt and "gateway 192.168.1.1" in wt
              and f"wpa-conf {tmp / 'hsef-wifi.conf'}" in wt and "metric 600" in wt,
              "الوايفاي الثابت: address وgateway وmetric مع wpa-conf نفسه"))
res.append(ok('psk="secret123"' in (tmp / "hsef-wifi.conf").read_text() and "secret" not in wt, "كلمة سر الوايفاي باقية في ملفها ولا تُنسخ"))
res.append(ok("iface eno1 inet dhcp" in (tmp / "interfaces").read_text() and not (tmp / "interfaces.bak").exists(), "الكابل لم يُلمس"))
res.append(ok(json.loads((tmp / "dns.json").read_text()) == {"wlx00c0ca": ["1.1.1.1"]} and (tmp / "dns.bak").read_text() == "null"
              and (tmp / "resolv.conf").read_text() == "nameserver 192.168.1.1\n",
              "DNS اليدوي يُحفظ لهذا المنفذ (dns.json)، وresolv.conf يكتبه dns_apply بعد ifup لا net_set"))
todo = g["net_restore_files"]()
res.append(ok((tmp / "hsef-wifi").read_text() == old_wifi and not (tmp / "hsef-wifi.bak").exists()
              and not (tmp / "dns.json").exists() and not (tmp / "dns.bak").exists() and todo == [("wlx00c0ca", "wifi")],
              "الرجوع (بلا تأكيد) يعيد ملف الوايفاي القديم وDNS القديم، ويعيد تشغيل الوايفاي وحده"))
g["net_write_files"]("eno1", "wired", {"ip": "192.168.1.50", "prefix": 24, "gateway": "192.168.1.1"}, None)
it = (tmp / "interfaces").read_text()
todo = g["net_restore_files"]()
res.append(ok("iface eno1 inet static" in it and "wpa-conf" not in it and todo == [("eno1", "wired")]
              and "iface eno1 inet dhcp" in (tmp / "interfaces").read_text(), "الكابل: الكتابة والرجوع كما كانا"))
src = Path(H).read_text(encoding="utf-8")
wc = src[src.index("def wifi_connect"):src.index("# ----------------------------------------------------------------------------- البند 33")]
res.append(ok("WIFI_BAK.unlink(missing_ok=True)" in wc and "WIFI_FILE.write_text(wifi_stanza(wi))" in wc,
              "الاتصال بشبكة وايفاي جديدة ← «تلقائي» ويُلغى رجوع معلّق"))
res.append(ok('if kind == "wired" else ""' in src, "خط أساس الكابل (البند 78) للكابل فقط"))

# ---------------------------------------------------------------- DNS: dhcpcd يكتب resolv.conf بنفسه، فنكتبه بعده من كل منفذ متصل
g["wifi_iface"] = lambda: "wlx00c0ca"
dd = tmp / "dhcpcd-dns"; dd.mkdir()
(dd / "eno1.dhcp").write_text("domain lan\nnameserver 192.168.1.1\n")
(dd / "eno1.ra").write_text("nameserver fd00::1\n")
(dd / "wlx00c0ca.dhcp").write_text("nameserver 192.168.0.1\n")
(tmp / "resolv.conf").write_text("# Generated by dhcpcd from eno1.dhcp\nnameserver 192.168.1.1\n")
res.append(ok(g["resolv_now"]() == {"servers": ["192.168.1.1"], "by": "dhcpcd"}, "مصدر resolv.conf: dhcpcd"))
routes = [{"dev": "wlx00c0ca", "metric": 600}, {"dev": "eno1", "metric": 202}]
g["dns_set_manual"]("wlx00c0ca", ["1.1.1.1"])
sv = g["dns_apply"](routes, lambda n: True)
rt = (tmp / "resolv.conf").read_text()
res.append(ok(sv == ["192.168.1.1", "fd00::1", "1.1.1.1"] and rt.startswith(g["DNS_HEADER"]) and g["resolv_now"]()["by"] == "homeanab",
              f"الكابل أولاً (الطريق الأفضل) من الراوتر (IPv4 قبل IPv6)، ثم DNS الوايفاي اليدوي: {sv}"))
sv = g["dns_apply"]([{"dev": "wlx00c0ca", "metric": 600}], lambda n: n == "wlx00c0ca")
res.append(ok(sv == ["1.1.1.1"], f"الكابل مفصول ← DNS الوايفاي وحده (لا يبقى خادم الكابل القديم): {sv}"))
g["dns_set_manual"]("wlx00c0ca", None)
sv = g["dns_apply"]([{"dev": "wlx00c0ca", "metric": 600}], lambda n: n == "wlx00c0ca")
res.append(ok(sv == ["192.168.0.1"], f"الوايفاي «من الراوتر»: {sv}"))
g["dns_set_manual"]("eno1", ["192.168.5.1"])   # عنوان ثابت قديم للكابل من شبكة أخرى
sv = g["dns_apply"]([{"dev": "wlx00c0ca", "metric": 600}], lambda n: n == "wlx00c0ca")
res.append(ok(sv == ["192.168.0.1"], "DNS الثابت القديم للكابل لا يُستعمل والكابل بلا عنوان"))
before = (tmp / "resolv.conf").read_text()
res.append(ok(g["dns_apply"]([], lambda n: False) == [] and (tmp / "resolv.conf").read_text() == before, "لا منفذ متصل ← resolv.conf كما هو (لا يُمسح)"))
res.append(ok(g["dns_query"]("127.0.0.2", "example.com", 0.5).get("ok") is False and g["dns_query"]("x", "a.b").get("ok") is None,
              "سؤال DNS لخادم محدد: لا يجيب ← ok=False"))
res.append(ok("dns-apply" in g["DNS_HOOK_SH"] and "|| true" in g["DNS_HOOK_SH"] and str(g["DHCPCD_EXIT_HOOK"]) == "/etc/dhcpcd.exit-hook",
              "dhcpcd.exit-hook يشغّل dns-apply بعد كل حدث (ولا يُفشل dhcpcd)"))
res.append(ok("dns_set_manual(wi, None)" in wc and "ensure_dns_hook()" in src[src.index("def net_fixups"):] and "dns-apply; systemctl restart avahi" in src,
              "شبكة وايفاي جديدة ← DNS من راوترها، والتحديث يضع الخطّاف، وdns-apply بعد ifup"))
(tmp / "dns.json").unlink(missing_ok=True)

# خصائص المنفذ من ip -j
g["is_usb_iface"] = lambda n: True
g["wifi_link"] = lambda n: {"ssid": "Home", "signal": -61}
(tmp / "hsef-wifi").write_text(g["wifi_stanza"]("wlx00c0ca", {"ip": "192.168.1.60", "prefix": 24, "gateway": "192.168.1.1"}))
addrs = [{"ifname": "eno1", "address": "aa:aa:aa:aa:aa:01", "flags": ["UP"], "operstate": "UP",
          "addr_info": [{"family": "inet", "local": "192.168.1.25", "prefixlen": 24}]},
         {"ifname": "wlx00c0ca", "address": "aa:aa:aa:aa:aa:02", "flags": ["UP"], "operstate": "UP",
          "addr_info": [{"family": "inet", "local": "192.168.1.60", "prefixlen": 24}]}]
routes = [{"dst": "default", "gateway": "192.168.1.1", "dev": "eno1"}, {"dst": "default", "gateway": "192.168.1.254", "dev": "wlx00c0ca"}]
ports = g["net_ports"](addrs, routes)
pw = {p["kind"]: p for p in ports}
res.append(ok(pw["wired"]["mode"] == "dhcp" and pw["wifi"]["mode"] == "static" and pw["wifi"]["gateway"] == "192.168.1.254"
              and pw["wifi"]["mac"] == "aa:aa:aa:aa:aa:02" and pw["wifi"]["ssid"] == "Home" and pw["wifi"]["supported"],
              "خصائص كل منفذ: الطريقة والبوابة وMAC والشبكة"))
res.append(ok(pw["wifi"]["dns"] == ["192.168.0.1"] and pw["wifi"]["dns_mode"] == "router" and pw["wired"]["dns"] == ["192.168.1.1", "fd00::1"],
              "DNS لكل منفذ ومصدره (من الراوتر)"))

# ---------------------------------------------------------------- الرامات من جدول SMBIOS
def struct_(t, body, strings):
    d = bytes([t, 4 + len(body)]) + b"\x00\x01" + body
    return d + (b"\0".join(s.encode() for s in strings) + b"\0\0" if strings else b"\0\0")
t16 = bytes([3, 3, 3]) + struct.pack("<I", 32 * 1024 * 1024) + b"\xfe\xff" + struct.pack("<H", 2)
def t17(size, loc, man, part):
    b = bytearray(0x28 - 4)
    def put(o, v, fmt): struct.pack_into(fmt, b, o - 4, v)
    put(0x0C, size, "<H"); put(0x0E, 0x0D, "<B"); put(0x10, 1, "<B"); put(0x11, 2, "<B"); put(0x12, 0x1A, "<B")
    put(0x15, 2667, "<H"); put(0x17, 3 if man else 0, "<B"); put(0x1A, 4 if part else 0, "<B"); put(0x1B, 1, "<B"); put(0x20, 2400, "<H")
    put(0x26, 1200, "<H")
    return struct_(17, bytes(b), [loc, "BANK 0", man or "x", part or "x"])
blob = struct_(16, t16, []) + t17(8192, "DIMM 1", "80CE", "M471A1K43CB1-CTD ") + t17(0, "DIMM 2", "", "") + struct_(127, b"", [])
m = g["parse_dmi_memory"](blob)
mod = (m["modules"] or [{}])[0]
res.append(ok(m["slots_total"] == 2 and m["slots_used"] == 1 and m["total_mb"] == 8192 and m["max_bytes"] == 32 * 1024 ** 3
              and m["empty"] == ["DIMM 2"], f"الرامات: {m['slots_used']}/{m['slots_total']} منافذ، {m['total_mb']} MB، الأقصى 32 GB"))
res.append(ok(mod.get("type") == "DDR4" and mod.get("form") == "SO-DIMM" and mod.get("speed") == 2667 and mod.get("configured_speed") == 2400
              and mod.get("manufacturer") == "Samsung" and mod.get("part") == "M471A1K43CB1-CTD" and mod.get("voltage") == 1.2,
              f"الشريحة: {mod.get('type')} {mod.get('form')} {mod.get('speed')} {mod.get('manufacturer')} {mod.get('part')}"))
env["HSEF_EXTRAS_FAKE"] = "1"
res.append(ok(json.loads(run("mem-info").stdout)["modules"][0]["type"] == "DDR4", "mem-info (FAKE)"))

# ---------------------------------------------------------------- السيرفر
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
import homenas.sysadmin as sa
tmpd = Path(tempfile.mkdtemp()); cfg = {"secret_key": "t", "data_dir": str(tmpd / "d"), "port": 80, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('admin',?,1,'x')", (generate_password_hash("p"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
calls = []
sa.available = lambda: True
sa.helper = lambda *a, **k: calls.append(a) or ""
r1 = c.post("/api/admin/net", json={"iface": "wlan0", "mode": "static", "ip": "192.168.1.60", "prefix": "24", "gateway": "192.168.1.1"})
r2 = c.post("/api/admin/net", json={"iface": "wl;rm", "mode": "dhcp"})
r3 = c.post("/api/admin/net", json={"mode": "dhcp"})
res.append(ok(r1.status_code == 200 and calls[0] == ("net-set", "static", "192.168.1.60", "24", "192.168.1.1", "192.168.1.1", "wlan0")
              and r2.status_code == 400 and calls[-1] == ("net-set", "dhcp"), f"/api/admin/net يمرّر المنفذ، والطلب القديم كما كان: {calls}"))
calls.clear()
r1 = c.post("/api/admin/net", json={"iface": "wlan0", "mode": "dhcp", "dns_mode": "manual", "dns": "1.1.1.1"})
r2 = c.post("/api/admin/net", json={"iface": "wlan0", "mode": "dhcp", "dns_mode": "manual", "dns": "x"})
r3 = c.post("/api/admin/net", json={"iface": "wlan0", "mode": "static", "ip": "192.168.1.60", "gateway": "192.168.1.1", "dns_mode": "router", "dns": "9.9.9.9"})
res.append(ok(r1.status_code == 200 and calls[0] == ("net-set", "dhcp", "wlan0", "1.1.1.1") and r2.status_code == 400
              and calls[-1][5] == "192.168.1.1", f"DNS يدوي مع «تلقائي»، و«من الراوتر» مع الثابت: {calls}"))
# فحص الجاهزية: الخادم ونص الخطأ، والحل حسب المنفذ
from homenas import readiness as R
raw = {"net": {"iface": "wlp7s0", "wifi": True, "ip": "192.168.0.17", "gateway": "192.168.0.1", "gw_ok": True,
               "dns": ["192.168.1.1"], "dns_by": "homeanab", "dns_mode": "router"},
       "dns": {"ok": False, "error": "[Errno -3] Temporary failure in name resolution",
               "servers": [{"server": "192.168.1.1", "ok": False, "error": "timeout"}]}}
row = next(r for r in R.evaluate(raw) if r["key"] == "dns")
res.append(ok(row["state"] == "bad" and "192.168.1.1" in row["text"] and "لا يجيب" in row["text"] and "الوايفاي" in row["fix"]
              and "1.1.1.1" in row["fix"], f"فحص الجاهزية: «{row['text']}» ← «{row['fix'][:60]}…»"))
raw["net"]["wifi"] = False
res.append(ok("مربع الكابل" in next(r for r in R.evaluate(raw) if r["key"] == "dns")["fix"], "والحل للكابل إن كان الاتصال بالكابل"))
mm = c.get("/api/admin/memory").get_json() or {}
res.append(ok(mm.get("total", 0) > 0 and "hw" in mm, f"/api/admin/memory: الحجم {mm.get('total', 0) // 2**20} MB"))

# الجهاز واللوحة الأم من /sys/class/dmi/id
import homenas.cpuinfo as ci
dmi = Path(tempfile.mkdtemp())
for k, v in {"sys_vendor": "HP", "product_name": "HP ProDesk 405 G6 Mini", "board_name": "8714", "bios_version": "S27 Ver. 02.08.00",
             "chassis_type": "35", "product_version": "To Be Filled By O.E.M."}.items():
    (dmi / k).write_text(v + "\n")
ci.DMI_ID = str(dmi)
bd = c.get("/api/admin/board").get_json() or {}
res.append(ok(bd.get("vendor") == "HP" and bd.get("product") == "HP ProDesk 405 G6 Mini" and bd.get("version") is None
              and bd.get("chassis") == "حاسوب صغير (Mini PC)" and bd.get("app_version") and bd.get("kernel"),
              f"/api/admin/board: {bd.get('vendor')} {bd.get('product')} · {bd.get('chassis')}"))

# ---------------------------------------------------------------- الواجهة
js = (APP / "static/js/apps/device.js").read_text(encoding="utf-8")
sysjs = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok("خصائص الشبكة" in js and "portBox" in js and "iface: p.iface" in js and "DHCP Reservation" in js
              and "تتصل الآن عبر هذا المنفذ" in js and "pending_port" in js and "signalText" in js
              and "dns_mode: dmode()" in js and "DNS المستعمل الآن" in js,
              "بطاقة «خصائص الشبكة»: لكل منفذ، والمنفذ الذي تتصل عبره، ورابط العنوان الجديد، ونصيحة حجز العنوان"))
res.append(ok("{ id: 'netaddr'" in sysjs and "netaddr(sc) { return deviceSection(sc, section, 'net'); }" in sysjs
              and "hwdiag(sc)" in sysjs and "bt(sc)" in sysjs, "تبويبات «الشبكة والأجهزة» لها دوال عرض"))
res.append(ok(("{ id: 'devinfo', label: 'معلومات الجهاز'" in sysjs or "{ id: 'ram', label: 'الرام'" in sysjs) and "async ram(sc)" in sysjs and "async board(sc)" in sysjs
              and "/api/admin/memory" in sysjs and "عدد الشرائح" in sysjs and "/api/admin/board" in sysjs,
              "«المعالج» ← «معلومات الجهاز» (منذ البند 93: «الأجهزة والملحقات»): المعالج، الرام، الجهاز واللوحة الأم"))
for f in ("static/js/apps/device.js", "static/js/apps/system.js"):
    tmpf = Path(tempfile.mkdtemp()) / "x.mjs"; tmpf.write_text((APP / f).read_text(encoding="utf-8"), encoding="utf-8")
    res.append(ok(subprocess.run(["node", "--check", str(tmpf)]).returncode == 0, f"{f} سليم"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
