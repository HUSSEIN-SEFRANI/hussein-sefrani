#!/usr/bin/env python3
"""البند 89: يبني صفحات اللغات من الصفحة العربية docs/index.html (المصدر).

    python3 site/build.py            # يبني docs/<lang>/index.html وdocs/<lang>/store/index.html ويحدّث sitemap.xml
    python3 site/build.py --missing  # يطبع النصوص العربية التي ليس لها ترجمة

الترجمات في site/i18n.json: قائمة عناصر {"ar": ..., "en": ..., "fr": ..., ...}.
المفتاح = النص العربي كما في الصفحة (innerHTML للعنصر، والمسافات موحّدة).
عند تعديل نص عربي في docs/index.html: عدّل "ar" في i18n.json وترجماته، ثم شغّل هذا السكربت.
"""
import json, re, sys, pathlib
from bs4 import BeautifulSoup, NavigableString, Comment

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
LANGS = ["en", "fr", "nl", "tr", "es", "pt"]
LOCALE = {"en": "en_US", "fr": "fr_BE", "nl": "nl_BE", "tr": "tr_TR", "es": "es_ES", "pt": "pt_PT"}
NAMES = {"ar": "العربية", "en": "English", "fr": "Français", "nl": "Nederlands", "tr": "Türkçe", "es": "Español", "pt": "Português"}
AR = re.compile(r"[؀-ۿ]")
UNIT = {"title", "h1", "h2", "h3", "p", "li", "summary", "figcaption", "a", "div", "span", "b", "label", "button"}
BLOCK = {"title", "h1", "h2", "h3", "p", "li", "summary", "figcaption"}
ATTRS = ["alt", "content", "aria-label", "data-name"]
PAGES = ["", "store/", "feedback/"]   # docs/<page>index.html ← docs/<lang>/<page>index.html

def norm(x):
    return re.sub(r"\s+", " ", x).strip()

def skip(el):
    return el.find_parent(["script", "style"]) is not None or el.name in ("script", "style")

def units(soup):
    out = []
    def walk(el):
        for ch in el.children:
            if getattr(ch, "name", None) is None or skip(ch):
                continue
            if ch.name == "details" and "lang" in (ch.get("class") or []):
                continue  # أسماء اللغات لا تُترجم
            direct = any(isinstance(t, NavigableString) and not isinstance(t, Comment) and AR.search(t) for t in ch.children)
            if ch.name in UNIT and AR.search(ch.get_text()) and (ch.name in BLOCK or direct):
                out.append(ch)
            else:
                walk(ch)
    walk(soup)
    return out

def attr_units(soup):
    out = []
    for el in soup.find_all(True):
        if el.name in ("script", "style"):
            continue
        for a in ATTRS:
            v = el.get(a)
            if isinstance(v, str) and AR.search(v):
                out.append((el, a))
    return out

def load():
    data = json.loads((ROOT / "site" / "i18n.json").read_text(encoding="utf-8"))
    return {norm(d["ar"]): d for d in data}

def src(page=""):
    return BeautifulSoup((DOCS / page / "index.html").read_text(encoding="utf-8"), "html.parser")

def keys(soup):
    ks = [norm(u.decode_contents()) for u in units(soup)]
    ks += [norm(el[a]) for el, a in attr_units(soup)]
    seen, out = set(), []
    for k in ks:
        if k not in seen:
            seen.add(k); out.append(k)
    return out

def text(html):
    return norm(BeautifulSoup(html, "html.parser").get_text())

def build(lang, tr, page=""):
    soup = src(page)
    html = soup.html
    html["lang"], html["dir"] = lang, "ltr"
    for u in units(soup):
        k = norm(u.decode_contents())
        u.clear()
        u.append(BeautifulSoup(tr[k][lang], "html.parser"))
    for el, a in attr_units(soup):
        el[a] = tr[norm(el[a])][lang]
    # المسارات: الصفحة في مجلد فرعي
    for el in soup.find_all(["img", "link", "a"]):
        for a in ("src", "href"):
            v = el.get(a)
            # الملفات المشتركة (صور، خطوط، PDF) تبقى في docs/: مستوى إضافي؛ روابط الصفحات تبقى نسبية
            if v and not re.match(r"(https?:|mailto:|tel:|#|/|data:)", v) and re.search(r"(^|/)(img|fonts)/|\.pdf$", v):
                el[a] = "../" + v
    # صور النظام بلغة الصفحة (docs/img/<lang>/)، وللغات التي ليست في واجهة النظام: الإنجليزية
    il = lang if (DOCS / "img" / lang).is_dir() else "en"
    for el in soup.find_all("img"):
        m = re.match(r"((?:\.\./)+)img/([\w-]+\.jpg)$", el.get("src", ""))
        if m and (DOCS / "img" / il / m.group(2)).exists():
            el["src"] = f"{m.group(1)}img/{il}/{m.group(2)}"
    og = soup.find("meta", property="og:image")
    if og and (DOCS / "img" / il / "tv-home.jpg").exists():
        og["content"] = f"https://homeanab.com/img/{il}/tv-home.jpg"
    st = soup.find("style")
    st.string = re.sub(r'url\("((?:\.\./)*)fonts/', r'url("../\1fonts/', st.string)
    # الرابط الأساسي ومشاركة الرابط
    url = f"https://homeanab.com/{lang}/{page}"
    soup.find("link", rel="canonical")["href"] = url
    for prop, val in (("og:url", url), ("og:locale", LOCALE[lang])):
        m = soup.find("meta", property=prop)
        if m: m["content"] = val
    # منتقي اللغة
    pick = soup.select_one("details.lang")
    pick.summary.span.string = NAMES[lang]
    for a in pick.select("a[data-lang]"):
        if a.get("aria-current"): del a["aria-current"]
        if a["data-lang"] == lang: a["aria-current"] = "true"
    # البيانات المنظّمة من النص المترجم
    for sc in soup.find_all("script", type="application/ld+json"):
        d = json.loads(sc.string)
        if d.get("@type") == "FAQPage":
            faq = soup.find(id="faq")
            d["mainEntity"] = [{"@type": "Question", "name": norm(x.summary.get_text()),
                                "acceptedAnswer": {"@type": "Answer", "text": norm(x.p.get_text())}}
                               for x in faq.find_all("details")]
        else:
            d["description"] = soup.find("meta", attrs={"name": "description"})["content"]
            d["alternateName"] = "منزل العنب"
        sc.string = "\n" + json.dumps(d, ensure_ascii=False) + "\n"
    out = DOCS / lang / page / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("<!doctype html>\n" + str(soup).split("\n", 1)[1] if str(soup).lower().startswith("<!doctype") else str(soup), encoding="utf-8")

def sitemap(day):
    urls = [f"https://homeanab.com/{pg}" for pg in PAGES] + [f"https://homeanab.com/{l}/{pg}" for pg in PAGES for l in LANGS] + ["https://homeanab.com/guide-ar.pdf"]
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n" for u in urls)
    (DOCS / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n", encoding="utf-8")

def main():
    ks = []
    for pg in PAGES:
        ks += [k for k in keys(src(pg)) if k not in ks]
    tr = load() if (ROOT / "site" / "i18n.json").exists() else {}
    missing = [k for k in ks if k not in tr or any(not tr[k].get(l) for l in LANGS)]
    if "--missing" in sys.argv:
        print(json.dumps([{"ar": k} for k in missing], ensure_ascii=False, indent=1))
        print(len(missing), "missing of", len(ks), file=sys.stderr)
        return
    if missing:
        sys.exit("ترجمات ناقصة (%d):\n" % len(missing) + "\n".join(missing))
    unused = [k for k in tr if k not in ks]
    if unused:
        print("ترجمات غير مستعملة (احذفها من i18n.json):", *unused, sep="\n  ", file=sys.stderr)
    for l in LANGS:
        for pg in PAGES:
            build(l, tr, pg)
    import datetime
    sitemap(datetime.date.today().isoformat())
    print("بُنيت:", ", ".join(LANGS))

if __name__ == "__main__":
    main()
