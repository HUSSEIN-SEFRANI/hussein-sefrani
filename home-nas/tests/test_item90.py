"""البند 90: رابط المتجر داخل السيرفر (لوحة التحكم ← التفعيل): «اشترِ كود التفعيل من المتجر» برقم الجهاز."""
import os, sys, tempfile, urllib.parse
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, activation
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 8082, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)

res.append(ok(activation.STORE_URL == "https://homeanab.com/store/", "عنوان المتجر = homeanab.com/store/"))
dev = "ABCDEF1234567890"
u = activation.store_url(dev)
q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
res.append(ok(u.startswith(activation.STORE_URL) and q.get("device") == [activation.show_device(dev)],
              f"الرابط يحمل رقم الجهاز كما يُعرض ← {u}"))
res.append(ok(activation.store_url("") == activation.STORE_URL, "بلا رقم جهاز: رابط المتجر وحده"))
with app.app_context():
    st = activation.status()
res.append(ok("store" in st and st["store"].startswith(activation.STORE_URL), "حالة التفعيل فيها «store»"))

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok("act-store" in js and "s.store" in js and "s.state !== 'free'" in js and 'target="_blank"' in js,
              "بطاقة «اشترِ كود التفعيل من المتجر» في قسم التفعيل (تُخفى إن كان التفعيل مجانياً بلا انتهاء، وتفتح في نافذة جديدة)"))
d = (APP / "static/js/i18n-dict.js").read_text(encoding="utf-8")
res.append(ok(all(k in d for k in ('"🛒 اشترِ كود التفعيل من المتجر"', '"فتح المتجر"')), "الترجمات (EN/FR/TR/NL)"))
res.append(ok("urlopen" not in activation.store_url.__code__.co_names, "لا يتصل السيرفر بالمتجر (الرابط يُفتح في متصفح المستعمل فقط)"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
