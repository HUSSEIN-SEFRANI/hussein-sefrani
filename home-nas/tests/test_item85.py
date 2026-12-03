"""البند 85: اسم واحد للجهاز يغيّره المدير من مكان واحد (اسم العرض + اسم الشبكة + ويندوز/سامبا + DLNA)."""
import os, runpy, sys, tempfile, shutil, json, socket
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, system, network
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

S = system
res.append(ok(S.HOST_RE.match(S.suggest_hostname("بيت أحمد")) and S.suggest_hostname("بيت أحمد") == "byt-ahmd",
              f"الاسم العربي ← اسم شبكة صالح: {S.suggest_hostname('بيت أحمد')}"))
res.append(ok(S.suggest_hostname("منزل العنب") == "home-anab" and S.suggest_hostname("Beit Ahmad") == "beit-ahmad"
              and S.suggest_hostname("بيت ١٢") == "byt-12" and S.suggest_hostname("Café Zoë") == "cafe-zoe",
              "أسماء معروفة ولاتينية وأرقام عربية وحروف بعلامات"))
res.append(ok(all(S.HOST_RE.match(S.suggest_hostname(x)) for x in ("", "!!!", "😀", "ـــ", "a" * 90, "ء")), "أي نص ← اسم شبكة صالح دائماً"))
n = S.net_names("بيت أحمد", "beit-ahmad")
res.append(ok(n == {"display": "بيت أحمد", "host": "beit-ahmad", "latin": "beit-ahmad", "netbios": "BEIT-AHMAD"}, f"الأسماء من اسم عربي: {n}"))
n = S.net_names("Beit Ahmad", "a-very-long-hostname-123")
res.append(ok(n["latin"] == "Beit Ahmad" and n["netbios"] == "A-VERY-LONG-HOS" and len(n["netbios"]) <= 15, f"اسم لاتيني يبقى، وNetBIOS ≤15: {n}"))

tmp = Path(tempfile.mkdtemp()); cfg = {"secret_key": "t", "data_dir": str(tmp / "d"), "port": 80, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('admin',?,1,'x')", (generate_password_hash("p"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
HOST = {"n": "home-anab"}
socket.gethostname = lambda: HOST["n"]
S.mdns_name = lambda: HOST["n"]
S.host_taken = lambda name: name == "taken-box"
calls = []
def fake_extras(*a, **k):
    calls.append(a)
    if a[0] == "host-set":
        HOST["n"] = a[1]
    return True, json.dumps({"ok": True})
S._extras = fake_extras
applied = []
network.Network.request = lambda self, **k: applied.append(k)

# على كمبيوتر عادي: الاسم العربي يُحفظ كاسم عرض، ولا يُلمس hostname
r = c.post("/api/admin/hostname", json={"display": "بيت أحمد"})
d = r.get_json() or {}
res.append(ok(r.status_code == 200 and d.get("display") == "بيت أحمد" and not calls and applied, "كمبيوتر عادي: يُحفظ اسم العرض فقط، وتُعاد كتابة سامبا/DLNA"))

S.APPLIANCE = True
r = c.post("/api/admin/hostname", json={"display": "  بيت\nأحمد  "})
d = r.get_json() or {}
res.append(ok(r.status_code == 200 and d["display"] == "بيت أحمد" and d["hostname"] == "byt-ahmd" and ("host-set", "byt-ahmd") in calls,
              f"الحفظ يغيّر الاثنين: {d.get('display')} + {d.get('hostname')}.local"))
r = c.post("/api/admin/hostname", json={"display": "بيت أحمد", "name": "beit-ahmad"}); d = r.get_json()
res.append(ok(d["hostname"] == "beit-ahmad" and d["names"]["netbios"] == "BEIT-AHMAD" and d["names"]["latin"] == "beit-ahmad",
              "اسم شبكة يعدّله المدير يُقبل، وويندوز/التلفاز الذكي منه"))
with app.app_context():
    from homenas.core import get_setting
    cfgn = network.Network.build_config(app.extensions["nas_net"], connect(P.db))
res.append(ok(cfgn["server_name"] == "بيت أحمد" and cfgn["latin_name"] == "beit-ahmad" and cfgn["netbios_name"] == "BEIT-AHMAD",
              f"network.json يحمل الأسماء الثلاثة: {cfgn['latin_name']} / {cfgn['netbios_name']}"))
r = c.post("/api/admin/hostname", json={"display": "x", "name": "Bad_Name"}); res.append(ok(r.status_code == 400, "اسم شبكة غير صالح مرفوض"))
r = c.post("/api/admin/hostname", json={"display": "  "}); res.append(ok(r.status_code == 400, "اسم فارغ مرفوض"))
n0 = len(calls)
c.post("/api/admin/hostname", json={"display": "Beit Ahmad", "name": "beit-ahmad"})
res.append(ok(len(calls) == n0, "نفس اسم الشبكة: لا host-set بلا داعٍ"))
d = c.get("/api/admin/hostname/check?display=" + "صندوق").get_json()
res.append(ok(d["host"] == "sndwq" and d["names"]["netbios"] == "SNDWQ" and d["taken"] is False, f"المعاينة: {d['host']}"))
d = c.get("/api/admin/hostname/check?display=x&name=taken-box").get_json()
res.append(ok(d["taken"] is True, "فحص التكرار في الشبكة"))

# القديم ما زال يعمل
r = c.post("/api/admin/settings", json={"server_name": "منزلنا"})
res.append(ok(r.status_code == 200 and c.get("/api/admin/settings").get_json()["server_name"] == "منزلنا", "/api/admin/settings (server_name) ما زال يعمل"))
r = c.post("/api/admin/hostname", json={"name": "old-style"})
res.append(ok(r.status_code == 200 and HOST["n"] == "old-style" and c.get("/api/admin/settings").get_json()["server_name"] == "منزلنا",
              "الطلب القديم {name} يغيّر اسم الشبكة وحده"))
d = c.get("/api/admin/hostname").get_json()
res.append(ok(d["display"] == "منزلنا" and d["hostname"] == "old-style", "اسمان مختلفان الآن يُعرضان كما هما"))

# hsef-net يكتب الاسم الجديد في سامبا وDLNA
h = runpy.run_path(str(APP / "appliance/hsef-net"), run_name="nomain")
base = {"data_dir": str(tmp / "d"), "smb": {"users": [], "shares": []}}
conf = h["render_smb"]({**base, "server_name": "بيت أحمد", "latin_name": "beit-ahmad", "netbios_name": "BEIT-AHMAD"})
res.append(ok("server string = beit-ahmad" in conf and "netbios name = BEIT-AHMAD" in conf, "سامبا: server string وnetbios name من الاسم الجديد"))
conf = h["render_smb"]({**base, "server_name": "HOME ANAB"})
res.append(ok("server string = HOME ANAB" in conf and "netbios name = HOMEANAB" in conf, "إعدادات قديمة بلا latin_name: كما كانت"))
conf = h["render_smb"]({**base, "server_name": "x", "latin_name": "a\nb = c", "netbios_name": "Z]\n[global"})
res.append(ok("\n[global]" in conf and conf.count("[global]") == 1 and "= c\n" not in conf.split("netbios name")[0][-40:], "سامبا: لا حقن أسطر"))
src = (APP / "appliance/hsef-net").read_text()
res.append(ok('cfg.get("latin_name") or cfg.get("server_name")' in src.split("def apply_dlna")[1][:400], "DLNA friendly_name من النسخة اللاتينية"))

# الإعداد الأول: اسم المثبّت هو الافتراضي، وتغييره يضبط الاثنين
db.execute("DELETE FROM users"); db.commit()
HOST["n"] = "beit-omar"; calls.clear()
html = c.get("/setup").get_data(as_text=True)
res.append(ok('value="beit-omar"' in html, "الإعداد الأول: اسم المثبّت هو اسم الجهاز الافتراضي"))
r = c.post("/setup", data={"username": "admin", "password": "secret1", "password2": "secret1", "server_name": "بيت عمر"})
with app.app_context():
    sn = connect(P.db).execute("SELECT value FROM settings WHERE key='server_name'").fetchone()[0]
res.append(ok(r.status_code in (302, 303) and sn == "بيت عمر" and ("host-set", "byt-amr") in calls, f"الإعداد الأول يضبط الاثنين: {sn} + {HOST['n']}"))
js = (APP / "static/js/apps/system.js").read_text()
res.append(ok("/api/admin/hostname/check" in js and "في ويندوز والآيفون" in js and "go('hostname')" in js and "اسم السيرفر</h4>" not in js,
              "الواجهة: خانة واحدة مع سطر المعاينة، و«عام» رابط إليها"))
print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(tmp, ignore_errors=True); sys.exit(0 if all(res) else 1)
