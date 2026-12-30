"""لوحة التحكم ← الجهاز ← إدارة التخزين (v1.9.7).

- الأقراص: الحجم، والنوع، ودور كل قرص (النظام، مرآة RAID، بيانات، نسخ احتياطي، جديد)، وصحته (SMART) وحرارته.
- مصفوفات RAID مع تقدّم إعادة البناء.
- «ماذا يشغل المساحة؟»: لكل فرد من العائلة (والصور منها)، ولكل مجلد مشترك، وتسجيلات الكاميرات، وفيديو التلفاز
  المجهّز. يُحسب في الخلفية ويُحفظ، لأن حساب أحجام المجلدات بطيء على الأقراص الكبيرة.
- العمليات على قرص جديد (عبر hsef-extras disk-run ← homenas-disk، في الخلفية): قرص منفصل، أو قرص نسخ احتياطي،
  أو مرآة RAID 1 من قرصين، أو استبدال قرص معطوب في مرآة. كلها تمسح القرص، فتحتاج كلمة مرور المدير وكتابة «مسح».
- البند 94: قرص داخلي جديد في جهاز مستعمل (نُصِّب بقرص واحد) ← تنبيه ونافذة للمدير، ودمجه مع قرص النظام
  بـ RAID 1 (join-mirror) أو RAID 0 (join-stripe)، مع الحجم الناتج قبل التأكيد. «لاحقاً» يُحفظ بالرقم التسلسلي.
- البند 106: مجمّعات التخزين: أقراص جديدة ← مجمّع Basic أو RAID 0/1/5/6/10 في /srv/homenas/disks/<الاسم>،
  للبيانات فقط (قرص النظام لا يدخل فيها)، ثم مجلدات مشتركة عليه. pools() تعرضها مع حالتها، وpool-delete يحذفها.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

from flask import Blueprint, abort, jsonify
from werkzeug.security import check_password_hash

from .core import admin_required, body, current_user, get_db, get_setting, log_action, paths, set_setting

bp = Blueprint("storage", __name__)

HELPER = "/usr/local/sbin/hsef-extras"
APPLIANCE = os.environ.get("HOMENAS_APPLIANCE") == "1"
CONFIRM_WORD = "123"   # البند 38: أرقام تُكتب بأي لغة (مثل إعادة ضبط المصنع)
OP_LABEL = {"add": "قرص منفصل", "backup-disk": "قرص النسخ الاحتياطي", "mirror": "مرآة RAID 1", "replace": "استبدال قرص في المرآة",
            "join-mirror": "دمج مع القرص الحالي: RAID 1 (مرآة)", "join-stripe": "دمج مع القرص الحالي: RAID 0 (جمع المساحة)",
            "detach": "فصل القرص عن المصفوفة", "wipe": "مسح القرص",   # البند 103
            "pool": "إنشاء مجمّع تخزين", "pool-delete": "حذف مجمّع التخزين"}   # البند 106
DISKS_MNT = os.environ.get("HSEF_DISKS_MNT", "/srv/homenas/disks").rstrip("/") + "/"   # البند 107: متغير للاختبار
BACKUP_MNT = "/srv/homenas/backup"
MIB = 1048576
GB = 1000 ** 3

_usage = {"running": False, "result": None}
THUMB_DIRS = ("thumbs", "previews", "fthumbs", "fpreview", "tvpdf")   # تُصنع من جديد وحدها عند الحاجة
_lock = threading.Lock()


def helper(*args, timeout=60, nice=False) -> tuple[bool, str]:
    fake = os.environ.get("HSEF_EXTRAS_FAKE") == "1"
    if not fake and not (APPLIANCE and os.path.exists(HELPER)):
        return False, "not available"
    cmd = [HELPER, *args] if not fake else ["python3", str(Path(__file__).resolve().parent.parent / "appliance" / "hsef-extras"), *args]
    pre = ["nice", "-n", "19", "ionice", "-c3"] if nice and shutil.which("ionice") else []   # البند 152: قياس بطيء بلا إبطاء الواجهة
    try:
        r = subprocess.run(pre + (cmd if fake else ["sudo", "-n", *cmd]), capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    return r.returncode == 0, (r.stdout if r.returncode == 0 else (r.stderr or r.stdout)).strip()


def available() -> bool:
    return os.environ.get("HSEF_EXTRAS_FAKE") == "1" or (APPLIANCE and os.path.exists(HELPER))


# ----------------------------------------------------------------------------- ماذا يشغل المساحة؟
# البند 67: نوع كل ملف (للعرض «حسب النوع»)
KINDS = {
    "photo": {"jpg", "jpeg", "png", "heic", "heif", "dng", "gif", "webp", "bmp", "tif", "tiff", "raw", "cr2", "nef", "arw"},
    "video": {"mp4", "mkv", "mov", "avi", "m4v", "webm", "ts", "mts", "m2ts", "wmv", "3gp", "mpg", "mpeg"},
    "audio": {"mp3", "m4a", "wav", "flac", "aac", "ogg", "opus", "wma"},
    "doc": {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "odt", "ods", "odp", "rtf", "csv", "md", "epub"},
    "archive": {"zip", "rar", "7z", "iso", "tar", "gz", "xz", "bz2", "exe", "msi", "apk", "dmg", "img"},
}
_EXT = {e: k for k, es in KINDS.items() for e in es}


def _walk(p: Path, kinds: dict | None = None, top: int = 6) -> dict:
    """الحجم الكلي، وأكبر المجلدات الفرعية المباشرة، ويُضاف حجم كل نوع ملف إلى kinds."""
    total, children, loose = 0, {}, 0
    for r, ds, fs in os.walk(p, onerror=lambda e: None):
        ds[:] = [d for d in ds if not os.path.islink(os.path.join(r, d))]
        rel = os.path.relpath(r, p)
        child = None if rel == "." else rel.split(os.sep, 1)[0]
        for f in fs:
            try:
                n = os.lstat(os.path.join(r, f)).st_size
            except OSError:
                continue
            total += n
            if child is None:
                loose += n
            else:
                children[child] = children.get(child, 0) + n
            if kinds is not None:
                k = _EXT.get(f.rsplit(".", 1)[-1].lower() if "." in f else "", "other")
                kinds[k] = kinds.get(k, 0) + n
    items = sorted(({"name": "سلة المحذوفات" if k == "#recycle" else k, "total": v} for k, v in children.items() if v), key=lambda x: -x["total"])
    rest = sum(x["total"] for x in items[top:]) + loose
    items = items[:top] + ([{"name": "ملفات أخرى", "total": rest}] if rest else [])
    return {"total": total, "children": items}


def _size(p: Path) -> int:
    return _walk(p)["total"]


def _compute(data_paths, folders: list[tuple[str, str]], users: dict):
    try:
        kinds = {}
        people = []
        for u in sorted(os.listdir(data_paths.homes)):
            d = data_paths.homes / u
            if d.is_dir():
                w = _walk(d, kinds)
                photos = _size(d / "Photos") if (d / "Photos").is_dir() else 0
                people.append({"name": users.get(u, u), "total": w["total"], "photos": photos, "children": w["children"]})
        shares, seen = [], set()
        for name, path in folders:
            p = Path(path)
            if p.is_dir() and str(p.resolve()) not in seen:
                seen.add(str(p.resolve()))
                w = _walk(p, kinds)
                shares.append({"name": name, "total": w["total"], "children": w["children"]})
        thumbs = sum(_size(data_paths.cache / d) for d in THUMB_DIRS if (data_paths.cache / d).is_dir())
        other = [{"name": "تسجيلات الكاميرات", "total": _size(data_paths.system / "cameras")},
                 {"name": "فيديو التلفاز المجهّز", "total": _size(data_paths.cache / "tv-video"), "clear": "tv-video"},
                 {"name": "مصغرات الصور والمعاينات", "total": thumbs, "clear": "thumbs"}]
        res = {"t": int(time.time()), "people": sorted(people, key=lambda x: -x["total"]),
               "shares": sorted(shares, key=lambda x: -x["total"]), "other": [x for x in other if x["total"]],
               "kinds": {k: v for k, v in kinds.items() if v}}
        try:
            (data_paths.cache / "storage-usage.json").write_text(json.dumps(res, ensure_ascii=False))
        except OSError:
            pass
        _usage["result"] = res
    finally:
        _usage["running"] = False


def usage_result(data_paths):
    if _usage["result"] is None:
        try:
            _usage["result"] = json.loads((data_paths.cache / "storage-usage.json").read_text())
        except (OSError, ValueError):
            pass
    return _usage["result"]


# ----------------------------------------------------------------------------- البند 152: تفصيل «النظام والبرامج»
_sysu = {"running": False, "result": None}
SYS_PARTS = {   # id ← (الاسم، الترتيب)
    "usr": "النظام والبرامج", "logs": "سجلات النظام", "db": "قاعدة بيانات HOME ANAB",
    "updates": "التحديثات والنسخة السابقة", "apt": "ذاكرة الحزم المؤقتة", "tmp": "ملفات مؤقتة",
    "faces": "تعريفات الوجوه ونماذجها", "chromium": "كروميوم التلفاز", "other": "أخرى"}
SYS_FILE = "system-usage.json"
LOGS_KEEP_DAYS = 365


def sysusage_result(data_paths):
    if _sysu["result"] is None:
        try:
            _sysu["result"] = json.loads((data_paths.cache / SYS_FILE).read_text())
        except (OSError, ValueError):
            pass
    return _sysu["result"]


def _compute_sys(data_paths):
    try:
        ok, out = helper("system-usage", timeout=900, nice=True)
        if not ok:
            return
        res = json.loads(out)
        merged = {}
        for x in res.get("parts", []):
            k = "tmp" if x["id"] == "tmp_data" else x["id"]   # @system/tmp مع المؤقتات
            m = merged.setdefault(k, {"id": k, "size": 0, "fs": x["fs"]})
            m["size"] += int(x["size"])
        res["parts"] = list(merged.values())
        try:
            (data_paths.cache / SYS_FILE).write_text(json.dumps(res))
        except OSError:
            pass
        _sysu["result"] = res
    except Exception:   # noqa: BLE001  فشل القياس لا يوقف شيئاً
        pass
    finally:
        _sysu["running"] = False


def start_sysusage():
    if not available():
        return
    with _lock:
        if _sysu["running"]:
            return
        _sysu["running"] = True
    threading.Thread(target=_compute_sys, args=(paths(),), daemon=True).start()


def start_usage():
    start_sysusage()
    with _lock:
        if _usage["running"]:
            return
        _usage["running"] = True
    db = get_db()
    folders = [(r["name"], r["path"]) for r in db.execute("SELECT name, path FROM folders ORDER BY name")]
    users = {r["username"]: (r["display_name"] or "").strip() or r["username"] for r in db.execute("SELECT username, display_name FROM users")}
    threading.Thread(target=_compute, args=(paths(), folders, users), daemon=True).start()


# ----------------------------------------------------------------------------- الواجهات
_info_cache = {"t": 0.0, "v": None}


def disk_info(max_age: float = 0) -> dict:
    """hsef-extras disk-info: {disks, system}. max_age للتنبيهات (كل 20 ث) حتى لا يُشغَّل lsblk كل مرة."""
    if max_age and _info_cache["v"] is not None and time.time() - _info_cache["t"] < max_age:
        return _info_cache["v"]
    ok, out = helper("disk-info", timeout=30)
    try:
        v = json.loads(out) if ok else {}
    except ValueError:
        v = {}
    v = {"disks": v.get("disks") or [], "system": v.get("system") or {}}
    _info_cache.update(t=time.time(), v=v)
    return v


# ----------------------------------------------------------------------------- البند 94: قرص داخلي جديد
def disk_key(d: dict) -> str:
    """مفتاح «لاحقاً»: الرقم التسلسلي (يبقى إن تغيّر اسم القرص sdb ← sdc)، وإلا الموديل والحجم."""
    return (d.get("serial") or f"{d.get('model') or '?'}:{d.get('size') or 0}").strip()


def is_fresh(d: dict) -> bool:
    """قرص داخلي جديد فعلاً: غير مستعمل، ليس USB، ليس من أقسامنا (HOMENAS/hsef)، ولا مذكور في fstab."""
    return (d.get("role") == "new" and d.get("internal") is not False and d.get("tran") != "usb"
            and not d.get("ours") and not d.get("in_fstab") and (d.get("size") or 0) >= GB)


def component_bytes(new_size: int, root_size: int) -> int:
    """مثل join_component_kib في homenas-disk: أصغر قسمي النظام ناقص هامش، بمضاعفات 64 KiB."""
    small = min(new_size - 516 * MIB, root_size)
    return max(0, (small - 16 * MIB) // 1024 // 64 * 64 * 1024)


def join_plan(d: dict, system: dict, arrays: list | None = None) -> list[dict]:
    """الخيارات لقرص جديد مع الحجم الناتج، ولماذا يُمنع خيار. op = العملية في homenas-disk."""
    size = d.get("size") or 0
    internal = d.get("internal") is not False and d.get("tran") != "usb"
    opts = [{"op": "add", "ok": True, "result": size},
            {"op": "join-mirror", "ok": False, "result": None, "why": ""},
            {"op": "join-stripe", "ok": False, "result": None, "why": ""},
            {"op": "backup-disk", "ok": True, "result": size}]
    mirror, stripe = opts[1], opts[2]
    t = system.get("type")
    degraded = any(not a.get("healthy") for a in (arrays or []))
    if not internal:
        why = "الدمج للأقراص الداخلية فقط (هذا قرص USB)."
    elif t in ("raid1", "raid0"):
        why = ("الجهاز يعمل بمرآة RAID 1 أصلاً." + (" المرآة ناقصة: استعمل «استبدال القرص المعطّل»." if degraded else "")
               if t == "raid1" else "الجهاز يعمل بـ RAID 0 أصلاً.")
        if degraded:
            opts.insert(1, {"op": "replace", "ok": True, "result": None})
    elif t != "part" or system.get("part_num") != 3 or not system.get("esp"):
        why = "تقسيم قرص النظام غير معروف (لم يُنصَّب من ملف ISO لـ HOME ANAB؟)، فلا يمكن الدمج تلقائياً."
    else:
        why = ""
        comp = component_bytes(size, system.get("root_size") or 0)
        used = system.get("used") or 0
        fits = used + used // 20 + 1024 * MIB <= comp
        disk_size = system.get("disk_size") or 0
        mirror["result"], stripe["result"] = comp, 2 * comp
        if size < disk_size:
            mirror["why"] = f"القرص الجديد أصغر من القرص الحالي. للمرآة يلزم قرص بحجم {disk_size / GB:.0f} GB أو أكبر."
        elif not fits:
            mirror["why"] = "البيانات الحالية لا تتسع على القرص الجديد."
        else:
            mirror["ok"] = True
        if not fits:
            stripe["why"] = f"البيانات المستعملة الآن ({used / GB:.0f} GB) لا تتسع على القرص الجديد. للجمع يلزم أن يتسع الجديد لكل ما هو مستعمل."
        else:
            stripe["ok"] = True
    if why:
        mirror["why"] = stripe["why"] = why
    return opts


def new_disks(info: dict | None = None, arrays: list | None = None, all_: bool = False) -> list[dict]:
    """الأقراص الداخلية الجديدة مع خياراتها. بلا all_: بدون ما ضغط عليه المدير «لاحقاً»."""
    if arrays is None:
        from .health import raid_arrays
        arrays = raid_arrays()
    info = info or disk_info()
    later = set(json.loads(get_setting("disk_later", "[]") or "[]"))
    out = []
    for d in info["disks"]:
        if not is_fresh(d):
            continue
        k = disk_key(d)
        if not all_ and k in later:
            continue
        out.append({"name": d["name"], "model": d.get("model") or "", "size": d.get("size") or 0, "serial": d.get("serial") or "",
                    "key": k, "rota": d.get("rota"), "tran": d.get("tran"), "later": k in later, "foreign": d.get("foreign"),
                    "plan": join_plan(d, info["system"], arrays)})
    return out


def alerts() -> list[dict]:
    """لتنبيهات «نظرة عامة» (health.build_alerts): قرص داخلي جديد لم يُستعمل ولم يُؤجَّل."""
    if not available():
        return []
    try:
        news = new_disks(disk_info(max_age=60))
    except Exception:   # noqa: BLE001
        return []
    return [{"level": "warn", "title": "وُجد قرص مستعمل من جهاز آخر" if d.get("foreign") else "وُجد قرص داخلي جديد",
             "text": f"{d['model'] or d['name']} ({d['size'] / GB:.0f} GB)"
                     + (f": عليه بيانات من جهاز آخر ({foreign_text(d['foreign'])}). اختر من «التخزين» هل تعيد استعماله (يُمسح كل ما عليه)."
                        if d.get("foreign") else ": اختر كيف تستعمله من «التخزين»."),
             "go": "storage", "disk": d["name"]} for d in news]


def foreign_text(f: dict | None) -> str:
    """البند 105: ما وُجد على القرص المستعمل، بلغة بسيطة: «مصفوفة RAID وLVM وntfs»."""
    if not f:
        return ""
    parts = (["مصفوفة RAID"] if "raid" in f.get("kinds", []) else []) + (["LVM"] if "lvm" in f.get("kinds", []) else []) + list(f.get("fstypes") or [])
    return " و".join(parts) if parts else "أقسام قديمة"


def _disks() -> list[dict]:
    from .health import smart_disks
    info = disk_info()
    roles = {d["name"]: d for d in info["disks"]}
    smart = {d["name"]: d for d in smart_disks()}
    names = list(roles) or list(smart)
    out = []
    for n in names:
        d = {**smart.get(n, {}), **roles.get(n, {})}
        d.setdefault("name", n)
        d["health"] = ("bad" if smart.get(n, {}).get("passed") is False
                       else "warn" if (smart.get(n, {}).get("reallocated") or 0) > 0 or (smart.get(n, {}).get("pending") or 0) > 0
                       else "ok" if smart.get(n, {}).get("passed") else None)
        for k in ("temp", "hours", "reallocated", "pending", "passed"):
            d[k] = smart.get(n, {}).get(k)
        out.append(d)
    return out


# ----------------------------------------------------------------------------- البند 103: إدارة قرص موجود
def disk_actions(d: dict, arrays: list, folders: list[tuple[str, str]]) -> dict:
    """ماذا يمكن أن يُفعل بهذا القرص الآن، ولماذا لا: فصل عن المصفوفة، مسح، استعمال (منفصل/مصفوفة/نسخ)."""
    role = d.get("role")
    out = {"detach": {"ok": False, "why": ""}, "wipe": {"ok": False, "why": ""}, "use": role == "new"}
    det = out["detach"]
    if d.get("raid"):
        a = next((x for x in arrays if x["name"] == d["raid"]), None)
        active = [m for m in (a or {}).get("members", []) if not m["failed"] and not m["spare"]]
        if not a:
            det["why"] = "لم تُعرف المصفوفة."
        elif a["level"] != "raid1":
            det["why"] = f"هذا القرص جزء من {a['level'].upper()}: فصله يُضيع بيانات القرصين. يُفصل قرص من مرآة RAID 1 فقط."
        elif not a["healthy"] or a.get("action"):
            det["why"] = "المرآة ناقصة أو تُبنى الآن. انتظر حتى تصبح «سليمة»."
        elif len(active) < 2:
            det["why"] = "لا يبقى في المرآة قرص آخر يعمل."
        else:
            det["ok"] = True
    else:
        det["why"] = "القرص ليس في مصفوفة RAID."
    w = out["wipe"]
    mounts = d.get("mounts") or []
    if role == "system":
        w["why"] = "قرص النظام لا يُمسح."
    elif (d.get("raid") or role == "raid") and any(m.startswith(DISKS_MNT) for m in mounts):   # البند 106
        w["why"] = "القرص في مجمّع تخزين: احذف المجمّع كله من «مجمّعات التخزين» (بعد نقل مجلداته)."
    elif d.get("raid") or role == "raid":
        w["why"] = "القرص في مصفوفة RAID: افصله عن المصفوفة أولاً."
    elif any(not (m.startswith(DISKS_MNT) or m == BACKUP_MNT) for m in mounts):
        w["why"] = "هذا القرص يحمل بيانات HOME ANAB."
    else:
        used = [n for n, fp in folders for m in mounts if m.startswith(DISKS_MNT) and (fp == m or fp.startswith(m.rstrip("/") + "/"))]
        if used:
            w["why"] = f"المجلد المشترك «{used[0]}» على هذا القرص: احذفه من «المجلدات المشتركة» أولاً (أو انقل ملفاته)."
        else:
            w["ok"] = True
    return out


# ----------------------------------------------------------------------------- البند 106: مجمّعات التخزين
# min: أقل عدد أقراص، max: أكثر عدد، even: عدد زوجي، lose(n): كم قرصاً يمكن أن يتعطل بلا ضياع، space(n, s): المساحة
POOL_LEVELS = {
    "basic": {"label": "Basic", "min": 1, "max": 1, "lose": lambda n: 0, "space": lambda n, s: s,
              "desc": "قرص واحد بلا حماية: إن تعطّل يضيع ما عليه فقط."},
    "raid1": {"label": "RAID 1", "min": 2, "max": 4, "lose": lambda n: n - 1, "space": lambda n, s: s,
              "desc": "نسخة متطابقة على كل قرص. المساحة = قرص واحد، ويبقى كل شيء ما دام قرص واحد يعمل."},
    "raid5": {"label": "RAID 5", "min": 3, "max": 12, "lose": lambda n: 1, "space": lambda n, s: (n - 1) * s,
              "desc": "المساحة = كل الأقراص إلا قرصاً واحداً، ويتحمّل تعطّل قرص واحد. الأنسب لـ 3 أقراص أو أكثر."},
    "raid6": {"label": "RAID 6", "min": 4, "max": 12, "lose": lambda n: 2, "space": lambda n, s: (n - 2) * s,
              "desc": "المساحة = كل الأقراص إلا قرصين، ويتحمّل تعطّل قرصين معاً. أكثر أماناً من RAID 5."},
    "raid10": {"label": "RAID 10", "min": 4, "max": 12, "even": True, "lose": lambda n: 1, "space": lambda n, s: n // 2 * s,
               "desc": "أزواج من المرايا: نصف المساحة، وأسرع، ويتحمّل تعطّل قرص واحد على الأقل (قرص من كل زوج)."},
    "raid0": {"label": "RAID 0", "min": 2, "max": 12, "lose": lambda n: 0, "space": lambda n, s: n * s, "danger": True,
              "desc": "مساحة كل الأقراص معاً وأسرع، بلا أي حماية: إن تعطّل أي قرص تضيع كل بيانات المجمّع."},
}
POOL_NAME = re.compile(r"^[A-Za-z0-9_-]{1,16}$")
MD_OVERHEAD = 136 * MIB   # القسم (1 MiB) + بيانات mdadm 1.2 (حتى 128 MiB) + هامش


def pool_levels_meta() -> list[dict]:
    return [{"id": k, **{x: v for x, v in m.items() if not callable(v)}} for k, m in POOL_LEVELS.items()]


def pool_plan(level: str, disks: list[dict]) -> dict:
    """هل تصلح هذه الأقراص لهذه الصيغة؟ مع المساحة الناتجة (تقريباً) وكم قرصاً يمكن أن يتعطّل."""
    m = POOL_LEVELS.get(level)
    n = len(disks)
    if not m:
        return {"ok": False, "why": "صيغة غير معروفة"}
    out = {"ok": False, "why": "", "result": None, "lose": None, "level": level}
    if n < m["min"]:
        out["why"] = f"{m['label']} يحتاج {m['min']} أقراص على الأقل." if m["min"] > 1 else "اختر قرصاً."
    elif n > m["max"]:
        out["why"] = "Basic لقرص واحد. لأكثر من قرص اختر صيغة RAID." if level == "basic" else f"{m['label']}: {m['max']} أقراص على الأكثر."
    elif m.get("even") and n % 2:
        out["why"] = f"{m['label']} يحتاج عدداً زوجياً من الأقراص."
    elif level != "basic" and any(d.get("tran") == "usb" or d.get("internal") is False for d in disks):
        out["why"] = "RAID للأقراص الداخلية فقط: قرص USB قد ينفصل فتتعطل المصفوفة."
    else:
        s = min(d.get("size") or 0 for d in disks)
        s = max(0, s - (MIB if level == "basic" else MD_OVERHEAD))
        out.update(ok=True, result=m["space"](n, s), lose=m["lose"](n),
                   unused=sum(max(0, (d.get("size") or 0) - min(x.get("size") or 0 for x in disks)) for d in disks) if level != "basic" else 0)
    return out


def pools(disks: list[dict], arrays: list[dict], folders: list[tuple[str, str]]) -> list[dict]:
    """كل مجمّع = ما هو مركّب في /srv/homenas/disks/<الاسم> (مصفوفة md أو قرص Basic، ومنها «القرص المنفصل» القديم)."""
    groups: dict[str, list[dict]] = {}
    for d in disks:
        for mnt in d.get("mounts") or []:
            if mnt.startswith(DISKS_MNT) and "/" not in mnt[len(DISKS_MNT):].strip("/"):
                groups.setdefault(mnt.rstrip("/"), []).append(d)
    out = []
    for mnt, ds in sorted(groups.items()):
        name = mnt.rsplit("/", 1)[-1]
        md = next((d.get("raid") for d in ds if d.get("raid")), None)
        a = next((x for x in arrays if x["name"] == md), None) if md else None
        level = (a or {}).get("level") or ("basic" if not md else "")
        n = (len(a.get("slots") or "") or len(a["members"])) if a else len(ds)   # المتدهورة: العدد الكامل من [UU_]
        meta = POOL_LEVELS.get(level)
        try:
            du = shutil.disk_usage(mnt)
            total, used = du.total, du.used
        except OSError:
            total = used = None
        bad_disk = any(d.get("health") == "bad" for d in ds)
        if a:
            # RAID 5/6 الجديد يُبنى في mdstat «ناقصاً مع recovery»: هذا بناء لا عطل
            state = "building" if a.get("action") else ("degraded" if not a["healthy"] else "ok")
        else:
            state = "warn" if bad_disk else "ok"
        if bad_disk and state == "ok":
            state = "warn"
        on = [f for f, fp in folders if fp == mnt or str(fp).startswith(mnt + "/")]
        out.append({"name": name, "mount": mnt, "level": level, "label": (meta or {}).get("label") or level.upper() or "?",
                    "md": md, "disks": [{"name": d["name"], "model": d.get("model") or "", "size": d.get("size"), "health": d.get("health")} for d in ds],
                    "members": n, "lose": meta["lose"](n) if meta else None, "state": state,
                    "action": (a or {}).get("action"), "progress": (a or {}).get("progress"), "finish": (a or {}).get("finish"),
                    "total": total, "used": used, "folders": on,
                    "delete": {"ok": not on, "why": f"المجلد المشترك «{on[0]}» على هذا المجمّع: احذفه من «المجلدات المشتركة» أولاً (أو انقل ملفاته)." if on else ""},
                    "repair": bool(a and not a["healthy"] and not a.get("action") and level not in ("raid0", ""))})
    return out


# ----------------------------------------------------------------------------- البند 107: مجلد مشترك على مجمّع
PLACE_NAME = re.compile(r"^[A-Za-z0-9_-]{1,32}$")   # المجمّع (≤16) والقرص المنفصل القديم (add: ≤24)


def pool_mount_ok(p: str) -> bool:
    """المجمّع مركّب فعلاً (لا مجلد فارغ تحت /srv/homenas/disks يكتب على قرص النظام)."""
    return os.path.ismount(p)


def pool_mount(name: str) -> str | None:
    """مسار تركيب المجمّع إن كان الاسم آمناً والمجمّع مركّباً، وإلا None."""
    if not PLACE_NAME.match(str(name or "")):
        return None
    mnt = DISKS_MNT + name
    return mnt if os.path.isdir(mnt) and pool_mount_ok(mnt) else None


def folder_places() -> list[dict]:
    """أماكن تخزين المجلدات المشتركة غير قرص النظام: كل مجمّع مركّب، مع صيغته وحالته ومساحته."""
    try:
        names = sorted(n for n in os.listdir(DISKS_MNT) if pool_mount(n))
    except OSError:
        return []
    info = {}
    if names and available():
        try:
            from .health import raid_arrays
            info = {x["name"]: x for x in pools(_disks(), raid_arrays(), [])}
        except Exception:   # noqa: BLE001
            info = {}
    out = []
    for n in names:
        p = info.get(n, {})
        try:
            du = shutil.disk_usage(DISKS_MNT + n)
            total, free = du.total, du.free
        except OSError:
            total = free = None
        out.append({"name": n, "label": p.get("label") or "", "state": p.get("state") or "ok", "total": total, "free": free})
    return out


def folder_place(path: str, data_dir) -> dict:
    """أين المجلد المشترك؟ pool (اسم المجمّع)، أو system (داخل بيانات النظام)، أو other (مسار آخر)."""
    try:
        rp = os.path.realpath(path)
    except (OSError, ValueError):
        rp = str(path)
    if rp.startswith(DISKS_MNT):
        return {"kind": "pool", "name": rp[len(DISKS_MNT):].split("/", 1)[0]}
    dd = os.path.realpath(str(data_dir))
    if rp == dd or rp.startswith(dd.rstrip("/") + "/"):
        return {"kind": "system"}
    return {"kind": "other"}


@bp.get("/api/admin/folders/places")
@admin_required
def api_folder_places():
    """البند 107: لنافذة «مجلد مشترك جديد»: المجمّعات التي يمكن إنشاء مجلد عليها."""
    return jsonify(places=folder_places(), appliance=available())


def _volumes() -> list[dict]:
    vols, seen = [], set()
    cand = [("البيانات", paths().data)] + [(r["name"], Path(r["path"])) for r in get_db().execute("SELECT name, path FROM folders")]
    for label, p in cand:
        try:
            du = shutil.disk_usage(p)
        except OSError:
            continue
        key = (du.total, du.used)
        if key in seen:
            next(v for v in vols if v["key"] == key)["labels"].append(label)
            continue
        seen.add(key)
        vols.append({"key": key, "labels": [label], "total": du.total, "used": du.used, "free": du.free})
    for v in vols:
        v.pop("key")
    return vols


def _op_status() -> dict | None:
    ok, out = helper("disk-status", timeout=20)
    if not ok:
        return None
    st = json.loads(out)
    if st.get("op"):
        st["label"] = OP_LABEL.get(st["op"], st["op"])
    return st if st.get("op") else None


@bp.get("/api/admin/storage")
@admin_required
def api_storage():
    from .health import raid_arrays
    if usage_result(paths()) is None:
        start_usage()
    arrays = raid_arrays()
    disks = _disks()
    info = _info_cache["v"] or {"disks": [], "system": {}}
    fresh = {d["name"]: d for d in new_disks(info, arrays, all_=True)}
    folders = [(r["name"], r["path"]) for r in get_db().execute("SELECT name, path FROM folders")]
    for d in disks:
        d["actions"] = disk_actions(d, arrays, folders)
        if d["name"] in fresh:
            d["fresh"] = True
            d["plan"] = fresh[d["name"]]["plan"]
    return jsonify(available=available(), disks=disks, arrays=arrays, volumes=_volumes(),
                   usage=usage_result(paths()), usage_running=_usage["running"], sysusage=sysusage_result(paths()),
                   sysusage_running=_sysu["running"], op=_op_status(),
                   confirm_word=CONFIRM_WORD, ops=OP_LABEL, system=info["system"],
                   pools=pools(disks, arrays, folders), pool_levels=pool_levels_meta())


@bp.get("/api/admin/storage/new-disks")
@admin_required
def api_new_disks():
    """البند 94: لنافذة سطح المكتب: الأقراص الداخلية الجديدة التي لم يُضغط عليها «لاحقاً»."""
    if not available():
        return jsonify(disks=[])
    return jsonify(disks=new_disks())


@bp.post("/api/admin/storage/new-disks/later")
@admin_required
def api_new_disks_later():
    """«لاحقاً»: لا يُسأل عن هذا القرص مرة أخرى (يبقى في «التخزين»). {key} أو {name}، و{undo: true} للتراجع."""
    d = body()
    key = str(d.get("key") or "")
    if not key and d.get("name"):
        key = next((disk_key(x) for x in disk_info()["disks"] if x["name"] == d["name"]), "")
    if not key or len(key) > 200:
        abort(400, "قرص غير موجود")
    later = set(json.loads(get_setting("disk_later", "[]") or "[]"))
    (later.discard if d.get("undo") else later.add)(key)
    set_setting("disk_later", json.dumps(sorted(later)[-50:], ensure_ascii=False))
    return jsonify(ok=True)


@bp.get("/api/admin/storage/smart/<name>")
@admin_required
def api_storage_smart(name):
    """البند 103: «حالة القرص»: تفاصيل SMART لقرص واحد."""
    if not re.match(r"^[a-zA-Z0-9]+$", name) or name not in {d["name"] for d in disk_info()["disks"]}:
        abort(404, "قرص غير موجود")
    ok, out = helper("disk-smart", name, timeout=90)
    if not ok:
        abort(500, out[-300:] or "تعذّرت قراءة حالة القرص")
    return jsonify(json.loads(out))


@bp.post("/api/admin/storage/usage")
@admin_required
def api_storage_usage():
    start_usage()
    return jsonify(ok=True, running=_usage["running"])


@bp.get("/api/admin/storage/usage-last")
@admin_required
def api_storage_usage_last():
    """البند 93: آخر حساب لـ«من يشغل المساحة» (لـ«نظرة عامة») بلا بدء حساب جديد."""
    return jsonify(usage=usage_result(paths()), running=_usage["running"])


def _old_logs_where():
    from datetime import datetime, timedelta
    return (datetime.now() - timedelta(days=LOGS_KEEP_DAYS)).isoformat(timespec="seconds")


@bp.post("/api/admin/storage/system-clean")
@admin_required
def api_system_clean():
    """البند 152: «تنظيف الملفات غير الضرورية». {apply: false} معاينة، {apply: true, logs: bool} تنفيذ.
    القائمة ثابتة داخل hsef-extras system-clean؛ لا يُرسَل أي مسار من العميل. سجل النشاط الأقدم من سنة اختياري."""
    d = body()
    apply = bool(d.get("apply"))
    if not available():
        abort(400, "التنظيف غير متاح هنا")
    ok, out = helper("system-clean", "--apply" if apply else "--dry-run", timeout=600, nice=True)
    if not ok:
        abort(500, (out or "تعذّر التنظيف")[-300:])
    res = json.loads(out)
    db = get_db()
    cut = _old_logs_where()
    n_old = db.execute("SELECT COUNT(*) FROM logs WHERE ts < ?", (cut,)).fetchone()[0]
    row = db.execute("SELECT COALESCE(AVG(LENGTH(COALESCE(detail,''))+LENGTH(COALESCE(action,''))+60),0) FROM logs WHERE ts < ?", (cut,)).fetchone()[0]
    logs_bytes = int(n_old * row)
    freed_logs = 0
    if apply and d.get("logs") and n_old:
        db.execute("DELETE FROM logs WHERE ts < ?", (cut,))
        db.commit()
        db.execute("VACUUM")
        freed_logs = logs_bytes
    res["logs"] = {"count": n_old, "bytes": logs_bytes, "applied": freed_logs > 0}
    if apply:
        res["total"] = res["total"] + freed_logs
        log_action("تنظيف الملفات غير الضرورية", f"{res['total'] // MIB} MB")
        start_sysusage()
    else:
        res["total"] = res["total"]
    return jsonify(res)


@bp.get("/api/admin/storage/op")
@admin_required
def api_storage_op():
    from .health import raid_arrays
    return jsonify(op=_op_status(), arrays=raid_arrays())


@bp.post("/api/admin/storage/run")
@admin_required
def api_storage_run():
    """عملية على قرص جديد. JSON: {op, devs: [..], name?, password, confirm}
    البند 106: {op: "pool", level, name, devs: [1..12]} و{op: "pool-delete", name}."""
    if not available():
        abort(400, "إدارة الأقراص متاحة على جهاز HOME ANAB المثبّت من ملف ISO فقط")
    d = body()
    u = current_user()
    if not check_password_hash(u["password_hash"], str(d.get("password") or "")):
        abort(403, "كلمة مرور حسابك غير صحيحة")
    from .transfer import confirm_ok
    if not confirm_ok(d.get("confirm")):   # تقبل 123 و١٢٣ و۱۲۳
        abort(400, f"اكتب «{CONFIRM_WORD}» للتأكيد")
    op = d.get("op")
    devs = [str(x) for x in d.get("devs") or []]
    need = {"add": 1, "backup-disk": 1, "mirror": 2, "replace": 1, "join-mirror": 1, "join-stripe": 1,
            "detach": 1, "wipe": 1, "pool-delete": 0}.get(op)
    if op == "pool":   # البند 106: العدد حسب الصيغة
        need = len(devs) if 1 <= len(devs) <= 12 else None
    if need is None or len(devs) != need or len(set(devs)) != need:
        abort(400, "اختر القرص المناسب")
    disks = {x["name"]: x for x in _disks()}
    pool_args: list[str] = []
    if op in ("pool", "pool-delete"):
        name = str(d.get("name") or "").strip()
        if not POOL_NAME.match(name):
            abort(400, "اسم المجمّع بحروف إنجليزية وأرقام فقط، حتى 16 حرفاً (مثل pool1)")
        from .health import raid_arrays
        folders = [(r["name"], r["path"]) for r in get_db().execute("SELECT name, path FROM folders")]
        cur_pools = {x["name"]: x for x in pools(list(disks.values()), raid_arrays(), folders)}
        if op == "pool":
            if name in cur_pools:
                abort(400, f"يوجد مجمّع أو قرص باسم «{name}». اختر اسماً آخر.")
            for n in devs:
                if not re.match(r"^[a-zA-Z0-9]+$", n) or n not in disks or disks[n].get("role") != "new":
                    abort(400, f"القرص {n} غير موجود أو مستعمل. المجمّع الجديد من أقراص جديدة فقط، حتى لا يُمسح قرص فيه بياناتك.")
            plan = pool_plan(str(d.get("level") or ""), [disks[n] for n in devs])
            if not plan["ok"]:
                abort(400, plan["why"])
            pool_args = [plan["level"], name, *[f"/dev/{x}" for x in devs]]
        else:
            pl = cur_pools.get(name)
            if not pl:
                abort(400, "المجمّع غير موجود")
            if not pl["delete"]["ok"]:
                abort(400, pl["delete"]["why"])
            if os.path.realpath(str(paths().data)).startswith(pl["mount"] + "/") or os.path.realpath(str(paths().data)) == pl["mount"]:
                abort(400, "بيانات HOME ANAB على هذا المجمّع")
            pool_args = [name]
        cur = _op_status()
        if cur and not cur.get("done"):
            abort(400, "توجد عملية على الأقراص قيد التنفيذ. انتظر حتى تنتهي.")
        ok, out = helper("disk-run", op, *pool_args, timeout=60)
        if not ok:
            abort(500, out[-300:] or "فشل البدء")
        log_action("إدارة التخزين", f"{OP_LABEL[op]}: {name}" + (f" ({POOL_LEVELS[pool_args[0]]['label']}: {' '.join(devs)})" if op == "pool" else ""))
        return jsonify(ok=True, op=_op_status())
    for n in devs:
        if not re.match(r"^[a-zA-Z0-9]+$", n) or n not in disks:
            abort(400, "قرص غير موجود")
        if op in ("detach", "wipe"):   # البند 103: قرص مستعمل، بشروطه
            from .health import raid_arrays
            act = disk_actions(disks[n], raid_arrays(), [(r["name"], r["path"]) for r in get_db().execute("SELECT name, path FROM folders")])[op]
            if not act["ok"]:
                abort(400, act["why"])
            continue
        if disks[n].get("role") != "new":
            abort(400, f"القرص {n} مستعمل ({disks[n].get('role')}). العمليات هنا للأقراص الجديدة فقط، حتى لا يُمسح قرص فيه بياناتك.")
    if op == "replace":
        from .health import raid_arrays
        if not any(not a["healthy"] for a in raid_arrays()):
            abort(400, "لا توجد مرآة RAID متدهورة تحتاج استبدال قرص")
    if op.startswith("join-"):   # البند 94: الخيار مسموح لهذا القرص وهذا الجهاز؟ (الحجم، والتقسيم، وUSB)
        from .health import raid_arrays
        info = _info_cache["v"] or disk_info()
        dd = next((x for x in info["disks"] if x["name"] == devs[0]), None)
        if not dd or not is_fresh(dd):
            abort(400, "الدمج لقرص داخلي جديد فقط")
        o = next(x for x in join_plan(dd, info["system"], raid_arrays()) if x["op"] == op)
        if not o["ok"]:
            abort(400, o.get("why") or "لا يمكن الدمج")
    args = [f"/dev/{x}" for x in devs]
    if op == "add":
        name = str(d.get("name") or "").strip()
        if not re.match(r"^[A-Za-z0-9_-]{1,24}$", name):
            abort(400, "اسم القرص بحروف إنجليزية وأرقام فقط (مثل extra1)")
        args.append(name)
    cur = _op_status()
    if cur and not cur.get("done"):
        abort(400, "توجد عملية على الأقراص قيد التنفيذ. انتظر حتى تنتهي.")
    ok, out = helper("disk-run", op, *args, timeout=60)
    if not ok:
        abort(500, out[-300:] or "فشل البدء")
    log_action("إدارة التخزين", f"{OP_LABEL[op]}: {' '.join(devs)}")
    return jsonify(ok=True, op=_op_status())


@bp.post("/api/admin/storage/clear")
@admin_required
def api_storage_clear():
    """البند 21: تفريغ الذاكرة المؤقتة: فيديو التلفاز المجهّز، أو المصغرات. الأصل لا يُمس، وكلها تُصنع من جديد عند الحاجة."""
    what = body().get("what")
    p = paths()
    if what == "tv-video":
        from .tv import _tvv
        n = _tvv().clear()
        log_action("تفريغ فيديو التلفاز المجهّز", f"{n // 1048576} MB")
    elif what == "thumbs":
        n = 0
        for d in THUMB_DIRS:
            if (p.cache / d).is_dir():
                n += _size(p.cache / d)
                shutil.rmtree(p.cache / d, ignore_errors=True)
        log_action("تفريغ مصغرات الصور", f"{n // 1048576} MB")
    else:
        abort(400)
    res = usage_result(p)
    if res:   # نحدّث الرقم المعروض دون إعادة حساب كل شيء
        for x in res.get("other", []):
            if x.get("clear") == what:
                x["total"] = 0
    return jsonify(ok=True, freed=n, usage=res)
