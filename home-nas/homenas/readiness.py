"""البند 82: «فحص الجاهزية» — بطاقة واحدة في أعلى «نظرة عامة»: هل الجهاز جاهز؟ ولكل مشكلة جملة حل واحدة.

لا اتصال خارجي إلا عند ضغط «افحص الآن» (قاعدة البند 57)، ولا شيء في وضع «بدون إنترنت».
يعيد استعمال الموجود: hsef-extras readiness (الشبكة، DNS، HTTPS، الساعة، الوايفاي والبلوتوث، القبضات، الصوت، USB)،
و`system.update_info` (التحديث والتوقيع)، و`health` (SMART وRAID)، والنسخ الاحتياطي، والتفعيل، و`hwdb` (البند 83).
"""
from __future__ import annotations

import json
import shutil
import time
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime

from flask import Blueprint, jsonify

from . import hwdb
from .core import admin_required, get_db, get_setting, log_action, paths, set_setting

bp = Blueprint("readiness", __name__)
SETTING = "readiness_last"


def _row(key, label, state, text="", fix=""):
    """state: ok ✅ / warn ⚠️ / bad ❌ / none ▫️ (لم يُفحص أو لا ينطبق)."""
    return {"key": key, "label": label, "state": state, "text": text, "fix": fix if state in ("warn", "bad") else ""}


def radio_advice(wifi: list, cabled: bool, bt: dict, rfkill: list, judged: list) -> dict:
    """الوايفاي والبلوتوث: الحالة مع السبب والحل (يُستعمل في «فحص الجاهزية» وفي «تشخيص الأجهزة»)."""
    bad_wifi = [j for j in judged if j["kind"] == "wifi" and j["verdict"] != "ok"]
    blocked = lambda t: any(r.get("type") == t and (r.get("soft") or r.get("hard")) for r in rfkill or [])  # noqa: E731
    if wifi:
        names = "، ".join(w["name"] for w in wifi)
        if blocked("wlan"):
            w = ("warn", f"البطاقة {names} مقفولة", "إن كان في الجهاز مفتاح للوايفاي فشغّله، ثم أعد تشغيل الجهاز.")
        elif any(w.get("connected") for w in wifi):
            w = ("ok", f"متصل ({names})", "")
        else:
            w = ("ok", f"موجود ({names})، غير مستعمل" + (": الكابل يكفي" if cabled else ""), "")
    elif bad_wifi:
        j = bad_wifi[0]
        w = (j["verdict"], f"القطعة {j['model'] or j['chip']} ({j['id']})", j["tip"])
    elif cabled:
        w = ("none", "لا توجد بطاقة وايفاي (لا تحتاجها مع الكابل)", "")
    else:
        w = ("bad", "لا توجد بطاقة وايفاي ولا كابل", f"صِل كابل الشبكة، أو اشترِ {hwdb.BUY}.")
    adapters = (bt or {}).get("adapters") or []
    if adapters:
        if blocked("bluetooth"):
            b = ("warn", "البلوتوث مقفول", "أعد تشغيل الجهاز؛ وإن بقي مقفولاً: «الأجهزة والملحقات» ← «البلوتوث والقبضات».")
        elif (bt or {}).get("powered") is False:
            b = ("warn", "البلوتوث موجود لكنه مطفأ", "شغّله من «الأجهزة والملحقات» ← «البلوتوث والقبضات».")
        else:
            b = ("ok", "يعمل", "")
    else:
        bad_bt = [j for j in judged if j["kind"] == "bt" and j["verdict"] != "ok"]
        b = (bad_bt[0]["verdict"], f"القطعة {bad_bt[0]['chip']}", bad_bt[0]["tip"]) if bad_bt else \
            ("warn", "لا يوجد بلوتوث (القبضات اللاسلكية تحتاجه)",
             "صِل قطعة بلوتوث USB مثل TP-Link UB500، أو قطعة RTL8821CU (وايفاي + بلوتوث).")
    return {"wifi": dict(zip(("state", "text", "fix"), w)), "bt": dict(zip(("state", "text", "fix"), b))}


def _clock(raw: dict) -> dict:
    https = raw.get("https") or {}
    ntp = raw.get("ntp") or {}
    now = float(raw.get("now") or time.time())
    if https.get("date"):
        try:
            diff = now - parsedate_to_datetime(https["date"]).timestamp()
        except (TypeError, ValueError):
            diff = None
        if diff is not None:
            if abs(diff) > 300:
                m = round(abs(diff) / 60)
                txt = f"{m // 60} ساعة" if m >= 120 else f"{m} دقيقة"
                return _row("clock", "الساعة", "bad", f"الساعة {'متقدمة' if diff > 0 else 'متأخرة'} {txt}",
                            "في «النظام» ← «الوقت والتشغيل» فعّل الضبط التلقائي، أو اضبط التاريخ والساعة يدوياً.")
            return _row("clock", "الساعة", "ok", "مضبوطة (مقارنة بتوقيت GitHub)" + (" · تلقائياً (NTP)" if ntp.get("synced") else ""))
    if ntp.get("synced"):
        return _row("clock", "الساعة", "ok", "مضبوطة تلقائياً (NTP)")
    if ntp.get("on") is False:
        return _row("clock", "الساعة", "warn", "الضبط التلقائي متوقف",
                    "تأكد من التاريخ والساعة في «النظام» ← «الوقت والتشغيل».")
    return _row("clock", "الساعة", "warn", "لم تتزامن بعد مع الإنترنت",
                "إن كان التاريخ خطأ فاضبطه في «النظام» ← «الوقت والتشغيل».")


def _update(raw: dict, upd: dict | None) -> dict:
    L = "التحديث"
    if raw.get("offline"):
        return _row("update", L, "none", "لم يُفحص: وضع «بدون إنترنت» مفعّل")
    if upd is None:
        return _row("update", L, "none", "لم يُفحص: لا يصل إلى الإنترنت")
    if (upd.get("status") or {}).get("running"):
        return _row("update", L, "ok", "يجري التحديث الآن")
    if upd.get("error"):
        return _row("update", L, "warn", "تعذّر فحص التحديث: " + str(upd["error"])[:120], "افحص مرة أخرى بعد قليل.")
    cur, new = upd.get("current", ""), upd.get("latest", "")
    if upd.get("sig_blocked"):
        return _row("update", L, "bad", f"التحديث {new} مرفوض: توقيعه ليس من HOME ANAB",
                    "لا تفعل شيئاً: جهازك سليم، وانتظر التحديث التالي.")
    if upd.get("available"):
        return _row("update", L, "warn", f"يوجد تحديث {new} (الحالي {cur}) · التوقيع ✔",
                    "لوحة التحكم ← النظام ← التحديث ← «حدّث الآن».")
    sig = upd.get("signature")
    if sig and sig != "ok":
        return _row("update", L, "warn", f"النظام محدّث ({cur})، لكن ملف التحديث بلا توقيع صحيح", "افحص مرة أخرى لاحقاً.")
    return _row("update", L, "ok", f"النظام محدّث ({cur})" + (" · التوقيع ✔" if sig == "ok" else ""))


HTTPS_KIND = {"cert": "شهادة غير صالحة (قد تكون الساعة خاطئة)", "tls": "فشلت المصافحة الآمنة", "http403": "رفض 403 من الخادم",
              "http429": "رفض 429 (طلبات كثيرة)", "http": "رمز حالة غير متوقع", "timeout": "انتهت المهلة", "dns": "تعذّر DNS",
              "noaddr": "لا عنوان", "refused": "اتصال مرفوض", "badfile": "ملف غير صالح", "other": "خطأ غير معروف"}


def _source(src: dict | None) -> dict | None:
    """البند 111: «مصدر التحديث»: هل يصل الجهاز إلى raw.githubusercontent.com (المصدر الفعلي) عبر IPv4 وIPv6؟
    سطر «الإنترنت» يفحص github.com وحده ولا يجرّب IPv6، فكان يقول «سليم» والتحديث معلّق."""
    if not isinstance(src, dict) or not isinstance(src.get("IPv4"), dict):
        return None
    L = "مصدر التحديث"
    v4, v6 = src["IPv4"], src.get("IPv6") or {}
    if not v4.get("ok"):
        why = ("لا يجيب (انتهت المهلة)" if v4.get("kind") == "timeout"
               else "لا عنوان IPv4 له" if v4.get("kind") == "noaddr" else "رفض الاتصال")
        return _row("source", L, "bad", f"لا يصل إلى مصدر التحديث عبر IPv4: {why}",
                    "الإنترنت قد يعمل لكن هذا الموقع لا يُجاب: جرّب بعد قليل أو غيّر DNS في «الشبكة»، "
                    "وحدّث من فلاشة في «النظام» ← «التحديث» إن لزم.")
    ms = int(((v4.get("dns") or 0) + (v4.get("connect") or 0)) * 1000)
    h4, h6 = v4.get("https"), v6.get("https")
    if isinstance(h4, dict):   # البند 122: طلب HTTPS فعلي لملف latest.json
        if not h4.get("ok"):
            why = HTTPS_KIND.get(h4.get("kind"), "فشل طلب الملف")
            tls = "المصافحة الآمنة نجحت" if h4.get("tls") else "المصافحة الآمنة فشلت"
            return _row("source", L, "bad", f"الاتصال يصل لكن طلب ملف التحديث فشل عبر IPv4: {why} ({tls}"
                        + (f"، الحالة {h4['status']}" if h4.get("status") else "") + ")",
                        "انظر «تقرير الدعم» قسم update-net للتفاصيل؛ وحدّث من فلاشة في «النظام» ← «التحديث» إن لزم.")
        extra = f" · HTTPS {h4['status']} · {h4['bytes']} بايت"
        if h4.get("sig") not in (None, "ok", "nokeys"):
            return _row("source", L, "warn", f"الملف وصل{extra} لكن توقيعه غير صحيح ({h4['sig']})", "أعد الفحص بعد قليل.")
        if h4.get("sig") == "ok":
            extra += " · التوقيع ✔"
        if isinstance(h6, dict) and not h6.get("ok") and v6.get("ok"):
            return _row("source", L, "warn", f"يصل عبر IPv4{extra} · لكن طلب HTTPS عبر IPv6 فشل: {HTTPS_KIND.get(h6.get('kind'), 'فشل')}",
                        "التحديث يجرّب IPv4 أولاً فلا يتأثر. وإن بقيت مشكلة: أعد تشغيل الراوتر أو أطفئ IPv6 فيه.")
    else:
        extra = ""
    if v6.get("ok"):
        return _row("source", L, "ok", f"يصل عبر IPv4 وIPv6 · {ms} ms{extra}")
    if v6.get("kind") == "timeout":
        return _row("source", L, "warn", "IPv4 يصل، لكن IPv6 يعلّق (لا يعود جواب)",
                    "التحديث يجرّب IPv4 أولاً فلا يتأثر (من الإصدار 2.1.5). وإن بقيت مشكلة: أعد تشغيل الراوتر "
                    "أو أطفئ IPv6 فيه.")
    return _row("source", L, "ok", f"يصل عبر IPv4 · {ms} ms{extra} · IPv6 غير متاح (لا يؤثر)")


# البند 91: سطر DNS يقول أي خادم يُستعمل وماذا قال، والحل حسب المنفذ (الكابل أو الوايفاي)
DNS_ERR = {"timeout": "لم يجب خلال 8 ثوانٍ", "Temporary failure in name resolution": "لا يجيب أي خادم",
           "Name or service not known": "الخادم أجاب: الاسم غير معروف"}


def dns_problem(net: dict, dns: dict) -> str:
    servers = net.get("dns") or []
    if not servers:
        return "الشبكة تعمل لكن ترجمة الأسماء لا تعمل (لا يوجد خادم DNS)"
    err = str(dns.get("error") or "")
    why = next((v for k, v in DNS_ERR.items() if k in err), err[:80])
    each = [f"{x['server']} {'يجيب' if x.get('ok') else 'لا يجيب'}" for x in (dns.get("servers") or []) if x.get("ok") is not None]
    by = {"dhcpcd": "من الراوتر (dhcpcd)", "homeanab": "من HOME ANAB"}.get(net.get("dns_by") or "", "")
    return ("الشبكة تعمل لكن ترجمة الأسماء لا تعمل · DNS: " + "، ".join(servers[:3]) + (f" ({by})" if by else "")
            + (f" · {why}" if why else "") + (f" · {'، '.join(each)}" if each else ""))


def dns_fix(net: dict) -> str:
    port = "الوايفاي" if net.get("wifi") else "الكابل"
    if net.get("dns_mode") == "manual":
        return (f"«الشبكة» ← «الاتصال» ← مربع {port} ← «تغيير الطريقة»: "
                "DNS ← «من الراوتر»، أو اكتب 1.1.1.1.")
    return (f"«الشبكة» ← «الاتصال» ← مربع {port} ← «تغيير الطريقة»: "
            "DNS ← «يدوي» واكتب 1.1.1.1 (يبقى العنوان تلقائياً). وإن لم ينفع: أطفئ الراوتر وشغّله.")


def evaluate(raw: dict | None, upd: dict | None = None, arrays=None, disks=None, du=None, backup=None, act=None) -> list[dict]:
    """كل سطر: {key, label, state, text, fix}. raw = ناتج «hsef-extras readiness» (None خارج جهاز HOME ANAB)."""
    rows = []
    if raw is not None:
        net = raw.get("net") or {}
        off = bool(raw.get("offline"))
        how = "وايفاي" if net.get("wifi") else "كابل"
        if not net.get("iface"):
            rows.append(_row("net", "الشبكة", "bad", "غير متصل بالشبكة",
                             "صِل كابل الشبكة بالراوتر، أو اختر شبكة وايفاي في «الشبكة» ← «الاتصال»."))
        elif net.get("gw_ok") is False:
            rows.append(_row("net", "الشبكة", "warn", f"{how} · {net.get('ip') or '?'} · الراوتر لا يجيب",
                             "أطفئ الراوتر وشغّله، أو جرّب كابلاً/منفذاً آخر."))
        else:
            rows.append(_row("net", "الشبكة", "ok", f"{how} · {net.get('ip') or '?'}"
                             + (" · الراوتر يجيب" if net.get("gw_ok") else "")))
        dns, https = raw.get("dns"), raw.get("https")
        if off:
            rows.append(_row("dns", "DNS", "none", "لم يُفحص: وضع «بدون إنترنت» مفعّل"))
            rows.append(_row("internet", "الإنترنت", "none", "لم يُفحص: وضع «بدون إنترنت» مفعّل"))
        elif not dns:
            rows.append(_row("dns", "DNS", "none", "لم يُفحص: لا شبكة"))
            rows.append(_row("internet", "الإنترنت", "none", "لم يُفحص: لا شبكة"))
        elif not dns.get("ok"):
            rows.append(_row("dns", "DNS", "bad", dns_problem(net, dns), dns_fix(net)))
            rows.append(_row("internet", "الإنترنت", "none", "لم يُفحص: DNS لا يعمل"))
        else:
            rows.append(_row("dns", "DNS", "ok", f"{dns.get('host')}" + (f" · {dns['ms']} ms" if dns.get("ms") is not None else "")))
            h = https or {}
            if h.get("ok"):
                rows.append(_row("internet", "الإنترنت", "ok", "GitHub يجيب" + (f" · {h['ms']} ms" if h.get("ms") else "")))
            elif h.get("cert"):
                rows.append(_row("internet", "الإنترنت", "bad", "شهادة HTTPS مرفوضة",
                                 "غالباً الساعة خطأ: صحّحها في «النظام» ← «الوقت والتشغيل»، ثم افحص مرة أخرى."))
            else:
                rows.append(_row("internet", "الإنترنت", "bad", "لا يصل إلى GitHub",
                                 "تأكد أن الراوتر متصل بالإنترنت (جرّب الهاتف على الشبكة نفسها)."))
            srow = _source(raw.get("source"))
            if srow:
                rows.append(srow)
        rows.append(_clock(raw))
        rows.append(_row("offline", "وضع «بدون إنترنت»", "warn", "مفعّل: لا تحديثات ولا اتصال",
                         "إن أردت التحديث: أطفئه في «الأمان والخصوصية» ← «العمل بدون إنترنت».") if off
                    else _row("offline", "وضع «بدون إنترنت»", "ok", "غير مفعّل (الاتصال عند الطلب فقط)"))
        rows.append(_update(raw, upd))
        judged = hwdb.judge_usb(raw.get("usb") or []) + hwdb.judge_pads(raw.get("pads"))
        adv = radio_advice(raw.get("wifi") or [], bool(net.get("iface") and not net.get("wifi")), raw.get("bt") or {},
                           raw.get("rfkill") or [], judged)
        rows.append(_row("wifi", "الوايفاي", **adv["wifi"]))
        rows.append(_row("bt", "البلوتوث", **adv["bt"]))
        hw = [j for j in judged if j["kind"] != "pad"]
        if hw:
            worst = "bad" if any(j["verdict"] == "bad" for j in hw) else "warn" if any(j["verdict"] == "warn" for j in hw) else "ok"
            first = next(j for j in hw if j["verdict"] == worst)
            rows.append(_row("hw", "القطع الموصولة (USB)", worst,
                             "، ".join(f"{'✅' if j['verdict'] == 'ok' else '⚠️' if j['verdict'] == 'warn' else '❌'} {j['model'] or j['chip']}" for j in hw),
                             first["tip"]))
        p = raw.get("pads") or {}
        bt_pads = p.get("bt") or []
        on_pads = [d for d in bt_pads if d.get("connected", True)]   # البند 96: لا تنبيه عن يد غير موصولة
        nin_on = any(any(w in (d.get("name") or "").lower() for w in hwdb.NINTENDO) for d in on_pads)
        bad_pads = [j for j in judged if j["kind"] == "pad"]
        if bad_pads:
            rows.append(_row("pads", "القبضات", "bad", f"«{bad_pads[0]['name']}» تعيد الاتصال ولا تصل أزرارها"
                             + (f" ({hwdb.times_ar(bad_pads[0]['reconnects'])})" if bad_pads[0].get("reconnects") else ""), hwdb.PAD_BAD_TIP))
        elif p.get("generic") and nin_on:
            rows.append(_row("pads", "القبضات", "warn", "التعريف العام لأيادي سويتش مفعّل",
                             "إن كانت يدك أصلية فأرجع تعريف نينتندو من التلفاز: الإعدادات ← يد التحكم ← تشخيص اليد."))
        elif p.get("nintendo_failed") and nin_on:
            rows.append(_row("pads", "القبضات", "warn", "تعريف نينتندو رفض يداً (غالباً غير أصلية)", hwdb.PAD_BAD_TIP))
        elif bt_pads:
            rows.append(_row("pads", "القبضات", "ok", f"{len(bt_pads)} مقترنة · {len(on_pads)} متصلة"
                             + ("" if on_pads else " (لا قبضة متصلة الآن، وهذا طبيعي)")))
        else:
            rows.append(_row("pads", "القبضات", "none", "لا توجد قبضة مقترنة"))
        mons = raw.get("monitors") or []
        outs = ((raw.get("audio") or {}).get("outputs")) or []
        live = [o for o in outs if o.get("active") and o.get("plugged")]
        if not mons:
            rows.append(_row("audio", "صوت التلفاز", "warn", "لا يوجد تلفاز يدعم الصوت على HDMI",
                             "تأكد أن التلفاز موصول بالـHDMI ومشغّل، ثم افحص مرة أخرى."))
        elif not live:
            rows.append(_row("audio", "صوت التلفاز", "bad", f"التلفاز {mons[0].get('name') or ''} موصول لكن الصوت لا يخرج منه",
                             "في «التلفاز والشاشة والصوت» ← «الشاشة والصوت» اختر مخرج الصوت HDMI، ثم افحص مرة أخرى."))
        else:
            rows.append(_row("audio", "صوت التلفاز", "ok", f"{live[0].get('name') or 'HDMI'}" + (f" · {mons[0]['name']}" if mons[0].get("name") else "")))
    # الأقراص
    arrays, disks = arrays or [], disks or []
    bad_raid = [a["name"] for a in arrays if not a.get("healthy")]
    failed = [d["name"] for d in disks if d.get("passed") is False]
    worn = [d["name"] for d in disks if (d.get("reallocated") or 0) > 0 or (d.get("pending") or 0) > 0]
    pct = int(du.used * 100 / du.total) if du and du.total else None
    if bad_raid or failed:
        rows.append(_row("disks", "الأقراص", "bad", "، ".join([f"RAID {x} متدهور" for x in bad_raid] + [f"القرص {x} يوشك على التعطّل" for x in failed]),
                         "انسخ بياناتك احتياطياً الآن واستبدل القرص المعطّل («التخزين»)."))
    elif worn:
        rows.append(_row("disks", "الأقراص", "warn", f"علامات تلف على {'، '.join(worn)}", "راقب القرص وتأكد أن النسخ الاحتياطي يعمل."))
    elif pct is not None and pct > 90:
        rows.append(_row("disks", "الأقراص", "warn", f"المساحة أوشكت على الامتلاء ({pct}%)",
                         "احذف ما لا تحتاجه («ماذا يشغل المساحة؟»)، أو أضف قرصاً."))
    else:
        parts = [f"{len(disks)} {'قرص' if len(disks) == 1 else 'أقراص'}"] if disks else []
        if any(d.get("smart") for d in disks):
            parts.append("SMART سليم")
        if arrays:
            parts.append("RAID سليم")
        if pct is not None:
            parts.append(f"المستعمل {pct}%")
        rows.append(_row("disks", "الأقراص", "ok", " · ".join(parts) or "سليمة"))
    # النسخ الاحتياطي
    b = backup or {}
    if not b.get("enabled"):
        if b.get("canceled"):   # البند 95: ألغاه المدير بنفسه ← لا تذكير
            rows.append(_row("backup", "النسخ الاحتياطي", "none", "ملغى بقرارك"))
        else:
            rows.append(_row("backup", "النسخ الاحتياطي", "warn", "غير مضبوط",
                             "في «النسخ الاحتياطي» اختر قرص USB وفعّل النسخ اليومي."))
    elif b.get("connected") is False:   # البند 95: القرص غير موصول الآن ← ليس تنبيهاً
        rows.append(_row("backup", "النسخ الاحتياطي", "none", "قرص النسخ غير موصول الآن (ينسخ حين تصله)"))
    elif b.get("last") and not b["last"].get("ok"):
        rows.append(_row("backup", "النسخ الاحتياطي", "bad", "فشل آخر نسخ", "تأكد أن قرص النسخ موصول، ثم «انسخ الآن» في «النسخ الاحتياطي»."))
    elif not b.get("last_success") or datetime.fromisoformat(b["last_success"]) < datetime.now() - timedelta(days=3):
        rows.append(_row("backup", "النسخ الاحتياطي", "warn", "لا نسخة ناجحة منذ أكثر من 3 أيام" if b.get("last_success") else "مضبوط، ولا توجد نسخة بعد",
                         "صِل قرص النسخ واضغط «انسخ الآن» في «النسخ الاحتياطي»."))
    else:
        rows.append(_row("backup", "النسخ الاحتياطي", "ok", f"آخر نسخة ناجحة: {b['last_success'][:16].replace('T', ' ')}"))
    # التفعيل
    a = act or {}
    st = a.get("state")
    if st == "free":
        rows.append(_row("activation", "التفعيل", "ok", "مفعّل"))
    elif st == "active":
        rows.append(_row("activation", "التفعيل", "warn" if a.get("warn") else "ok", f"مفعّل · باقي {a.get('days_left')} يوماً",
                         "جدّد قبل الانتهاء من «النظام» ← «التفعيل»."))
    elif st == "trial":
        rows.append(_row("activation", "التفعيل", "warn", f"تجربة: باقي {a.get('days_left')} يوماً",
                         "أرسل رقم الجهاز للبائع من «التفعيل» لتحصل على كود."))
    elif st == "expired":
        rows.append(_row("activation", "التفعيل", "bad", "منتهٍ: توقفت التحديثات", "أرسل رقم الجهاز للبائع من «التفعيل» لتحصل على كود جديد."))
    else:
        rows.append(_row("activation", "التفعيل", "none", "—"))
    return rows


# ------------------------------------------------------------------ الواجهة البرمجية
def _raw():
    from .sysadmin import available, helper
    return helper("readiness", timeout=90, as_json=True) if available() else None


def _update_info():
    from .system import update_info
    return update_info()


def run() -> dict:
    from . import activation, health
    from .backup import backup_engine, is_connected
    db = get_db()
    raw = _raw()
    upd = None
    if raw is not None and not raw.get("offline") and (raw.get("https") or {}).get("ok"):
        try:
            upd = _update_info()
        except Exception as e:  # noqa: BLE001
            upd = {"error": str(e)}
    try:
        du = shutil.disk_usage(paths().data)
    except OSError:
        du = None
    bset = backup_engine().settings(db)
    bset["connected"] = is_connected(db, bset)
    rows = evaluate(raw, upd, health.raid_arrays(), health.smart_disks(force=True), du, bset, activation.status(db))
    out = {"t": datetime.now().isoformat(timespec="seconds"), "rows": rows, "appliance": raw is not None,
           "bad": sum(r["state"] == "bad" for r in rows), "warn": sum(r["state"] == "warn" for r in rows)}
    set_setting(SETTING, json.dumps(out, ensure_ascii=False))
    get_db().commit()
    return out


@bp.get("/api/admin/readiness")
@admin_required
def api_last():
    """آخر نتيجة محفوظة (بلا فحص جديد وبلا أي اتصال)؛ last = null ← لم يُفحص الجهاز بعد (دعوة «افحص جاهزية الجهاز»)."""
    try:
        last = json.loads(get_setting(SETTING) or "null")
    except ValueError:
        last = None
    return jsonify(last=last)


@bp.post("/api/admin/readiness")
@admin_required
def api_run():
    out = run()
    log_action("فحص الجاهزية", f"{out['bad']} ❌ · {out['warn']} ⚠️")
    return jsonify(out)
