// المستوى 9: الإتقان: مراجعات تسحب من المستويات 1–8، قراءة نص أخير، اختبار الإتقان النهائي (20 سؤالاً)، وشهادة التقدّم (في شاشة المستوى).
(function () {
  const AR9 = window.AR9, G = AR9.G, R = G.R;
  const pull = (levels) => () => { const all = levels.flatMap((n) => (AR9.sec[n] || []).filter((s) => s.quiz && !(s.islamic && !AR9.islamic) && !(s.hold && !AR9.poetryOn))); if (!all.length) return null;
    const qs = R(all).quiz(4).filter(Boolean); return qs.length ? R(qs) : null; };
  const mk = (levels) => (n) => AR9.mix([pull(levels)], n).concat([]);
  const many = (levels) => (n) => { const out = [], seen = new Set(); for (let i = 0; i < n * 14 && out.length < n; i++) { const q = pull(levels)(); if (q && !seen.has(q.sig)) { seen.add(q.sig); out.push(q); } } return out; };
  const sec = (id, ic, ti, levels) => ({ id, ic, ti, quiz: many(levels) });
  AR9.sec[9] = [
    sec("r1", "🔤", "مراجعة: الحروف والنطق", [1, 2]), sec("r2", "📖", "مراجعة: القراءة والمفردات", [3, 4]), sec("r3", "💬", "مراجعة: الجمل والأساليب", [5]),
    sec("r4", "🧩", "مراجعة: القواعد والإعراب", [6, 7]), sec("r5", "📜", "مراجعة: الأدب والبلاغة", [8]),
    { id: "final", ic: "🏆", ti: "اختبار الإتقان النهائي", test: () => { const out = [], seen = new Set(); for (const lv of [1, 2, 3, 4, 5, 6, 7, 8]) for (let k = 0; k < 3; k++) { for (let i = 0; i < 12; i++) { const q = pull([lv])(); if (q && !seen.has(q.sig)) { seen.add(q.sig); out.push(q); break; } } }
      return AR9.shuffleQs ? AR9.shuffleQs(out).slice(0, 20) : out.sort(() => Math.random() - .5).slice(0, 20); } },
  ];
})();
