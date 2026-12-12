"""البند 104: صندوق «القرص المختار — غير موصول» في النسخ الاحتياطي لا يبقى أحمر بعد إلغاء النسخ.
قال صاحب المشروع: أخرجتُ قرص النسخ ولا أريد النسخ الآن، فلماذا تبقى الرسالة؟ وكيف ألغي؟
المطلوب: غير موصول ليس خطأً. أصفر مع زر «إلغاء النسخ الاحتياطي» إن كان النسخ مفعّلاً، ورمادي مع «إزالة اختيار هذا القرص» إن كان ملغى."""
import json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from werkzeug.security import generate_password_hash
from homenas import create_app
from homenas.core import connect, Paths

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
bk = js[js.index("  async backup(sc) {"):]
bk = bk[:bk.index("\n  // البند 9: المعالج")] if "\n  // البند 9: المعالج" in bk else bk[:20000]

# 1) نصياً
i0, i1 = bk.find("const chosenBox"), bk.find("dests.innerHTML = chosenBox")
res.append(ok(i0 >= 0 and i1 > i0 and "'err'" not in bk[i0:i1], "صندوق القرص المختار لا يستعمل الأحمر (err) أبداً"))
res.append(ok('data-b="cancel2"' in bk and 'data-b="forget"' in bk and "const askCancel" in bk and "const forgetTarget" in bk,
              "زر الإلغاء داخل الصندوق وزر «إزالة اختيار هذا القرص» ودالتان مشتركتان"))
res.append(ok(bk.count("askCancel") >= 3, "زر الخطوة ٣ وزر الصندوق يستعملان دالة الإلغاء نفسها"))

# 2) الخادم: الإزالة بالطلب الموجود أصلاً
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('baba',?,1,'x')", (generate_password_hash("p"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]


def setting(k, v):
    db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, v)); db.commit()


def usb_state(enabled=True, canceled=False):
    setting("backup_target", "/media/gone"); setting("backup_usb_uuid", "UUID-VENTOY"); setting("backup_usb_label", "فلاشة USB · Ventoy")
    setting("backup_enabled", "1" if enabled else "0"); setting("backup_canceled", "1" if canceled else None)


usb_state()
r = c.get("/api/backup").get_json()
res.append(ok(r["settings"]["usb_uuid"] == "UUID-VENTOY" and not r["target"]["connected"], "الحالة الأولى: قرص USB مختار وغير موصول والنسخ مفعّل"))
r = c.post("/api/backup/settings", json={"target": ""}); j = c.get("/api/backup").get_json()["settings"]
res.append(ok(r.status_code == 200 and not j["target"] and not j["usb_uuid"] and not j["usb_label"], "target فارغ يزيل القرص المختار كله (المسار والمعرّف والاسم)"))

# 3) Chromium
node = shutil.which("node")
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحصت الواجهة نصاً فقط)"))
    print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
import logging; logging.getLogger("werkzeug").setLevel(logging.ERROR)
from werkzeug.serving import make_server
srv = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=srv.serve_forever, daemon=True).start()
CONN = T / "bk"; CONN.mkdir(); (CONN / ".homenas-backup").write_text("x")
pjs = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const o = { errs: [] };
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  const p = await ctx.newPage(); p.on('pageerror', (e) => o.errs.push(String(e)));
  await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle');
  const open = () => p.evaluate(() => import('/static/js/core.js').then((m) => m.openApp('control', { section: 'backup' })));
  const openRows = async () => { for (const r of await p.$$('.ios-row')) { if (!(await r.evaluate((e) => e.classList.contains('ios-open')))) await r.click(); } await p.waitForTimeout(300); };
  const box = async () => { await p.waitForSelector('.bk-dests .alert, .bk-dests .badge, .bk-dests button', { state: 'attached', timeout: 8000 }).catch(() => {}); await p.waitForTimeout(500); await openRows();
    return p.evaluate(() => { const d = document.querySelector('.bk-dests'); const a = d && (d.querySelector('.bk-off') || d.querySelector('.alert'));
      return { off: !!(d && d.querySelector('.bk-off')), cls: a ? a.className : '', txt: a ? a.textContent.replace(/\s+/g, ' ').trim() : '', cancel2: !!(d && d.querySelector('[data-b=cancel2]')), forget: !!(d && d.querySelector('[data-b=forget]')),
        errAny: !!document.querySelector('.cp .alert.err'), state: (document.querySelector('.bk-state') || {}).textContent || '' }; }); };
  const confirmYes = async () => { await p.waitForSelector('.modal-f button.danger, .modal-f button.primary'); await p.click('.modal-f button.danger, .modal-f button.primary'); await p.waitForTimeout(1200); };
  await open(); o.a = await box();                                    // مفعّل وغير موصول
  await p.click('.bk-dests [data-b=cancel2]'); await confirmYes(); o.b = await box();   // بعد الإلغاء من الصندوق
  await p.click('.bk-dests [data-b=forget]'); await confirmYes(); o.c = await box();    // بعد إزالة الاختيار
  await b.close(); console.log(JSON.stringify(o));
})().catch((e) => { console.log(JSON.stringify({ fatal: String(e) })); process.exit(0); });
"""
env = lambda: {**os.environ, "T_COOKIE": c.get_cookie("session").value, "T_URL": f"http://127.0.0.1:{srv.server_port}/"}
usb_state()
pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=240, env=env())
try:
    o = json.loads(pr.stdout.strip().splitlines()[-1])
except Exception:
    o = {"fatal": (pr.stdout + pr.stderr)[-400:]}
res.append(ok("fatal" not in o and not o.get("errs"), f"الواجهة تعمل بلا أخطاء {o.get('fatal') or o.get('errs') or ''}"))
a, b2, c3 = o.get("a", {}), o.get("b", {}), o.get("c", {})
res.append(ok("warn" in a.get("cls", "") and "err" not in a.get("cls", "") and "غير موصول" in a.get("txt", "") and "Ventoy" in a.get("txt", ""),
              f"مفعّل وغير موصول: صندوق أصفر باسم القرص ({a.get('cls')})"))
res.append(ok(a.get("cancel2") and not a.get("forget") and not a.get("errAny"), "فيه زر «إلغاء النسخ الاحتياطي» ولا شيء أحمر في القسم"))
res.append(ok("warn" not in b2.get("cls", "") and "err" not in b2.get("cls", "") and "القرص المختار سابقاً" in b2.get("txt", "") and "ملغى" in b2.get("txt", ""),
              f"بعد الإلغاء من الصندوق: رمادي «المختار سابقاً… (ملغى)» ({b2.get('txt', '')[:60]})"))
res.append(ok(b2.get("forget") and not b2.get("cancel2") and not b2.get("errAny") and "ملغى" in b2.get("state", ""), "ويظهر «إزالة اختيار هذا القرص» والحالة «ملغى» ولا أحمر"))
st = c.get("/api/backup").get_json()["settings"]
res.append(ok(not st["target"] and not st["usb_uuid"] and not st["enabled"] and st["canceled"], "بعد الإزالة: لا قرص مختار، والنسخ ما زال ملغى"))
res.append(ok(not c3.get("off") and not c3.get("errAny"), "ولا صندوق «غير موصول» بعد الإزالة"))

# قرص موصول: كما كان تماماً (بلا زر إلغاء في الصندوق)
setting("backup_target", str(CONN)); setting("backup_usb_uuid", None); setting("backup_usb_label", None); setting("backup_enabled", "1"); setting("backup_canceled", None)
pr = subprocess.run([node, "-e", pjs.replace("await p.click('.bk-dests [data-b=cancel2]'); await confirmYes(); o.b = await box();", "")
                     .replace("await p.click('.bk-dests [data-b=forget]'); await confirmYes(); o.c = await box();", "")],
                    capture_output=True, text=True, timeout=240, env=env())
try:
    o2 = json.loads(pr.stdout.strip().splitlines()[-1])
except Exception:
    o2 = {"fatal": (pr.stdout + pr.stderr)[-400:]}
a2 = o2.get("a", {})
res.append(ok("fatal" not in o2 and "القرص المختار" in a2.get("txt", "") and "warn" not in a2.get("cls", "") and "err" not in a2.get("cls", "") and not a2.get("cancel2"),
              f"قرص موصول: صندوق عادي بلا تحذير ولا أزرار ({a2.get('txt', '')[:50]})"))
srv.shutdown()
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
