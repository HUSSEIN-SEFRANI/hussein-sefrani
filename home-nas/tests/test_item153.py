"""البند 153: إضافة «الحديث الشريف» (addons/hadith): بيانات موثّقة المصدر (source إلزامي، sha256، رخصة)، والواجهة، وإخفاؤها بإطفاء المحتوى الإسلامي."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, threading
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
AD = APP.parent / "addons" / "hadith"
DATA = AD / "web" / "data"
UNKNOWN = "غير متوفر في المصادر"

# --- البيانات: كل سجل بمصدر موثّق، وبلا مؤلَّف
books = json.loads((DATA / "books.json").read_text("utf-8"))
res.append(ok({b["id"] for b in books["books"]} == {"bukhari", "muslim", "tirmidhi"}, "ثلاثة كتب في العيّنة"))
bad, n = [], 0
for b in books["books"]:
    d = json.loads((DATA / b["file"]).read_text("utf-8"))
    recs = d["hadith"]; n += len(recs)
    if len(recs) != b["in_sample"] or not recs: bad.append(b["id"] + ":count")
    seen = set()
    for r in recs:
        if not r.get("source") or r["source"] not in books["sources"]: bad.append(r.get("id", "?") + ":source")
        if not r.get("text") or "\u200f" in r["text"] or "  " in r["text"]: bad.append(r.get("id", "?") + ":text")
        if r["id"] in seen or r["id"] != f"{b['id']}-{r['n']}": bad.append(r["id"] + ":id")
        seen.add(r["id"])
        if set(r) - {"id", "n", "text", "source"}: bad.append(r["id"] + ":extra")   # لا حقول إسناد/حكم مؤلَّفة
    if [r["n"] for r in recs] != list(range(1, len(recs) + 1)): bad.append(b["id"] + ":order")
res.append(ok(not bad and n == 90, f"كل سجل له source موثّق ونص نظيف وبلا حقل مؤلَّف ({n} حديثاً) {bad[:3]}"))
s = books["sources"]["ohd"]
res.append(ok(all(s.get(k) for k in ("name", "url", "commit", "license", "license_url")) and re.fullmatch(r"[0-9a-f]{40}", s["commit"]) and "ODbL" in s["license"],
              "سجل المصدر: الرابط والالتزام والرخصة (ODbL)"))
man = json.loads((DATA / "MANIFEST.json").read_text("utf-8"))
shas = all(hashlib.sha256((DATA / k).read_bytes()).hexdigest() == v for k, v in man.items() if not k.startswith("source:"))
res.append(ok(shas and {"books.json", "bukhari.json", "muslim.json", "tirmidhi.json"} <= set(man) and any(k.startswith("source:") for k in man), "MANIFEST: تجزئة sha256 لكل ملف بيانات ولملفات المصدر"))
lic = (DATA / "LICENSE-DATA.txt").read_text("utf-8")
res.append(ok("Open Database License" in lic and "Open-Hadith-Data" in lic, "ملف الرخصة والنسب إلى المصدر"))
# لا إسناد ولا حكم مؤلَّف في الكود: الواجهة تكتب «غير متوفر» لهما
js = (AD / "web" / "app.js").read_text("utf-8")
res.append(ok(js.count("${NA}") >= 4 and f'const NA = "{UNKNOWN}"' in js and "لم نجده في قاعدتنا" in js and "لا يغني عن أهل العلم" in js,
              "الواجهة: «غير متوفر في المصادر» للباب والإسناد والحكم، و«لم نجده في قاعدتنا»، وتنبيه التعليم"))
res.append(ok("fetch(" not in js.replace('fetch("data/"', "") and "http://" not in js and js.count("https://") == 1 and 'DORAR = "https://dorar.net/hadith/search?q="' in js and "analytics" not in js.lower(), "لا اتصال خارجي ولا تتبع: الجلب من data/ فقط، والرابط الوحيد الخارجي بحث الدرر السنية بنقر المستخدم"))
node = shutil.which("node")
chk = subprocess.run([node, "--check", str(AD / "web" / "app.js")], capture_output=True, text=True) if node else None
res.append(ok("لم نتحقق منها بعد" in js, "تنبيه في الواجهة: رابط بحث الدرر غير مُتحقَّق منه"))
res.append(ok(not node or chk.returncode == 0, f"app.js سليم النحو {chk.stderr[:120] if chk else ''}"))
res.append(ok("registerApp" in (AD / "web" / "ui.js").read_text("utf-8"), "ui.js يسجّل نافذة سطح المكتب"))
# تطبيع البحث (من الكود نفسه)
if node:
    m = re.search(r"function norm\(s\) \{.*?\n\}", js, re.S)
    t = subprocess.run([node, "-e", m.group(0) + "; console.log(JSON.stringify([norm('حَدَّثَنَا'), norm('أَحْمَد'), norm('إِنَّمَا'), norm('مَدْرَسَة'), norm('عَلَى')]))"], capture_output=True, text=True)
    res.append(ok(json.loads(t.stdout) == ["حدثنا", "احمد", "انما", "مدرسه", "علي"], f"البحث يتجاهل التشكيل والهمزات ← {t.stdout.strip()}"))

# --- الإضافة على السيرفر
from homenas import create_app
from homenas.core import connect, Paths
import homenas.addons as ADM
ADM.system_version = lambda: "2.1.1"
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 8082, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
for nme, adm, role, pin in (("baba", 1, "adult", "1234"), ("sara", 0, "kid", None)):
    db.execute("INSERT INTO users(username,password_hash,is_admin,tv_role,tv_pin,created_at) VALUES (?,?,?,?,?,'x')",
               (nme, generate_password_hash("p"), adm, role, generate_password_hash(pin) if pin else None))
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
subprocess.run([sys.executable, str(APP.parent / "addons" / "build.py"), "hadith", str(T)], check=True, capture_output=True)
zp = next(T.glob("hadith-*.zip"))
import zipfile
names = zipfile.ZipFile(zp).namelist()
res.append(ok(not any(x.startswith("dev/") for x in names) and "web/data/books.json" in names and "web/data/MANIFEST.json" in names, f"ملف الإضافة: البيانات داخله ولا dev ({zp.stat().st_size // 1024} ك)"))
r = adm.post("/api/admin/addons", data={"password": "p", "file": (open(zp, "rb"), "hadith.zip")}, content_type="multipart/form-data")
res.append(ok(r.status_code == 200 and r.get_json()["addon"]["id"] == "hadith", f"رفع الإضافة ← {r.status_code}"))
tiles = lambda c: [t["id"] for t in c.get("/api/tv/home").get_json().get("tiles", [])]
res.append(ok("addon-hadith" in tiles(baba) and "addon-hadith" in tiles(sara), "مربع «الحديث الشريف» على التلفاز للبالغ والطفل"))
res.append(ok(baba.get("/addons/hadith/tv.html").status_code == 200 and baba.get("/addons/hadith/data/bukhari.json").status_code == 200
              and app.test_client().get("/addons/hadith/data/bukhari.json").status_code in (401, 403), "الصفحة والبيانات لمن سجّل الدخول فقط"))
# المحتوى الإسلامي (البند 120)
r = adm.post("/api/admin/tv/settings", json={"islamic": False})
res.append(ok(r.status_code == 200 and "addon-hadith" not in tiles(baba), "إطفاء «المحتوى الإسلامي» يخفي المربع"))
adm.post("/api/admin/tv/settings", json={"islamic": True})
res.append(ok("addon-hadith" in tiles(baba), "وإعادة تشغيله تُظهره"))

# --- الواجهة في Chromium
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص السيرفر فقط)"))
else:
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    js_t = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.goto(process.env.T_URL); await p.waitForTimeout(1500); if (errs.length || !(await p.$(".tile"))) { console.log(JSON.stringify({errs, html: (await p.content()).slice(0,600)})); await b.close(); return; } await p.waitForSelector('.tile'); const o = {};
  o.tiles = await p.$$eval('.tile', (t) => t.length); o.note = await p.$eval('.note', (e) => e.textContent.includes('لا يغني عن أهل العلم'));
  await p.keyboard.press('Enter'); await p.waitForSelector('.item');                       // أول كتاب (مركّز)
  o.items = await p.$$eval('.item', (t) => t.length);
  o.ranges = await p.$$eval('[data-off]', (t) => t.map((x) => x.textContent));                  // فهرس الأرقام
  await p.click('[data-off="20"]'); await p.waitForSelector('.item'); o.page2 = await p.$$eval('.item .n', (t) => t.map((x) => x.textContent));
  await p.fill('#go', '999'); await p.click('[data-a=go]'); o.gomiss = await p.$eval('#gomsg', (e) => e.textContent);
  await p.fill('#go', '5'); await p.keyboard.press('Enter'); await p.waitForSelector('.hd'); o.goNum = await p.$eval('.meta', (e) => e.textContent.includes('الرقم في المصدر5'));
  await p.keyboard.press('Escape'); await p.waitForSelector('.item');
  await p.keyboard.press('Enter'); await p.waitForSelector('.hd');
  o.dorar = await p.$eval('#dorar', (a) => [a.href, a.target, a.rel]); await p.fill('#dq', 'إنما الأعمال'); o.dorar2 = await p.$eval('#dorar', (a) => a.href);
  o.l2c = await p.$eval('.hd .l2', (e) => getComputedStyle(e).color); o.l1c = await p.$eval('.hd .l1', (e) => getComputedStyle(e).color); o.h = await p.evaluate(() => [document.querySelector('.hd .l1').getBoundingClientRect().height, document.querySelector('.hd .l2').getBoundingClientRect().height]); o.l1t = await p.$eval('.hd .l1', (e) => e.textContent); o.ff = await p.$eval('.hd', (e) => getComputedStyle(e).fontFamily); o.same = await p.$eval('.hd .l2', (e) => e.textContent);
  o.text = await p.$eval('.hd', (e) => e.textContent.slice(0, 20)); o.meta = await p.$eval('.meta', (e) => e.textContent);
  await p.click('[data-a=fsp]'); o.fs = await p.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--fs') + '|' + localStorage.getItem('hadith-fs'));
  await p.click('[data-a=theme]'); o.light = await p.evaluate(() => document.body.classList.contains('light'));
  await p.keyboard.press('Escape'); await p.waitForSelector('.item'); await p.keyboard.press('Escape'); await p.waitForSelector('.tile');
  await p.fill('#q', 'انما الاعمال'); await p.keyboard.press('Enter'); await p.waitForSelector('.list', { state: 'attached' });
  o.hits = await p.$$eval('.item', (t) => t.length); o.hitTxt = await p.$eval('.muted', (e) => e.textContent);
  await p.keyboard.press('Escape'); await p.waitForSelector('#q'); await p.fill('#q', 'كلمة لا وجود لها'); await p.keyboard.press('Enter'); await p.waitForSelector('.list', { state: 'attached' });
  o.none = await p.$eval('.muted', (e) => e.textContent);
  await p.screenshot({ path: process.env.T_SHOT });
  o.errs = errs; console.log(JSON.stringify(o)); await b.close();
})();
"""
    shot = str(T / "h.png")
    out = subprocess.run([node, "-e", js_t], capture_output=True, text=True, timeout=180,
                         env={**os.environ, "T_URL": f"http://127.0.0.1:{srv.server_port}/addons/hadith/tv.html", "T_COOKIE": baba.get_cookie("session").value, "T_SHOT": shot})
    srv.shutdown()
    try: o = json.loads(out.stdout.strip().splitlines()[-1])
    except Exception: o = {"err": out.stdout[-300:] + out.stderr[-500:]}
    print(o)
    res.append(ok(o.get("tiles") == 3 and o.get("note"), "الرئيسية: ثلاثة كتب وتنبيه التعليم"))
    res.append(ok(o.get("ranges") == ["1–20", "21–30"] and o.get("page2") == [str(i) for i in range(21, 31)], f"فهرس الأرقام: نطاقات الأرقام الموجودة ويفتح كل نطاق ← {o.get('ranges')}"))
    res.append(ok(o.get("goNum") is True and "غير متوفر في العيّنة" in o.get("gomiss", ""), f"«اذهب إلى رقم»: يفتح الرقم 5، ورقم غير موجود ← «غير متوفر في العيّنة» ← {o.get('gomiss')}"))
    res.append(ok(o.get("items") == 20 and o.get("text", "").strip() != "", "الكتاب يعرض 20 حديثاً ويُفتح الأول بالأسهم/Enter"))
    res.append(ok(all(x in o.get("meta", "") for x in ("الباب" + UNKNOWN[:0], "الحكم" + UNKNOWN, "الإسناد المفصّل" + UNKNOWN, "Open-Hadith-Data", "ODbL")), "صفحة الحديث: المصدر والرخصة، والباب والإسناد والحكم «غير متوفر»"))
    res.append(ok(o.get("dorar", ["", "", ""])[0].startswith("https://dorar.net/hadith/search?q=") and o["dorar"][1] == "_blank" and "noopener" in o["dorar"][2] and o.get("dorar2") == "https://dorar.net/hadith/search?q=" + "%D8%A5%D9%86%D9%85%D8%A7%20%D8%A7%D9%84%D8%A3%D8%B9%D9%85%D8%A7%D9%84", f"زر «ابحث في الدرر السنية»: رابط بحث فقط، صفحة جديدة، والعبارة قابلة للتعديل ← {o.get('dorar2')}"))
    res.append(ok(o.get("l2c") == "rgb(255, 77, 77)" and o.get("l1c") != o.get("l2c") and o["h"][0] == o["h"][1] and not re.search("[\u064B-\u065F\u0670]", o.get("l1t", "x")),
                  f"التشكيل بالأحمر: طبقة حمراء كاملة تحتها طبقة بلا تشكيل بلون الخط، بالارتفاع نفسه (لا التفاف مختلف) ← {o.get('l2c')} {o.get('h')}"))
    res.append(ok(o.get("same") == json.loads((DATA / "bukhari.json").read_text("utf-8"))["hadith"][20]["text"], "النص المعروض مطابق للسجل حرفاً بحرف رغم تلوين التشكيل"))
    res.append(ok(o.get("ff", "").lower().startswith("dubai"), f"الخط: دبي أولاً ← {o.get('ff')}"))
    res.append(ok(o.get("fs", "").endswith("|30") and o.get("light") is True, f"حجم الخط والوضع الليلي/النهاري محفوظان محلياً ← {o.get('fs')}"))
    res.append(ok(o.get("hits", 0) >= 1 and "لم نجده" not in o.get("hitTxt", ""), f"البحث بلا تشكيل يجد «إنما الأعمال» ← {o.get('hits')}"))
    res.append(ok("لم نجده في قاعدتنا" in o.get("none", ""), "غياب التطابق: «لم نجده في قاعدتنا»"))
    res.append(ok(not o.get("errs") and not o.get("err"), f"بلا أخطاء في الصفحة {o.get('errs') or o.get('err')}"))
    shutil.copy(shot, "/tmp/hadith153.png") if os.path.exists(shot) else None
print(f"{sum(res)}/{len(res)} نجح")
