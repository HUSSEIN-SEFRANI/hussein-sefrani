"""البند 110: تثبيت عنوان الوايفاي كان يُخرج الجهاز من الشبكة 3 دقائق: ifdown يرسل أمر الإنهاء إلى wpa_supplicant القديم ويرجع
قبل أن ينتهي، فيبدأ ifup نسخة جديدة تفشل («ctrl_iface exists and seems to be in use») ثم تنتهي القديمة فلا يبقى شيء.
الآن ننتظر انتهاء القديم أولاً، ونعيد ifup مرة إن فشل."""
import os, runpy, signal, subprocess, sys, tempfile
from pathlib import Path

APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
src = Path(H).read_text(encoding="utf-8")

tmp = Path(tempfile.mkdtemp())
def mkproc(root, pid, *args):
    d = root / str(pid); d.mkdir(parents=True, exist_ok=True)
    (d / "cmdline").write_bytes(b"\0".join(a.encode() for a in args) + b"\0")

# 1) التعرّف على wpa_supplicant الخاص بالواجهة فقط
proc = tmp / "proc1"
mkproc(proc, 849, "/usr/sbin/wpa_supplicant", "-B", "-P", "/run/wpa_supplicant.wlp7s0.pid", "-i", "wlp7s0", "-D", "nl80211,wext", "-c", "/etc/x.conf")
mkproc(proc, 900, "/usr/sbin/wpa_supplicant", "-B", "-i", "wlan9", "-c", "/etc/y.conf")
mkproc(proc, 901, "/usr/sbin/dhcpcd", "-b", "wlp7s0")
mkproc(proc, 902, "/usr/sbin/wpa_supplicant", "-B", "-iwlp7s0", "-c", "/etc/z.conf")
(proc / "self").mkdir(exist_ok=True)
res.append(ok(sorted(g["wpa_pids"]("wlp7s0", proc)) == [849, 902], "wpa_pids: يجد wpa_supplicant لهذه الواجهة فقط (لا dhcpcd ولا واجهة أخرى)"))

# 2) القديم ينتهي بعد 3 ثوانٍ: نبقى ننتظر، ثم يرجع True، ويُحذف المقبس المتروك
proc2 = tmp / "proc2"; mkproc(proc2, 849, "/usr/sbin/wpa_supplicant", "-i", "wlp7s0")
ctrl = tmp / "ctrl"; ctrl.mkdir(); (ctrl / "wlp7s0").write_text("")
clock = [0.0]
def sleep(x):
    clock[0] += x
    if clock[0] >= 3:
        import shutil; shutil.rmtree(proc2 / "849", ignore_errors=True)
sent = []
r = g["wifi_quiesce"]("wlp7s0", proc=proc2, sleep=sleep, now=lambda: clock[0], kill=lambda p, s: sent.append((p, s)), ctrl_dir=ctrl)
res.append(ok(r is True and not sent and 3 <= clock[0] < 5, f"ينتظر انتهاء القديم من نفسه (≈{clock[0]:.1f}s) دون قتله"))
res.append(ok(not (ctrl / "wlp7s0").exists(), "يحذف مقبس التحكم المتروك"))

# 3) عالق: SIGTERM عند 4 ثوانٍ ثم SIGKILL عند 8
proc3 = tmp / "proc3"; mkproc(proc3, 849, "/usr/sbin/wpa_supplicant", "-i", "wlp7s0")
clock = [0.0]; sent = []
def sleep3(x):
    clock[0] += x
    if any(s == signal.SIGKILL for _, s in sent):
        import shutil; shutil.rmtree(proc3 / "849", ignore_errors=True)
r = g["wifi_quiesce"]("wlp7s0", proc=proc3, sleep=sleep3, now=lambda: clock[0], kill=lambda p, s: sent.append((p, s)), ctrl_dir=ctrl)
sigs = [s for _, s in sent]
res.append(ok(r is True and sigs == [signal.SIGTERM, signal.SIGKILL] and all(p == 849 for p, _ in sent), f"العالق: SIGTERM ثم SIGKILL ← {[s.name for s in sigs]}"))

# 4) لا ينتظر أبداً أكثر من المهلة
proc4 = tmp / "proc4"; mkproc(proc4, 849, "/usr/sbin/wpa_supplicant", "-i", "wlp7s0")
clock = [0.0]
def sleep4(x): clock[0] += x
r = g["wifi_quiesce"]("wlp7s0", wait=12, proc=proc4, sleep=sleep4, now=lambda: clock[0], kill=lambda p, s: None, ctrl_dir=ctrl)
res.append(ok(r is False and 12 <= clock[0] <= 13, f"إن لم ينتهِ يرجع False عند المهلة ({clock[0]:.1f}s) ولا يعلّق"))

# 5) الأمر الذي يُشغَّل: ifdown ← انتظار ← ifup (ومحاولة ثانية) للوايفاي، وبلا انتظار للكابل
w = g["net_up_cmd"]("wlp7s0", "wifi", "/run/hsef-net-snap/wifi.conf")
i_down, i_q, i_up = w.index("ifdown --force -i /run/hsef-net-snap/wifi.conf wlp7s0"), w.index("wifi-quiesce wlp7s0"), w.index("ifup wlp7s0")
res.append(ok(i_down < i_q < i_up, "وايفاي: ifdown ثم wifi-quiesce ثم ifup"))
res.append(ok(w.count("wifi-quiesce wlp7s0") == 2 and "||" in w and w.count("ifup wlp7s0") == 2, "وايفاي: إن فشل ifup ننتظر ونعيده مرة"))
c = g["net_up_cmd"]("eno1", "wired", None, "; X")
res.append(ok("wifi-quiesce" not in c and c.startswith("ifdown --force eno1;") and c.endswith("ifup eno1; X"), "كابل: كما كان بلا انتظار"))

# 6) يُستعمل في التثبيت وفي الرجوع التلقائي، والأمر مقيَّد باسم واجهة سليم
ns = src.split("def net_set", 1)[1].split("\n# البند 108", 1)[0]
nr = src.split("def net_revert", 1)[1].split("\ndef ", 1)[0]
res.append(ok("net_up_cmd(ifc, kind, snap, base)" in ns, "net_set يستعمل net_up_cmd"))
res.append(ok("net_up_cmd(ifc, kind, snaps.get(kind))" in nr, "net_revert يستعمل net_up_cmd"))
p = subprocess.run([sys.executable, H, "wifi-quiesce", "wl p;rm"], capture_output=True, text=True, env={**os.environ, "HSEF_EXTRAS_FAKE": "1"})
res.append(ok(p.returncode != 0 and "invalid interface" in p.stderr, "wifi-quiesce يرفض اسم واجهة غير سليم"))

print(f"\n{sum(res)}/{len(res)} نجح")
