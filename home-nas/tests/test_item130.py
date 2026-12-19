# البند 130: شريط أيقونات التلفاز بسطر ثانٍ (فحوص ثابتة + قياس بمتصفح آلي)
import json, re, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]); REPO = APP.parent
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
css = (APP / "static/css/tv.css").read_text(encoding="utf-8")
js = (APP / "static/js/tv.js").read_text(encoding="utf-8")
res.append(ok(re.search(r"\.dock \{[^}]*flex-wrap: wrap[^}]*width: max-content[^}]*max-width: 1220px", css) is not None, "الشريط flex-wrap بعرض max-content وحد 1220"))
res.append(ok(".dock.two" in css and ".dock.scroll" in css, "أنماط السطرين والتمرير موجودة"))
res.append(ok(re.search(r'\.opt-list, \.dock[,"]', js) is not None and "function fitDock" in js and "fitDock(dock)" in js, "ensureVisible يعالج الشريط، وlayoutHome يستدعي fitDock"))
res.append(ok("col.y + hh <= limit" in js, "حافة البطاقات تتبع طول الشريط"))
res.append(ok("## قيد التحضير (الإصدار القادم 2.1.13)" in (APP / "CHANGELOG.md").read_text(encoding="utf-8"), "سطر السجل موجود"))

def fn(name):
    m = re.search(r"^function " + name + r"\(.*?^}\n", js, re.S | re.M)
    return m.group(0)
SRC = fn("fitDock") + fn("layoutHome") + fn("move") + fn("ensureVisible")
NODE = r'''
const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const css = fs.readFileSync(process.argv[2], "utf8"), src = fs.readFileSync(process.argv[3], "utf8");
  const b = await chromium.launch(); const out = {};
  for (const dir of ["rtl", "ltr"]) for (const n of [8, 13, 16, 20, 30]) {
    const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
    const long = dir === "ltr" ? "A very long English title" : "عنوان عربي طويل جداً";
    const tiles = Array.from({ length: n }, (_, i) => `<button class="dk f"><div class="ic" style="background:#38bdf8"></div><span>${i < 3 ? long : "T" + i}</span></button>`).join("");
    await p.setContent(`<html dir="${dir}"><style>${css}
      body{margin:0} #stage{position:relative;width:1280px;height:720px;overflow:hidden}
      .glass{background:rgba(255,255,255,.2)} button{font:inherit;border:0;background:none}</style>
      <div id="stage"><div class="cards"><div data-hk="a" style="position:absolute;height:230px"></div><div data-hk="b" style="position:absolute;height:120px"></div></div>
      <nav class="dock glass">${tiles}</nav></div></html>`);
    out[dir + n] = await p.evaluate(async ([src, n]) => {
      let scale = 1, cur = null; const stage = document.getElementById("stage");
      const focusables = () => [...document.querySelectorAll(".f")];
      const setFocus = (el) => { if (cur) cur.classList.remove("focus"); cur = el; el.classList.add("focus"); ensureVisible(el); };
      eval(src + ";window.F={fitDock,layoutHome,move,ensureVisible}");
      const box = document.querySelector(".cards");
      F.layoutHome(box);
      const dock = document.querySelector(".dock"), tl = [...dock.querySelectorAll(".dk")];
      const dr = dock.getBoundingClientRect();
      const inside = tl.every((e) => { const r = e.getBoundingClientRect(); return r.left >= -0.5 && r.right <= 1280.5 && r.bottom <= 720.5 && r.top >= 0; });
      const bs = tl.map((e) => e.offsetTop + e.offsetHeight).sort((x, y) => x - y); const rows = 1 + bs.slice(1).filter((v, i) => v - bs[i] > 20).length;
      const cards = [...box.children].filter((c) => c.style.display !== "none").map((c) => c.getBoundingClientRect().bottom);
      const noOverlap = cards.every((b) => b <= dr.top);
      // الوصول بالأسهم: استكشاف بالأسهم الأربعة من أول مربع؛ كل مربع يجب أن يُبلَغ
      const seen = new Set([tl[0]]), q = [tl[0]]; let vert = rows < 2;
      while (q.length) {
        const e = q.shift(); setFocus(e);
        for (const d of ["left", "right", "up", "down"]) { setFocus(e); F.move(d); if (cur !== e && !seen.has(cur)) { seen.add(cur); q.push(cur); } }
      }
      const bot = (e) => Math.round((e.offsetTop + e.offsetHeight) / 20);
      if (rows > 1) { setFocus(tl[0]); F.move("down"); vert = bot(cur) > bot(tl[0]); F.move("up"); vert = vert && bot(cur) === bot(tl[0]); }
      const scroll = dock.classList.contains("scroll");
      let focusOk = true;
      for (const e of (scroll ? [tl[0], tl[n - 1]] : tl)) {
        setFocus(e); if (scroll) await new Promise((r) => setTimeout(r, 600));
        const r = e.getBoundingClientRect(), d2 = dock.getBoundingClientRect();
        if (r.top < Math.max(0, d2.top - 30) || r.bottom > Math.min(720.5, d2.bottom + 0.5) || r.left < -0.5 || r.right > 1280.5) focusOk = false;
      }
      const inside2 = scroll ? tl.every((e) => { const r = e.getBoundingClientRect(); return r.left >= -0.5 && r.right <= 1280.5; }) : inside;
      return { rows, inside: inside2, noOverlap, reach: seen.size, vert, focusOk, cls: dock.className, h: Math.round(dr.height) };
    }, [src, n]);
    await p.close();
  }
  console.log(JSON.stringify(out)); await b.close(); if (process.env.DBG) console.error(JSON.stringify(out,null,0));
})();
'''
d = tempfile.mkdtemp()
(Path(d) / "c.css").write_text(css, encoding="utf-8"); (Path(d) / "s.js").write_text(SRC, encoding="utf-8"); (Path(d) / "t.js").write_text(NODE)
r = subprocess.run(["node", str(Path(d) / "t.js"), str(Path(d) / "c.css"), str(Path(d) / "s.js")], capture_output=True, text=True, env={**__import__("os").environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()})
if __import__("os").environ.get("DBG"): print(r.stdout[-1800:])
try: out = json.loads(r.stdout.strip().splitlines()[-1])
except Exception: out = {}; print(r.stdout[-500:], r.stderr[-800:])
res.append(ok(bool(out), "تشغيل المتصفح الآلي"))
for dr in ("rtl", "ltr"):
    for n in (8, 13, 16, 20, 30):
        o = out.get(f"{dr}{n}")
        if not o: res.append(ok(False, f"{dr} {n}: لا قياس")); continue
        res.append(ok(o["inside"] and o["focusOk"], f"{dr} {n}: كل المربعات والمركَّز داخل المرحلة ({o['rows']} سطر، {o['cls']})"))
        res.append(ok(o["noOverlap"], f"{dr} {n}: لا تداخل مع البطاقات"))
        res.append(ok(o["reach"] == n, f"{dr} {n}: الوصول بالأسهم {o['reach']}/{n}"))
        if n <= 20: res.append(ok(o["rows"] <= 2, f"{dr} {n}: سطران أو أقل"))
        if n == 8: res.append(ok(o["rows"] == 1 and "two" not in o["cls"], f"{dr} 8: سطر واحد بلا تغيير"))
        if o["rows"] > 1: res.append(ok(o["vert"], f"{dr} {n}: أعلى/أسفل بين السطرين"))
p = sum(res); print(f"{p}/{len(res)} نجح"); sys.exit(0 if p == len(res) else 1)
