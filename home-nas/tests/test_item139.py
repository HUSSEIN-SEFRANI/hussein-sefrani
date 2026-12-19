"""البند 139: غلاف لتطبيق «الإنجليزية» (كان الوحيد بلا غلاف من 59) فيظهر بصورته في «الألعاب والتعليم» على التلفاز."""
import shutil, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from PIL import Image
from werkzeug.security import generate_password_hash
from homenas import create_app
from homenas.core import connect, Paths

ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
G = APP / "games"
apps = sorted(d for d in G.iterdir() if d.is_dir() and not d.name.startswith("_") and (d / "index.html").is_file())
miss = [d.name for d in apps if not any((d / c).is_file() for c in ("cover.jpg", "cover.png", "cover.jpeg"))]
res.append(ok(not miss, f"كل تطبيق في games/ له غلاف ({len(apps) - len(miss)}/{len(apps)})" + (f" ← ينقص: {miss}" if miss else "")))

cv = G / "الإنجليزية" / "cover.jpg"
im = Image.open(cv) if cv.is_file() else None
res.append(ok(im is not None and im.format == "JPEG" and im.size == (640, 360), "غلاف الإنجليزية JPEG بقياس 640×360 كباقي الأغلفة"))
res.append(ok(cv.is_file() and cv.stat().st_size < 120 * 1024, "حجمه صغير (أقل من 120 كيلوبايت)"))

tmp = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(tmp / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('admin',?,1,?,'adult')", (generate_password_hash("x"), now)); db.commit()
from homenas import tv
edu = tv.share_dir(db, P, "learn")
shutil.copytree(G / "الإنجليزية", edu / "الإنجليزية")
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (1,'تعليم','learn',?, 'learn','#000,#111',0,?)", (tv.EDU_PATH, now)); db.commit()
tid = db.execute("SELECT id FROM tv_tiles WHERE kind='learn'").fetchone()[0]
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
c.post("/api/tv/login", json={"id": 1})
items = {x["name"]: x for x in c.get(f"/api/tv/tile/{tid}/list").get_json()["items"]}
en = items.get("الإنجليزية", {})
res.append(ok(en.get("cover") == "cover.jpg" and en.get("icon_custom") is False, "قائمة المجلد تعيد الغلاف للإنجليزية، والرمز لا يحلّ محله"))

chg = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
res.append(ok("غلاف «الإنجليزية»" in chg, "سطر في سجل التعديلات"))
print(f"{sum(res)}/{len(res)} نجح")
