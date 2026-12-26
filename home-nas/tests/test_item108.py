"""البند 108: تغيير عنوان الوايفاي أو DNS لا يقطع الاتصال (برامج الوايفاي تبقى حية بعد وحدة systemd المؤقتة)،
وإيقاف المنفذ بالإعداد القديم، والرجوع التلقائي بالأسلوب نفسه، وسجل الوايفاي في تقرير الدعم."""
import os, runpy, sys, tempfile, types
from pathlib import Path

APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
g = g["net_set"].__globals__   # الدوال تقرأ هذا القاموس (run_path يرجع نسخة)

tmp = Path(tempfile.mkdtemp())
for k, name in (("IFACES", "interfaces"), ("IFACES_BAK", "interfaces.bak"), ("WIFI_FILE", "hsef-wifi"), ("WIFI_BAK", "hsef-wifi.bak"),
                ("WIFI_CONF", "hsef-wifi.conf"), ("RESOLV", "resolv.conf"), ("RESOLV_BAK", "resolv.bak"), ("NET_PENDING", "pending.json"),
                ("DNS_FILE", "dns.json"), ("DNS_BAK", "dns.bak"), ("NET_SNAP", "snap")):
    g[k] = tmp / name
g["wired_iface"] = lambda: "eno1"
g["configured_wifi_iface"] = lambda: "wlan0"
g["iface_kind"] = lambda i: "wifi" if i.startswith("wl") else "wired"
g["arp_probe"] = lambda *a: []
g["ensure_dns_hook"] = lambda: None
g["dns_apply"] = lambda: None
g["wired_base"] = lambda i: None
g["_time"] = types.SimpleNamespace(sleep=lambda s: None, time=lambda: 0)

old = g["wifi_stanza"]("wlan0")   # الإعداد القديم: تلقائي (DHCP)
(tmp / "hsef-wifi").write_text(old)
(tmp / "hsef-wifi.conf").write_text('network={\n    ssid="Home"\n    psk="secret123"\n}\n')
(tmp / "interfaces").write_text("auto lo\niface lo inet loopback\n\nallow-hotplug eno1\niface eno1 inet dhcp\n")

calls = []          # كل ما يُشغَّل عبر run()
shell = []          # كل ما يُشغَّل عبر subprocess.run
g["run"] = lambda cmd, *a, **k: calls.append(list(cmd))
g["subprocess"] = types.SimpleNamespace(run=lambda cmd, *a, **k: shell.append(list(cmd)) or types.SimpleNamespace(returncode=0, stdout="", stderr=""),
                                        PIPE=-1, TimeoutExpired=Exception, CalledProcessError=Exception)

# ---------------------------------------------------------------- 1) systemd-run: KillMode=process للتطبيق وللرجوع
res.append(ok("--property=KillMode=process" in g["DETACH"] and "--collect" in g["DETACH"], "DETACH يحمل KillMode=process"))
g["net_set"]("static", "192.168.1.200", "24", "192.168.1.1", "192.168.1.1", "wlan0")
rev = next((c for c in calls if any(a.startswith("--unit=hsef-net-revert") for a in c)), [])
app = next((c for c in calls if any(a.startswith("--unit=hsef-net-apply") for a in c)), [])
res.append(ok(rev and "--property=KillMode=process" in rev and "--on-active=180" in rev and rev[-1] == "net-revert",
              "وحدة الرجوع بعد 3 دقائق: KillMode=process"))
res.append(ok(app and "--property=KillMode=process" in app, "وحدة تطبيق الإعداد: KillMode=process (لا يقتل systemd برامج الوايفاي)"))

# ---------------------------------------------------------------- 2) إيقاف المنفذ بالإعداد القديم لا الجديد
snap = tmp / "snap" / "wifi.conf"
script = app[-1] if app else ""
res.append(ok(snap.exists() and snap.read_text() == old, "نسخة الإعداد القديم (DHCP) حُفظت قبل الكتابة"))
res.append(ok(f"ifdown --force -i {snap} wlan0" in script and "ifup wlan0" in script, "التطبيق: ifdown بالإعداد القديم ثم ifup بالجديد"))
res.append(ok("inet static" in (tmp / "hsef-wifi").read_text() and "inet static" not in snap.read_text(), "الملف الجديد ثابت، والنسخة القديمة لم تتغير"))

# ---------------------------------------------------------------- 3) الرجوع: يوقف المنفذ بالإعداد المطبَّق الآن (الثابت) ثم يعيد القديم
shell.clear()
g["net_revert"]()
cmds = [c[-1] for c in shell if c[:2] == ["sh", "-c"]]
res.append(ok(snap.exists() and "inet static" in snap.read_text(), "الرجوع يحفظ الإعداد المطبَّق الآن (الثابت) قبل استرجاع الملف"))
res.append(ok(any(f"ifdown --force -i {snap} wlan0" in c and "ifup wlan0" in c for c in cmds), "الرجوع: ifdown بالإعداد الثابت ثم ifup"))
res.append(ok((tmp / "hsef-wifi").read_text() == old and not (tmp / "hsef-wifi.bak").exists(), "ملف الوايفاي رجع تلقائياً كما كان"))

# ---------------------------------------------------------------- 4) تغيير DNS وحده (تلقائي مع DNS يدوي) بالأسلوب نفسه
calls.clear()
g["net_set"]("dhcp", "", "24", "", "1.1.1.1", "wlan0")
app = next((c for c in calls if any(a.startswith("--unit=hsef-net-apply") for a in c)), [])
# البند 145: DNS وحده (الطريقة لم تتغير) لا يمس المنفذ أصلاً: لا ifdown ولا مؤقت رجوع، فلا ينقطع الاتصال
res.append(ok(not app and not any(a.startswith("--unit=hsef-net-revert") for c in calls for a in c), "تغيير DNS للوايفاي وحده: لا يمس المنفذ ولا مؤقت (البند 145)"))

# ---------------------------------------------------------------- 5) الكابل: النسخة من ملف interfaces، وبلا مساس بالوايفاي
calls.clear()
(tmp / "hsef-wifi.bak").unlink(missing_ok=True)
g["net_set"]("static", "192.168.1.50", "24", "192.168.1.1", "192.168.1.1", "eno1")
app = next((c for c in calls if any(a.startswith("--unit=hsef-net-apply") for a in c)), [])
wired_snap = tmp / "snap" / "wired.conf"
res.append(ok(wired_snap.exists() and "iface eno1 inet dhcp" in wired_snap.read_text() and f"ifdown --force -i {wired_snap} eno1" in app[-1],
              "الكابل: ifdown بنسخة الإعداد القديم، وwired-base بعد ifup كما كان"))

# ---------------------------------------------------------------- 6) قاعدة udev للبطاقة الموصولة، وتقرير الدعم
g["WIFI_RULES"] = tmp / "90-hsef-wifi.rules"
g["write_wifi_rules"]()
res.append(ok("--property=KillMode=process" in (tmp / "90-hsef-wifi.rules").read_text(), "قاعدة udev لبطاقة وايفاي موصولة: KillMode=process"))
src = Path(H).read_text(encoding="utf-8")
sr = src[src.index("def support_report"):]
res.append(ok('"hsef-net-apply*"' in sr and '"hsef-net-revert*"' in sr and '"journal-wifi"' in sr and '"-t", "wpa_supplicant", "-t", "dhcpcd"' in sr,
              "تقرير الدعم يضم وحدتي التطبيق والرجوع وسجل الوايفاي"))

# ---------------------------------------------------------------- 7) سجل النظام يبقى بعد إعادة التشغيل
g["JOURNALD_DROPIN"] = tmp / "jd" / "hsef-persist.conf"
g["JOURNAL_DIR"] = tmp / "varlogjournal"
shell.clear()
g["ensure_persistent_journal"]()
dp = (tmp / "jd" / "hsef-persist.conf")
res.append(ok(dp.exists() and "Storage=persistent" in dp.read_text() and "SystemMaxUse=" in dp.read_text() and (tmp / "varlogjournal").is_dir(),
              "التحديث يضبط journald على التخزين الدائم (ويُنشئ مجلد السجل)"))
res.append(ok(["systemctl", "restart", "systemd-journald"] in shell, "ويعيد تشغيل journald ليبدأ التخزين الدائم"))
shell.clear()
g["ensure_persistent_journal"]()
res.append(ok(not shell, "مرة ثانية: لا يفعل شيئاً (يتكرر مع كل تحديث)"))
res.append(ok("ensure_persistent_journal()" in src[src.index("def net_fixups"):src.index("def net_fixups") + 400], "يُستدعى من net-fixups عند كل تثبيت وتحديث"))
res.append(ok('"journal-prev-net"' in sr and '"journal-prev-wifi"' in sr and '"boots"' in sr and '"-b", "-1"' in sr,
              "تقرير الدعم يضم الإقلاع السابق وقائمة الإقلاعات"))
res.append(ok(not any(('"-u"' in line and '"-t"' in line) for line in sr.splitlines() if "journalctl" in line),
              "لا أمر journalctl يخلط -u مع -t (يُدمَجان بـ«و» فيرجع فارغاً)"))

print(f"{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
