"""البند 92: «فحص الجاهزية» كان يتهم يد PS4 الأصلية («Wireless Controller») بأنها «تعيد الاتصال ولا تصل أزرارها»
لأن التعريف العام لأيادي سويتش بقي مفعّلاً وكل اتصال بلوتوث طبيعي (بعد إطفاء التوفير، البند 65) يُعدّ. وصيغة «(5 مرة)»."""
import os, sys
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import hwdb, readiness


def pads(name, n, generic=True, nf=False):
    return {"bt": [{"name": name, "paired": True, "connected": True}], "inputs": {name: n}, "generic": generic, "nintendo_failed": nf}


# 1) أيادي سوني وإكس بوكس و8BitDo لا تُتهم بسبب إعادة الاتصال ولو كان التعريف العام مفعّلاً
for n in ("Wireless Controller", "DualSense Wireless Controller", "Sony Interactive Entertainment Wireless Controller",
          "Xbox Wireless Controller", "8BitDo Pro 2"):
    res.append(ok(hwdb.judge_pads(pads(n, 6, nf=True)) == [], f"«{n}» اتصلت 6 مرات والتعريف العام موجود ← لا ❌"))

# 2) Battletron («Pro Controller») كما كانت
bt = hwdb.judge_pads(pads("Pro Controller", 6))
res.append(ok(len(bt) == 1 and bt[0]["verdict"] == "bad" and bt[0]["tip"] == hwdb.PAD_BAD_TIP and bt[0]["reconnects"] == 5,
              "Battletron مع التعريف العام وإعادة اتصال متكررة ← ❌ مع النصيحة نفسها"))
nf = hwdb.judge_pads(pads("Pro Controller", 1, generic=False, nf=True))
res.append(ok(len(nf) == 1 and nf[0]["verdict"] == "bad", "Battletron مع فشل تعريف نينتندو ← ❌"))
res.append(ok(hwdb.judge_pads(pads("Pro Controller", 2)) == [], "يد سويتش اتصلت مرتين فقط ← لا ❌"))

# 3) صيغة العدد
want = {1: "مرة", 2: "مرتين", 3: "3 مرات", 5: "5 مرات", 10: "10 مرات", 11: "11 مرة", 25: "25 مرة"}
res.append(ok(all(hwdb.times_ar(k) == v for k, v in want.items()), "مرة، مرتين، 3–10 مرات، 11 مرة فأكثر"))


def pad_row(p):
    raw = {"offline": True, "net": {}, "pads": p}
    return next(r for r in readiness.evaluate(raw) if r["key"] == "pads")


r = pad_row(pads("Wireless Controller", 6))
res.append(ok(r["state"] != "bad" and "تعيد الاتصال" not in r["text"], f"«فحص الجاهزية» مع يد PS4 ← {r['state']}: {r['text']}"))
r = pad_row(pads("Pro Controller", 6))
res.append(ok(r["state"] == "bad" and "(5 مرات)" in r["text"] and "مرة)" not in r["text"], f"«فحص الجاهزية» مع Battletron ← {r['text']}"))
r = pad_row(pads("Pro Controller", 3))
res.append(ok("(مرتين)" in r["text"], f"اتصلت 3 مرات ← {r['text']}"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
