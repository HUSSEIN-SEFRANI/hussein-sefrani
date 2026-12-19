// الكسور — مولّد الأسئلة (بالأعداد الصحيحة فقط، بلا DOM، يعمل في المتصفح وفي Node للاختبار).
// كل سؤال: { sec, kind, level, key, fmt: "choice"|"shade", text (فيه ⟦ن/م⟧ للكسور), vis, opts, answer, simplest, hint, params }
// الخيارات: {t:"f",n,d} كسر · {t:"i",v} عدد · {t:"s",s} نص · {t:"dec"|"pct",n,d} قيمة n/d تُعرض عشرية أو نسبة · {t:"seq",items,sep}
(function (root) {
  "use strict";
  const gcd = (a, b) => (b ? gcd(b, a % b) : Math.abs(a));
  const lcm = (a, b) => (a / gcd(a, b)) * b;
  const red = (n, d) => { const g = gcd(n, d) || 1; return n / g + "/" + d / g; };
  function mulberry(seed) {
    let a = seed >>> 0;
    return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  const ctx = (rng) => ({
    rng,
    ri: (a, b) => a + Math.floor(rng() * (b - a + 1)),
    pick: (arr) => arr[Math.floor(rng() * arr.length)],
    shuf(arr) { arr = arr.slice(); for (let i = arr.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [arr[i], arr[j]] = [arr[j], arr[i]]; } return arr; },
  });

  // ---------------------------------------------------------------- خيارات
  const F = (n, d) => ({ t: "f", n, d }), I = (v) => ({ t: "i", v }), S = (s) => ({ t: "s", s });
  const DEC = (n, d) => ({ t: "dec", n, d }), PCT = (n, d) => ({ t: "pct", n, d });
  const canon = (o) => (o.t === "f" || o.t === "dec" || o.t === "pct" ? red(o.n, o.d) : o.t === "i" ? o.v + "/1" : o.t === "s" ? "s:" + o.s : "q:" + o.items.map((x) => red(x.n, x.d)).join(o.sep));
  const valid = (o) => (o.t === "i" ? o.v >= 1 && o.v <= 999 : o.t === "s" || o.t === "seq" ? true : o.n >= 1 && o.d >= 1 && o.n <= 400 && o.d <= 400);
  // يرجع { opts, answer } أو null إن لم تكفِ المشتتات (فيُعاد توليد السؤال)
  function mix(c, correct, cands, count) {
    const seen = new Set([canon(correct)]), out = [];
    for (const o of c.shuf(cands)) {
      if (!o || !valid(o)) continue;
      const k = canon(o);
      if (seen.has(k)) continue;
      seen.add(k); out.push(o);
      if (out.length >= count - 1) break;
    }
    if (out.length < count - 1) return null;
    const all = c.shuf([correct, ...out]);
    return { opts: all, answer: all.indexOf(correct) };
  }
  const decStr = (n, d) => { const h = (n * 100) / d; const s = Math.floor(h / 100) + "." + String(h % 100).padStart(2, "0"); const r = s.replace(/0+$/, "").replace(/\.$/, ""); return GL.lang === "fr" ? r.replace(".", ",") : r; };
  const pctStr = (n, d) => (n * 100) / d + "%";

  // ---------------------------------------------------------------- كلمات الكسور
  // البند 136: اللغة (ar افتراضية؛ تضبطها اللعبة بـ FractionsGen.lang = "en" | "fr") ← نصوص الأسئلة والتلميحات بقوالب نحوية لكل لغة
  const GL = { lang: "ar" };
  const T = (ar, en, fr) => (GL.lang === "en" ? en : GL.lang === "fr" ? fr : ar);
  const SING = { 2: "نصف", 3: "ثلث", 4: "ربع", 5: "خمس", 6: "سدس", 7: "سبع", 8: "ثمن", 9: "تسع", 10: "عشر" };
  const DUAL = { 3: "ثلثان", 4: "ربعان", 5: "خمسان", 6: "سدسان", 7: "سبعان", 8: "ثمنان", 9: "تسعان", 10: "عشران" };
  const PL = { 3: "أثلاث", 4: "أرباع", 5: "أخماس", 6: "أسداس", 7: "أسباع", 8: "أثمان", 9: "أتساع", 10: "أعشار" };
  const NUMW = { 3: "ثلاثة", 4: "أربعة", 5: "خمسة", 6: "ستة", 7: "سبعة", 8: "ثمانية", 9: "تسعة" };
  const EN_S = { 2: "half", 3: "third", 4: "quarter", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth" };
  const FR_S = { 2: "demi", 3: "tiers", 4: "quart", 5: "cinquième", 6: "sixième", 7: "septième", 8: "huitième", 9: "neuvième", 10: "dixième" };
  const EN_N = { 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine" };
  const FR_N = { 1: "un", 2: "deux", 3: "trois", 4: "quatre", 5: "cinq", 6: "six", 7: "sept", 8: "huit", 9: "neuf" };
  function fracWord(n, d) {
    if (GL.lang === "en") return EN_N[n] + " " + (n === 1 ? EN_S[d] : d === 2 ? "halves" : EN_S[d] + "s");
    if (GL.lang === "fr") return FR_N[n] + " " + (n === 1 || /s$/.test(FR_S[d]) ? FR_S[d] : FR_S[d] + "s");
    return n === 1 ? SING[d] : n === 2 ? DUAL[d] : NUMW[n] + " " + PL[d];
  }
  const tk = (n, d) => `⟦${n}/${d}⟧`;
  const SH = ["pizza", "choc", "cup"], SHN_AR = { pizza: "البيتزا", choc: "الشوكولاتة", cup: "الكوب" }, SHMAX = { pizza: 8, choc: 10, cup: 8 };
  const shn = (k) => T(SHN_AR[k], { pizza: "the pizza", choc: "the chocolate bar", cup: "the cup" }[k], { pizza: "la pizza", choc: "la tablette de chocolat", cup: "la tasse" }[k]);
  const sym = (a, b) => (a > b ? ">" : a < b ? "<" : "=");
  const cmpN = (a, b) => a.n * b.d - b.n * a.d; // >0 إذا a أكبر

  // ---------------------------------------------------------------- 1) ما هو الكسر
  const whatShade = (c, L) => {
    const shape = c.pick(SH), d = L === 1 ? c.ri(2, 4) : L === 2 ? c.ri(3, 6) : c.ri(5, SHMAX[shape]), n = c.ri(1, d - 1);
    return { kind: "shade", fmt: "shade", shape, d, n, text: T(`لوّن ${tk(n, d)} من ${shn(shape)}`, `Color ${tk(n, d)} of ${shn(shape)}`, `Colorie ${tk(n, d)} de ${shn(shape)}`),
      sub: T(`المقام ${d}: الشكل ${d} قطع متساوية. البسط ${n}: نلوّن ${n}.`, `Denominator ${d}: the shape has ${d} equal pieces. Numerator ${n}: we color ${n}.`, `Dénominateur ${d} : la forme a ${d} parts égales. Numérateur ${n} : on colorie ${n}.`),
      hint: T(`لوّن ${n} قطعة فقط من ${d} قطع.`, `Color only ${n} of the ${d} pieces.`, `Colorie seulement ${n} sur ${d} parts.`), params: { shape, d, n }, answerCount: n };
  };
  const whatName = (c, L) => {
    const shape = c.pick(SH), d = L === 1 ? c.ri(2, 4) : L === 2 ? c.ri(3, 6) : c.ri(5, SHMAX[shape]), n = c.ri(1, d - 1);
    const o = mix(c, F(n, d), [F(d, n), F(d - n, d), F(n, d + 1), F(n + 1, d), n + 1 < d - 1 ? F(n, d - 1) : null, n > 1 ? F(n - 1, d) : null, F(n, d + 2), F(n + 2, d)], L === 1 ? 3 : 4);
    if (!o) return null;
    return { kind: "name", fmt: "choice", ...o, text: T("ما الكسر الذي يمثّل الجزء الملوّن؟", "Which fraction shows the colored part?", "Quelle fraction représente la partie coloriée ?"), vis: { type: "shape", shape, d, n }, simplest: false,
      hint: T(`القطع الملوّنة ${n} (البسط)، والقطع كلها ${d} (المقام): ${tk(n, d)}`, `Colored pieces: ${n} (numerator); all pieces: ${d} (denominator): ${tk(n, d)}`, `Parts coloriées : ${n} (numérateur) ; toutes les parts : ${d} (dénominateur) : ${tk(n, d)}`), params: { shape, d, n } };
  };
  const whatUnit = (c) => {
    const shape = c.pick(SH), d = c.ri(2, Math.min(8, SHMAX[shape]));
    const o = mix(c, S(fracWord(1, d)), [2, 3, 4, 5, 6, 7, 8].filter((x) => x !== d).map((x) => S(fracWord(1, x))), 3);
    return { kind: "unitword", fmt: "choice", ...o, text: T("قُسم الشكل إلى أجزاء متساوية، وهذا جزء واحد منها. ماذا نسمّيه؟", "The shape is split into equal parts, and this is one of them. What do we call it?", "La forme est partagée en parts égales, et voici l'une d'elles. Comment l'appelle-t-on ?"), vis: { type: "shape", shape, d, n: 1 },
      hint: T(`الشكل ${d} أجزاء، فالجزء الواحد هو ${SING[d]} ${tk(1, d)}`, `The shape has ${d} parts, so one part is ${fracWord(1, d)} ${tk(1, d)}`, `La forme a ${d} parts, donc une part est ${fracWord(1, d)} ${tk(1, d)}`), params: { shape, d } };
  };
  const whatRest = (c) => {
    const shape = c.pick(SH), d = c.ri(3, SHMAX[shape] > 8 ? 8 : SHMAX[shape]), n = c.ri(1, d - 1);
    const o = mix(c, F(d - n, d), [F(n, d), F(d - n, n), F(d, d - n), F(d - n, d + 1), F(d - n + 1, d)], 4);
    if (!o) return null;
    return { kind: "rest", fmt: "choice", ...o, text: T(`قُسم الشكل إلى ${d} قطع متساوية ولُوّنت منها ${n}. ما كسر القطع غير الملوّنة؟`, `The shape is split into ${d} equal pieces and ${n} are colored. What fraction is not colored?`, `La forme est partagée en ${d} parts égales et ${n} sont coloriées. Quelle fraction n'est pas coloriée ?`), vis: { type: "shape", shape, d, n }, simplest: false,
      hint: T(`غير الملوّن: ${d} − ${n} = ${d - n} قطعة من ${d}: ${tk(d - n, d)}`, `Not colored: ${d} − ${n} = ${d - n} out of ${d} pieces: ${tk(d - n, d)}`, `Non coloriées : ${d} − ${n} = ${d - n} sur ${d} parts : ${tk(d - n, d)}`), params: { shape, d, n } };
  };

  // ---------------------------------------------------------------- 2) قراءة الكسر وكتابته
  function wordOpts(c, n, d, pairs, count, asFrac) {
    const same = (p) => p.n * d === n * p.d;
    const seen = new Set([red(n, d)]), list = [];
    for (const p of c.shuf(pairs)) {
      if (!(p.n >= 1 && p.n < p.d && p.d >= 2 && p.d <= 10) || same(p)) continue;
      const k = red(p.n, p.d); if (seen.has(k)) continue; seen.add(k); list.push(p);
    }
    if (list.length < count - 1) return null;
    const correct = asFrac ? F(n, d) : S(fracWord(n, d)), rest = list.slice(0, count - 1).map((p) => (asFrac ? F(p.n, p.d) : S(fracWord(p.n, p.d))));
    const all = c.shuf([correct, ...rest]);
    return { opts: all, answer: all.indexOf(correct) };
  }
  const near = (n, d) => [{ n: n + 1, d }, { n: n - 1, d }, { n, d: d + 1 }, { n, d: d - 1 }, { n: n + 2, d }, { n: n - 2, d }, { n, d: d + 2 }, { n: 1, d }, { n: Math.max(1, d - n), d }];
  const readFr = (c, L) => {
    const dm = L === 1 ? 6 : 10, d = c.ri(2, dm), n = c.ri(1, d - 1), o = wordOpts(c, n, d, near(n, d), L === 1 ? 3 : 4, false);
    if (!o) return null;
    return { kind: "read", fmt: "choice", ...o, text: T(`كيف نقرأ الكسر ${tk(n, d)}؟`, `How do we read the fraction ${tk(n, d)}?`, `Comment lit-on la fraction ${tk(n, d)} ?`), hint: T(`البسط ${n} والمقام ${d}: نقول «${fracWord(n, d)}».`, `Numerator ${n}, denominator ${d}: we say “${fracWord(n, d)}”.`, `Numérateur ${n}, dénominateur ${d} : on dit « ${fracWord(n, d)} ».`), params: { n, d } };
  };
  const writeFr = (c, L) => {
    const dm = L === 1 ? 6 : 10, d = c.ri(2, dm), n = c.ri(1, d - 1), o = wordOpts(c, n, d, near(n, d), L === 1 ? 3 : 4, true);
    if (!o) return null;
    return { kind: "write", fmt: "choice", ...o, simplest: false, text: T(`اختر الكسر المكتوب بالكلمات: «${fracWord(n, d)}»`, `Choose the fraction written in words: “${fracWord(n, d)}”`, `Choisis la fraction écrite en lettres : « ${fracWord(n, d)} »`), hint: T(`«${fracWord(n, d)}» ← البسط ${n} والمقام ${d}.`, `“${fracWord(n, d)}” → numerator ${n}, denominator ${d}.`, `« ${fracWord(n, d)} » → numérateur ${n}, dénominateur ${d}.`), params: { n, d } };
  };
  const partsQ = (c, L) => {
    const d = c.ri(3, L === 2 ? 9 : 12), n = c.ri(1, d - 1), which = c.pick(["num", "den"]), v = which === "num" ? n : d;
    const o = mix(c, I(v), [I(which === "num" ? d : n), I(v + 1), I(v - 1), I(v + 2), I(n + d)], 4);
    if (!o) return null;
    return { kind: "parts", fmt: "choice", ...o, text: T(`في الكسر ${tk(n, d)} ما ${which === "num" ? "البسط (العدد العلوي)" : "المقام (العدد السفلي)"}؟`,
        `In the fraction ${tk(n, d)} what is the ${which === "num" ? "numerator (top number)" : "denominator (bottom number)"}?`,
        `Dans la fraction ${tk(n, d)}, quel est le ${which === "num" ? "numérateur (nombre du haut)" : "dénominateur (nombre du bas)"} ?`),
      hint: which === "num" ? T("البسط هو العدد الأعلى: عدد القطع التي أخذناها.", "The numerator is the top number: how many pieces we took.", "Le numérateur est le nombre du haut : le nombre de parts prises.")
        : T("المقام هو العدد الأسفل: عدد القطع المتساوية في الكل.", "The denominator is the bottom number: how many equal pieces in the whole.", "Le dénominateur est le nombre du bas : le nombre de parts égales dans le tout."), params: { n, d, which } };
  };
  const buildQ = (c) => {
    const d = c.ri(3, 10), n = c.ri(1, d - 1), what = T(n === 1 ? "قطعة واحدة" : n === 2 ? "قطعتين" : n + " قطع", n === 1 ? "1 piece" : n + " pieces", n === 1 ? "1 part" : n + " parts");
    const o = mix(c, F(n, d), [F(d, n), F(n, d + 1), F(n + 1, d), F(d - n, d), n > 1 ? F(n - 1, d) : null], 4);
    if (!o) return null;
    return { kind: "build", fmt: "choice", ...o, text: T(`قُسمت قطعة حلوى إلى ${d} أجزاء متساوية، وأخذنا ${what}. ما الكسر الذي يمثّل ما أخذناه؟`, `A candy bar is split into ${d} equal parts, and we took ${what}. Which fraction shows what we took?`, `Une barre de bonbon est partagée en ${d} parts égales, et nous en avons pris ${what}. Quelle fraction représente ce que nous avons pris ?`), simplest: false,
      hint: T(`أخذنا ${n} (البسط) من ${d} (المقام): ${tk(n, d)}`, `We took ${n} (numerator) out of ${d} (denominator): ${tk(n, d)}`, `Nous en avons pris ${n} (numérateur) sur ${d} (dénominateur) : ${tk(n, d)}`), params: { n, d } };
  };
  const meaning = (c) => {
    const d = c.ri(3, 10), n = c.ri(1, d - 1), which = c.pick(["num", "den"]);
    const A = T("عدد الأجزاء المتساوية في الكل", "the number of equal parts in the whole", "le nombre de parts égales dans le tout"), B = T("عدد الأجزاء التي أخذناها", "the number of parts we took", "le nombre de parts prises"), C = T("عدد الأشكال", "the number of shapes", "le nombre de formes");
    const correct = S(which === "num" ? B : A), o = mix(c, correct, [S(which === "num" ? A : B), S(C)], 3);
    return { kind: "meaning", fmt: "choice", ...o, text: T(`في الكسر ${tk(n, d)}: ${which === "num" ? `البسط (${n})` : `المقام (${d})`} يدل على:`, `In the fraction ${tk(n, d)}: the ${which === "num" ? `numerator (${n})` : `denominator (${d})`} stands for:`, `Dans la fraction ${tk(n, d)} : le ${which === "num" ? `numérateur (${n})` : `dénominateur (${d})`} indique :`),
      hint: which === "num" ? T("البسط (فوق الخط) = كم قطعة أخذنا.", "The numerator (above the line) = how many pieces we took.", "Le numérateur (au-dessus de la barre) = le nombre de parts prises.")
        : T("المقام (تحت الخط) = كم قطعة في الكل.", "The denominator (below the line) = how many pieces in the whole.", "Le dénominateur (sous la barre) = le nombre de parts dans le tout."), params: { n, d, which } };
  };

  // ---------------------------------------------------------------- 3) مقارنة الكسور
  const symOpts = (a, b) => ({ opts: [S(">"), S("<"), S("=")], answer: [">", "<", "="].indexOf(sym(cmpN(a, b), 0)) });
  const cmpSym = (c, a, b, kind, hint) => {
    const o = symOpts(a, b);
    return { kind, fmt: "choice", ...o, text: T("قارن بين الكسرين:", "Compare the two fractions:", "Compare les deux fractions :"), cmpA: a, cmpB: b, vis: { type: "bars", rows: [a, b] }, hint, params: { a, b } };
  };
  const cmpSameDen = (c, L) => {
    const d = c.ri(2, L === 1 ? 6 : 10), a = c.ri(1, d - 1); let b = c.ri(1, d - 1);
    if (c.rng() > 0.15 && b === a && d > 2) b = a === 1 ? 2 : a - 1;
    return cmpSym(c, { n: a, d }, { n: b, d }, "cmpSameDen", T("المقام نفسه: الكسر الأكبر هو الذي بسطه أكبر.", "Same denominator: the bigger fraction has the bigger numerator.", "Même dénominateur : la plus grande fraction a le plus grand numérateur."));
  };
  const cmpSameNum = (c) => {
    const n = c.ri(1, 5); let d1 = c.ri(n + 1, 10), d2 = c.ri(n + 1, 10);
    if (c.rng() > 0.1 && d1 === d2) d2 = d1 === 10 ? 9 : d1 + 1;
    return cmpSym(c, { n, d: d1 }, { n, d: d2 }, "cmpSameNum", T("البسط نفسه: كلما كبر المقام صارت القطعة أصغر، فالكسر أصغر.", "Same numerator: the bigger the denominator, the smaller each piece, so the smaller the fraction.", "Même numérateur : plus le dénominateur est grand, plus la part est petite, donc plus la fraction est petite."));
  };
  const DENS = [2, 3, 4, 5, 6, 8, 10];
  const cmpAny = (c) => {
    const d1 = c.pick(DENS), d2 = c.pick(DENS); let a = { n: c.ri(1, d1 - 1), d: d1 }, b = { n: c.ri(1, d2 - 1), d: d2 };
    if (c.rng() < 0.15) { const k = c.pick([2, 3]); if (a.d * k <= 12) b = { n: a.n * k, d: a.d * k }; }
    return cmpSym(c, a, b, "cmpAny", T(`وحّد المقامين: ${a.n * b.d} و ${b.n * a.d} (بعد ضرب كل بسط في مقام الآخر).`, `Make the denominators the same: ${a.n * b.d} and ${b.n * a.d} (multiply each numerator by the other denominator).`, `Mets les dénominateurs en commun : ${a.n * b.d} et ${b.n * a.d} (multiplie chaque numérateur par l'autre dénominateur).`));
  };
  const biggerQ = (c, L) => {
    const big = c.rng() < 0.5; let a, b;
    if (L === 1 || c.rng() < 0.5) { const d = c.ri(3, L === 1 ? 6 : 10); a = { n: c.ri(1, d - 1), d }; b = { n: c.ri(1, d - 1), d }; }
    else { const n = c.ri(1, 4), d1 = c.ri(n + 1, 10); a = { n, d: d1 }; b = { n, d: c.ri(n + 1, 10) }; }
    if (!cmpN(a, b)) return null;
    const right = (cmpN(a, b) > 0) === big ? a : b, other = right === a ? b : a, correct = F(right.n, right.d);
    const o = mix(c, correct, [F(other.n, other.d)], 2);
    if (!o) return null;
    return { kind: "bigger", fmt: "choice", ...o, simplest: false, text: T(`أيّ الكسرين ${big ? "أكبر" : "أصغر"}؟`, `Which fraction is ${big ? "bigger" : "smaller"}?`, `Quelle fraction est ${big ? "la plus grande" : "la plus petite"} ?`), vis: { type: "bars", rows: [a, b] }, hint: T("انظر إلى الأشرطة: الأطول ملوّناً هو الأكبر.", "Look at the bars: the one with more color is bigger.", "Regarde les barres : la plus coloriée est la plus grande."), params: { a, b, big } };
  };
  const order3 = (c) => {
    const sameDen = c.rng() < 0.5, fr = [];
    if (sameDen) { const d = c.ri(5, 12), ns = c.shuf(Array.from({ length: d - 1 }, (_, i) => i + 1)).slice(0, 3); ns.forEach((n) => fr.push({ n, d })); }
    else { const n = c.ri(1, 4), ds = c.shuf(Array.from({ length: 10 - n }, (_, i) => i + n + 1)).slice(0, 3); ds.forEach((d) => fr.push({ n, d })); }
    const asc = c.rng() < 0.5, sorted = fr.slice().sort((x, y) => cmpN(x, y)); if (!asc) sorted.reverse();
    const perms = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]].map((p) => p.map((i) => sorted[i])), sep = asc ? "<" : ">";
    const correct = { t: "seq", items: sorted, sep }, rest = c.shuf(perms.filter((p) => p.some((x, i) => x !== sorted[i]))).slice(0, 2).map((p) => ({ t: "seq", items: p, sep }));
    const all = c.shuf([correct, ...rest]);
    return { kind: "order3", fmt: "choice", opts: all, answer: all.indexOf(correct), text: T(`رتّب هذه الكسور من ${asc ? "الأصغر إلى الأكبر" : "الأكبر إلى الأصغر"}: ${fr.map((x) => tk(x.n, x.d)).join("  ")}`,
        `Order these fractions from ${asc ? "smallest to biggest" : "biggest to smallest"}: ${fr.map((x) => tk(x.n, x.d)).join("  ")}`,
        `Range ces fractions du ${asc ? "plus petit au plus grand" : "plus grand au plus petit"} : ${fr.map((x) => tk(x.n, x.d)).join("  ")}`),
      hint: sameDen ? T("المقام نفسه: قارن البسطين.", "Same denominator: compare the numerators.", "Même dénominateur : compare les numérateurs.") : T("البسط نفسه: المقام الأكبر يعني كسراً أصغر.", "Same numerator: a bigger denominator means a smaller fraction.", "Même numérateur : un dénominateur plus grand donne une fraction plus petite."), params: { fr, asc } };
  };
  const halfQ = (c) => {
    const d = c.ri(3, 12); let n = c.ri(1, d - 1);
    if (d % 2 === 0 && c.rng() < 0.25) n = d / 2;
    const HW = [T("أصغر من النصف", "less than half", "plus petit que la moitié"), T("يساوي النصف", "equal to half", "égal à la moitié"), T("أكبر من النصف", "more than half", "plus grand que la moitié")];
    const r = 2 * n - d, correct = S(r < 0 ? HW[0] : r === 0 ? HW[1] : HW[2]);
    const o = mix(c, correct, [S(HW[0]), S(HW[1]), S(HW[2])], 3);
    return { kind: "half", fmt: "choice", ...o, text: T(`الكسر ${tk(n, d)} … ${tk(1, 2)}`, `The fraction ${tk(n, d)} … ${tk(1, 2)}`, `La fraction ${tk(n, d)} … ${tk(1, 2)}`), vis: { type: "bars", rows: [{ n, d }, { n: 1, d: 2 }] }, hint: T(`نصف ${d} هو ${d / 2}: قارن البسط ${n} بـ ${d / 2}.`, `Half of ${d} is ${d / 2}: compare the numerator ${n} with ${d / 2}.`, `La moitié de ${d} est ${d / 2} : compare le numérateur ${n} à ${d / 2}.`), params: { n, d } };
  };

  // ---------------------------------------------------------------- 4) الكسور المتكافئة
  const eqPic = (c) => {
    const d = c.ri(2, 4), n = c.ri(1, d - 1), k = 2, N = n * k, D = d * k;
    const o = mix(c, F(N, D), [F(N + 1, D), F(N, D + 1), F(n, D), F(N, d), F(N + 2, D), F(N - 1, D)], 4);
    if (!o) return null;
    return { kind: "eqPic", fmt: "choice", ...o, text: T(`أيّ كسر يساوي ${tk(n, d)}؟`, `Which fraction equals ${tk(n, d)}?`, `Quelle fraction est égale à ${tk(n, d)} ?`), vis: { type: "bars", rows: [{ n, d }, { n: N, d: D, ghost: true }] }, simplest: false,
      hint: T(`اضرب البسط والمقام في ${k}: ${n}×${k} = ${N} و ${d}×${k} = ${D}.`, `Multiply the numerator and denominator by ${k}: ${n}×${k} = ${N} and ${d}×${k} = ${D}.`, `Multiplie le numérateur et le dénominateur par ${k} : ${n}×${k} = ${N} et ${d}×${k} = ${D}.`), params: { n, d, k } };
  };
  const eqNum = (c, L) => {
    const d = c.ri(2, L === 1 ? 4 : 8), n = c.ri(1, d - 1), k = c.ri(2, L === 1 ? 3 : L === 2 ? 4 : 6), N = n * k, D = d * k;
    const o = mix(c, I(N), [I(N + 1), I(N - 1), I(n + k), I(D), I(n), I(N + k)], 3);
    if (!o) return null;
    return { kind: "eqNum", fmt: "choice", ...o, text: `${tk(n, d)} = ${tk("?", D)}`, hint: T(`المقام ضُرب في ${k} (${d}×${k} = ${D})، فنضرب البسط في ${k} أيضاً: ${n}×${k} = ${N}.`, `The denominator was multiplied by ${k} (${d}×${k} = ${D}), so multiply the numerator by ${k} too: ${n}×${k} = ${N}.`, `Le dénominateur a été multiplié par ${k} (${d}×${k} = ${D}), donc on multiplie aussi le numérateur par ${k} : ${n}×${k} = ${N}.`), params: { n, d, k } };
  };
  const eqDen = (c, L) => {
    const d = c.ri(2, 6), n = c.ri(1, d - 1), k = c.ri(2, L === 2 ? 4 : 6), N = n * k, D = d * k;
    const o = mix(c, I(D), [I(D + 1), I(D - 1), I(d + k), I(N), I(D + k), I(D * 2)], 4);
    if (!o) return null;
    return { kind: "eqDen", fmt: "choice", ...o, text: `${tk(n, d)} = ${tk(N, "?")}`, hint: T(`البسط ضُرب في ${k} (${n}×${k} = ${N})، فنضرب المقام في ${k}: ${d}×${k} = ${D}.`, `The numerator was multiplied by ${k} (${n}×${k} = ${N}), so multiply the denominator by ${k}: ${d}×${k} = ${D}.`, `Le numérateur a été multiplié par ${k} (${n}×${k} = ${N}), donc on multiplie le dénominateur par ${k} : ${d}×${k} = ${D}.`), params: { n, d, k } };
  };
  const simplify = (c) => {
    const q = c.ri(2, 8), p = c.ri(1, q - 1); if (gcd(p, q) !== 1) return null;
    const k = c.ri(2, 5), n = p * k, d = q * k, cs = [F(p + 1, q), F(p, q + 1), F(n - 1, d), F(p, d), F(n, q), F(p + 1, q + 1), F(q, p)];
    const o = mix(c, F(p, q), cs, 4);
    if (!o) return null;
    return { kind: "simplify", fmt: "choice", ...o, text: T(`اختصر الكسر ${tk(n, d)} إلى أبسط صورة`, `Simplify the fraction ${tk(n, d)} to its simplest form`, `Simplifie la fraction ${tk(n, d)} au maximum`), simplest: true, hint: T(`اقسم البسط والمقام على ${k}: ${n}÷${k} = ${p} و ${d}÷${k} = ${q}.`, `Divide the numerator and denominator by ${k}: ${n}÷${k} = ${p} and ${d}÷${k} = ${q}.`, `Divise le numérateur et le dénominateur par ${k} : ${n}÷${k} = ${p} et ${d}÷${k} = ${q}.`), params: { n, d } };
  };

  // ---------------------------------------------------------------- 5) الجمع والطرح بنفس المقام
  const addCands = (a, b, d, s) => [F(a + b, 2 * d), F(s + 1, d), F(s - 1, d), F(a, d), F(a * b, d), F(s, d + 1), F(s + 2, d), F(Math.abs(a - b), d)];
  const res = (n, d) => { const g = gcd(n, d); return F(n / g, d / g); };
  const addSame = (c, L) => {
    const d = c.ri(3, L === 1 ? 8 : L === 2 ? 12 : 10), a = c.ri(1, d - 1), b = c.ri(1, d - 1), s = a + b;
    if (L < 3 && (s > d || (s < d && gcd(s, d) !== 1))) return null;
    if (L === 3 && (s === d || gcd(s, d) === 1)) return null; // في المستوى 3: يحتاج اختصاراً
    const o = mix(c, res(s, d), addCands(a, b, d, s), L === 1 ? 3 : 4);
    if (!o) return null;
    return { kind: "addSame", fmt: "choice", ...o, text: T(`${tk(a, d)} + ${tk(b, d)} = ؟${L === 3 ? " (اختصر الجواب)" : ""}`, `${tk(a, d)} + ${tk(b, d)} = ?${L === 3 ? " (simplify the answer)" : ""}`, `${tk(a, d)} + ${tk(b, d)} = ?${L === 3 ? " (simplifie la réponse)" : ""}`), simplest: true,
      vis: L === 1 ? { type: "bars", rows: [{ n: a, d }, { n: b, d }], op: "+" } : undefined, hint: T(`المقام يبقى ${d}، ونجمع البسطين: ${a} + ${b} = ${s}.`, `The denominator stays ${d}, and we add the numerators: ${a} + ${b} = ${s}.`, `Le dénominateur reste ${d}, et on additionne les numérateurs : ${a} + ${b} = ${s}.`), params: { a, b, d } };
  };
  const subSame = (c, L) => {
    const d = c.ri(3, L === 1 ? 8 : L === 2 ? 12 : 10), a = c.ri(2, d - 1), b = c.ri(1, a - 1), s = a - b;
    if (L < 3 && gcd(s, d) !== 1) return null;
    if (L === 3 && gcd(s, d) === 1) return null;
    const o = mix(c, res(s, d), [F(a + b, d), F(s, d - b > 1 ? d - b : d + 1), F(s + 1, d), F(s - 1, d), F(a, d), F(s, 2 * d), F(b, d)], L === 1 ? 3 : 4);
    if (!o) return null;
    return { kind: "subSame", fmt: "choice", ...o, text: T(`${tk(a, d)} − ${tk(b, d)} = ؟${L === 3 ? " (اختصر الجواب)" : ""}`, `${tk(a, d)} − ${tk(b, d)} = ?${L === 3 ? " (simplify the answer)" : ""}`, `${tk(a, d)} − ${tk(b, d)} = ?${L === 3 ? " (simplifie la réponse)" : ""}`), simplest: true,
      vis: L === 1 ? { type: "bars", rows: [{ n: a, d }, { n: b, d }], op: "−" } : undefined, hint: T(`المقام يبقى ${d}، ونطرح البسطين: ${a} − ${b} = ${s}.`, `The denominator stays ${d}, and we subtract the numerators: ${a} − ${b} = ${s}.`, `Le dénominateur reste ${d}, et on soustrait les numérateurs : ${a} − ${b} = ${s}.`), params: { a, b, d } };
  };
  const addImproper = (c) => {
    const d = c.ri(3, 9), a = c.ri(2, d - 1), b = c.ri(Math.max(2, d - a + 1), d - 1), s = a + b;
    if (s <= d) return null;
    const o = mix(c, res(s, d), addCands(a, b, d, s), 4);
    if (!o) return null;
    return { kind: "addImproper", fmt: "choice", ...o, text: T(`${tk(a, d)} + ${tk(b, d)} = ؟ (الجواب أكبر من 1: اتركه هكذا)`, `${tk(a, d)} + ${tk(b, d)} = ? (the answer is bigger than 1: leave it like this)`, `${tk(a, d)} + ${tk(b, d)} = ? (la réponse est supérieure à 1 : laisse-la ainsi)`), simplest: true,
      hint: T(`${a} + ${b} = ${s} فالجواب ${tk(s, d)} (البسط أكبر من المقام لأنه أكبر من واحد صحيح).`, `${a} + ${b} = ${s}, so the answer is ${tk(s, d)} (the numerator is bigger than the denominator because it is more than one whole).`, `${a} + ${b} = ${s}, donc la réponse est ${tk(s, d)} (le numérateur est plus grand que le dénominateur car c'est plus qu'un entier).`), params: { a, b, d } };
  };
  const missingTerm = (c) => {
    const d = c.ri(4, 12), plus = c.rng() < 0.5;
    let a, m, e;
    if (plus) { a = c.ri(1, d - 3); m = c.ri(1, d - 1 - a); e = a + m; }
    else { e = c.ri(1, d - 3); m = c.ri(1, d - 1 - e); a = e + m; }
    const o = mix(c, I(m), [I(a + e), I(a), I(e), I(m + 1), I(m - 1), I(Math.abs(a - e) + 1)], 4);
    if (!o) return null;
    return { kind: "missingTerm", fmt: "choice", ...o, text: plus ? `${tk(a, d)} + ${tk("?", d)} = ${tk(e, d)}` : `${tk(a, d)} − ${tk("?", d)} = ${tk(e, d)}`,
      hint: plus ? `${e} − ${a} = ${m}` : `${a} − ${e} = ${m}`, params: { a, e, d, plus } };
  };

  // ---------------------------------------------------------------- 6) مقامان مختلفان
  const REL = [[2, 4], [2, 6], [3, 6], [4, 8], [5, 10], [2, 8], [3, 9], [4, 12], [6, 12], [2, 10], [3, 12]];
  const CO = [[2, 3], [3, 4], [2, 5], [3, 5], [4, 5], [2, 7], [3, 7], [5, 6]];
  const MIXP = [[4, 6], [6, 8], [6, 9], [4, 10], [6, 10], [8, 12], [3, 4], [2, 3], [5, 6]];
  const pair = (c, arr) => { const p = c.pick(arr); return c.rng() < 0.5 ? [p[0], p[1]] : [p[1], p[0]]; };
  const lcdQ = (c, L) => {
    const [b, e] = pair(c, L === 1 ? REL : L === 2 ? REL.concat(MIXP) : CO.concat(MIXP)), a = c.ri(1, b - 1), cc = c.ri(1, e - 1), D = lcm(b, e);
    const o = mix(c, I(D), [I(b * e), I(D * 2), I(b + e), I(Math.max(b, e)), I(D + Math.min(b, e)), I(D * 3)], 4);
    if (!o) return null;
    return { kind: "lcd", fmt: "choice", ...o, text: T(`ما أصغر مقام مشترك للكسرين ${tk(a, b)} و ${tk(cc, e)}؟`, `What is the smallest common denominator of ${tk(a, b)} and ${tk(cc, e)}?`, `Quel est le plus petit dénominateur commun de ${tk(a, b)} et ${tk(cc, e)} ?`), hint: T(`أصغر عدد يقبل القسمة على ${b} وعلى ${e} هو ${D}.`, `The smallest number divisible by both ${b} and ${e} is ${D}.`, `Le plus petit nombre divisible par ${b} et par ${e} est ${D}.`), params: { a, b, c: cc, e } };
  };
  const unify = (c, L) => {
    const [b, e] = pair(c, L === 1 ? REL : CO.concat(MIXP)), a = c.ri(1, b - 1), cc = c.ri(1, e - 1), D = lcm(b, e), N = a * (D / b);
    const o = mix(c, I(N), [I(N + 1), I(N - 1), I(a), I(D), I(a + D / b), I(N + D / b)], 4);
    if (!o) return null;
    return { kind: "unify", fmt: "choice", ...o, text: T(`لنجمع ${tk(a, b)} + ${tk(cc, e)} نوحّد المقام إلى ${D}: ${tk(a, b)} = ${tk("?", D)}`, `To add ${tk(a, b)} + ${tk(cc, e)} we make the denominator ${D}: ${tk(a, b)} = ${tk("?", D)}`, `Pour additionner ${tk(a, b)} + ${tk(cc, e)}, on met le dénominateur à ${D} : ${tk(a, b)} = ${tk("?", D)}`), hint: T(`${D} ÷ ${b} = ${D / b}، فنضرب البسط ${a} × ${D / b} = ${N}.`, `${D} ÷ ${b} = ${D / b}, so multiply the numerator ${a} × ${D / b} = ${N}.`, `${D} ÷ ${b} = ${D / b}, donc on multiplie le numérateur ${a} × ${D / b} = ${N}.`), params: { a, b, D } };
  };
  function diffOp(c, L, add) {
    const [b, e] = pair(c, L === 2 ? REL : CO.concat(MIXP)), D = lcm(b, e);
    let f1 = { n: c.ri(1, b - 1), d: b }, f2 = { n: c.ri(1, e - 1), d: e };
    if (!add) { const r = cmpN(f1, f2); if (!r) return null; if (r < 0) [f1, f2] = [f2, f1]; }
    const n1 = f1.n * (D / f1.d), n2 = f2.n * (D / f2.d), tot = add ? n1 + n2 : n1 - n2;
    if ((add && L === 2 && tot > D) || tot >= 2 * D) return null;
    const classic = add ? F(f1.n + f2.n, f1.d + f2.d) : F(Math.abs(f1.n - f2.n), Math.abs(f1.d - f2.d));
    const o = mix(c, res(tot, D), [classic, F(f1.n + (add ? 1 : -1) * f2.n, D), F(tot + 1, D), F(tot - 1, D), F(tot, D * 2), F(f1.n + f2.n, f1.d * f2.d), F(tot + 2, D)], 4);
    if (!o) return null;
    return { kind: add ? "addDiff" : "subDiff", fmt: "choice", ...o, text: `${tk(f1.n, f1.d)} ${add ? "+" : "−"} ${tk(f2.n, f2.d)} = ؟ (اختصر الجواب)`.replace(/؟ \(اختصر الجواب\)/, T("؟ (اختصر الجواب)", "? (simplify the answer)", "? (simplifie la réponse)")), simplest: true,
      hint: T(`وحّد المقام إلى ${D}: ${n1}/${D} ${add ? "+" : "−"} ${n2}/${D} = ${tot}/${D}${gcd(tot, D) > 1 ? " ثم اختصر" : ""}.`, `Make the denominator ${D}: ${n1}/${D} ${add ? "+" : "−"} ${n2}/${D} = ${tot}/${D}${gcd(tot, D) > 1 ? ", then simplify" : ""}.`, `Mets le dénominateur à ${D} : ${n1}/${D} ${add ? "+" : "−"} ${n2}/${D} = ${tot}/${D}${gcd(tot, D) > 1 ? ", puis simplifie" : ""}.`), params: { a: f1.n, b: f1.d, c: f2.n, e: f2.d, add } };
  }

  // ---------------------------------------------------------------- 7) الكسر من عدد
  const partsOf = (c, L, unit) => {
    const d = unit ? c.ri(2, L === 1 ? 5 : 10) : c.ri(3, L === 2 ? 8 : 10), n = unit ? 1 : c.ri(2, d - 1), m = c.ri(2, L === 1 ? 6 : L === 2 ? 8 : 15), total = d * m, u = total / d, ans = u * n;
    const o = mix(c, I(ans), [I(u), I(total - ans), I(ans + 1), I(ans - 1), I(ans + u), I(n * d), I(total / n | 0)], L === 1 ? 3 : 4);
    if (!o) return null;
    return { kind: unit ? "ofUnit" : "ofFr", fmt: "choice", ...o, text: T(`ما هو ${tk(n, d)} العدد ${total}؟`, `What is ${tk(n, d)} of ${total}?`, `Combien font ${tk(n, d)} de ${total} ?`), vis: total <= 24 ? { type: "dots", total, d, n } : undefined,
      hint: T(`اقسم ${total} على ${d} = ${u}${n > 1 ? `، ثم اضرب في ${n}: ${u} × ${n} = ${ans}` : ""}.`, `Divide ${total} by ${d} = ${u}${n > 1 ? `, then multiply by ${n}: ${u} × ${n} = ${ans}` : ""}.`, `Divise ${total} par ${d} = ${u}${n > 1 ? `, puis multiplie par ${n} : ${u} × ${n} = ${ans}` : ""}.`), params: { n, d, total } };
  };
  const findWhole = (c) => {
    const d = c.ri(2, 8), n = c.ri(1, d - 1), v = c.ri(2, 10), part = n * v, whole = d * v;
    const o = mix(c, I(whole), [I(part), I(whole + v), I(whole - v), I(part + d), I(n * part), I(whole + 1)], 4);
    if (!o) return null;
    return { kind: "findWhole", fmt: "choice", ...o, text: T(`${tk(n, d)} عدد يساوي ${part}. ما هو العدد كله؟`, `${tk(n, d)} of a number is ${part}. What is the whole number?`, `${tk(n, d)} d'un nombre vaut ${part}. Quel est ce nombre ?`), hint: T(`${tk(1, d)} العدد = ${part} ÷ ${n} = ${v}، والعدد كله = ${v} × ${d} = ${whole}.`, `${tk(1, d)} of the number = ${part} ÷ ${n} = ${v}, and the whole number = ${v} × ${d} = ${whole}.`, `${tk(1, d)} du nombre = ${part} ÷ ${n} = ${v}, et le nombre entier = ${v} × ${d} = ${whole}.`), params: { n, d, part } };
  };
  const remainQ = (c) => {
    const d = c.ri(3, 8), n = c.ri(1, d - 1), m = c.ri(2, 12), total = d * m, u = m, ans = total - u * n;
    const o = mix(c, I(ans), [I(u * n), I(u), I(ans + u), I(ans - 1), I(total - u), I(total)], 4);
    if (!o) return null;
    return { kind: "remain", fmt: "choice", ...o, text: T(`من ${total} أخذنا ${tk(n, d)}. كم بقي؟`, `From ${total} we took ${tk(n, d)}. How many are left?`, `Sur ${total}, nous avons pris ${tk(n, d)}. Combien en reste-t-il ?`), hint: T(`الذي أخذناه ${total} ÷ ${d} × ${n} = ${u * n}، والباقي ${total} − ${u * n} = ${ans}.`, `What we took: ${total} ÷ ${d} × ${n} = ${u * n}; what is left: ${total} − ${u * n} = ${ans}.`, `Ce que nous avons pris : ${total} ÷ ${d} × ${n} = ${u * n} ; ce qui reste : ${total} − ${u * n} = ${ans}.`), params: { n, d, total } };
  };

  // ---------------------------------------------------------------- 8) العشري والنسبة المئوية
  const P1 = [[1, 2], [1, 4], [3, 4], [1, 10], [3, 10], [7, 10], [9, 10]];
  const P2 = P1.concat([[1, 5], [2, 5], [3, 5], [4, 5], [2, 10]].filter((p) => gcd(p[0], p[1]) === 1));
  const P3 = P2.concat([[1, 20], [3, 20], [7, 20], [9, 20], [1, 25], [3, 25], [4, 25], [1, 50], [3, 50], [11, 20], [13, 20], [17, 20]]);
  const hund = (n, d) => (n * 100) / d;
  const forms = { dec: (h) => DEC(h, 100), pct: (h) => PCT(h, 100), f: (h) => F(h, 100) };
  const decoyH = (h, n, d) => [h * 10, h % 10 === 0 ? h / 10 : 0, 100 - h, h + 10, h - 10, h + 5, h - 5, Number("" + n + d), h + 1, h * 2].filter((x) => x >= 1 && x <= 400 && x !== h);
  function conv(c, L, from, to, kind) {
    const [n, d] = c.pick(L === 1 ? P1 : L === 2 ? P2 : P3), h = hund(n, d);
    if (!Number.isInteger(h)) return null;
    const correct = to === "f" ? F(n, d) : forms[to](h);
    const cands = decoyH(h, n, d).map((x) => (to === "f" ? F(x, 100) : forms[to](x)));
    if (to === "f") cands.push(F(1, h), F(h, 10), F(d, n), F(n, d + 1), F(n + 1, d));
    const o = mix(c, correct, cands, L === 1 ? 3 : 4);
    if (!o) return null;
    const show = from === "f" ? tk(n, d) : from === "dec" ? decStr(n, d) : pctStr(n, d);
    const nm = T({ f: "كسر", dec: "كسر عشري", pct: "نسبة مئوية" }[to], { f: "a fraction", dec: "a decimal", pct: "a percentage" }[to], { f: "une fraction", dec: "un nombre décimal", pct: "un pourcentage" }[to]);
    return { kind, fmt: "choice", ...o, text: T(`حوّل ${show} إلى ${nm}`, `Convert ${show} to ${nm}`, `Convertis ${show} en ${nm}`), simplest: to === "f", hint: T(`${tk(n, d)} = ${decStr(n, d)} = ${pctStr(n, d)} (النسبة المئوية = الكسر من 100).`, `${tk(n, d)} = ${decStr(n, d)} = ${pctStr(n, d)} (a percentage = the fraction out of 100).`, `${tk(n, d)} = ${decStr(n, d)} = ${pctStr(n, d)} (un pourcentage = la fraction sur 100).`), params: { n, d, from, to } };
  }
  const sameForm = (c) => {
    const [n, d] = c.pick(P3), h = hund(n, d); if (!Number.isInteger(h)) return null;
    const t = c.pick(["dec", "pct"]), correct = forms[t](h), cands = decoyH(h, n, d).map((x) => forms[c.pick(["dec", "pct"])](x));
    const o = mix(c, correct, cands, 4);
    if (!o) return null;
    return { kind: "same", fmt: "choice", ...o, text: T(`أيّ هذه القيم تساوي ${tk(n, d)}؟`, `Which of these values equals ${tk(n, d)}?`, `Laquelle de ces valeurs est égale à ${tk(n, d)} ?`), hint: `${tk(n, d)} = ${decStr(n, d)} = ${pctStr(n, d)}`, params: { n, d } };
  };

  // ---------------------------------------------------------------- 9) مسائل كلامية
  const ITEMS = [["كرة", "حمراء", "في الصندوق {t} كرة، {f} منها حمراء. كم كرة حمراء؟"], ["قلم", "أعطاها لأخيه", "عند طفل {t} قلماً، أعطى {f} منها لأخيه. كم قلماً أعطى؟"],
    ["وردة", "بيضاء", "في الحديقة {t} وردة، {f} منها بيضاء. كم وردة بيضاء؟"], ["طالب", "يحبون الرسم", "في الصف {t} طالباً، {f} منهم يحبون الرسم. كم طالباً يحب الرسم؟"],
    ["بيضة", "استعملتها الأم", "مع الأم {t} بيضة، استعملت {f} منها في الكعكة. كم بيضة استعملت؟"], ["حبة", "أكلناها", "في الصحن {t} حبة تمر، أكلنا {f} منها. كم حبة أكلنا؟"]];
  const ITEMS_L = {
    en: ["The box has {t} balls, {f} of them are red. How many red balls?", "A child has {t} pencils and gave {f} of them to his brother. How many pencils did he give?", "The garden has {t} roses, {f} of them are white. How many white roses?",
      "The class has {t} students, {f} of them love drawing. How many students love drawing?", "Mom has {t} eggs and used {f} of them in the cake. How many eggs did she use?", "The plate has {t} dates and we ate {f} of them. How many dates did we eat?"],
    fr: ["Dans la boîte, il y a {t} balles, dont {f} sont rouges. Combien de balles rouges ?", "Un enfant a {t} crayons et en a donné {f} à son frère. Combien de crayons a-t-il donnés ?", "Dans le jardin, il y a {t} roses, dont {f} sont blanches. Combien de roses blanches ?",
      "Dans la classe, il y a {t} élèves, dont {f} aiment dessiner. Combien d'élèves aiment dessiner ?", "Maman a {t} œufs et en a utilisé {f} dans le gâteau. Combien d'œufs a-t-elle utilisés ?", "Dans l'assiette, il y a {t} dattes et nous en avons mangé {f}. Combien de dattes avons-nous mangées ?"],
  };
  const MEAS_L = { 60: { en: ["minutes", "hour"], fr: ["minutes", "heure"] }, 1000: { en: ["grams", "kilogram"], fr: ["grammes", "kilogramme"] }, 100: { en: ["centimeters", "meter"], fr: ["centimètres", "mètre"] } };
  const MEAS = [[60, "دقيقة", "ساعة", [2, 3, 4, 5, 6, 10]], [1000, "غراماً", "كيلوغرام", [2, 4, 5, 8, 10]], [100, "سنتمتراً", "متر", [2, 4, 5, 10]]];
  const wordOf = (c, L, unitOnly) => {
    const d = c.ri(2, L === 1 ? 5 : 8), n = unitOnly || L === 1 ? 1 : c.ri(1, d - 1), m = c.ri(Math.ceil(12 / d), Math.max(Math.ceil(12 / d), L === 1 ? 6 : 10)), t = d * m, u = m, ans = u * n;
    if (t < 11) return null;
    const it = c.pick(ITEMS), o = mix(c, I(ans), [I(t - ans), I(u), I(ans + 1), I(ans - 1), I(t), I(ans + u)], 4);
    if (!o) return null;
    return { kind: "wordOf", fmt: "choice", ...o, text: T(it[2], (ITEMS_L[GL.lang] || [])[ITEMS.indexOf(it)] || it[2], (ITEMS_L[GL.lang] || [])[ITEMS.indexOf(it)] || it[2]).replace("{t}", t).replace("{f}", tk(n, d)), hint: T(`${t} ÷ ${d} = ${u}${n > 1 ? `، ثم × ${n} = ${ans}` : ""}.`, `${t} ÷ ${d} = ${u}${n > 1 ? `, then × ${n} = ${ans}` : ""}.`, `${t} ÷ ${d} = ${u}${n > 1 ? `, puis × ${n} = ${ans}` : ""}.`), params: { n, d, total: t, item: it[0] } };
  };
  const measureQ = (c, L) => {
    const [base, unit, big, ds] = c.pick(MEAS), d = c.pick(ds), n = L === 1 ? 1 : c.ri(1, d - 1), ans = (base / d) * n;
    const o = mix(c, I(ans), [I(base / d), I(base - ans), I(ans + base / d), I(ans * 2), I(base), I(n * d)], 4);
    if (!o) return null;
    return { kind: "measure", fmt: "choice", ...o, text: GL.lang === "ar" ? `كم ${unit} في ${tk(n, d)} ${big}؟ (${big} = ${base} ${unit.replace("اً", "")})` : `${tk(n, d)} ${GL.lang === "en" ? "of 1" : "de 1"} ${MEAS_L[base][GL.lang][1]} = ${GL.lang === "en" ? "how many" : "combien de"} ${MEAS_L[base][GL.lang][0]}? (1 ${MEAS_L[base][GL.lang][1]} = ${base} ${MEAS_L[base][GL.lang][0]})`,
      hint: T(`${base} ÷ ${d} = ${base / d}${n > 1 ? `، × ${n} = ${ans}` : ""}.`, `${base} ÷ ${d} = ${base / d}${n > 1 ? `, × ${n} = ${ans}` : ""}.`, `${base} ÷ ${d} = ${base / d}${n > 1 ? `, × ${n} = ${ans}` : ""}.`), params: { n, d, base } };
  };
  const eatSame = (c) => {
    const d = c.ri(5, 12), a = c.ri(1, d - 2), b = c.ri(1, d - 1 - a), s = a + b;
    if (gcd(s, d) !== 1) return null;
    const o = mix(c, F(s, d), addCands(a, b, d, s), 4);
    if (!o) return null;
    return { kind: "eatSame", fmt: "choice", ...o, text: T(`أكلت العائلة ${tk(a, d)} من البيتزا في الغداء، و${tk(b, d)} منها في العشاء. ما الكسر الذي أكلته في اليومين؟`, `The family ate ${tk(a, d)} of the pizza at lunch and ${tk(b, d)} of it at dinner. What fraction did they eat in total?`, `La famille a mangé ${tk(a, d)} de la pizza au déjeuner et ${tk(b, d)} au dîner. Quelle fraction ont-ils mangée en tout ?`), simplest: true,
      hint: T(`${a} + ${b} = ${s} والمقام ${d}.`, `${a} + ${b} = ${s} and the denominator is ${d}.`, `${a} + ${b} = ${s} et le dénominateur est ${d}.`), params: { a, b, d } };
  };
  const cakeLeft = (c) => {
    const d = c.ri(6, 12), a = c.ri(1, d - 3), b = c.ri(1, d - 2 - a), r = d - a - b;
    if (r < 1 || gcd(r, d) !== 1) return null;
    const o = mix(c, F(r, d), [F(a + b, d), F(r, d + 1), F(r + 1, d), F(r - 1, d), F(a, d), F(b, d), F(r, a + b)], 4);
    if (!o) return null;
    return { kind: "cakeLeft", fmt: "choice", ...o, text: T(`قُسمت كعكة إلى ${d} قطع متساوية، أُكلت منها ${a} قطع في الصباح و${b} في المساء. ما كسر الكعكة الباقي؟`, `A cake is cut into ${d} equal pieces; ${a} pieces were eaten in the morning and ${b} in the evening. What fraction of the cake is left?`, `Un gâteau est coupé en ${d} parts égales ; ${a} parts ont été mangées le matin et ${b} le soir. Quelle fraction du gâteau reste-t-il ?`), simplest: true,
      hint: T(`أُكل ${a} + ${b} = ${a + b} قطع، فبقي ${d} − ${a + b} = ${r}: ${tk(r, d)}`, `${a} + ${b} = ${a + b} pieces were eaten, so ${d} − ${a + b} = ${r} are left: ${tk(r, d)}`, `${a} + ${b} = ${a + b} parts ont été mangées, il en reste donc ${d} − ${a + b} = ${r} : ${tk(r, d)}`), params: { a, b, d } };
  };
  const juice = (c) => {
    const d1 = c.pick(DENS), d2 = c.pick(DENS); let a = { n: c.ri(1, d1 - 1), d: d1 }, b = { n: c.ri(1, d2 - 1), d: d2 };
    if (c.rng() < 0.1) b = { n: a.n * 2, d: a.d * 2 };
    const CW = [T("الكوب الأول", "the first cup", "le premier verre"), T("الكوب الثاني", "the second cup", "le deuxième verre"), T("متساويان", "equal", "égaux")];
    const r = cmpN(a, b), correct = S(r > 0 ? CW[0] : r < 0 ? CW[1] : CW[2]);
    const o = mix(c, correct, [S(CW[0]), S(CW[1]), S(CW[2])], 3);
    return { kind: "juice", fmt: "choice", ...o, text: T(`في الكوب الأول ${tk(a.n, a.d)} لتر عصير، وفي الكوب الثاني ${tk(b.n, b.d)} لتر. أيهما فيه عصير أكثر؟`, `The first cup has ${tk(a.n, a.d)} liter of juice and the second cup has ${tk(b.n, b.d)} liter. Which has more juice?`, `Le premier verre contient ${tk(a.n, a.d)} litre de jus et le deuxième ${tk(b.n, b.d)} litre. Lequel contient le plus de jus ?`), vis: { type: "bars", rows: [a, b] },
      hint: T(`وحّد المقامين وقارن: ${a.n * b.d} و ${b.n * a.d}.`, `Make the denominators the same and compare: ${a.n * b.d} and ${b.n * a.d}.`, `Mets les dénominateurs en commun et compare : ${a.n * b.d} et ${b.n * a.d}.`), params: { a, b } };
  };
  const hens = (c) => {
    const d = c.ri(3, 8), n = c.ri(1, d - 1), m = c.ri(2, 8), t = d * m; if (t < 11) return null;
    const ans = t - m * n, o = mix(c, I(ans), [I(m * n), I(m), I(ans + m), I(ans - 1), I(t)], 4);
    if (!o) return null;
    return { kind: "hens", fmt: "choice", ...o, text: T(`في المزرعة ${t} دجاجة، ${tk(n, d)} منها بيضاء والباقي بنّي. كم دجاجة بنّية؟`, `The farm has ${t} hens, ${tk(n, d)} of them white and the rest brown. How many brown hens?`, `Dans la ferme, il y a ${t} poules, dont ${tk(n, d)} blanches ; les autres sont brunes. Combien de poules brunes ?`), hint: T(`البيضاء ${t} ÷ ${d} × ${n} = ${m * n}، والبنّية ${t} − ${m * n} = ${ans}.`, `White: ${t} ÷ ${d} × ${n} = ${m * n}; brown: ${t} − ${m * n} = ${ans}.`, `Blanches : ${t} ÷ ${d} × ${n} = ${m * n} ; brunes : ${t} − ${m * n} = ${ans}.`), params: { n, d, total: t } };
  };

  // ---------------------------------------------------------------- الأقسام
  const SECTIONS = [
    { id: "what", key: "كسور:قسم-1-ما-هو-الكسر", get title() { return T("ما هو الكسر؟", "What is a fraction?", "Qu'est-ce qu'une fraction ?"); }, icon: "🍕", color: "#f97316" },
    { id: "read", key: "كسور:قسم-2-قراءة-وكتابة", get title() { return T("قراءة الكسر وكتابته", "Reading and writing fractions", "Lire et écrire les fractions"); }, icon: "📖", color: "#0ea5e9" },
    { id: "cmp", key: "كسور:قسم-3-مقارنة", get title() { return T("مقارنة الكسور", "Comparing fractions", "Comparer les fractions"); }, icon: "⚖️", color: "#8b5cf6" },
    { id: "equiv", key: "كسور:قسم-4-متكافئة", get title() { return T("الكسور المتكافئة", "Equivalent fractions", "Les fractions équivalentes"); }, icon: "🟰", color: "#10b981" },
    { id: "addsame", key: "كسور:قسم-5-نفس-المقام", get title() { return T("جمع وطرح (نفس المقام)", "Add and subtract (same denominator)", "Additionner et soustraire (même dénominateur)"); }, icon: "➕", color: "#ec4899" },
    { id: "adddiff", key: "كسور:قسم-6-مقامان-مختلفان", get title() { return T("جمع وطرح (مقامان مختلفان)", "Add and subtract (different denominators)", "Additionner et soustraire (dénominateurs différents)"); }, icon: "🔀", color: "#ef4444" },
    { id: "ofnum", key: "كسور:قسم-7-كسر-من-عدد", get title() { return T("الكسر من عدد", "A fraction of a number", "Une fraction d'un nombre"); }, icon: "🔢", color: "#14b8a6" },
    { id: "decpct", key: "كسور:قسم-8-عشري-ونسبة", get title() { return T("الكسر العشري والنسبة المئوية", "Decimals and percentages", "Décimaux et pourcentages"); }, icon: "💯", color: "#eab308" },
    { id: "words", key: "كسور:قسم-9-مسائل-كلامية", get title() { return T("مسائل كلامية", "Word problems", "Problèmes"); }, icon: "📝", color: "#6366f1" },
  ];
  const KINDS = {
    what: { 1: [whatShade, whatName], 2: [whatShade, whatName, whatUnit], 3: [whatShade, whatName, whatRest] },
    read: { 1: [readFr, writeFr], 2: [partsQ, buildQ, meaning], 3: [readFr, writeFr, buildQ, meaning] },
    cmp: { 1: [cmpSameDen, biggerQ], 2: [cmpSameDen, cmpSameNum, biggerQ], 3: [order3, halfQ, cmpAny] },
    equiv: { 1: [eqPic, eqNum], 2: [eqNum, eqDen], 3: [simplify, eqNum, eqDen] },
    addsame: { 1: [addSame, subSame], 2: [addSame, subSame, missingTerm], 3: [addSame, subSame, addImproper] },
    adddiff: { 1: [lcdQ, unify], 2: [diffAdd, diffSub, lcdQ], 3: [diffAdd, diffSub, unify, lcdQ] },
    ofnum: { 1: [(c, L) => partsOf(c, L, true)], 2: [(c, L) => partsOf(c, L, true), (c, L) => partsOf(c, L, false)], 3: [(c, L) => partsOf(c, L, false), findWhole, remainQ] },
    decpct: {
      1: [(c, L) => conv(c, L, "f", "dec", "fracToDec"), (c, L) => conv(c, L, "dec", "f", "decToFrac"), (c, L) => conv(c, L, "f", "pct", "fracToPct")],
      2: [(c, L) => conv(c, L, "f", "dec", "fracToDec"), (c, L) => conv(c, L, "dec", "f", "decToFrac"), (c, L) => conv(c, L, "f", "pct", "fracToPct"), (c, L) => conv(c, L, "pct", "f", "pctToFrac")],
      3: [(c, L) => conv(c, L, "dec", "pct", "decToPct"), (c, L) => conv(c, L, "pct", "dec", "pctToDec"), (c, L) => conv(c, L, "pct", "f", "pctToFrac"), (c, L) => conv(c, L, "f", "dec", "fracToDec"), sameForm],
    },
    words: { 1: [(c, L) => wordOf(c, L, true), measureQ], 2: [(c, L) => wordOf(c, L, false), measureQ, eatSame], 3: [cakeLeft, juice, hens, eatSame, measureQ] },
  };
  function diffAdd(c, L) { return diffOp(c, L, true); }
  function diffSub(c, L) { return diffOp(c, L, false); }

  const LEVELS = [1, 2, 3];
  function build(sec, level, count, rng, seen) {
    const c = ctx(rng), fns = KINDS[sec][level], keys = seen || new Set(), out = [];
    let ki = c.ri(0, fns.length - 1), tries = 0;
    while (out.length < count) {
      if (++tries > 3000) throw new Error("لا يكفي تنوع الأسئلة: " + sec + "/" + level);
      const q = fns[ki % fns.length](c, level);
      if (tries % 20 === 0) ki++;
      if (!q) continue;
      q.sec = sec; q.level = level; q.params = q.params || {};
      q.key = q.kind + "|" + JSON.stringify(q.params);
      if (keys.has(q.key)) continue;
      keys.add(q.key); out.push(q); ki++;
    }
    return out;
  }
  const mkRng = (r) => (typeof r === "function" ? r : typeof r === "number" ? mulberry(r) : Math.random);
  const practice = (sec, level, rng) => build(sec, level, 8, mkRng(rng));
  const test = (sec, rng) => { const r = mkRng(rng), seen = new Set(); return [1, 1, 2, 2, 2, 3, 3, 3].reduce((acc, L, i, a) => (i && a[i - 1] === L ? acc : acc.concat(build(sec, L, a.filter((x) => x === L).length, r, seen))), []); };

  root.FractionsGen = { get lang() { return GL.lang; }, set lang(v) { GL.lang = v === "en" || v === "fr" ? v : "ar"; }, SECTIONS, LEVELS, practice, test, canon, decStr, pctStr, fracWord, gcd, lcm, mulberry, PASS_FRACTION: 0.6 };
  if (typeof module !== "undefined" && module.exports) module.exports = root.FractionsGen;
})(typeof window !== "undefined" ? window : globalThis);
