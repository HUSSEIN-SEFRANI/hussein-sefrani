"""البند 123: حذف صورة من التلفاز للمدير فقط؛ تنتقل إلى سلة المحذوفات ويُزال صفها (والمفضلة والألبومات تتبعه)."""
import re, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

tmp = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(tmp / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
pw = generate_password_hash("x")
db.execute("INSERT INTO users(username, password_hash, is_admin, created_at, tv_role) VALUES ('admin', ?, 1, ?, 'adult')", (pw, now))
db.execute("INSERT INTO users(username, password_hash, is_admin, created_at, tv_role) VALUES ('mama', ?, 0, ?, 'adult')", (pw, now))
db.commit()
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []

def mk(user, uid, name):
    d = P.homes / user / "Photos"; d.mkdir(parents=True, exist_ok=True)
    (d / name).write_bytes(b"x")
    cur = db.execute("INSERT INTO media(library, rel_path, name, taken_at) VALUES (?,?,?,?)", (f"u:{uid}", name, name, now))
    db.commit(); return cur.lastrowid
a1, a2 = mk("admin", 1, "a1.jpg"), mk("admin", 1, "a2.jpg")
m1 = mk("mama", 2, "m1.jpg")
db.execute("INSERT INTO favorites(user_id, media_id) VALUES (1, ?)", (a1,))
db.execute("INSERT INTO albums(id, owner_id, name, created_at) VALUES (1, 1, 'x', ?)", (now,))
db.execute("INSERT INTO album_items(album_id, media_id, added_at) VALUES (1, ?, ?)", (a1, now)); db.commit()
def cnt(mid): return db.execute("SELECT COUNT(*) FROM media WHERE id=?", (mid,)).fetchone()[0]

# غير المدير: 403 ولا يُحذف شيء
c = app.test_client(); c.post("/api/tv/login", json={"id": 2})
r = c.post(f"/api/tv/photo/{m1}/delete", json={})
res.append(ok(r.status_code == 403 and cnt(m1) == 1 and (P.homes / "mama/Photos/m1.jpg").exists(), f"غير المدير ← 403 ولا حذف ({r.status_code})"))
r = c.post(f"/api/tv/photo/{a1}/delete", json={})
res.append(ok(r.status_code == 403 and cnt(a1) == 1, "غير المدير على صورة غيره ← 403"))

# المدير
c = app.test_client(); 
r = c.post(f"/api/tv/photo/{a1}/delete", json={})
res.append(ok(r.status_code == 401, f"بلا اختيار مستخدم ← 401 ({r.status_code})"))
c.post("/api/tv/login", json={"id": 1})
r = c.post(f"/api/tv/photo/{m1}/delete", json={})
res.append(ok(r.status_code == 404 and cnt(m1) == 1 and (P.homes / "mama/Photos/m1.jpg").exists(), f"صورة مستخدم آخر لا تُحذف ({r.status_code})"))
r = c.post(f"/api/tv/photo/{a1}/delete", json={})
trash = list((P.homes / "admin/#recycle/Photos").rglob("a1*.jpg"))
res.append(ok(r.status_code == 200 and not (P.homes / "admin/Photos/a1.jpg").exists() and len(trash) == 1, "المدير يحذف ← الملف في سلة المحذوفات (لا حذف نهائي)"))
res.append(ok(cnt(a1) == 0 and db.execute("SELECT COUNT(*) FROM favorites WHERE media_id=?", (a1,)).fetchone()[0] == 0
              and db.execute("SELECT COUNT(*) FROM album_items WHERE media_id=?", (a1,)).fetchone()[0] == 0, "زال صفها والمفضلة والألبوم"))
res.append(ok(cnt(a2) == 1 and (P.homes / "admin/Photos/a2.jpg").exists(), "غيرها باقية"))
res.append(ok(c.post(f"/api/tv/photo/{a1}/delete", json={}).status_code == 404, "حذف ثانٍ ← 404"))
log = db.execute("SELECT COUNT(*) FROM logs WHERE action='حذف صورة من التلفاز' AND username='admin'").fetchone()[0]
res.append(ok(log == 1, "سُجّل في سجل النشاط"))

# الواجهة
js = (APP / "static/js/tv.js").read_text(encoding="utf-8")
res.append(ok("const delPhoto = !canDel ? null" in js and "me.user.admin" in js, "onDelete للمدير فقط في الواجهة"))
res.append(ok('${onDelete ? `<button class="js-del"' in js, "زر «حذف» لا يُرسم بلا onDelete"))
res.append(ok(js.count("viewerScreen(") == 5 and "open(+b.dataset.i)" in js and "viewerScreen(toView(), +b.dataset.i)" not in js,
              "كل عارض آخر بلا حذف، و«صوري» بـ delPhoto"))
res.append(ok(re.search(r'tvConfirm\("حذف هذه الصورة؟", "ستنتقل إلى سلة المحذوفات", "حذف", true\)', js), "نافذة التأكيد خطرة (الافتراضي «إلغاء»)"))
res.append(ok("if (deleting) return false;" in js and '"Delete"' in js and '"ContextMenu"' in js, "مفاتيح النافذة لها، وحذف بالمثلث وDelete"))
more = (APP / "static/js/i18n-tv-more.js").read_text(encoding="utf-8")
for k in ("حذف هذه الصورة؟", "ستنتقل إلى سلة المحذوفات", "تم النقل إلى سلة المحذوفات", "الحذف للمدير فقط", "حذف صورة من التلفاز"):
    m = re.search(r'^"%s": \["([^"]+)", "([^"]+)"\]' % re.escape(k), more, re.M)
    res.append(ok(m and m.group(1) and m.group(2), f"ترجمة EN/FR: {k}"))
print(f"{sum(res)}/{len(res)} نجح")
