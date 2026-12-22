"""البند 143 (ب): مدينة «موسكرون» ضمن المدن الأساسية بجدول سنة جاهز، محفوظ بالتوقيت الشتوي ويُضاف الصيفي وقت التشغيل."""
import json, os, re, sys, tempfile
from datetime import date, datetime, timezone
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, prayer
from homenas import tv as tvm
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

# ---- الملف والمدينة
data = json.loads((APP / "homenas" / "data" / "prayer-mouscron.json").read_text(encoding="utf-8"))
cal = data["calendar"]
res.append(ok(set(data) == {"calendar"} and len(cal) == 12, "الملف فيه الجدول فقط (12 شهراً)، بلا اسم مسجد ولا رابط ولا إقامة"))
days = sum(len(m) for m in cal)
res.append(ok(days == 366, f"366 يوماً ({days})"))
hm = re.compile(r"^\d{2}:\d{2}$")
res.append(ok(all(len(r) == 6 and all(hm.match(x) for x in r) for m in cal for r in m.values()), "كل يوم 6 أوقات بصيغة HH:MM"))
res.append(ok("mouscron" in prayer.CITIES and prayer.CITIES["mouscron"][0] == "موسكرون" and "mouscron" in prayer.CITY_TABLES,
              "«موسكرون» في المدن الأساسية ولها جدول"))
la, lo = prayer.CITIES["mouscron"][1:]
res.append(ok(abs(la - 50.74) < 0.05 and abs(lo - 3.22) < 0.05, "إحداثياتها صحيحة (للطقس)"))
blob = (APP / "homenas" / "data" / "prayer-mouscron.json").read_text(encoding="utf-8")
res.append(ok(not re.search(r"[A-Za-z\u0600-\u06FF]", blob.replace('"calendar"', "")), "الملف أرقام وأوقات فقط (لا حروف)"))

# ---- التوقيت: الشتوي كما هو، والصيفي يُضاف حسب بروكسل (وليس حسب تاريخ ثابت)
w = prayer.city_times("mouscron", date(2027, 1, 15))
res.append(ok(w and w["dhuhr"] == cal[0]["15"][2], "الشتاء بلا إضافة"))
sm = prayer.city_times("mouscron", date(2027, 7, 15))
base = cal[6]["15"]
res.append(ok(sm and sm["dhuhr"] == prayer.shift(base[2], 60) and sm["fajr"] == prayer.shift(base[0], 60), "الصيف: ساعة إضافية"))
# 2027: الانتقال الصيفي 28/3 و31/10 (في 2026: 29/3 و25/10) — الجدول لا يخطئ ساعة في الأيام الفاصلة
a, b = prayer.city_times("mouscron", date(2027, 3, 27)), prayer.city_times("mouscron", date(2027, 3, 28))
res.append(ok(a and b and int(b["dhuhr"][:2]) * 60 + int(b["dhuhr"][3:]) - (int(a["dhuhr"][:2]) * 60 + int(a["dhuhr"][3:])) in range(55, 66),
              "2027: قفزة الساعة يوم 28 مارس (لا 29)"))
c1, c2 = prayer.city_times("mouscron", date(2027, 10, 30)), prayer.city_times("mouscron", date(2027, 10, 31))
res.append(ok(c1 and c2 and int(c1["dhuhr"][:2]) * 60 + int(c1["dhuhr"][3:]) - (int(c2["dhuhr"][:2]) * 60 + int(c2["dhuhr"][3:])) in range(55, 66),
              "2027: رجوع الساعة يوم 31 أكتوبر (لا 25)"))
# سلاسة السنة كلها (بلا قفزة غير الساعة المضافة يومي الانتقال)
prev, jumps = None, 0
from datetime import timedelta
d = date(2027, 1, 1)
while d.year == 2027:
    t = prayer.city_times("mouscron", d)
    v = int(t["dhuhr"][:2]) * 60 + int(t["dhuhr"][3:])
    if prev is not None and abs(v - prev) > 10 and d not in (date(2027, 3, 28), date(2027, 10, 31)):
        jumps += 1
    prev = v
    d += timedelta(days=1)
res.append(ok(jumps == 0, "ظهر السنة كلها سلس عدا يومي الانتقال"))
res.append(ok(prayer.city_times("brussels", date(2027, 1, 15)) is None and prayer.city_times("nowhere", date(2027, 1, 15)) is None,
              "مدينة بلا جدول: لا نتيجة (تبقى بالحساب)"))
# ملف تالف أو ناقص: لا انهيار، ويرجع للحساب
prayer._TABLES["mouscron"] = None
res.append(ok(prayer.city_times("mouscron", date(2027, 1, 15)) is None, "جدول غير صالح يُهمَل بلا خطأ"))
prayer._TABLES.pop("mouscron")

# ---- في السيرفر: prayer_now
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
P = Paths(cfg["data_dir"])
db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,created_at) VALUES ('baba',?,1,'adult','x')", (generate_password_hash("p"),))
db.commit()
c = app.test_client()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]; s["tv_uid"] = 1
def post(d): return c.post("/api/admin/tv/settings", json=d)
def now_prayer():
    with app.test_request_context():
        return tvm.prayer_now(tvm.tv_settings())
post({"prayer": True, "city": "mouscron", "method": "turkey", "source": "calc", "hanafi": True})
p = now_prayer()
today = prayer.city_times("mouscron", datetime.now().astimezone().date())
res.append(ok(p and p["city"] == "موسكرون" and p["source"] == "calc" and [x["time"] for x in p["times"]] == [today[k] for k in ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")],
              "prayer_now يعطي أوقات الجدول (الطريقة والمذهب لا تغيّرها)"))
post({"city": "mouscron", "method": "mwl", "hanafi": False})
p2 = now_prayer()
res.append(ok([x["time"] for x in p["times"]] == [x["time"] for x in p2["times"]], "تبديل الطريقة والمذهب لا يغيّر الأوقات"))
post({"offsets": {"fajr": 5, "isha": -3}})
p3 = now_prayer()
tm = {x["key"]: x["time"] for x in p3["times"]}
res.append(ok(tm["fajr"] == prayer.shift(today["fajr"], 5) and tm["isha"] == prayer.shift(today["isha"], -3) and tm["dhuhr"] == today["dhuhr"],
              "تعديل الدقائق يعمل فوق الجدول"))
post({"city": "brussels", "offsets": {}})
p4 = now_prayer()
res.append(ok(p4 and p4["city"] == "بروكسل" and p4["source"] == "calc", "مدينة أخرى ما زالت بالحساب الفلكي"))
post({"city": "mouscron"})
r = c.get("/api/admin/tv").get_json()
cities = {x["id"]: x for x in r["cities"]}
res.append(ok(cities.get("mouscron", {}).get("table") is True and cities.get("brussels", {}).get("table") is False,
              "قائمة المدن تقول أيها لها جدول (للتنبيه في الواجهة)"))

# ---- الواجهة والترجمة
js = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
note = "لهذه المدينة جدول جاهز لمواقيت السنة، فلا تؤثر عليها طريقة الحساب ولا المذهب. تعديل الدقائق يعمل."
res.append(ok(note in js and "tv-city-note" in js and "x.table" in js, "تنبيه الواجهة موجود"))
more = (APP / "static/js/i18n-more.js").read_text(encoding="utf-8")
tvj = (APP / "static/js/i18n-tv.js").read_text(encoding="utf-8")
res.append(ok('"لهذه المدينة جدول جاهز لمواقيت السنة، فلا تؤثر عليها طريقة الحساب ولا المذهب":' in more and '"تعديل الدقائق يعمل":' in more, "التنبيه مترجم (en/fr)"))
res.append(ok('"موسكرون": ["Mouscron", "Mouscron", "Mouscron", "Moeskroen"]' in tvj, "اسم المدينة مترجم"))
# الحزمة تحمل الملف (data خارج استثناء tar الجذري)
wf = (APP.parent / ".github/workflows/homenas-iso.yml").read_text(encoding="utf-8")
res.append(ok("--exclude=./data " in wf and "homenas/data" not in wf, "حزمة التحديث تستثني ./data في الجذر فقط فيدخل homenas/data"))

print(f"{sum(res)}/{len(res)} نجح")
