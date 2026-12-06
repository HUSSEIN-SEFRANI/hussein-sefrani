"""البند 93: ترتيب لوحة التحكم وشكلها الجديد: 12 قسماً في مجموعات، والروابط القديمة تعمل، وغير المدير يرى ما يحق له فقط،
ولون الواجهة (عنب/أزرق/أحمر/أخضر) والوضع (تلقائي/فاتح/داكن) لكل مستخدم، و«نظرة عامة» الجديدة بلا أخطاء، والتباين مقبول."""
import json, os, re, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
from werkzeug.security import generate_password_hash
from homenas import create_app
from homenas.core import Paths, connect

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
css = (APP / "static/css/desktop.css").read_text(encoding="utf-8")

# 1) الأقسام الـ12 بالترتيب، والمجموعات
m = re.search(r"const SECTIONS = (\[.*?\n\]);", js, re.S)
g = re.search(r"const SECTION_GROUPS = (\[.*?\]);", js)
o = re.search(r"const OLD_SECTIONS = (\{.*?\});", js)
out = subprocess.run(["node", "-e", f"console.log(JSON.stringify([{m.group(1)},{g.group(1)},{o.group(1)}]))"], capture_output=True, text=True)
S, G, OLD = json.loads(out.stdout)
ids = [s["id"] for s in S]
res.append(ok(ids == ["overview", "system", "net", "storage", "hw", "tv", "people", "security", "share", "addons", "backup", "support"]
              and [s["label"] for s in S] == ["نظرة عامة", "النظام", "الشبكة", "التخزين", "الأجهزة والملحقات", "التلفاز والشاشة والصوت", "المستخدمون",
                                              "الأمان والخصوصية", "الملفات والمشاركة", "التطبيقات", "النسخ الاحتياطي", "الدعم"],
              "12 قسماً بالترتيب (00 نظرة عامة … 11 الدعم)"))
res.append(ok(G == [["", "overview"], ["الجهاز", "system net storage hw"], ["العائلة", "tv people share backup"], ["المزيد", "security addons support"]]
              and sorted(" ".join(x[1] for x in G).split()) == sorted(ids), "المجموعات: نظرة عامة وحدها، الجهاز، العائلة، المزيد (كل قسم في مجموعة واحدة)"))
cols = [s["color"] for s in S]
res.append(ok(all(s.get("icon") and s.get("color") for s in S) and len(set(cols)) == 12, "لكل قسم أيقونة ولون ثابت مختلف"))
tabs = {t["id"]: s["id"] for s in S for t in s.get("tabs", [])}
cp = set(re.findall(r"^  (?:async )?(\w+)\(sc", js, re.M))
need = set(tabs) | {s["id"] for s in S if not s.get("tabs")}
res.append(ok(need <= cp, f"لكل قسم وتبويب دالة عرض (الناقص: {sorted(need - cp)})"))
# 2) كل اسم قديم يصل إلى قسم/تبويب موجود (الاسم نفسه تبويب، أو في OLD_SECTIONS)
OLD_IDS = ["overview", "general", "account", "users", "files", "folders", "photos", "phone", "backup", "tv", "hostname", "network", "remote",
           "support", "activation", "transfer", "storage", "cpu", "device", "addons", "logs", "devinfo", "ram", "board", "netaddr", "bt", "hwdiag"]
WANT = {"general": ("system", "general"), "account": ("people", "account"), "users": ("people", "users"), "files": ("share", "folders"),
        "folders": ("share", "folders"), "photos": ("share", "photos"), "phone": ("backup", "phone"), "backup": ("backup", "backup"),
        "hostname": ("system", "hostname"), "network": ("share", "network"), "remote": ("net", "remote"), "support": ("support", "support"),
        "activation": ("system", "activation"), "transfer": ("backup", "transfer"), "storage": ("storage", None), "cpu": ("hw", "cpu"),
        "device": ("net", "netaddr"), "devinfo": ("hw", "cpu"), "logs": ("support", "logs"), "addons": ("addons", None), "tv": ("tv", None),
        "overview": ("overview", None), "ram": ("hw", "ram"), "board": ("hw", "board"), "netaddr": ("net", "netaddr"), "bt": ("hw", "bt"), "hwdiag": ("hw", "hwdiag")}
def resolve(i):
    t = OLD.get(i, i)
    return (tabs.get(t, t), t if t in tabs else None)
bad = [i for i in OLD_IDS if resolve(i) != WANT[i]]
res.append(ok(not bad, f"كل الأسماء القديمة ({len(OLD_IDS)}) تفتح القسم والتبويب الصحيح نصاً (الخطأ: {bad})"))
ready_go = re.search(r"const READY_GO = (\{.*?\});", js, re.S).group(1)
rg = json.loads(subprocess.run(["node", "-e", f"console.log(JSON.stringify({ready_go}))"], capture_output=True, text=True).stdout)
res.append(ok(all(resolve(v)[0] in ids for v in rg.values()) and rg["update"] == "update" and rg["offline"] == "privacy",
              "روابط «فتح» في فحص الجاهزية (READY_GO) تصل إلى أقسام موجودة"))
# 3) لا مسارات قديمة في النصوص
old_paths = ["«الشبكة والأجهزة»", "لوحة التحكم ← عام", "لوحة التحكم ← وضع التلفاز", "لوحة التحكم ← التصدير والاستيراد", "(قسم الجهاز)"]
files = ["homenas/readiness.py", "homenas/hwdb.py", "homenas/transfer.py", "homenas/stars.py", "homenas/kids.py", "static/js/tv.js",
         "static/js/apps/system.js", "static/js/apps/device.js", "static/js/apps/stars.js", "static/js/apps/family.js", "static/js/apps/cameras.js",
         "static/docs/guide-ar.html", "templates/setup.html"]
left = [(f, p) for f in files for p in old_paths if p in (APP / f).read_text(encoding="utf-8")]
res.append(ok(not left, f"لا تذكر النصوص المسارات القديمة (الباقي: {left})"))
guide = (APP / "static/docs/guide-ar.html").read_text(encoding="utf-8")
res.append(ok("لوحة التحكم ← النظام ← التحديث" in guide and "لوحة التحكم ← الدعم ← سجل النشاط" in guide, "دليل الاستخدام بأسماء الأقسام الجديدة"))

# 4) السمات في CSS: 4 ألوان والداكن (data-color وdata-mode على <html>)، والأحمر قرمزي لا لون الخطأ
res.append(ok(all(f":root[data-color={c}]" in css for c in ("blue", "red", "green")) and ":root[data-mode=dark]" in css
              and ":root:not([data-mode=light])" in css and "--acc: #be123c" in css, "CSS: الألوان الأربعة والداكن والتلقائي، والأحمر #be123c"))
res.append(ok('data-color="{{' in (APP / "templates/desktop.html").read_text(encoding="utf-8"), "desktop.html يكتب اللون والوضع قبل الرسم (بلا وميض)"))
res.append(ok("cairo-ar.woff2" in css and ".cp {" in css and "http" not in re.sub(r"/\*.*?\*/", "", css, flags=re.S).split("البند 93")[0][-50:], "خط Cairo محلي في لوحة التحكم"))

# 5) حفظ اللون والوضع لكل مستخدم
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm in (("baba", 1), ("sara", 0)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES (?,?,?,'x')", (n, generate_password_hash("p"), adm))
db.execute("INSERT INTO logs(ts,username,action,detail) VALUES ('2026-12-06 10:00:00','baba','تسجيل دخول','')")
db.commit()


def login(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c


baba, sara = login(1), login(2)
t0 = baba.get("/api/me/look").get_json()["theme"]
r1 = baba.post("/api/me/theme", json={"color": "blue"}).get_json()
r2 = baba.post("/api/me/theme", json={"mode": "dark"}).get_json()
r3 = sara.post("/api/me/theme", json={"color": "green", "mode": "light"}).get_json()
res.append(ok(t0 == {"color": "grape", "mode": "auto"} and r1["theme"] == {"color": "blue", "mode": "auto"} and r2["theme"] == {"color": "blue", "mode": "dark"}
              and r3["theme"] == {"color": "green", "mode": "light"} and baba.get("/api/me/look").get_json()["theme"] == {"color": "blue", "mode": "dark"},
              "الافتراضي عنب/تلقائي، وكل مستخدم يحفظ لونه ووضعه وحده (ما لم يُرسل يبقى)"))
res.append(ok(baba.post("/api/me/theme", json={"color": "pink"}).status_code == 400 and baba.post("/api/me/theme", json={"mode": "x"}).status_code == 400
              and app.test_client().post("/api/me/theme", json={"color": "red"}).status_code in (401, 302), "قيمة غير معروفة ← 400، وبلا دخول ← مرفوض"))
page = baba.get("/").get_data(as_text=True)
res.append(ok('data-color="blue" data-mode="dark"' in page and 'data-color="green" data-mode="light"' in sara.get("/").get_data(as_text=True),
              "الصفحة تُرسل بلون كل مستخدم ووضعه على <html>"))
u = baba.get("/api/admin/storage/usage-last")
res.append(ok(u.status_code == 200 and u.get_json()["usage"] is None and not u.get_json()["running"] and sara.get("/api/admin/storage/usage-last").status_code == 403,
              "«مساحة كل فرد» تقرأ آخر حساب فقط ولا تبدأ حساباً (والمدير وحده)"))
baba.post("/api/me/theme", json={"color": "grape", "mode": "auto"})

# 6) Chromium: الروابط القديمة، وغير المدير، و«نظرة عامة» بلا أخطاء، والسمات الخمس والتباين
node = shutil.which("node")
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحصت الواجهة نصاً فقط)"))
else:
    import logging; logging.getLogger('werkzeug').setLevel(logging.ERROR)
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    pjs = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const o = { links: {}, themes: {}, errs: [] };
  const page = async (cookie, w = 1280) => {
    const ctx = await b.newContext({ viewport: { width: w, height: 860 }, deviceScaleFactor: 1 });
    await ctx.addCookies([{ name: 'session', value: cookie, domain: '127.0.0.1', path: '/' }]);
    const p = await ctx.newPage();
    p.on('pageerror', (e) => o.errs.push(String(e)));
    await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle');
    return p;
  };
  const open = (p, s) => p.evaluate((s) => import('/static/js/core.js').then((m) => m.openApp('control', { section: s })), s);
  const where = (p) => p.evaluate(() => { const w = [...document.querySelectorAll('.win')].pop();
    const a = w.querySelector('.side-item.active'), t = w.querySelector('.scroll > .cp-tabs .on');
    return [a && a.dataset.s, t ? t.dataset.t : null]; });
  // المدير: كل الأسماء القديمة
  const p = await page(process.env.T_ADMIN);
  await open(p, 'overview'); await p.waitForSelector('.ov-hero'); await p.waitForTimeout(800);
  o.ov = await p.evaluate(() => ({ hero: !!document.querySelector('.ov-hero h1'), qa: document.querySelectorAll('.ov-qa button').length,
    gauges: document.querySelectorAll('.ov-g').length, ready: !!document.querySelector('.ov2 .ready-card'), recent: document.querySelectorAll('.ov-recent .ev').length,
    groups: [...document.querySelectorAll('.side-group')].map((x) => x.textContent), items: document.querySelectorAll('.side-item').length,
    icons: [...document.querySelectorAll('.side-item .cp-ic')].length, font: getComputedStyle(document.querySelector('.cp')).fontFamily }));
  for (const s of JSON.parse(process.env.T_OLD)) { await open(p, s); await p.waitForTimeout(120); o.links[s] = await where(p); }
  // البحث يجد قسماً من كلمة في تبويب
  await open(p, 'overview'); await p.fill('.side-search input', 'سامبا'); await p.waitForTimeout(100);
  o.search = await p.evaluate(() => [...document.querySelectorAll('.side-item')].filter((b) => !b.hidden).map((b) => b.dataset.s));
  await p.fill('.side-search input', '');
  // السمات: --accent والخلفية، والتباين
  const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number).slice(0, 3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
    return 0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]; };
  for (const [c, md] of [['grape', 'light'], ['blue', 'light'], ['red', 'light'], ['green', 'light'], ['grape', 'dark'], ['blue', 'dark'], ['red', 'dark'], ['green', 'dark']]) {
    const v = await p.evaluate(([c, md]) => {
      const h = document.documentElement; h.dataset.color = c; h.dataset.mode = md;
      const probe = (prop, val) => { const d = document.createElement('div'); d.style[prop] = val; document.body.appendChild(d); const r = getComputedStyle(d)[prop]; d.remove(); return r; };
      return { accent: getComputedStyle(h).getPropertyValue('--accent').trim(), fill: probe('backgroundColor', 'var(--accent)'),
        ink: probe('color', 'var(--accent-ink)'), surface: probe('backgroundColor', 'var(--surface)'), bg: probe('backgroundColor', 'var(--bg)'),
        text: probe('color', 'var(--text)'), muted: probe('color', 'var(--muted)'), soft: probe('backgroundColor', 'var(--accent-soft)') };
    }, [c, md]);
    const cr = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
    o.themes[c + '-' + md] = { accent: v.accent, bg: v.bg, white: cr('rgb(255,255,255)', v.fill), ink: cr(v.ink, v.surface), inkSoft: cr(v.ink, v.soft),
      text: cr(v.text, v.bg), muted: cr(v.muted, v.surface), mutedBg: cr(v.muted, v.bg) };
  }
  // غير المدير
  const q = await page(process.env.T_USER);
  await open(q, 'device'); await q.waitForTimeout(500);
  o.user = await q.evaluate(() => ({ items: [...document.querySelectorAll('.side-item')].map((b) => [b.dataset.s, b.textContent.trim()]), at: document.querySelector('.side-item.active').dataset.s }));
  // الهاتف: «نظرة عامة» بلا تمرير أفقي
  const ph = await page(process.env.T_ADMIN, 390);
  await open(ph, 'overview'); await ph.waitForSelector('.ov-hero'); await ph.waitForTimeout(500);
  o.phone = await ph.evaluate(() => { const s = document.querySelector('.cp .scroll'); return s.scrollWidth <= s.clientWidth + 1; });
  console.log(JSON.stringify(o)); await b.close();
})();
"""
    pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=240,
                        env={**os.environ, "T_ADMIN": baba.get_cookie("session").value, "T_USER": sara.get_cookie("session").value,
                             "T_URL": f"http://127.0.0.1:{srv.server_port}/", "T_OLD": json.dumps(OLD_IDS)})
    try:
        o = json.loads(pr.stdout.strip().splitlines()[-1])
    except Exception:
        print(pr.stdout[-600:], pr.stderr[-900:]); o = {"links": {}, "themes": {}, "errs": ["?"], "ov": {}, "user": {"items": []}}
    srv.shutdown()
    ov = o.get("ov", {})
    res.append(ok(ov.get("hero") and ov.get("qa", 0) >= 3 and ov.get("gauges", 0) >= 3 and ov.get("ready") and ov.get("recent", 0) >= 1
                  and ov.get("groups") == ["الجهاز", "العائلة", "المزيد"] and ov.get("items") == 12 and ov.get("icons") == 12 and "Cairo" in ov.get("font", ""),
                  f"Chromium: «نظرة عامة» (الشريط، {ov.get('qa')} أزرار، {ov.get('gauges')} دوائر، فحص الجاهزية، آخر النشاطات) و12 قسماً بأيقونات في 3 مجموعات بخط Cairo"))
    wrong = {s: v for s, v in o["links"].items() if tuple(v) != WANT[s]}
    res.append(ok(len(o["links"]) == len(OLD_IDS) and not wrong, f"Chromium: openApp('control', {{section}}) لكل الأسماء القديمة يفتح القسم والتبويب الصحيح (الخطأ: {wrong})"))
    res.append(ok(o.get("search") == ["share"], f"Chromium: البحث «سامبا» يجد «الملفات والمشاركة» ← {o.get('search')}"))
    us = o["user"]
    res.append(ok([x[0] for x in us["items"]] == ["people", "share", "backup"] and [x[1] for x in us["items"]] == ["حسابي", "قرص الشبكة والتلفاز الذكي", "ربط الهاتف"]
                  and us.get("at") == "people", f"Chromium: غير المدير يرى حسابي وقرص الشبكة وربط الهاتف فقط، والرابط القديم يفتح «حسابي» ← {us['items']}"))
    th = o["themes"]
    acc = {k: v["accent"] for k, v in th.items()}
    res.append(ok(len({acc[k] for k in ("grape-light", "blue-light", "red-light", "green-light")}) == 4
                  and th["grape-light"]["bg"] != th["grape-dark"]["bg"] and len({v["bg"] for v in th.values()}) >= 5,
                  f"Chromium: الألوان الأربعة تغيّر --accent، والداكن يغيّر الخلفية ({acc})"))
    low = {k: {m: round(x, 2) for m, x in v.items() if isinstance(x, float) and x < 4.5} for k, v in th.items()}
    low = {k: v for k, v in low.items() if v}
    res.append(ok(not low, f"Chromium: التباين ≥ 4.5 في السمات الثماني (نص أبيض على الأزرار، ولون السمة والنص والرمادي على الخلفيات) — الناقص: {low}"))
    res.append(ok(o.get("phone") and not o["errs"], f"Chromium: على الهاتف بلا تمرير أفقي، وبلا أخطاء في الصفحة {o['errs'][:3]}"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
