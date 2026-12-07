"""البند 93 (المرحلة 2): أسطر بأسلوب الآيفون في الأقسام الأكثر استعمالاً (الاتصال، والتلفاز، وحسابي، والنسخ الاحتياطي، والتحديث)،
ومفاتيح تشغيل بدل مربعات الاختيار، وشكل الهاتف (قائمة الأقسام ← القسم مع «رجوع»)، والحقول تعمل كما كانت، والتباين كافٍ."""
import json, os, re, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
from werkzeug.security import generate_password_hash
from homenas import create_app
from homenas.core import Paths, connect

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
dev = (APP / "static/js/apps/device.js").read_text(encoding="utf-8")
tvj = (APP / "static/js/apps/tvadmin.js").read_text(encoding="utf-8")
css = (APP / "static/css/desktop.css").read_text(encoding="utf-8")

# 1) نصياً
ios = js[js.index("export const IOS = {"):js.index("function iosify(")]
res.append(ok(all(f"  {k}: " in ios for k in ("netaddr", "account", "backup", "update", "tv")) and js.count("iosify(body, ") >= 3,
              "الأقسام الخمسة (الاتصال، حسابي، النسخ، التحديث، التلفاز) أسطر، وiosify بعد كل قسم وتبويب"))
res.append(ok("MutationObserver" in js[js.index("function iosify("):] and "ios-open" in js, "البطاقات المرسومة لاحقاً تُحوَّل وحدها، وما فُتح يبقى مفتوحاً"))
res.append(ok(dev.count('class="check sw"') == 3 and tvj.count('class="tv-box"') == 3, "مفاتيح التشغيل في «العمل بدون إنترنت»، وأجزاء الشاشة والصوت والريموت أسطر"))
res.append(ok(".cp.cp-list .app-main { display: none; }" in css and ".cp.cp-page .app-side { display: none; }" in css and "cp-back" in js,
              "الهاتف: قائمة ← قسم مع «رجوع»"))

# 2) Chromium
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('baba',?,1,'x')", (generate_password_hash("p"),))
db.commit()
c = app.test_client()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
node = shutil.which("node")
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحصت الواجهة نصاً فقط)"))
    print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
import logging; logging.getLogger('werkzeug').setLevel(logging.ERROR)
from werkzeug.serving import make_server
srv = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=srv.serve_forever, daemon=True).start()
pjs = r"""
const { chromium } = require('playwright');
const NET = {"iface":"enp1s0","mode":"dhcp","ip":"192.168.1.25","prefix":24,"gateway":"192.168.1.1","dns":["192.168.1.1"],"pending":false,"supported":true,
  "wifi":{"iface":"wlan0","installed":true,"ssid":"Home"},"ports":[{"iface":"enp1s0","kind":"wired","mode":"dhcp","ip":"192.168.1.25","prefix":24,"mask":"255.255.255.0",
  "gateway":"192.168.1.1","dns":["192.168.1.1"],"mac":"52:54:00:12:34:56","up":true,"supported":true,"dns_mode":"router"},{"iface":"wlan0","kind":"wifi","mode":"dhcp",
  "ip":"192.168.1.40","prefix":24,"mask":"255.255.255.0","gateway":"192.168.1.1","dns":["192.168.1.1"],"mac":"52:54:00:ab:cd:ef","up":true,"supported":true,
  "dns_mode":"router","ssid":"Home","signal":-58}],"resolv":{"servers":["192.168.1.1"],"by":"dhcpcd"}};
(async () => {
  const b = await chromium.launch(); const o = { errs: [], posts: [] };
  const page = async (w, h, mobile) => {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: !!mobile, hasTouch: !!mobile });
    await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
    const p = await ctx.newPage();
    p.on('pageerror', (e) => o.errs.push(String(e)));
    const J = (r, x) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(x) });
    await p.route('**/api/admin/device', (r) => J(r, { available: true, net: NET, sys: { offline: false, ntp: true, now: '2026-12-07 10:32:00', auto_updates: false }, weather: false }));
    await p.route('**/api/admin/offline', (r) => { o.posts.push(r.request().postDataJSON()); J(r, { ok: true }); });
    await p.route('**/api/admin/update', (r) => r.request().method() === 'GET' ? J(r, { appliance: true, available: false, current: '2.0.9', status: {} }) : r.continue());
    await p.route('**/api/admin/update/emergency', (r) => J(r, { set: false, keys: [] }));
    await p.route('**/api/admin/settings', async (r) => { const res = await r.fetch(); const j = await res.json(); j.appliance = true; J(r, j); });
    await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle');
    return p;
  };
  const open = (p, s) => p.evaluate((s) => import('/static/js/core.js').then((m) => m.openApp('control', s ? { section: s } : {})), s);
  const vis = (p, sel) => p.evaluate((sel) => { const e = document.querySelector(sel); return !!e && e.offsetParent !== null && e.getBoundingClientRect().height > 0; }, sel);
  // سطح المكتب: أسطر الاتصال بعناوينها، والضغط يفتح البطاقة نفسها
  const d = await page(1280, 860);
  await open(d, 'netaddr'); await d.waitForSelector('.ios-row'); await d.waitForTimeout(300);
  o.net = await d.$$eval('.ios-row', (r) => r.map((x) => [x.querySelector('.ios-l').textContent, x.querySelector('.ios-v').textContent]));
  o.netClosed = !(await vis(d, '.np-port'));
  await d.click('.ios-row'); await d.waitForTimeout(150);
  o.netOpen = await vis(d, '.np-port');
  // حسابي: سطر «لون الواجهة والوضع» بقيمته، والأزرار داخله تعمل كما كانت
  await open(d, 'account'); await d.waitForSelector('.theme-card', { state: 'attached' }); await d.waitForTimeout(300);
  const row = await d.$$('.ios-row'); o.acc = await d.$$eval('.ios-row', (r) => r.map((x) => x.querySelector('.ios-l').textContent));
  const ti = o.acc.indexOf('لون الواجهة والوضع'); if (ti >= 0) await row[ti].click();
  await d.click('.theme-colors [data-color=green]'); await d.waitForTimeout(300);
  o.color = await d.evaluate(() => document.documentElement.dataset.color);
  o.accVal = await d.$$eval('.ios-row', (r, i) => r[i] && r[i].querySelector('.ios-v').textContent, ti);
  // النسخ الاحتياطي: 3 أسطر و«الحالة» مفتوحة؛ والتحديث سطر مفتوح
  await open(d, 'backup'); await d.waitForSelector('.ios-row'); await d.waitForTimeout(300);
  o.bk = await d.$$eval('.ios-row', (r) => r.map((x) => x.classList.contains('ios-open')));
  await open(d, 'update'); await d.waitForSelector('.ios-row'); await d.waitForTimeout(300);
  o.upd = await d.$$eval('.ios-row', (r) => r.map((x) => [x.querySelector('.ios-l').textContent, x.classList.contains('ios-open')]));
  // مفتاح التشغيل يرسل الطلب نفسه
  await open(d, 'privacy'); await d.waitForSelector('.check.sw'); await d.click('.check.sw input[name=off]'); await d.waitForTimeout(400);
  o.sw = await d.$eval('.check.sw input[name=off]', (e) => getComputedStyle(e).appearance);
  // التباين في السمات الثماني (اسم السطر وقيمته على خلفية المجموعة)
  await open(d, 'account'); await d.waitForSelector('.ios-row');
  const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number).slice(0, 3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]; };
  const cr = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  o.low = {};
  for (const col of ['grape', 'blue', 'red', 'green']) for (const md of ['light', 'dark']) {
    const v = await d.evaluate(([c, m]) => { const h = document.documentElement; h.dataset.color = c; h.dataset.mode = m;
      const r = document.querySelector('.ios-row'), g = r.closest('.ios-grp');
      return { l: getComputedStyle(r.querySelector('.ios-l')).color, v: getComputedStyle(r.querySelector('.ios-v')).color, bg: getComputedStyle(g).backgroundColor }; }, [col, md]);
    const a = cr(v.l, v.bg), bb = cr(v.v, v.bg); if (a < 4.5 || bb < 4.5) o.low[col + '-' + md] = [a.toFixed(2), bb.toFixed(2)];
  }
  // الهاتف 390×844: يبدأ بالقائمة، ثم القسم صفحة كاملة مع «رجوع»، ولا تمرير أفقي
  const m = await page(390, 844, true);
  await open(m, null); await m.waitForTimeout(800);
  o.ph1 = { list: await vis(m, '.cp .app-side'), main: await vis(m, '.cp .app-main') };
  await m.click('.side-item[data-s=net]'); await m.waitForTimeout(800);
  o.ph2 = { list: await vis(m, '.cp .app-side'), main: await vis(m, '.cp .app-main'), back: await vis(m, '.cp-back'), rows: (await m.$$('.ios-row')).length,
    noX: await m.$eval('.cp .scroll', (s) => s.scrollWidth <= s.clientWidth + 1) };
  await m.click('.cp-back'); await m.waitForTimeout(300);
  o.ph3 = { list: await vis(m, '.cp .app-side'), main: await vis(m, '.cp .app-main') };
  await open(m, 'backup'); await m.waitForTimeout(800);
  o.ph4 = { main: await vis(m, '.cp .app-main'), list: await vis(m, '.cp .app-side') };
  console.log(JSON.stringify(o)); await b.close();
})();
"""
pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=240,
                    env={**os.environ, "T_COOKIE": c.get_cookie("session").value, "T_URL": f"http://127.0.0.1:{srv.server_port}/"})
try:
    o = json.loads(pr.stdout.strip().splitlines()[-1])
except Exception:
    print(pr.stdout[-600:], pr.stderr[-900:]); o = {"errs": ["?"], "net": [], "acc": [], "bk": [], "upd": [], "posts": [], "low": {"?": 1}, "ph1": {}, "ph2": {}, "ph3": {}, "ph4": {}}
srv.shutdown()
net = dict((a, b) for a, b in o["net"])
res.append(ok(net.get("الكابل") == "192.168.1.25" and any(k.startswith("الوايفاي") and v == "192.168.1.40" for k, v in net.items())
              and o.get("netClosed") and o.get("netOpen"), f"الاتصال: سطر لكل منفذ بعنوانه، والضغط يفتح خصائصه ← {o['net']}"))
res.append(ok("لون الواجهة والوضع" in o["acc"] and "تغيير كلمة المرور" in o["acc"] and o.get("color") == "green" and "أخضر" in (o.get("accVal") or ""),
              f"حسابي: أسطر، واختيار اللون من داخل السطر يعمل والقيمة تتحدث ← «{o.get('accVal')}»"))
res.append(ok(o["bk"] == [False, False, True] and o["upd"] and o["upd"][0][1], "النسخ الاحتياطي 3 أسطر و«الحالة» مفتوحة، والتحديث سطر مفتوح"))
res.append(ok(o["posts"] == [{"on": True}] and o.get("sw") == "none", "مفتاح «وضع بدون إنترنت» شكل مفتاح، ويرسل الطلب نفسه"))
res.append(ok(not o["low"], f"تباين الأسطر ≥ 4.5 في الألوان الأربعة بالوضعين (الناقص: {o['low']})"))
res.append(ok(o["ph1"] == {"list": True, "main": False} and o["ph2"].get("main") and not o["ph2"].get("list") and o["ph2"].get("back")
              and o["ph2"].get("rows", 0) >= 2 and o["ph2"].get("noX") and o["ph3"] == {"list": True, "main": False} and o["ph4"] == {"main": True, "list": False},
              f"الهاتف 390×844: القائمة ← القسم مع «رجوع» ← القائمة، والرابط المباشر يفتح القسم، بلا تمرير أفقي ← {o['ph2']}"))
res.append(ok(not o["errs"], f"بلا أخطاء في الصفحة {o['errs'][:3]}"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
