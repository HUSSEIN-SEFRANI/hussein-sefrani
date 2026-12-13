"""البند 113: تغيير الشبكة الثاني بعد الإقلاع لا يفشل بـ«Unit hsef-net-revert.service was already loaded».
وحدات systemd المؤقتة تبقى محمّلة ما دام في مجموعتها برنامج حي (KillMode=process)، فصار لكل تغيير أسماء فريدة."""
import os, runpy, sys, tempfile, types
from pathlib import Path

APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(str(APP / "appliance/hsef-extras"), run_name="nomain")
g = g["net_set"].__globals__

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
clock = [1000]
def tick():
    clock[0] += 1
    return clock[0]
g["_time"] = types.SimpleNamespace(sleep=lambda s: None, time=lambda: tick() * 0.5)
(tmp / "hsef-wifi").write_text(g["wifi_stanza"]("wlan0"))
(tmp / "hsef-wifi.conf").write_text('network={\n    ssid="Home"\n    psk="secret123"\n}\n')
(tmp / "interfaces").write_text("auto lo\niface lo inet loopback\n\nallow-hotplug eno1\niface eno1 inet dhcp\n")

# systemd يرفض اسماً محمّلاً من قبل. وكل وحدة تبقى محمّلة بعد انتهائها (برنامج حي في مجموعتها بسبب KillMode=process).
loaded, stops = set(), []
def fake_run(cmd, *a, **k):
    units = [x.split("=", 1)[1] for x in cmd if x.startswith("--unit=")]
    for u in units:
        suffix = ".timer" if "--on-active=180" in cmd else ".service"
        for name in {u + ".service", u + suffix}:
            if name in loaded:
                raise RuntimeError(f"Failed to start transient timer unit: Unit {name} was already loaded or has a fragment file.")
        loaded.update({u + ".service", u + suffix})
g["run"] = fake_run
g["subprocess"] = types.SimpleNamespace(run=lambda cmd, *a, **k: stops.append(list(cmd)) or types.SimpleNamespace(returncode=0, stdout="", stderr=""),
                                        PIPE=-1, TimeoutExpired=Exception, CalledProcessError=Exception)

# 1) ثلاث تغييرات متتالية في الشبكة بعد الإقلاع: كلها تنجح (قبل الإصلاح كان الثاني يفشل)
errs = []
for i, (mode, ip) in enumerate((("static", "192.168.1.200"), ("static", "192.168.1.201"), ("dhcp", ""))):
    try:
        g["net_set"](mode, ip, "24", "192.168.1.1" if ip else "", "192.168.1.1", "wlan0")
    except Exception as e:
        errs.append(str(e))
res.append(ok(not errs, "ثلاثة تغييرات متتالية للوايفاي بلا خطأ «already loaded»" + (f" ({errs[0][:70]})" if errs else "")))
revs = sorted(u for u in loaded if u.startswith("hsef-net-revert-") and u.endswith(".timer"))
apps = sorted(u for u in loaded if u.startswith("hsef-net-apply-"))
res.append(ok(len(revs) == 3 and len(set(revs)) == 3, "لكل تغيير مؤقّت رجوع باسم فريد"))
res.append(ok(len(apps) >= 3 and len({a for a in apps if a.endswith('.service')}) == 3, "ولكل تغيير وحدة تطبيق باسم فريد"))

# 2) الكابل أيضاً، بعد تغييرات الوايفاي
try:
    g["net_set"]("static", "192.168.1.50", "24", "192.168.1.1", "192.168.1.1", "eno1")
    res.append(ok(True, "تغيير الكابل بعد تغييرات الوايفاي ينجح"))
except Exception as e:
    res.append(ok(False, f"تغيير الكابل فشل: {e}"))

# 3) الإيقاف والتأكيد يعملان بالنمط (glob) لا بالاسم الثابت القديم
stops.clear()
g["net_confirm"]()
flat = [" ".join(c) for c in stops]
res.append(ok(any("hsef-net-revert*.timer" in c and "hsef-net-revert*.service" in c for c in flat), "التأكيد يوقف مؤقّتات الرجوع كلها بالنمط"))
res.append(ok(not any(c.endswith("hsef-net-revert.timer hsef-net-revert.service") for c in flat), "لا اسم ثابتاً قديماً في التأكيد"))
src = (APP / "appliance/hsef-extras").read_text()
res.append(ok('unit_active("hsef-net-revert*.timer")' in src, "حالة «بانتظار التأكيد» تقرأ المؤقّتات بالنمط"))
res.append(ok(src.count('"-u", "hsef-net-apply*", "-u", "hsef-net-revert*"') == 2, "تقرير الدعم يقرأ سجل الوحدات الفريدة بالنمط"))
res.append(ok('f"--unit=hsef-net-revert-{tag}"' in src and 'f"--unit=hsef-net-apply-{tag}"' in src, "الأسماء الفريدة في الكود"))

print(f"{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
