"""البند 79: «تصدير تقرير للدعم» من «سجل النشاط» (للمدير فقط).
ملف ZIP صغير يرسله صاحب الجهاز عند مشكلة: معلومات الجهاز، وسجل النشاط، وحالة التحديث والتوقيع، وأخطاء السجلات،
والتشخيصات (الشبكة، اليد، الأجهزة، الصوت). بلا كلمات سر ولا مفاتيح ولا ملفات العائلة: كل نص يمر بـ redact()."""
from __future__ import annotations

import io
import json
import os
import platform
import re
import shutil
import socket
import zipfile
from datetime import datetime

from flask import current_app

from .core import get_db, paths

MAX_PART = 2_000_000   # حد كل ملف داخل التقرير (بايت)

README = """HOME ANAB — تقرير للدعم / support report
ما فيه: الإصدار ومعلومات الجهاز والأقراص، وسجل النشاط (آخر 500)، وحالة التحديث والتوقيع، وأخطاء وتحذيرات سجلات النظام
لهذا التشغيل، وتشخيص الشبكة ويد التحكم والأجهزة والصوت.
يحتوي أسماء الحسابات وأسماء الأجهزة وعناوين الشبكة الداخلية، ولا يحتوي كلمات سر أو مفاتيح أو ملفات العائلة (حُذفت بفلتر).
Contains account/device names; no passwords, keys or family files.
"""

# اسم ثم = أو : ثم قيمة ← تُستبدل القيمة. ("key pressed" لا يتأثر لأنه بلا = أو :)
_KV = re.compile(r'(?i)(["\']?\b(?:[\w.-]*(?:psk|pass(?:word|wd|phrase)?|pwd|token|secret|api[_-]?key|private[_-]?key|'
                 r'auth(?:orization)?|cookie|session|key)[\w.-]*)\b["\']?\s*(?:=|:)\s*)'
                 r'("(?:[^"\\]|\\.)*"|\'[^\']*\'|[^\s,;}\]]+)')
_RAW = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"\b(?:pbkdf2|scrypt):[^\s\"']+"),          # بصمات كلمات المرور
    re.compile(r"\btskey-[\w-]+"),                         # Tailscale
    re.compile(r"(?i)\bBearer\s+[\w.~+/=-]+"),
]


def redact(text: str, extra: list[str] | tuple = ()) -> str:
    text = str(text)
    for s in extra:   # أسرار معروفة (مثل secret_key) تُحذف أينما ظهرت
        if s and len(s) >= 4:
            text = text.replace(s, "***")
    for r in _RAW:
        text = r.sub("***", text)

    def kv(m):
        v = m.group(2)
        if v.lower() in ("true", "false", "null", "none", '""', "''", "0", "1", "yes", "no") or v.startswith(("{", "[")):
            return m.group(0)
        return m.group(1) + ('"***"' if v.startswith('"') else "***")
    return _KV.sub(kv, text)


def _read(p: str, n: int = 4000) -> str:
    try:
        with open(p, errors="replace") as f:
            return f.read(n).strip()
    except OSError:
        return ""


def system_info() -> str:
    from . import __version__
    lines = [f"version: {__version__}", f"generated: {datetime.now().isoformat(timespec='seconds')}",
             f"hostname: {socket.gethostname()}", f"kernel: {platform.release()}", f"machine: {platform.machine()}"]
    try:
        from .system import mdns_name
        lines.append(f"network name: {mdns_name()}")
    except Exception:   # noqa: BLE001
        pass
    up = _read("/proc/uptime").split()
    if up:
        s = int(float(up[0]))
        lines.append(f"uptime: {s // 86400}d {s % 86400 // 3600}h {s % 3600 // 60}m")
    try:
        from .cpuinfo import model, temperature
        lines += [f"cpu: {model()}", f"cpu temp: {temperature()}"]
    except Exception:   # noqa: BLE001
        pass
    lines.append(f"cpu count: {os.cpu_count()}")
    try:
        lines.append(f"load: {os.getloadavg()}")
    except OSError:
        pass
    mem = {k: v for k, v in (ln.split(":", 1) for ln in _read("/proc/meminfo").splitlines() if ":" in ln)}
    for k in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
        if k in mem:
            lines.append(f"{k}: {mem[k].strip()}")
    for name, path in (("data", str(paths().data)), ("root", "/")):
        try:
            u = shutil.disk_usage(path)
            lines.append(f"disk {name}: used {u.used / 1e9:.1f} GB of {u.total / 1e9:.1f} GB (free {u.free / 1e9:.1f} GB)")
        except OSError:
            pass
    try:
        from .health import raid_arrays, smart_disks
        lines.append("disks (SMART): " + json.dumps(smart_disks(), ensure_ascii=False))
        lines.append("raid: " + json.dumps(raid_arrays(), ensure_ascii=False))
    except Exception as e:   # noqa: BLE001
        lines.append(f"disks: (failed: {e})")
    lines.append(f"os: {_read('/etc/os-release', 600).splitlines()[0] if _read('/etc/os-release') else '?'}")
    return "\n".join(lines)


def activity(limit: int = 500) -> str:
    rows = get_db().execute("SELECT ts, username, ip, action, detail FROM logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return "\n".join(" | ".join(str(r[k] or "") for k in ("ts", "username", "ip", "action", "detail")) for r in rows)


def build() -> tuple[str, bytes]:
    """يرجع (اسم الملف، محتوى ZIP)."""
    from . import __version__
    from .storage import helper
    secrets_ = [str(current_app.config.get("SECRET_KEY") or "")]
    parts: dict[str, str] = {}

    def part(name, fn):
        try:
            parts[name] = fn()
        except Exception as e:   # noqa: BLE001  فشل قسم لا يوقف الباقي
            parts[name] = f"(failed: {type(e).__name__}: {e})"

    part("system.txt", system_info)
    part("activity-log.txt", activity)
    ok, out = helper("support-report", timeout=240)
    if ok:
        try:
            data = json.loads(out)
        except ValueError:
            data = {"support-report": out}
        names = {"update-status": "update-status.json", "net-diag": "diag-network.json", "pad-diag": "diag-gamepad.json",
                 "hw-diag": "diag-hardware.json", "audio": "diag-audio.json"}
        for k, v in data.items():
            parts[names.get(k, f"{k}.txt")] = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    else:
        parts["root-parts.txt"] = f"(not available: {out})"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("00-README.txt", README)
        for name, text in parts.items():
            t = redact(text, secrets_)
            if len(t) > MAX_PART:
                t = t[-MAX_PART:]
            z.writestr(name, t)
    fname = f"HOME-ANAB-report-{__version__}-{datetime.now():%Y-%m-%d-%H%M}.zip"
    return fname, buf.getvalue()
