"""البند 83: «هل تعمل هذه القطعة؟» — قاعدة معرفة صغيرة للعتاد المعروف مع HOME ANAB (ديبيان 13، نواة 6.12).

كل معرّف هنا منقول من مصدر موثوق (لا معرّفات مخترعة):
  - جداول التعريفات في نواة لينكس v6.12: mt7601u/usb.c، mt76x0/usb.c، mt76x2/usb.c، rtw88/rtw8821cu.c،
    rtl8xxxu/core.c (rtl8192eu_fops)، bluetooth/btusb.c («Realtek 8761BUV»).
  - RTL8812AU وRTL8811AU/RTL8821AU: جداول rtw88/rtw8812au.c وrtw8821au.c التي أُضيفت في النواة 6.13 (غير موجودة في 6.12).
  - أسماء الموديلات: usb.ids (linux-usb.org).
  - a69c (aicsemi، شريحة AIC8800): من «تشخيص الأجهزة» لقطعة AX900 حقيقية (a69c:5721 «Aic MSC»)؛ لا تعريف لها في النواة.
لإضافة قطعة: أضف معرّفها إلى قائمة شريحتها (أو أضف قائمة جديدة) بعد التحقق منه، واختبر بـ tests/test_item83.py.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

BUY = "قطعة بشريحة MT7601U أو MT7610U/MT7612U أو RTL8821CU (AC600 + Bluetooth)"

MT7601U = ["0b05:17d3", "0e8d:760a", "0e8d:760b", "13d3:3431", "13d3:3434", "148f:7601", "148f:760a", "148f:760b",
           "148f:760c", "148f:760d", "2001:3d04", "2717:4106", "2955:0001", "2955:1001", "2955:1003", "2a5f:1000", "7392:7710"]
MT7610U = ["04bb:0951", "057c:8502", "0586:3425", "07b8:7610", "0b05:17d1", "0b05:17db", "0df6:0075", "0df6:0079",
           "0e8d:7610", "0e8d:7630", "0e8d:7650", "13b1:003e", "148f:7610", "148f:761a", "2001:3d02", "2019:ab31",
           "20f4:806b", "2357:0105", "2357:010b", "2357:0123", "293c:5702", "7392:a711", "7392:c711"]
MT7612U = ["045e:02e6", "045e:02fe", "057c:8503", "0846:9014", "0846:9053", "0b05:17eb", "0b05:180b", "0b05:1833",
           "0e8d:7612", "0e8d:7632", "2c4e:0103", "7392:b711"]
RTL8821CU = ["0bda:2006", "0bda:8731", "0bda:8811", "0bda:b820", "0bda:b82b", "0bda:c80c", "0bda:c811", "0bda:c820",
             "0bda:c821", "0bda:c82a", "0bda:c82b", "2001:331d", "7392:c811", "7392:d811"]
RTL8192EU = ["0bda:818b", "0bda:818c", "2001:3312", "2001:3319", "2019:ab33", "2357:0107", "2357:0108", "2357:0109",
             "2357:0126", "2c4e:0100", "2c4e:0104"]
RTL8761BU = ["2357:0604", "0b05:190e", "2550:8761", "0bda:8771", "6655:8771", "7392:c611", "2b89:8761"]
RTL8812AU = ["0bda:8812", "0bda:881a", "0bda:881b", "0bda:881c", "0409:0408", "0411:025d", "04bb:0952", "050d:1106",
             "050d:1109", "0586:3426", "0789:016e", "07b8:8812", "0846:9051", "0b05:17d2", "0df6:0074", "0e66:0022",
             "1058:0632", "13b1:003f", "148f:9097", "1740:0100", "2001:330e", "2001:3313", "2001:3315", "2001:3316",
             "2019:ab30", "20f4:805b", "2357:0101", "2357:0103", "2357:010d", "2357:010e", "2357:010f", "2357:0122",
             "2604:0012", "7392:a822"]
RTL8821AU = ["0bda:0811", "0bda:0820", "0bda:0821", "0bda:0823", "0bda:8822", "0bda:a811", "0411:0242", "0411:029b",
             "04bb:0953", "056e:4007", "056e:400e", "056e:400f", "0846:9052", "0e66:0023", "2001:3314", "2001:3318",
             "2019:ab32", "20f4:804b", "2357:011e", "2357:011f", "2357:0120", "3823:6249", "7392:a811", "7392:a812",
             "7392:a813", "7392:b611"]

# الموديلات المشهورة (usb.ids)
MODELS = {"2357:0101": "TP-Link Archer T4U", "2357:0103": "TP-Link Archer T4UH", "2357:010d": "TP-Link Archer T4U v2",
          "2357:010e": "TP-Link Archer T4UH v2", "2357:010f": "TP-Link Archer T4UHP", "2357:011e": "TP-Link Archer T2U Nano",
          "2357:0120": "TP-Link Archer T2U Plus", "2357:0105": "TP-Link Archer T1U", "2357:010b": "TP-Link Archer T2UHP",
          "2357:0107": "TP-Link TL-WN821N v5/v6", "2357:0108": "TP-Link TL-WN822N v4", "2357:0109": "TP-Link TL-WN823N v2/v3",
          "2357:0604": "TP-Link UB500"}

# الحكم: ok = يعمل، warn = يحتاج خطوة، bad = لا يعمل مع HOME ANAB
KNOWN = [
    {"vendor": "a69c", "kind": "wifi", "chip": "AIC8800 (Wi-Fi 6 مثل AX300/AX900)", "verdict": "bad",
     "tip": f"لا تعمل مع HOME ANAB (لا تعريف لها في لينكس). أرجعها واشترِ {BUY}."},
    {"ids": RTL8812AU, "kind": "wifi", "chip": "Realtek RTL8812AU", "verdict": "bad",
     "tip": f"لا تعريف لها في نظام HOME ANAB الحالي. أرجعها واشترِ {BUY}."},
    {"ids": RTL8821AU, "kind": "wifi", "chip": "Realtek RTL8811AU/RTL8821AU", "verdict": "bad",
     "tip": f"لا تعريف لها في نظام HOME ANAB الحالي. أرجعها واشترِ {BUY}."},
    {"ids": ["0bda:1a2b"], "kind": "wifi", "chip": "Realtek (وضع «قرص التعريفات»)", "verdict": "warn",
     "tip": "تتحوّل وحدها إلى وايفاي خلال ثوانٍ. إن بقيت هكذا: أخرجها وأدخلها مرة أخرى."},
    {"ids": MT7601U, "kind": "wifi", "chip": "MediaTek MT7601U", "verdict": "ok"},
    {"ids": MT7610U, "kind": "wifi", "chip": "MediaTek MT7610U", "verdict": "ok"},
    {"ids": MT7612U, "kind": "wifi", "chip": "MediaTek MT7612U", "verdict": "ok"},
    {"ids": RTL8821CU, "kind": "wifi", "chip": "Realtek RTL8821CU/RTL8811CU (وايفاي + بلوتوث)", "verdict": "ok"},
    {"ids": RTL8192EU, "kind": "wifi", "chip": "Realtek RTL8192EU", "verdict": "ok"},
    {"ids": RTL8761BU, "kind": "bt", "chip": "Realtek RTL8761BU (بلوتوث)", "verdict": "ok"},
]
_BY_ID = {i: k for k in KNOWN for i in k.get("ids", ())}
KIND_AR = {"wifi": "وايفاي", "bt": "بلوتوث", "pad": "يد تحكم"}
PAD_BAD_TIP = "يد غير أصلية لا ترسل أزرارها. جرّب السلك، أو اشترِ يد PS4/PS5 أو 8BitDo."
NINTENDO = ("pro controller", "joy-con", "nintendo", "switch")
# البند 92: أيادٍ معروفة تعمل (سوني PS4 «Wireless Controller»، DualSense/DualShock، إكس بوكس، 8BitDo).
# إعادة اتصالها طبيعية (البند 65 يفصلها بعد مدة بلا لعب وتتصل عند الضغط)، والتعريف العام لا يخصها (يمنع hid_nintendo فقط).
KNOWN_GOOD = ("wireless controller", "dualsense", "dualshock", "sony", "playstation", "xbox", "8bitdo")


def times_ar(n: int) -> str:
    """البند 92: «مرة»، «مرتين»، «3 مرات» … «10 مرات»، «11 مرة»."""
    n = int(n)
    if n == 1:
        return "مرة"
    if n == 2:
        return "مرتين"
    if 3 <= n <= 10:
        return f"{n} مرات"
    return f"{n} مرة"


def lookup(dev_id: str) -> dict | None:
    dev_id = (dev_id or "").lower()
    return _BY_ID.get(dev_id) or next((k for k in KNOWN if k.get("vendor") and dev_id.startswith(k["vendor"] + ":")), None)


def judge_usb(usb: list) -> list[dict]:
    """لكل جهاز USB معروف: {id, name, model, kind, chip, verdict, tip}. الحكم يتبع حالة التعريف الآن:
    قطعة «لا تعمل» أخذت تعريف وايفاي/بلوتوث ← تعمل؛ وقطعة «تعمل» بلا تعريف ← تحتاج خطوة."""
    out = []
    for d in usb or []:
        k = lookup(d.get("id"))
        if not k:
            continue
        drivers = [x for x in d.get("drivers") or [] if x != "usb-storage"]
        v, tip = k["verdict"], k.get("tip", "")
        if v in ("bad", "warn") and drivers:
            v, tip = "ok", ""
        elif v == "ok" and not drivers:
            v, tip = "warn", "معروفة وتعمل مع HOME ANAB، لكن تعريفها لم يعمل الآن: أخرجها وأدخلها، أو أعد تشغيل الجهاز."
        if v == "ok" and not tip:
            tip = "تعمل مع HOME ANAB."
        out.append({"id": d["id"].lower(), "name": d.get("name") or "", "model": MODELS.get(d["id"].lower(), ""),
                    "kind": k["kind"], "chip": k["chip"], "verdict": v, "tip": tip})
    return out


def judge_pads(p: dict | None) -> list[dict]:
    """قبضات سويتش غير الأصلية (مثل Battletron باسم «Pro Controller»): تعريف نينتندو فشل، أو التعريف العام
    مع إعادة اتصال متكررة ← لا تعمل."""
    if not p:
        return []
    out = []
    # البند 96: نحكم فقط على القبضات الموصولة الآن؛ يد غير موصولة لا تُنبَّه عنها (سجل النواة يحفظ اتصالاتها القديمة)
    names = {d.get("name") or "" for d in p.get("bt") or [] if d.get("connected", True)}
    for n in sorted(x for x in names if x):
        again = (p.get("inputs") or {}).get(n, 0)
        low = n.lower()
        nin = any(w in low for w in NINTENDO)
        if not nin and any(w in low for w in KNOWN_GOOD):
            continue   # البند 92: يد سوني/إكس بوكس/8BitDo لا تُتهم بسبب إعادة الاتصال
        if (nin and p.get("nintendo_failed")) or (p.get("generic") and again >= 3):
            out.append({"id": "", "name": n, "model": "", "kind": "pad", "chip": "سويتش (غير أصلية غالباً)" if nin else "",
                        "verdict": "bad", "tip": PAD_BAD_TIP, "reconnects": max(0, again - 1)})
    return out


# ------------------------------------------------------------------ قراءة USB بلا root (للتنبيهات)
def scan_usb() -> list[dict]:
    root = Path(os.environ.get("HSEF_SYSFS_ROOT", "/")) / "sys/bus/usb/devices"
    out = []
    for d in sorted(root.glob("*")) if root.exists() else []:
        try:
            vid, pid = (d / "idVendor").read_text().strip(), (d / "idProduct").read_text().strip()
        except OSError:
            continue
        if vid == "1d6b":
            continue
        rd = lambda n: (d / n).read_text().strip() if (d / n).exists() else ""  # noqa: E731
        drivers = sorted({(i / "driver").resolve().name for i in d.glob(d.name + ":*") if (i / "driver").exists()})
        out.append({"id": f"{vid}:{pid}", "name": " ".join(x for x in (rd("manufacturer"), rd("product")) if x), "drivers": drivers})
    return out


_cache = {"t": 0.0, "v": []}


def alerts() -> list[dict]:
    """تنبيه في «نظرة عامة» ما دامت قطعة لا تعمل (أو تحتاج خطوة) موصولة."""
    if time.time() - _cache["t"] > 20:
        _cache.update(t=time.time(), v=judge_usb(scan_usb()))
    out = []
    for j in _cache["v"]:
        if j["verdict"] == "ok":
            continue
        label = j["model"] or j["chip"]
        out.append({"level": "err" if j["verdict"] == "bad" else "warn", "hw": j["id"],
                    "title": f"قطعة {KIND_AR.get(j['kind'], '')} {'لا تعمل' if j['verdict'] == 'bad' else 'تحتاج خطوة'}: {label}",
                    "text": j["tip"]})
    return out

