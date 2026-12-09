"""البند 98: ضبط الوقت لا ينهار إذا لم يوجد الأمر hwclock (ديبيان 13: حزمة util-linux-extra).
يُشغَّل hsef-extras كما هو (بلا وضع FAKE) مع timedatectl وhwclock مزيّفين على PATH."""
import os, stat, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve()
EXTRAS = APP / "appliance" / "hsef-extras"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp())
LOG = T / "calls.log"


def stub(d, name, body):
    p = d / name
    p.write_text("#!/bin/sh\n" + body + "\n")
    p.chmod(p.stat().st_mode | stat.S_IEXEC)


def bindir(name, hwclock=None):
    d = T / name
    d.mkdir()
    stub(d, "timedatectl", f'echo "timedatectl $*" >> {LOG}')
    if hwclock is not None:
        stub(d, "hwclock", f'echo "hwclock $*" >> {LOG}\n{hwclock}')
    return d


def run(d, value="2026-12-09 10:30"):
    LOG.write_text("")
    env = {k: v for k, v in os.environ.items() if k != "HSEF_EXTRAS_FAKE"}
    env["PATH"] = f"{d}:/usr/bin:/bin"
    p = subprocess.run([sys.executable, str(EXTRAS), "time-set", value], env=env, capture_output=True, text=True, timeout=60)
    return p, LOG.read_text()


# هذا المسار فيه python3 وsh فقط؛ لا hwclock فيه (قد يوجد في /usr/sbin وهو خارج PATH هنا)
p, calls = run(bindir("nohw"))
res.append(ok(p.returncode == 0 and "Traceback" not in p.stderr, "بلا hwclock: الضبط ينجح بلا انهيار"))
res.append(ok("timedatectl set-time 2026-12-09 10:30" in calls, "الأمر timedatectl set-time يُنفَّذ"))

p, calls = run(bindir("hw", hwclock="exit 0"))
res.append(ok(p.returncode == 0 and "hwclock --systohc" in calls, "ومعه hwclock: يُستدعى --systohc"))
res.append(ok(calls.strip().splitlines()[-1] == "hwclock --systohc", "hwclock يأتي بعد ضبط الوقت لا قبله"))

p, calls = run(bindir("hwfail", hwclock="exit 1"))
res.append(ok(p.returncode == 0 and "Traceback" not in p.stderr, "فشل hwclock لا يُفشل الضبط"))

p, calls = run(bindir("bad"), value="غير صالح")
res.append(ok(p.returncode != 0 and "set-time" not in calls, "مدخل خاطئ يُرفض قبل أي أمر"))

src = EXTRAS.read_text(encoding="utf-8")
i = src.index("def time_set")
body = src[i:src.index("def offline_set")]
res.append(ok("shutil.which(\"hwclock\")" in body, "الكود يتحقق من وجود hwclock قبل استدعائه"))
print(f"\n{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
