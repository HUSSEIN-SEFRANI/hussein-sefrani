#!/usr/bin/env bash
# ينسخ games/_kit/kit.js وkit.css إلى static/kit وإلى كل مجلد لعبة فيه نسخة من المكتبة (البند 129).
# نسخة خاصة بلعبة (لا يبدأ ملفها بسطر المكتبة المعروف) تُترك كما هي.   الاستعمال: tools/sync-kit.sh
cd "$(dirname "$0")/../home-nas" || exit 1
cp games/_kit/kit.js static/kit/kit.js; cp games/_kit/kit.css static/kit/kit.css
for d in games/*/; do
  [ "$d" = "games/_kit/" ] && continue
  [ -f "${d}kit.js" ] && head -1 "${d}kit.js" | grep -q '^// kit.js — أدوات مشتركة' && cp games/_kit/kit.js "${d}kit.js"
  [ -f "${d}i18n-lite.js" ] && cp games/_kit/i18n-lite.js "${d}i18n-lite.js"
  [ -f "${d}kit.css" ] && head -3 "${d}kit.css" | grep -q 'kit' && cp games/_kit/kit.css "${d}kit.css"
done
echo "تم النسخ"
