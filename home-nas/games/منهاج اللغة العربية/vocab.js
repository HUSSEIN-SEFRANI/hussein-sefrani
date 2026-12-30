// محرك المفردات العام للمستويات 4–5: من قائمة عناصر {a: الكلمة، t: النطق، en، fr، e: رمز | c: لون | n: رقم، alt: ملاحظة} يبني بطاقات وتمارين متنوعة.
// o.order: مجموعة مرتبة (أيام، أشهر) فيُسأل «ما الذي يأتي بعده؟»؛ o.noPic: لا صور (كلمات بلا رمز واضح).
(function () {
  const AR9 = window.AR9, K = window.K, T = (k, v) => K.t(k, v);
  const R = (a) => a[(Math.random() * a.length) | 0];
  const q = (t) => `<div class="q">${t}</div>`, lat = (t) => `<span class="lt big2">${K.esc(t)}</span>`;
  const mean = (it) => (K.lang === "ar" ? "" : it[K.lang] || it.en);
  AR9.vis = (it) => (it.c ? `<span class="sw" style="background:${it.c}"></span>` : it.n != null ? `<span class="dg">${AR9.Nm(it.n)}</span>` : it.e ? `<span class="emo">${it.e}</span>` : "");
  AR9.vocab = (items, o = {}) => {
    o = Object.assign({ order: false, noPic: false, lv: 4 }, o);
    const hasVis = !o.noPic && items.every((x) => x.c || x.n != null || x.e);
    items.forEach((x, i) => { x.i = i; x.lv = o.lv; AR9.words.push({ a: x.a, t: x.t, en: x.en, fr: x.fr, e: x.e || "", lv: o.lv }); });
    const sig = (p, it) => p + ":" + it.t;
    const four = (it, pool = items) => { const all = K.shuffle([it, ...K.shuffle(pool.filter((x) => x !== it)).slice(0, 3)]); return { all, ans: all.indexOf(it) }; };
    const uniqBy = (it, f) => { const seen = new Set([f(it)]); return items.filter((x) => x !== it && !seen.has(f(x)) && seen.add(f(x))); };
    const w2v = () => { if (!hasVis) return null; const it = R(items), p = four(it, uniqBy(it, (x) => AR9.vis(x)).concat([it]));
      return AR9.Q(sig("wv", it), `<div class="word">${AR9.A(it.a)}</div>` + q(T("اختر ما يناسب هذه الكلمة")), p.all.map((x) => AR9.vis(x)), p.ans); };
    const v2w = () => { if (!hasVis) return null; const it = R(items), p = four(it);
      return AR9.Q(sig("vw", it), `<div class="vbig">${AR9.vis(it)}</div>` + q(T("اختر الكلمة المناسبة")), p.all.map((x) => AR9.A(x.a)), p.ans, { optsCls: "txt" }); };
    const read = () => { const it = R(items), p = four(it, uniqBy(it, (x) => x.t).concat([it]));
      return AR9.Q(sig("rd", it), `<div class="word">${AR9.A(it.a)}</div>` + q(T("كيف تُقرأ هذه الكلمة؟")), p.all.map((x) => lat(x.t)), p.ans); };
    const m = () => { if (K.lang === "ar") return null; const it = R(items), p = four(it, uniqBy(it, mean).concat([it]));
      return AR9.Q(sig("mn", it), `<div class="word">${AR9.A(it.a)}</div>` + q(T("ما معنى هذه الكلمة؟")), p.all.map((x) => `<span class="ml2">${K.esc(mean(x))}</span>`), p.ans, { optsCls: "txt" }); };
    const m2w = () => { if (K.lang === "ar" || hasVis) return null; const it = R(items), p = four(it);
      return AR9.Q(sig("mw", it), `<div class="word"><span class="ml2">${K.esc(mean(it))}</span></div>` + q(T("اختر الكلمة المناسبة")), p.all.map((x) => AR9.A(x.a)), p.ans, { optsCls: "txt" }); };
    const nxt = () => { if (!o.order) return null; const i = (Math.random() * items.length) | 0, it = items[i], right = items[(i + 1) % items.length], p = four(right);
      return AR9.Q(sig("nx", it), `<div class="word">${AR9.A(it.a)}</div>` + q(T("ما الذي يأتي بعد هذه الكلمة؟")), p.all.map((x) => AR9.A(x.a)), p.ans, { optsCls: "txt" }); };
    const makers = [w2v, v2w, read, m, m2w, nxt, ...(o.extra || []).map((f) => () => f(items, four))];
    const cards = () => items.map((it) => AR9.card(`${hasVis || it.e || it.c || it.n != null ? `<div class="vbig">${AR9.vis(it)}</div>` : ""}<div class="word">${AR9.A(it.a)}</div>
      <div>${AR9.LT(it.t)} ${AR9.ML(AR9.pickL(it))}</div>${it.alt ? `<div class="snd2">${T(it.altk || "في الشام")}: ${AR9.A(it.alt)} ${AR9.LT(it.altt || "")}</div>` : ""}${it.note ? `<div class="snd2">${T(it.note)}</div>` : ""}`));
    return { learn: cards, quiz: (n) => AR9.mix(makers, n), makers };
  };
})();
