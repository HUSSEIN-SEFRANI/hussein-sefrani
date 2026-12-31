// منهاج اللغة العربية — المحرك المشترك: خريطة المستويات، الدروس، التمارين، اختبار تحديد المستوى، مراجعة الأخطاء، القاموس، الإعدادات.
// المبادئ التعليمية: دروس قصيرة متدرجة من السهل إلى الصعب، تمارين متنوعة، ما أُخطئ فيه يُعاد في آخر التمرين ويدخل «المراجعة»
// بتكرار متباعد (صندوق 0→3)، شريط تقدّم، سلسلة أيام متتالية. المحتوى المتعلَّم عربي مشكول؛ الشرح بلغة الشخص.
(function () {
  const AR9 = (window.AR9 = window.AR9 || {});
  // ---------------------------------------------------------------- لغة الواجهة (التركية والهولندية تعرضان الإنجليزية)
  const rawLang = (() => {
    let l = null;
    const ok = (x) => { x = String(x || "").toLowerCase().slice(0, 2); return ["ar", "en", "fr", "tr", "nl"].includes(x) ? x : null; };
    try { l = ok(new URLSearchParams(location.search).get("lang")); } catch {}
    try { if (!l && window.parent !== window) l = ok(window.parent.FORCE_LANG); } catch {}
    try { if (!l) l = ok(localStorage.getItem("lang")); } catch {}
    return l || "ar";
  })();
  K.lang = rawLang === "tr" || rawLang === "nl" ? "en" : rawLang;
  K.dir = K.lang === "ar" ? "rtl" : "ltr";
  document.documentElement.lang = K.lang; document.documentElement.dir = K.dir;
  document.body.classList.add("l-" + K.lang);
  K.HELP = `<div class="help">${K.t("<b>الأسهم</b> للتنقل · <b>Enter</b> أو <b>✕</b> للاختيار · <b>Backspace</b> أو <b>○</b> للرجوع · <b>PS</b> للخروج من اللعبة")}</div>`;
  const T = (k, v) => K.t(k, v);
  const esc = K.esc;
  AR9.T = T;
  const helpHtml = () => `<div class="help">${K.t("<b>الأسهم</b> للتنقل · <b>Enter</b> أو <b>✕</b> للاختيار · <b>Backspace</b> أو <b>○</b> للرجوع · <b>PS</b> للخروج من اللعبة")}</div>`;
  // اللغة الأم للمتعلم (تُختار عند أول تشغيل وتُحفظ لكل شخص): كل الشرح والكلمات المساعدة بها
  const applyLang = (l) => {
    K.lang = l; K.dir = l === "ar" ? "rtl" : "ltr";
    document.documentElement.lang = l; document.documentElement.dir = K.dir;
    ["ar", "en", "fr"].forEach((x) => document.body.classList.toggle("l-" + x, x === l));
    K.HELP = helpHtml();
  };

  // ---------------------------------------------------------------- الإعدادات والتقدّم (يُحفظ في السيرفر لكل شخص)
  const urlLang = (() => { try { return new URLSearchParams(location.search).get("lang"); } catch { return null; } })();
  const S = (AR9.S = K.store("curriculum", { v: 1, nl: "", set: { tashkeel: true, latin: true, meaning: true, digits: "west", lock: "free", timer: 10 }, done: {}, wrong: {}, start: 0, placed: false, skipped: false, streak: 0, last: "", days: 0 }));
  S.set = Object.assign({ tashkeel: true, latin: true, meaning: true, digits: "west", lock: "free", timer: 10 }, S.set || {});
  S.done = S.done || {}; S.wrong = S.wrong || {};
  if (!urlLang && ["ar", "en", "fr"].includes(S.nl)) applyLang(S.nl);
  const today = () => new Date().toISOString().slice(0, 10);
  const touchStreak = () => {   // سلسلة الأيام المتتالية: تُحسب عند أول إجابة في اليوم
    const t = today();
    if (S.last === t) return;
    const y = new Date(Date.now() - 864e5).toISOString().slice(0, 10);
    S.streak = S.last === y ? (S.streak || 0) + 1 : 1; S.last = t; S.days = (S.days || 0) + 1; S.save();
  };

  // ---------------------------------------------------------------- مساعدات العرض
  const TASH = /[\u064B-\u065F\u0670]/g;
  const V = (s) => (S.set.tashkeel ? s : String(s).replace(TASH, ""));
  const A = (s, cls = "") => `<span class="ar ${cls}">${esc(V(s))}</span>`;
  const Nm = (n) => (S.set.digits === "east" ? String(n).replace(/\d/g, (d) => "٠١٢٣٤٥٦٧٨٩"[d]) : String(n));
  const LT = (t) => (S.set.latin && t ? `<span class="lt">${esc(t)}</span>` : "");
  const ML = (t) => (S.set.meaning && t ? `<span class="ml">${esc(t)}</span>` : "");
  const pickL = (o) => (K.lang === "ar" ? "" : o ? o[K.lang] || o.en || "" : "");
  Object.assign(AR9, { V, A, Nm, LT, ML, pickL });

  // ---------------------------------------------------------------- تسجيل صوتي اختياري (audio/index.json: { "المعرّف": "ملف.mp3" })
  let AUD = {};
  fetch("audio/index.json").then((r) => (r.ok ? r.json() : {})).then((j) => { AUD = j && typeof j === "object" ? j : {}; }).catch(() => {});
  AR9.hasAudio = (id) => !!(id && AUD[id]);
  AR9.play = (id) => { try { if (AUD[id]) { K.stopSound(); const a = new Audio("audio/" + AUD[id]); a.play().catch(() => {}); } } catch {} };
  const audioBtn = (id) => (AR9.hasAudio(id) ? `<button class="btn f snd" ${K.act("aud", () => AR9.play(id))}><span class="emo">🔊</span></button>` : "");
  AR9.audioBtn = audioBtn;
  // المحتوى الإسلامي (البند 120): الشهور الهجرية والشعر الإسلامي تُخفى لمن أطفأ الخيار
  AR9.islamic = true;
  fetch("/api/tv/settings", { credentials: "same-origin" }).then((r) => (r.ok ? r.json() : null)).then((j) => { const s = j && (j.settings || j); if (s && s.islamic === false) AR9.islamic = false; }).catch(() => {});

  // ---------------------------------------------------------------- المستويات (تسعة، مرتبطة بصفوف المناهج المدرسية العربية)
  const LV = [
    { n: 1, ic: "🔤", ti: "الحروف وأشكالها", gr: "الصف 1" },
    { n: 2, ic: "🗣️", ti: "الحركات والمدود والنطق", gr: "الصفان 1–2" },
    { n: 3, ic: "📖", ti: "القراءة الأولى", gr: "الصفان 2–3" },
    { n: 4, ic: "🧺", ti: "المفردات والجمل البسيطة", gr: "الصفان 3–4" },
    { n: 5, ic: "💬", ti: "الجمل والأساليب", gr: "الصفوف 4–6" },
    { n: 6, ic: "🧩", ti: "القواعد", gr: "الصفوف 5–8" },
    { n: 7, ic: "✏️", ti: "الإعراب", gr: "الصفوف 8–10" },
    { n: 8, ic: "📜", ti: "الأدب والبلاغة والشعر", gr: "الصفوف 10–12" },
    { n: 9, ic: "🏆", ti: "الإتقان", gr: "كل الصفوف" },
    { n: 10, ic: "🗺️", ti: "اللهجات في الدول العربية", gr: "قسم خاص" },   // ليس من المستويات التسعة
  ];
  AR9.sec = AR9.sec || {};   // AR9.sec[مستوى] = [{ id, ic, ti, learn(), quiz(), test() }]
  const secs = (n) => (AR9.sec[n] || []).filter((x) => !(x.islamic && !AR9.islamic) && !(x.hold && !AR9.poetryOn));
  const secKey = (n, s) => "مستوى" + n + ":" + s.id;
  const levelDone = (n) => secs(n).filter((s) => S.done[secKey(n, s)]).length;
  const totalSecs = () => LV.reduce((a, l) => a + secs(l.n).length, 0);
  const doneAll = () => LV.reduce((a, l) => a + levelDone(l.n), 0);
  AR9.sectionCount = totalSecs;

  // ---------------------------------------------------------------- اختيار اللغة الأم (أول تشغيل)
  function langScreen() {
    K.begin();
    const card = (l, flag, name, line) => `<button class="mode f" ${K.act("nl-" + l, () => { applyLang(l); S.nl = l; S.save(); K.replace(homeScreen); })}><span class="big emo">${flag}</span><b>${name}</b><small>${line}</small></button>`;
    K.paint(`<div class="top"><span></span><h2 class="ttl" dir="ltr">Choose your language · اختر لغتك · Choisissez votre langue</h2><span></span></div>
      <div class="sub" dir="ltr">Explanations and helper words will appear in your language · Les explications et les mots d'aide seront dans votre langue</div>
      <div class="modes">${card("fr", "🇫🇷", "Français", "Je parle français")}${card("en", "🇬🇧", "English", "I speak English")}${card("ar", "📚", "العربية", "أتكلم العربية")}</div>${helpHtml()}`, "nl-" + (["fr", "en", "ar"].includes(K.lang) ? K.lang : "en"));
  }

  // ---------------------------------------------------------------- الخريطة الرئيسية
  function homeScreen() {
    K.begin();
    const rev = Object.keys(S.wrong).length;
    const banner = !S.placed && !S.skipped
      ? `<div class="banner"><b>${T("أهلاً بك! هل تريد معرفة مستواك أولاً؟")}</b>
          <div class="nav"><button class="btn f go" ${K.act("pl", () => K.show(placementIntro))}>🎯 ${T("اختبار تحديد المستوى")}</button>
          <button class="btn f" ${K.act("skip", () => { S.skipped = true; S.save(); K.replace(homeScreen); })}>${T("ابدأ من المستوى 1")}</button></div></div>` : "";
    const tiles = LV.map((l) => {
      const n = secs(l.n).length, d = levelDone(l.n), ready = n > 0;
      const rec = S.placed && S.start === l.n;
      return `<button class="lv f ${ready ? "" : "soon"} ${rec ? "rec" : ""} ${l.n === 10 ? "dia" : ""}" ${K.act("lv" + l.n, () => openLevel(l.n))}>
        <span class="emo big">${l.ic}</span><b>${Nm(l.n)} · ${T(l.ti)}</b><small>${T(l.gr)}</small>
        <span class="bar"><i style="width:${n ? Math.round((d / n) * 100) : 0}%"></i></span>
        <small>${ready ? `${Nm(d)} / ${Nm(n)} ⭐` : T("قريباً")}</small>${rec ? `<em>${T("مستواك")}</em>` : ""}</button>`;
    }).join("");
    K.paint(`
      <div class="top"><h2 class="ttl">${T("منهاج اللغة العربية")}</h2>
        <span class="pill">🔥 ${Nm(S.streak || 0)} ${T("يوم")}</span></div>
      ${banner}
      ${wotd()}
      <div class="lvgrid">${tiles}
      </div>
      <div class="mini">
        <button class="btn f" ${K.act("pl2", () => K.show(placementIntro))}>🎯 ${T("تحديد المستوى")}</button>
        <button class="btn f" ${K.act("rv", () => K.show(reviewScreen))}>🔁 ${T("مراجعة الأخطاء")} (${Nm(rev)})</button>
        <button class="btn f" ${K.act("dc", () => K.show(dictScreen))}>📚 ${T("القاموس")}</button>
        <button class="btn f" ${K.act("st", () => K.show(settingsScreen))}>⚙️ ${T("العرض")}</button></div>
      ${K.HELP}`, !S.placed && !S.skipped ? "pl" : "lv" + (S.start || 1));
  }

  // كلمة اليوم: كلمة من القاموس تتغير كل يوم (بحسب التاريخ)
  function wotd() {
    const ws = AR9.words; if (!ws.length) return "";
    const d = Math.floor(Date.now() / 864e5), w = ws[d % ws.length];
    return `<div class="wotd"><b>📅 ${T("كلمة اليوم")}</b> <span class="emo">${w.e || ""}</span> ${A(w.a)} ${LT(w.t)} ${ML(pickL(w))}</div>`;
  }
  function openLevel(n) {
    if (!secs(n).length) return;
    if (n === 10) return K.show(levelScreen, n);
    const hi = S.start || 1, prev = n > 1 ? levelDone(n - 1) : 1;
    if (S.set.lock === "soft" && n > hi && !prev && n > 1) return K.show(lockScreen, n);
    K.show(levelScreen, n);
  }
  function lockScreen(n) {
    K.begin();
    K.paint(`<div class="top">${K.backBtn()}<span></span><span></span></div><div class="note c"><h2>🔒 ${T("هذا المستوى أبعد من مستواك الحالي")}</h2>
      <p>${T("يمكنك فتحه رغم ذلك، أو اختبار مستواك أولاً.")}</p></div>
      <div class="nav"><button class="btn f go" ${K.act("go", () => K.replace(levelScreen, n))}>${T("افتحه رغم ذلك")}</button>
      <button class="btn f" ${K.act("pl", () => K.replace(placementIntro))}>🎯 ${T("اختبار تحديد المستوى")}</button></div>${K.HELP}`, "go");
  }

  function levelScreen(n) {
    K.begin();
    const L = LV[n - 1];
    const rows = secs(n).map((s) => `<button class="row f ${S.done[secKey(n, s)] ? "ok" : ""}" ${K.act("s" + s.id, () => K.show(sectionScreen, n, s.id))}>
      <span class="emo">${s.ic}</span><b>${T(s.ti)}</b><span class="st2">${S.done[secKey(n, s)] ? "⭐" : "☆"}</span></button>`).join("");
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl">${L.ic} ${Nm(n)} · ${T(L.ti)}</h2><span class="pill">${T(L.gr)}</span></div>
      <div class="rows ${secs(n).length > 6 ? "two" : ""}">${rows}</div>
      ${n === 9 ? `<div class="nav"><button class="btn f" ${K.act("cert", () => K.show(certScreen))}>🎓 ${T("شهادة التقدّم")}</button></div>` : ""}${K.HELP}`, "s" + (secs(n).find((s) => !S.done[secKey(n, s)]) || secs(n)[0]).id);
  }

  // شهادة التقدّم (للطباعة من متصفح الكمبيوتر): ملخص ما أُنجز
  function certScreen() {
    K.begin();
    const lv = LV.filter((l) => l.n <= 9), done = doneAll(), all = totalSecs(), fin = !!S.done["مستوى9:final"];
    const rows = lv.map((l) => `<div class="cr"><span class="emo">${l.ic}</span> ${Nm(l.n)} · ${esc(T(l.ti))} <b>${Nm(levelDone(l.n))} / ${Nm(secs(l.n).length)} ⭐</b></div>`).join("");
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl">🎓 ${T("شهادة التقدّم")}</h2><button class="btn f" ${K.act("pr", () => window.print())}>🖨️ ${T("طباعة")}</button></div>
      <div class="cert"><h1>${T("منهاج اللغة العربية")}</h1><p class="csub">${fin ? T("أتممتَ اختبار الإتقان 🎉") : T("تقدّمك حتى الآن")}</p><div class="crs">${rows}</div>
      <p class="ctot">${T("المجموع")}: <b>${Nm(done)} / ${Nm(all)} ⭐</b> · ${new Date().toISOString().slice(0, 10)}</p></div>${K.HELP}`, "pr");
  }

  function sectionScreen(n, id) {
    K.begin();
    const s = secs(n).find((x) => x.id === id), key = secKey(n, s);
    if (s.story) {
      const b2 = (k, ic, label, fn, cls) => `<button class="mode f ${cls}" ${K.act(k, fn)}><span class="big emo">${ic}</span><b>${label}</b></button>`;
      return K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl">${s.ic} ${T(s.ti)}</h2><span class="pill">${S.done[key] ? "⭐" : "☆"}</span></div>
        <div class="modes sm">${b2("read", "📖", T("اقرأ النص"), () => K.show(storyScreen, n, id, false), "bl")}${b2("test", "⭐", T("الأسئلة العشرة"), () => K.show(quizScreen, storyQuiz(s, key)), "or")}</div>
        <div class="sub">${T("اقرأ النص كاملاً ثم أجب عن عشرة أسئلة. اجتز بنسبة 60% لتنال نجمة القسم.")}</div>${K.HELP}`, "read");
    }
    const btn = (k, ic, label, fn, cls = "") => `<button class="mode f ${cls}" ${K.act(k, fn)}><span class="big emo">${ic}</span><b>${label}</b></button>`;
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl">${s.ic} ${T(s.ti)}</h2><span class="pill">${S.done[key] ? "⭐" : "☆"}</span></div>
      <div class="modes sm">
        ${s.learn ? btn("learn", "📖", T("تعلّم"), () => K.show(cardsScreen, { cards: s.learn(), title: T(s.ti), i: 0, then: () => K.back() }), "bl") : ""}
        ${s.quiz ? btn("prac", "🎯", T("تمرين"), () => K.show(quizScreen, { make: () => s.quiz(8), title: T(s.ti), star: false }), "gr") : ""}
        ${btn("test", "⭐", T("اختبار القسم"), () => K.show(quizScreen, { make: () => (s.test || s.quiz)(8), title: T(s.ti), star: true, key, sec: key }), "or")}
      </div><div class="sub">${T("اجتز الاختبار بنسبة 60% أو أكثر لتنال نجمة القسم")}</div>${K.HELP}`, s.learn ? "learn" : "test");
  }

  // ---------------------------------------------------------------- قراءة نص كامل ثم أسئلة (قصة)
  const tr3 = (o) => (K.lang === "ar" ? "" : o[K.lang] || o.en || "");
  function storyScreen(n, id, showGloss) {
    K.begin();
    const sec = secs(n).find((x) => x.id === id), st = sec.story, key = secKey(n, sec);
    const gloss = showGloss ? `<div class="gloss">${st.gloss.map((g) => `<div><span class="ar">${esc(V(g.a))}</span> ${LT(g.t)} <span class="ml2">${esc(tr3(g))}</span></div>`).join("")}</div>` : "";
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl">📖 ${T(st.title)}</h2><button class="btn f" ${K.act("gl", () => K.replace(storyScreen, n, id, !showGloss))}>💡 ${T("الكلمات المساعدة")}</button></div>
      <div class="story">${gloss || st.paras.map((p) => `<p class="ar">${esc(V(p))}</p>`).join("")}</div>
      <div class="nav"><button class="btn f go" ${K.act("q", () => K.replace(quizScreen, storyQuiz(sec, key)))}>${T("ابدأ الأسئلة العشرة")} ${K.arrow()}</button></div>${K.HELP}`, "q");
  }
  const storyQuiz = (sec, key) => ({ slow: true, title: T(sec.ti), star: true, key, sec: key, noRetry: false, optsCls: "wide", peek: sec.story,
    make: () => sec.story.qs.map((x, i) => { const idx = K.shuffle(x.o.map((_, j) => j));
      return AR9.Q("st:" + sec.id + i, `<div class="stq"><div class="ar">${esc(V(x.a))}</div>${S.set.meaning && K.lang !== "ar" ? `<small>${esc(tr3(x))}</small>` : ""}</div>`,
        idx.map((j) => `<span class="ar">${esc(V(x.o[j].a))}</span>${S.set.meaning && K.lang !== "ar" ? `<small>${esc(tr3(x.o[j]))}</small>` : ""}`), idx.indexOf(x.k), { optsCls: "wide" }); }) });

  // ---------------------------------------------------------------- بطاقات التعلّم
  function cardsScreen(o) {
    K.begin();
    const c = o.cards[o.i], last = o.i === o.cards.length - 1;
    const go = (d) => () => { if (d > 0 && last) return o.then(); K.replace(cardsScreen, { ...o, i: Math.max(0, o.i + d) }); };
    K.paint(`<div class="top">${K.backBtn()}<span class="pill">${esc(o.title)}</span><span class="pill">${Nm(o.i + 1)} / ${Nm(o.cards.length)}</span></div>
      <div class="pbar"><i style="width:${Math.round(((o.i + 1) / o.cards.length) * 100)}%"></i></div>
      <div class="card">${c.html}</div>
      <div class="nav">${o.i > 0 ? `<button class="btn f" ${K.act("prev", go(-1))}>${K.lang === "ar" ? "→" : "←"} ${T("السابق")}</button>` : ""}
        ${audioBtn(c.aid)}
        <button class="btn f go" ${K.act("next", go(1))}>${last ? T("أنهيت التعلّم ✓") : T("التالي") + " " + K.arrow()}</button></div>${K.HELP}`, "next");
  }

  // ---------------------------------------------------------------- محرك التمارين (يعيد الخطأ في آخر التمرين ويحفظه للمراجعة)
  const noteWrong = (Q) => {
    if (!Q.sig || Q.noReview) return;
    const k = Q.sig;
    if (!S.wrong[k] && Object.keys(S.wrong).length >= 60) delete S.wrong[Object.keys(S.wrong)[0]];
    S.wrong[k] = { p: Q.prompt, o: Q.opts, a: Q.answer, c: 0, oc: Q.optsCls || "" };
    S.save();
  };
  const noteRight = (Q, first) => {
    const w = Q.sig && S.wrong[Q.sig];
    if (w && first && Q.review) { w.c = (w.c || 0) + 1; if (w.c >= 3) delete S.wrong[Q.sig]; S.save(); }
  };
  function quizScreen(o) {
    o.qs = o.qs || o.make();
    AR9.cur = o;   // للاختبارات الآلية
    const qs = o.qs.slice(); let q = 0, score = 0, curT = 0; const total = qs.length, firstTry = [];
    ask();
    function ask() {
      K.begin(); clearInterval(curT);
      const Q = qs[q]; let wrong = false, locked = false;
      // مؤقّت الإجابة (إعداد «العرض»؛ 0 = بلا مؤقّت): الأسئلة الطويلة (نص وشعر) تأخذ ضعفين ونصفاً
      const limit = S.set.timer ? Math.round(S.set.timer * ((o.slow || Q.slow) ? 2.5 : 1) * 1000) : 0;
      const prog = Math.round((q / Math.max(1, qs.length)) * 100);
      const choose = (j, el) => {
        if (locked || el.dataset.dead) return;
        const cheer = K.app.querySelector(".cheer");
        touchStreak();
        if (j === Q.answer) {
          locked = true; clearInterval(curT); el.classList.add("ok");
          if (!Q.retry) { if (!wrong) score++; firstTry.push(!wrong); }
          noteRight(Q, !wrong);
          K.sfx.ok(); K.confetti(8);
          cheer.textContent = T(K.pick(["أحسنت! 👏", "رائع! 🌟", "ممتاز! 🎉", "صحيح! ✅"]));
          if (Q.expl) cheer.insertAdjacentHTML("afterend", `<div class="expl">${Q.expl}</div>`);
          K.later(() => { q++; if (q < qs.length) { K.top().focus = null; ask(); } else finish(); }, o.delay || (Q.expl ? 2600 : 1400));
        } else {
          if (!wrong) { wrong = true; noteWrong(Q); if (!Q.retry && !o.noRetry) qs.push({ ...Q, retry: true, review: false }); }
          el.classList.add("bad"); el.dataset.dead = "1";
          K.sfx.bad(); cheer.textContent = T("حاول مرة أخرى 💪");
        }
      };
      K.paint(`
        <div class="top">${K.backBtn()}<div class="pbar w"><i style="width:${prog}%"></i></div>${o.peek ? `<button class="btn f" ${K.act("peek", () => { const old = K.app.querySelector(".peekov"); if (old) return old.remove(); K.app.querySelector(".screen").insertAdjacentHTML("beforeend", `<div class="peekov story">${o.peek.paras.map((p) => `<p class="ar">${esc(V(p))}</p>`).join("")}</div>`); })}>📖</button>` : ""}${Q.aid ? audioBtn(Q.aid) : ""}<span class="pill">${Nm(q + 1)} / ${Nm(qs.length)}</span></div>
        ${limit ? `<div class="tbar"><i style="width:100%"></i></div>` : ""}
        <div class="prompt ${Q.pcls || ""}">${Q.prompt}</div>
        <div class="opts ${Q.optsCls || o.optsCls || ""}">${Q.opts.map((h, j) => `<button class="opt f" ${K.act("o" + j, (el) => choose(j, el))}>${h}</button>`).join("")}</div>
        <div class="cheer"></div>${K.HELP}`, "o0");
      if (limit) {
        let left = limit; const bar = K.app.querySelector(".tbar"), fill = bar.firstElementChild;
        curT = K.every(() => {
          if (locked) return clearInterval(curT);
          if (K.app.querySelector(".peekov")) return;   // أثناء عرض النص يتوقف العدّ
          left -= 100; fill.style.width = Math.max(0, (left / limit) * 100) + "%";
          if (left <= 3000) bar.classList.add("hot");
          if (left > 0) return;
          clearInterval(curT); locked = true;
          if (!wrong) { noteWrong(Q); if (!Q.retry && !o.noRetry) qs.push({ ...Q, retry: true, review: false }); }
          wrong = true;
          if (!Q.retry) firstTry.push(false);
          const right = K.app.querySelector(`[data-k=o${Q.answer}]`); if (right) right.classList.add("ok");
          K.sfx.bad(); K.app.querySelector(".cheer").textContent = T("انتهى الوقت ⏱️");
          K.later(() => { q++; if (q < qs.length) { K.top().focus = null; ask(); } else finish(); }, 1800);
        }, 100);
      }
    }
    function finish() {
      const pass = score >= total * 0.6;
      if (o.finish) return K.replace(() => o.finish(score, total, firstTry, o));
      const extra = o.star ? `<div class="sub">${pass ? "" : T("تحتاج 60% على الأقل لنيل النجمة. راجع القسم وحاول ثانية.")}</div>` : "";
      if (o.star && pass) { S.done[o.sec] = 1; S.save(); }
      // السيرفر يرفض نجمة ثانية من التطبيق نفسه خلال 20 ثانية من الأولى (حماية من التكرار)، فنؤخّر الطلب عند الحاجة بدل أن تضيع النجمة
      const earn = !!(o.star && pass);
      K.replace(K.resultScreen, { s: K.starsFor(score, total), score, total, extra, again: () => K.replace(quizScreen, { ...o, qs: null }),
        next: o.next, title: o.title, key: o.key, learn: false });
      if (earn) {
        const shown = K.top(), wait = AR9.earnDelay(Date.now(), AR9.lastEarn);
        K.later(() => { AR9.lastEarn = Date.now(); K.lessonDone(o.title || "", o.key).then((n) => { if (K.top() === shown) K.lessonBadge(n); }); }, wait);
      }
    }
  }
  AR9.earnDelay = (now, last) => (last ? Math.max(0, 21000 - (now - last)) : 0);   // 21 ثانية بعد آخر طلب نجمة
  AR9.quizScreen = quizScreen;

  // ---------------------------------------------------------------- مراجعة الأخطاء (تكرار متباعد: ثلاث إجابات صحيحة متتالية تُخرج البند)
  function reviewScreen() {
    const ks = Object.keys(S.wrong);
    if (!ks.length) {
      K.begin();
      return K.paint(`<div class="top">${K.backBtn()}<span></span><span></span></div><div class="note c"><h2>🎉 ${T("لا شيء للمراجعة")}</h2><p>${T("ما تخطئ فيه يظهر هنا لتعيده لاحقاً.")}</p></div>${K.HELP}`, "back");
    }
    K.replace(quizScreen, { title: T("مراجعة الأخطاء"), noRetry: true, star: false,
      make: () => K.shuffle(ks).slice(0, 10).map((k) => { const w = S.wrong[k]; return { prompt: w.p, opts: w.o, answer: w.a, optsCls: w.oc, sig: k, review: true }; }) });
  }

  // ---------------------------------------------------------------- القاموس (بالحرف الأول)
  AR9.words = AR9.words || [];   // { a, t, en, fr, e, lv }
  function dictScreen(st) {
    K.begin();
    st = st || { f: "", q: "", page: 0 };
    // تطبيع للبحث: بلا تشكيل، والهمزات ألف، والألف المقصورة ياء، والتاء المربوطة هاء، وحروف لاتينية صغيرة
    const nz = (s) => String(s).replace(TASH, "").replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه").toLowerCase().trim();
    const nq = nz(st.q || "");
    const hit = (w) => !nq || nz(w.a).includes(nq) || nz(w.t || "").includes(nq) || nz(w.en || "").includes(nq) || nz(w.fr || "").includes(nq);
    const seen = new Set();   // القاموس: كلمات وعبارات قصيرة (≤ 3 كلمات) بلا تكرار؛ الأبيات والجمل الطويلة لها أقسامها
    const all = AR9.words.filter((w) => w.a.trim().split(/\s+/).length <= 3 && (!st.f || nz(w.a)[0] === st.f) && hit(w) && !seen.has(nz(w.a) + "|" + (w.t || "")) && seen.add(nz(w.a) + "|" + (w.t || ""))).sort((a, b) => nz(a.a).localeCompare(nz(b.a), "ar"));
    const per = 8, pages = Math.max(1, Math.ceil(all.length / per)), pg = Math.min(st.page, pages - 1);
    const chips = ["", ...AR9.letters.map((x) => x.c)].map((c) => `<button class="chip f ${st.f === (c ? nz(c) : "") ? "on" : ""}" ${K.act("c" + (c || "all"), () => K.replace(dictScreen, { f: c ? nz(c) : "", fc: c, q: st.q, page: 0 }))}>${c ? A(c) : T("الكل")}</button>`).join("");
    const rows = all.slice(pg * per, pg * per + per).map((w) => `<div class="drow"><span class="emo">${w.e || "•"}</span><span class="dw">${A(w.a)}</span>${LT(w.t)}<span class="dm">${esc(pickL(w) || "")}</span></div>`).join("") || `<div class="sub">${T("لا كلمات بعد")}</div>`;
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl">📚 ${T("القاموس")}</h2><span class="pill">${Nm(all.length)}</span></div>
      <input class="dsearch f" data-k="sq" type="search" value="${esc(st.q || "")}" placeholder="🔍 ${esc(T("اكتب كلمة عربية أو نطقها أو معناها"))}" autocomplete="off" spellcheck="false">
      <div class="chips">${chips}</div><div class="dlist">${rows}</div>
      <div class="nav">${pg > 0 ? `<button class="btn f" ${K.act("pp", () => K.replace(dictScreen, { ...st, page: pg - 1 }))}>${T("السابق")}</button>` : ""}
      ${pg < pages - 1 ? `<button class="btn f" ${K.act("np", () => K.replace(dictScreen, { ...st, page: pg + 1 }))}>${T("التالي")}</button>` : ""}</div>${K.HELP}`, st.fc ? "c" + st.fc : "call");
    // حقل البحث: الضغط عليه (أو Enter بعد التنقل إليه) يبدأ الكتابة؛ الأسهم وEnter وEsc تُخرج منه، ولا يُعدّ Backspace رجوعاً أثناء الكتابة
    const inp = K.app.querySelector(".dsearch");
    K.act("sq", () => { inp.focus(); });
    let tm = 0;
    inp.addEventListener("input", () => { clearTimeout(tm); tm = setTimeout(() => { const v = inp.value; K.replace(dictScreen, { f: st.f, fc: st.fc, q: v, page: 0 }); const n = K.app.querySelector(".dsearch"); n.focus(); n.setSelectionRange(v.length, v.length); }, 250); });
    inp.addEventListener("keydown", (e) => {
      e.stopPropagation();
      if (e.key === "Enter" || e.key === "ArrowDown" || e.key === "Escape") { e.preventDefault(); inp.blur(); if (e.key === "ArrowDown") K.move("down"); }
      if (e.key === "ArrowUp") { e.preventDefault(); inp.blur(); K.move("up"); }
    });
  }

  // ---------------------------------------------------------------- الإعدادات
  function settingsScreen() {
    K.begin();
    const on = (b) => (b ? "✅ " + T("مفعّل") : "⬜ " + T("مطفأ"));
    const tog = (k, key) => () => { S.set[key] = !S.set[key]; S.save(); K.replace(settingsScreen); };
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl">⚙️ ${T("العرض")}</h2><span></span></div><div class="rows set">
      <button class="row f" ${K.act("t", tog("t", "tashkeel"))}><b>${T("التشكيل (الحركات)")}</b><span class="st2">${on(S.set.tashkeel)}</span></button>
      <button class="row f" ${K.act("l", tog("l", "latin"))}><b>${T("الكتابة اللاتينية للنطق")}</b><span class="st2">${on(S.set.latin)}</span></button>
      <button class="row f" ${K.act("m", tog("m", "meaning"))}><b>${T("إظهار المعنى بلغتي")}</b><span class="st2">${on(S.set.meaning)}</span></button>
      <button class="row f" ${K.act("nl", () => { const o = ["fr", "en", "ar"], l = o[(o.indexOf(K.lang) + 1) % 3]; applyLang(l); S.nl = l; S.save(); K.replace(settingsScreen); })}><b>${T("لغتي (للشرح والكلمات المساعدة)")}</b><span class="st2">${K.lang === "fr" ? "Français" : K.lang === "en" ? "English" : "العربية"}</span></button>
      <button class="row f" ${K.act("tm", () => { const o = [10, 20, 30, 0], i = o.indexOf(S.set.timer); S.set.timer = o[(i + 1) % o.length]; S.save(); K.replace(settingsScreen); })}><b>${T("مؤقّت الإجابة")}</b><span class="st2">${S.set.timer ? T("{n} ث", { n: Nm(S.set.timer) }) : T("بلا مؤقّت")}</span></button>
      <button class="row f" ${K.act("d", () => { S.set.digits = S.set.digits === "east" ? "west" : "east"; S.save(); K.replace(settingsScreen); })}><b>${T("الأرقام")}</b><span class="st2">${S.set.digits === "east" ? "٠١٢٣" : "0123"}</span></button>
      <button class="row f" ${K.act("k", () => { S.set.lock = S.set.lock === "soft" ? "free" : "soft"; S.save(); K.replace(settingsScreen); })}><b>${T("قفل المستويات")}</b><span class="st2">${S.set.lock === "soft" ? T("مرن") : T("حر")}</span></button>
    </div>${K.HELP}`, "t");
  }

  // ---------------------------------------------------------------- اختبار تحديد المستوى
  function placementIntro() {
    K.begin();
    K.paint(`<div class="top">${K.backBtn()}<span></span><span></span></div><div class="note c"><h2>🎯 ${T("اختبار تحديد المستوى")}</h2>
      <p>${T("20 سؤالاً من السهل إلى الصعب (نحو 3 دقائق). لا بأس إن لم تعرف الجواب: أجب بما تعرف فقط، ثم نقترح عليك مستوى البداية.")}</p>
      <p class="mut">${T("لا يُقيَّم النطق نفسه، بل التعرّف على الحروف والأصوات والمعاني.")}</p></div>
      <div class="nav"><button class="btn f go" ${K.act("go", () => K.replace(quizScreen, { title: T("اختبار تحديد المستوى"), noRetry: true, star: false, delay: 700, make: () => AR9.placement(), finish: placementResult }))}>${T("ابدأ")}</button></div>${K.HELP}`, "go");
  }
  function placementResult(score, total, firstTry, o) {
    const qs = o.qs.filter((x) => !x.retry); const per = {};
    qs.forEach((x, i) => { per[x.lv] = per[x.lv] || [0, 0]; per[x.lv][1]++; if (firstTry[i]) per[x.lv][0]++; });
    let start = 9;
    for (let l = 1; l <= 9; l++) if (per[l] && per[l][0] < per[l][1]) { start = l; break; }
    const avail = LV.filter((l) => l.n <= 9 && secs(l.n).length).map((l) => l.n);
    const use = avail.includes(start) ? start : Math.max(...avail.filter((n) => n <= start), avail[0] || 1);
    S.start = use; S.placed = true; S.save(); K.begin();
    K.paint(`<div class="top"><span></span><span></span><span></span></div><h1>${T("مستواك المقترح")}</h1>
      <div class="note c"><span class="emo big">${LV[use - 1].ic}</span><h2>${Nm(use)} · ${T(LV[use - 1].ti)}</h2><p>${T(LV[use - 1].gr)}</p>
      ${use !== start ? `<p class="mut">${T("مستواك الحقيقي أعلى من المتاح الآن، وسنضيف المستويات القادمة.")}</p>` : ""}
      <p>${T("أجبت {s} من {t} من أول محاولة", { s: Nm(score), t: Nm(total) })}</p></div>
      <div class="nav"><button class="btn f go" ${K.act("go", () => { K.home(); K.later(() => openLevel(use), 50); })}>${T("ابدأ من هنا")}</button>
      <button class="btn f" ${K.act("h", K.home)}>${T("القائمة")}</button></div>${K.HELP}`, "go");
  }

  // ---------------------------------------------------------------- أدوات بناء الأسئلة (للمستويات)
  // pick(right, pool, n, key): خيارات مبعثرة فيها الصحيح مرة واحدة، يرجع { arr, ans }
  AR9.pick = (right, pool, n = 4, key = (x) => x) => {
    const arr = K.options(right, pool, n, (a, b) => key(a) === key(b));
    return { arr, ans: arr.findIndex((x) => key(x) === key(right)) };
  };
  AR9.Q = (sig, prompt, opts, ans, extra = {}) => ({ sig, prompt, opts, answer: ans, ...extra });
  AR9.card = (html, aid) => ({ html, aid });
  AR9.mix = (makers, n) => {   // makers: دوال تعيد سؤالاً؛ يوزّعها بالتناوب بلا تكرار نفس السؤال
    const out = [], seen = new Set(); let tries = 0, i = 0;
    while (out.length < n && tries++ < n * 12) { const q = makers[i++ % makers.length](); if (q && !seen.has(q.sig)) { seen.add(q.sig); out.push(q); } }
    return out;
  };
  AR9.levels = LV;
  AR9.home = homeScreen;
  K.start(S.nl || urlLang ? homeScreen : langScreen);
  window.__ar9ready = true;
})();
