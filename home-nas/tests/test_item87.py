"""البند 87: «عن الجهاز» في التلفاز: رمز QR يصوّره الهاتف فتُفتح لوحة التحكم فوراً (بلا معرفة العنوان)."""
import json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 8082, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for n, adm, role, pin in (("baba", 1, "adult", "1234"), ("sara", 0, "kid", None)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,tv_pin,created_at) VALUES (?,?,?,?,?,'x')",
               (n, generate_password_hash("p"), adm, role, generate_password_hash(pin) if pin else None))
db.commit()
def tv(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["tv_uid"] = uid
    return c
baba, sara = tv(1), tv(2)
a = baba.get("/api/tv/admin/about").get_json()
from homenas.system import local_ips
urls = a.get("urls") or []
res.append(ok(isinstance(urls, list) and all(u.startswith("http://") and u.endswith(":8082") for u in urls)
              and (not local_ips() or urls[0] == f"http://{local_ips()[0]}:8082"),
              f"«عن الجهاز» يعطي رابط لوحة التحكم مع المنفذ، والعنوان الرقمي أولاً ← {urls[:2]}"))
res.append(ok(sara.get("/api/tv/admin/about").status_code == 403, "للمدير فقط (كما كان)"))

node = shutil.which("node")
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص السيرفر فقط)"))
else:
    from werkzeug.serving import make_server
    import homenas.system as hs
    hs.local_ips = lambda: ["192.168.1.50"]      # عنوان ثابت للتجربة
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.route(/\/static\/js\/tv\.js/, async (route) => {
    const r = await route.fetch(); const body = (await r.text()).replace(/async function aboutScreen\(/, (m) => `window.aboutScreen = aboutScreen; ${m}`);
    route.fulfill({ response: r, body });
  });
  await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle'); await p.waitForTimeout(1500);
  await p.evaluate(() => aboutScreen()); await p.waitForTimeout(1500);
  const out = await p.evaluate(() => { const q = document.querySelector('.about-qr'); const s = q?.querySelector('svg'); const r = s?.getBoundingClientRect();
    return { url: q?.querySelector('.ltr')?.textContent, svg: !!s, w: r ? Math.round(r.width) : 0, cells: s ? s.querySelectorAll('path,rect').length : 0 }; });
  out.errs = errs; console.log(JSON.stringify(out)); await b.close();
})();
"""
    out = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=120,
                         env={**os.environ, "T_URL": f"http://127.0.0.1:{srv.server_port}/tv", "T_COOKIE": baba.get_cookie("session").value})
    srv.shutdown()
    try:
        r = json.loads(out.stdout.strip().splitlines()[-1])
    except Exception:
        r = {"error": (out.stderr or out.stdout)[-400:]}
    res.append(ok(r.get("url") == "http://192.168.1.50:8082" and r.get("svg") and r.get("w", 0) >= 120 and r.get("cells", 0) > 0,
                  f"في التلفاز: رمز QR كبير للرابط ← {r.get('url')}، {r.get('w')}px {r.get('error', '')}"))
    res.append(ok("errs" in r and not r["errs"], f"بلا أخطاء في الصفحة ← {r.get('errs', r.get('error'))}"))
tr = (APP / "static/js/i18n-tv.js").read_text(encoding="utf-8")
res.append(ok('"افتح لوحة التحكم من هاتفك":' in tr, "مترجم"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
