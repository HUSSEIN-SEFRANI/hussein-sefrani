"""تسجيل الدخول، الحساب الشخصي، لوحة التحكم (المستخدمون والمجلدات والإعدادات والسجلات)، ومراقب النظام."""
from __future__ import annotations

import json
import os
import platform
import re
import secrets
import shutil
import socket
import time
from datetime import datetime
from pathlib import Path

from flask import (Blueprint, abort, current_app, g, jsonify, redirect, render_template, request, session,
                   url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from .core import (islamic_hidden_folder, FFMPEG, admin_required, heic_supported, body, current_user, get_db, get_setting, home_dir,
                   human_size, log_action, login_required, now_iso, paths, set_setting, setup_code_file)
from .network import on_change, on_password, on_user_deleted
from .photos import indexer
from .activation import summary as activation_summary
from .storage import folder_place, pool_mount

try:
    import psutil
except ImportError:  # pragma: no cover
    psutil = None

bp = Blueprint("auth", __name__)
STARTED = time.time()
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.\-]{2,32}$")
RESERVED_NAMES = {"home", "homes", "backup", "@system", "#recycle", "anab server file"}


def server_name() -> str:
    return get_setting("server_name") or "HOME ANAB"


LOGIN_BG_COUNT = 10   # البند 114: صور static/img/login/NN.jpg
LOGIN_BG_NAMES = ["sunset", "moon", "night", "sunset-green", "sunset-blue", "sunset-rose",
                  "moon-gold", "moon-green", "night-teal", "night-amber"]


def login_bg() -> int:
    """رقم خلفية صفحة الدخول (1..10): ما اختاره المدير، وإلا واحدة ثابتة من اسم الجهاز (جهازان باسمين مختلفين = خلفيتان مختلفتان)."""
    v = get_setting("login_bg")
    if v and v.isdigit() and 1 <= int(v) <= LOGIN_BG_COUNT:
        return int(v)
    import zlib
    return zlib.crc32(server_name().encode()) % LOGIN_BG_COUNT + 1


def user_count() -> int:
    return get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0]


def start_session(user):
    session.clear()
    session["uid"] = user["id"]
    session["pwv"] = user["password_hash"][-12:]
    session.permanent = True


def check_password_strength(pw: str):
    if len(pw or "") < 6:
        abort(400, "كلمة المرور يجب أن تكون 6 أحرف على الأقل")


# ==========================================================================
# الدخول والإعداد الأول
# ==========================================================================

_failed: dict[str, list[float]] = {}


def _sync_smb(user, password: str):
    """البند 31: عند كل دخول نعرف كلمة السر، فنضبطها في سامبا (قرص الشبكة) لتطابق كلمة سر الواجهة دائماً:
    بعد استيراد من جهاز آخر، أو إن كان في سامبا كلمة سر قديمة من أول إعداد للجهاز. عملية سريعة، والدخول نادر."""
    try:
        from .network import on_password
        on_password(user["id"], user["username"], password)
    except Exception as exc:  # pragma: no cover - الدخول لا يفشل بسبب قرص الشبكة
        print(f"[smb] {exc}")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if user_count() == 0:
        return redirect(url_for("auth.setup"))
    error = None
    if request.method == "POST":
        ip = request.remote_addr or "?"
        now = time.time()
        attempts = [t for t in _failed.get(ip, []) if now - t < 600]
        username = (request.form.get("username") or "").strip()
        user = get_db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if len(attempts) >= 10:
            error = "محاولات خاطئة كثيرة. انتظر 10 دقائق."
        elif user and not user["disabled"] and check_password_hash(user["password_hash"],
                                                                    request.form.get("password", "")):
            _failed.pop(ip, None)
            start_session(user)
            _sync_smb(user, request.form.get("password", ""))
            log_action("تسجيل دخول", "", user["username"])
            nxt = request.args.get("next") or "/"
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else "/")
        else:
            attempts.append(now)
            _failed[ip] = attempts
            error = "اسم المستخدم أو كلمة المرور غير صحيحة"
            log_action("فشل تسجيل الدخول", username, username or "?")
    from .remote_support import active as support_active
    st = support_active()
    return render_template("login.html", error=error, server_name=server_name(), login_bg=login_bg(), support_open=bool(st and st.get("state") == "on"))


@bp.route("/setup", methods=["GET", "POST"])
def setup():
    if user_count() > 0:
        return redirect(url_for("auth.login"))
    from . import activation
    code_file = setup_code_file(paths())   # ملف قديم من إصدارات سابقة، يُحذف بعد الإعداد
    error = None
    # الإعداد الأول بدون رمز إعداد (بطلب صاحب المشروع): كل نسخة تبدأ بتجربة مجانية، ثم كود تفعيل لكل جهاز.
    # كود التفعيل اختياري هنا: يأتي من رابط البائع (‎/activate?c=…) أو يُلصق في الصفحة.
    act_code = (request.values.get("act_code") or request.values.get("c") or "").strip()
    act = {"st": activation.status(), "act_code": activation.clean_code(act_code) if act_code else ""}
    # البند 85: الاسم الذي اختير في المثبّت (hostname) هو اسم الجهاز الافتراضي هنا، فاسم واحد للاثنين
    host0 = socket.gethostname().split(".")[0].lower()
    act["default_name"] = host0 if APPLIANCE and HOST_RE.match(host0) and host0 not in DEFAULT_HOSTS else "HOME ANAB"
    act["server_name"] = "HOME ANAB"
    if request.method == "POST":
        ip = request.remote_addr or "?"
        attempts = [t for t in _failed.get(ip, []) if time.time() - t < 600]
        if act_code:
            if len(attempts) >= 10:
                return render_template("setup.html", error="محاولات خاطئة كثيرة. انتظر 10 دقائق.", **act), 429
            ok, msg = activation.activate(act_code)
            if not ok:
                _failed[ip] = attempts + [time.time()]
                return render_template("setup.html", error=msg, **act), 400
        username = (request.form.get("username") or "").strip()
        pw = request.form.get("password", "")
        if not USERNAME_RE.match(username) or username.lower() in RESERVED_NAMES:
            error = "اسم المستخدم: أحرف إنجليزية وأرقام فقط (2-32)"
        elif len(pw) < 6:
            error = "كلمة المرور يجب أن تكون 6 أحرف على الأقل"
        elif pw != request.form.get("password2"):
            error = "كلمتا المرور غير متطابقتين"
        else:
            db = get_db()
            db.execute("INSERT INTO users(username, password_hash, is_admin, api_token, created_at)"
                       " VALUES (?,?,1,?,?)",
                       (username, generate_password_hash(pw), secrets.token_urlsafe(24), now_iso()))
            set_setting("islamic_content", "0" if request.form.get("islamic") == "0" else "1")   # البند 120
            name = clean_display(request.form.get("server_name"))
            if name:
                set_setting("server_name", name)
                host = suggest_hostname(name)
                if APPLIANCE and name != act["default_name"] and host != host0 and not host_taken(host):
                    if _extras("host-set", host, timeout=60)[0]:   # البند 85: اسم الشبكة يتبع الاسم الجديد
                        _mdns_cache.update(t=0, name=None)
            db.commit()
            home_dir(username)
            user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            start_session(user)
            log_action("الإعداد الأول", "إنشاء حساب المدير", username)
            indexer().enqueue(f"u:{user['id']}")
            code_file.unlink(missing_ok=True)
            on_password(user["id"], username, pw)
            tz = (request.form.get("tz") or "").strip()
            if tz and APPLIANCE:
                set_timezone(tz)
            return redirect("/")
    return render_template("setup.html", error=error, **act)


@bp.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@bp.get("/manifest.webmanifest")
def manifest():
    """يجعل HOME ANAB قابلاً للتثبيت كتطبيق (إضافة إلى الشاشة الرئيسية)."""
    name = server_name()
    data = {
        "name": name, "short_name": name, "start_url": "/", "scope": "/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": "#581c87", "dir": "auto",
        "icons": [{"src": "/static/img/icon.png", "sizes": "180x180", "type": "image/png"},
                  {"src": "/static/img/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}],
        "shortcuts": [{"name": "Photos", "url": "/?app=photos"}, {"name": "Files", "url": "/?app=files"}],
    }
    return current_app.response_class(json.dumps(data, ensure_ascii=False), mimetype="application/manifest+json")


@bp.get("/sw.js")
def service_worker():
    resp = current_app.send_static_file("js/sw.js")
    resp.headers["Service-Worker-Allowed"] = "/"
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@bp.get("/")
@login_required
def desktop():
    from .cameras import viewers
    from .profile import look
    user = current_user()
    return render_template("desktop.html", server_name=server_name(),
                           me={"id": user["id"], "username": user["username"], "is_admin": bool(user["is_admin"]),
                               "cameras": user["id"] in viewers(), **look(user),
                               "parent": bool(user["is_admin"] or (user["tv_role"] or "") == "adult"),
                               "support": bool(g.get("support")),   # البند 81: جلسة مساعدة عن بعد
                               **({"activation": activation_summary()} if user["is_admin"] else {})})


# ==========================================================================
# الحساب الشخصي
# ==========================================================================

@bp.get("/api/me")
@login_required
def api_me():
    u = current_user()
    # البند 81: رمز API يبقى بعد انتهاء الجلسة، فلا تراه جلسة الدعم
    return jsonify(id=u["id"], username=u["username"], is_admin=bool(u["is_admin"]),
                   api_token=None if g.get("support") else u["api_token"], server_name=server_name())


@bp.post("/api/me/password")
@login_required
def api_me_password():
    u = current_user()
    data = body()
    if not check_password_hash(u["password_hash"], data.get("old", "")):
        abort(400, "كلمة المرور الحالية غير صحيحة")
    check_password_strength(data.get("new"))
    db = get_db()
    new_hash = generate_password_hash(data["new"])
    db.execute("UPDATE users SET password_hash=? WHERE id=?", (new_hash, u["id"]))
    db.commit()
    session["pwv"] = new_hash[-12:]
    on_password(u["id"], u["username"], data["new"])
    log_action("تغيير كلمة المرور")
    return jsonify(ok=True)


@bp.post("/api/me/token")
@login_required
def api_me_token():
    if g.get("support"):
        abort(403, "غير متاح في جلسة المساعدة عن بعد")
    token = secrets.token_urlsafe(24)
    db = get_db()
    db.execute("UPDATE users SET api_token=? WHERE id=?", (token, current_user()["id"]))
    db.commit()
    return jsonify(ok=True, api_token=token)


# ==========================================================================
# المستخدمون (للمدير)
# ==========================================================================

@bp.get("/api/admin/users")
@admin_required
def api_users():
    rows = get_db().execute(
        "SELECT u.id, u.username, u.is_admin, u.disabled, u.created_at,"
        " (SELECT COUNT(*) FROM media m WHERE m.library='u:'||u.id) AS photos,"
        " (SELECT MAX(ts) FROM logs l WHERE l.username=u.username AND l.action='تسجيل دخول') AS last_login"
        " FROM users u ORDER BY u.username COLLATE NOCASE").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/api/admin/users")
@admin_required
def api_user_create():
    data = body()
    username = (data.get("username") or "").strip()
    if not USERNAME_RE.match(username) or username.lower() in RESERVED_NAMES:
        abort(400, "اسم المستخدم: أحرف إنجليزية وأرقام و . _ - فقط (2-32 حرفاً)")
    check_password_strength(data.get("password"))
    db = get_db()
    if db.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
        abort(409, "اسم المستخدم موجود مسبقاً")
    cur = db.execute("INSERT INTO users(username, password_hash, is_admin, api_token, created_at) VALUES (?,?,?,?,?)",
                     (username, generate_password_hash(data["password"]), int(bool(data.get("is_admin"))),
                      secrets.token_urlsafe(24), now_iso()))
    for fid, perm in (data.get("perms") or {}).items():
        if perm in ("ro", "rw"):
            db.execute("INSERT OR REPLACE INTO folder_perms(folder_id, user_id, perm) VALUES (?,?,?)",
                       (int(fid), cur.lastrowid, perm))
    db.commit()
    home_dir(username)
    indexer().enqueue(f"u:{cur.lastrowid}")
    on_password(cur.lastrowid, username, data["password"])
    on_change()
    log_action("إضافة مستخدم", username)
    return jsonify(ok=True, id=cur.lastrowid)


def admin_count(db) -> int:
    return db.execute("SELECT COUNT(*) FROM users WHERE is_admin=1 AND disabled=0").fetchone()[0]


@bp.patch("/api/admin/users/<int:uid>")
@admin_required
def api_user_update(uid):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not user:
        abort(404)
    data = body()
    me = current_user()
    if "password" in data and data["password"]:
        check_password_strength(data["password"])
        db.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(data["password"]), uid))
    if "is_admin" in data:
        if uid == me["id"] and not data["is_admin"]:
            abort(400, "لا يمكنك إزالة صلاحية المدير عن نفسك")
        db.execute("UPDATE users SET is_admin=? WHERE id=?", (int(bool(data["is_admin"])), uid))
    if "disabled" in data:
        if uid == me["id"] and data["disabled"]:
            abort(400, "لا يمكنك تعطيل حسابك")
        db.execute("UPDATE users SET disabled=? WHERE id=?", (int(bool(data["disabled"])), uid))
    if "perms" in data:
        for fid, perm in (data.get("perms") or {}).items():
            if perm in ("ro", "rw"):
                db.execute("INSERT OR REPLACE INTO folder_perms(folder_id, user_id, perm) VALUES (?,?,?)",
                           (int(fid), uid, perm))
            else:
                db.execute("DELETE FROM folder_perms WHERE folder_id=? AND user_id=?", (int(fid), uid))
    if admin_count(db) == 0:
        db.rollback()
        abort(400, "يجب أن يبقى مدير واحد على الأقل")
    db.commit()
    if data.get("password"):
        on_password(uid, user["username"], data["password"])
    on_change(tv=True)
    log_action("تعديل مستخدم", user["username"])
    return jsonify(ok=True)


@bp.get("/api/admin/users/<int:uid>/perms")
@admin_required
def api_user_perms(uid):
    rows = get_db().execute("SELECT folder_id, perm FROM folder_perms WHERE user_id=?", (uid,)).fetchall()
    return jsonify({str(r["folder_id"]): r["perm"] for r in rows})


@bp.delete("/api/admin/users/<int:uid>")
@admin_required
def api_user_delete(uid):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not user:
        abort(404)
    if uid == current_user()["id"]:
        abort(400, "لا يمكنك حذف حسابك")
    db.execute("DELETE FROM media WHERE library=?", (f"u:{uid}",))
    from .saves import forget_user as _forget_saves
    _forget_saves(db, uid)   # البند 50: تقدّم ألعابه
    db.execute("DELETE FROM users WHERE id=?", (uid,))
    if admin_count(db) == 0:
        db.rollback()
        abort(400, "يجب أن يبقى مدير واحد على الأقل")
    db.commit()
    if request.args.get("delete_files") == "1":
        shutil.rmtree(paths().homes / user["username"], ignore_errors=True)
    on_user_deleted(uid)
    log_action("حذف مستخدم", user["username"])
    return jsonify(ok=True)


# ==========================================================================
# المجلدات المشتركة (للمدير)
# ==========================================================================

@bp.get("/api/admin/folders")
@admin_required
def api_folders():
    db = get_db()
    out = []
    for f in db.execute("SELECT * FROM folders ORDER BY name COLLATE NOCASE"):
        if islamic_hidden_folder(f["name"]):   # البند 120
            continue
        d = dict(f)
        d["perms"] = {str(r["user_id"]): r["perm"] for r in
                      db.execute("SELECT user_id, perm FROM folder_perms WHERE folder_id=?", (f["id"],))}
        d["exists"] = Path(f["path"]).is_dir()
        d["place"] = folder_place(f["path"], paths().data)   # البند 107
        out.append(d)
    return jsonify(out)


@bp.post("/api/admin/folders")
@admin_required
def api_folder_create():
    data = body()
    name = (data.get("name") or "").strip()
    if not name or len(name) > 64 or any(c in name for c in '/\\:*?"<>|#') or name.lower() in RESERVED_NAMES \
            or name.startswith("."):
        abort(400, "اسم المجلد غير صالح")
    custom = (data.get("path") or "").strip()
    pool = (data.get("pool") or "").strip()   # البند 107: مجلد جديد على مجمّع تخزين
    if pool and custom:
        abort(400, "اختر مكان التخزين أو اكتب مساراً، لا الاثنين معاً")
    if pool:
        mnt = pool_mount(pool)
        if not mnt:
            abort(400, "مجمّع التخزين غير موجود أو غير مركّب الآن")
        path = Path(mnt) / name
        if path.resolve().parent != Path(mnt).resolve():
            abort(400, "اسم المجلد غير صالح")
    elif custom:
        path = Path(custom).expanduser()
        if not path.is_absolute():
            abort(400, "اكتب المسار الكامل، مثل D:\\Movies")
        sysdir = paths().system.resolve()
        if path.resolve() == sysdir or sysdir in path.resolve().parents:
            abort(400, "مسار غير مسموح")
    else:
        path = paths().shares / name
    db = get_db()
    if db.execute("SELECT 1 FROM folders WHERE name=?", (name,)).fetchone():
        abort(409, "يوجد مجلد مشترك بنفس الاسم")
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        abort(400, f"تعذر إنشاء المجلد: {exc}")
    cur = db.execute("INSERT INTO folders(name, path, description, created_at) VALUES (?,?,?,?)",
                     (name, str(path.resolve()), (data.get("description") or "")[:200], now_iso()))
    for uid, perm in (data.get("perms") or {}).items():
        if perm in ("ro", "rw"):
            db.execute("INSERT INTO folder_perms(folder_id, user_id, perm) VALUES (?,?,?)",
                       (cur.lastrowid, int(uid), perm))
    db.commit()
    on_change()
    log_action("إنشاء مجلد مشترك", f"{name} ← {path}")
    return jsonify(ok=True, id=cur.lastrowid)


@bp.patch("/api/admin/folders/<int:fid>")
@admin_required
def api_folder_update(fid):
    db = get_db()
    f = db.execute("SELECT * FROM folders WHERE id=?", (fid,)).fetchone()
    if not f:
        abort(404)
    data = body()
    if "description" in data:
        db.execute("UPDATE folders SET description=? WHERE id=?", ((data["description"] or "")[:200], fid))
    if data.get("smb") in ("all", "admin"):
        db.execute("UPDATE folders SET smb=? WHERE id=?", (data["smb"], fid))
    if "perms" in data:
        db.execute("DELETE FROM folder_perms WHERE folder_id=?", (fid,))
        for uid, perm in (data.get("perms") or {}).items():
            if perm in ("ro", "rw"):
                db.execute("INSERT INTO folder_perms(folder_id, user_id, perm) VALUES (?,?,?)", (fid, int(uid), perm))
    db.commit()
    on_change()
    log_action("تعديل مجلد مشترك", f["name"])
    return jsonify(ok=True)


@bp.delete("/api/admin/folders/<int:fid>")
@admin_required
def api_folder_delete(fid):
    db = get_db()
    f = db.execute("SELECT * FROM folders WHERE id=?", (fid,)).fetchone()
    if not f:
        abort(404)
    db.execute("DELETE FROM folders WHERE id=?", (fid,))
    if get_setting("photo_shared_folder") == str(fid):
        db.execute("DELETE FROM settings WHERE key='photo_shared_folder'")
        db.execute("DELETE FROM media WHERE library='s'")
    db.commit()
    on_change(tv=True)
    log_action("حذف مجلد مشترك", f"{f['name']} (الملفات لم تُحذف من القرص)")
    return jsonify(ok=True)


# ==========================================================================
# الإعدادات العامة والسجلات
# ==========================================================================

@bp.get("/api/admin/settings")
@admin_required
def api_settings():
    cfg = current_app.config["NAS_CFG"]
    from . import __version__
    return jsonify(version=__version__, server_name=server_name(), photo_shared_folder=get_setting("photo_shared_folder"), appliance=APPLIANCE,
                   port=cfg.get("port", 80), data_dir=str(paths().data), heif=heic_supported(), ffmpeg=bool(FFMPEG),
                   psutil=psutil is not None)


@bp.post("/api/admin/settings")
@admin_required
def api_settings_save():
    data = body()
    if "server_name" in data:
        set_setting("server_name", (data["server_name"] or "HOME ANAB").strip()[:40])
        on_change()
    if "photo_shared_folder" in data:
        old = get_setting("photo_shared_folder")
        new = str(data["photo_shared_folder"] or "") or None
        if new and not get_db().execute("SELECT 1 FROM folders WHERE id=?", (new,)).fetchone():
            abort(404)
        set_setting("photo_shared_folder", new)
        if old != new:
            db = get_db()
            db.execute("DELETE FROM media WHERE library='s'")
            db.commit()
            if new:
                indexer().enqueue("s")
    log_action("تعديل الإعدادات العامة")
    return jsonify(ok=True)


@bp.get("/api/admin/logs")
@admin_required
def api_logs():
    offset = request.args.get("offset", 0, type=int)
    q = (request.args.get("q") or "").strip()
    where, args = "", []
    if q:
        where = "WHERE username LIKE ? OR action LIKE ? OR detail LIKE ? OR ip LIKE ?"
        args = [f"%{q}%"] * 4
    rows = get_db().execute(f"SELECT * FROM logs {where} ORDER BY id DESC LIMIT 100 OFFSET ?",
                            args + [offset]).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/api/admin/support-report")
@admin_required
def api_support_report():
    """البند 79: «تصدير تقرير للدعم» (ZIP بلا أسرار ولا ملفات العائلة)."""
    from flask import Response
    from .support import build
    name, data = build()
    log_action("تصدير تقرير للدعم", name)
    return Response(data, mimetype="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"})


# ==========================================================================
# مراقب النظام
# ==========================================================================

def local_ips() -> list[str]:
    ips: set[str] = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ips.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    ips = {ip for ip in ips if not ip.startswith("127.")}
    return sorted(ips) or ["127.0.0.1"]


_mdns_cache = {"t": 0.0, "name": None}


def mdns_name() -> str:
    """الاسم الفعلي على الشبكة (بدون .local). إن وُجد جهاز آخر بالاسم نفسه تغيّر avahi اسمنا وحده (مثل hsef-2):
    نقرؤه منها مباشرة (D-Bus)، فلا نعرض عنواناً يفتح الجهاز الآخر."""
    if time.time() - _mdns_cache["t"] < 30 and _mdns_cache["name"]:
        return _mdns_cache["name"]
    name = socket.gethostname()
    if shutil.which("busctl"):
        try:
            import subprocess
            r = subprocess.run(["busctl", "call", "org.freedesktop.Avahi", "/", "org.freedesktop.Avahi.Server", "GetHostName"],
                               capture_output=True, text=True, timeout=5)
            m = re.match(r'^s "([^"]+)"', r.stdout.strip())
            if r.returncode == 0 and m:
                name = m.group(1)
        except Exception:
            pass
    _mdns_cache.update(t=time.time(), name=name)
    return name


def server_urls(port) -> list[str]:
    suffix = "" if int(port) == 80 else f":{port}"
    urls = [f"http://{ip}{suffix}" for ip in local_ips()]
    if shutil.which("avahi-daemon"):  # mDNS: يعمل على الآيفون والماك وأغلب الأجهزة
        urls.append(f"http://{mdns_name()}.local{suffix}")
    return urls


HOST_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
LATIN_RE = re.compile(r"^[A-Za-z0-9 ._-]+$")
DEFAULT_HOSTS = ("home-anab", "hsef", "localhost", "debian")

# البند 85: تحويل حرفي بسيط من العربية (اقتراح يعدّله المدير)
_AR = {"ا": "a", "أ": "a", "إ": "i", "آ": "a", "ب": "b", "ت": "t", "ث": "th", "ج": "j", "ح": "h", "خ": "kh", "د": "d",
       "ذ": "dh", "ر": "r", "ز": "z", "س": "s", "ش": "sh", "ص": "s", "ض": "d", "ط": "t", "ظ": "z", "ع": "a", "غ": "gh",
       "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h", "و": "w", "ي": "y", "ى": "a", "ة": "a",
       "ء": "", "ؤ": "o", "ئ": "e", "پ": "p", "چ": "ch", "گ": "g", "ڤ": "v", "ک": "k", "ی": "y"}
_KNOWN = {"منزل العنب": "home-anab", "home anab": "home-anab"}


def translit(text: str) -> str:
    import unicodedata
    out = []
    for ch in unicodedata.normalize("NFKD", text or ""):
        if unicodedata.combining(ch) or ch in "ـ":   # تشكيل وتطويل
            continue
        if "٠" <= ch <= "٩" or "۰" <= ch <= "۹":
            out.append(str(unicodedata.digit(ch)))
        else:
            out.append(_AR.get(ch, ch))
    return "".join(out)


def suggest_hostname(text: str) -> str:
    """اسم شبكة صالح من اسم العرض: حروف لاتينية صغيرة وأرقام و«-»، والعربي بتحويل حرفي بسيط."""
    t = re.sub(r"\s+", " ", (text or "").strip())
    if t.lower() in _KNOWN:
        return _KNOWN[t.lower()]
    s = re.sub(r"[^a-z0-9]+", "-", translit(t).lower()).strip("-")[:40].strip("-")
    return s if HOST_RE.match(s or "") else "home-anab"


def clean_display(text) -> str:
    """اسم العرض كما كُتب (أي أحرف)، بلا أسطر أو رموز تحكم، 40 حرفاً."""
    t = re.sub(r"[\x00-\x1f\x7f]", " ", str(text or ""))
    t = re.sub(r"[<>\"\\]", "", t)
    return re.sub(r"\s+", " ", t).strip()[:40]


def net_names(display: str | None = None, host: str | None = None) -> dict:
    """البند 85: كل الأسماء من اسم واحد. hostname للمتصفح (name.local)، والنسخة اللاتينية لسامبا وDLNA،
    وNetBIOS (ويندوز) = hostname بحروف كبيرة، 15 حرفاً."""
    display = display if display is not None else server_name()
    host = host or socket.gethostname().split(".")[0].lower()
    latin = display.strip() if display and LATIN_RE.match(display.strip()) else host
    netbios = re.sub(r"[^A-Z0-9-]", "", host.upper())[:15].strip("-") or "HOMEANAB"
    return {"display": display, "host": host, "latin": latin[:40], "netbios": netbios}


def host_taken(name: str) -> bool:
    """هل في الشبكة جهاز آخر بهذا الاسم؟ (name.local عبر mDNS، كما في المثبّت)"""
    if name == socket.gethostname() or not shutil.which("getent"):
        return False
    import subprocess
    try:
        r = subprocess.run(["getent", "hosts", f"{name}.local"], capture_output=True, text=True, timeout=4)
    except Exception:
        return False
    if r.returncode != 0 or not r.stdout.strip():
        return False
    ips = set(local_ips()) | {"127.0.0.1", "127.0.1.1", "::1"}
    return not any(line.split()[0] in ips for line in r.stdout.splitlines() if line.split())


def _hostname_info():
    host, mdns = socket.gethostname(), mdns_name()
    disp = server_name()
    return dict(hostname=host, mdns=mdns, conflict=mdns != host, appliance=APPLIANCE,
                urls=server_urls(current_app.config["NAS_CFG"].get("port", 80)), suggest=suggest_hostname(disp),
                names=net_names(disp, host), display=disp)


@bp.get("/api/admin/login-bg")
@admin_required
def api_login_bg():
    return jsonify(current=login_bg(), chosen=get_setting("login_bg") or "", names=LOGIN_BG_NAMES)


@bp.post("/api/admin/login-bg")
@admin_required
def api_login_bg_set():
    v = str(body().get("bg") or "")
    if v and not (v.isdigit() and 1 <= int(v) <= LOGIN_BG_COUNT):
        abort(400, "خلفية غير صحيحة")
    set_setting("login_bg", v or None)
    log_action("خلفية صفحة الدخول", v or "تلقائية")
    return jsonify(ok=True, current=login_bg())


@bp.get("/api/admin/hostname")
@admin_required
def api_hostname():
    return jsonify(**_hostname_info())


@bp.get("/api/admin/hostname/check")
@admin_required
def api_hostname_check():
    name = str(request.args.get("name") or "").strip().lower()
    disp = request.args.get("display")
    host = name if HOST_RE.match(name) else suggest_hostname(disp or "")
    return jsonify(host=host, taken=host_taken(host), names=net_names(clean_display(disp) if disp is not None else None, host))


def _set_host(name: str):
    ok, out = _extras("host-set", name, timeout=60)
    if not ok:
        abort(500, out[-200:] or "فشل")
    _mdns_cache.update(t=0, name=None)


@bp.post("/api/admin/hostname")
@admin_required
def api_hostname_set():
    d = body()
    if "display" in d:   # البند 85: اسم واحد ← اسم العرض + اسم الشبكة + سامبا وDLNA
        disp = clean_display(d.get("display"))
        if not disp:
            abort(400, "اكتب اسم الجهاز")
        name = str(d.get("name") or "").strip().lower() or suggest_hostname(disp)
        if not HOST_RE.match(name):
            abort(400, "اسم الشبكة بحروف إنجليزية صغيرة وأرقام وشرطة (-) فقط، مثل beit-ahmad")
        changed = APPLIANCE and name != socket.gethostname()
        if changed:
            _set_host(name)
        set_setting("server_name", disp)
        on_change()
        log_action("اسم الجهاز", f"{disp} ({name}.local)" if APPLIANCE else disp)
        if changed:
            time.sleep(2)   # حتى تعيد avahi نشر الاسم
        return jsonify(**_hostname_info(), saved=True)
    # الطلب القديم (البند 10): اسم الشبكة وحده
    name = str(d.get("name") or "").strip().lower()
    if not HOST_RE.match(name):
        abort(400, "اسم الشبكة بحروف إنجليزية صغيرة وأرقام وشرطة (-) فقط، مثل beit-ahmad")
    if not APPLIANCE:
        abort(400, "تغيير اسم الجهاز على الشبكة متاح على جهاز HOME ANAB المثبّت من ملف ISO")
    _set_host(name)
    on_change()
    log_action("اسم الجهاز على الشبكة", name)
    time.sleep(2)   # حتى تعيد avahi نشر الاسم
    return api_hostname()


APPLIANCE = os.environ.get("HOMENAS_APPLIANCE") == "1"


def list_timezones() -> list[str]:
    try:
        import zoneinfo
        return sorted(z for z in zoneinfo.available_timezones() if "/" in z and not z.startswith(("Etc/", "SystemV/", "posix/", "right/")))
    except Exception:
        return []


def current_timezone() -> str:
    try:
        link = os.readlink("/etc/localtime")
        return link.split("zoneinfo/", 1)[1]
    except (OSError, IndexError):
        return time.tzname[0]


def set_timezone(tz: str) -> bool:
    """يغيّر المنطقة الزمنية للجهاز (فقط على جهاز HOME ANAB المخصص)."""
    if not APPLIANCE or tz not in list_timezones():
        return False
    import subprocess
    r = subprocess.run(["sudo", "-n", "/usr/bin/timedatectl", "set-timezone", tz], capture_output=True, timeout=20)
    time.tzset()
    return r.returncode == 0


@bp.get("/api/admin/timezone")
@admin_required
def api_timezone():
    return jsonify(current=current_timezone(), zones=list_timezones(), editable=APPLIANCE)


@bp.post("/api/admin/timezone")
@admin_required
def api_timezone_set():
    tz = body().get("tz", "")
    if not set_timezone(tz):
        abort(400, "تعذر تغيير المنطقة الزمنية")
    log_action("تغيير المنطقة الزمنية", tz)
    return jsonify(ok=True)


@bp.post("/api/admin/power")
@admin_required
def api_power():
    action = body().get("action")
    if not APPLIANCE or action not in ("reboot", "poweroff"):
        abort(400, "غير متاح على هذا الجهاز")
    log_action("إعادة تشغيل الجهاز" if action == "reboot" else "إيقاف تشغيل الجهاز")
    import subprocess
    subprocess.Popen(["sudo", "-n", "/usr/bin/systemctl", action])
    return jsonify(ok=True)


@bp.get("/api/system/status")
@login_required
def api_status():
    user = current_user()
    db = get_db()
    cfg = current_app.config["NAS_CFG"]
    volumes = {}
    candidates = [("البيانات", paths().data)]
    if user["is_admin"]:
        candidates += [(f["name"], Path(f["path"])) for f in db.execute("SELECT name, path FROM folders")]
    for label, p in candidates:
        try:
            du = shutil.disk_usage(p)
        except OSError:
            continue
        key = (du.total, du.used)  # المجلدات على نفس القرص تُعرض مرة واحدة
        if key in volumes:
            volumes[key]["labels"].append(label)
            continue
        volumes[key] = {"labels": [label], "path": str(p) if user["is_admin"] else "",
                        "total": du.total, "used": du.used, "free": du.free}
    from . import __version__
    out = {
        "version": __version__,
        "server_name": server_name(),
        "hostname": socket.gethostname(),
        "os": f"{platform.system()} {platform.release()}",
        "python": platform.python_version(),
        "server_uptime": time.time() - STARTED,
        "urls": server_urls(cfg.get("port", 80)),
        "volumes": list(volumes.values()),
        "time": time.time(),
        "indexer": indexer().status,
    }
    counts = db.execute("SELECT COUNT(*) n, COALESCE(SUM(size),0) s FROM media").fetchone()
    out["media_count"], out["media_size"] = counts["n"], counts["s"]
    out["users"] = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    out["links"] = db.execute("SELECT COUNT(*) FROM links").fetchone()[0]
    if psutil:
        vm = psutil.virtual_memory()
        net = psutil.net_io_counters()
        out.update(
            cpu=psutil.cpu_percent(interval=None),
            cpu_count=psutil.cpu_count(),
            mem={"total": vm.total, "used": vm.total - vm.available, "percent": vm.percent},
            net={"sent": net.bytes_sent, "recv": net.bytes_recv},
            uptime=time.time() - psutil.boot_time(),
        )
    if user["is_admin"]:
        out["recent"] = [dict(r) for r in db.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 8")]
    return jsonify(out)


# ==========================================================================
# التحديث من داخل النظام (جهاز HOME ANAB المخصص فقط)
# ==========================================================================

def _extras(*args, timeout=60, input=None) -> tuple[bool, str]:
    """input: نص يُمرَّر عبر stdin (للأسرار، فلا تظهر في قائمة البرامج الجارية)."""
    helper = "/usr/local/sbin/hsef-extras"
    if not (APPLIANCE and os.path.exists(helper)):
        return False, "not available"
    import subprocess
    try:
        r = subprocess.run(["sudo", "-n", helper, *args], capture_output=True, text=True, timeout=timeout, input=input)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    return r.returncode == 0, (r.stdout if r.returncode == 0 else (r.stderr or r.stdout)).strip()


def update_info() -> dict:
    """هل يوجد تحديث؟ (لوحة التحكم، و«عن الجهاز» في التلفاز منذ البند 72)"""
    from . import __version__
    if not APPLIANCE:
        return dict(available=False, appliance=False, current=__version__)
    ok, st = _extras("update-status")
    status = json.loads(st) if ok else {}
    if status.get("failed") and "update refused" in str(status.get("log") or ""):   # البند 3: سبب الرفض بالعربي
        status["why"] = _upd_msg(str(status["log"]).split("update refused:", 1)[1].splitlines()[0])
    if status.get("running"):
        return dict(appliance=True, current=__version__, status=status)
    from .sysadmin import is_offline
    if is_offline():
        return dict(appliance=True, current=__version__, status=status, offline=True, error="offline")
    ok, out = _extras("update-check")
    if not ok:
        return dict(appliance=True, current=__version__, error=_upd_msg(out), status=status, **_upd_detail(out))
    return dict(appliance=True, status=status, **json.loads(out))


def update_run():
    from .activation import require_active
    require_active()
    ok, out = _extras("update-run")
    if not ok:
        abort(400, out or "error")


@bp.get("/api/admin/update")
@admin_required
def api_update_check():
    return jsonify(update_info())


@bp.post("/api/admin/update")
@admin_required
def api_update_run():
    update_run()
    log_action("تحديث النظام")
    return jsonify(ok=True)


# ---------------------------------------------------------------- البند 3: باب الطوارئ لمفاتيح توقيع التحديثات
EMERG_MSG = {
    "no security key is set on this device": "لم يُحفظ مفتاح أمان على هذا الجهاز بعد",
    "too many wrong attempts: wait one hour": "محاولات خاطئة كثيرة: انتظر ساعة ثم أعد المحاولة",
    "this is not a valid public key (64 characters from the key tool)": "هذا ليس مفتاحاً عاماً صحيحاً (السطر من 64 حرفاً من أداة المفاتيح)",
    "this key is already trusted on this device": "هذا المفتاح مقبول أصلاً على هذا الجهاز",
    "this key is not signed by HOME ANAB": "هذا المفتاح غير موقّع من HOME ANAB، فلا يقبله الجهاز. الصق السطر كاملاً من أداة المفاتيح (يبدأ بـ ANABKEY1)",
    "the signature of this key is wrong": "توقيع هذا المفتاح خاطئ: لم يوقّعه مفتاح HOME ANAB، فلا يقبله الجهاز",
    "this key was not added on this device": "هذا المفتاح لم يُضف على هذا الجهاز",
    "the security key must be at least 8 characters": "مفتاح الأمان 8 أحرف على الأقل",
}


def _emerg(cmd: str, payload=None):
    ok, out = _extras(cmd, input=json.dumps(payload) if payload is not None else None)
    if not ok:
        msg = out.split("hsef-extras:", 1)[-1].strip()
        if msg.startswith("wrong security key"):
            left = re.search(r"\((\d+)", msg)
            abort(403, "مفتاح الأمان خطأ" + (f" (بقي {left.group(1)} محاولات في هذه الساعة)" if left else ""))
        abort(400, EMERG_MSG.get(msg, msg or "error"))
    return json.loads(out)


@bp.get("/api/admin/update/emergency")
@admin_required
def api_emerg_status():
    if not APPLIANCE:
        return jsonify(available=False)
    d = _emerg("update-emergency-status")
    for k in d.get("keys", []):
        k["date"] = datetime.fromtimestamp(k.get("added", 0)).strftime("%Y-%m-%d %H:%M")
    return jsonify(available=True, **d)


@bp.post("/api/admin/update/emergency/set")
@admin_required
def api_emerg_set():
    """حفظ «مفتاح الأمان» أو تغييره: كلمة مرور الحساب، والمفتاح مرتين، والتلميح (والمفتاح القديم عند التغيير)."""
    u, d = current_user(), body()
    if not check_password_hash(u["password_hash"], str(d.get("account_password") or "")):
        abort(403, "كلمة مرور حسابك غير صحيحة")
    new, hint = str(d.get("new") or ""), str(d.get("hint") or "").strip()
    if len(new) < 8:
        abort(400, "مفتاح الأمان 8 أحرف على الأقل")
    if new != str(d.get("new2") or ""):
        abort(400, "مفتاحا الأمان غير متطابقين")
    if new == str(d.get("account_password") or ""):
        abort(400, "اختر مفتاح أمان غير كلمة مرور حسابك")
    if len(hint) > 60 or (hint and new.lower() in hint.lower()):
        abort(400, "التلميح يجب أن يذكّرك بالمفتاح لا أن يكشفه (60 حرفاً على الأكثر)")
    _emerg("update-emergency-set", {"new": new, "hint": hint, "old": str(d.get("old") or "")})
    log_action("حفظ مفتاح الأمان للطوارئ (توقيع التحديثات)", "", u["username"])
    return jsonify(ok=True)


@bp.post("/api/admin/update/emergency/key")
@admin_required
def api_emerg_key():
    """إضافة مفتاح توقيع عام جديد على هذا الجهاز، أو إزالة مفتاح أُضيف هكذا.
    البند 77: المفتاح الجديد لا يُقبل إلا موقّعاً بمفتاح HOME ANAB (السطر ANABKEY1:<المفتاح>:<التوقيع> من أداة المفاتيح)."""
    from .transfer import confirm_ok
    u, d = current_user(), body()
    line = "".join(str(d.get("key") or "").split())
    parts = line.split(":")
    key, sig = (parts[1].lower(), parts[2]) if len(parts) == 3 and parts[0].upper() == "ANABKEY1" else (line.lower(), "")
    if not re.fullmatch(r"[0-9a-f]{64}", key):
        abort(400, EMERG_MSG["this is not a valid public key (64 characters from the key tool)"])
    payload = {"password": str(d.get("security_key") or ""), "key": key, "sig": sig, "by": u["username"]}
    if d.get("remove"):
        _emerg("update-key-remove", payload)
        log_action("إزالة مفتاح توقيع أُضيف للطوارئ", key[:8], u["username"])
        return jsonify(ok=True)
    if not sig:
        abort(400, EMERG_MSG["this key is not signed by HOME ANAB"])
    if not confirm_ok(d.get("confirm")):
        abort(400, "اكتب 123 للتأكيد")
    _emerg("update-key-add", payload)
    log_action("إضافة مفتاح توقيع جديد للتحديثات (طوارئ)", key[:8], u["username"])
    return jsonify(ok=True)


@bp.post("/api/admin/update/rollback")
@admin_required
def api_update_rollback():
    """الرجوع إلى الإصدار السابق (يُحفظ تلقائياً عند كل تحديث)."""
    ok, out = _extras("update-rollback-bg")
    if not ok:
        abort(400, out or "error")
    log_action("الرجوع إلى الإصدار السابق")
    return jsonify(ok=True)


# البند 3 (المرحلة 2): رسائل رفض التحديث بالعربي (من hsef-extras)
UPD_MSG = {
    "latest.json (the signature) is missing": "ملف التوقيع latest.json غير موجود. اختره مع ملف التحديث.",
    "latest.json is not signed by HOME ANAB": "ملف latest.json غير موقّع من HOME ANAB (أو عُدّل)، فرفضه الجهاز حمايةً له.",
    "this package does not match latest.json": "ملف التحديث لا يطابق ملف latest.json: نزّل الملفين معاً من صفحة التحديثات نفسها.",
    "the version inside the package is not the signed version": "رقم الإصدار داخل ملف التحديث غير الرقم الموقّع، فرُفض.",
    "the package is not signed by HOME ANAB": "التحديث غير موقّع من HOME ANAB، فرفضه الجهاز حمايةً له.",
    "the signed file has no checksum": "ملف التحديث الموقّع ناقص (بلا بصمة)، فرُفض.",
    "the signed version is older than this one": "الإصدار الموقّع أقدم من إصدار الجهاز، فرُفض.",
    "latest.json is not valid": "ملف latest.json تالف أو ليس ملف توقيع.",
    "cannot reach GitHub": "الجهاز لا يصل إلى GitHub الآن (الإنترنت أو DNS). أعد المحاولة بعد قليل، أو حدّث من فلاشة.",
    "cannot read the signed update file": "تعذّرت قراءة ملف التحديث الموقّع من GitHub. أعد المحاولة، أو حدّث من فلاشة.",
    "timeout": "انتهت مهلة البحث عن تحديث. تحقق من الإنترنت، أو حدّث من فلاشة.",
}


# البند 122: سبب فشل قراءة latest.json بلغة المستخدم (التصنيف يأتي من hsef-extras بين قوسين مربعين)
UPD_KIND_MSG = {
    "cert": "الاتصال الآمن رُفض: شهادة الموقع غير صالحة في نظر الجهاز، وأشهر أسبابه أن ساعة الجهاز خاطئة. صحّح التاريخ والوقت من «النظام» ← «الوقت والتشغيل» (أو شغّل «وقت الإنترنت») ثم أعد المحاولة.",
    "tls": "تعذّرت المصافحة الآمنة (TLS) مع GitHub. جرّب بعد قليل؛ وإن تكرر فقد يعترض الراوتر أو الشبكة الاتصال الآمن.",
    "http403": "GitHub رفض الطلب (403): قد يكون الحظر مؤقتاً على عنوان شبكتك. أعد المحاولة بعد ساعة.",
    "http429": "GitHub يطلب التمهّل (429: طلبات كثيرة). أعد المحاولة بعد ساعة.",
    "http": "GitHub ردّ برمز غير متوقع بدل ملف التحديث. أعد المحاولة بعد قليل.",
    "timeout": "انتهت مهلة الاتصال بـGitHub: الإنترنت بطيء أو لا يجيب. أعد المحاولة، أو جرّب الكابل بدل الوايفاي.",
    "dns": "تعذّر تحويل اسم GitHub إلى عنوان (DNS). تحقق من الإنترنت أو غيّر DNS في «الشبكة».",
    "refused": "رفضت الشبكة الاتصال بـGitHub أو لا مسار إليه. تحقق من الراوتر والإنترنت.",
    "badfile": "وصل ملف التحديث لكنه غير صالح (تالف أو ليس ملف توقيع). أعد المحاولة بعد قليل.",
}
_UPD_KIND_RE = re.compile(r"\[(cert|tls|http403|http429|http|timeout|dns|refused|badfile|other)\]")
_UPD_CLOCK_RE = re.compile(r"clock=([+-]\d+)")


def _upd_detail(out: str) -> dict:
    """البند 122: «التفاصيل التقنية» في بطاقة التحديث: الخطأ الحقيقي (نوعه ورسالته) وفرق الساعة عن الخادم إن عُرف."""
    msg = (out or "").split("hsef-extras:", 1)[-1].strip()
    d = {"detail": msg[:400]}
    m = _UPD_CLOCK_RE.search(msg)
    if m:
        d["clock_skew"] = int(m.group(1))
    return d


def _upd_msg(out: str) -> str:
    msg = (out or "").split("hsef-extras:", 1)[-1].strip()
    if "cannot read the signed update file" in msg:
        k = _UPD_KIND_RE.search(msg)
        c = _UPD_CLOCK_RE.search(msg)
        if k and k.group(1) in ("cert", "tls") and c and abs(int(c.group(1))) > 300:
            return "ساعة الجهاز خاطئة (تختلف عن ساعة الخادم بأكثر من 5 دقائق)، فرُفض الاتصال الآمن. صحّح التاريخ والوقت من «النظام» ← «الوقت والتشغيل» (أو شغّل «وقت الإنترنت») ثم أعد المحاولة."
        if k and k.group(1) in UPD_KIND_MSG:
            return UPD_KIND_MSG[k.group(1)]
    for k, v in UPD_MSG.items():
        if k in msg:
            return v
    return msg or "error"


@bp.post("/api/admin/update/upload")
@admin_required
def api_update_upload():
    """تحديث من فلاشة: ملف hsef-app-X.Y.tar.gz ومعه latest.json الموقّع (البند 3، المرحلة 2).
    نتحقق منهما هنا لرسالة واضحة فوراً، ويتحقق الجهاز (root) مرة أخرى من نسخته عند التثبيت."""
    import hashlib
    import tarfile
    f, mf = request.files.get("pkg"), request.files.get("meta")
    if not f or not (f.filename or "").endswith(".tar.gz"):
        abort(400, "اختر ملف التحديث hsef-app-….tar.gz")
    if not mf or not (mf.filename or "").lower().endswith(".json"):
        abort(400, UPD_MSG["latest.json (the signature) is missing"])
    tmp = paths().tmp
    dest, mdest = tmp / "hsef-update.tar.gz", tmp / "hsef-update.json"
    f.save(dest)
    raw = mf.read(100_000)
    try:
        with tarfile.open(dest) as t:
            names = {n.lstrip("./") for n in t.getnames()}
            if "appliance/install.sh" not in names or "homenas/__init__.py" not in names:
                raise ValueError
            m = t.extractfile(next(x for x in t.getmembers() if x.name.lstrip("./") == "homenas/__init__.py"))
            ver = re.search(r'__version__ = "(.+?)"', m.read().decode()).group(1)
    except Exception:
        dest.unlink(missing_ok=True)
        abort(400, "هذا ليس ملف تحديث HOME ANAB صالحاً")

    def refuse(key):
        dest.unlink(missing_ok=True)
        mdest.unlink(missing_ok=True)
        abort(400, UPD_MSG[key])

    try:
        meta = json.loads(raw.decode("utf-8-sig"))
    except (ValueError, UnicodeDecodeError):
        meta = None
    if not isinstance(meta, dict) or not meta.get("version"):
        refuse("latest.json is not valid")
    if not meta.get("sig"):
        refuse("latest.json is not signed by HOME ANAB")
    h = hashlib.sha256()
    with open(dest, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != str(meta.get("sha256") or "").lower():
        refuse("this package does not match latest.json")
    if str(meta["version"]) != ver:
        refuse("the version inside the package is not the signed version")
    mdest.write_bytes(raw)
    signature = None
    if APPLIANCE:
        os.chmod(mdest, 0o644)
        ok, out = _extras("update-sig-check", str(mdest))
        try:
            signature = json.loads(out).get("signature") if ok else None
        except ValueError:
            signature = None
        if signature != "ok":
            refuse("latest.json is not signed by HOME ANAB")
    from . import __version__
    return jsonify(ok=True, version=ver, current=__version__, appliance=APPLIANCE, signature=signature)


@bp.post("/api/admin/update/apply-file")
@admin_required
def api_update_apply_file():
    from .activation import require_active
    require_active()
    tmp = paths().tmp
    dest, mdest = tmp / "hsef-update.tar.gz", tmp / "hsef-update.json"
    if not dest.exists():
        abort(400, "ارفع ملف التحديث أولاً")
    if not mdest.exists():
        abort(400, UPD_MSG["latest.json (the signature) is missing"])
    os.chmod(dest, 0o644)
    os.chmod(mdest, 0o644)
    ok, out = _extras("update-file", str(dest), str(mdest))
    if not ok:
        abort(400, _upd_msg(out))
    log_action("تحديث النظام من ملف (موقّع)")
    return jsonify(ok=True)


def register_extra_disks(db) -> None:
    """الأقراص الإضافية التي اختيرت أثناء التنصيب (بلا مرآة): تظهر كمجلدات مشتركة مرة واحدة."""
    import json as _json
    f = Path("/etc/homenas/extra-disks.json")
    try:
        entries = _json.loads(f.read_text())
    except (OSError, ValueError):
        return
    for e in entries if isinstance(entries, list) else []:
        path = Path(str(e.get("path") or ""))
        if not path.is_dir() or db.execute("SELECT 1 FROM folders WHERE path=?", (str(path.resolve()),)).fetchone():
            continue
        name, n = str(e.get("name") or path.name)[:40], 2
        while db.execute("SELECT 1 FROM folders WHERE name=?", (name,)).fetchone():
            name = f"{str(e.get('name') or path.name)[:36]} {n}"
            n += 1
        db.execute("INSERT INTO folders(name, path, description, created_at) VALUES (?,?,?,?)",
                   (name, str(path.resolve()), "قرص إضافي بدون مرآة (اختير أثناء التنصيب)", now_iso()))
    db.commit()
