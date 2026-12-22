"""مواقيت المسجد من Mawaqit.

صفحة كل مسجد على mawaqit.net تحمل جدول السنة كاملة (لكل يوم: الفجر، الشروق، الظهر، العصر، المغرب، العشاء)
داخل كائن confData. نقرأ الجدول مرة واحدة ونحفظه، فيعمل السيرفر بعدها بدون إنترنت طوال السنة.
طريقتان: من رابط الصفحة (كروميوم الجهاز بلا واجهة يفتحها ويقرأ window.confData؛ يحتاج إنترنت لحظة التحديث)،
أو من ملف JSON بحقول الجدول (نُسخ من الصفحة على كمبيوتر آخر) فلا يحتاج الجهاز إنترنت أبداً.
"""
from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

KEYS = ("fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha")
HOSTS = ("mawaqit.net", "www.mawaqit.net")


def _object_after(text: str, marker: str) -> dict | None:
    """يستخرج كائن JSON الذي يلي marker (مثل confData =) بعدّ الأقواس مع احترام النصوص."""
    m = re.search(marker, text)
    if not m:
        return None
    i = text.find("{", m.end())
    if i < 0:
        return None
    depth, in_str, esc = 0, False, False
    for j in range(i, len(text)):
        c = text[j]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[i:j + 1])
                except ValueError:
                    return None
    return None


def _hm(v) -> str | None:
    m = re.match(r"^\s*(\d{1,2}):(\d{2})", str(v or ""))
    return f"{int(m.group(1)):02d}:{m.group(2)}" if m and int(m.group(1)) < 24 and int(m.group(2)) < 60 else None


def _clean_conf(conf: dict) -> dict:
    """تحقق صارم من الجدول ثم حقول الجدول فقط (لا شيء آخر من confData: فيه إعدادات شاشة المسجد)."""
    cal_in = conf.get("calendar") if isinstance(conf, dict) else None
    if not isinstance(cal_in, list) or len(cal_in) != 12:
        raise ValueError("لم أجد جدول المواقيت في هذا الملف. تأكد أنه جدول مسجد من Mawaqit.")
    cal = []
    for month in cal_in:
        days = {}
        for d, row in (month if isinstance(month, dict) else {}).items():
            if not str(d).isdigit() or not 1 <= int(d) <= 31:
                continue
            if isinstance(row, list) and len(row) >= 6:
                t = [_hm(x) for x in row[:6]]
                if all(t):
                    days[str(int(d))] = t
        cal.append(days)
    if sum(len(m) for m in cal) < 300:
        raise ValueError("جدول المواقيت ناقص")
    iqama = None
    if isinstance(conf.get("iqamaCalendar"), list) and len(conf["iqamaCalendar"]) == 12:
        iqama = [{str(d): [str(x)[:12] for x in r[:8]] for d, r in m.items() if isinstance(r, list)} if isinstance(m, dict) else {}
                 for m in conf["iqamaCalendar"]]
    return {"name": str(conf.get("name") or "").strip()[:80] or "المسجد", "calendar": cal, "iqama": iqama,
            "jumua": _hm(conf.get("jumua")) or None,
            "fetched": datetime.now().isoformat(timespec="minutes"), "year": date.today().year}


def parse(text: str) -> dict:
    """يقبل ملف JSON بحقول الجدول (name, calendar, iqamaCalendar, jumua)، أو HTML فيه confData = {...} مقروءاً."""
    t = (text or "").lstrip("\ufeff \r\n\t")
    conf = None
    if t.startswith("{"):
        try:
            conf = json.loads(t)
        except ValueError:
            conf = None
    if conf is None:
        conf = _object_after(text or "", r"(?:var|let|const)\s+confData\s*=") or _object_after(text or "", r"confData\s*=")
    if not conf:
        raise ValueError("لم أجد جدول المواقيت في هذا الملف. ارفع ملف الجدول (JSON) كما في الشرح، أو استعمل الرابط.")
    return _clean_conf(conf)


def check_url(url: str) -> str:
    url = (url or "").strip()
    m = re.match(r"^https://([^/]+)/[A-Za-z0-9_\-/%.]+$", url)
    if not m or m.group(1).lower() not in HOSTS:
        raise ValueError("ضع رابط صفحة المسجد على mawaqit.net، مثل: https://mawaqit.net/fr/اسم-المسجد")
    return url


def fetch(url: str) -> dict:
    """يفتح الصفحة كزائر عادي بكروميوم الجهاز بلا واجهة (الموقع يشفّر الجدول داخل الصفحة ويفكّه جافاسكربت المتصفح). طلب واحد."""
    import subprocess
    from . import sysadmin
    check_url(url)
    if not sysadmin.available():
        raise ValueError("تحميل الرابط يعمل على جهاز HOME ANAB نفسه. ارفع ملف الجدول بدلاً منه.")
    try:
        r = subprocess.run(["sudo", "-n", sysadmin.HELPER, "mawaqit-fetch", url], capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        raise ValueError("انتهت مهلة تحميل صفحة المسجد. جرّب لاحقاً أو ارفع ملف الجدول.")
    if r.returncode != 0:
        err = (r.stderr or "").lower()
        if "not installed" in err:
            raise ValueError("شاشة التلفاز غير مثبّتة (يلزم متصفحها لقراءة الصفحة). ارفع ملف الجدول بدلاً منه.")
        raise ValueError("تعذّر تحميل صفحة المسجد (لا إنترنت أو تغيّرت الصفحة). ارفع ملف الجدول بدلاً منه.")
    try:
        data = _clean_conf(json.loads(r.stdout))
    except ValueError as e:
        raise ValueError(str(e))
    data["url"] = url
    return data


# ----------------------------------------------------------------------------- الحفظ والقراءة
def file(system_dir: Path) -> Path:
    return system_dir / "mawaqit.json"


def save(system_dir: Path, data: dict):
    f = file(system_dir)
    f.write_text(json.dumps(data, ensure_ascii=False))


def load(system_dir: Path) -> dict | None:
    try:
        return json.loads(file(system_dir).read_text())
    except (OSError, ValueError):
        return None


def times_for(data: dict | None, d: date) -> dict | None:
    if not data:
        return None
    try:
        row = data["calendar"][d.month - 1].get(str(d.day))
    except (KeyError, IndexError, AttributeError):
        return None
    return dict(zip(KEYS, row)) if row else None


def summary(data: dict | None) -> dict | None:
    if not data:
        return None
    return {"name": data.get("name"), "url": data.get("url"), "fetched": data.get("fetched"), "year": data.get("year"),
            "days": sum(len(m) for m in data.get("calendar") or []), "jumua": data.get("jumua")}
