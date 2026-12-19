"""البند 138: في «الألعاب والتعليم» الغلاف أولاً؛ الرمز لما اختاره المدير أو عند غياب الغلاف؛ ولا تكرار."""
import shutil, sys, tempfile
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
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('admin',?,1,?,'adult')", (pw, now)); db.commit()
from homenas import tv
games = tv.share_dir(db, P, "games")
shutil.copytree(APP / "games" / "الأفعى", games / "الأفعى")
shutil.copytree(APP / "games" / "الطائرات", games / "الطائرات")
shutil.copytree(APP / "games" / "الأفعى", games / "بلا غلاف"); (games / "بلا غلاف" / "cover.jpg").unlink()
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (1,'ألعاب','games',?, 'games','#000,#111',0,?)", (tv.GAMES_PATH, now)); db.commit()
gid = db.execute("SELECT id FROM tv_tiles WHERE kind='games'").fetchone()[0]
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
adm = app.test_client()
with adm.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
adm.post("/api/tv/login", json={"id": 1})
items = lambda: {x["name"]: x for x in adm.get(f"/api/tv/tile/{gid}/list").get_json()["items"]}
it = items()
res.append(ok(it["الأفعى"]["cover"] and it["الأفعى"]["icon"] and it["الأفعى"]["icon_custom"] is False, "غلاف + رمز افتراضي ← icon_custom=false والغلاف موجود"))
res.append(ok(not it["بلا غلاف"]["cover"] and it["بلا غلاف"]["icon_custom"] is False, "بلا غلاف ← الرمز الافتراضي يبقى للعرض"))
adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "icon": "🐲"})
it = items()
res.append(ok(it["الأفعى"]["icon"] == "🐲" and it["الأفعى"]["icon_custom"] is True and it["الأفعى"]["cover"], "اختار المدير رمزاً ← icon_custom=true"))
a = adm.get("/api/admin/tv/apps").get_json()
res.append(ok(next(x for x in a["games"] if x["name"] == "الأفعى")["icon_custom"] is True and next(x for x in a["games"] if x["name"] == "الطائرات")["icon_custom"] is False, "قائمة اللوحة تحمل icon_custom"))
adm.post("/api/admin/tv/apps/config", json={"name": "الأفعى", "icon": ""})
res.append(ok(items()["الأفعى"]["icon_custom"] is False, "حذف الاختيار ← يعود للغلاف"))

js = (APP / "static/js/tv.js").read_text(encoding="utf-8")
i = js.index("const thumb = (x, big)"); th = js[i:i + 900]
res.append(ok("x.icon_custom || !x.cover" in th, "thumb: الرمز فقط إن اختاره المدير أو بلا غلاف"))
res.append(ok("x.declared" in js and "all.splice" in js, "منع تكرار الاسم الواحد في «الألعاب والتعليم»"))
print(f"{sum(res)}/{len(res)} نجح")
