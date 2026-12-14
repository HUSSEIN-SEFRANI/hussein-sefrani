"""البند 117: دليل الاستخدام المطبوع بلغة الجهاز (عربي/فرنسي/إنجليزي)، ورابطه يتبع لغة اللوحة."""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve()
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
docs = APP / "static/docs"
for lang, dr in (("ar", "rtl"), ("fr", "ltr"), ("en", "ltr")):
    h, p = docs / f"guide-{lang}.html", docs / f"guide-{lang}.pdf"
    html = h.read_text(encoding="utf-8") if h.exists() else ""
    data = p.read_bytes() if p.exists() else b""
    res.append(ok(f'lang="{lang}" dir="{dr}"' in html, f"{lang}: المصدر موجود واتجاهه {dr}"))
    res.append(ok(data.startswith(b"%PDF-") and 50_000 < len(data) <= 3 * 1024 * 1024 and b"Cairo" in data
                  and len(re.findall(rb"/Type\s*/Page[^s]", data)) == 2, f"{lang}: PDF صفحتان والخط مضمّن ({len(data) // 1024} KB)"))
    txt = re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", html, flags=re.S))
    # لا هاتف ولا بريد ولا IP حقيقي (المثال 192.168.1.50 مسموح) ولا بيانات شخصية
    ips = [i for i in re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", txt) if i != "192.168.1.50"]
    phone = re.search(r"(\+|00)\s?\d{2}[\d\s]{6,}|\b0\d{3}[\s\d]{6,}", txt)
    mail = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", html)
    res.append(ok(not ips and not phone and not mail, f"{lang}: لا IP ولا هاتف ولا بريد"))
    imgs = set(re.findall(r'src="([^"]+)"', html))
    res.append(ok(imgs <= {"img/logo.svg", "img/tv-settings.jpg", "img/control.jpg"} and all((docs / i).exists() for i in imgs), f"{lang}: صور النظام التجريبي فقط"))
    if lang != "ar":
        res.append(ok(not re.search(r"[؀-ۿ]", txt), f"{lang}: بلا حروف عربية في النص"))
        for w in ("RTL8821CU", "Battletron", "latest.json", "releases/latest", "AIC8800", "Archer T2U"):
            res.append(ok(w in html, f"{lang}: يحوي {w}"))
        res.append(ok("→" in html and "←" not in html, f"{lang}: المسارات بسهم من اليسار لليمين"))

# الرابط: الدالة نفسها تُشغَّل بـNode لكل لغة، وترجع للعربي إن غاب الملف
js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
m = re.search(r"(const GUIDE_LANGS.*?\n}\n)", js, re.S)
res.append(ok(bool(m), "دالة guideHref مشتركة في system.js"))
res.append(ok(js.count("guide-ar.pdf") == 0 and js.count("${guideHref()}") == 2, "الموضعان يستعملان الدالة (لا رابط ثابت)"))
fn = m.group(1) if m else ""
def href(lang, langs=None):
    code = (fn if langs is None else fn.replace("['ar', 'fr', 'en']", repr(langs))) + \
        f"\nglobalThis.window={{I18N:{{lang:{lang!r}}}}};console.log(guideHref());"
    f = Path(tempfile.mkdtemp()) / "t.js"
    f.write_text(code, encoding="utf-8")
    r = subprocess.run(["node", str(f)], capture_output=True, text=True)
    shutil.rmtree(f.parent, ignore_errors=True)
    return r.stdout.strip()
exp = {"fr": "fr", "en": "en", "tr": "en", "nl": "en", "ar": "ar", "xx": "ar"}
got = {k: href(k) for k in exp}
res.append(ok(all(got[k] == f"/static/docs/guide-{v}.pdf" for k, v in exp.items()), f"fr→fr، en/tr/nl→en، غير ذلك→ar: {got}"))
res.append(ok(href("fr", ["ar"]) == "/static/docs/guide-ar.pdf" and href("tr", ["ar", "fr"]) == "/static/docs/guide-ar.pdf", "يرجع للعربي إن غاب الملف"))
res.append(ok(all((docs / f"guide-{v}.pdf").exists() for v in set(re.findall(r"'(\w\w)'", fn.split("function")[0]))), "كل لغة في القائمة لها PDF"))

b = (APP.parent / "tools/build-guide.sh").read_text(encoding="utf-8")
res.append(ok("ar fr en" in b and "guide-${lang}.pdf" in b and "scrollHeight" in b, "سكربت البناء يبني الثلاثة ويفحص الفيضان"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
