"""البند 84: دليل الاستخدام المطبوع (صفحتان A4) على الجهاز بلا إنترنت، ورابطه في لوحة التحكم."""
import re
import sys
import tempfile
import zlib
from pathlib import Path
APP = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
docs = APP / "static/docs"
pdf, src = docs / "guide-ar.pdf", docs / "guide-ar.html"
data = pdf.read_bytes() if pdf.exists() else b""
res.append(ok(data.startswith(b"%PDF-"), "الملف guide-ar.pdf موجود وهو PDF"))
res.append(ok(50_000 < len(data) <= 3 * 1024 * 1024, f"حجمه معقول (≤3 ميغا): {len(data) // 1024} KB"))
pages = len(re.findall(rb"/Type\s*/Page[^s]", data))
res.append(ok(pages == 2, f"صفحتان بالضبط: {pages}"))
res.append(ok(b"/MediaBox [0 0 595" in data or b"/MediaBox [0 0 594" in data, "مقاس A4"))
res.append(ok(b"Cairo" in data, "الخط Cairo مضمّن في الـPDF"))

html = src.read_text(encoding="utf-8") if src.exists() else ""
res.append(ok('dir="rtl"' in html and 'lang="ar"' in html, "المصدر HTML عربي RTL"))
need = ["التنصيب", "أول تشغيل", "إضافة قبضة", "Battletron", "RTL8821CU", "MT7601U", "TP-Link UB500",
        "AIC8800", "Archer T2U", "النظام ← التحديث", "✔ التحديث موقّع", "latest.json", "hsef-app-", "تقرير للدعم",
        "الكابل أفضل من الوايفاي", "للتواصل:", "releases/latest"]
miss = [w for w in need if w not in html]
res.append(ok(not miss, "الأقسام الستة كلها في الدليل" + (f" (ناقص: {miss})" if miss else "")))

# لا نص شخصي: لا هاتف ولا بريد، والصور من نظام تجريبي فقط
txt = re.sub(r"<[^>]+>", " ", html)
phone = re.search(r"(\+|00)\s?\d{2}[\d\s]{6,}|\b0\d{3}[\s\d]{6,}|494\s?49", txt)
mail = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", html)
res.append(ok(not phone and not mail, "لا رقم هاتف ولا بريد في الدليل (سطر «للتواصل» فارغ)"))
imgs = set(re.findall(r'src="([^"]+)"', html))
res.append(ok(imgs <= {"img/logo.svg", "img/tv-settings.jpg", "img/control.jpg"}
              and all((docs / i).exists() for i in imgs), f"الصور من النظام التجريبي فقط وموجودة: {sorted(imgs)}"))
# نص الـPDF نفسه: لا أرقام هواتف/بريد (نفك تدفقات النص المضغوطة)
raw = b""
for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
    try:
        raw += zlib.decompress(m.group(1))
    except Exception:
        pass
res.append(ok(not re.search(rb"[\w.]+@[\w-]+\.\w+", raw), "لا بريد في الـPDF"))

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
about = js.split("function aboutCard() {")[1].split("\n}")[0]
res.append(ok('href="${guideHref()}"' in about and "guide-${GUIDE_LANGS.includes(g) ? g : 'ar'}.pdf" in js and "📘 دليل الاستخدام" in about,
              "رابط «📘 دليل الاستخدام» في بطاقة «حول النظام» (قسم «عام»، و«حسابي» لغير المدير)"))
res.append(ok("دليل الاستخدام" in js.split("id: 'general'")[1].split("}")[0], "البحث في لوحة التحكم يجد «دليل الاستخدام»"))

# السيرفر يقدّم الملف بلا إنترنت
from homenas import create_app  # noqa: E402
with tempfile.TemporaryDirectory() as d:
    app = create_app({"secret_key": "t84", "data_dir": d, "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}, start_indexer=False)
    r = app.test_client().get("/static/docs/guide-ar.pdf")
    res.append(ok(r.status_code == 200 and r.data[:5] == b"%PDF-", f"السيرفر يقدّم /static/docs/guide-ar.pdf ({r.status_code})"))
    r.close()

root = APP.parent / "tools/build-guide.sh"
res.append(ok(root.exists() and "guide-${lang}.html" in root.read_text(encoding="utf-8"), "سكربت إعادة البناء tools/build-guide.sh"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
