"""HOME ANAB — وضع «إنقاذ» (البند 119). يعمل داخل hsef-installer حين تقلع الفلاشة بخيار الإنقاذ.

لا يمسح شيئاً ولا يهيّئ قرصاً إلا الوجهة بتأكيد؛ يركّب نظام القرص للقراءة فقط، وكل كتابة بتأكيد مكتوب.
أربعة أعمال: نسخ الملفات إلى USB، كلمة المدير، فحص القرص، إصلاح الإقلاع.
"""
import json
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import time
from pathlib import Path

FAKE = os.environ.get("HSEF_INSTALLER_FAKE") == "1"
MNT = Path(os.environ.get("HSEF_RESCUE_MNT", "/mnt/rescue"))
OUT = Path(os.environ.get("HSEF_RESCUE_OUT", "/mnt/rescue-out"))
LABEL = "hsef-root"
CONFIRM = "123"            # كلمة التأكيد المكتوبة (نفس قاعدة بقية النظام)
MIN_PW = 6                 # نفس حدّ check_password_strength في homenas/system.py
CALLS: list = []           # في الاختبار: كل أمر «نفّذناه»
lock = threading.Lock()
cur = {"dev": None, "ro": True}      # النظام المركّب حالياً
job = {"name": None, "running": False, "percent": 0, "detail": "", "result": None, "error": None}
_logf = Path(os.environ.get("HSEF_RESCUE_LOG", "/var/log/hsef-installer.log"))


def log(msg):
    try:
        with open(_logf, "a") as f:
            f.write(time.strftime("%H:%M:%S ") + "[rescue] " + msg + "\n")
    except OSError:
        pass


class Err(Exception):
    def __init__(self, code, msg=""):
        super().__init__(msg or code)
        self.code = code


def run(cmd, check=True, timeout=None, **kw):
    log("$ " + " ".join(map(str, cmd)))
    CALLS.append(list(map(str, cmd)))
    if FAKE:
        return subprocess.CompletedProcess(cmd, 0, "", "")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
    except FileNotFoundError:
        raise Err("tool", cmd[0])
    except subprocess.TimeoutExpired:
        raise Err("timeout", cmd[0])
    if check and r.returncode != 0:
        raise Err("cmd", f"{cmd[0]}: {(r.stderr or r.stdout).strip()[-300:]}")
    return r


# ----------------------------------------------------------------------------- الأقراص
def _lsblk() -> list:
    out = subprocess.run(["lsblk", "-J", "-b", "-o", "NAME,PATH,LABEL,FSTYPE,SIZE,TYPE,TRAN,RM,MODEL,PKNAME,MOUNTPOINT"],
                         capture_output=True, text=True).stdout
    flat = []

    def walk(n, parent):
        n["_parent"] = parent
        flat.append(n)
        for c in n.get("children") or []:
            walk(c, n)
    for d in json.loads(out or "{}").get("blockdevices", []):
        walk(d, None)
    return flat


def _root_disks(dev: str) -> set:
    """الأقراص الفيزيائية التي يقوم عليها نظام HOME ANAB (قسم عادي أو مرآة: يظهر الجهاز md تحت كل عضو)."""
    res = set()
    for n in _lsblk():
        if n.get("path") == dev:
            d = _disk_of(n)
            if d:
                res.add(d)
    return res


def find_systems() -> list:
    if FAKE:
        return [{"dev": "/dev/sda3", "size": 500107862016, "raid": False}]
    run(["mdadm", "--assemble", "--scan", "--readonly"], check=False)   # المرايا للقراءة فقط
    run(["udevadm", "settle"], check=False)
    res, seen = [], set()
    for n in _lsblk():
        if n.get("label") == LABEL and n.get("fstype") == "ext4" and n.get("path") not in seen:
            seen.add(n["path"])
            res.append({"dev": n["path"], "size": int(n.get("size") or 0), "raid": str(n.get("type") or "").startswith("raid")})
    return res


def _known(dev: str) -> str:
    if not any(s["dev"] == dev for s in find_systems()):
        raise Err("bad dev")
    return dev


def _mounted() -> bool:
    return FAKE or os.path.ismount(MNT)


def release():
    """فكّ كل ما ركّبناه (قبل الفحص أو الإطفاء)."""
    for p in (OUT,):
        run(["umount", "-R", str(p)], check=False)
    run(["umount", "-R", str(MNT)], check=False)
    cur.update(dev=None, ro=True)


def mount_system(dev: str) -> dict:
    _known(dev)
    release()
    MNT.mkdir(parents=True, exist_ok=True)
    run(["mount", "-o", "ro,noload", dev, str(MNT)])     # للقراءة فقط، بلا إعادة تشغيل سجل ext4
    cur.update(dev=dev, ro=True)
    return info()


def _inside(p: Path) -> Path:
    r = p.resolve()
    if r != MNT.resolve() and MNT.resolve() not in r.parents:
        raise Err("path")
    return r


def _cfg() -> dict:
    try:
        return json.loads((MNT / "etc/homenas/config.json").read_text())
    except (OSError, ValueError):
        return {}


def data_root() -> Path:
    dd = str(_cfg().get("data_dir") or "/srv/homenas/data")
    return _inside(MNT / dd.lstrip("/"))


def db_path() -> Path:
    return data_root() / "@system" / "nas.db"


def folders() -> list:
    root = data_root()
    res = []
    for kind in ("homes", "shares"):
        d = root / kind
        if d.is_dir():
            for c in sorted(d.iterdir()):
                if c.is_dir() and not c.is_symlink() and not c.name.startswith("#"):
                    res.append({"id": f"{kind}/{c.name}", "name": c.name, "kind": kind})
    if (root / "@system").is_dir():
        res.append({"id": "@system", "name": "@system", "kind": "system"})
    return res


def info() -> dict:
    meta = {}
    try:
        meta = json.loads((MNT / "etc/homenas/install.json").read_text())
    except (OSError, ValueError):
        pass
    return {"dev": cur["dev"], "version": meta.get("version"), "installed": meta.get("installed"),
            "lang": meta.get("lang"), "data_dir": str(_cfg().get("data_dir") or "/srv/homenas/data"),
            "folders": folders(), "ro": cur["ro"]}


def usb_targets() -> list:
    """أقسام الأقراص الخارجية (USB) فقط: ليست الفلاشة التي أقلعنا منها ولا أقراص النظام."""
    if FAKE:
        return json.loads(os.environ.get("HSEF_RESCUE_FAKE_USB", "[]"))
    boot = ""
    try:
        src = subprocess.run(["findmnt", "-no", "SOURCE", "/run/live/medium"], capture_output=True, text=True).stdout.strip()
        boot = src
    except OSError:
        pass
    avoid = set()
    if cur["dev"]:
        avoid = _root_disks(cur["dev"])
    nodes = _lsblk()
    res = []
    for d in nodes:
        if d.get("type") != "disk" or not (d.get("tran") == "usb" or d.get("rm") in (True, "1", 1)):
            continue
        if d["path"] in avoid or (boot and boot.startswith(d["path"])):
            continue
        kids = [c for c in (d.get("children") or []) if c.get("type") == "part"]
        base = {"disk": d["path"], "model": (d.get("model") or "").strip(), "size": int(d.get("size") or 0)}
        if not kids:
            res.append({**base, "part": d["path"], "fs": "", "label": "", "whole": True})
        for k in kids:
            res.append({**base, "part": k["path"], "fs": k.get("fstype") or "", "label": k.get("label") or "",
                        "size": int(k.get("size") or 0), "whole": False})
    return res


# ----------------------------------------------------------------------------- المهام الطويلة
def _start(name, fn, *a):
    with lock:
        if job["running"]:
            raise Err("busy")
        job.update(name=name, running=True, percent=0, detail="", result=None, error=None)

    def body():
        try:
            res = fn(*a)
            with lock:
                job.update(result=res, percent=100)
        except Err as e:
            log(f"ERROR {name}: {e.code} {e}")
            with lock:
                job.update(error=e.code, detail=str(e)[-300:])
        except Exception as e:   # pragma: no cover
            log(f"ERROR {name}: {e}")
            with lock:
                job.update(error="other", detail=str(e)[-300:])
        finally:
            with lock:
                job["running"] = False
    t = threading.Thread(target=body, daemon=True)
    t.start()
    return t


def _prog(frac, detail=None):
    with lock:
        job["percent"] = round(max(0, min(1, frac)) * 100, 1)
        if detail is not None:
            job["detail"] = detail


# ----------------------------------------------------------------------------- 1) نسخ الملفات
def _du(paths) -> int:
    tot = 0
    for p in paths:
        r = run(["du", "-sb", str(p)], check=False, timeout=900)
        try:
            tot += int(r.stdout.split()[0])
        except (IndexError, ValueError):
            pass
    return tot


def do_copy(ids, part, fmt):
    root = data_root()
    srcs = []
    for i in ids:
        srcs.append((i, _inside(root / i)))
    if fmt:
        _prog(0.02, "format")
        tool = shutil.which("mkfs.exfat") and ["mkfs.exfat", "-L", "HOMEANAB"] or ["mkfs.ext4", "-F", "-L", "HOMEANAB"]
        tgt = next((t for t in usb_targets() if t["part"] == part), {})
        if tgt.get("whole"):
            run(["parted", "-s", part, "mklabel", "gpt", "mkpart", "data", "1MiB", "100%"])
            run(["partprobe", part], check=False)
            run(["udevadm", "settle"], check=False)
            part = part + ("p1" if re.search(r"\d$", part) else "1")
        run(tool + [part])
    OUT.mkdir(parents=True, exist_ok=True)
    fs = next((t["fs"] for t in usb_targets() if t["part"] == part), "") if not fmt else ""
    opts = ["-t", "ntfs3"] if fs == "ntfs" else []
    run(["mount"] + opts + [part, str(OUT)])
    try:
        dest = OUT / ("HOME-ANAB-rescue-" + time.strftime("%Y%m%d-%H%M"))
        dest.mkdir(parents=True, exist_ok=True)
        need = _du([p for _, p in srcs])
        free = shutil.disk_usage(OUT).free if not FAKE else need + 1
        if need > free:
            raise Err("space", f"{need}/{free}")
        n = len(srcs)
        for k, (i, p) in enumerate(srcs):
            to = dest / i
            to.mkdir(parents=True, exist_ok=True)
            _prog(k / n, i)
            ex = ["--exclude=/cache/", "--exclude=/tmp/"] if i == "@system" else []
            flags = ["-aH"] if fs in ("", "ext4", "ext3") else ["-rt", "--no-perms", "--no-owner", "--no-group"]
            if FAKE:
                run(["rsync"] + flags + ex + [str(p) + "/", str(to) + "/"])
                continue
            pr = subprocess.Popen(["rsync"] + flags + ex + ["--info=progress2", "--no-inc-recursive", str(p) + "/", str(to) + "/"],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in pr.stdout:
                m = re.search(r"(\d+)%", line)
                if m:
                    _prog((k + int(m.group(1)) / 100) / n, i)
            if pr.wait() not in (0, 23, 24):
                raise Err("cmd", f"rsync {pr.returncode}")
        run(["sync"])
        return {"dest": dest.name}
    finally:
        run(["umount", str(OUT)], check=False)


# ----------------------------------------------------------------------------- 2) كلمة المدير
def pw_ok(pw: str) -> bool:
    return len(pw or "") >= MIN_PW


def _read_db():
    """نقرأ من نسخة مؤقتة (السجل WAL لا يُقرأ من قرص للقراءة فقط)."""
    src = db_path()
    if not src.is_file():
        raise Err("nodb")
    tmp = Path(tempfile.mkdtemp())
    for suf in ("", "-wal"):
        if Path(str(src) + suf).exists():
            shutil.copy2(str(src) + suf, tmp / ("nas.db" + suf))
    c = sqlite3.connect(tmp / "nas.db")
    c.row_factory = sqlite3.Row
    return c, tmp


def admins() -> list:
    c, tmp = _read_db()
    try:
        return [{"id": r["id"], "username": r["username"], "disabled": bool(r["disabled"])}
                for r in c.execute("SELECT id, username, disabled FROM users WHERE is_admin=1 ORDER BY id")]
    finally:
        c.close()
        shutil.rmtree(tmp, ignore_errors=True)


def _remount(rw: bool):
    run(["mount", "-o", "remount," + ("rw" if rw else "ro"), str(MNT)])
    cur["ro"] = not rw


def reset_password(uid, pw, confirm):
    if confirm != CONFIRM:
        raise Err("confirm")
    if not pw_ok(pw):
        raise Err("weak")
    if not any(a["id"] == uid for a in admins()):
        raise Err("bad user")
    from werkzeug.security import generate_password_hash
    h = generate_password_hash(pw)
    _remount(True)
    try:
        c = sqlite3.connect(db_path())
        try:
            name = c.execute("SELECT username FROM users WHERE id=? AND is_admin=1", (uid,)).fetchone()[0]
            c.execute("UPDATE users SET password_hash=? WHERE id=? AND is_admin=1", (h, uid))
            try:
                c.execute("INSERT INTO logs(ts, username, ip, action, detail) VALUES (?,?,?,?,?)",
                          (time.strftime("%Y-%m-%dT%H:%M:%S"), name, "rescue", "إعادة ضبط كلمة المدير (وضع الإنقاذ)", ""))
            except sqlite3.Error:
                pass
            c.commit()
            try:
                c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            except sqlite3.Error:
                pass
        finally:
            c.close()
        run(["sync"])
    finally:
        _remount(False)
    return {"username": name}


# ----------------------------------------------------------------------------- 3) فحص القرص
def smart_cmd(disk):
    return ["smartctl", "-H", "-A", "-i", disk]


def parse_smart(text: str) -> dict:
    health = "unknown"
    m = re.search(r"overall-health[^:]*:\s*(\S+)", text) or re.search(r"SMART Health Status:\s*(\S+)", text)
    if m:
        health = "ok" if m.group(1).upper() in ("PASSED", "OK") else "bad"
    vals = {}
    for key, name in (("Reallocated_Sector_Ct", "realloc"), ("Current_Pending_Sector", "pending"), ("Offline_Uncorrectable", "uncorrectable"),
                      ("Temperature_Celsius", "temp"), ("Power_On_Hours", "hours")):
        m = re.search(rf"{key}\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+(\d+)", text)
        if m:
            vals[name] = int(m.group(1))
    if health == "ok" and any(vals.get(k, 0) > 0 for k in ("realloc", "pending", "uncorrectable")):
        health = "warn"
    return {"health": health, **vals}


def do_smart():
    if not cur["dev"]:
        raise Err("nodev")
    disks = sorted(_root_disks(cur["dev"])) if not FAKE else ["/dev/sda"]
    res = []
    for i, d in enumerate(disks):
        _prog(i / max(1, len(disks)), d)
        r = run(smart_cmd(d), check=False, timeout=60)
        res.append({"disk": d, **parse_smart(r.stdout or "")} if (r.stdout or FAKE) else {"disk": d, "health": "unknown"})
    return {"disks": res}


def fsck_cmd(dev, repair):
    return ["e2fsck", "-fp" if repair else "-fn", dev]


FSCK_TXT = {0: "clean", 1: "fixed", 2: "reboot", 4: "errors", 8: "error", 12: "error", 16: "error", 32: "error", 128: "error"}


def do_fsck(repair):
    dev = cur["dev"]
    if not dev:
        raise Err("nodev")
    _prog(0.05, "umount")
    run(["umount", "-R", str(MNT)], check=False)       # الفحص على قسم غير مركّب
    try:
        r = run(fsck_cmd(dev, repair), check=False, timeout=7200)
        code = r.returncode
        tail = "\n".join((r.stdout or "").strip().splitlines()[-12:])
        return {"code": code, "state": FSCK_TXT.get(code, "errors" if code & 4 else "error" if code & 8 else "fixed"),
                "repair": repair, "tail": tail}
    finally:
        run(["mount", "-o", "ro,noload", dev, str(MNT)], check=False)
        cur["ro"] = True


# ----------------------------------------------------------------------------- 4) إصلاح الإقلاع
def do_boot():
    dev = cur["dev"]
    if not dev:
        raise Err("nodev")
    disks = sorted(_root_disks(dev)) if not FAKE else ["/dev/sda"]
    efi = Path("/sys/firmware/efi").exists()
    _remount(True)
    mounted = []
    try:
        esp = None
        for n in (_lsblk() if not FAKE else []):
            if n.get("fstype") == "vfat" and (n.get("label") or "").upper() == "EFI" and _disk_of(n) in disks:
                esp = n["path"]
                break
        if efi and not esp and not FAKE:
            raise Err("noesp")
        if esp:
            (MNT / "boot/efi").mkdir(parents=True, exist_ok=True)
            run(["mount", esp, str(MNT / "boot/efi")])
            mounted.append(str(MNT / "boot/efi"))
        for m in ("dev", "proc", "sys", "run"):
            run(["mount", "--rbind", f"/{m}", str(MNT / m)])
            run(["mount", "--make-rslave", str(MNT / m)], check=False)
            mounted.append(str(MNT / m))
        ch = ["chroot", str(MNT)]
        _prog(0.2, "grub")
        if efi:
            r = run(ch + ["grub-install", "--target=x86_64-efi", "--efi-directory=/boot/efi", "--bootloader-id=debian",
                          "--uefi-secure-boot", "--force-extra-removable", "--recheck"], check=False)
            if r.returncode != 0:
                run(ch + ["grub-install", "--target=x86_64-efi", "--efi-directory=/boot/efi", "--bootloader-id=debian",
                          "--uefi-secure-boot", "--removable", "--no-nvram"])
        else:
            for d in disks:
                run(ch + ["grub-install", "--target=i386-pc", "--recheck", d])
        _prog(0.7, "update-grub")
        run(ch + ["update-grub"])
        run(["sync"])
        return {"efi": efi}
    finally:
        for m in reversed(mounted):
            run(["umount", "-R", "-l", m], check=False)
        _remount(False)


def _disk_of(n):
    p = n
    while p and p.get("type") != "disk":
        p = p.get("_parent")
    return p["path"] if p else None


# ----------------------------------------------------------------------------- الواجهة البرمجية
def handle(method: str, path: str, d: dict):
    """يرجع (كود، بيانات) أو None إن لم يكن المسار من الإنقاذ."""
    if not path.startswith("/api/rescue/"):
        return None
    ep = path[len("/api/rescue/"):]
    try:
        if method == "GET":
            if ep == "scan":
                return 200, {"systems": find_systems()}
            if ep == "info":
                if not cur["dev"]:
                    raise Err("nodev")
                return 200, info()
            if ep == "usb":
                return 200, {"targets": usb_targets()}
            if ep == "admins":
                return 200, {"admins": admins()}
            if ep == "job":
                with lock:
                    return 200, dict(job)
            return 404, {"error": "not found"}
        if ep == "mount":
            return 200, mount_system(str(d.get("dev") or ""))
        if ep == "copy":
            ids = d.get("folders") or []
            valid = {f["id"] for f in folders()}
            if not ids or not all(isinstance(i, str) and i in valid for i in ids):
                raise Err("bad folder")
            part = str(d.get("part") or "")
            tgt = next((t for t in usb_targets() if t["part"] == part), None)
            if not tgt:
                raise Err("bad target")
            fmt = bool(d.get("format"))
            if fmt and d.get("confirm") != CONFIRM:
                raise Err("confirm")
            if not fmt and tgt["whole"]:
                raise Err("confirm")      # قرص بلا أقسام لا يُستعمل إلا بالتهيئة المؤكدة
            _start("copy", do_copy, ids, part, fmt)
            return 200, {"ok": True}
        if ep == "password":
            if not cur["dev"]:
                raise Err("nodev")
            return 200, reset_password(d.get("id"), str(d.get("password") or ""), str(d.get("confirm") or ""))
        if ep == "smart":
            _start("smart", do_smart)
            return 200, {"ok": True}
        if ep == "fsck":
            repair = bool(d.get("repair"))
            if repair and d.get("confirm") != CONFIRM:
                raise Err("confirm")
            _start("fsck", do_fsck, repair)
            return 200, {"ok": True}
        if ep == "boot":
            if d.get("confirm") != CONFIRM:
                raise Err("confirm")
            _start("boot", do_boot)
            return 200, {"ok": True}
        return 404, {"error": "not found"}
    except Err as e:
        return 400, {"error": e.code, "detail": str(e)[-300:]}
