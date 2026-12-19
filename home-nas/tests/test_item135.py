"""البند 135: لا علامات دمج (<<<<<<< / ======= / >>>>>>>) في أي ملف، وقواعد تنسيق التلفاز بعدها سليمة."""
import re, sys
from pathlib import Path
APP = Path(sys.argv[1]); ROOT = APP.parent
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or c
res = []
SKIP = {".git", "node_modules", "__pycache__", "tests"}
CODE = {".css", ".js", ".py", ".html", ".json", ".sh", ".service", ".txt", ".yml", ""}
bad = []
for f in list(APP.rglob("*")) + [ROOT / "CLAUDE.md", ROOT / "docs-archive-items.md"]:
    if not f.is_file() or SKIP & set(f.relative_to(ROOT).parts):
        continue
    try:
        t = f.read_text(encoding="utf-8")
    except Exception:
        continue
    pats = [r"^<{7}( |$)", r"^>{7}( |$)"] + ([r"^={7}$"] if f.suffix in CODE else [])
    for pat in pats:
        if re.search(pat, t, re.M):
            bad.append(str(f.relative_to(ROOT))); break
res.append(ok(not bad, "لا علامات دمج في أي ملف" + (": " + ", ".join(bad) if bad else "")))
css = (APP / "static/css/tv.css").read_text(encoding="utf-8")
res.append(ok(css.count("{") == css.count("}"), "الأقواس المعقوفة في tv.css متوازنة"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
