"""إعدادات الجهاز (v1.3): عنوان IP ثابت، الوايفاي، الوقت، وضع بدون إنترنت، البلوتوث.

كل التغييرات على النظام تمر عبر المساعد الجذري hsef-extras، ويتحقق هو من كل قيمة.
"""
from __future__ import annotations

import json
import os
import re
import subprocess

import ipaddress
import time

from flask import Blueprint, abort, g, jsonify, request

from .core import admin_required, body, current_user, log_action

bp = Blueprint("sysadmin", __name__)
HELPER = "/usr/local/sbin/hsef-extras"
APPLIANCE = os.environ.get("HOMENAS_APPLIANCE") == "1"
OFFLINE_FLAG = "/etc/homenas/offline"


def available() -> bool:
    return APPLIANCE and os.path.exists(HELPER)


def helper(*args, timeout=120, stdin: str | None = None, as_json=False):
    if not available():
        abort(400, "متاح على جهاز HOME ANAB المخصص فقط")
    try:
        r = subprocess.run(["sudo", "-n", HELPER, *args], capture_output=True, text=True, timeout=timeout, input=stdin)
    except subprocess.TimeoutExpired:
        abort(504, "انتهت المهلة")
    if r.returncode != 0:
        abort(400, (r.stderr or r.stdout).strip().replace("hsef-extras: ", "") or "error")
    if as_json:
        try:
            return json.loads(r.stdout or "null")
        except ValueError:
            abort(500, "bad helper output")
    return r.stdout


def is_offline() -> bool:
    return os.path.exists(OFFLINE_FLAG)


# ------------------------------------------------------------------ الشبكة والوقت
@bp.get("/api/admin/device")
@admin_required
def api_device():
    if not available():
        return jsonify(available=False)
    from .core import get_setting
    return jsonify(available=True, net=helper("net-status", as_json=True), sys=helper("sys-status", as_json=True),
                   weather=get_setting("tv_weather") == "1")


@bp.get("/api/admin/net/diag")
@admin_required
def api_net_diag():
    """البند 33: فحص الكابل (عدد الانقطاعات منذ التشغيل، والكرت، وآخر رسائل النظام)."""
    if not available():
        return jsonify(available=False)
    return jsonify(available=True, **(helper("net-diag", as_json=True) or {}))


# ------------------------------------------------------------------ البند 48: سرعة الإقلاع
_UNITS = {"s": 1, "ms": 0.001, "us": 0.000001, "µs": 0.000001, "min": 60, "h": 3600}
NAMES = {"homenas.service": "برنامج السيرفر", "hsef-tv.service": "شاشة التلفاز", "networking.service": "الشبكة",
         "ifupdown-wait-online.service": "انتظار الشبكة", "systemd-networkd-wait-online.service": "انتظار الشبكة",
         "docker.service": "محرك التطبيقات", "containerd.service": "محرك التطبيقات", "smbd.service": "قرص الشبكة (SMB)",
         "apt-daily.service": "تحديثات ديبيان", "apt-daily-upgrade.service": "تحديثات ديبيان", "hsef-fw.service": "التعريفات",
         "mdadm-last-resort@.service": "الأقراص", "systemd-fsck-root.service": "فحص القرص", "plymouth-quit-wait.service": "الشعار"}


def _secs(txt: str) -> float:
    """«1min 2.345s» أو «812ms» ← ثوانٍ."""
    import re
    return round(sum(float(n) * _UNITS.get(u, 1) for n, u in re.findall(r"([\d.]+)\s*(min|ms|us|µs|s|h)\b", txt)), 2)


def parse_boot(summary: str, blame: str) -> dict:
    import re
    out = {"total": None, "parts": {}, "slow": []}
    line = next((ln for ln in summary.splitlines() if "Startup finished" in ln), "")
    for val, part in re.findall(r"([\d.]+(?:min|ms|us|µs|s)(?:\s[\d.]+(?:ms|s))?)\s*\((\w+)\)", line):
        out["parts"][part] = _secs(val)
    m = re.search(r"=\s*(.+)$", line)
    if m:
        out["total"] = _secs(m.group(1))
    for ln in blame.splitlines():
        m = re.match(r"\s*((?:[\d.]+\s*(?:h|min|ms|us|µs|s)\s*)+)\s+(\S+)$", ln)
        if m:
            unit = m.group(2)
            out["slow"].append({"unit": unit, "secs": _secs(m.group(1)), "name": NAMES.get(unit, NAMES.get(re.sub(r"@.*\.service$", "@.service", unit), ""))})
        if len(out["slow"]) >= 6:
            break
    return out


@bp.get("/api/admin/boot-time")
@admin_required
def api_boot_time():
    """كم ثانية أخذ الإقلاع، وأبطأ الخدمات (systemd-analyze لا يحتاج root)."""
    def run(*a):
        try:
            return subprocess.run(["systemd-analyze", *a, "--no-pager"], capture_output=True, text=True, timeout=20).stdout
        except Exception:  # noqa: BLE001
            return ""
    summary = run("time")
    if "Startup finished" not in summary:
        return jsonify(available=False, busy="boot" in summary.lower() or not summary)
    return jsonify(available=True, **parse_boot(summary, run("blame")))


@bp.post("/api/admin/fw-install")
@admin_required
def api_fw_install():
    return jsonify(helper("fw-install", timeout=3000, as_json=True))


@bp.post("/api/admin/audio-fix")
@admin_required
def api_audio_fix():
    return jsonify(helper("audio-fix", timeout=2400, as_json=True))


@bp.get("/api/admin/hwdiag")
@admin_required
def api_hwdiag():
    """البند 83: مع حكم كل قطعة معروفة (known)، وسبب وحل للوايفاي والبلوتوث (advice)."""
    from .hwdb import judge_pads, judge_usb
    from .readiness import radio_advice
    r = helper("hw-diag", timeout=60, as_json=True) or {}
    known = judge_usb(r.get("usb") or []) + judge_pads(r.get("pads"))
    wifi = [{"name": n["name"], "connected": n.get("state") == "UP"} for n in r.get("net") or [] if n.get("wireless")]
    cabled = any(n.get("state") == "UP" and not n.get("wireless") for n in r.get("net") or [])
    bt = {"adapters": r.get("bt") or [], "powered": None}
    return jsonify(**r, known=known, advice=radio_advice(wifi, cabled, bt, r.get("rfkill") or [], known))


IP = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")
IFACE = re.compile(r"^[A-Za-z0-9_.-]{1,15}$")


@bp.post("/api/admin/net")
@admin_required
def api_net_set():
    d = body()
    # البند 91: المنفذ (الكابل أو الوايفاي)؛ بلا منفذ = الكابل كما كان
    port = str(d.get("iface") or "").strip()
    if port and not IFACE.match(port):
        abort(400, "منفذ غير صحيح")
    extra = [port] if port else []
    if d.get("mode") == "dhcp":
        # البند 91: «تلقائي» مع DNS يدوي (مثل 1.1.1.1)، أو DNS من الراوتر
        dns = ",".join(x.strip() for x in str(d.get("dns") or "").split(",") if IP.match(x.strip())) if d.get("dns_mode") == "manual" else ""
        if d.get("dns_mode") == "manual" and not (dns and port):
            abort(400, "اكتب عنوان DNS صحيحاً، مثل 1.1.1.1")
        helper("net-set", "dhcp", *extra, *([dns] if dns else []))
    else:
        ip, gw = str(d.get("ip", "")).strip(), str(d.get("gateway", "")).strip()
        prefix = str(d.get("prefix") or "24").strip()
        dns = ",".join(x.strip() for x in str(d.get("dns") or "").split(",") if IP.match(x.strip()))
        if not (IP.match(ip) and IP.match(gw) and prefix.isdigit()):
            abort(400, "تحقق من العنوان والبوابة")
        if d.get("dns_mode") == "router":   # البند 145: خوادم الراوتر الفعلية (يحفظها المساعد) لا عنوان البوابة
            dns = "@router"
        helper("net-set", "static", ip, prefix, gw, dns or gw, *extra)
    log_action("تغيير إعدادات الشبكة", " ".join(x for x in (d.get("mode", "static"), port) if x))
    return jsonify(ok=True)


NET_PENDING_FILE = os.environ.get("HOMENAS_NET_PENDING", "/run/hsef-net-pending.json")


def net_pending_info() -> dict | None:
    """البند 145: تغيير الشبكة المعلَّق (من الملف الذي يكتبه المساعد) مع الثواني المتبقية قبل الرجوع التلقائي."""
    try:
        with open(NET_PENDING_FILE, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict):
        return None
    ts, wait = d.get("ts"), d.get("wait") or 180
    left = max(0, int(ts + wait - time.time())) if isinstance(ts, (int, float)) else None
    if left is not None and ts + wait < time.time() - 60:
        return None   # ملف قديم بقي بعد رجوع لم يمسحه
    return {"iface": d.get("iface"), "mode": d.get("mode"), "ip": d.get("ip"), "left": left}


def net_auto_confirm_ok(pend, host, remote, user, proxied=False) -> bool:
    """البند 145: وصول المدير (بجلسة صالحة) إلى لوحة التحكم من العنوان الجديد المعلَّق يثبت أن الاتصال يعمل.
    صارم: عنوان ثابت معلَّق فقط، والطلب موجَّه إلى هذا العنوان نفسه، من جهاز في الشبكة (لا loopback ولا وسيط)."""
    try:
        if not pend or pend.get("mode") != "static" or not pend.get("ip") or proxied:
            return False
        if not user or not user["is_admin"]:
            return False
        h = str(host or "").strip()
        h = h.rsplit(":", 1)[0] if h.count(":") == 1 else h
        if h != pend["ip"]:
            return False
        r = ipaddress.ip_address(str(remote or ""))
        return not (r.is_loopback or r.is_unspecified)
    except ValueError:
        return False


@bp.before_app_request
def net_auto_confirm():
    if not available() or not os.path.exists(NET_PENDING_FILE):
        return None
    pend = net_pending_info()
    if not pend or pend.get("mode") != "static":
        return None
    try:
        user = current_user()
    except Exception:   # noqa: BLE001  لا نُفشل أي طلب بسبب هذا
        return None
    if g.get("support"):   # جلسة الدعم عن بُعد لا تؤكد
        return None
    proxied = bool(request.headers.get("X-Forwarded-For") or request.headers.get("X-Real-IP") or request.headers.get("Forwarded"))
    if net_auto_confirm_ok(pend, request.host, request.remote_addr, user, proxied):
        try:
            helper("net-confirm")
            log_action("تأكيد عنوان الشبكة الجديد تلقائياً")
        except Exception:   # noqa: BLE001
            pass
    return None


@bp.get("/api/admin/net/pending")
@admin_required
def api_net_pending():
    return jsonify(pending=net_pending_info() if available() else None)


@bp.post("/api/admin/net/confirm")
@admin_required
def api_net_confirm():
    helper("net-confirm")
    log_action("تأكيد عنوان الشبكة الجديد")
    return jsonify(ok=True)


@bp.post("/api/admin/time")
@admin_required
def api_time():
    v = str(body().get("datetime") or "").strip().replace("T", " ")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}(:\d{2})?", v):
        abort(400, "تاريخ أو وقت غير صالح")
    helper("time-set", v)
    log_action("ضبط الوقت يدوياً", v)
    return jsonify(ok=True)


@bp.post("/api/admin/ntp")
@admin_required
def api_ntp():
    """البند 122: «وقت الإنترنت»: مزامنة الساعة تلقائياً مع خوادم الوقت. الافتراضي لم يتغيّر؛ وهو اتصال خارجي فيشرحه الواجهة (البند 57)."""
    on = bool(body().get("on"))
    if on and is_offline():
        abort(400, "وضع «بدون إنترنت» مفعّل: أوقفه أولاً لتشغيل وقت الإنترنت")
    helper("ntp", "on" if on else "off")
    log_action("وقت الإنترنت", "تشغيل" if on else "إيقاف")
    return jsonify(ok=True)


@bp.post("/api/admin/ntp/sync")
@admin_required
def api_ntp_sync():
    helper("ntp-sync")
    log_action("مزامنة الوقت الآن")
    return jsonify(ok=True)


@bp.post("/api/admin/offline")
@admin_required
def api_offline():
    on = bool(body().get("on"))
    helper("offline", "on" if on else "off")
    log_action("وضع بدون إنترنت", "تشغيل" if on else "إيقاف")
    return jsonify(ok=True)


@bp.post("/api/admin/auto-updates")
@admin_required
def api_auto_updates():
    """البند 57: تحديثات الأمان التلقائية من ديبيان (مطفأة افتراضياً حتى لا يتصل الجهاز بأي جهة وحده)."""
    on = bool(body().get("on"))
    helper("auto-updates", "on" if on else "off")
    log_action("تحديثات الأمان التلقائية", "تشغيل" if on else "إيقاف")
    return jsonify(ok=True)


@bp.post("/api/admin/weather")
@admin_required
def api_weather():
    """البند 57: الطقس على التلفاز (من Open-Meteo، مطفأ افتراضياً). نفس إعداد «الطقس» في إعدادات التلفاز."""
    from .core import set_setting
    on = bool(body().get("on"))
    set_setting("tv_weather", "1" if on else "0")
    log_action("الطقس على التلفاز", "تشغيل" if on else "إيقاف")
    return jsonify(ok=True)


# ------------------------------------------------------------------ الوايفاي
@bp.post("/api/admin/wifi/install")
@admin_required
def api_wifi_install():
    helper("wifi-install", timeout=3600)
    return jsonify(ok=True)


@bp.get("/api/admin/wifi/scan")
@admin_required
def api_wifi_scan():
    return jsonify(networks=helper("wifi-scan", timeout=60, as_json=True))


@bp.post("/api/admin/wifi")
@admin_required
def api_wifi_connect():
    d = body()
    ssid = str(d.get("ssid") or "").strip()
    if not ssid:
        abort(400, "اختر شبكة")
    helper("wifi-connect", ssid, stdin=str(d.get("password") or ""), timeout=120)
    log_action("الاتصال بالوايفاي", ssid)
    return jsonify(ok=True)


@bp.post("/api/admin/wifi/options")
@admin_required
def api_wifi_options():
    """البند 127: توفير الطاقة (مطفأ افتراضياً) والنطاق (تلقائي/5 أولاً/2.4 فقط) وبلد التنظيم (تلقائي أو رمز من حرفين)."""
    d = body()
    band = {"auto": "auto", "5": "5", "24": "24"}.get(str(d.get("band") or "auto"))
    country = str(d.get("country") or "auto").strip().upper() if str(d.get("country") or "auto").lower() != "auto" else "auto"
    if band is None or not (country == "auto" or re.fullmatch(r"[A-Z]{2}", country)):
        abort(400, "خيار غير صحيح")
    helper("wifi-options", "on" if d.get("power_save") else "off", band, country, timeout=60)
    log_action("خيارات الوايفاي", f"{'توفير الطاقة' if d.get('power_save') else 'بلا توفير طاقة'} · {band} · {country}")
    return jsonify(ok=True)


@bp.delete("/api/admin/wifi")
@admin_required
def api_wifi_forget():
    helper("wifi-forget", timeout=60)
    return jsonify(ok=True)


# ------------------------------------------------------------------ البلوتوث
MAC = re.compile(r"^[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){5}$")


@bp.get("/api/admin/bt")
@admin_required
def api_bt():
    if not available():
        return jsonify(available=False)
    return jsonify(available=True, **helper("bt-status", as_json=True))


@bp.get("/api/admin/pad/diag")
@admin_required
def api_pad_diag():
    if not available():
        return jsonify(available=False)
    return jsonify(available=True, **helper("pad-diag", timeout=60, as_json=True))


@bp.post("/api/admin/bt/<action>")
@admin_required
def api_bt_action(action):
    mac = str(body().get("mac") or "")
    if action == "install":
        helper("bt-install", timeout=1800)
    elif action == "scan":
        helper("bt-scan", timeout=60)
    elif action == "pairpad":   # البند 49: ابحث عن يد في وضع الربط واربطها وحدك
        r = helper("bt-pair-pad", timeout=150, as_json=True) or {}
        log_action("بلوتوث", f"ربط يد {r.get('name', '')} {r.get('mac', '')}")
        return jsonify(available=True, paired=r, **helper("bt-status", as_json=True))
    elif action in ("pair", "remove"):
        if not MAC.match(mac):
            abort(400)
        helper(f"bt-{action}", mac, timeout=150)
        log_action("بلوتوث", f"{action} {mac}")
    else:
        abort(404)
    return jsonify(available=True, **helper("bt-status", as_json=True))
