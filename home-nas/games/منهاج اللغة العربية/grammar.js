// أدوات مشتركة لأقسام القواعد والإعراب (المستويان 6–7): مصطلحات بثلاث لغات، ومولّد أسئلة اختيار، وبطاقات شرح.
(function () {
  const AR9 = window.AR9, K = window.K, T = (k, v) => K.t(k, v);
  const R = (a) => a[(Math.random() * a.length) | 0];
  const tx = (o) => (K.lang === "ar" ? "" : `<small>${K.esc(o[K.lang] || o.en)}</small>`);
  const term = (o) => `<span class="ar">${K.esc(AR9.V(o.a))}</span>${AR9.S.set.meaning ? tx(o) : ""}`;
  const q = (t) => `<div class="q">${t}</div>`;
  const G = (AR9.G = {});
  G.term = term; G.tx = tx; G.q = q;
  // سؤال اختيار من قائمة مصطلحات: right ∈ pool
  G.termQ = (sig, promptHtml, pool, right, n = 4) => { const p = AR9.pick(right, pool, n, (x) => x.a); return AR9.Q(sig, promptHtml, p.arr.map(term), p.ans, { optsCls: "txt" }); };
  // سؤال اختيار كلمات عربية (صيغ): options نصوص عربية
  G.wordQ = (sig, promptHtml, right, wrongs, extra = {}) => { const all = K.shuffle([right, ...wrongs]); return AR9.Q(sig, promptHtml, all.map((w) => AR9.A(w)), all.indexOf(right), Object.assign({ optsCls: "txt" }, extra)); };
  // بطاقة شرح: عنوان وفقرة (مفاتيح ترجمة) وأمثلة اختيارية [{a, t, en, fr}]
  G.explain = (title, body, ex = []) => AR9.card(`<h2>${T(title)}</h2>${body ? `<p>${T(body)}</p>` : ""}${ex.length ? `<div class="exlist">${ex.map((e) => `<div class="exl"><span class="ar">${K.esc(AR9.V(e.a))}</span>${e.t ? AR9.LT(e.t) : ""}${AR9.ML(AR9.pickL(e))}</div>`).join("")}</div>` : ""}`);
  G.sent = (a, hlIndex) => { const ws = a.split(" "); return `<div class="word" dir="rtl">${ws.map((w, i) => `<span class="ar ${i === hlIndex ? "hl" : ""}">${K.esc(AR9.V(w))}</span>`).join(" ")}</div>`; };
  G.R = R;
})();
