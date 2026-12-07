"""البند 96: لا تنبيه عن يد التحكم إن لم تكن موصولة الآن (سجل النواة يحفظ اتصالاتها القديمة،
والتعريف العام لأيادي سويتش إعداد لا يهم إلا إن كانت يد سويتش موصولة)."""
import os, sys
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import hwdb, readiness


def pads(name, n, connected, generic=True, nf=False):
    return {"bt": [{"name": name, "paired": True, "connected": connected}], "inputs": {name: n}, "generic": generic, "nintendo_failed": nf}


def row(p):
    return next(r for r in readiness.evaluate({"offline": True, "net": {}, "pads": p}) if r["key"] == "pads")


# 1) يد سويتش غير أصلية: موصولة ← ❌ ؛ غير موصولة ← لا شيء
res.append(ok(len(hwdb.judge_pads(pads("Pro Controller", 6, True))) == 1, "Battletron موصولة وتعيد الاتصال ← ❌ (كما كان)"))
res.append(ok(hwdb.judge_pads(pads("Pro Controller", 6, False)) == [], "Battletron غير موصولة الآن ← لا حكم"))
res.append(ok(hwdb.judge_pads(pads("Pro Controller", 1, False, generic=False, nf=True)) == [], "فشل تعريف نينتندو لكن اليد غير موصولة ← لا حكم"))

# 2) صف «القبضات» في الجاهزية
r = row(pads("Pro Controller", 6, False))
res.append(ok(r["state"] in ("ok", "none") and "تعيد الاتصال" not in r["text"], f"غير موصولة ← {r['state']}: {r['text']}"))
r = row(pads("Pro Controller", 6, True))
res.append(ok(r["state"] == "bad", f"موصولة ← {r['state']} (تنبيه كما كان)"))
r = row(pads("Wireless Controller", 1, False))
res.append(ok(r["state"] == "ok" and "0" not in r["text"].split("متصلة")[0][-3:] or "لا قبضة متصلة" in r["text"], f"PS4 غير موصولة ← {r['text']}"))

# 3) التعريف العام (إعداد): تحذير فقط إن كانت يد نينتندو موصولة
r = row({"bt": [{"name": "Pro Controller", "paired": True, "connected": False}], "inputs": {}, "generic": True, "nintendo_failed": False})
res.append(ok(r["state"] != "warn", f"التعريف العام مفعّل ولا يد سويتش موصولة ← {r['state']}"))
r = row({"bt": [{"name": "Wireless Controller", "paired": True, "connected": True}], "inputs": {}, "generic": True, "nintendo_failed": True})
res.append(ok(r["state"] != "warn" and r["state"] != "bad", f"PS4 موصولة والتعريف العام مفعّل ← {r['state']}"))
r = row({"bt": [{"name": "Pro Controller", "paired": True, "connected": True}], "inputs": {"Pro Controller": 1}, "generic": True, "nintendo_failed": False})
res.append(ok(r["state"] == "warn", f"يد نينتندو موصولة والتعريف العام مفعّل ← {r['state']} (تذكير كما كان)"))

# 4) بلا قبضات
res.append(ok(row({"bt": [], "inputs": {}, "generic": False, "nintendo_failed": False})["state"] == "none", "لا قبضة مقترنة ← none"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
