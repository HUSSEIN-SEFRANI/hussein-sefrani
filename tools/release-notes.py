#!/usr/bin/env python3
"""نص «ما الجديد» البسيط الذي يظهر على الجهاز عند التحديث (لوحة التحكم ← النظام ← التحديث).

يأخذ قسم `## v<الرقم>` من CHANGELOG.md ويحوّله إلى نص عادي: سطر لكل تعديل، بلا تنسيق ماركداون، وبلا أسطر طويلة.
يستعمله النشر (`.github/workflows/homenas-iso.yml`) فيضع النتيجة في `notes` داخل latest.json (لا تدخل في التوقيع).

    python3 tools/release-notes.py 2.1.3 home-nas/CHANGELOG.md

قاعدة الكتابة (صاحب المشروع، 2026-12-10): كل تعديل في CHANGELOG سطر قصير بلغة المستخدم، بلا أسماء ملفات ولا أرقام بنود.
"""
import re
import sys

LINE_MAX = 220     # سطر أطول من هذا يُقصّ (الكتابة الصحيحة: جملة أو جملتان)
TOTAL_MAX = 3500   # الجهاز يقصّ عند 4000
EMOJI = re.compile(r"^[←-⯿　-〿\U0001F000-\U0001FAFF☀-➿️]")


def plain(s: str) -> str:
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)       # [نص](رابط) ← نص
    s = re.sub(r"`([^`]*)`", r"\1", s)                    # `كود`
    s = re.sub(r"\*\*|__", "", s)                         # **غامق**
    s = re.sub(r"\s+", " ", s).strip()
    return s


def clip(s: str) -> str:
    if len(s) <= LINE_MAX:
        return s
    cut = s[:LINE_MAX]
    for sep in (". ", "، ", " "):                         # عند نهاية جملة أو كلمة
        i = cut.rfind(sep)
        if i > LINE_MAX // 2:
            return cut[:i].rstrip(" .،") + "…"
    return cut + "…"


def notes(version: str, text: str) -> str:
    out, inside = [], False
    for raw in text.splitlines():
        if raw.startswith("## "):
            if inside:
                break
            inside = re.match(rf"## v{re.escape(version)}(\s|$)", raw) is not None
            continue
        if not inside:
            continue
        m = re.match(r"\s*[-*]\s+(.*)", raw)
        if not m:
            continue                                      # الفقرات والعناوين الفرعية لا تدخل
        line = clip(plain(m.group(1)))
        if not line:
            continue
        out.append(line if EMOJI.match(line) else "• " + line)
    res, n = [], 0
    for line in out:
        if n + len(line) + 1 > TOTAL_MAX:
            break
        res.append(line); n += len(line) + 1
    return "\n".join(res)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: release-notes.py <version> <CHANGELOG.md>")
    sys.stdout.write(notes(sys.argv[1], open(sys.argv[2], encoding="utf-8").read()))
