// المستوى 1: الحروف وأشكالها (الصف 1). كل قسم: بطاقات تعلّم + تمارين + اختبار (نجمة واحدة لكل قسم).
(function () {
  const AR9 = window.AR9, K = window.K;
  const Ls = AR9.letters;
  const R = () => Ls[(Math.random() * Ls.length) | 0];
  const T = (k, v) => K.t(k, v);
  // كلمات القاموس: الأمثلة التي تحملها الحروف
  Ls.forEach((x) => AR9.words.push({ a: x.w.a, t: x.w.t, en: x.w.en, fr: x.w.fr, e: x.w.e, lv: 1 }));

  const dotText = (d) => (!d[0] ? "بلا نقاط" : d[0] === 1 ? (d[1] === "a" ? "نقطة واحدة فوقه" : "نقطة واحدة تحته") : d[0] === 2 ? (d[1] === "a" ? "نقطتان فوقه" : "نقطتان تحته") : "ثلاث نقاط فوقه");
  const letterOpt = (x) => `${AR9.A(x.c)}`;
  const nameOpt = (x) => `${AR9.A(x.n)}${S().set.latin ? `<small>${x.nt}</small>` : ""}`;
  const S = () => AR9.S;
  const bigq = (c) => `<div class="bigq ar">${c}</div>`;
  const q = (t) => `<div class="q">${t}</div>`;
  const wordOpt = (x) => `<span class="emo">${x.w.e}</span> ${AR9.A(x.w.a)}`;
  const withOthers = (right, n = 4, pool = Ls) => AR9.pick(right, pool, n, (x) => x.c);

  // ---- أنواع الأسئلة
  const nameOf = () => { const x = R(), p = withOthers(x); return AR9.Q("n:" + x.c, bigq(x.c) + q(T("ما اسم هذا الحرف؟")), p.arr.map(nameOpt), p.ans, { optsCls: "txt", aid: "l" + x.i }); };
  const letterOf = () => { const x = R(), g = AR9.groups.find((g) => g.includes(x.c)) || [], pool = Ls.filter((y) => g.includes(y.c) || Math.random() < .3), p = withOthers(x, 4, pool.length > 3 ? pool : Ls);
    return AR9.Q("c:" + x.c, q(T("اختر الحرف:")) + `<div class="word">${AR9.A(x.n)} ${AR9.LT(x.nt)}</div>`, p.arr.map(letterOpt), p.ans, { aid: "l" + x.i }); };
  const soundOf = () => { const x = R(), p = withOthers(x); return AR9.Q("s:" + x.c, q(T("أيّ حرف يُنطق مثل:")) + `<div class="word"><span class="lt big2">${x.sd}</span></div>`, p.arr.map(letterOpt), p.ans, { expl: AR9.pickL(x.s) || "" , aid: "l" + x.i }); };
  const wordInitial = () => { const x = R(), p = withOthers(x); return AR9.Q("wi:" + x.c, `<span class="emo">${x.w.e}</span><div class="word">${AR9.A(x.w.a)} ${AR9.LT(x.w.t)}</div>` + q(T("بأيّ حرف تبدأ هذه الكلمة؟")), p.arr.map(letterOpt), p.ans); };
  const letterWord = () => { const x = R(), p = withOthers(x); return AR9.Q("lw:" + x.c, bigq(x.c) + q(T("أيّ كلمة تبدأ بهذا الحرف؟")), p.arr.map(wordOpt), p.ans, { optsCls: "txt" }); };
  const formType = ["ini", "mid", "fin"], formLbl = { ini: "في أول الكلمة", mid: "في وسط الكلمة", fin: "في آخر الكلمة" };
  const formToIso = () => {
    const x = R(), t = x.j ? formType[(Math.random() * 3) | 0] : "fin", g = AR9.groups.find((g) => g.includes(x.c)) || [];
    const pool = Ls.filter((y) => g.includes(y.c)).concat(K.shuffle(Ls).slice(0, 4)), p = withOthers(x, 4, pool);
    return AR9.Q("f:" + t + x.c, `<div class="bigq ar">${x.f[t]}</div>` + q(T(formLbl[t]) + " — " + T("ما هذا الحرف؟")), p.arr.map(letterOpt), p.ans);
  };
  const whichForm = () => {
    const js = Ls.filter((x) => x.j), x = js[(Math.random() * js.length) | 0], t = formType[(Math.random() * 3) | 0];
    const opts = K.shuffle(["iso", "ini", "mid", "fin"]);
    return AR9.Q("wf:" + t + x.c, q(T("أيّ شكل للحرف {c} يأتي", { c: x.c }) + " <b>" + T(formLbl[t]) + "</b>" + T("؟")), opts.map((k) => `<span class="ar">${x.f[k]}</span>`), opts.indexOf(t), {});
  };
  const posQ = () => {
    const x = R(), e = x.ex[(Math.random() * 3) | 0], keys = ["start", "mid", "end"], opts = K.shuffle(keys.slice());
    return AR9.Q("ps:" + x.c + e.pos, `<span class="emo">${e.e}</span><div class="word">${AR9.mark(e.a, x.c, e.pos)} ${AR9.LT(e.t)}</div>` + q(T("أين يقع الحرف {c} في هذه الكلمة؟", { c: x.c })),
      opts.map((k) => T(posLbl[k])), opts.indexOf(e.pos), { optsCls: "txt" });
  };
  const nonJoin = () => { const nj = Ls.filter((x) => !x.j), x = nj[(Math.random() * nj.length) | 0], p = AR9.pick(x, [...K.shuffle(Ls.filter((y) => y.j)).slice(0, 3)], 4, (y) => y.c);
    return AR9.Q("nj:" + x.c, q(T("أيّ هذه الحروف لا يتصل بما بعده؟")), p.arr.map(letterOpt), p.ans, { expl: T("لا تتصل: ا د ذ ر ز و") }); };
  const joins = () => { const js = Ls.filter((x) => x.j), x = js[(Math.random() * js.length) | 0], p = AR9.pick(x, Ls.filter((y) => !y.j), 4, (y) => y.c);
    return AR9.Q("jn:" + x.c, q(T("أيّ هذه الحروف يتصل بما بعده؟")), p.arr.map(letterOpt), p.ans, { expl: T("لا تتصل: ا د ذ ر ز و") }); };
  const dotsQ = () => {
    const gs = AR9.groups.filter((g) => g.length > 1), g = gs[(Math.random() * gs.length) | 0], x = AR9.byChar[g[(Math.random() * g.length) | 0]];
    const opts = K.shuffle(g.slice());
    return AR9.Q("d:" + x.c, q(T("أيّ حرف هنا عليه:") + " <b>" + T(dotText(x.d)) + "</b>" + T("؟")), opts.map((c) => AR9.A(c)), opts.indexOf(x.c));
  };
  const dotsOf = () => {
    const x = R(), all = ["بلا نقاط", "نقطة واحدة فوقه", "نقطة واحدة تحته", "نقطتان فوقه", "نقطتان تحته", "ثلاث نقاط فوقه"], right = dotText(x.d), p = AR9.pick(right, all, 4);
    return AR9.Q("dc:" + x.c, bigq(x.c) + q(T("كم نقطة في هذا الحرف وأين؟")), p.arr.map((t) => T(t)), p.ans, { optsCls: "txt" });
  };

  // ---- بطاقات التعلّم
  const letterCard = (x) => AR9.card(`<div class="bigc ar">${x.c}</div><div class="nm">${AR9.A(x.n)} ${AR9.LT(x.nt)}</div>
      ${AR9.pickL(x.s) ? `<div class="snd2">${K.esc(AR9.pickL(x.s))}</div>` : ""}
      <div class="word"><span class="emo">${x.w.e}</span>${AR9.A(x.w.a)} ${AR9.LT(x.w.t)} ${AR9.ML(AR9.pickL(x.w))}</div>`, "l" + x.i);
  const posLbl = { start: "في أول الكلمة", mid: "في وسط الكلمة", end: "في آخر الكلمة" };
  // بطاقة الحرف: ثلاث كلمات بصورة، والحرف ملوَّن داخل كل كلمة (أول الكلمة، وسطها، آخرها)
  const wordCard = (x) => AR9.card(`<div class="exhead"><span class="bigc2 ar hl">${x.c}</span><span class="nm">${AR9.A(x.n)} ${AR9.LT(x.nt)}</span></div>
      <div class="exrow">${x.ex.map((e) => `<div class="ex"><span class="emo exe">${e.e}</span><div class="exw">${AR9.mark(e.a, x.c, e.pos)}</div>
        <div>${AR9.LT(e.t)} ${AR9.ML(AR9.pickL(e))}</div><small class="exp"><span class="ar hl">${x.c}</span> ${T(posLbl[e.pos])}</small></div>`).join("")}</div>`, "lw" + x.i);
  const formsCard = (x) => {
    const lab = (k, t) => `<div><span class="ar">${x.f[k]}</span><small>${T(t)}</small></div>`;
    return AR9.card(`<div class="nm">${AR9.A(x.n)} ${AR9.LT(x.nt)}</div><div class="forms">${lab("iso", "منفصل")}${x.j ? lab("ini", "أول") + lab("mid", "وسط") : ""}${lab("fin", "آخر")}</div>
      ${x.j ? "" : `<p>${T("هذا الحرف لا يتصل بما بعده")}</p>`}`, "l" + x.i);
  };
  const nonJoinCards = () => {
    const ex = [["وَرْد", "", "rose", "rose"], ["دَرْس", "dars", "lesson", "leçon"], ["أَرْز", "arz", "rice", "riz"]];
    return [
      AR9.card(`<h2>${T("حروف لا تتصل بما بعدها")}</h2><div class="bigc ar" style="font-size:12vh">ا د ذ ر ز و</div><p>${T("هذه الحروف الستة تتصل بالحرف الذي قبلها فقط، ولا تتصل بالحرف الذي بعدها، فيبقى بعدها فراغ صغير.")}</p>`),
      AR9.card(`<h2>${T("أمثلة")}</h2><div class="forms">${ex.map((e) => `<div><span class="ar" style="font-size:9vh">${AR9.V(e[0])}</span><small>${K.lang === "fr" ? e[3] : e[2]}</small></div>`).join("")}</div>
        <p>${T("لاحظ أن الحرف الأخير من الحروف الستة يقطع الاتصال، ثم تبدأ الكلمة من جديد.")}</p>`),
    ];
  };
  const groupCards = () => AR9.groups.filter((g) => g.length > 1).map((g) => AR9.card(
    `<h2>${T("حروف متشابهة الشكل: تختلف بالنقاط")}</h2><div class="forms">${g.map((c) => { const x = AR9.byChar[c]; return `<div><span class="ar">${c}</span><small>${T(dotText(x.d))}</small></div>`; }).join("")}</div>`));


  // ---- أصوات متقاربة (تمييز السمع بين أزواج يخلطها غير الناطقين). لا تقييم نطق: اختيار الحرف الصحيح من كلمتين متقاربتين
  const PAIRS = [["س", "ص", "heavy"], ["ت", "ط", "heavy"], ["د", "ض", "heavy"], ["ذ", "ظ", "heavy"], ["ك", "ق", "back"], ["ه", "ح", "rough"]];
  const pairHint = { heavy: "أيّ حرف صوته ثقيل وعميق (الفم ممتلئ)؟", back: "أيّ حرف يخرج من أقصى الحلق؟", rough: "أيّ حرف صوته أخشن، يحتكّ في وسط الحلق؟" };
    const pairCard = (p) => { const a = AR9.byChar[p[0]], b = AR9.byChar[p[1]];
    const col = (x) => `<div class="ex"><span class="bigc2 ar hl">${x.c}</span><div>${AR9.A(x.n)} ${AR9.LT(x.nt)}</div><div class="snd2">${K.esc(AR9.pickL(x.s))}</div>
      <span class="emo exe">${x.ex[0].e}</span><div class="exw">${AR9.mark(x.ex[0].a, x.c, "start")}</div>${AR9.LT(x.ex[0].t)}</div>`;
    return AR9.card(`<div class="pairc"><h2>${T(pairHint[p[2]])}</h2><div class="exrow">${col(a)}${col(b)}</div></div>`, "l" + b.i); };
  const pairHeavy = () => { const p = PAIRS[(Math.random() * PAIRS.length) | 0], opts = K.shuffle([p[0], p[1]]);
    return AR9.Q("pq:" + p.join(""), q(T(pairHint[p[2]])) + `<div class="word">${AR9.A(p[0])} / ${AR9.A(p[1])}</div>`, opts.map((c) => AR9.A(c)), opts.indexOf(p[1]), { aid: "l" + AR9.byChar[p[1]].i }); };
  const pairWord = () => { const p = PAIRS[(Math.random() * PAIRS.length) | 0], c = p[(Math.random() * 2) | 0], x = AR9.byChar[c], opts = K.shuffle([p[0], p[1]]);
    return AR9.Q("pw:" + c, `<span class="emo">${x.ex[0].e}</span><div class="word">${AR9.A(x.ex[0].a)} ${AR9.LT(x.ex[0].t)}</div>` + q(T("بأيّ حرف تبدأ هذه الكلمة؟")), opts.map((y) => AR9.A(y)), opts.indexOf(c)); };

  const pickMk = (fns) => (n) => AR9.mix(fns, n);
  AR9.sec[1] = [
    { id: "names", ic: "🔤", ti: "أسماء الحروف", learn: () => Ls.map(letterCard), quiz: pickMk([nameOf, letterOf, nameOf, letterOf, soundOf]) },
    { id: "words", ic: "🖼️", ti: "الحرف والكلمة", learn: () => Ls.map(wordCard), quiz: pickMk([wordInitial, posQ, letterWord, posQ]) },
    { id: "forms", ic: "✍️", ti: "شكل الحرف في الكلمة", learn: () => Ls.map(formsCard), quiz: pickMk([formToIso, whichForm]) },
    { id: "nojoin", ic: "✂️", ti: "حروف لا تتصل", learn: nonJoinCards, quiz: pickMk([nonJoin, joins]) },
    { id: "dots", ic: "🔎", ti: "الحروف المتشابهة والنقاط", learn: groupCards, quiz: pickMk([dotsQ, dotsOf, dotsQ]) },
    { id: "pairs", ic: "👂", ti: "أصوات متقاربة", learn: () => PAIRS.map(pairCard), quiz: pickMk([pairHeavy, pairWord, pairWord]) },
    { id: "test", ic: "🏁", ti: "اختبار المستوى 1", test: () => AR9.mix([nameOf, letterOf, soundOf, wordInitial, posQ, formToIso, whichForm, nonJoin, joins, dotsQ, dotsOf, letterWord, pairWord, pairHeavy], 10) },
  ];
})();
