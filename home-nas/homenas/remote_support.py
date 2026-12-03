"""البند 81: المساعدة عن بعد.

صاحب المشروع يصنع في حسابه على Tailscale «مفتاح دعوة» مؤقتاً (مرة واحدة، ephemeral، بوسم tag:homeanab-support)
ويرسله للصديق. الصديق (مدير جهازه) يلصقه في «لوحة التحكم ← مساعدة عن بعد» ويضغط «ابدأ»:
  - root يشغّل نسخة ثانية من tailscaled للدعم فقط (hsef-extras support-start، المفتاح عبر stdin)؛
  - السيرفر يصنع «رمز دخول» من 6 أرقام يقرؤه الصديق لصاحب المشروع؛
  - صاحب المشروع يفتح عنوان الجهاز في Tailscale ← /support ← الرمز ← يدخل بحساب المدير الذي بدأ الجلسة،
    وكل ما يفعله يُكتب في «سجل النشاط» مع «(دعم عن بعد)».
النهاية: «إنهاء» أو بعد ساعتين وحدها ← support-stop (logout: العقدة تُحذف من حسابه)، وحذف الحالة، وإبطال جلسة الدعم.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import subprocess
import threading
import time

from flask import Blueprint, abort, current_app, g, jsonify, redirect, render_template, request, session

from .core import admin_required, body, current_user, get_db, get_setting, log_action, set_setting

bp = Blueprint("remote_support", __name__)

HELPER = "/usr/local/sbin/hsef-extras"
SETTING = "support_session"
DURATION = 2 * 3600            # قرار صاحب المشروع: ساعتان على الأكثر
MAX_FAILS = 5                  # بعدها يتغيّر الرمز
KEY_RE = re.compile(r"^tskey-[A-Za-z0-9_-]{8,200}$")
TAG = "(دعم عن بعد)"
_lock = threading.Lock()
_timer: threading.Timer | None = None


def available() -> bool:
    return os.environ.get("HOMENAS_APPLIANCE") == "1" and os.path.exists(HELPER)


def helper(*args, input=None, timeout=300) -> tuple[bool, str]:
    """يُستبدل في الاختبار. المفتاح يصل عبر stdin فقط، لا في قائمة البرامج ولا في السجل."""
    if not available():
        return False, "not available"
    try:
        r = subprocess.run(["sudo", "-n", HELPER, *args], capture_output=True, text=True, timeout=timeout, input=input)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    return r.returncode == 0, (r.stdout if r.returncode == 0 else (r.stderr or r.stdout)).strip()


def _scrub(msg: str) -> str:
    return re.sub(r"tskey-[A-Za-z0-9_-]+", "tskey-***", msg or "")


# ----------------------------------------------------------------------------- الحالة (في جدول الإعدادات)

def state() -> dict | None:
    try:
        st = json.loads(get_setting(SETTING) or "null")
    except ValueError:
        st = None
    return st if isinstance(st, dict) else None


def _save(st: dict | None) -> None:
    set_setting(SETTING, json.dumps(st) if st else None)


def active() -> dict | None:
    """الجلسة المفتوحة الآن (لم تنتهِ مدتها)، وإلا None."""
    st = state()
    if st and st.get("state") in ("starting", "on") and time.time() < float(st.get("until", 0)):
        return st
    return None


def session_valid(sid) -> bool:
    """تُستدعى من current_user لكل طلب في جلسة الدعم: تنتهي فور «إنهاء» أو انتهاء المدة."""
    st = active()
    return bool(st and st.get("state") == "on" and sid and secrets.compare_digest(str(st.get("sid")), str(sid)))


def is_support() -> bool:
    return bool(g.get("support"))


def _new_code() -> str:
    return f"{secrets.randbelow(10**6):06d}"


def public(st: dict | None) -> dict:
    if not st:
        return {"active": False}
    return {"active": st.get("state") in ("starting", "on") and time.time() < float(st.get("until", 0)),
            "state": st.get("state"), "error": st.get("error"),
            "code": st.get("code") if st.get("state") == "on" else None,
            "until": st.get("until"), "remaining": max(0, int(float(st.get("until", 0)) - time.time())),
            "address": st.get("address"), "dns_name": st.get("dns_name"), "by": st.get("by"), "connected": st.get("connected", 0)}


# ----------------------------------------------------------------------------- الإنهاء

def stop(app, reason: str) -> None:
    """إنهاء من أي مكان (زر، أو انتهاء المدة): root أولاً، ثم حذف الحالة فتبطل جلسة الدعم فوراً."""
    global _timer
    helper("support-stop", timeout=120)
    with app.app_context():
        st = state()
        if st:
            _save(None)
            from .core import now_iso
            try:
                db = get_db()
                db.execute("INSERT INTO logs(ts, username, ip, action, detail) VALUES (?,?,?,?,?)",
                           (now_iso(), st.get("by") or "system", None, "انتهت جلسة المساعدة عن بعد", reason))
                db.commit()
            except Exception:
                pass
    if _timer:
        _timer.cancel()
        _timer = None


def _arm(app, until: float) -> None:
    global _timer
    if _timer:
        _timer.cancel()
    _timer = threading.Timer(max(1.0, until - time.time()), lambda: stop(app, "انتهت المدة (ساعتان)"))
    _timer.daemon = True
    _timer.start()


def resume(app) -> None:
    """عند تشغيل السيرفر: جلسة انتهت مدتها أثناء التوقف تُغلق، والمفتوحة يُعاد ضبط مؤقّتها."""
    with app.app_context():
        st = state()
    if not st:
        return
    if st.get("state") == "on" and time.time() < float(st.get("until", 0)):
        _arm(app, float(st["until"]))
    else:
        threading.Thread(target=stop, args=(app, "انتهت المدة"), daemon=True).start()


# ----------------------------------------------------------------------------- لوحة التحكم (الصديق)

@bp.get("/api/support")
@admin_required
def api_status():
    st = state()
    if st and st.get("state") in ("starting", "on") and time.time() >= float(st.get("until", 0)):
        threading.Thread(target=stop, args=(current_app._get_current_object(), "انتهت المدة"), daemon=True).start()
        st = None
    out = public(st)
    out["available"] = available()
    out["support"] = is_support()      # هل هذا الطلب نفسه من جلسة الدعم؟
    out["hours"] = DURATION // 3600
    if st and st.get("state") == "on":
        ok, raw = helper("support-status", timeout=30)
        try:
            out["connected"] = int(json.loads(raw).get("peers_online") or 0) if ok else 0
        except ValueError:
            pass
    return jsonify(out)


def _start_worker(app, key: str, sid: str, user: str):
    ok, out = helper("support-start", str(DURATION), input=key + "\n", timeout=1800)
    del key
    with app.app_context():
        st = state()
        if not st or st.get("sid") != sid:
            if ok:      # أُنهيت أثناء التحضير
                helper("support-stop", timeout=120)
            return
        if not ok:
            msg = _scrub(out.splitlines()[-1] if out else "error")
            if "bad key" in msg:
                why = "المفتاح غير صحيح: انسخه كاملاً كما وصلك (يبدأ بـ tskey-)"
            elif "pkgs.tailscale.com" in msg:
                why = "لا إنترنت: تحتاج الجلسة الأولى تنزيل Tailscale"
            elif "invalid key" in msg or "expired" in msg or "not valid" in msg:
                why = "المفتاح منتهٍ أو استُعمل من قبل: اطلب مفتاحاً جديداً"
            else:
                why = "لم تبدأ الجلسة: " + msg[-200:]
            _save({"state": "error", "error": why, "sid": sid, "until": 0})
            from .core import now_iso
            get_db().execute("INSERT INTO logs(ts, username, ip, action, detail) VALUES (?,?,?,?,?)",
                             (now_iso(), user, None, "فشل بدء المساعدة عن بعد", why))
            get_db().commit()
            return
        try:
            info = json.loads(out)
        except ValueError:
            info = {}
        until = time.time() + DURATION
        st.update(state="on", code=_new_code(), until=until, fails=0, address=(info.get("ips") or [None])[0],
                  dns_name=info.get("dns_name"))
        _save(st)
    _arm(app, until)


@bp.post("/api/support/start")
@admin_required
def api_start():
    if is_support():
        abort(403, "لا يمكن بدء جلسة مساعدة من داخل جلسة مساعدة")
    if not available():
        abort(400, "هذه الميزة متاحة على جهاز HOME ANAB المخصص فقط")
    key = re.sub(r"\s+", "", str(body().get("key") or ""))
    if not KEY_RE.match(key):
        abort(400, "المفتاح غير صحيح: انسخه كاملاً كما وصلك (يبدأ بـ tskey-)")
    with _lock:
        if active():
            abort(409, "جلسة المساعدة مفتوحة الآن")
        u = current_user()
        sid = secrets.token_urlsafe(24)
        _save({"state": "starting", "sid": sid, "uid": u["id"], "by": u["username"], "started": time.time(),
               "until": time.time() + 1800})   # التحضير (وتنزيل Tailscale أول مرة) حتى نصف ساعة
    log_action("بدء المساعدة عن بعد", f"حتى {DURATION // 3600} ساعة")
    threading.Thread(target=_start_worker, args=(current_app._get_current_object(), key, sid, u["username"]),
                     daemon=True, name="support-start").start()
    return jsonify(ok=True)


@bp.post("/api/support/stop")
@admin_required
def api_stop():
    if not state():
        return jsonify(ok=True)
    log_action("إنهاء المساعدة عن بعد")
    stop(current_app._get_current_object(), "بزر «إنهاء»" + (" " + TAG if is_support() else ""))
    return jsonify(ok=True)


# ----------------------------------------------------------------------------- الدخول بالرمز (صاحب المشروع)

@bp.route("/support", methods=["GET", "POST"])
def support_login():
    from .system import server_name
    st = active()
    error = None
    if not st or st.get("state") != "on":
        return render_template("support_login.html", error="لا توجد جلسة مساعدة مفتوحة على هذا الجهاز", closed=True,
                               server_name=server_name()), 403
    if request.method == "POST":
        code = re.sub(r"\D", "", request.form.get("code", "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")))
        with _lock:
            st = active()
            if st and st.get("state") == "on" and len(code) == 6 and secrets.compare_digest(code, str(st.get("code"))):
                user = get_db().execute("SELECT * FROM users WHERE id=? AND disabled=0", (st.get("uid"),)).fetchone()
                if user:
                    session.clear()
                    session["uid"] = user["id"]
                    session["pwv"] = user["password_hash"][-12:]
                    session["support"] = st["sid"]
                    g.user, g.support = user, True
                    log_action("دخول الدعم عن بعد", request.headers.get("Tailscale-User-Login", ""), user["username"])
                    return redirect("/")
            if st:
                st["fails"] = int(st.get("fails", 0)) + 1
                detail = ""
                if st["fails"] >= MAX_FAILS:     # تخمين: الرمز يتغيّر، والصديق يرى الجديد في لوحته
                    st.update(code=_new_code(), fails=0)
                    detail = "تغيّر الرمز بعد 5 محاولات خاطئة"
                _save(st)
                log_action("رمز دعم خاطئ", detail, st.get("by"))
            error = "الرمز غير صحيح"
    return render_template("support_login.html", error=error, closed=False, server_name=server_name())
