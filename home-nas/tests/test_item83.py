"""البند 83: «هل تعمل هذه القطعة؟» قاعدة معرفة للعتاد (vid:pid) مع الحكم والنصيحة، في «تشخيص الأجهزة»
و«فحص الجاهزية»، وتنبيه في «نظرة عامة» عند وصل قطعة لا تعمل."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_EXTRAS_FAKE"] = "1"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
T = Path(tempfile.mkdtemp())
os.environ["HSEF_SYSFS_ROOT"] = str(T)
from homenas import hwdb, create_app, sysadmin
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

# 1) القاعدة نفسها: معرّفات صحيحة الشكل، بلا تكرار يناقض الحكم
ids = [i for k in hwdb.KNOWN for i in k.get("ids", ())]
res.append(ok(all(re.fullmatch(r"[0-9a-f]{4}:[0-9a-f]{4}", i) for i in ids) and len(ids) > 100,
              f"{len(ids)} معرّفاً بصيغة vid:pid (من جداول نواة لينكس وusb.ids)"))
bad_ok = set(hwdb.RTL8812AU + hwdb.RTL8821AU) & set(hwdb.MT7601U + hwdb.MT7610U + hwdb.MT7612U + hwdb.RTL8821CU + hwdb.RTL8192EU + hwdb.RTL8761BU)
res.append(ok(not bad_ok and "0bda:1a2c" not in ids, "لا معرّف «لا يعمل» و«يعمل» معاً، ولا معرّفات غير موثّقة (0bda:1a2c)"))
src = (APP / "homenas/hwdb.py").read_text(encoding="utf-8")
res.append(ok("v6.12" in src and "usb.ids" in src, "مصدر كل معرّف مكتوب في رأس الملف"))


def v(i, drivers=(), name=""):
    j = hwdb.judge_usb([{"id": i, "name": name, "drivers": list(drivers)}])
    return j[0] if j else None


aic = v("a69c:5721", ["usb-storage"], "aicsemi Aic MSC")
res.append(ok(aic and aic["verdict"] == "bad" and "MT7601U" in aic["tip"] and "RTL8821CU" in aic["tip"] and "أرجعها" in aic["tip"],
              f"AX900 (AIC8800، a69c:5721) ← ❌ «{aic['tip'][:45]}…»"))
t2u, t4u = v("2357:011e"), v("2357:010d")
res.append(ok(t2u["verdict"] == t4u["verdict"] == "bad" and t2u["model"] == "TP-Link Archer T2U Nano" and "Archer T4U" in t4u["model"],
              "TP-Link Archer T2U Nano (RTL8811AU) وT4U (RTL8812AU) ← ❌ لا تعريف في نواة 6.12"))
res.append(ok(v("0bda:1a2b", ["usb-storage"])["verdict"] == "warn", "Realtek في وضع «قرص التعريفات» (0bda:1a2b) ← ⚠️ يتحوّل وحده"))
oks = [v("148f:7601", ["mt7601u"]), v("0e8d:7610", ["mt76x0u"]), v("0e8d:7612", ["mt76x2u"]), v("0bda:c820", ["rtw88_8821cu", "btusb"]),
       v("2357:0109", ["rtl8xxxu"]), v("2357:0604", ["btusb"])]
res.append(ok(all(x["verdict"] == "ok" for x in oks) and oks[4]["model"] == "TP-Link TL-WN823N v2/v3" and oks[5]["model"] == "TP-Link UB500",
              "MT7601U وMT7610U وMT7612U وRTL8821CU وRTL8192EU (TL-WN823N) وRTL8761BU (UB500) ← ✅"))
res.append(ok(v("148f:7601")["verdict"] == "warn" and v("2357:011e", ["rtw88_8821au"])["verdict"] == "ok" and v("046d:c52b") is None,
              "الحكم يتبع التعريف الآن: «تعمل» بلا تعريف ← ⚠️، و«لا تعمل» أخذت تعريفاً ← ✅، والقطعة غير المعروفة لا حكم لها"))

# 2) القبضات: Battletron باسم «Pro Controller»
bp = hwdb.judge_pads({"bt": [{"name": "Pro Controller", "connected": False}], "inputs": {"Pro Controller": 6}, "generic": True, "nintendo_failed": False})
nf = hwdb.judge_pads({"bt": [{"name": "Pro Controller"}], "inputs": {}, "generic": False, "nintendo_failed": True})
fine = hwdb.judge_pads({"bt": [{"name": "DualSense Wireless Controller"}], "inputs": {"DualSense Wireless Controller": 2}, "generic": True, "nintendo_failed": True})
res.append(ok(bp and bp[0]["verdict"] == "bad" and bp[0]["reconnects"] == 5 and "8BitDo" in bp[0]["tip"] and "السلك" in bp[0]["tip"]
              and nf and nf[0]["verdict"] == "bad" and not fine,
              "يد سويتش غير أصلية (التعريف العام + 6 اتصالات، أو فشل نينتندو) ← ❌ «جرّب السلك، أو PS4/PS5 أو 8BitDo»؛ وDualSense لا"))
hx = (APP / "appliance/hsef-extras").read_text(encoding="utf-8")
res.append(ok('out["pads"] = pads_state()' in hx.split("def hw_diag", 1)[1].split("\ndef ", 1)[0] and "uhid" in hx.split("def pads_state", 1)[1].split("\ndef ", 1)[0],
              "hw-diag يحمل حالة القبضات، وعدد مرات الاتصال من سجل النواة (uhid)"))

# 3) «تشخيص الأجهزة»: الحكم والسبب والحل للوايفاي والبلوتوث
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False)
db = connect(Paths(cfg["data_dir"]).db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at) VALUES ('baba',?,1,'x')", (generate_password_hash("p"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s:
    s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
diag = {"usb": [{"id": "a69c:5721", "name": "aicsemi Aic MSC", "drivers": ["usb-storage"]}], "net": [{"name": "enp1s0", "state": "UP", "wireless": False}],
        "bt": [], "rfkill": [], "pads": {"bt": [{"name": "Pro Controller"}], "inputs": {"Pro Controller": 4}, "generic": True, "nintendo_failed": True}}
sysadmin.helper = lambda *a, **k: json.loads(json.dumps(diag))
r = c.get("/api/admin/hwdiag").get_json()
kinds = {k["kind"]: k["verdict"] for k in r["known"]}
res.append(ok(kinds == {"wifi": "bad", "pad": "bad"} and r["advice"]["wifi"]["state"] == "bad" and "MT7601U" in r["advice"]["wifi"]["fix"]
              and r["advice"]["bt"]["state"] == "warn" and "UB500" in r["advice"]["bt"]["fix"],
              "«تشخيص الأجهزة»: ❌ الوايفاي مع سببه (AIC8800) وحلّه، و⚠️ البلوتوث مع حلّه، وحكم القبضة"))
dj = (APP / "static/js/apps/device.js").read_text(encoding="utf-8")
res.append(ok("r.known" in dj and "advice(r.advice && r.advice.wifi)" in dj and "advice(r.advice && r.advice.bt)" in dj, "device.js يعرض الحكم والسبب والحل"))

# 4) تنبيه في «نظرة عامة» عند وصل قطعة لا تعمل (sysfs مزيّف، بلا root)
d = T / "sys/bus/usb/devices/1-2"; d.mkdir(parents=True)
(d / "idVendor").write_text("a69c\n"); (d / "idProduct").write_text("5721\n"); (d / "product").write_text("Aic MSC\n")
hwdb._cache["t"] = 0
al = [a for a in c.get("/api/system/health").get_json()["alerts"] if a.get("hw")]
res.append(ok(len(al) == 1 and al[0]["level"] == "err" and "لا تعمل" in al[0]["title"] and "AIC8800" in al[0]["title"],
              f"تنبيه «نظرة عامة» ← «{al[0]['title'] if al else '—'}»"))
(d / "idVendor").write_text("148f\n"); (d / "idProduct").write_text("7601\n")
dd = d / "1-2:1.0"; dd.mkdir(); (T / "drv/mt7601u").mkdir(parents=True); (dd / "driver").symlink_to(T / "drv/mt7601u")
hwdb._cache["t"] = 0
al = [a for a in c.get("/api/system/health").get_json()["alerts"] if a.get("hw")]
res.append(ok(al == [], "قطعة تعمل (MT7601U بتعريفها) ← لا تنبيه"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
