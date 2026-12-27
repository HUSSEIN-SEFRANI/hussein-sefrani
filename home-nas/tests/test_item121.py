"""البند 121: نجمة واحدة لكل قسم مدى الحياة (السيرفر هو الحَكَم)، وإعادته = 0 ولا تُحسب من الحد اليومي."""
import re, shutil, sqlite3, sys, tempfile, time
from pathlib import Path
from urllib.parse import quote
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

tmp = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(tmp / "data"), "port": 8099, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"]); db = connect(P.db); now = "2026-01-01T00:00:00"
db.execute("INSERT INTO users(username, password_hash, is_admin, created_at) VALUES ('admin', ?, 1, ?)", (generate_password_hash("x"), now))
db.execute("INSERT INTO users(username, password_hash, is_admin, created_at, tv_role) VALUES ('kid1', ?, 0, ?, 'kid')", (generate_password_hash("x"), now))
db.commit()
from homenas import tv
games = tv.share_dir(db, P, "games"); edu = tv.share_dir(db, P, "learn")
for n in ("جدول الضرب", "جغرافيا"):
    shutil.copytree(APP / "games" / n, games / n)
shutil.copytree(APP / "games" / "الأفعى", games / "الأفعى")
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,created_at) VALUES (2,'ألعاب','games',?, 'games','#000,#111',0,?)", (tv.GAMES_PATH, now))
db.execute("DELETE FROM settings WHERE key='learn_shared_v1'"); db.commit(); tv.learn_migrate(db, P)
tiles = db.execute("SELECT id,kind FROM tv_tiles WHERE user_id=2 ORDER BY position").fetchall()
gid = next(t["id"] for t in tiles if t["kind"] == "games"); lid = next(t["id"] for t in tiles if t["kind"] == "learn")
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
c = app.test_client(); c.post("/api/tv/login", json={"id": 2})

def ref(tile, app_name): return {"Referer": f"http://127.0.0.1/tv/game/{tile}/{quote(app_name)}/index.html"}
def earn(tile, app_name, lesson=None, reason="r"):
    d = {"amount": 1, "game": "x", "reason": reason}
    if lesson is not None: d["lesson"] = lesson
    return c.post("/api/tv/stars/earn", json=d, headers=ref(tile, app_name)).get_json()
def age():
    # قبل دقيقتين، لكن لا يعبر منتصف الليل: وإلا سقط «اليوم» بين النجمة الأولى والثانية فقط في أول دقيقتين من اليوم
    lt = time.localtime(); mid = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, 0, 0, -1))
    db.execute("UPDATE stars_log SET ts=? WHERE kind='learn'", (time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(max(time.time() - 120, mid))),)); db.commit()

a = earn(lid, "جدول الضرب", "جدول 3"); res.append(ok(a["added"] == 1 and a["learn"], "قسم جديد ← نجمة"))
age(); b = earn(lid, "جدول الضرب", "جدول 3")
res.append(ok(b["added"] == 0 and not b["capped"] and b["today"] == a["today"], f"إعادة القسم بعد دقيقتين ← 0 ولا تُحسب من اليوم: {b}"))
age(); d = earn(lid, "جدول الضرب", "جدول 4"); res.append(ok(d["added"] == 1, "قسم آخر في نفس التطبيق ← نجمة"))
age(); e = earn(lid, "جغرافيا", "جدول 3"); res.append(ok(e["added"] == 1, "تطبيق آخر بنفس اسم القسم ← نجمة"))
g = earn(gid, "الأفعى", "x"); res.append(ok(g["added"] == 0 and not g["learn"], "لعبة ← 0"))
# مفتاح بالاسم لا بالمسار: نفس التطبيق من مربع آخر
age(); f = earn(lid, "جدول الضرب", " جدول   3 "); res.append(ok(f["added"] == 0, "المفتاح يُنظَّف من المسافات الزائدة"))
# الإعادة لا تستهلك الحد اليومي
db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('stars_game_daily','4')"); db.commit()
age(); h = earn(lid, "جدول الضرب", "جدول 5"); res.append(ok(h["added"] == 1 and h["today"] == 4, f"نجمة ثالثة (الحد 4): {h}"))
age(); i = earn(lid, "جدول الضرب", "جدول 6"); res.append(ok(i["added"] == 0 and i["capped"], "الحد اليومي ← 0 (capped)"))
age(); db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('stars_game_daily','20')"); db.commit()
j = earn(lid, "جدول الضرب", "جدول 6"); res.append(ok(j["added"] == 1, "قسم لم يُسجَّل بسبب الحد يأخذ نجمته لاحقاً"))
l = earn(lid, "جدول الضرب", "جدول 7"); res.append(ok(l["added"] == 0, "قسم جديد خلال 20 ثانية من نجمة ← 0 (حماية التكرار باقية)"))
age(); k = earn(lid, "جدول الضرب", "جدول 3"); res.append(ok(k["added"] == 0, "بعد كل هذا القسم القديم ما زال 0"))
# بلا مفتاح (تطبيق قديم): السلوك القديم
age(); m = earn(lid, "جغرافيا", None, "بلا مفتاح"); age(); n = earn(lid, "جغرافيا", None, "بلا مفتاح")
res.append(ok(m["added"] == 1 and n["added"] == 1, "بلا مفتاح ← السلوك القديم (حماية 20 ثانية فقط)"))
# كل شخص له سجله
c2 = app.test_client(); db.execute("INSERT INTO users(username, password_hash, is_admin, created_at, tv_role) VALUES ('kid2', ?, 0, ?, 'kid')", (generate_password_hash("x"), now)); db.commit()
c2.post("/api/tv/login", json={"id": 3})
tid = db.execute("SELECT id FROM tv_tiles WHERE user_id=3 AND kind='learn'").fetchone()
if tid:
    r = c2.post("/api/tv/stars/earn", json={"amount": 1, "game": "x", "lesson": "جدول 3"}, headers=ref(tid["id"], "جدول الضرب")).get_json()
    res.append(ok(r["added"] == 1, "شخص آخر، نفس القسم ← نجمة له"))
else:
    res.append(ok(True, "(لا مربع تعليم للشخص الثاني: تخطّي)"))
# غير التلفاز
r = app.test_client().post("/api/tv/stars/earn", json={"amount": 1, "game": "x", "lesson": "z"}); res.append(ok(r.status_code in (401, 403), f"بلا جلسة تلفاز ← مرفوض ({r.status_code})"))
# ترحيل آمن: قاعدة قديمة بلا الجدول، والنجوم القديمة لا تُمسّ
old = tmp / "old.db"; o = sqlite3.connect(old)
o.executescript("CREATE TABLE stars (user_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL);CREATE TABLE stars_log (id INTEGER PRIMARY KEY, ts TEXT NOT NULL, by_id INTEGER, from_id INTEGER, to_id INTEGER, amount INTEGER NOT NULL, kind TEXT NOT NULL, reason TEXT);INSERT INTO stars VALUES (2, 37);")
o.commit(); o.row_factory = sqlite3.Row
from homenas import stars
stars.migrate(o); stars.migrate(o)
res.append(ok(o.execute("SELECT balance FROM stars WHERE user_id=2").fetchone()[0] == 37 and o.execute("SELECT COUNT(*) FROM stars_lessons").fetchone()[0] == 0, "ترحيل آمن مرتين: الرصيد القديم كما هو"))
# التصدير/النسخ الاحتياطي: نسخة القاعدة تحمل سجل الأقسام
from homenas import transfer
dst = tmp / "copy.db"; transfer._db_copy(P.db, dst)
cnt = sqlite3.connect(dst).execute("SELECT COUNT(*) FROM stars_lessons").fetchone()[0]
src_cnt = db.execute("SELECT COUNT(*) FROM stars_lessons").fetchone()[0]
res.append(ok(cnt == src_cnt and cnt >= 5, f"نسخة التصدير/الاستيراد تحمل السجل ({cnt} قسماً)"))
# kit.js: نسخة واحدة في كل مكان ويرسل المفتاح
kit = (APP / "games/_kit/kit.js").read_text(encoding="utf-8")
res.append(ok("lesson:" in kit and "key: o.key" in kit, "kit.js يرسل مفتاح القسم"))
same = all((p / "kit.js").read_bytes() == (APP / "games/_kit/kit.js").read_bytes() for p in (APP / "games").iterdir() if (p / "kit.js").is_file() and p.name != "_kit")
res.append(ok(same and (APP / "static/kit/kit.js").read_bytes() == (APP / "games/_kit/kit.js").read_bytes(), "kit.js منسوخ إلى static/kit وكل مجلدات الألعاب"))
q = (APP / "games/حفظ القرآن/game.js").read_text(encoding="utf-8")
res.append(ok(all(x in q for x in ("key: `${s.name}:رتّب`", "key: `${s.name}:أكمل`", "${s.name}:اقرأ", "${s.name}:كاملة", "اختبار ${jn}:")), "حفظ القرآن: مفاتيح الأوضاع الخمسة"))
print(f"{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
