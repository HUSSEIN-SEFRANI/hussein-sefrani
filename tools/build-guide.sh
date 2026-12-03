#!/usr/bin/env bash
# البند 84: يبني دليل الاستخدام المطبوع (صفحتان A4) من مصدره HTML:
#   home-nas/static/docs/guide-ar.html  ←  home-nas/static/docs/guide-ar.pdf
# الاستعمال: tools/build-guide.sh   (يحتاج Node و Playwright مع Chromium)
# الخط Cairo من home-nas/static/fonts يُضمَّن في الـPDF. الصور من نظام تجريبي فقط.
set -euo pipefail
export NODE_PATH="${NODE_PATH:-$(npm root -g 2>/dev/null)}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/home-nas/static/docs/guide-ar.html"
OUT="$ROOT/home-nas/static/docs/guide-ar.pdf"
node - "$SRC" "$OUT" <<'JS'
const { chromium } = require("playwright");
const url = require("url");
const [src, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage();
  await pg.goto(url.pathToFileURL(src).href);
  await pg.evaluate(() => document.fonts.ready);
  if (!(await pg.evaluate(() => document.fonts.check("16px Cairo", "مرحبا")))) { console.error("الخط Cairo لم يُحمَّل"); process.exit(1); }
  // لا يفيض محتوى أي صفحة (وإلا يُقص عند الطباعة)
  const over = await pg.evaluate(() => [...document.querySelectorAll(".page")].map((s, i) => s.scrollHeight > s.clientHeight + 1 ? i + 1 : 0).filter(Boolean));
  if (over.length) { console.error("المحتوى أطول من الصفحة:", over.join(", ")); process.exit(1); }
  await pg.pdf({ path: out, format: "A4", printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
JS
python3 - "$OUT" <<'PY'
import sys, os, re
d = open(sys.argv[1], "rb").read()
print(f"✔ {sys.argv[1]}  ({os.path.getsize(sys.argv[1])//1024} KB، {len(re.findall(rb'/Type\s*/Page[^s]', d))} صفحة)")
PY
