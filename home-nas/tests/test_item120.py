"""البند 120: «المحتوى الإسلامي» (تشغيل/إيقاف): يُخفي ولا يحذف، ويعود عند التشغيل."""
import json, os, re, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app
from homenas import tv as tvm, welcome
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"])
db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,created_at) VALUES ('baba',?,1,'adult','x')", (generate_password_hash("p"),))
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,enabled) VALUES (1,'القرآن الكريم','media','/x','quran','#000',7,1)")
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,enabled) VALUES (1,'صوري','photos',NULL,'photos','#000',5,1)")
db.commit()
c = app.test_client()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
    s["tv_uid"] = 1
def post(d): return c.post("/api/admin/tv/settings", json=d)
def eff():
    with app.test_request_context():
        return tvm.tv_settings()

# الافتراضي تشغيل (لا يتغير شيء على الأجهزة الحالية)
post({"prayer": True, "adhan": {"on": True, "prayers": ["fajr", "dhuhr"], "volume": 70, "remind": 0, "pause": True},
      "home_cards": ["prayer", "text", "word"], "saver_kind": "prayer", "daily_kinds": ["hadith", "ayah", "wisdom"],
      "wallpaper": "islamic", "city": "mecca"})
s = eff()
res.append(ok(s["islamic"] and s["prayer"] and s["adhan"]["on"] and "prayer" in s["home_cards"] and s["saver_kind"] == "prayer", "الافتراضي: كل شيء ظاهر"))
home = c.get("/api/tv/home").get_json()
res.append(ok(any(t["icon"] == "quran" for t in home["tiles"]), "مربع القرآن ظاهر عند التشغيل"))

# إيقاف
res.append(ok(post({"islamic": False}).status_code == 200, "المدير يوقفه"))
s = eff()
res.append(ok(not s["islamic"] and s["prayer"] is False and s["adhan"]["on"] is False, "الصلاة والأذان مطفآن في الإعدادات الفعلية"))
res.append(ok("prayer" not in s["home_cards"] and s["saver_kind"] == "clock" and s["wallpaper"] == "animated", "بطاقة الصلاة وشاشة التوقف والخلفية الإسلامية تتبدل"))
res.append(ok(set(s["daily_kinds"]) == {"wisdom"}, "نص اليوم بلا حديث ولا آية وتبقى الحكمة"))
home = c.get("/api/tv/home").get_json()
res.append(ok(home["prayer"] is None and not any(t["icon"] == "quran" for t in home["tiles"]) and any(t["icon"] == "photos" for t in home["tiles"]), "الرئيسية بلا مواقيت ولا مربع القرآن وبقية المربعات"))
res.append(ok(c.get("/api/tv/clock").get_json()["prayer"] is None and c.get("/api/tv/clock").get_json()["adhan"]["on"] is False, "الساعة بلا مواقيت ولا أذان"))
with app.test_request_context():
    res.append(ok(not any(x and x["kind"] in ("hadith", "ayah") for x in [welcome.text_item(k, i) for k in ("wisdom",) for i in welcome.WISDOM[:1]]) and all(x["kind"] == "wisdom" for x in welcome.saver_texts(10)), "نصوص شاشة التوقف بلا آيات وأحاديث"))
    from homenas.kids import ramadan_on
    from homenas.core import set_setting
    set_setting("ramadan_mode", "on")
    res.append(ok(ramadan_on() is False, "رمضان مخفي"))
    set_setting("ramadan_mode", None)

# القيم المحفوظة لا تُمس (لوحة التحكم ترى الخام)
raw = c.get("/api/admin/tv").get_json()["settings"]
res.append(ok(raw["islamic"] is False and raw["prayer"] is True and raw["adhan"]["on"] and raw["city"] == "mecca" and "prayer" in raw["home_cards"] and raw["saver_kind"] == "prayer"
              and {"hadith", "ayah"} <= set(raw["daily_kinds"]), "لوحة التحكم ترى القيم المحفوظة كاملة"))
# حفظ بطاقات من التلفاز أثناء الإيقاف لا يفقد بطاقة الصلاة
post({"home_cards": ["text", "word"]})
res.append(ok("prayer" in c.get("/api/admin/tv").get_json()["settings"]["home_cards"], "حفظ بطاقات الرئيسية أثناء الإيقاف يُبقي بطاقة الصلاة محفوظة"))

# التطبيقات والقوائم
games = tvm.share_dir(db, P, "games")
for n in ("حفظ القرآن", "أحكام التجويد", "الوضوء والصلاة", "قصص الأنبياء", "الأفعى"):
    (games / n).mkdir(exist_ok=True); (games / n / "index.html").write_text("x")
db.execute("INSERT INTO tv_tiles(user_id,title,kind,path,icon,color,position,enabled) VALUES (1,'ألعاب','games','/الألعاب','games','#000',4,1)")
db.commit()
tid = db.execute("SELECT id FROM tv_tiles WHERE kind='games'").fetchone()[0]
names = lambda: {i["name"] for i in c.get(f"/api/tv/tile/{tid}/list").get_json()["items"]}
res.append(ok(names() == {"الأفعى"}, "الألعاب والدروس الإسلامية الأربعة مخفية من قائمة التلفاز"))
res.append(ok(all((games / n / "index.html").exists() for n in ("حفظ القرآن", "أحكام التجويد", "الوضوء والصلاة", "قصص الأنبياء")), "ملفاتها باقية على القرص"))

# المجلد المشترك «القرآن الصوتي»
q = T / "q"; q.mkdir()
db.execute("INSERT INTO folders(name,path,description,created_at,smb) VALUES ('القرآن الصوتي',?,'','x','admin')", (str(q),))
db.commit()
folders = lambda: [f["name"] for f in c.get("/api/admin/folders").get_json()]
res.append(ok("القرآن الصوتي" not in folders(), "المجلد مخفي من قائمة المجلدات"))
from homenas.network import Network
cfgs = Network.build_config(type("N", (), {"paths": P, "settings": Network.settings})(), db)
res.append(ok(cfgs is not None and "القرآن الصوتي" not in [x["name"] for x in cfgs["smb"]["shares"]], "ولا يظهر على قرص الشبكة (SMB)"))

# إعادة التشغيل
post({"islamic": True})
s = eff()
res.append(ok(s["islamic"] and s["prayer"] and s["adhan"]["on"] and "prayer" in s["home_cards"] and s["saver_kind"] == "prayer" and s["wallpaper"] == "islamic", "عند التشغيل يعود كل شيء كما كان"))
res.append(ok(names() >= {"حفظ القرآن", "قصص الأنبياء"} and "القرآن الصوتي" in folders() and any(t["icon"] == "quran" for t in c.get("/api/tv/home").get_json()["tiles"]), "القوائم والمجلد والمربع تعود"))
cfgs = Network.build_config(type("N", (), {"paths": P, "settings": Network.settings})(), db)
res.append(ok("القرآن الصوتي" in [x["name"] for x in cfgs["smb"]["shares"]], "والمجلد يعود إلى SMB"))

# الإعداد الأول
app2 = create_app({**cfg, "data_dir": str(T / "d2")}, start_indexer=False)
c2 = app2.test_client()
page = c2.get("/setup").get_data(as_text=True)
res.append(ok('name="islamic"' in page and re.search(r'value="1"\s+selected', page), "شاشة الإعداد الأول تسأل والافتراضي تشغيل"))
c2.post("/setup", data={"username": "admin", "password": "123456", "password2": "123456", "server_name": "X", "islamic": "0"})
with app2.test_request_context():
    from homenas.core import islamic_on
    res.append(ok(islamic_on() is False, "اختيار الإيقاف في الإعداد الأول يُحفظ"))
app3 = create_app({**cfg, "data_dir": str(T / "d3")}, start_indexer=False)
c3 = app3.test_client()
c3.post("/setup", data={"username": "admin", "password": "123456", "password2": "123456", "server_name": "X"})
with app3.test_request_context():
    res.append(ok(islamic_on() is True, "بلا اختيار يبقى تشغيلاً"))

# الواجهات والترجمة
tv = (APP / "static/js/tv.js").read_text(encoding="utf-8")
adm = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
res.append(ok("hijriOn()" in tv and "islamicOn()" in tv and "islamic" in adm, "الواجهات تتبع الإعداد"))
tr = (APP / "static/js/i18n-more.js").read_text(encoding="utf-8")
res.append(ok(all(k in tr for k in ('"المحتوى الإسلامي"', '"لا، بلا محتوى إسلامي"', '"عاد المحتوى الإسلامي"')), "الترجمة (إنجليزي وفرنسي)"))
print(f"{sum(res)}/{len(res)} نجح")
sys.exit(0 if all(res) else 1)
