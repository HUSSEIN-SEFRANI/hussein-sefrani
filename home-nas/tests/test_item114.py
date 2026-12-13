"""البند 114: خلفية صفحة الدخول (يختارها المدير)، واسم الجهاز كبيراً، وحقوق أسفل الصفحة، ومحدد اللغة."""
import re, sys, tempfile
from pathlib import Path

APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
from werkzeug.security import generate_password_hash
from homenas import create_app, COPYRIGHT_YEAR
from homenas.core import Paths, connect

ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm in (("baba", 1), ("sara", 0)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES (?,?,?,'x')", (n, generate_password_hash("p"), adm))
db.commit()


def login(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c


baba, sara, anon = login(1), login(2), app.test_client()
page = anon.get("/login").get_data(as_text=True)
res.append(ok(re.search(r'class="lbg lbg-(\d+)"', page) is not None, "الصفحة العامة (بلا حساب) فيها خلفية تلقائية"))
res.append(ok(f"© {COPYRIGHT_YEAR}" in page and "SEFRANI HUSSEIN" in page and 'href="https://homeanab.com"' in page
              and 'target="_blank"' in page and "noopener" in page, "سطرا الحقوق (السنة من الكود) ورابط الموقع"))
res.append(ok(page.index('<footer class="auth-foot"') > page.index("</main>"), "الحقوق خارج صندوق الدخول (أسفل الصفحة)"))
res.append(ok('class="srv"' in page and "I18N.switcher" in page, "اسم الجهاز كبيراً ومحدد اللغة في الصفحة"))
auto = re.search(r"lbg-(\d+)", page).group(1)
res.append(ok(auto == re.search(r"lbg-(\d+)", anon.get("/login").get_data(as_text=True)).group(1), "الخلفية التلقائية ثابتة"))
res.append(ok(anon.get("/api/admin/login-bg").status_code in (401, 403), "الإعداد بلا دخول مرفوض"))
res.append(ok(sara.get("/api/admin/login-bg").status_code == 403 and sara.post("/api/admin/login-bg", json={"bg": "3"}).status_code == 403, "غير المدير مرفوض"))
g = baba.get("/api/admin/login-bg").get_json()
res.append(ok(len(g["names"]) == 10 and g["chosen"] == "", "المدير يرى 10 خلفيات وبلا اختيار"))
res.append(ok(all((APP / "static/img/login" / f"{n}.jpg").exists() for n in g["names"]), "ملفات الخلفيات العشر موجودة"))
pick = "7" if auto != "7" else "8"
res.append(ok(baba.post("/api/admin/login-bg", json={"bg": pick}).get_json()["current"] == int(pick), "اختيار خلفية"))
res.append(ok(f"lbg-{pick}" in anon.get("/login").get_data(as_text=True), "صفحة الدخول تعرض ما اختاره المدير"))
res.append(ok(baba.post("/api/admin/login-bg", json={"bg": "11"}).status_code == 400 and baba.post("/api/admin/login-bg", json={"bg": "x"}).status_code == 400, "قيمة غير صحيحة مرفوضة"))
baba.post("/api/admin/login-bg", json={"bg": ""})
res.append(ok(f"lbg-{auto}" in anon.get("/login").get_data(as_text=True), "«تلقائي» يعيد الخلفية من الاسم"))
css = (APP / "static/css/login-bg.css").read_text()
res.append(ok(all(f".lbg-{i} " in css for i in range(1, 11)), "CSS فيه الخلفيات العشر"))
tr = (APP / "homenas/transfer.py").read_text()
res.append(ok('"login_bg"' in tr.split("DEVICE_KEYS")[1].split("\n")[0], "الخلفية تخص الجهاز فلا تنتقل بالاستيراد"))
d = (APP / "static/js/i18n-dict.js").read_text()
res.append(ok('"جميع الحقوق محفوظة"' in d and '"الموقع:"' in d, "السطران مترجمان للغات الأربع"))
res.append(ok(sum(f.stat().st_size for f in (APP / "static/img/login").glob("*.jpg")) < 2_000_000, "حجم الصور أقل من 2 ميغا"))
res.append(ok(all((APP / "static/fonts" / f"dubai-{w}.woff2").stat().st_size > 10000 for w in ("Regular", "Medium", "Bold"))
              and 'font-family: "Dubai"' in css and css.count("@font-face") == 3, "خط دبي (3 أوزان) لصفحة الدخول فقط"))
print(f"{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
