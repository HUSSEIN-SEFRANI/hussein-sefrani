"""البند 112: كل برامج الجهاز (لا التحديث وحده) تفضّل IPv4 على IPv6، لأن IPv6 لا يخرج من راوتر صاحب المشروع (أثبته قسم
update-net: IPv4 فوراً وIPv6 ينتهي بعد 4 ثوانٍ) فكان كل اتصال يضيّع مهلته. سطر واحد في /etc/gai.conf عند كل تثبيت وتحديث."""
import os, runpy, sys, tempfile
from pathlib import Path

APP = Path(sys.argv[1]).resolve()
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
g = g["net_fixups"].__globals__   # الدوال تقرأ هذا القاموس (run_path يرجع نسخة)
src = Path(H).read_text(encoding="utf-8")
tmp = Path(tempfile.mkdtemp())
conf = tmp / "gai.conf"
g["GAI_CONF"] = conf
fn = g["ensure_ipv4_preferred"]
ACTIVE = lambda t: [l for l in t.splitlines() if l.strip() and not l.lstrip().startswith("#")]

# 1) السطر هو نفسه السطر الموثّق في ملف glibc الافتراضي (معلَّقاً)
real = Path("/etc/gai.conf")
line = g["GAI_LINE"].strip()
if real.exists():
    res.append(ok(("#" + line) in real.read_text().replace("\t", " ") or any(l.lstrip("# ").split() == line.split() for l in real.read_text().splitlines()),
                  f"السطر «{line}» هو نفسه السطر الذي يوصي به ملف glibc الافتراضي (للمواقع التي تفضّل IPv4)"))
else:
    res.append(ok(line == "precedence ::ffff:0:0/96  100", "صيغة السطر حسب توثيق glibc"))

# 2) لا ملف: يُنشأ بالسطر الفعّال وصلاحيات القراءة للجميع
fn()
t = conf.read_text()
res.append(ok(ACTIVE(t) == [line] and oct(conf.stat().st_mode & 0o777) == "0o644", "لا ملف ← يُنشأ بسطر واحد فعّال (0644)"))

# 3) ملف ديبيان الافتراضي (كله تعليقات): يُضاف السطر ويبقى النص الأصلي
conf.write_text("# Configuration for getaddrinfo(3).\n#\n#precedence ::ffff:0:0/96  100\n#label ::/0 1\n")
fn()
t = conf.read_text()
res.append(ok(ACTIVE(t) == [line] and "# Configuration for getaddrinfo(3)." in t and "#precedence ::ffff:0:0/96  100" in t and t.endswith("\n"),
              "ملف التعليقات الافتراضي ← يُضاف السطر الفعّال ويبقى الأصل كما هو"))

# 4) مرتان: لا يتكرر ولا يتغير الملف
before = conf.read_text(); m1 = conf.stat().st_mtime_ns
fn(); fn()
res.append(ok(conf.read_text() == before and conf.stat().st_mtime_ns == m1, "يتكرر مع كل تحديث: لا يغيّر الملف ولا يكرر السطر"))

# 5) سطر وضعه المدير بقيمة أخرى (أو بمسافات): يُحترم ولا يُكتب فوقه
for custom in ("precedence ::ffff:0:0/96 50\n", "  precedence   ::ffff:0:0/96\t10\n"):
    conf.write_text("label ::1/128 0\n" + custom)
    before = conf.read_text()
    fn()
    res.append(ok(conf.read_text() == before, f"سطر المدير «{custom.strip()}» يُحترم كما هو"))

# 6) ملف بلا سطر نهاية، أو فارغ
conf.write_text("label ::1/128 0")
fn()
res.append(ok(ACTIVE(conf.read_text()) == ["label ::1/128 0", line] and "label ::1/128 0\n" in conf.read_text(), "ملف بلا سطر أخير ← لا يلتصق السطر الجديد بالقديم"))
conf.write_text("")
fn()
res.append(ok(ACTIVE(conf.read_text()) == [line], "ملف فارغ ← يُكتب السطر"))

# 7) لا يترك ملفاً مؤقتاً، ويتجاهل الخطأ بصمت (مجلد لا يُكتب فيه) فلا يسقط التحديث
res.append(ok(not list(tmp.glob("*.hsef-tmp")), "لا ملف مؤقت متبقٍّ"))
g["GAI_CONF"] = Path("/proc/none/gai.conf")
try:
    fn(); fine = True
except Exception as e:   # noqa: BLE001
    fine = False
res.append(ok(fine, "تعذّر الكتابة ← يتجاوز بصمت ولا يسقط net-fixups"))
g["GAI_CONF"] = conf

# 8) الوضع التجريبي لا يلمس شيئاً
conf.unlink()
g["FAKE"] = True
fn()
g["FAKE"] = False
res.append(ok(not conf.exists(), "الوضع التجريبي (FAKE) لا يكتب شيئاً"))

# 9) يُستدعى مع كل تثبيت وتحديث، ولا يعطّل IPv6 ولا يحذف شيئاً
nf = src[src.index("def net_fixups"):src.index("def net_fixups") + 500]
res.append(ok("ensure_ipv4_preferred()" in nf, "يُستدعى من net-fixups"))
res.append(ok("net-fixups" in (APP / "appliance/install.sh").read_text(), "والمثبّت يشغّل net-fixups"))
body = src[src.index("def ensure_ipv4_preferred"):src.index("def net_fixups")]
res.append(ok("sysctl" not in body and "disable_ipv6" not in body and "unlink" not in body, "لا يعطّل IPv6 ولا يحذف ملفاً (ترتيب الأفضلية فقط)"))

print(f"\n{sum(res)}/{len(res)} نجح")
