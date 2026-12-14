#!/usr/bin/env bash
# البند 84 و117: يبني دليل الاستخدام المطبوع (صفحتان A4) بثلاث لغات من مصادره HTML:
#   home-nas/static/docs/guide-{ar,fr,en}.html  ←  home-nas/static/docs/guide-{ar,fr,en}.pdf
# الاستعمال: tools/build-guide.sh   (يحتاج Node و Playwright مع Chromium)
# الخط Cairo من home-nas/static/fonts يُضمَّن في الـPDF. الصور من نظام تجريبي فقط.
set -euo pipefail
export NODE_PATH="${NODE_PATH:-$(npm root -g 2>/dev/null)}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DOCS="$ROOT/home-nas/static/docs"
node - "$DOCS" ar fr en <<'JS'
const { chromium } = require("playwright");
const url = require("url");
const path = require("path");
const [docs, ...langs] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  for (const lang of langs) {
    const src = path.join(docs, `guide-${lang}.html`), out = path.join(docs, `guide-${lang}.pdf`);
    const pg = await b.newPage();
    await pg.goto(url.pathToFileURL(src).href);
    await pg.evaluate(() => document.fonts.ready);
    const sample = lang === "ar" ? "مرحبا" : "Bonjour é";
    if (!(await pg.evaluate((s) => document.fonts.check("16px Cairo", s), sample))) { console.error(`${lang}: الخط Cairo لم يُحمَّل`); process.exit(1); }
    // لا يفيض محتوى أي صفحة (وإلا يُقص عند الطباعة)
    const over = await pg.evaluate(() => [...document.querySelectorAll(".page")].map((s, i) => s.scrollHeight > s.clientHeight + 1 ? i + 1 : 0).filter(Boolean));
    if (over.length) { console.error(`${lang}: المحتوى أطول من الصفحة:`, over.join(", ")); process.exit(1); }
    await pg.pdf({ path: out, format: "A4", printBackground: true, preferCSSPageSize: true });
    await pg.close();
  }
  await b.close();
})();
JS
for L in ar fr en; do
python3 - "$DOCS/guide-$L.pdf" <<'PY'
import sys, os, re
d = open(sys.argv[1], "rb").read()
print(f"✔ {sys.argv[1]}  ({os.path.getsize(sys.argv[1])//1024} KB، {len(re.findall(rb'/Type\s*/Page[^s]', d))} صفحة، Cairo مضمّن: {b'Cairo' in d})")
PY
done
