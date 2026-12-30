"""البند 152: «ماذا يشغل المساحة؟»: تفصيل «النظام والبرامج»، وزر «تنظيف الملفات غير الضرورية»، وأحجام النظام في تقرير الدعم."""
import json, os, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
T = Path(tempfile.mkdtemp())
ROOT = T / "root"; DATA = ROOT / "srv/homenas/data"
os.environ.update(HSEF_EXTRAS_FAKE="1", HSEF_SYSROOT=str(ROOT), HSEF_DATA_DIR=str(DATA), HSEF_JOURNAL_KEEP=str(1000),
                  HSEF_UPD_PKG=str(ROOT / "var/lib/homenas/update-pkg.tar.gz"))
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, storage
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

OLD = time.time() - 3 * 86400
def put(p, n=4096, old=False):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b"x" * n)
    if old: os.utime(p, (OLD, OLD))
    return p

# ---- جذر وهمي
keep = {}
keep["homes"] = put(DATA / "homes/baba/Photos/a.jpg", old=True)
keep["shares"] = put(DATA / "shares/Movies/m.mkv", old=True)
keep["recycle"] = put(DATA / "homes/baba/#recycle/z.zip", old=True)
keep["share_recycle"] = put(DATA / "shares/#recycle/z.zip", old=True)
keep["prev"] = put(ROOT / "opt/homenas/app.prev/homenas/__init__.py", old=True)
keep["app"] = put(ROOT / "opt/homenas/app/homenas/__init__.py", old=True)
keep["db"] = put(DATA / "@system/nas.db", old=True)
keep["cfg"] = put(DATA / "@system/config.json", old=True)
keep["addon"] = put(DATA / "@system/tmp/addon-abc/x.bin", old=True)
keep["backup"] = put(DATA / "@system/backup/b.tar", old=True)
keep["tvdata"] = put(DATA / "@system/cache/tv-video/ab/x.mp4", old=True)
keep["cookies"] = put(ROOT / "var/lib/hseftv/chromium/Default/Cookies", old=True)
keep["syslog"] = put(ROOT / "var/log/syslog", old=True)
keep["new_tmp"] = put(ROOT / "tmp/recent.txt")
keep["new_part"] = put(DATA / "@system/cache/now.part")
openf = put(ROOT / "tmp/opened.bin", old=True); fh = open(openf, "rb"); keep["open"] = openf
outside = T / "outside"; keep["outside"] = put(outside / "secret.txt", old=True)
os.symlink(keep["homes"], ROOT / "tmp/linkfile")
os.symlink(DATA / "homes", ROOT / "tmp/linkdir")
os.symlink(outside, ROOT / "var/cache/apt/archives-link") if (ROOT / "var/cache/apt").mkdir(parents=True, exist_ok=True) is None else None
(ROOT / "var/lib/hseftv/chromium/Default").mkdir(parents=True, exist_ok=True)
os.symlink(DATA / "homes", ROOT / "var/lib/hseftv/chromium/Default/GPUCache")
gone = [put(ROOT / "var/cache/apt/archives/a.deb", 5000), put(ROOT / "var/cache/apt/archives/b.deb", 3000),
        put(ROOT / "var/log/syslog.1", 2000), put(ROOT / "var/log/auth.log.2.gz", 1000),
        put(ROOT / "tmp/old.txt", old=True), put(ROOT / "var/tmp/old2.txt", old=True),
        put(DATA / "@system/tmp/up.tar.gz", old=True), put(DATA / "@system/cache/x.part", old=True), put(DATA / "@system/cache/y.tmp", old=True),
        put(ROOT / "var/crash/a.crash", 700), put(ROOT / "var/lib/systemd/coredump/core.1", 800),
        put(ROOT / "var/lib/hseftv/chromium/Default/Cache/c1", 6000), put(ROOT / "var/lib/hseftv/chromium/Default/Code Cache/js/c2", 3000),
        put(ROOT / "var/lib/homenas/update-pkg.tar.gz", 9000, old=True)]
HELPER = [sys.executable, str(APP / "appliance/hsef-extras")]
def run(*a): return subprocess.run([*HELPER, *a], capture_output=True, text=True)
def tree(): return sorted(str(p) for p in ROOT.rglob("*") if p.is_file() or p.is_symlink())

# (أ) المعاينة تعدّ ولا تحذف
before = tree()
r = run("system-clean", "--dry-run"); pre = json.loads(r.stdout)
by = {x["id"]: x for x in pre["items"]}
res.append(ok(r.returncode == 0 and tree() == before and not pre["apply"], "المعاينة لا تحذف شيئاً"))
want = 5000 + 3000
res.append(ok(by["apt"]["bytes"] >= want - 1000 and by["tmp"]["bytes"] > 0 and by["crash"]["bytes"] > 0 and by["chromium"]["bytes"] > 0 and pre["total"] == sum(x["bytes"] for x in pre["items"]),
              f"المعاينة تعدّ كل بند ({ {k: v['bytes'] for k, v in by.items()} })"))
# (ب) التنفيذ
r = run("system-clean", "--apply"); done = json.loads(r.stdout)
res.append(ok(r.returncode == 0 and done["apply"] and done["total"] > 0, f"التنفيذ يعطي ما تحرّر ({done['total']})"))
res.append(ok(all(not g.exists() for g in gone), "حُذفت كل القائمة البيضاء (apt، سجلات مدوَّرة، مؤقتات قديمة، أعطال، كاش كروميوم، حزمة تحديث قديمة)"))
for k, f in keep.items():
    res.append(ok(f.exists(), f"لم يُمس: {k}"))
res.append(ok((ROOT / "var/lib/hseftv/chromium/Default/Cookies").exists() and (ROOT / "var/lib/hseftv/chromium/Default/Code Cache").exists() is not None, "إعدادات كروميوم وتسجيل الدخول باقية"))
# (ج) الروابط الرمزية لا تُتبع
res.append(ok(os.path.islink(ROOT / "tmp/linkfile") and os.path.islink(ROOT / "tmp/linkdir") and keep["homes"].exists() and keep["outside"].exists(),
              "الروابط الرمزية (إلى homes أو خارج المسموح) لا تُتبع ولا تُحذف"))
res.append(ok((DATA / "homes/baba/Photos/a.jpg").exists() and os.path.islink(ROOT / "var/lib/hseftv/chromium/Default/GPUCache"), "GPUCache رابط إلى homes لا يُفرَّغ"))
# شاشة التلفاز تعمل ← كاش كروميوم لا يُلمس
c3 = put(ROOT / "var/lib/hseftv/chromium/Default/Cache/c3", 100)
r = run("system-clean", "--apply") if False else subprocess.run([*HELPER, "system-clean", "--apply"], capture_output=True, text=True, env={**os.environ, "HSEF_TV_BUSY": "1"})
d2 = {x["id"]: x for x in json.loads(r.stdout)["items"]}
res.append(ok(c3.exists() and d2["chromium"]["skipped"] == "tv-running", "الشاشة تعمل ← كاش كروميوم لا يُلمس"))
fh.close()
# قياس الأجزاء
r = run("system-usage"); su = json.loads(r.stdout)
ids = {x["id"] for x in su["parts"]}
res.append(ok(r.returncode == 0 and su["same_fs"] and {"usr", "logs", "apt", "updates", "chromium", "tmp", "db", "faces", "other"} <= ids, f"قياس الأجزاء ({sorted(ids)})"))
sz = {x["id"]: x["size"] for x in su["parts"]}
res.append(ok(sz["db"] >= 4096 and sz["updates"] >= 8192, "قاعدة البيانات والتحديثات (app وapp.prev) مقيسة"))
res.append(ok(sz["other"] < 20_000_000, "«أخرى» لا تشمل مجلد بيانات العائلة (homes وshares)"))
big = put(DATA / "homes/baba/big.bin", 3_000_000)
res.append(ok(abs({x["id"]: x["size"] for x in json.loads(run("system-usage").stdout)["parts"]}["other"] - sz["other"]) < 8192, "إضافة ملف كبير في homes لا تغيّر القياس"))

# ---- السيرفر
keep["db"].unlink()   # ملف وهمي للفحص أعلاه؛ التطبيق ينشئ قاعدة حقيقية
cfg = {"secret_key": "t", "data_dir": str(DATA), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('admin',?,1,'x','none')", (generate_password_hash("p"),))
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('sara',?,0,'x','none')", (generate_password_hash("p"),))
for i in range(30):
    db.execute("INSERT INTO logs(ts,username,ip,action,detail) VALUES (?,?,?,?,?)", ("2020-01-01T00:00:%02d" % i, "admin", "", "قديم", "x" * 50))
db.execute("INSERT INTO logs(ts,username,ip,action,detail) VALUES (?,?,?,?,?)", (time.strftime("%Y-%m-%dT%H:%M:%S"), "admin", "", "حديث", ""))
db.commit()
def login(uid):
    c = app.test_client()
    with c.session_transaction() as s:
        s["uid"] = uid; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()[0][-12:]
    return c
c = login(1)
res.append(ok(login(2).post("/api/admin/storage/system-clean", json={"apply": False}).status_code in (401, 403), "غير المدير ممنوع"))
put(ROOT / "var/cache/apt/archives/c.deb", 2048)
r = c.post("/api/admin/storage/system-clean", json={"apply": False}).get_json()
res.append(ok(r["logs"]["count"] == 30 and r["logs"]["bytes"] > 0 and (ROOT / "var/cache/apt/archives/c.deb").exists(), "المعاينة عبر الواجهة: سجل النشاط القديم يُعدّ ولا يُحذف"))
r = c.post("/api/admin/storage/system-clean", json={"apply": True, "logs": False}).get_json()
left = db.execute("SELECT COUNT(*) FROM logs WHERE ts < '2021'").fetchone()[0]
res.append(ok(not (ROOT / "var/cache/apt/archives/c.deb").exists() and left == 30, "التنفيذ بلا علامة السجل لا يمس سجل النشاط"))
r = c.post("/api/admin/storage/system-clean", json={"apply": True, "logs": True}).get_json()
res.append(ok(db.execute("SELECT COUNT(*) FROM logs WHERE ts < '2021'").fetchone()[0] == 0 and db.execute("SELECT COUNT(*) FROM logs WHERE action='حديث'").fetchone()[0] == 1 and r["logs"]["applied"], "علامة السجل: يُحذف الأقدم من سنة ويبقى الحديث"))
last = db.execute("SELECT action, detail FROM logs WHERE action LIKE 'تنظيف الملفات%' ORDER BY id DESC LIMIT 1").fetchone()
res.append(ok(last is not None and "MB" in last["detail"], "سُجّل «تنظيف الملفات غير الضرورية» في سجل النشاط"))
# يرفض أي مسار من العميل: الأمر لا يقبل وسائط
res.append(ok(run("system-clean", "--apply", "/etc").returncode != 0 and run("system-clean", "/etc").returncode != 0, "الأمر الجذري لا يقبل مسارات"))
# القياس عبر السيرفر
storage._sysu["result"] = None
with app.app_context(): storage.start_sysusage()
for _ in range(100):
    if not storage._sysu["running"]: break
    time.sleep(0.1)
sr = storage.sysusage_result(P)
res.append(ok(sr and sr["parts"] and (P.cache / "system-usage.json").exists() and not any(x["id"] == "tmp_data" for x in sr["parts"]), "القياس يُحفظ في cache/system-usage.json (@system/tmp مع المؤقتات)"))
st = c.get("/api/admin/storage").get_json()
res.append(ok(st.get("sysusage") and "sysusage_running" in st, "/api/admin/storage يعطي أجزاء النظام"))

# ---- تقرير الدعم
src = (APP / "appliance/hsef-extras").read_text(encoding="utf-8")
res.append(ok("sys_disk_usage(out)" in src and "du" in src and "--exclude={data}" in src and "[:40]" in src, "تقرير الدعم: أكبر 40 مجلداً بـ du -x مع استثناء مجلد البيانات"))
rep = subprocess.run([*HELPER, "support-report"], capture_output=True, text=True, timeout=120)
res.append(ok(rep.returncode == 0 and "disk-usage" in json.loads(rep.stdout), "support-report يحوي قسم disk-usage"))

# ---- الواجهة
node = shutil.which("node")
okjs = True
for rel in ("static/js/apps/system.js", "static/js/i18n-more4.js"):
    t = T / "x.mjs"; shutil.copy(APP / rel, t)
    if subprocess.run(["node", "--check", str(t)], capture_output=True).returncode: okjs = False
res.append(ok(okjs, "نحو ملفات الواجهة سليم (node --check)"))
tr = (APP / "static/js/i18n-more4.js").read_text(encoding="utf-8")
need = ["🧹 تنظيف الملفات غير الضرورية", "قاعدة بيانات HOME ANAB", "ملفات أُضيفت بعد آخر حساب", "ذاكرة الحزم المؤقتة", "التحديثات والنسخة السابقة", "تقارير الأعطال"]
res.append(ok(all(f'"{k}"' in tr for k in need), "ترجمة en/fr للنصوص الجديدة"))
SHOT = os.environ.get("SHOT_DIR")
if node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0:
    import logging; logging.getLogger("werkzeug").setLevel(logging.ERROR)
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True); threading.Thread(target=srv.serve_forever, daemon=True).start()
    pjs = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const o = { errs: [] };
  for (const lang of ['ar', 'fr']) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 1000 }, deviceScaleFactor: 1 });
    await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
    await ctx.addInitScript((l) => { try { localStorage.setItem('lang', l); } catch (e) {} }, lang);
    const p = await ctx.newPage(); p.on('pageerror', (e) => o.errs.push(String(e)));
    await p.route('**/api/admin/disk-io', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: '{"available":false}' }));
    await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle');
    await p.evaluate(() => import('/static/js/core.js').then((m) => m.openApp('control', { section: 'storage' })));
    await p.waitForSelector('.us-row'); await p.waitForTimeout(1500);
    const rowsel = '.us-row.has:has([data-clean])';
    await p.waitForSelector(rowsel);
    await p.click(rowsel + ' .nm');
    await p.waitForTimeout(400);
    const r = {};
    r.btn = await p.$eval('[data-clean]', (e) => e.textContent.trim());
    r.kids = await p.$$eval(rowsel + ' .us-kid', (x) => x.map((e) => [e.children[0].textContent.trim(), e.children[1].textContent.trim()]));
    r.rowsize = await p.$eval(rowsel + ' .sz', (e) => e.textContent.trim());
    if (process.env.SHOT) { await (await p.$(rowsel)).scrollIntoViewIfNeeded(); await p.screenshot({ path: process.env.SHOT + '/152-' + lang + '-detail.png' }); }
    await p.click('[data-clean]'); await p.waitForSelector('.clean-list');
    r.modal = await p.$eval('.clean-list', (e) => e.innerText);
    r.hasLogs = !!(await p.$('[name=lg]'));
    if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT + '/152-' + lang + '-modal.png' });
    o[lang] = r;
    await ctx.close();
  }
  console.log(JSON.stringify(o)); await b.close();
})();
"""
    db.execute("INSERT INTO logs(ts,username,ip,action,detail) VALUES ('2019-01-01T00:00:00','admin','','قديم','x')"); db.commit()
    put(ROOT / "var/cache/apt/archives/d.deb", 7000); put(ROOT / "var/log/journal/ab/system.journal", 5000)
    for name in ("faces/f.bin", "models/m.bin"): put(DATA / "@system" / name, 50000)
    storage._sysu["result"] = None
    with app.app_context(): storage.start_sysusage()
    for _ in range(100):
        if not storage._sysu["running"]: break
        time.sleep(0.1)
    pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=240,
                        env={**os.environ, "T_COOKIE": c.get_cookie("session").value, "T_URL": f"http://127.0.0.1:{srv.server_port}/", **({"SHOT": SHOT} if SHOT else {})})
    srv.shutdown()
    try:
        o = json.loads(pr.stdout.strip().splitlines()[-1])
    except Exception:
        print(pr.stdout[-500:], pr.stderr[-900:]); o = {"errs": ["?"], "ar": {}, "fr": {}}
    res.append(ok(not o["errs"], f"Chromium بلا أخطاء ({o['errs'][:1]})"))
    ar, fr = o.get("ar", {}), o.get("fr", {})
    names = [k[0] for k in ar.get("kids", [])]
    res.append(ok("قاعدة بيانات HOME ANAB" in names and "ملفات أُضيفت بعد آخر حساب" in names and "ذاكرة الحزم المؤقتة" in names, f"التفصيل يظهر بأجزائه ({names})"))
    def tobytes(t):
        m = re.match(r"([\d.,]+)\s*([KMGT]?i?B|[KMGT]?B|bytes|B)", t.replace("\u202a", "").strip(), re.I)
        if not m: return None
        n = float(m.group(1).replace(",", ""))
        u = m.group(2).upper()
        return n * {"B": 1, "BYTES": 1, "KB": 1e3, "KIB": 1024, "MB": 1e6, "MIB": 1048576, "GB": 1e9, "GIB": 1073741824}.get(u, 1)
    tot = tobytes(ar.get("rowsize", ""))
    sm = sum(tobytes(k[1]) or 0 for k in ar.get("kids", []))
    res.append(ok(tot and abs(sm - tot) / tot < 0.02, f"(و) مجموع الأجزاء يطابق رقم «النظام والبرامج» ({sm:.3g} من {tot:.3g}، فرق التقريب في العرض)"))
    res.append(ok("🧹" in ar.get("btn", "") and ar.get("hasLogs") and "ذاكرة الحزم" in ar.get("modal", ""), "الزر والمربع بالعربية (التأكيد يعدّد البنود وخيار سجل النشاط)"))
    res.append(ok("Clean" in fr.get("btn", "") or "Nettoyer" in fr.get("btn", ""), f"الزر مترجم ({fr.get('btn')})"))
    res.append(ok("Cache des paquets" in fr.get("modal", "") or "paquets" in fr.get("modal", ""), "المربع بالفرنسية"))
else:
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص الخادم فقط)"))

chg = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
sec = re.search(r"## قيد التحضير[^\n]*\n(.*?)(?=\n## )", chg, re.S)
line = [l for l in (sec.group(1) if sec else "").splitlines() if l.startswith("- ") and "تنظيف الملفات غير الضرورية" in l]
res.append(ok(len(line) == 1 and len(line[0]) <= 220, f"سطر في سجل التعديلات ≤ 220 حرفاً ({len(line[0]) if line else 0})"))
print(f"{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
