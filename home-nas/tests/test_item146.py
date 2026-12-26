"""البند 146: «الرسائل» تكتب في التلفاز/تطبيقات/الرسائل، وترحيل ما في «تلفاز» القديم بلا ضياع."""
import json, sys, tempfile, shutil, io
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, letters
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
for n, adm, role in (("baba", 1, "adult"), ("sara", 0, "kid"), ("omar", 0, "kid")):
    db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,created_at) VALUES (?,?,?,?,'x')", (n, generate_password_hash("p"), adm, role))
db.commit()
def tv(uid):
    c = app.test_client()
    with c.session_transaction() as s: s["tv_uid"] = uid
    return c
baba, sara, omar = tv(1), tv(2), tv(3)
PDF = b"%PDF-1.4\n" + b"x" * 500
def send(c, to, name="رسالة", save=False):
    return c.post("/api/tv/letters/send" + ("?save=1" if save else ""), data={"meta": json.dumps({"to": to, "subject": "s", "body": "b", "name": name}),
                  "pdf": (io.BytesIO(PDF), "l.pdf")}, content_type="multipart/form-data")
H = lambda u: P.homes / u
NEW = ("التلفاز", "تطبيقات", "الرسائل"); OLD = ("تلفاز", "تطبيقات", "الرسائل")
res.append(ok(letters.BASE == NEW and "التلفاز/تطبيقات/الرسائل/" in (APP / "static/tvapps/letters/game.js").read_text(encoding="utf-8")
              and "`تلفاز/" not in (APP / "static/tvapps/letters/game.js").read_text(encoding="utf-8"), "السيرفر والواجهة يستعملان «التلفاز»"))
r = send(baba, 2)
res.append(ok(r.get_json()["folder"] == "التلفاز/تطبيقات/الرسائل/الصادر" and (H("sara").joinpath(*NEW, "الوارد", "رسالة.pdf")).is_file()
              and not H("sara").joinpath("تلفاز").exists(), "الإرسال الجديد يكتب في «التلفاز» ولا يُنشئ «تلفاز»"))

# ---- نظام قديم: ملفات في «تلفاز» + صفوف تشير إليها
def old_msg(user, uid, box, name, read, content=PDF, extra_content=None):
    f = H(user).joinpath(*OLD, letters.BOXES[box], name); f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(content)
    db.execute("INSERT INTO letters(id,owner_id,box,from_id,to_id,ts,subject,body,file,read) VALUES (?,?,?,?,?,?,?,?,?,?)",
               (f"{user}{box}{name}", uid, box, 1, uid, "2026-01-01T00:00:00", "s", "b", str(f), read))
    return f
old_msg("sara", 2, "in", "قديمة.pdf", 0); old_msg("sara", 2, "saved", "محفوظة.pdf", 1); old_msg("sara", 2, "out", "صادرة.pdf", 1)
old_msg("omar", 3, "in", "قديمة.pdf", 0); old_msg("omar", 3, "in", "ثانية.pdf", 0)
# تشابه اسم: موجود في الجديد أصلاً بمحتوى مختلف
clash_new = H("sara").joinpath(*NEW, "الوارد", "رسالة.pdf"); clash_old = old_msg("sara", 2, "in", "رسالة.pdf", 0, content=b"%PDF-OLD")
db.commit()
# ملف غريب في «تلفاز» يبقى
other = H("omar") / "تلفاز" / "ملاحظة.txt"; other.write_text("x", encoding="utf-8")
db.execute("DELETE FROM settings WHERE key='letters_dir_146'"); db.commit()
before_unread = {u: db.execute("SELECT COUNT(*) FROM letters WHERE owner_id=? AND box='in' AND read=0", (u,)).fetchone()[0] for u in (2, 3)}
n = letters.migrate_all(P)
res.append(ok(n == 6, f"نُقل 6 ملفات ← {n}"))
res.append(ok(clash_new.read_bytes() == PDF and (clash_new.with_name("رسالة (1).pdf")).read_bytes() == b"%PDF-OLD", "تشابه الاسم: الاثنان باقيان ولا استبدال"))
res.append(ok(all(not H("sara").joinpath(*OLD, letters.BOXES[b]).exists() or not any(H("sara").joinpath(*OLD, letters.BOXES[b]).iterdir()) for b in letters.BOXES)
              and not (H("sara") / "تلفاز").exists(), "«تلفاز» الفارغ بعد النقل يُحذف"))
res.append(ok(other.exists() and (H("omar") / "تلفاز").is_dir() and H("omar").joinpath(*NEW, "الوارد", "ثانية.pdf").is_file(), "«تلفاز» غير الفارغ يبقى، والرسائل نُقلت"))
rows = db.execute("SELECT file FROM letters").fetchall()
res.append(ok(all(Path(r["file"]).is_file() for r in rows) and all("/التلفاز/" in r["file"] for r in rows), "عمود file متسق مع مواضع الملفات"))
after_unread = {u: db.execute("SELECT COUNT(*) FROM letters WHERE owner_id=? AND box='in' AND read=0", (u,)).fetchone()[0] for u in (2, 3)}
res.append(ok(before_unread == after_unread, f"غير المقروء لم يتغير {after_unread}"))
res.append(ok(letters.migrate_all(P) == 0, "العلامة تمنع التكرار"))

# ---- الصناديق تعمل بعد الترحيل
lst = lambda c, b: c.get(f"/api/tv/letters?box={b}").get_json()
res.append(ok(len(lst(sara, "in")["letters"]) == 3 and len(lst(sara, "saved")["letters"]) == 1 and len(lst(sara, "out")["letters"]) == 1 and lst(sara, "in")["unread"] == 3
              and len(lst(omar, "in")["letters"]) == 2, "الصناديق الثلاثة تعرض كل الرسائل"))
r = send(sara, 3, name="جديدة"); res.append(ok(r.status_code == 200 and H("omar").joinpath(*NEW, "الوارد", "جديدة.pdf").is_file(), "الإرسال يعمل"))
r = send(omar, 3, name="حفظ", save=True); res.append(ok(r.status_code == 200 and H("omar").joinpath(*NEW, "المحفوظة", "حفظ.pdf").is_file(), "الحفظ يعمل"))
lid = lst(sara, "in")["letters"][0]["id"]
r = sara.post(f"/api/tv/letters/{lid}/delete?box=in"); res.append(ok(r.status_code == 200 and len(lst(sara, "in")["letters"]) == 2, "الحذف يعمل بعد النقل"))

# ---- تحميل كسول: استيراد قديم بعد العلامة
old_msg("baba", 1, "in", "مستردة.pdf", 0); db.commit()
res.append(ok(len(lst(baba, "in")["letters"]) == 1 and H("baba").joinpath(*NEW, "الوارد", "مستردة.pdf").is_file()
              and not (H("baba") / "تلفاز").exists(), "تحميل كسول من نسخة قديمة مستردة"))
print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(T, ignore_errors=True); sys.exit(0 if all(res) else 1)
