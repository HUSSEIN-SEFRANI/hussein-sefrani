# البند 137: البطاقات لا تتقاطع مع شريط الأيقونات حتى لو كبر الشريط بعد الرسم (شارات، خطوط)
import json, re, subprocess, sys, tempfile, os
from pathlib import Path
APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
css = (APP / "static/css/tv.css").read_text(encoding="utf-8")
js = (APP / "static/js/tv.js").read_text(encoding="utf-8")
res.append(ok("function watchHome" in js and "ResizeObserver" in js and "watchHome(el)" in js, "مراقب حجم الشريط موجود ويُستدعى"))
res.append(ok("شريط الأيقونات" in (APP / "CHANGELOG.md").read_text(encoding="utf-8"), "سطر السجل موجود"))
def fn(name):
    return re.search(r"^function " + name + r"\(.*?^}\n", js, re.S | re.M).group(0)
SRC = fn("fitDock") + fn("layoutHome") + fn("watchHome")
NODE = r'''
const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const css = fs.readFileSync(process.argv[2], "utf8"), src = fs.readFileSync(process.argv[3], "utf8");
  const b = await chromium.launch(); const out = {};
  for (const dir of ["rtl", "ltr"]) for (const n of [6, 10, 14]) for (const late of [false, true]) {
    const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
    const tiles = Array.from({ length: n }, (_, i) => `<button class="dk f"><div class="ic" style="background:#38bdf8"></div><span>${i < 2 ? "ذكريات العائلة الجميلة" : "T" + i}</span></button>`).join("");
    const card = (k, h) => `<div data-hk="${k}" class="glass" style="position:absolute;height:${h}px"></div>`;
    await p.setContent(`<html dir="${dir}"><style>${css}
      body{margin:0} #stage{position:relative;width:1280px;height:720px;overflow:hidden}
      button{font:inherit;border:0;background:none}</style>
      <div id="stage"><div class="cards">${card("prayer", 400)}${card("calendar", 150)}${card("text", 130)}${card("word", 110)}</div>
      <nav class="dock glass">${tiles}</nav></div></html>`);
    out[`${dir}${n}${late ? "L" : ""}`] = await p.evaluate(async ([src, late]) => {
      eval(src + ";window.F={layoutHome,watchHome}");
      const el = document.getElementById("stage"), box = el.querySelector(".cards"), dock = el.querySelector(".dock");
      F.layoutHome(box); F.watchHome(el);
      await new Promise((r) => setTimeout(r, 200));
      if (late) {   // وصلت الشارات والأعداد بعد الرسم الأول: يتسع كل مربع
        dock.querySelectorAll(".dk").forEach((d, i) => { const s = d.querySelector("span"); s.innerHTML += ` <b class="badge">${172 + i}</b>`; d.style.width = "110px"; });
        dock.style.maxWidth = "700px";
      }
      await new Promise((r) => setTimeout(r, 500));
      const dr = dock.getBoundingClientRect();
      const vis = [...box.children].filter((c) => c.style.display !== "none" && c.style.visibility !== "hidden");
      const overlap = vis.filter((c) => c.getBoundingClientRect().bottom > dr.top + 0.5).length;
      const tl = [...dock.querySelectorAll(".dk")];
      const inside = tl.every((e) => { const r = e.getBoundingClientRect(); return r.left >= -0.5 && r.right <= 1280.5; });
      return { overlap, vis: vis.length, inside, h: Math.round(dr.height) };
    }, [src, late]);
    await p.close();
  }
  console.log(JSON.stringify(out)); await b.close();
})();
'''
d = tempfile.mkdtemp()
(Path(d) / "c.css").write_text(css, encoding="utf-8"); (Path(d) / "s.js").write_text(SRC, encoding="utf-8"); (Path(d) / "t.js").write_text(NODE)
r = subprocess.run(["node", str(Path(d) / "t.js"), str(Path(d) / "c.css"), str(Path(d) / "s.js")], capture_output=True, text=True, env={**os.environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()})
try: out = json.loads(r.stdout.strip().splitlines()[-1])
except Exception: out = {}; print(r.stdout[-500:], r.stderr[-800:])
res.append(ok(bool(out), "تشغيل المتصفح الآلي"))
for k, o in out.items():
    res.append(ok(o["overlap"] == 0, f"{k}: لا تقاطع بين البطاقات والشريط ({o['vis']} ظاهرة، ارتفاع الشريط {o['h']})"))
    res.append(ok(o["inside"], f"{k}: المربعات داخل الشاشة"))
p = sum(res); print(f"{p}/{len(res)} نجح"); sys.exit(0 if p == len(res) else 1)
