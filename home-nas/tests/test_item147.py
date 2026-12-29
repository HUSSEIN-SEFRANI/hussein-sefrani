"""البند 147: المدير يختار عدد النجوم بحرية عند الإضافة أو الخصم أو الإهداء: الاختيارات الجاهزة (1–20) ورقم اختياري
(من لوحة التحكم ومن التلفاز)، والحد في السيرفر 1000."""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
for n, adm, role in (("baba", 1, "adult"), ("sara", 0, "kid"), ("omar", 0, "kid")):
    db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,created_at) VALUES (?,?,?,?,'x')", (n, generate_password_hash("p"), adm, role))
db.execute("UPDATE users SET tv_pin=? WHERE id=1", (generate_password_hash("1234"),))
db.commit()

def panel(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c
def tvc(uid):
    c = app.test_client()
    with c.session_transaction() as s: s["tv_uid"] = uid
    return c
def bal(uid):
    return db.execute("SELECT balance FROM stars WHERE user_id=?", (uid,)).fetchone()[0]

adm = panel(1)
d = adm.get("/api/stars").get_json()
res.append(ok(d.get("max_move") == 1000, "لوحة النجوم تعطي الحد الأقصى (1000) لواجهتي اللوحة والتلفاز"))
b0 = bal(2)
r = adm.post("/api/stars/adjust", json={"to": 2, "amount": 7, "reason": "ترتيب الغرفة", "kind": "give"})
res.append(ok(r.status_code == 200 and bal(2) == b0 + 7, "إضافة 7 نجوم (رقم ليس بين الاختيارات الجاهزة)"))
r = adm.post("/api/stars/adjust", json={"to": 2, "amount": 250, "reason": "جائزة", "kind": "give"})
res.append(ok(r.status_code == 200 and bal(2) == b0 + 257, "إضافة 250 نجمة (كان الحد 100)"))
r = adm.post("/api/stars/adjust", json={"to": 2, "amount": 1000, "reason": "جائزة كبرى", "kind": "give"})
res.append(ok(r.status_code == 200 and bal(2) == b0 + 1257, "إضافة 1000 تقبل (الحد الأقصى)"))
r = adm.post("/api/stars/adjust", json={"to": 2, "amount": 1001, "reason": "x", "kind": "give"})
res.append(ok(r.status_code == 400 and "1000" in r.get_data(as_text=True) and bal(2) == b0 + 1257, "1001 مرفوضة برسالة الحد، والرصيد لا يتغيّر"))
for bad in (0, -5, "abc"):
    r = adm.post("/api/stars/adjust", json={"to": 2, "amount": bad, "reason": "x", "kind": "give"})
    res.append(ok(r.status_code == 400, f"قيمة غير صالحة ({bad!r}) مرفوضة"))
r = adm.post("/api/stars/adjust", json={"to": 2, "amount": 37, "reason": "عدم سماع الكلام", "kind": "take"})
res.append(ok(r.status_code == 200 and bal(2) == b0 + 1257 - 37, "خصم 37 نجمة برقم اختياري"))
r = adm.post("/api/stars/adjust", json={"to": 2, "amount": 900, "reason": "خصم كبير", "kind": "take"})
res.append(ok(r.status_code == 200 and bal(2) == b0 + 1257 - 37 - 900, "الخصم الكبير ينقص من الرصيد فقط"))
r = adm.post("/api/stars/adjust", json={"to": 2, "amount": 999, "reason": "خصم أكبر من الرصيد", "kind": "take"})
res.append(ok(r.status_code == 200 and bal(2) == 0, "خصم أكبر من الرصيد يصفّر الرصيد ولا ينزل تحت الصفر"))
# إهداء برقم اختياري من رصيد المرسل (يبقى مقيّداً برصيده)
bb, bo = bal(1), bal(3)
r = adm.post("/api/stars/transfer", json={"to": 3, "amount": 4, "reason": "هدية", "kind": "transfer"})
res.append(ok(r.status_code == 200 and bal(1) == bb - 4 and bal(3) == bo + 4, "الإهداء برقم اختياري (4) ينقل من رصيد المرسل إلى المستلم"))
r = adm.post("/api/stars/transfer", json={"to": 3, "amount": bb, "reason": "هدية", "kind": "transfer"})
res.append(ok(r.status_code == 400 and bal(1) == bb - 4, "الإهداء أكبر من الرصيد مرفوض والرصيد لا يتغيّر"))
# من التلفاز: أب بلا رمز لا يستطيع، ومعه الرمز يعطي رقماً اختيارياً
db.execute("UPDATE users SET tv_pin=NULL WHERE id=1"); db.commit()
r = tvc(1).post("/api/tv/stars/adjust", json={"to": 3, "amount": 37, "reason": "x", "kind": "give"})
res.append(ok(r.status_code == 403, "التلفاز: إضافة النجوم تحتاج رمز PIN للأب (كما كان)"))
db.execute("UPDATE users SET tv_pin=? WHERE id=1", (generate_password_hash("1234"),)); db.commit()
b3 = db.execute("SELECT COALESCE((SELECT balance FROM stars WHERE user_id=3),10)").fetchone()[0]
r = tvc(1).post("/api/tv/stars/adjust", json={"to": 3, "amount": 37, "reason": "المساعدة في البيت", "kind": "give"})
res.append(ok(r.status_code == 200 and bal(3) == b3 + 37, "التلفاز: إضافة 37 نجمة برقم اختياري"))
r = tvc(2).post("/api/tv/stars/adjust", json={"to": 3, "amount": 5, "reason": "x", "kind": "give"})
res.append(ok(r.status_code == 403, "الطفل لا يعطي نجوماً من التلفاز"))
res.append(ok(adm.post("/api/stars/adjust", json={"to": 3, "amount": 2000, "reason": "x", "kind": "take"}).status_code == 400, "خصم 2000 مرفوض بالحد نفسه"))

# ── الواجهات (نص) ────────────────────────────────────────────────────────
tvjs = (APP / "static/js/tv.js").read_text(encoding="utf-8")
tvcss = (APP / "static/css/tv.css").read_text(encoding="utf-8")
sp = (APP / "static/js/apps/stars.js").read_text(encoding="utf-8")
res.append(ok("function numScreen(" in tvjs and 'value: "custom"' in tvjs and "رقم آخر" in tvjs and "numScreen({" in tvjs, "التلفاز: بلاطة «رقم آخر» ولوحة أرقام لإدخال العدد"))
res.append(ok("r.max_move || 1000" in tvjs and not re.search(r'kind === "take" \? to\.balance : 100;', tvjs), "التلفاز: الحد من السيرفر لا رقم ثابت 100"))
res.append(ok(".numval" in tvcss, "تنسيق العدد الكبير في لوحة الأرقام"))
res.append(ok("name: 'custom'" in sp and "Number.isInteger(amount)" in sp and "d.max_move || 1000" in sp and "amount, reason, kind" in sp, "لوحة التحكم: خانة «أو اكتب رقماً آخر» تغلب القائمة وتتحقق من العدد الصحيح والحد"))
res.append(ok("[1, 2, 3, 5, 10, 20]" in sp and "[1, 2, 3, 5, 10, 20]" in tvjs, "الاختيارات الجاهزة (1، 2، 3، 5، 10، 20) باقية في الواجهتين"))
# الترجمة
tvd = (APP / "static/js/i18n-tv-more.js").read_text(encoding="utf-8")
pd = (APP / "static/js/i18n-more4.js").read_text(encoding="utf-8")
res.append(ok(all(f'"{k}"' in tvd for k in ("رقم آخر", "اكتب العدد", "اكتب عدداً أكبر من صفر", "رصيدك أقل من هذا العدد", "رصيده أقل من هذا العدد", "الحد الأقصى")), "التلفاز: كل العبارات الجديدة مترجمة (en/fr)"))
res.append(ok(all(f'"{k}"' in pd for k in ("أو اكتب رقماً آخر", "اختياري، ويغلب الاختيار أعلاه", "اكتب عدداً صحيحاً من", "مثلاً 7")), "اللوحة: كل العبارات الجديدة مترجمة (en/fr)"))
# نحو الملفات (حارس البند 143 يفحص الباقي)
okjs = True
for rel in ("static/js/tv.js", "static/js/apps/stars.js", "static/js/i18n-tv-more.js", "static/js/i18n-more4.js"):
    t = T / "x.mjs"; shutil.copy(APP / rel, t)
    if subprocess.run(["node", "--check", str(t)], capture_output=True).returncode: okjs = False; print("   ❌ نحو", rel)
res.append(ok(okjs, "نحو ملفات الواجهة سليم (node --check)"))
chg = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
sec = re.search(r"## قيد التحضير[^\n]*\n(.*?)(?=\n## )", chg, re.S)
line = [l for l in (sec.group(1) if sec else "").splitlines() if l.startswith("- ") and "رقم آخر" in l]
res.append(ok(len(line) == 1 and len(line[0]) <= 220, "سطر في سجل التعديلات ≤ 220 حرفاً"))
print(f"{sum(res)}/{len(res)} نجح")
