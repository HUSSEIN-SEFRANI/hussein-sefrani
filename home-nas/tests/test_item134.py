import sys
from pathlib import Path
APP = Path(sys.argv[1]); sys.path.insert(0, str(APP))
from homenas import tv
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
res.append(ok(all(i != "quran" for v in tv.DEFAULT_TILES.values() for _, _, i, _ in v), "لا مربع «القرآن الكريم» بين المربعات الافتراضية للمستخدم الجديد"))
res.append(ok({k: len(v) for k, v in tv.DEFAULT_TILES.items()} == {"kid": 8, "little": 5, "adult": 6}, "بقية المربعات الافتراضية كما هي"))
res.append(ok("quran" in tv.ICONS, "أيقونة القرآن ما زالت متاحة للمدير يضيف المربع يدوياً"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
