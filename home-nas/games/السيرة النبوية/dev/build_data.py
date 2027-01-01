#!/usr/bin/env python3
"""البند 154: يولّد seerah-data.js من نسخة OpenITI لسيرة ابن هشام (الشاملة 23833، تحقيق السقا وآخرين، ط2 1375هـ).
لا يُكتب أي نص تاريخي يدوياً: كل نص يُنسخ من المصدر كما هو، والمزال فقط: علامات الصفحات (PageVnnPnnn)، علامات
المقاطع (msNNN)، وعلامة استمرار السطر (~~) وتكرار المسافات. الاستعمال:
  python3 -I build_data.py <ملف المصدر .completed> [المجلد الناتج]
يتحقق من تجزئة المصدر (SRC_SHA) فيفشل إن اختلف الملف."""
import hashlib, json, re, sys
from pathlib import Path

SRC_SHA = "8e0d274c7bf5433d0c160aceca7e446f545be02a054035239b2dd349b5c399cd"
# القسم: من عنوان «ولادة رسول الله ... ورضاعته» حتى ما قبل عنوان «حديث الحمس» (عنواني الكتاب نفسه؛ لا اختيار يدوي للأحداث)
SECTIONS = [{"id": "pre", "from": "### | ولادة رسول الله صلى الله عليه وسلم ورضاعته", "to": "### | حديث الحمس"}]
PAGE = re.compile(r"PageV(\d+)P(\d+)")
MS = re.compile(r"\bms\d{3}\b")


def main(src: Path, out: Path):
    raw = src.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SRC_SHA, "تجزئة المصدر مختلفة"
    lines = raw.decode("utf-8").split("\n")
    # موضع كل علامة صفحة: (رقم السطر، الجزء، الصفحة). العلامة تختم نص الصفحة (اصطلاح OpenITI)
    marks = [(i, int(m.group(1)), int(m.group(2))) for i, l in enumerate(lines) for m in PAGE.finditer(l)]

    def page_at(i):
        for j, v, p in marks:
            if j >= i:
                return v, p
        return marks[-1][1:]

    def find(h, start=0):
        for i in range(start, len(lines)):
            if lines[i].strip() == h:
                return i
        raise SystemExit("لم أجد العنوان: " + h)

    secs = []
    for s in SECTIONS:
        a = find(s["from"]); b = find(s["to"], a)
        events, cur = [], None
        group = None
        for i in range(a, b):
            l = lines[i]
            if l.startswith("### |") and not l.startswith("### ||"):
                group = l[5:].strip()
                cur = {"heading": group, "by": "book", "group": None, "start": i, "body": []}
                events.append(cur)
            elif l.startswith("### ||"):
                h = l[6:].strip().rstrip(":").strip()
                cur = {"heading": h, "by": "editor", "group": group, "start": i, "body": []}
                events.append(cur)
            elif cur is not None and l.strip():
                cur["body"].append((i, l))
        out_events = []
        for k, e in enumerate(events):
            if not e["body"]:
                continue   # عنوان رئيسي بلا نص مباشر (نصّه تحت عناوينه الفرعية)
            paras = []
            for i, l in e["body"]:
                t = PAGE.sub("", l)
                t = MS.sub("", t)
                if t.startswith("#"):
                    paras.append(t[1:].strip())
                elif t.startswith("~~") and paras:
                    paras[-1] += " " + t[2:].strip()
                elif paras:
                    paras[-1] += " " + t.strip()
                else:
                    paras.append(t.strip())
            paras = [re.sub(r"\s+", " ", p).strip() for p in paras if p.strip()]
            first, last = e["body"][0][0], e["body"][-1][0]
            v1, p1 = page_at(first); v2, p2 = page_at(last)
            out_events.append({"id": f"{s['id']}-{len(out_events)+1}", "heading": re.sub(r"\s+", " ", e["heading"]),
                               "by": e["by"], "group": e["group"], "text": paras,
                               "source": {"book": "ibn-hisham", "vol": v1, "page": p1, "vol_to": v2, "page_to": p2}})
        secs.append({"id": s["id"], "events": out_events})
    data = {"books": {"ibn-hisham": {
        "title": "السيرة النبوية لابن هشام", "author": "عبد الملك بن هشام بن أيوب الحميري المعافري، أبو محمد (المتوفى: 213هـ)",
        "edition": "تحقيق مصطفى السقا وإبراهيم الأبياري وعبد الحفيظ الشلبي، شركة مكتبة ومطبعة مصطفى البابي الحلبي وأولاده بمصر، الطبعة الثانية، 1375هـ - 1955م",
        "digital": "OpenITI (0213IbnHisham.SiraNabawiyya.Shamela0023833-ara1، نسخة المكتبة الشاملة)"}}, "sections": secs}
    out.mkdir(parents=True, exist_ok=True)
    js = "window.SEERAH = " + json.dumps(data, ensure_ascii=False, indent=0) + ";\n"
    (out / "seerah-data.js").write_text(js, encoding="utf-8")
    man = {"source_file": "0213IbnHisham.SiraNabawiyya.Shamela0023833-ara1.completed", "source_sha256": SRC_SHA,
           "seerah-data.js": hashlib.sha256(js.encode("utf-8")).hexdigest(),
           "events": {s["id"]: len(s["events"]) for s in secs}}
    (out / "MANIFEST.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(man)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent)
