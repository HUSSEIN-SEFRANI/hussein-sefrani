// المستوى 3: القراءة الأولى (الصفان 2–3): مقاطع وكلمات قصيرة مشكولة بصور، ثم جمل قصيرة.
(function () {
  const AR9 = window.AR9, K = window.K, T = (k, v) => K.t(k, v);
  const R = (a) => a[(Math.random() * a.length) | 0];
  const q = (t) => `<div class="q">${t}</div>`, lat = (t) => `<span class="lt big2">${t}</span>`;
  const bigq = (c) => `<div class="bigq ar">${c}</div>`;
  const mean = (w) => (K.lang === "ar" ? "" : `<small>${K.esc(w[K.lang] || w.en)}</small>`);
  const picOpt = (w) => `<span class="emo">${w.e}</span>${mean(w)}`;
  // مقاطع مغلقة وحروف معنى شائعة
  const CL = [["مَنْ", "man", "who", "qui"], ["عَنْ", "'an", "about", "à propos de"], ["فِي", "fii", "in", "dans"], ["لَمْ", "lam", "did not", "ne… pas (passé)"], ["قَدْ", "qad", "already / may", "déjà / peut-être"],
    ["هَلْ", "hal", "(question word)", "(mot interrogatif)"], ["بَلْ", "bal", "but rather", "mais plutôt"], ["كَمْ", "kam", "how many", "combien"], ["مِنْ", "min", "from", "de"], ["لَنْ", "lan", "will not", "ne… pas (futur)"]];
  const clQ = () => { const w = R(CL), all = K.shuffle([w, ...K.shuffle(CL.filter((x) => x !== w)).slice(0, 3)]);
    return AR9.Q("cl:" + w[1], bigq(w[0]) + q(T("كيف تُقرأ هذه الكلمة؟")), all.map((x) => lat(x[1])), all.indexOf(w)); };
  const clMean = () => { const w = R(CL), all = K.shuffle([w, ...K.shuffle(CL.filter((x) => x !== w)).slice(0, 3)]);
    if (K.lang === "ar") return null;
    return AR9.Q("cm:" + w[1], bigq(w[0]) + q(T("ما معنى هذه الكلمة؟")), all.map((x) => `<span class="ml2">${K.esc(K.lang === "fr" ? x[3] : x[2])}</span>`), all.indexOf(w), { optsCls: "txt" }); };
  const clCards = () => CL.map((w) => AR9.card(`<div class="bigc ar">${AR9.V(w[0])}</div><div>${AR9.LT(w[1])} ${AR9.ML(K.lang === "fr" ? w[3] : w[2])}</div>`));

  const bank = () => AR9.bank;
  const four = (w) => { const all = K.shuffle([w, ...K.shuffle(bank().filter((x) => x !== w)).slice(0, 3)]); return { all, ans: all.indexOf(w) }; };
  const toPic = () => { const w = R(bank()), p = four(w); return AR9.Q("tp:" + w.a, bigq(w.a) + q(T("اختر الصورة المناسبة")), p.all.map(picOpt), p.ans, { aid: "" }); };
  const toWord = () => { const w = R(bank()), p = four(w); return AR9.Q("tw:" + w.a, `<span class="emo" style="font-size:16vh">${w.e}</span>` + q(T("اختر الكلمة المناسبة")), p.all.map((x) => AR9.A(x.a)), p.ans, { optsCls: "txt" }); };
  const toRead = () => { const w = R(bank()), alt = K.shuffle(bank().filter((x) => x !== w)).slice(0, 3), all = K.shuffle([w, ...alt]);
    return AR9.Q("tr:" + w.a, bigq(w.a) + q(T("كيف تُقرأ هذه الكلمة؟")), all.map((x) => lat(x.t)), all.indexOf(w)); };
  const wordCards = () => bank().map((w) => AR9.card(`<div class="bigc emo">${w.e}</div><div class="word">${AR9.A(w.a)}</div><div>${AR9.LT(w.t)} ${AR9.ML(AR9.pickL(w))}</div>`));

  const sen = () => AR9.sentences;
  const sFour = (s) => { const all = K.shuffle([s, ...K.shuffle(sen().filter((x) => x !== s)).slice(0, 3)]); return { all, ans: all.indexOf(s) }; };
  const sToMean = () => { const s = R(sen()), p = sFour(s);
    return AR9.Q("sm:" + s.a, `<div class="word">${AR9.A(s.a)}<div class="tl">${AR9.LT(s.t)}</div></div>` + q(T("ما معنى هذه الجملة؟")), p.all.map((x) => `<span class="emo">${x.e}</span>${K.lang === "ar" ? "" : `<small>${K.esc(x[K.lang] || x.en)}</small>`}`), p.ans, { optsCls: "txt" }); };
  const sToRead = () => { const s = R(sen()), p = sFour(s);
    return AR9.Q("sr:" + s.a, `<span class="emo">${s.e}</span><div class="word">${AR9.A(s.a)}</div>` + q(T("كيف تُقرأ هذه الجملة؟")), p.all.map((x) => lat(x.t)), p.ans, { optsCls: "txt" }); };
  const sCards = () => sen().map((s) => AR9.card(`<div class="bigc emo" style="font-size:14vh">${s.e}</div><div class="word">${AR9.A(s.a)}</div><div>${AR9.LT(s.t)}</div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(s[K.lang] || s.en)}</div>`}`));
  AR9.sentences.forEach((s) => AR9.words.push({ a: s.a, t: s.t, en: s.en, fr: s.fr, e: s.e, lv: 3 }));

  const mk = (fns) => (n) => AR9.mix(fns, n);
  AR9.sec[3] = [
    { id: "syll", ic: "🧱", ti: "مقاطع وكلمات صغيرة", learn: clCards, quiz: mk([clQ, clMean, clQ]) },
    { id: "words", ic: "🖼️", ti: "كلمات مشكولة بصور", learn: wordCards, quiz: mk([toPic, toWord, toRead]) },
    { id: "sent", ic: "📝", ti: "جمل قصيرة", learn: sCards, quiz: mk([sToMean, sToRead]) },
    { id: "test", ic: "🏁", ti: "اختبار المستوى 3", test: () => AR9.mix([clQ, toPic, toWord, toRead, sToMean, sToRead], 10) },
  ];
})();
