"""البند 131: حذف صورة من مجلد مربع في التلفاز (مشترك أو شخصي) للمدير فقط؛ نقل إلى #recycle دائماً."""
import sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
pw = generate_password_hash("x")
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('admin',?,1,?, 'adult')", (pw, now))
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('kid',?,0,?, 'kid')", (pw, now))
sh = T / "memories"; (sh / "trip").mkdir(parents=True)
db.execute("INSERT INTO folders(name,path,created_at) VALUES ('ذكريات',?,?)", (str(sh), now))
db.execute("INSERT INTO folder_perms(folder_id,user_id,perm) VALUES (1,2,'ro')")
mine = P.homes / "admin" / "TV" / "pics"; mine.mkdir(parents=True)
kmine = P.homes / "kid" / "TV" / "pics"; kmine.mkdir(parents=True)
for d in (sh, sh / "trip", mine, kmine):
    (d / "a.jpg").write_bytes(b"x"); (d / "b.jpg").write_bytes(b"y")
(sh / "note.txt").write_text("t"); (sh / "v.mp4").write_bytes(b"v")
tl = "INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,enabled) VALUES (?,?,?,?,'folder','#000',1,1)"
db.execute(tl, (1, "ذكريات", "media", "/ذكريات")); db.execute(tl, (1, "شخصي", "media", "/home/TV/pics"))
db.execute(tl, (2, "ذكريات", "media", "/ذكريات")); db.execute(tl, (2, "شخصي", "media", "/home/TV/pics"))
db.commit()
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
def cl(uid):
    c = app.test_client(); c.post("/api/tv/login", json={"id": uid}); return c
adm, kid = cl(1), cl(2)
dl = lambda c, tid, p: c.post(f"/api/tv/tile/{tid}/delete", json={"path": p})

# المدير على المجلد المشترك وعلى مجلد مجلد فرعي
r = dl(adm, 1, "a.jpg")
res.append(ok(r.status_code == 200 and not (sh / "a.jpg").exists() and len(list((sh / "#recycle").rglob("a*.jpg"))) == 1, "مدير: مشترك ← #recycle في جذر المجلد"))
r = dl(adm, 1, "trip/a.jpg")
res.append(ok(r.status_code == 200 and not (sh / "trip/a.jpg").exists() and (sh / "#recycle/trip").is_dir(), "مدير: مجلد فرعي"))
r = dl(adm, 2, "a.jpg")
res.append(ok(r.status_code == 200 and not (mine / "a.jpg").exists() and list((P.homes / "admin/#recycle").rglob("a.jpg")), "مدير: مجلد شخصي ← #recycle المستخدم"))
l = adm.get("/api/tv/tile/1/list").get_json()
res.append(ok(l["can_delete"] is True and all(i["name"] != "a.jpg" for i in l["items"]), "القائمة بلا المحذوفة وcan_delete للمدير"))

# غير المدير
r = dl(kid, 3, "b.jpg")
res.append(ok(r.status_code == 403 and (sh / "b.jpg").exists(), "طفل ← 403 والصورة باقية"))
r = dl(kid, 4, "a.jpg")
res.append(ok(r.status_code == 403 and (kmine / "a.jpg").exists(), "طفل على مجلده ← 403"))
res.append(ok(kid.get("/api/tv/tile/3/list").get_json()["can_delete"] is False, "can_delete=false للطفل"))
res.append(ok(app.test_client().post("/api/tv/tile/1/delete", json={"path": "b.jpg"}).status_code == 401, "بلا مستخدم ← 401"))
res.append(ok(dl(adm, 3, "b.jpg").status_code == 404, "مربع مستخدم آخر ← 404"))

# مسارات خبيثة وغير صالحة
bad = ["../x.jpg", "../../etc/passwd", "trip/../../x.jpg", "#recycle/trip/a.jpg", "/etc/passwd", "", "note.txt", "v.mp4", "nope.jpg", "trip"]
codes = {p: dl(adm, 1, p).status_code for p in bad}
res.append(ok(all(c in (400, 403, 404) for c in codes.values()), f"مرفوضة: {codes}"))
res.append(ok((sh / "b.jpg").exists() and (sh / "note.txt").exists() and (sh / "v.mp4").exists() and (sh / "trip").is_dir(), "لا تغيير بعد المرفوضة"))

# قرص خارجي: لا حذف نهائي
import homenas.tv as tv
from homenas.vfs import Root
orig = tv.tile_write_root
tv.tile_write_root = lambda u, t: Root("sd", "sd", sh, "rw", "removable")
r = dl(adm, 1, "b.jpg"); tv.tile_write_root = orig
res.append(ok(r.status_code == 400 and (sh / "b.jpg").exists(), "قرص خارجي ← رفض بلا حذف نهائي"))
# فقط-قراءة
tv.tile_write_root = lambda u, t: None
r = dl(adm, 1, "b.jpg"); tv.tile_write_root = orig
res.append(ok(r.status_code == 403 and (sh / "b.jpg").exists(), "بلا صلاحية كتابة ← 403"))
log = db.execute("SELECT COUNT(*) FROM logs WHERE action='حذف صورة من التلفاز'").fetchone()[0]
res.append(ok(log == 3, f"سُجّل ({log})"))

# مدير الملفات لم يتغير
fc = app.test_client()
with fc.session_transaction() as ss:
    ss["uid"] = 1; ss["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
(P.homes / "admin" / "f.txt").write_text("1")
r = fc.post("/api/files/delete", json={"paths": ["/home/f.txt"]})
res.append(ok(r.status_code == 200 and (P.homes / "admin/#recycle/f.txt").exists() and not (P.homes / "admin/f.txt").exists(), "api_delete ما زال ينقل إلى #recycle"))
fs = (APP / "homenas/files.py").read_text(encoding="utf-8")
res.append(ok("trash_path(root, target)" in fs and fs.count("shutil.move(") >= 1 and "def trash_path" in fs, "api_delete يستعمل trash_path المشتركة"))

# الواجهة
js = (APP / "static/js/tv.js").read_text(encoding="utf-8")
res.append(ok("d.can_delete && me && me.user && me.user.admin" in js and "/delete`, { json: { path: it.path } }" in js, "الزر مشروط بالمدير وقابلية الكتابة"))
res.append(ok('x.type === "image" ? delImg : null' in js, "للصور فقط (لا فيديو ولا صوت)"))
res.append(ok("el.querySelectorAll(\".it\")[k]?.remove()" in js, "الشبكة تُحدَّث بعد الحذف"))
n = sum(res); print(f"{n}/{len(res)} نجح"); sys.exit(0 if n == len(res) else 1)
