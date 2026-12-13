"""البند 97: إضافة «قنوات TV» (addons/tvch) وربط الإضافات بالتلفاز: قوائم M3U يضيفها المدير، واختيار القنوات، والأطفال، والتمرير عبر السيرفر، والواجهة."""
import json, os, shutil, subprocess, sys, tempfile, threading, functools, http.server
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_TVCH_ALLOW_LOCAL"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app
from homenas.core import connect, Paths
import importlib.util, zipfile, io
import homenas.addons as AD
AD.system_version = lambda: '2.1.1'
spec = importlib.util.spec_from_file_location('tvch_addon_t', APP.parent / 'addons' / 'tvch' / 'addon.py'); tc = importlib.util.module_from_spec(spec); spec.loader.exec_module(tc)
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
# --- قارئ M3U
txt = '#EXTM3U\n#EXTINF:-1 tvg-id="a" group-title="أخبار",قناة ١\nhttp://h/1.m3u8\n#EXTINF:-1,قناة ٢\nhttp://h/2.m3u8\n#EXTGRP:رياضة\nftp://bad/3\n#EXTINF:-1,مكررة\nhttp://h/1.m3u8\n'
ch = tc.parse_m3u(txt)
res.append(ok([c["n"] for c in ch] == ["قناة ١", "قناة ٢"] and ch[0]["g"] == "أخبار", f"قراءة M3U: بلا مكرر ولا بروتوكول غريب ← {[c['n'] for c in ch]}"))
# --- بث تجريبي محلي (HLS من ffmpeg) وقائمة M3U
S = T / "srv"; S.mkdir()
ff = shutil.which("ffmpeg")
if ff:
    subprocess.run([ff, "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=15", "-t", "12", "-c:v", "libvpx-vp9", "-deadline", "realtime",
                    "-cpu-used", "8", "-g", "15", "-f", "hls", "-hls_time", "2", "-hls_segment_type", "fmp4", "-hls_playlist_type", "vod", "-hls_list_size", "0", str(S / "a.m3u8")], check=False)
hits = []
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, f, *a): hits.append(self.path)
hs = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(S)))
threading.Thread(target=hs.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{hs.server_port}"
(S / "list.m3u").write_text("#EXTM3U\n" + "".join(f'#EXTINF:-1 group-title="{"أخبار" if i < 3 else "أطفال"}",قناة {i}\n{base}/a.m3u8?c={i}\n' for i in range(1, 7)))

cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 8082, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm, role, pin in (("baba", 1, "adult", "1234"), ("sara", 0, "kid", None)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,tv_pin,created_at) VALUES (?,?,?,?,?,'x')",
               (n, generate_password_hash("p"), adm, role, generate_password_hash(pin) if pin else None))
db.commit()
def tv(uid):
    c = app.test_client()
    with c.session_transaction() as s: s["tv_uid"] = uid
    return c
def admin():
    c = app.test_client()
    h = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0]
    with c.session_transaction() as s: s["uid"] = 1; s["tv_uid"] = 1; s["pwv"] = h[-12:]
    return c
baba, sara, adm = tv(1), tv(2), admin()
adm0 = adm
import subprocess as sp
zp = T / "tvch.zip"
sp.run([sys.executable, str(APP.parent / "addons" / "build.py"), "tvch", str(T)], check=True, capture_output=True)
zp = next(T.glob("tvch-*.zip"))
r = adm0.post("/api/admin/addons", data={"password": "p", "file": (open(zp, "rb"), "tvch.zip")}, content_type="multipart/form-data")
res.append(ok(r.status_code == 200 and r.get_json()["addon"]["id"] == "tvch", f"رفع الإضافة من «التطبيقات» ← {r.status_code}"))
res.append(ok(sara.get("/api/addons/tvch/tv").get_json()["lists"] == [] and baba.get("/api/addons/tvch/tv").get_json()["lists"] == [], "بلا قوائم: لا قنوات ولا مربع TV"))
tiles = lambda c: [t["id"] for t in c.get("/api/tv/home").get_json().get("tiles", [])]
res.append(ok("addon-tvch" not in tiles(baba), "مربع TV لا يظهر قبل إضافة قنوات"))
# --- المدير يضيف قائمة
r = adm.post("/api/addons/tvch/admin/list", json={"name": "تجربة", "url": f"{base}/list.m3u"})
j = r.get_json(); lid = (j.get("list") or {}).get("id")
res.append(ok(r.status_code == 200 and j["list"]["count"] == 6, f"إضافة رابط M3U ← {j.get('list')}"))
res.append(ok(adm.post("/api/addons/tvch/admin/list", json={"url": "http://127.0.0.1:1/x"}).status_code == 400, "رابط لا يجيب: رسالة خطأ لا انهيار"))
os.environ.pop("HSEF_TVCH_ALLOW_LOCAL"); 
res.append(ok(adm.post("/api/addons/tvch/admin/list", json={"url": f"{base}/list.m3u"}).status_code == 400, "العناوين الداخلية ممنوعة (حماية السيرفر)"))
os.environ["HSEF_TVCH_ALLOW_LOCAL"] = "1"
res.append(ok(sara.post("/api/addons/tvch/admin/list", json={"url": base}).status_code in (401, 403) and baba.get("/api/addons/tvch/admin").status_code in (401, 403), "غير المدير لا يضيف"))
res.append(ok("addon-tvch" in tiles(baba) and "addon-tvch" not in tiles(sara), "البالغ يرى مربع TV بمجرد وجود قائمة (فيُخبره التطبيق أن يختار قنوات)، والطفل لا"))
tl = [t for t in baba.get("/api/tv/home").get_json()["tiles"] if t["id"] == "addon-tvch"][0]
res.append(ok(tl["color"].count("#") == 2 and "gradient" not in tl["color"] and tl["kind"] == "addon", f"لون المربع بصيغة التلفاز ← {tl['color']}"))
res.append(ok(baba.get("/api/addons/tvch/tv").get_json()["lists"] == [], "القائمة كلها لا تظهر: المدير يختار أولاً"))
q = adm.get(f"/api/addons/tvch/admin/list/{lid}/channels?q=قناة 2").get_json()
res.append(ok(q["total"] == 1 and set(q["groups"]) == {"أخبار", "أطفال"}, "بحث بالاسم والمجموعات"))
allk = [c["k"] for c in adm.get(f"/api/addons/tvch/admin/list/{lid}/channels").get_json()["items"]]
adm.post("/api/addons/tvch/admin/select", json={"list": lid, "keys": allk[:4], "on": True})
adm.post("/api/addons/tvch/admin/select", json={"list": lid, "keys": [allk[3]], "on": True, "kids": True})
adult = baba.get("/api/addons/tvch/tv").get_json()["lists"][0]["channels"]
kid = sara.get("/api/addons/tvch/tv").get_json()["lists"][0]["channels"]
res.append(ok([c["num"] for c in adult] == [1, 2, 3, 4] and len(kid) == 1 and kid[0]["n"] == "قناة 4", f"البالغ يرى المختارة ({len(adult)}) والطفل ما أُذن له ({len(kid)})"))
res.append(ok("addon-tvch" in tiles(baba) and "addon-tvch" in tiles(sara), "مربع TV يظهر بعد اختيار القنوات"))
adm.post("/api/addons/tvch/admin/select", json={"list": lid, "keys": [allk[3]], "on": False})
res.append(ok(sara.get("/api/addons/tvch/tv").get_json()["lists"] == [] and "addon-tvch" not in tiles(sara), "إزالة قناة من التلفاز تزيلها من الأطفال، ولا مربع بلا قنوات"))
adm.post("/api/addons/tvch/admin/select", json={"list": lid, "keys": [allk[3]], "on": True, "kids": True})
# --- التمرير عبر السيرفر
src = adult[0]["src"]
r = baba.get(src)
res.append(ok(r.status_code == 200 and b"/api/addons/tvch/p?u=" in r.data and b"EXTM3U" in r.data and base.encode() not in r.data, "m3u8 يُمرَّر وروابطه الداخلية تمر بالسيرفر (موقّعة)"))
seg = [l for l in r.data.decode().splitlines() if l.startswith("/api/addons/tvch/p")]
mp = baba.get(seg[0]) if seg else None
res.append(ok(mp is not None and mp.status_code == 200 and len(mp.data) > 100, "ملف التهيئة/الأجزاء تُمرَّر"))
res.append(ok(baba.get(src[:-3] + "abc").status_code == 403 and baba.get("/api/addons/tvch/p?u=aHR0cDovL2V2aWwv&s=00").status_code == 403, "رابط غير موقّع مرفوض (ليس وسيطاً مفتوحاً)"))
res.append(ok(app.test_client().get(src).status_code in (401, 403), "بلا شخص مختار على التلفاز لا تمرير"))
os.environ.pop("HSEF_TVCH_ALLOW_LOCAL")
res.append(ok(baba.get(src).status_code == 502, "عنوان داخلي يُرفض أثناء التمرير أيضاً"))
os.environ["HSEF_TVCH_ALLOW_LOCAL"] = "1"
# --- الملف وحذف القائمة
f = adm.post("/api/addons/tvch/admin/list", data={"name": "ملف", "file": (__import__("io").BytesIO(txt.encode()), "x.m3u")}, content_type="multipart/form-data")
res.append(ok(f.status_code == 200 and f.get_json()["list"]["count"] == 2, "إضافة ملف M3U من الجهاز"))
res.append(ok(adm.delete(f"/api/addons/tvch/admin/list/{f.get_json()['list']['id']}").status_code == 200 and len(adm.get("/api/addons/tvch/admin").get_json()["lists"]) == 1, "حذف قائمة"))
res.append(ok(baba.get("/addons/tvch/tv.html").status_code == 200 and baba.get("/addons/tvch/hls.min.js").status_code == 200 and app.test_client().get("/addons/tvch/tv.html").status_code in (401, 403) and sara.get("/api/addons/tvch/admin").status_code in (401, 403), "صفحة التلفاز وhls.js محليان للتلفاز فقط"))

# --- الواجهة في Chromium
node = shutil.which("node")
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص السيرفر فقط)"))
else:
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] }); const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.goto(process.env.T_URL); await p.waitForTimeout(800);
  const o = {};
  o.tiles = await p.$$eval('.tile', (t) => t.length);
  await p.keyboard.press('Enter'); await p.waitForTimeout(600);               // البث المباشر
  o.chans = await p.$$eval('#cc .item', (t) => t.length);
  await p.keyboard.press('ArrowDown'); await p.waitForTimeout(1800);            // معاينة حيّة
  o.preview = await p.evaluate(() => ({ t: document.getElementById('v').currentTime, rs: document.getElementById('v').readyState, name: document.getElementById('pn').textContent }));
  await p.keyboard.press('Enter'); await p.waitForTimeout(500);                 // ملء الشاشة
  o.full = await p.evaluate(() => document.getElementById('player').className);
  o.banner = await p.evaluate(() => ({ vis: !document.getElementById('banner').classList.contains('hide'), num: document.getElementById('bnum').textContent, name: document.getElementById('bname').textContent, img: !!document.querySelector('#banner img') }));
  await p.keyboard.press('ArrowDown'); await p.waitForTimeout(500);
  o.after = await p.evaluate(() => document.getElementById('bnum').textContent);
  await p.mouse.wheel(0, 120); await p.waitForTimeout(400);
  o.wheel = await p.evaluate(() => document.getElementById('bnum').textContent);
  await p.keyboard.press('3'); await p.waitForTimeout(1900);
  o.digit = await p.evaluate(() => document.getElementById('bnum').textContent);
  // الصوت: لوحة المفاتيح ويد التحكم (L2/R2) وأسهم يسار/يمين في ملء الشاشة
  o.v0 = await p.evaluate(() => document.getElementById('v').volume);
  await p.keyboard.press('-'); await p.waitForTimeout(150);
  o.vKey = await p.evaluate(() => document.getElementById('v').volume);
  await p.evaluate(() => { window.__b = { 6: false, 7: false }; const pad = { index: 0, id: 'Wireless Controller', connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, (_, i) => ({ get pressed() { return !!window.__b[i]; }, value: 0 })) }; navigator.getGamepads = () => [pad]; });
  await p.evaluate(() => { window.__b[7] = true; }); await p.waitForTimeout(250); await p.evaluate(() => { window.__b[7] = false; }); await p.waitForTimeout(150);
  o.vR2 = await p.evaluate(() => document.getElementById('v').volume);
  await p.evaluate(() => { window.__b[6] = true; }); await p.waitForTimeout(250); await p.evaluate(() => { window.__b[6] = false; }); await p.waitForTimeout(150);
  o.vL2 = await p.evaluate(() => document.getElementById('v').volume);
  await p.keyboard.press('ArrowRight'); await p.waitForTimeout(150);
  o.vRight = await p.evaluate(() => document.getElementById('v').volume);
  o.osd = await p.evaluate(() => !document.getElementById('vosd').classList.contains('hide') && document.getElementById('vtxt').textContent);
  await p.screenshot({ path: process.env.T_SHOT });
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  o.leftFull = await p.evaluate(() => document.getElementById('player').className);
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  o.home = await p.$$eval('.tile', (t) => t.length);
  o.errs = errs; console.log(JSON.stringify(o)); await b.close();
})();
"""
    shot = str(T / "tv.png")
    out = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=180,
                         env={**os.environ, "T_URL": f"http://127.0.0.1:{srv.server_port}/addons/tvch/tv.html", "T_COOKIE": baba.get_cookie("session").value, "T_SHOT": shot})
    srv.shutdown()
    try: o = json.loads(out.stdout.strip().splitlines()[-1])
    except Exception: o = {"err": out.stdout[-300:] + out.stderr[-500:]}
    print(o); print(out.stderr[-300:])
    res.append(ok(o.get("tiles") == 5 and o.get("chans") == 4, "الرئيسية: 5 مربعات، والبث المباشر يعرض القنوات المختارة"))
    res.append(ok(any("m4s" in h or "init.mp4" in h for h in hits), "المتصفح جلب أجزاء البث عبر السيرفر"))
    res.append(ok(o.get("preview", {}).get("name", "").startswith("2"), "الوقوف على القناة يعرض معاينتها"))
    res.append(ok(o.get("full") == "full" and o.get("banner", {}).get("vis") and o["banner"]["num"] == "2" and o["banner"]["img"], f"ملء الشاشة وإطار القناة (العنب والرقم والاسم) ← {o.get('banner')}"))
    res.append(ok(o.get("after") == "3" and o.get("wheel") == "4" and o.get("digit") == "3", f"التبديل بالسهم وعجلة الفأرة والأرقام ← {o.get('after')},{o.get('wheel')},{o.get('digit')}"))
    res.append(ok(abs(o.get("v0", 0) - 0.8) < 0.01 and abs(o.get("vKey", 0) - 0.7) < 0.01 and abs(o.get("vR2", 0) - 0.8) < 0.01 and abs(o.get("vL2", 0) - 0.7) < 0.01 and abs(o.get("vRight", 0) - 0.8) < 0.01 and o.get("osd"),
                  f"الصوت: مفتاح − ثم R2 (رفع) ثم L2 (خفض) ثم السهم الأيمن (رفع) مع مؤشر ← {o.get('v0')},{o.get('vKey')},{o.get('vR2')},{o.get('vL2')},{o.get('vRight')},{o.get('osd')}"))
    res.append(ok(o.get("leftFull") != "full" and o.get("home") == 5 and not o.get("errs"), f"رجوع يخرج من ملء الشاشة ثم للرئيسية، بلا أخطاء {o.get('errs')}"))
    shutil.copy(shot, "/tmp/tv97.png") if os.path.exists(shot) else None
hs.shutdown()
print(f"{sum(res)}/{len(res)} نجح")
