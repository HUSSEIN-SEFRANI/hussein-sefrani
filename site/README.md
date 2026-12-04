# موقع homeanab.com (البند 89)

- المصدر: `docs/index.html` (العربية). تُعدَّل يدوياً.
- الترجمات: `site/i18n.json` (لكل نص عربي: en, fr, nl, tr, es, pt).
- البناء: `python3 site/build.py` (يحتاج `pip install beautifulsoup4`) يكتب `docs/<lang>/index.html` و`docs/sitemap.xml`.
  - `--missing` يطبع النصوص العربية التي ليس لها ترجمة؛ البناء يتوقف إن نقص شيء.
- اللغة: الجذر `/` يحوّل إلى لغة الهاتف إن كانت من اللغات السبع (والعربية لغيرها)، واختيار الزائر من القائمة يُحفظ.
