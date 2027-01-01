#!/usr/bin/env python3
"""البند 155: يبني games/شجرة الأنبياء/data.js من نص القرآن (حزمة quran-json 3.1.2) دون كتابة أي آية باليد.
الاستعمال:  python3 -I tools/build-prophets-data.py <مجلد package/dist> [المخرج]
- مواضع الذكر تُستخرج آلياً بمطابقة كلمة الاسم (مع حروف الجر الملتصقة) على نص خالٍ من التشكيل؛ «بني آدم» لا تُحسب.
- المقتبسات المنتقاة (facts/edges) يتحقق البناء أنها جزء حرفي من نص الآية وإلا يفشل."""
import hashlib, json, sys, unicodedata
from pathlib import Path

def bare(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return unicodedata.normalize("NFC", s).replace("ٱ", "ا").replace("ـ", "")

# الأنبياء في الدفعة 1 (مرتبون بلا ادّعاء زمني)، وكلمات أسمائهم كما تظهر في النص بعد إزالة التشكيل
PROPHETS = [
    ("adam", "آدم", {"ءادم", "لادم", "ويادم", "يادم"}),
    ("nuh", "نوح", {"نوح", "نوحا", "ونوحا", "ينوح"}),
    ("ibrahim", "إبراهيم", {"ابرهيم", "ابرهم", "وابرهيم", "لابرهيم", "يابرهيم", "بابرهيم"}),
    ("ismail", "إسماعيل", {"اسمعيل", "واسمعيل"}),
    ("ishaq", "إسحاق", {"اسحق", "واسحق", "باسحق"}),
    ("yaqub", "يعقوب", {"يعقوب", "ويعقوب"}),
]
# اقتباسات منتقاة: (نبي، سورة، آية، مقطع حرفي من الآية). لا شرح ولا تسمية للصلة: الآية تتكلم وحدها.
FACTS = [
    ("adam", 3, 33, "ٱصۡطَفَىٰٓ ءَادَمَ وَنُوحٗا وَءَالَ إِبۡرَٰهِيمَ"),
    ("adam", 2, 35, "ٱسۡكُنۡ أَنتَ وَزَوۡجُكَ ٱلۡجَنَّةَ"),
    ("adam", 3, 59, "كَمَثَلِ ءَادَمَۖ خَلَقَهُۥ مِن تُرَابٖ"),
    ("nuh", 7, 59, "أَرۡسَلۡنَا نُوحًا إِلَىٰ قَوۡمِهِۦ"),
    ("nuh", 11, 42, "وَنَادَىٰ نُوحٌ ٱبۡنَهُۥ"),
    ("nuh", 3, 33, "ٱصۡطَفَىٰٓ ءَادَمَ وَنُوحٗا وَءَالَ إِبۡرَٰهِيمَ"),
    ("ibrahim", 2, 132, "وَوَصَّىٰ بِهَآ إِبۡرَٰهِـۧمُ بَنِيهِ وَيَعۡقُوبُ"),
    ("ibrahim", 2, 127, "وَإِذۡ يَرۡفَعُ إِبۡرَٰهِـۧمُ ٱلۡقَوَاعِدَ مِنَ ٱلۡبَيۡتِ وَإِسۡمَٰعِيلُ"),
    ("ibrahim", 14, 39, "وَهَبَ لِي عَلَى ٱلۡكِبَرِ إِسۡمَٰعِيلَ وَإِسۡحَٰقَ"),
    ("ismail", 19, 54, "إِسۡمَٰعِيلَۚ إِنَّهُۥ كَانَ صَادِقَ ٱلۡوَعۡدِ وَكَانَ رَسُولٗا نَّبِيّٗا"),
    ("ismail", 2, 127, "وَإِذۡ يَرۡفَعُ إِبۡرَٰهِـۧمُ ٱلۡقَوَاعِدَ مِنَ ٱلۡبَيۡتِ وَإِسۡمَٰعِيلُ"),
    ("ismail", 14, 39, "وَهَبَ لِي عَلَى ٱلۡكِبَرِ إِسۡمَٰعِيلَ وَإِسۡحَٰقَ"),
    ("ishaq", 37, 112, "وَبَشَّرۡنَٰهُ بِإِسۡحَٰقَ نَبِيّٗا مِّنَ ٱلصَّـٰلِحِينَ"),
    ("ishaq", 11, 71, "فَبَشَّرۡنَٰهَا بِإِسۡحَٰقَ وَمِن وَرَآءِ إِسۡحَٰقَ يَعۡقُوبَ"),
    ("ishaq", 2, 133, "وَإِلَٰهَ ءَابَآئِكَ إِبۡرَٰهِـۧمَ وَإِسۡمَٰعِيلَ وَإِسۡحَٰقَ"),
    ("yaqub", 2, 133, "إِذۡ حَضَرَ يَعۡقُوبَ ٱلۡمَوۡتُ إِذۡ قَالَ لِبَنِيهِ"),
    ("yaqub", 11, 71, "فَبَشَّرۡنَٰهَا بِإِسۡحَٰقَ وَمِن وَرَآءِ إِسۡحَٰقَ يَعۡقُوبَ"),
    ("yaqub", 38, 45, "وَٱذۡكُرۡ عِبَٰدَنَآ إِبۡرَٰهِيمَ وَإِسۡحَٰقَ وَيَعۡقُوبَ"),
]
# الشجرة: خطوط بين نبيّين لا تُرسم إلا بآية تذكر الصلة حرفياً (الآية نفسها تُعرض عند اختيار الخط)
EDGES = [
    ("ibrahim", "ismail", 14, 39, "وَهَبَ لِي عَلَى ٱلۡكِبَرِ إِسۡمَٰعِيلَ وَإِسۡحَٰقَ", 14, 35),
    ("ibrahim", "ishaq", 14, 39, "وَهَبَ لِي عَلَى ٱلۡكِبَرِ إِسۡمَٰعِيلَ وَإِسۡحَٰقَ", 14, 35),
    ("ishaq", "yaqub", 11, 71, "وَمِن وَرَآءِ إِسۡحَٰقَ يَعۡقُوبَ", None, None),
]

def span(verse, quote):
    """المقطع كما هو في نص الآية (برسمه وتشكيله) المطابق لـ quote بعد إزالة التشكيل؛ يفشل البناء إن لم يوجد."""
    w = verse.split(); q = bare(quote).split()
    for i in range(len(w) - len(q) + 1):
        if [bare(x) for x in w[i:i + len(q)]] == q: return " ".join(w[i:i + len(q)])
    raise AssertionError("اقتباس غير موجود: " + quote)

def main():
    src = Path(sys.argv[1]); out = Path(sys.argv[2] if len(sys.argv) > 2 else "home-nas/games/شجرة الأنبياء/data.js")
    raw = (src / "quran.json").read_bytes(); Q = json.loads(raw)
    V = lambda s, a: Q[s - 1]["verses"][a - 1]["text"]
    assert len(Q) == 114 and sum(len(s["verses"]) for s in Q) == 6236
    all_forms = {f: p[0] for p in PROPHETS for f in p[2]}
    ment = {p[0]: [] for p in PROPHETS}; tok = {}
    for s in Q:
        for v in s["verses"]:
            words = v["text"].split(); bw = [bare(w) for w in words]; hit = set()
            for i, w in enumerate(bw):
                pid = all_forms.get(w)
                if not pid: continue
                if pid == "adam" and i and bw[i - 1] in ("بني", "يبني", "ببني", "وبني"): continue   # «بني آدم» = البشر
                hit.add(pid); tok[(s["id"], v["id"], pid)] = words[i]
            for pid in hit: ment[pid].append((s["id"], v["id"], len(hit) == 1))
    verses = {}; add = lambda s, a: verses.setdefault(f"{s}:{a}", V(s, a))
    prophets = []
    for pid, name, _ in PROPHETS:
        ms = sorted(set(ment[pid]))
        for s, a, _u in ms: add(s, a)
        facts = []
        for f in FACTS:
            if f[0] != pid: continue
            add(f[1], f[2]); facts.append({"s": f[1], "a": f[2], "q": span(V(f[1], f[2]), f[3])})
        prophets.append({"id": pid, "name": name,
            "m": [[s, a, tok[(s, a, pid)] if u else ""] for s, a, u in ms],   # الكلمة الثالثة لا تُملأ إلا للآية التي فيها نبي واحد (للأسئلة)
            "all": [[s, a] for s, a, _u in ms], "facts": facts})
    edges = []
    for a, b, s, v, q, cs, ca in EDGES:
        q = span(V(s, v), q); add(s, v)
        if cs: assert any(bare(w) in all_forms and all_forms[bare(w)] == a for w in V(cs, ca).split()), "سياق"; add(cs, ca)
        edges.append({"from": a, "to": b, "s": s, "a": v, "q": q, "ctx": [cs, ca] if cs else None})
    # سور لا يظهر فيها جذر الاسم إطلاقاً (تُستعمل خيارات خاطئة في الأسئلة؛ الجذر أوسع من المطابقة فالقائمة متحفظة)
    STEM = {"adam": "ادم", "nuh": "نوح", "ibrahim": "ابره", "ismail": "سمعيل", "ishaq": "سحق", "yaqub": "يعقوب"}
    for p in prophets:
        p["without"] = [s["id"] for s in Q if STEM[p["id"]] not in bare(" ".join(v["text"] for v in s["verses"]))]
        assert len(p["without"]) > 40
        assert len(p["all"]) >= 5
    surahs = {str(s["id"]): s["name"] for s in Q}
    data = {"source": {"package": "quran-json 3.1.2", "text": "موسوعة القرآن الكريم quranenc.com (مجمع الملك فهد)", "sha256": hashlib.sha256(raw).hexdigest()},
            "surahs": surahs, "verses": verses, "prophets": prophets, "edges": edges}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("// بيانات «شجرة الأنبياء» — مولَّدة بـ tools/build-prophets-data.py من نص القرآن؛ لا تُعدَّل باليد.\n"
                   "window.TREE = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(out, out.stat().st_size, {p["id"]: len(p["all"]) for p in prophets})
main()
