"""البند 78: «فحص الكابل» قال «انقطع 2 مرة» على كل جهاز بكرت Intel: خطّاف if-up كان يطفئ EEE المطفأ أصلاً
(فيعيد التفاوض وينقطع الرابط)، والانقطاعات عند التشغيل كانت تُحسب. الآن: EEE يُغيَّر فقط إن كان مفعّلاً،
وخط أساس لكل منفذ بعد الخطّاف وبعد حفظ إعدادات الشبكة، والرسائل بأوقاتها."""
import json, os, runpy, shutil, subprocess, sys, tempfile, time
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
t = Path(tempfile.mkdtemp())
sysn, run, binp = t / "sys", t / "run", t / "bin"
def port(n, downs, changes, carrier=1):
    d = sysn / n; (d / "device").mkdir(parents=True, exist_ok=True)
    for k, v in {"type": 1, "carrier": carrier, "carrier_down_count": downs, "carrier_changes": changes,
                 "speed": 1000, "duplex": "full", "address": "00:11:22:33:44:55"}.items():
        (d / k).write_text(f"{v}\n")
port("eno1", 2, 4)
# ethtool مزيّف: يقول حالة EEE من ملف، ويسجّل كل --set-eee
binp.mkdir(); calls = t / "calls"
(binp / "ethtool").write_text(f"""#!/bin/sh
if [ "$1" = --show-eee ]; then echo "EEE settings for $2:"; echo "	EEE status: $(cat {t}/eee)"; exit 0; fi
echo "$*" >> {calls}
[ "$1" = --set-eee ] && echo "disabled" > {t}/eee && echo 3 > {sysn}/$2/carrier_down_count && echo 6 > {sysn}/$2/carrier_changes
exit 0
""")
os.chmod(binp / "ethtool", 0o755)
env = {**os.environ, "HSEF_EXTRAS_FAKE": "1", "HSEF_NET_SYS": str(sysn), "HSEF_WIRED_RUN": str(run),
       "PATH": f"{binp}:{os.environ['PATH']}", "HSEF_WIRED_WAIT": "3"}
os.environ.update({k: env[k] for k in ("HSEF_EXTRAS_FAKE", "HSEF_NET_SYS", "HSEF_WIRED_RUN")})
g = runpy.run_path(H, run_name="nomain")
fn = g["wired_hardening"]
fn.__globals__["WIRED_RULES"] = t / "80.rules"; fn.__globals__["EEE_HOOK"] = hook = t / "if-up.d/hsef-wired"
fn.__globals__["eee_enabled"] = lambda n: False   # wired_hardening نفسها: لا ethtool حقيقي
fn()
txt = hook.read_text()
res.append(ok(subprocess.run(["sh", "-n", str(hook)]).returncode == 0 and "--show-eee" in txt, "الخطّاف سليم ويفحص حالة EEE أولاً"))
# ١. EEE مطفأ أصلاً (كما في جهاز الصديق) ← لا تغيير، ولا انقطاع، وخط أساس = 2
(t / "eee").write_text("disabled\n")
subprocess.run(["/bin/sh", str(hook)], env={**env, "IFACE": "eno1"})
res.append(ok(not calls.exists(), "EEE مطفأ ← الخطّاف لا يغيّره (لا إعادة تفاوض)"))
res.append(ok((run / "eno1.base").read_text().split() == ["2", "4"], f"خط الأساس بعد الخطّاف: {(run / 'eno1.base').read_text().strip()}"))
# ٢. EEE مفعّل ← يُطفأ مرة، وينتظر رجوع الرابط، والانقطاع الناتج داخل خط الأساس
(t / "eee").write_text("enabled - active\n"); (run / "eno1.base").unlink()
subprocess.run(["/bin/sh", str(hook)], env={**env, "IFACE": "eno1"})
res.append(ok(calls.exists() and "--set-eee eno1 eee off" in calls.read_text(), "EEE مفعّل ← يُطفأ"))
res.append(ok((run / "eno1.base").read_text().split() == ["3", "6"], "انقطاع إطفاء EEE داخل خط الأساس"))
res.append(ok(subprocess.run(["/bin/sh", str(hook)], env={**env, "IFACE": "wlan0"}).returncode == 0 and not (run / "wlan0.base").exists(),
              "الوايفاي لا يُلمس"))
# ٣. net_diag يطرح خط الأساس
def diag():
    r = subprocess.run([sys.executable, H, "net-diag"], capture_output=True, text=True, env={**env, "HSEF_JOURNAL": str(t / "j")})
    return json.loads(r.stdout)
now = time.time()
def j(sec_ago, up, msg, src="kernel"):
    return json.dumps({"__REALTIME_TIMESTAMP": str(int((now - sec_ago) * 1e6)), "__MONOTONIC_TIMESTAMP": str(int(up * 1e6)),
                       "SYSLOG_IDENTIFIER": src, "MESSAGE": msg})
os.utime(run / "eno1.base", (now - 1200, now - 1200))
(t / "j").write_text("\n".join([j(1260, 3, "e1000e 0000:00:1f.6 eno1: renamed from eth0"),
                                j(1255, 8, "e1000e 0000:00:1f.6 eno1: NIC Link is Up 1000 Mbps Full Duplex"),
                                j(1240, 22, "eno1: carrier lost", "dhcpcd"), j(1238, 24, "eno1: leased 192.168.0.13 for 86400 seconds", "dhcpcd")]) + "\n")
p = diag()["ports"][0]
res.append(ok(p["downs"] == 0 and p["downs_raw"] == 3, f"انقطاعات التشغيل لا تُحسب: downs={p['downs']} (العدّاد {p['downs_raw']})"))
d = diag()
res.append(ok(all(e["boot"] and not e["counted"] for e in d["log"] + d["dhcp_log"]) and d["log"][0]["t"].count(":") == 2,
              f"الرسائل بأوقاتها و«عند التشغيل»: {d['log'][0]}"))
# ٤. انقطاع حقيقي بعد خط الأساس ← يُحسب
(sysn / "eno1/carrier_down_count").write_text("4\n")
with open(t / "j", "a") as f: f.write(j(60, 1140, "e1000e 0000:00:1f.6 eno1: NIC Link is Down") + "\n")
d = diag(); p = d["ports"][0]; last = d["log"][-1]
res.append(ok(p["downs"] == 1 and last["counted"] and not last["boot"], f"انقطاع حقيقي بعد خط الأساس يُحسب: downs={p['downs']}"))
# ٥. net-set / wired-base: خط أساس جديد بعد ifdown/ifup
r = subprocess.run([sys.executable, H, "wired-base", "eno1"], env=env)
res.append(ok(r.returncode == 0 and (run / "eno1.base").read_text().split() == ["4", "6"] and diag()["ports"][0]["downs"] == 0,
              "wired-base يحفظ خط أساس جديد (بعد حفظ إعدادات الشبكة)"))
src = Path(H).read_text(encoding="utf-8")
# البند 91: الأمر نفسه بعد ifup، للكابل فقط (لا للوايفاي)
res.append(ok('base = f"; /usr/local/sbin/hsef-extras wired-base {ifc}" if kind == "wired" else ""' in src and "ifup {ifc}{base}" in src and "wired_base(ifc)   # البند 78" in src,
              "net-set وnet-revert يحفظان خط الأساس بعد ifup"))
# ٦. العدّاد أقل من خط الأساس (أُعيد تحميل الكرت) ← لا أرقام سالبة
(sysn / "eno1/carrier_down_count").write_text("1\n")
res.append(ok(diag()["ports"][0]["downs"] == 1, "عدّاد بدأ من الصفر ← يُعدّ من الصفر"))
# ٧. الواجهة
js = (APP / "static/js/apps/device.js").read_text(encoding="utf-8")
res.append(ok("x.downs || Math.floor" not in js and "drops > 1" not in js and "cableDrops(x) > 0" in js and "عند التشغيل" in js,
              "البطاقة: «انقطع» من الانقطاعات بعد خط الأساس فقط، والرسائل بأوقاتها"))
res.append(ok(subprocess.run(["node", "--check", str(APP / "static/js/apps/device.js")]).returncode == 0, "device.js سليم"))
print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(t, ignore_errors=True); sys.exit(0 if all(res) else 1)
