"""البند 102: «ما الجديد» عند تحديث الجهاز كانت فارغة دائماً (latest.json لا يحمل ملاحظات). الآن النشر يأخذ نصاً بسيطاً من قسم الإصدار
في CHANGELOG.md (tools/release-notes.py) ويضعه في `notes`، والجهاز يعرضه، ولا يدخل في التوقيع. وقاعدة صاحب المشروع (2026-12-10):
التعديلات تُكتب مبسطة (سطر قصير بلغة المستخدم)."""
import importlib.machinery, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, types
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); ROOT = APP.parent
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
os.environ["HSEF_EXTRAS_FAKE"] = "1"


def load(path):
    loader = importlib.machinery.SourceFileLoader("hx_" + str(abs(hash(str(path)))), str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader); m = importlib.util.module_from_spec(spec); loader.exec_module(m)
    return m


TOOL = ROOT / "tools/release-notes.py"
rn = load(TOOL)
SAMPLE = """# سجل

## v2.1.3

- 🆕 **شيء جديد:** سطر بسيط عن `التعديل` مع [رابط](https://x.y/z).
- بلا رمز في البداية
هذه فقرة لا تدخل.

## v2.1.2

- 🗑️ **السلة:** تعرض كل السلال.
- 🎮 لعبة جديدة.
- """ + "كلمة " * 120 + """

## v2.1.1

- 📺 الإضافات على التلفاز.
"""

# 1) المستخرِج
n = rn.notes("2.1.2", SAMPLE).splitlines()
res.append(ok(n[0] == "🗑️ السلة: تعرض كل السلال." and n[1] == "🎮 لعبة جديدة.", f"قسم الإصدار فقط، بلا ماركداون (غامق وكود) ← {n[:2]}"))
res.append(ok(len(n) == 3 and n[2].startswith("• ") and n[2].endswith("…") and len(n[2]) <= rn.LINE_MAX + 3, "السطر بلا رمز يأخذ نقطة، والسطر الطويل جداً يُقصّ عند كلمة بنقاط ..."))
n2 = rn.notes("2.1.3", SAMPLE)
res.append(ok(n2.splitlines() == ["🆕 شيء جديد: سطر بسيط عن التعديل مع رابط.", "• بلا رمز في البداية"], f"رابط ماركداون ← نصه فقط، والفقرات لا تدخل ← {n2.splitlines()}"))
res.append(ok(rn.notes("9.9", SAMPLE) == "" and rn.notes("2.1", SAMPLE) == "", "إصدار غير موجود (أو رقم يشبهه كبداية) ← نص فارغ، بلا انهيار"))
big = "## v1.0\n\n" + "".join(f"- 🔹 تعديل رقم {i} " + "ب" * 100 + "\n" for i in range(200))
res.append(ok(len(rn.notes("1.0", big)) <= rn.TOTAL_MAX and rn.TOTAL_MAX < 4000, "المجموع تحت حدّ الجهاز (4000) مهما كثرت الأسطر"))
real = subprocess.run([sys.executable, str(TOOL), "2.1.2", str(APP / "CHANGELOG.md")], capture_output=True, text=True)
res.append(ok(real.returncode == 0 and real.stdout.strip() and "**" not in real.stdout and "`" not in real.stdout, "على CHANGELOG.md الحقيقي (قسم 2.1.2): نص عادي غير فارغ"))

# 2) النشر: خطوة homenas-iso.yml تُشغَّل كما هي، فيحمل latest.json الملاحظات ويبقى التوقيع سليماً
wf = (ROOT / ".github/workflows/homenas-iso.yml").read_text(encoding="utf-8")
step = wf.split('- name: Publish the update package (branch "updates", read by the devices)')[1]
script = step.split("run: |\n", 1)[1].split('\n          cd "$D"')[0]
script = "\n".join(l[10:] for l in script.splitlines()).replace("${{ steps.meta.outputs.version }}", "2.1.3")
src = (APP / "appliance/hsef-extras").read_text(encoding="utf-8")


def run_ci(pub, secret, with_tools=True, notes_text="- 🆕 **تجربة:** سطر بسيط."):
    w = Path(tempfile.mkdtemp()); (w / "home-nas/appliance").mkdir(parents=True); (w / "tmp").mkdir()
    s = re.sub(r"UPDATE_KEYS: list\[str\] = \[.*?\n\]|UPDATE_KEYS: list\[str\] = \[\]", lambda m: f"UPDATE_KEYS: list[str] = {[pub]!r}", src, count=1, flags=re.S)
    s = re.sub(r"^SIG_ENFORCE = (True|False)$", "SIG_ENFORCE = True", s, count=1, flags=re.M)
    (w / "home-nas/appliance/hsef-extras").write_text(s, encoding="utf-8")
    (w / "home-nas/hsef-app-2.1.3.tar.gz").write_bytes(b"package")
    (w / "home-nas/CHANGELOG.md").write_text("## v2.1.3\n\n" + notes_text + "\n", encoding="utf-8")
    if with_tools:
        (w / "tools").mkdir(); shutil.copy(TOOL, w / "tools/release-notes.py")
    env = {k: v for k, v in os.environ.items() if k not in ("HSEF_EXTRAS_FAKE", "HSEF_UPDATE_KEYS")}
    env |= {"RUNNER_TEMP": str(w / "tmp"), "UPDATE_SIGNING_KEY": secret}
    r = subprocess.run(["bash", "-e", "-c", script], cwd=w, env=env, capture_output=True, text=True)
    lj = w / "tmp/updates/latest.json"
    return r.returncode, (json.loads(lj.read_text()) if lj.exists() else None), r.stdout + r.stderr, w


if shutil.which("openssl"):
    T = Path(tempfile.mkdtemp()); pem = T / "k.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(pem)], check=True, capture_output=True)
    pub = subprocess.run(["openssl", "pkey", "-in", str(pem), "-pubout", "-outform", "DER"], check=True, capture_output=True).stdout[-32:].hex()
    rc, lj, out, w = run_ci(pub, pem.read_text())
    hx = load(w / "home-nas/appliance/hsef-extras")
    res.append(ok(rc == 0 and lj and lj.get("notes") == "🆕 تجربة: سطر بسيط." and hx.sig_state(lj) == "ok", f"النشر الموقّع: latest.json فيه الملاحظات البسيطة والتوقيع يقبله الجهاز ← rc={rc} {lj and lj.get('notes')}"))
    res.append(ok(list(lj) == ["version", "file", "sha256", "sig", "notes"], f"ترتيب الحقول كما كان وnotes في آخره ← {list(lj)}"))
    res.append(ok(hx.sig_state(dict(lj, notes="نص آخر")) == "ok", "الملاحظات لا تدخل في التوقيع (تغييرها لا يُبطله)، وتُعرض كنص عادي"))
    rc, lj, out, _ = run_ci(pub, pem.read_text(), with_tools=False)
    res.append(ok(rc == 0 and lj and "notes" not in lj and "sig" in lj, "بلا أداة الملاحظات: النشر لا يتوقف وlatest.json بلا notes كما كان"))
    rc, lj, out, _ = run_ci(pub, pem.read_text(), notes_text="")
    res.append(ok(rc == 0 and lj and "notes" not in lj, "قسم فارغ أو غير موجود: النشر لا يتوقف، بلا notes"))
    rc, lj, out, _ = run_ci(pub, pem.read_text(), notes_text='- 🆕 اسم "بين علامتين" وسطر\\ مائل')
    res.append(ok(rc == 0 and lj and lj.get("notes") == '🆕 اسم "بين علامتين" وسطر\\ مائل', f"علامات الاقتباس والشرطة المائلة تُكتب JSON سليماً ← {lj and lj.get('notes')}"))
else:
    res.append(ok(True, "(لا يوجد openssl هنا: فُحص المستخرِج فقط)"))

# 3) الجهاز: latest_release يقرأ notes (ويقصّها عند 4000)، وlatest.json القديم بلا notes يعمل
hx = load(APP / "appliance/hsef-extras")
import urllib.request as _u
def serve(d):
    _u.urlopen = lambda *a, **k: types.SimpleNamespace(read=lambda: json.dumps(d).encode())
serve({"version": "2.1.3", "file": "hsef-app-2.1.3.tar.gz", "sha256": "ab" * 32, "notes": "🆕 سطر\n🗑️ سطر ثانٍ"})
r = hx.latest_release()
res.append(ok(r["notes"] == "🆕 سطر\n🗑️ سطر ثانٍ" and r["version"] == "2.1.3", f"الجهاز يقرأ notes من latest.json ← {r['notes']!r}"))
serve({"version": "2.1.3", "file": "hsef-app-2.1.3.tar.gz", "sha256": "ab" * 32, "notes": "ب" * 9000})
res.append(ok(len(hx.latest_release()["notes"]) == 4000, "ملاحظات أطول من 4000 تُقصّ في الجهاز"))
serve({"version": "2.1.2", "file": "hsef-app-2.1.2.tar.gz", "sha256": "ab" * 32})
res.append(ok(hx.latest_release()["notes"] == "", "latest.json القديم بلا notes ← نص فارغ، بلا انهيار"))

# 4) الواجهة: «ما الجديد» تظهر مفتوحة إن وُجد نص، وتختفي بدل أن تظهر فارغة؛ والنص textContent (لا HTML)
js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok("${r.notes ? '<details open><summary>ما الجديد</summary>" in js and "if (r.notes) $('details div', box).textContent = r.notes;" in js,
              "لوحة التحكم: «ما الجديد» مفتوحة عند وجود نص، وتختفي بدل أن تظهر فارغة، والنص بـ textContent (لا HTML)"))

# 5) قاعدة الكتابة: أسطر «قيد التحضير» في CHANGELOG.md قصيرة (تظهر كما هي على الجهاز)
cl = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
m = re.search(r"^## قيد التحضير[^\n]*\n(.*?)(?=^## |\Z)", cl, re.S | re.M)
if m:
    lines = [rn.plain(x.strip()[2:]) for x in m.group(1).splitlines() if re.match(r"\s*[-*]\s", x)]
    long_ = [x[:40] for x in lines if len(x) > rn.LINE_MAX]
    res.append(ok(lines and not long_, f"أسطر «قيد التحضير» ({len(lines)}) قصيرة (≤ {rn.LINE_MAX} حرفاً) فتظهر كاملة على الجهاز ← {long_ or 'نعم'}"))
else:
    res.append(ok(True, "(لا قسم «قيد التحضير» الآن)"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
