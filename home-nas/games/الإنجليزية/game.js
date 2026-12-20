// الإنجليزية — تعلّم الإنجليزية من الصفر لطفل يتكلم العربية (بطاقات، صور، توصيل، ترتيب، إكمال، اختبار نهاية القسم)
// النطق يُكتب بحروف عربية تحت كل كلمة، ولا صوت آلي من السيرفر: زر 🔊 يستعمل صوتاً إنجليزياً في المتصفح إن وُجد، وإلا يُضيء سطر النطق.
// النجوم: نجمة واحدة لكل قسم (مفتاح ثابت «قسم:<id>») من «اختبار القسم» فقط وبنتيجة جيدة؛ بقية التمارين للتدريب بلا نجوم.
(() => {
  "use strict";
  const save = K.store("en", { best: {} });
  // البند 129: واجهة التطبيق وتعليماته بلغة الشخص؛ كلمات اللغة المتعلَّمة ومعانيها العربية ونطقها تبقى كما هي
  K.strings({
    en: {
      "بطاقات التعلّم": "Learning cards", "اختر الصورة": "Pick the picture", "ما اسمها؟": "What is it?", "ما معناها؟": "What does it mean?",
      "كيف نقولها؟": "How do we say it?", "وصّل": "Match", "رتّب الحروف": "Put the letters in order", "رتّب الجملة": "Put the words in order",
      "أكمل الفراغ": "Fill the gap", "اختر الردّ": "Pick the reply", "اختبار القسم": "Section test",
      "نتعلّم الإنجليزية خطوة خطوة": "Learning English step by step",
      "عنصراً": "items", "عناصر": "items",
      "ابدأ ببطاقات التعلّم، ثم جرّب التمارين، وفي النهاية «اختبار القسم» يعطيك نجمة ⭐": "Start with the learning cards, then try the exercises. The «Section test» at the end earns you a star ⭐",
      "→ السابق": "← Previous", "اسمع": "Listen", "تم ✓": "Done ✓", "التالي ←": "Next →",
      "وصّل كل كلمة بما يناسبها": "Match each word with its pair", "↩ تراجع": "↩ Undo",
      "تحتاج 60% لتأخذ النجمة، حاول مرة أخرى 💪": "You need 60% to earn the star. Try again 💪",
      "النجمة من اختبار نهاية القسم (60% فأكثر)": "The star comes from the end-of-section test (60% or more)",
      "لم تُنجَز": "Not done yet", "نجمة القسم": "Section star", "⭐ أخذتَ نجمة هذا القسم": "⭐ You earned this section's star",
      "لم تأخذ نجمة هذا القسم بعد": "You haven't earned this section's star yet",
      "GOOD2": ["Well done! 👏", "Great! 🌟", "Excellent! 🎉", "Correct! ✅"],
    },
    fr: {
      "بطاقات التعلّم": "Cartes d'apprentissage", "اختر الصورة": "Choisis l'image", "ما اسمها؟": "Comment ça s'appelle ?", "ما معناها؟": "Que veut dire ce mot ?",
      "كيف نقولها؟": "Comment le dit-on ?", "وصّل": "Relie", "رتّب الحروف": "Remets les lettres dans l'ordre", "رتّب الجملة": "Remets les mots dans l'ordre",
      "أكمل الفراغ": "Complète la phrase", "اختر الردّ": "Choisis la réponse", "اختبار القسم": "Test de la section",
      "نتعلّم الإنجليزية خطوة خطوة": "Apprendre l'anglais pas à pas",
      "عنصراً": "éléments", "عناصر": "éléments",
      "ابدأ ببطاقات التعلّم، ثم جرّب التمارين، وفي النهاية «اختبار القسم» يعطيك نجمة ⭐": "Commence par les cartes, puis essaie les exercices. Le « Test de la section » à la fin te donne une étoile ⭐",
      "→ السابق": "← Précédent", "اسمع": "Écouter", "تم ✓": "Terminé ✓", "التالي ←": "Suivant →",
      "وصّل كل كلمة بما يناسبها": "Relie chaque mot à son pendant", "↩ تراجع": "↩ Annuler",
      "تحتاج 60% لتأخذ النجمة، حاول مرة أخرى 💪": "Il faut 60 % pour gagner l'étoile. Réessaie 💪",
      "النجمة من اختبار نهاية القسم (60% فأكثر)": "L'étoile vient du test de fin de section (60 % ou plus)",
      "لم تُنجَز": "Pas encore fait", "نجمة القسم": "Étoile de la section", "⭐ أخذتَ نجمة هذا القسم": "⭐ Tu as gagné l'étoile de cette section",
      "لم تأخذ نجمة هذا القسم بعد": "Tu n'as pas encore l'étoile de cette section",
      "GOOD2": ["Bravo ! 👏", "Super ! 🌟", "Excellent ! 🎉", "Correct ! ✅"],
    },
  });
  const tn = (t) => (K.lang === "ar" ? t.name : t.en);   // اسم القسم: بالعربية، وبغيرها اسمه الإنجليزي
  const T = window.EN_TOPICS || [];
  const esc = K.esc;
  const PRACTICE = "__practice";
  const secKey = (t) => "قسم:" + t.id;
  // البند 141: «أخذ النجمة» = أنهى اختبار القسم بـ60% فأكثر (best يُحفظ لكل شخص في السيرفر؛ 1 = رسب، 2–3 = نجح)
  const earned = (t) => (save.best[t.id] || 0) >= 2;
  const starMark = (t) => (earned(t) ? `<span class="emo">⭐</span>` : `<small class="nostar">${K.t("لم تُنجَز")}</small>`);

  // نجمة القسم تُعطى فقط عند إنهاء «اختبار القسم» بنتيجة 60% فأكثر؛ والتدريب لا يعطي نجوماً أبداً
  const rs = K.resultScreen;
  K.resultScreen = (r) => {
    if (r.key === PRACTICE) return rs({ ...r, learn: false });
    if (/^قسم:/.test(r.key || "") && r.s < 2) return rs({ ...r, s: 0, learn: false, msg: K.t("تحتاج 60% لتأخذ النجمة، حاول مرة أخرى 💪") });
    return rs(r);
  };

  const toks = (it) => it.en.split(/\s+/);
  const isSent = (it) => toks(it).length >= 3;
  const isWord = (it) => /^[A-Za-z]{3,9}$/.test(it.en);
  const hasPics = (t) => t.pics !== false && t.items.every((i) => i.e || i.c);
  const pic = (w, big) => (w.c ? `<span class="dot${big ? " big" : ""}" style="background:${w.c}"></span>`
    : /^\d+$/.test(w.e) ? `<span class="digit">${w.e}</span>` : `<span class="emo">${w.e}</span>`);
  const same = (a, b) => a.en === b.en;
  const sayText = (w) => w.ex || w.en;
  const speak = (w) => {
    const p = K.app.querySelector(".pron");
    if (p) { p.classList.remove("glow"); void p.offsetWidth; p.classList.add("glow"); }
    K.play([], sayText(w), "en");
  };
  const enHtml = (w) => `<span class="enw" dir="ltr">${esc(w.en)}</span>`;
  const arHtml = (w) => `<span class="arw">${esc(w.ar)}</span>`;
  const meaning = (w) => `<div class="meaning" hidden><b dir="ltr">${esc(w.en)}</b> = ${esc(w.ar)}</div>`;
  const reveal = (app) => { app.querySelectorAll(".meaning").forEach((e) => (e.hidden = false)); };
  const pron = (w) => (w.p ? `<div class="pron" dir="rtl">${esc(w.p)}</div>` : "");

  // ---------------------------------------------------------------- الأسئلة
  const clean = (s) => s.replace(/[.,?!]/g, "");
  function fillQ(t, it) {
    const ts = toks(it);
    const ix = K.shuffle(ts.map((_, i) => i)).find((i) => /[A-Za-z]{3,}/.test(ts[i])) ?? ts.length - 1;
    const ans = clean(ts[ix]);
    const bag = new Set();
    t.items.forEach((o) => toks(o).forEach((w) => { const c = clean(w); if (c.length > 1 && c.toLowerCase() !== ans.toLowerCase() && !ts.map((x) => clean(x).toLowerCase()).includes(c.toLowerCase())) bag.add(c); }));
    const wrong = K.shuffle([...bag]).slice(0, 2);
    const opts = K.shuffle([ans, ...wrong]);
    const sentence = ts.map((w, i) => (i === ix ? `<span class="blank">_____</span>${/[.,?!]$/.test(w) ? w.slice(-1) : ""}` : esc(w))).join(" ");
    return { pcls: "col", prompt: `<div class="q" dir="ltr">${sentence}</div><div class="arq">${esc(it.ar)}</div>${pron(it)}`,
      opts: opts.map((o) => `<span class="enw" dir="ltr">${esc(o)}</span>`), optsCls: "txt", answer: opts.indexOf(ans), sayOk: () => speak(it), say: null };
  }
  function replyQ(t, it) {
    const opts = K.options(it, t.items.filter((x) => x.q), 3, same);
    return { pcls: "col", prompt: `<div class="q" dir="ltr">${esc(it.q)}</div><div class="arq">${esc(it.qa)}</div>`,
      opts: opts.map(enHtml), optsCls: "wide", answer: opts.indexOf(it), reveal, sayOk: () => speak(it) };
  }
  // نوع السؤال: toPic (الكلمة ← الصورة)، toEn (الصورة ← الكلمة)، toAr (الكلمة ← المعنى)، fromAr (المعنى ← الكلمة)، fill، reply
  function question(t, kind, it) {
    const pool = t.items, long = isSent(it);
    if (kind === "fill") return fillQ(t, it);
    if (kind === "reply") { const q = replyQ(t, it); q.prompt += meaning(it); return q; }
    if (kind === "toPic") {
      const opts = K.options(it, pool, 4, same);
      return { prompt: `<div class="col"><div class="wbig" dir="ltr">${esc(it.en)}</div>${pron(it)}${meaning(it)}</div>`, opts: opts.map((o) => pic(o)), optsCls: "pics", answer: opts.indexOf(it), reveal, sayOk: () => speak(it), say: () => speak(it) };
    }
    if (kind === "toEn") {
      const opts = K.options(it, pool, 3, same);
      return { prompt: `<div class="col"><div class="pic">${pic(it, true)}</div>${meaning(it)}</div>`, opts: opts.map(enHtml), optsCls: "txt", answer: opts.indexOf(it), reveal, sayOk: () => speak(it) };
    }
    if (kind === "toAr") {
      const opts = K.options(it, pool, 3, same);
      return { prompt: `<div class="col">${it.q ? `<div class="arq" dir="ltr">${esc(it.q)}</div>` : ""}<div class="${long ? "wmid" : "wbig"}" dir="ltr">${esc(it.en)}</div>${pron(it)}</div>`,
        opts: opts.map(arHtml), optsCls: long ? "wide" : "txt", answer: opts.indexOf(it), sayOk: () => speak(it), say: () => speak(it) };
    }
    const opts = K.options(it, pool, 3, same);   // fromAr
    return { prompt: `<div class="col"><div class="wmid arbig">${esc(it.ar)}</div>${meaning(it)}</div>`, opts: opts.map(enHtml), optsCls: long ? "wide" : "txt", answer: opts.indexOf(it), reveal, sayOk: () => speak(it) };
  }
  const kindsFor = (t, it) => {
    const k = ["toAr", "fromAr"];
    if (hasPics(t)) k.push("toPic", "toEn");
    if (isSent(it) && t.id !== "alphabet") k.push("fill");
    if (it.q) k.push("reply");
    return k;
  };

  // ---------------------------------------------------------------- التمارين
  // id، العنوان، الإنجليزي، الرمز، ما يلزم لظهوره، كيف يُفتح
  const MODES = [
    { id: "cards", title: "بطاقات التعلّم", en: "Learn", icon: "🃏", ok: () => true },
    { id: "toPic", title: "اختر الصورة", en: "Pick the picture", icon: "🖼️", ok: (t) => hasPics(t), kind: "toPic" },
    { id: "toEn", title: "ما اسمها؟", en: "What is it?", icon: "💬", ok: (t) => hasPics(t), kind: "toEn" },
    { id: "toAr", title: "ما معناها؟", en: "Meaning", icon: "🤔", ok: () => true, kind: "toAr" },
    { id: "fromAr", title: "كيف نقولها؟", en: "Say it", icon: "🗣️", ok: () => true, kind: "fromAr" },
    { id: "match", title: "وصّل", en: "Match", icon: "🔗", ok: () => true },
    { id: "spell", title: "رتّب الحروف", en: "Spell it", icon: "🔡", ok: (t) => t.items.filter(isWord).length >= 5 },
    { id: "order", title: "رتّب الجملة", en: "Word order", icon: "🧩", ok: (t) => t.items.filter(isSent).length >= 5 },
    { id: "fill", title: "أكمل الفراغ", en: "Fill the gap", icon: "✏️", ok: (t) => t.id !== "alphabet" && t.items.filter(isSent).length >= 5, kind: "fill" },
    { id: "reply", title: "اختر الردّ", en: "Reply", icon: "💭", ok: (t) => t.items.filter((x) => x.q).length >= 4, kind: "reply" },
    { id: "test", title: "اختبار القسم", en: "Section test", icon: "🏆", ok: () => true },
  ];
  const modesOf = (t) => MODES.filter((m) => m.ok(t));

  function quizOf(t, m) {
    return {
      title: `${tn(t)} · ${K.t(m.title)}`, key: PRACTICE,
      make() {
        const pool = t.items.filter((it) => (m.kind === "fill" ? isSent(it) : m.kind === "reply" ? it.q : true));
        return K.shuffle(pool).slice(0, 8).map((it) => question(t, m.kind, it));
      },
    };
  }
  function testOf(t) {
    return {
      title: tn(t), key: secKey(t), delay: 1500,
      make() {
        return K.shuffle(t.items).slice(0, 10).map((it) => question(t, K.pick(kindsFor(t, it)), it));
      },
      done(score, s) { save.best[t.id] = Math.max(save.best[t.id] || 0, s); save.save(); },
    };
  }

  // ---------------------------------------------------------------- الشاشات
  function homeScreen() {
    K.begin();
    const cards = T.map((t, i) => `
      <button class="mode f" style="background:${t.bg}" ${K.act("t" + i, () => K.show(topicScreen, i))}>
        <span class="big emo">${t.icon}</span><b>${tn(t)}</b><small dir="ltr">${K.lang === "ar" ? t.en : ""}</small><span class="st">${starMark(t)}</span></button>`).join("");
    K.paint(`
      <div class="title"><span class="mascot emo">🇬🇧</span><div><h1 dir="ltr">English</h1><div class="sub">${K.t("نتعلّم الإنجليزية خطوة خطوة")}</div></div></div>
      <div class="modes sm6">${cards}</div>
      ${K.HELP}`, "t0");
  }

  function topicScreen(ti) {
    K.begin();
    const t = T[ti];
    const cards = modesOf(t).map((m) => `
      <button class="mode f" style="background:${t.bg}" ${K.act(m.id, () => open(ti, m))}>
        <span class="big emo">${m.icon}</span><b>${K.t(m.title)}</b><small dir="ltr">${K.lang === "ar" ? m.en : ""}</small>${m.id === "test" ? `<span class="st">${starMark(t)}</span>` : ""}</button>`).join("");
    K.paint(`
      <div class="top">${K.backBtn()}<h2><span class="emo">${t.icon}</span> ${tn(t)}${K.lang === "ar" ? ` · <span dir="ltr">${t.en}</span>` : ""}</h2><span class="pill">${t.items.length} ${K.t(t.items.length > 10 ? "عنصراً" : "عناصر")}</span></div>
      <div class="modes sm4">${cards}</div>
      <div class="starnote${earned(t) ? " got" : ""}">${K.t("النجمة من اختبار نهاية القسم (60% فأكثر)")} · ${K.t(earned(t) ? "⭐ أخذتَ نجمة هذا القسم" : "لم تأخذ نجمة هذا القسم بعد")}</div>
      <div class="sub tip">${K.t("ابدأ ببطاقات التعلّم، ثم جرّب التمارين، وفي النهاية «اختبار القسم» يعطيك نجمة ⭐")}</div>
      ${K.HELP}`, "cards");
  }
  function open(ti, m) {
    const t = T[ti];
    if (m.id === "cards") K.show(cardsScreen, ti, 0);
    else if (m.id === "match") K.show(matchScreen, ti);
    else if (m.id === "spell" || m.id === "order") K.show(buildScreen, ti, m.id);
    else if (m.id === "test") K.show(K.quizScreen, testOf(t));
    else K.show(K.quizScreen, quizOf(t, m));
  }

  function cardsScreen(ti, i) {
    K.begin();
    const t = T[ti], it = t.items[i], n = t.items.length;
    const last = i === n - 1;
    const p = it.e || it.c ? `<div class="cpic">${pic(it, true)}</div>` : "";
    K.paint(`
      <div class="top">${K.backBtn()}<span></span><span class="pill">${i + 1} / ${n}</span></div>
      <div class="card">
        ${it.q ? `<div class="cq"><span dir="ltr">${esc(it.q)}</span><small>${esc(it.qa)}</small></div><div class="arrow">⬇</div>` : ""}
        ${p}
        <div class="cen" dir="ltr">${esc(it.en)}</div>
        ${pron(it)}
        <div class="car">${esc(it.ar)}</div>
      </div>
      <div class="nav">
        ${i > 0 ? `<button class="btn f" ${K.act("prev", () => K.replace(cardsScreen, ti, i - 1))}>${K.t("→ السابق")}</button>` : ""}
        <button class="btn f" ${K.act("say", () => speak(it))}><span class="emo">🔊</span> ${K.t("اسمع")}</button>
        ${last ? `<button class="btn f go" ${K.act("next", K.back)}>${K.t("تم ✓")}</button>` : `<button class="btn f go" ${K.act("next", () => K.replace(cardsScreen, ti, i + 1))}>${K.t("التالي ←")}</button>`}
      </div>
      ${K.HELP}`, "next");
  }

  // مطابقة: كلمات إنجليزية ↔ صور (أو المعنى بالعربية)
  function matchScreen(ti) {
    const t = T[ti], withPics = hasPics(t);
    const set = K.shuffle(t.items).slice(0, 6);
    const Ls = K.shuffle(set), Rs = K.shuffle(set);
    let sel = null, mistakes = 0;
    const done = new Set();
    const draw = (bad) => {
      K.begin();
      const side = (arr, s) => arr.map((it, i) => {
        const k = s + i, st = done.has(it) ? " ok" : sel && sel.side === s && sel.it === it ? " pick" : bad && bad.includes(k) ? " bad" : "";
        const body = s === "l" ? `<span class="enw" dir="ltr">${esc(it.en)}</span>` : withPics ? pic(it) : arHtml(it);
        return `<button class="m f${st}${s === "r" && withPics ? " mpic" : ""}" ${K.act(k, () => tap(s, it, k))}>${body}</button>`;
      }).join("");
      K.paint(`
        <div class="top">${K.backBtn()}<h2>${K.t("وصّل كل كلمة بما يناسبها")}</h2><span class="pill">${done.size} / ${set.length}</span></div>
        <div class="mcols"><div class="mcol">${side(Ls, "l")}</div><div class="mcol">${side(Rs, "r")}</div></div>
        ${K.HELP}`, "l0");
    };
    const tap = (s, it, k) => {
      if (done.has(it)) return;
      if (!sel || sel.side === s) { sel = { side: s, it, k }; K.sfx.tick(); K.top().focus = k; return draw(); }
      if (sel.it === it) {
        done.add(it); K.sfx.ok(); K.confetti(6); sel = null; K.top().focus = k; draw();
        if (done.size === set.length) K.later(() => K.replace(K.resultScreen, { s: K.starsFor(Math.max(0, set.length - mistakes), set.length), score: Math.max(0, set.length - mistakes), total: set.length, title: `${tn(t)} · ${K.t("وصّل")}`, key: PRACTICE, again: () => K.replace(matchScreen, ti) }), 900);
      } else {
        mistakes++; K.sfx.bad(); const bad = [sel.k, k]; sel = null; K.top().focus = k; draw(bad);
      }
    };
    draw();
  }

  // ترتيب حروف كلمة (spell) أو كلمات جملة (order)
  function buildScreen(ti, mode) {
    const t = T[ti], spell = mode === "spell";
    const rounds = K.shuffle(t.items.filter(spell ? isWord : isSent)).slice(0, 6);
    let r = 0, score = 0;
    const title = `${tn(t)} · ${K.t(spell ? "رتّب الحروف" : "رتّب الجملة")}`;
    const round = () => {
      const it = rounds[r];
      const target = spell ? it.en.toLowerCase().split("") : toks(it);
      const join = (a) => a.join(spell ? "" : " ");
      let order = target.map((_, i) => i);
      for (let g = 0; g < 8; g++) { order = K.shuffle(order); if (join(order.map((i) => target[i])) !== join(target)) break; }
      let picked = [], wrong = false, locked = false;
      const draw = () => {
        K.begin();
        const free = order.filter((i) => !picked.includes(i));
        const slots = target.map((_, i) => `<span class="slot${picked[i] != null ? " full" : ""}">${picked[i] != null ? esc(target[picked[i]]) : ""}</span>`).join("");
        const tiles = free.map((i) => `<button class="tl f" ${K.act("t" + i, () => pick(i))}>${esc(target[i])}</button>`).join("");
        const head = it.e || it.c ? `<div class="pic">${pic(it, true)}</div>` : "";
        K.top().focus = free.length ? "t" + free[0] : "undo";
        K.paint(`
          <div class="top">${K.backBtn()}<span class="dots">${rounds.map((_, k) => `<i class="${k < r ? "ok" : k === r ? "now" : ""}"></i>`).join("")}</span>
            <button class="btn f" ${K.act("say", () => speak(it))}><span class="emo">🔊</span></button><span class="pill">${r + 1} / ${rounds.length}</span></div>
          <div class="prompt col">${head}<div class="wmid arbig">${esc(it.ar)}</div>${pron(it)}</div>
          <div class="slots" dir="ltr">${slots}</div>
          <div class="tiles" dir="ltr">${tiles}</div>
          <div class="nav"><button class="btn f" ${K.act("undo", () => { if (!locked && picked.length) { picked.pop(); draw(); } })}>${K.t("↩ تراجع")}</button></div>
          <div class="cheer"></div>
          ${K.HELP}`, "undo");
      };
      const pick = (i) => {
        if (locked) return;
        picked.push(i);
        K.sfx.tick();
        draw();
        if (picked.length < target.length) return;
        locked = true;
        const slotsEl = () => K.app.querySelectorAll(".slot");
        const cheer = K.app.querySelector(".cheer");
        if (join(picked.map((x) => target[x])) === join(target)) {
          slotsEl().forEach((e) => e.classList.add("good"));
          if (!wrong) score++;
          K.sfx.ok(); K.confetti(10); cheer.textContent = K.lang === "ar" ? K.pick(["أحسنت! 👏", "رائع! 🌟", "ممتاز! 🎉", "صحيح! ✅"]) : K.pick(K.t("GOOD2"));
          speak(it);
          K.later(() => { r++; if (r < rounds.length) round(); else K.replace(K.resultScreen, { s: K.starsFor(score, rounds.length), score, total: rounds.length, title, key: PRACTICE, again: () => K.replace(buildScreen, ti, mode) }); }, 1500);
        } else {
          wrong = true;
          slotsEl().forEach((e) => e.classList.add("bad"));
          K.sfx.bad(); cheer.textContent = K.t("حاول مرة أخرى 💪");
          K.later(() => { picked = []; locked = false; draw(); }, 900);
        }
      };
      draw();
    };
    round();
  }

  K.start(homeScreen);
})();
