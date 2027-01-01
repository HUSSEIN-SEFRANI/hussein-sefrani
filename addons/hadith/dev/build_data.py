"""يبني web/data من ملفات CSV المصدر (Open-Hadith-Data). لا يدخل ملف الإضافة (مجلد dev).

  python3 -I addons/hadith/dev/build_data.py <مجلد المستودع المستنسخ> <التزام المصدر>
العيّنة: أول N حديثاً بحسب التسلسل في المصدر من كل كتاب (قاعدة ثابتة، لا اختيار يدوي). النص يُنسخ كما هو؛
الوحيد المُزال: علامات الاتجاه U+200F (التي يوصي المصدر بإزالتها) وتكرار المسافات.
"""
import csv, hashlib, json, re, sys
from pathlib import Path

N = 30
BOOKS = [  # (المعرّف، الاسم كما في README المصدر، المجلد، الملف)
    ("bukhari", "صحيح البخاري", "Sahih_Al-Bukhari", "sahih_al-bukhari_ahadith_mushakkala_mufassala.utf8.csv"),
    ("muslim", "صحيح مسلم", "Sahih_Muslim", "sahih_muslim_ahadith_mushakkala_mufassala.utf8.csv"),
    ("tirmidhi", "جامع الترمذي", "Sunan_Al-Tirmidhi", "sunan_al-tirmidhi_ahadith_mushakkala_mufassala.utf8.csv"),
]
csv.field_size_limit(10**9)
sha = lambda b: hashlib.sha256(b).hexdigest()


def clean(t: str) -> str:
    return re.sub(r"\s+", " ", t.replace("\u200f", "")).strip()


def main(repo: Path, commit: str) -> None:
    out = Path(__file__).resolve().parent.parent / "web" / "data"
    out.mkdir(parents=True, exist_ok=True)
    src = {"ohd": {
        "name": "Open-Hadith-Data (mhashim6)", "url": "https://github.com/mhashim6/Open-Hadith-Data", "commit": commit,
        "license": "ODbL 1.0 (القاعدة) + DbCL 1.0 (المحتوى)", "license_url": "http://opendatacommons.org/licenses/odbl/1.0/",
        "note": "الترقيم تسلسلي في هذه القاعدة وقد لا يطابق ترقيم الطبعات المطبوعة. لا أبواب ولا أسانيد مفصّلة في المصدر."}}
    books, manifest = [], {}
    for bid, name, folder, fn in BOOKS:
        raw = (repo / folder / fn).read_bytes()
        rows = list(csv.reader(raw.decode("utf-8").splitlines(True)))
        total = len(rows)
        recs = [{"id": f"{bid}-{r[0]}", "n": int(r[0]), "text": clean(r[1]), "source": "ohd"} for r in rows[:N]]
        data = json.dumps({"book": bid, "hadith": recs}, ensure_ascii=False, indent=0).encode("utf-8")
        (out / f"{bid}.json").write_bytes(data)
        books.append({"id": bid, "name": name, "file": f"{bid}.json", "total_in_source": total, "in_sample": len(recs), "source": "ohd"})
        manifest[f"{bid}.json"] = sha(data)
        manifest[f"source:{fn}"] = sha(raw)
    b = json.dumps({"sources": src, "books": books}, ensure_ascii=False, indent=1).encode("utf-8")
    (out / "books.json").write_bytes(b)
    manifest["books.json"] = sha(b)
    (out / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), "utf-8")
    (out / "LICENSE-DATA.txt").write_text(
        "بيانات هذا المجلد مشتقة من Open-Hadith-Data (https://github.com/mhashim6/Open-Hadith-Data)\n"
        f"التزام المصدر: {commit}\nمرخّصة بـ Open Database License 1.0 (http://opendatacommons.org/licenses/odbl/1.0/) "
        "وDatabase Contents License 1.0. النسب إلى المصدر إلزامي، وأي تعديل عليها يُنشر بالرخصة نفسها.\n"
        "النص منسوخ كما في المصدر، عدا إزالة علامات الاتجاه U+200F وتكرار المسافات.\n", "utf-8")
    print("ok", [(x["id"], x["in_sample"]) for x in books])


main(Path(sys.argv[1]), sys.argv[2])
