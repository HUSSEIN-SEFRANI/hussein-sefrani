"""البند 100: «سلة المحذوفات» تعرض كل سلال المستخدم (الشخصي وكل مجلد مشترك) مع زر «استرجاع».
قبل: الزر الجانبي يفتح سلة المجلد الشخصي وحدها، والحذف من مجلد مشترك يذهب إلى #recycle في جذر ذلك المجلد
فتظهر الرسالة «سلة المحذوفات فارغة» والملف في مكان آخر."""
import os, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp()); cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 80, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
for n, adm in (("baba", 1), ("sara", 0)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES (?,?,?,'x')", (n, generate_password_hash("p"), adm))
shares = {}
for n in ("الأفلام", "للقراءة", "سري"):
    d = T / n; d.mkdir(); shares[n] = d
    db.execute("INSERT INTO folders(name,path,created_at) VALUES (?,?,'x')", (n, str(d)))
fid = lambda n: db.execute("SELECT id FROM folders WHERE name=?", (n,)).fetchone()[0]
db.execute("INSERT INTO folder_perms(folder_id,user_id,perm) VALUES (?,2,'rw')", (fid("الأفلام"),))   # سارة: الأفلام كتابة
db.execute("INSERT INTO folder_perms(folder_id,user_id,perm) VALUES (?,2,'ro')", (fid("للقراءة"),))   # للقراءة فقط
db.commit()
for n in ("baba", "sara"): (P.homes / n).mkdir(parents=True, exist_ok=True)
def login(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c
baba, sara = login(1), login(2)
bins = lambda c: {b["label"]: b for b in c.get("/api/files/bins").get_json()["bins"]}

res.append(ok(bins(sara) == {}, "لا شيء محذوف: لا سلال (الرسالة «فارغة» صحيحة)"))
# سارة تحذف: ملف شخصي، وملفاً داخل مجلد فرعي في «الأفلام»، ومجلداً جديداً كاملاً من «الأفلام» (حالة صاحب المشروع)
(P.homes / "sara" / "mine.txt").write_text("hi")
(shares["الأفلام"] / "sub").mkdir(); (shares["الأفلام"] / "sub" / "movie.mkv").write_bytes(b"x" * 100)
(shares["الأفلام"] / "newdir").mkdir(); (shares["الأفلام"] / "newdir" / "a.txt").write_text("a")
for vp in ("/home/mine.txt", "/الأفلام/sub/movie.mkv", "/الأفلام/newdir"):
    _r = sara.post("/api/files/delete", json={"paths": [vp]}); assert _r.status_code == 200, (vp, _r.status_code, _r.get_data(as_text=True)[:200])
b = bins(sara)
res.append(ok(set(b) == {"المجلد الشخصي", "الأفلام"}, f"السلال: الشخصية و«الأفلام» معاً ← {sorted(b)}"))
res.append(ok(b["الأفلام"]["files"] == 2 and b["الأفلام"]["bytes"] == 101 and b["المجلد الشخصي"]["files"] == 1, "عدد الملفات وحجمها صحيح لكل سلة"))
res.append(ok(b["الأفلام"]["path"] == "/الأفلام/#recycle" and sara.get("/api/files/list?path=" + b["الأفلام"]["path"]).status_code == 200, "رابط السلة يفتح (يمر عبر الصلاحيات المعتادة)"))
res.append(ok("سري" not in b and "للقراءة" not in b, "لا تظهر سلة مجلد لا تملكه ولا مجلد للقراءة فقط"))
bb = bins(baba)
res.append(ok({"sara"} <= set(bb) and bb["sara"]["files"] == 1, "المدير يرى سلال المستخدمين أيضاً"))

# استرجاع: مجلد فرعي كامل، وملف، ومجلد جديد كامل
r = sara.post("/api/files/restore", json={"paths": ["/الأفلام/#recycle/sub/movie.mkv", "/الأفلام/#recycle/newdir", "/home/#recycle/mine.txt"]}).get_json()
res.append(ok(r["count"] == 3 and r["renamed"] == 0, f"استُرجعت 3 عناصر ← {r}"))
res.append(ok((shares["الأفلام"] / "sub" / "movie.mkv").read_bytes() == b"x" * 100 and (shares["الأفلام"] / "newdir" / "a.txt").read_text() == "a"
              and (P.homes / "sara" / "mine.txt").read_text() == "hi", "رجعت كلها إلى مكانها الأصلي بمحتواها"))
res.append(ok(not (shares["الأفلام"] / "#recycle" / "sub").exists(), "مجلد السلة الذي فرغ حُذف"))
res.append(ok(bins(sara) == {}, "السلال فارغة بعد الاسترجاع"))

# تعارض الاسم: لا يُستبدل شيء
(P.homes / "sara" / "mine.txt").write_text("OLD")
sara.post("/api/files/delete", json={"paths": ["/home/mine.txt"]})
(P.homes / "sara" / "mine.txt").write_text("NEW")
r = sara.post("/api/files/restore", json={"paths": ["/home/#recycle/mine.txt"]}).get_json()
res.append(ok(r["renamed"] == 1 and (P.homes / "sara" / "mine.txt").read_text() == "NEW" and (P.homes / "sara" / "mine (1).txt").read_text() == "OLD",
              "اسم موجود: الملف الحالي لا يُستبدل، والمسترجَع يأخذ رقماً"))

# أخطاء
bad = [sara.post("/api/files/restore", json={"paths": ["/home/mine.txt"]}),                 # ليس داخل سلة
       sara.post("/api/files/restore", json={"paths": ["/home/#recycle"]}),                 # السلة نفسها
       sara.post("/api/files/restore", json={"paths": ["/للقراءة/#recycle/x"]}),            # للقراءة فقط
       sara.post("/api/files/restore", json={"paths": ["/سري/#recycle/x"]})]               # لا صلاحية
res.append(ok([x.status_code for x in bad] == [400, 400, 403, 404], f"الأخطاء مضبوطة ← {[x.status_code for x in bad]}"))
res.append(ok(app.test_client().get("/api/files/bins").status_code in (401, 403), "بلا تسجيل دخول لا شيء"))

# الواجهة (ثابت): الزر يفتح القائمة، «استرجاع»، واسم السلة المعروض
js = (APP / "static/js/apps/files.js").read_text(encoding="utf-8")
res.append(ok("/api/files/bins" in js and "this.openBins()" in js and "['سلة المحذوفات', null, 'trash']" in js and "['سلة المحذوفات', '/home/#recycle'" not in js,
              "الزر الجانبي يفتح كل السلال لا سلة المجلد الشخصي وحدها"))
res.append(ok("/api/files/restore" in js and "inBin && { label: 'استرجاع إلى مكانه'" in js, "«استرجاع إلى مكانه» في قائمة العنصر داخل السلة"))
res.append(ok(js.count("binName(") >= 4 and "🗑️ سلة المحذوفات" in js, "المجلد #recycle يُعرض باسم «سلة المحذوفات» في القوائم والمسار والعنوان"))
d = (APP / "static/js/i18n-dict.js").read_text(encoding="utf-8")
res.append(ok(all(k in d for k in ('"استرجاع إلى مكانه"', '"تم استرجاع"', '"إلى أماكنها"')), "الترجمات موجودة"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
