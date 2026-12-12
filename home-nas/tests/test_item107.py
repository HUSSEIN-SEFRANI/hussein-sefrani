"""البند 107: اختيار مجمّع التخزين عند إنشاء مجلد مشترك (تكملة البند 106): الخادم يقبل pool ويُنشئ المجلد على المجمّع،
وقائمة المجلدات تبيّن مكان كل مجلد، وبطاقة المجمّع فيها «＋ مجلد مشترك على هذا المجمّع»."""
import json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
T = Path(tempfile.mkdtemp())
DISKS = T / "disks"
os.environ["HSEF_DISKS_MNT"] = str(DISKS)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, storage, health
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

GB = 1000 ** 3
POOL = DISKS / "pool1"
for d in (POOL, DISKS / "notmounted", T / "elsewhere"):
    d.mkdir(parents=True)
storage.pool_mount_ok = lambda p: os.path.basename(p) == "pool1"   # المجمّع «المركّب» الوحيد
FAKE_INFO = T / "disks.json"
base = dict(internal=True, ours=False, in_fstab=False, tran="sata", rota=True, fstypes=[], labels=[], raid=None, mounts=[])
FAKE_INFO.write_text(json.dumps({"disks": [
    {**base, "name": "sda", "size": 500 * GB, "model": "SSD", "serial": "A", "role": "system", "mounts": ["/"]},
    {**base, "name": "sdb", "size": 4000 * GB, "model": "Red 1", "serial": "B", "role": "raid", "mounts": [str(POOL)], "raid": "md126"},
    {**base, "name": "sdc", "size": 4000 * GB, "model": "Red 2", "serial": "C", "role": "raid", "mounts": [str(POOL)], "raid": "md126"}],
    "system": {"type": "part"}}))
os.environ["HSEF_DISK_FAKE"] = str(FAKE_INFO)
health.raid_arrays = lambda: [{"name": "md126", "level": "raid1", "healthy": True, "action": None, "slots": "UU", "progress": None, "finish": None,
                               "members": [{"dev": "sdb1", "failed": False, "spare": False}, {"dev": "sdc1", "failed": False, "spare": False}]}]
storage.available = lambda: True

cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); app.testing = True; P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,display_name) VALUES ('admin',?,1,'x','بابا')", (generate_password_hash("pass1234"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]

j = c.get("/api/admin/folders/places").get_json()
res.append(ok([x["name"] for x in j["places"]] == ["pool1"] and j["places"][0]["label"] == "RAID 1" and j["places"][0]["total"] and j["appliance"],
              f"أماكن التخزين: المجمّع المركّب فقط بصيغته ومساحته (لا المجلد غير المركّب) ← {[x['name'] for x in j['places']]}"))
new = lambda **k: c.post("/api/admin/folders", json=k)
r = new(name="أفلام", pool="pool1")
res.append(ok(r.status_code == 200 and (POOL / "أفلام").is_dir(), f"مجلد جديد على المجمّع ← يُنشأ في المجمّع ({r.status_code})"))
row = db.execute("SELECT path FROM folders WHERE name='أفلام'").fetchone()
res.append(ok(row and row[0] == str((POOL / "أفلام").resolve()), "مساره في قاعدة البيانات = المجمّع/اسم المجلد"))
r = new(name="مستندات"); res.append(ok(r.status_code == 200 and (P.shares / "مستندات").is_dir(), "بلا مكان ← داخل بيانات النظام كما كان"))
r = new(name="قديم", path=str(T / "elsewhere")); res.append(ok(r.status_code == 200, "مسار موجود (متقدم) ما زال يعمل"))
fl = {f["name"]: f["place"] for f in c.get("/api/admin/folders").get_json()}
res.append(ok(fl["أفلام"] == {"kind": "pool", "name": "pool1"} and fl["مستندات"] == {"kind": "system"} and fl["قديم"] == {"kind": "other"},
              f"قائمة المجلدات: مكان كل مجلد ({fl})"))
r = new(name="ب", pool="pool1", path=str(T / "elsewhere"))
res.append(ok(r.status_code == 400 and "لا الاثنين" in r.get_json()["error"], "مجمّع ومسار معاً ← 400"))
for bad in ("nope", "notmounted", "../d", "pool1/..", "pool1/../..", "a b"):
    r = new(name="ج", pool=bad)
    if not ok(r.status_code == 400, f"مجمّع غير صالح «{bad}» ← 400"):
        res.append(False)
res.append(ok(not (DISKS / "notmounted" / "ج").exists() and not (T / "d" / "ج").exists(), "المجمّع غير المركّب: لا يُكتب شيء على قرص النظام تحته"))
for bad in ("..", "a/b", ".x"):
    res.append(ok(new(name=bad, pool="pool1").status_code == 400, f"اسم مجلد خطر «{bad}» ← 400"))
r = new(name="مستندات", pool="pool1")
res.append(ok(r.status_code == 409 and not (POOL / "مستندات").exists(), "اسم مكرر ← 409 ولا يُنشأ مجلد على المجمّع"))
st = c.get("/api/admin/storage").get_json()
p1 = next(x for x in st["pools"] if x["name"] == "pool1")
res.append(ok(p1["folders"] == ["أفلام"] and not p1["delete"]["ok"], "بطاقة المجمّع تعرف المجلد الذي عليه (ويمنع الحذف)"))

# ---- الواجهة في Chromium
node = shutil.which("node")
if node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0:
    import logging; logging.getLogger("werkzeug").setLevel(logging.ERROR)
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True); threading.Thread(target=srv.serve_forever, daemon=True).start()
    pjs = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const o = { errs: [], posts: [] };
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  const p = await ctx.newPage(); p.on('pageerror', (e) => o.errs.push(String(e)));
  p.on('request', (r) => { if (r.method() === 'POST' && r.url().endsWith('/api/admin/folders')) o.posts.push(r.postDataJSON()); });
  await p.route('**/api/admin/disk-io', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: '{"available":false}' }));
  await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle');
  const open = (s) => p.evaluate((s) => import('/static/js/core.js').then((m) => m.openApp('control', { section: s })), s);
  await open('folders'); await p.waitForSelector('.fd-place');
  o.badges = await p.$$eval('.fd-place', (x) => x.map((e) => e.textContent.trim()));
  await p.click('.add'); await p.waitForSelector('[name=pool]');
  o.opts = await p.$$eval('[name=pool] option', (x) => x.map((e) => e.textContent.trim()));
  o.def = await p.$eval('[name=pool]', (e) => e.value);
  await p.evaluate(() => { document.querySelector('.fd-adv').open = true; });
  await p.fill('[name=path]', '/x'); o.disabledByPath = await p.$eval('[name=pool]', (e) => e.disabled);
  await p.fill('[name=path]', ''); o.enabledAgain = !(await p.$eval('[name=pool]', (e) => e.disabled));
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  if (await p.$('.modal')) { const bs = await p.$$('.modal-f button'); if (bs.length) await bs[0].click(); }
  await open('storage'); await p.waitForSelector('[data-pfold]');
  o.btn = await p.$eval('[data-pfold]', (e) => ({ t: e.textContent.trim(), dis: e.disabled }));
  await p.click('[data-pfold]'); await p.waitForSelector('[name=pool]');
  o.pre = await p.$eval('[name=pool]', (e) => e.value);
  await p.fill('[name=name]', 'صور العائلة');
  await p.click('.modal-f button.primary'); await p.waitForTimeout(1500);
  console.log(JSON.stringify(o)); await b.close();
})();
"""
    pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=240,
                        env={**os.environ, "T_COOKIE": c.get_cookie("session").value, "T_URL": f"http://127.0.0.1:{srv.server_port}/"})
    srv.shutdown()
    try:
        o = json.loads(pr.stdout.strip().splitlines()[-1])
    except Exception:
        print(pr.stdout[-500:], pr.stderr[-900:]); o = {"errs": ["?"]}
    res.append(ok(not o["errs"] and set(o.get("badges", [])) == {"🗄️ pool1", "💻 قرص النظام", "📂 مسار آخر"} and o["badges"].count("🗄️ pool1") == 1,
                  f"Chromium: شارة المكان لكل مجلد بلا أخطاء ({o.get('badges')}، {o['errs'][:1]})"))
    opts = o.get("opts") or []
    res.append(ok(o.get("def") == "" and len(opts) == 2 and "قرص النظام" in opts[0] and "pool1" in opts[1] and "RAID 1" in opts[1] and "متاح من" in opts[1],
                  f"نافذة «مجلد مشترك جديد»: قرص النظام افتراضياً ثم المجمّع بصيغته ومساحته ({opts})"))
    res.append(ok(o.get("disabledByPath") and o.get("enabledAgain"), "المسار الحرّ (متقدم) يعطّل اختيار المكان، ويعود عند مسحه"))
    res.append(ok((o.get("btn") or {}).get("t", "").startswith("＋ مجلد مشترك") and not (o.get("btn") or {}).get("dis") and o.get("pre") == "pool1",
                  "بطاقة المجمّع: «＋ مجلد مشترك على هذا المجمّع» يفتح النافذة والمجمّع مختار"))
    res.append(ok(any(x.get("pool") == "pool1" and x.get("name") == "صور العائلة" for x in o.get("posts", [])) and (POOL / "صور العائلة").is_dir(),
                  "الحفظ من البطاقة يُنشئ المجلد على المجمّع"))
else:
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص الخادم فقط)"))

dd = (APP / "static/js/i18n-dict.js").read_text(encoding="utf-8")
res.append(ok(all(f'"{k}"' in dd for k in ("مكان التخزين", "💻 قرص النظام (الافتراضي)", "＋ مجلد مشترك على هذا المجمّع", "متقدم: مشاركة مجلد موجود")), "الترجمات"))
js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok("D:\\\\Movies</span>" not in js, "لا مثال ويندوزي في وصف «المجلدات المشتركة»"))
print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(T, ignore_errors=True); sys.exit(0 if all(res) else 1)
