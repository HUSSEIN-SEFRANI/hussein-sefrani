"""البند 97: «قنوات التلفاز» (تطبيق TV: البث المباشر من قوائم M3U يضيفها المدير).

لا قائمة ولا رابط بث في الكود: المدير يضع رابط M3U (أو ملفاً) من لوحة التحكم، فتُحفظ في بيانات الجهاز
(@system/tvch). الجلب عند ضغط المدير فقط. المدير يختار القنوات التي تظهر على التلفاز (لا القائمة كاملة)،
ويحدّد منها ما يراه الأطفال. متصفح التلفاز لا يصل للإنترنت (البند 57: وسيط ميت)، فالسيرفر يمرّر البث بنفسه
عبر `/api/tv/tvch/p` بروابط موقّعة (HMAC) فلا يصير وسيطاً مفتوحاً، ويمنع العناوين الداخلية.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import ipaddress
import json
import re
import secrets
import socket
import threading
import urllib.request
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

from flask import Blueprint, Response, abort, current_app, jsonify, request, send_file, stream_with_context

from .core import admin_required, body, log_action, paths

bp = Blueprint("tvchannels", __name__)

MAX_LIST = 25 * 1024 * 1024
UA = "Mozilla/5.0 (X11; Linux x86_64) HOME-ANAB-TV"
_lock = threading.Lock()


def root() -> Path:
    d = paths().system / "tvch"
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_state() -> dict:
    try:
        s = json.loads((root() / "state.json").read_text("utf-8"))
    except Exception:  # noqa: BLE001
        s = {}
    s.setdefault("lists", [])      # [{id, name, url, count, at}]
    s.setdefault("sel", {})        # {list_id: [key,…]} ما يظهر على التلفاز (بالترتيب)
    s.setdefault("kids", {})       # {list_id: [key,…]} ما يراه الأطفال (جزء من sel)
    return s


def save_state(s: dict) -> None:
    with _lock:
        (root() / "state.json").write_text(json.dumps(s, ensure_ascii=False), "utf-8")


def list_file(lid: str) -> Path:
    return root() / f"{lid}.json"


def load_channels(lid: str) -> list[dict]:
    try:
        return json.loads(list_file(lid).read_text("utf-8"))
    except Exception:  # noqa: BLE001
        return []


def key_of(url: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:10]


# ----------------------------------------------------------------------------- قراءة M3U
ATTR = re.compile(r'([\w\-]+)="([^"]*)"')


def parse_m3u(text: str) -> list[dict]:
    out, seen = [], set()
    name = group = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            head, _, name = line.partition(",")
            attrs = dict(ATTR.findall(head))
            group = attrs.get("group-title", "")
            name = name.strip() or attrs.get("tvg-name", "")
        elif line.startswith("#EXTGRP:"):
            group = line[8:].strip()
        elif line.startswith("#"):
            continue
        elif re.match(r"^https?://", line, re.I):
            k = key_of(line)
            if k not in seen:
                seen.add(k)
                out.append({"k": k, "n": (name or line)[:120], "g": group[:80], "u": line})
            name = group = ""
    return out


def fetch_text(url: str) -> str:
    check_public(url)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:   # noqa: S310
        data = r.read(MAX_LIST + 1)
    if len(data) > MAX_LIST:
        raise ValueError("القائمة كبيرة جداً (أكثر من 25 ميغا)")
    return data.decode("utf-8", "replace")


def check_public(url: str) -> None:
    """يمنع العناوين الداخلية (الجهاز نفسه وشبكة البيت) لئلا يصير السيرفر جسراً إليها."""
    import os
    u = urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ValueError("الرابط يجب أن يبدأ بـ http أو https")
    try:
        infos = socket.getaddrinfo(u.hostname, u.port or (443 if u.scheme == "https" else 80))
    except OSError:
        raise ValueError("تعذّر الوصول إلى العنوان (الإنترنت أو الاسم)") from None
    if os.environ.get("HSEF_TVCH_ALLOW_LOCAL"):   # للاختبار فقط
        return
    for i in infos:
        ip = ipaddress.ip_address(i[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            raise ValueError("عنوان داخلي غير مسموح")


# ----------------------------------------------------------------------------- لوحة التحكم (المدير)
def public_list(s: dict, L: dict) -> dict:
    return {"id": L["id"], "name": L["name"], "url": L.get("url") or "", "count": L.get("count", 0), "at": L.get("at", ""),
            "selected": len(s["sel"].get(L["id"], [])), "kids": len(s["kids"].get(L["id"], []))}


@bp.get("/api/admin/tvch")
@admin_required
def api_admin():
    s = load_state()
    return jsonify(lists=[public_list(s, L) for L in s["lists"]])


def _store(s: dict, lid: str, name: str, url: str, text: str) -> dict:
    chans = parse_m3u(text)
    if not chans:
        raise ValueError("لم أجد قنوات في هذه القائمة (هل هو ملف M3U؟)")
    list_file(lid).write_text(json.dumps(chans, ensure_ascii=False), "utf-8")
    from .core import now_iso
    L = next((x for x in s["lists"] if x["id"] == lid), None)
    if not L:
        L = {"id": lid}
        s["lists"].append(L)
    L.update(name=name, url=url, count=len(chans), at=now_iso())
    keep = {c["k"] for c in chans}
    s["sel"][lid] = [k for k in s["sel"].get(lid, []) if k in keep]
    s["kids"][lid] = [k for k in s["kids"].get(lid, []) if k in set(s["sel"][lid])]
    return L


@bp.post("/api/admin/tvch/list")
@admin_required
def api_add():
    """إضافة قائمة: رابط M3U (JSON: name,url) أو ملف (multipart: file,name). يُجلب عند الضغط فقط."""
    s = load_state()
    try:
        if request.files.get("file"):
            name = (request.form.get("name") or "").strip() or "قائمتي"
            text = request.files["file"].read(MAX_LIST + 1).decode("utf-8", "replace")
            url = ""
        else:
            b = body()
            url = str(b.get("url") or "").strip()
            name = str(b.get("name") or "").strip() or "قائمتي"
            text = fetch_text(url)
        lid = "l" + secrets.token_hex(3)
        L = _store(s, lid, name[:60], url, text)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception as e:  # noqa: BLE001
        return jsonify(error=f"تعذّر جلب القائمة: {e}"), 400
    save_state(s)
    log_action("tvch_add", L["name"])
    return jsonify(ok=True, list=public_list(s, L))


@bp.post("/api/admin/tvch/list/<lid>/refresh")
@admin_required
def api_refresh(lid):
    s = load_state()
    L = next((x for x in s["lists"] if x["id"] == lid), None)
    if not L:
        abort(404)
    if not L.get("url"):
        return jsonify(error="هذه القائمة من ملف، أضفها من جديد لتحديثها"), 400
    try:
        _store(s, lid, L["name"], L["url"], fetch_text(L["url"]))
    except Exception as e:  # noqa: BLE001
        return jsonify(error=f"تعذّر التحديث: {e}"), 400
    save_state(s)
    return jsonify(ok=True, list=public_list(s, L))


@bp.delete("/api/admin/tvch/list/<lid>")
@admin_required
def api_del(lid):
    s = load_state()
    s["lists"] = [x for x in s["lists"] if x["id"] != lid]
    s["sel"].pop(lid, None)
    s["kids"].pop(lid, None)
    list_file(lid).unlink(missing_ok=True)
    save_state(s)
    return jsonify(ok=True)


@bp.get("/api/admin/tvch/list/<lid>/channels")
@admin_required
def api_channels(lid):
    """صفحة من قنوات القائمة (بحث q، مجموعة g) مع علامات المختار والأطفال، و`groups` للتصفية."""
    s = load_state()
    if not any(x["id"] == lid for x in s["lists"]):
        abort(404)
    chans = load_channels(lid)
    q = (request.args.get("q") or "").strip().lower()
    g = request.args.get("g") or ""
    only = request.args.get("only") == "1"
    sel, kids = set(s["sel"].get(lid, [])), set(s["kids"].get(lid, []))
    rows = [c for c in chans if (not q or q in c["n"].lower()) and (not g or c["g"] == g) and (not only or c["k"] in sel)]
    off = max(0, int(request.args.get("off", 0) or 0))
    groups = sorted({c["g"] for c in chans if c["g"]})
    return jsonify(total=len(rows), groups=groups[:300],
                   items=[{"k": c["k"], "n": c["n"], "g": c["g"], "sel": c["k"] in sel, "kid": c["k"] in kids}
                          for c in rows[off:off + 120]])


@bp.post("/api/admin/tvch/select")
@admin_required
def api_select():
    """{list, keys:[…], on: bool, kids: bool}: يضيف/يزيل قنوات من «تظهر على التلفاز» (أو من «للأطفال»).
    إزالة قناة من التلفاز تزيلها من الأطفال أيضاً؛ وإضافتها للأطفال تضيفها للتلفاز."""
    b = body()
    lid = str(b.get("list") or "")
    s = load_state()
    if not any(x["id"] == lid for x in s["lists"]):
        abort(404)
    valid = {c["k"] for c in load_channels(lid)}
    keys = [k for k in (b.get("keys") or []) if k in valid][:2000]
    on, kids = bool(b.get("on")), bool(b.get("kids"))
    sel, kd = s["sel"].setdefault(lid, []), s["kids"].setdefault(lid, [])
    if kids:
        for k in keys:
            if on:
                if k not in kd:
                    kd.append(k)
                if k not in sel:
                    sel.append(k)
            elif k in kd:
                kd.remove(k)
    else:
        for k in keys:
            if on and k not in sel:
                sel.append(k)
            elif not on and k in sel:
                sel.remove(k)
                if k in kd:
                    kd.remove(k)
    save_state(s)
    return jsonify(ok=True, selected=len(sel), kids=len(kd))


# ----------------------------------------------------------------------------- التلفاز
def sign(url: str) -> str:
    key = str(current_app.config.get("SECRET_KEY") or "").encode()
    return hmac.new(key, url.encode(), hashlib.sha256).hexdigest()[:20]


def proxied(url: str) -> str:
    u = base64.urlsafe_b64encode(url.encode()).decode().rstrip("=")
    return f"/api/tv/tvch/p?u={u}&s={sign(url)}"


def visible(s: dict, kid: bool) -> list[dict]:
    """القنوات الظاهرة: قائمة كل قائمة بترتيب الاختيار، وللطفل ما أُذن له فقط. الرقم تسلسلي عبر القوائم."""
    out, n = [], 0
    for L in s["lists"]:
        by = {c["k"]: c for c in load_channels(L["id"])}
        allow = set(s["kids"].get(L["id"], [])) if kid else None
        chans = []
        for k in s["sel"].get(L["id"], []):
            c = by.get(k)
            if c and (allow is None or k in allow):
                n += 1
                chans.append({"num": n, "k": k, "n": c["n"], "g": c["g"], "src": proxied(c["u"]),
                              "hls": bool(re.search(r"\.m3u8?(\?|$)", c["u"], re.I))})
        if chans:
            out.append({"id": L["id"], "name": L["name"], "channels": chans})
    return out


def has_any(db_, u) -> bool:
    """للمربع الرئيسي: هل في القنوات ما يراه هذا الشخص؟"""
    try:
        from .kids import _is_kid
        s = load_state()
        if not s["lists"]:
            return False
        if _is_kid(u):
            return any(s["kids"].get(L["id"]) for L in s["lists"])
        return any(s["sel"].get(L["id"]) for L in s["lists"])
    except Exception:  # noqa: BLE001
        return False


@bp.get("/api/tv/tvch")
def api_tv():
    from .kids import _is_kid
    from .tv import tv_user
    u = tv_user()
    return jsonify(lists=visible(load_state(), _is_kid(u)), kid=bool(_is_kid(u)))


def _rewrite_manifest(text: str, base: str) -> str:
    def sub_uri(m):
        return 'URI="' + proxied(urljoin(base, m.group(1))) + '"'
    out = []
    for line in text.splitlines():
        if not line.strip():
            out.append(line)
        elif line.startswith("#"):
            out.append(re.sub(r'URI="([^"]+)"', sub_uri, line))
        else:
            out.append(proxied(urljoin(base, line.strip())))
    return "\n".join(out) + "\n"


@bp.get("/api/tv/tvch/p")
def api_proxy():
    """يمرّر البث (m3u8 وأجزاءه أو ملفاً مباشراً) للتلفاز؛ الرابط موقّع من السيرفر نفسه فقط."""
    from .tv import tv_user
    tv_user()
    try:
        raw = request.args.get("u", "")
        url = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)).decode()
    except Exception:  # noqa: BLE001
        abort(400)
    if not hmac.compare_digest(sign(url), request.args.get("s", "")):
        abort(403)
    try:
        check_public(url)
        hdr = {"User-Agent": UA}
        if request.headers.get("Range"):
            hdr["Range"] = request.headers["Range"]
        resp = urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=15)   # noqa: S310
    except Exception as e:  # noqa: BLE001
        return Response(f"stream error: {e}", 502)
    final = resp.geturl()
    ctype = (resp.headers.get("Content-Type") or "").lower()
    if re.search(r"\.m3u8?(\?|$)", final, re.I) or "mpegurl" in ctype:
        try:
            text = resp.read(MAX_LIST).decode("utf-8", "replace")
        finally:
            resp.close()
        return Response(_rewrite_manifest(text, final), mimetype="application/vnd.apple.mpegurl",
                        headers={"Cache-Control": "no-store"})

    def gen():
        try:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                yield chunk
        finally:
            resp.close()
    out = Response(stream_with_context(gen()), status=resp.status, mimetype=ctype.split(";")[0] or "video/mp2t",
                   headers={"Cache-Control": "no-store"})
    return out


# ----------------------------------------------------------------------------- التطبيق (مدمج في النظام)
APP_DIR = Path(__file__).resolve().parent.parent / "static" / "tvapps" / "tv"


@bp.get("/tv/tv/", defaults={"sub": "index.html"})
@bp.get("/tv/tv/<path:sub>")
def tv_app(sub):
    from .tv import tv_guard
    tv_guard()
    p = (APP_DIR / sub).resolve()
    if APP_DIR.resolve() not in p.parents or not p.is_file():
        abort(404)
    return send_file(p, conditional=True, max_age=0)
