// السيرة النبوية (البند 154) — الدفعة 1: قسم «ما قبل البعثة».
// الأمانة العلمية: كل نص تاريخي في seerah-data.js منقول كما هو من «السيرة النبوية لابن هشام» (dev/build_data.py)، ومعه الجزء والصفحة.
// لا نص هنا من عندنا إلا واجهة التطبيق. أسئلة الاختبار تُولَّد آلياً من عناوين الكتاب ونصّه ولا تحمل معلومة من خارجه.
// النجمة: واحدة لكل قسم بمفتاح ثابت، عند اجتياز الاختبار (5 من 8).
(() => {
  "use strict";
  const D = window.SEERAH;
  const PASS = 5, QN = 8, CHUNK = 520;
  const save = K.store("seerah", { passed: {} });
  const NAMES = { pre: "ما قبل البعثة", mecca: "العصر المكي", medina: "الهجرة والعصر المدني", death: "الوفاة" };
  const ICONS = { pre: "🕌", mecca: "⛰️", medina: "🌴", death: "🌙" };
  const secById = (id) => D.sections.find((s) => s.id === id);
  const key = (id) => "السيرة:" + NAMES[id];
  const esc = K.esc;
  const bare = (h) => h.replace(/^\(/, "").replace(/\)$/, "").trim();   // عرض فقط: إزالة القوسين حول عنوان المحقق
  const loc = (s) => (s.vol === s.vol_to && s.page === s.page_to ? K.t("ج{v} ص{p}", { v: s.vol, p: s.page })
    : K.t("ج{v} ص{p}–{p2}", { v: s.vol, p: s.page, p2: s.page_to }));
  const srcLine = (e) => `${K.t("المصدر: ابن هشام، السيرة النبوية")}، ${loc(e.source)}`;
  const ar = (html) => `<span lang="ar" dir="rtl">${html}</span>`;

  // الانتقال بين اللغات: ?lang= (تفضيل الواجهة فقط؛ التقدم يبقى مستقلاً عن اللغة)
  const LP = "seerah-lang";
  try {
    const want = localStorage.getItem(LP), has = new URLSearchParams(location.search).get("lang");
    if (want && !has && want !== K.lang) { const u = new URL(location.href); u.searchParams.set("lang", want); location.replace(u.href); return; }
  } catch {}
  const nextLang = () => { const o = ["ar", "en", "fr"]; const n = o[(o.indexOf(K.lang) + 1) % 3];
    try { localStorage.setItem(LP, n); } catch {}
    const u = new URL(location.href); u.searchParams.set("lang", n); location.href = u.href; };

  function home() {
    K.begin();
    const cards = Object.keys(NAMES).map((id) => {
      const s = secById(id), on = !!s && s.events.length;
      const done = save.passed[id];
      return `<button class="sec f ${on ? "" : "off"} ${done ? "done" : ""}" ${K.act("s" + id, () => on && K.show(secMenu, id))}>
        <span class="ic">${ICONS[id]}</span><span class="nm">${K.t(NAMES[id])}</span>
        <span class="st">${on ? (done ? K.t("✅ أُنجز") : K.t("⭐ نجمة للاختبار")) : K.t("قريباً")}</span></button>`;
    }).join("");
    K.paint(`<div class="top"><span></span><div class="ttl"><span class="emo">📖</span> ${K.t("السيرة النبوية")}</div>
        <button class="btn f" ${K.act("lang", nextLang)}>🌐 ${K.t("اللغة")}: ${K.lang.toUpperCase()}</button></div>
      <div class="note">${K.t("تطبيق تعليمي ولا يغني عن أهل العلم. النصوص منقولة كما هي من كتاب «السيرة النبوية» لابن هشام، وتبقى بالعربية.")}</div>
      <div class="secs">${cards}<button class="sec f" ${K.act("src", () => K.show(sources))}><span class="ic">📚</span><span class="nm">${K.t("المصادر")}</span></button></div>
      ${K.HELP}`, "spre");
  }

  function sources() {
    K.begin();
    const b = D.books["ibn-hisham"];
    K.paint(`<div class="top">${K.backBtn()}<span></span><span class="pill">${K.t("المصادر")}</span></div>
      <div class="about"><p><b>${K.t("الكتاب")}:</b> ${ar(esc(b.title))}</p><p><b>${K.t("المؤلف")}:</b> ${ar(esc(b.author))}</p>
        <p><b>${K.t("الطبعة")}:</b> ${ar(esc(b.edition))}</p><p><b>${K.t("النسخة الرقمية")}:</b> ${ar(esc(b.digital))}</p>
        <p>${K.t("الموضع بحسب علامات النسخة الرقمية وقد يختلف عن الطبعة الورقية بصفحة.")}</p>
        <p>${K.t("العناوين التي بين قوسين وضعها محققو الطبعة لا ابن هشام.")}</p>
        <p>${K.t("الصلاة والسلام على النبي ﷺ والترضّي عن الصحابة كما وردت في النص.")}</p>
        ${K.lang !== "ar" ? `<p>${K.t("واجهة التطبيق مترجمة وتحتاج مراجعة ناطق؛ النصوص المنقولة لم تُترجم.")}</p>` : ""}</div>
      ${K.HELP}`, "back");
  }

  function secMenu(id) {
    K.begin();
    K.paint(`<div class="top">${K.backBtn()}<span></span><span class="pill">${K.t(NAMES[id])}</span></div>
      <div class="menu">
        <button class="btn f big" ${K.act("read", () => K.show(list, id, 0))}><span class="emo">📖</span> ${K.t("اقرأ")}</button>
        <button class="btn f big go" ${K.act("test", () => K.show(quiz, id))}><span class="emo">📝</span> ${K.t("اختبار القسم")}<small>${K.t("انجح بـ {n} من {total} لتأخذ ⭐", { n: PASS, total: QN })}</small></button>
      </div>${K.HELP}`, "read");
  }

  const PER = 7;
  function list(id, p) {
    K.begin();
    const ev = secById(id).events, pages = Math.ceil(ev.length / PER);
    const rows = ev.slice(p * PER, p * PER + PER).map((e, i) =>
      `<button class="btn f" ${K.act("e" + i, () => K.show(read, id, p * PER + i, 0))}>${ar(esc(bare(e.heading)))}<small>${loc(e.source)}</small></button>`).join("");
    K.paint(`<div class="top">${K.backBtn()}<span class="pill">${p + 1} / ${pages}</span><span class="pill">${K.t(NAMES[id])}</span></div>
      <div class="list">${rows}</div>
      <div class="nav">${p > 0 ? `<button class="btn f" ${K.act("pv", () => K.replace(list, id, p - 1))}>${K.t("السابق")}</button>` : ""}
        ${p + 1 < pages ? `<button class="btn f go" ${K.act("nx", () => K.replace(list, id, p + 1))}>${K.t("التالي")} ${K.arrow()}</button>` : ""}</div>
      ${K.HELP}`, "e0");
  }

  // تقسيم العرض فقط (لا تغيير في النص): فقرات متتالية حتى CHUNK حرفاً، والفقرة الطويلة تُقطع عند مسافة
  function pagesOf(paras) {
    const out = []; let cur = [], n = 0;
    const flush = () => { if (cur.length) out.push(cur); cur = []; n = 0; };
    for (let t of paras) {
      while (t.length > CHUNK) { let c = t.lastIndexOf(" ", CHUNK); if (c < CHUNK / 2) c = CHUNK; if (n) flush(); cur.push(t.slice(0, c)); n = CHUNK; flush(); t = t.slice(c).trim(); }
      if (n + t.length > CHUNK) flush();
      cur.push(t); n += t.length;
    }
    flush();
    return out;
  }
  function read(id, i, pg) {
    K.begin();
    const ev = secById(id).events, e = ev[i], pages = pagesOf(e.text);
    K.paint(`<div class="top">${K.backBtn()}<span class="pill">${pg + 1} / ${pages.length}</span><span class="pill">${i + 1} / ${ev.length}</span></div>
      <div class="read" lang="ar" dir="rtl"><div class="hd">${esc(bare(e.heading))}<span class="tag">${K.t(e.by === "editor" ? "عنوان وضعه المحقق" : "عنوان من الكتاب")}</span></div>
        ${pages[pg].map((t) => `<p>${esc(t)}</p>`).join("")}</div>
      <div class="src">${srcLine(e)}</div>
      <div class="nav">
        ${pg > 0 ? `<button class="btn f" ${K.act("pp", () => K.replace(read, id, i, pg - 1))}>${K.t("→ الصفحة السابقة")}</button>` : (i > 0 ? `<button class="btn f" ${K.act("pe", () => K.replace(read, id, i - 1, 0))}>${K.t("السابق")}</button>` : "")}
        ${pg + 1 < pages.length ? `<button class="btn f go" ${K.act("np", () => K.replace(read, id, i, pg + 1))}>${K.t("الصفحة التالية ←")}</button>`
          : (i + 1 < ev.length ? `<button class="btn f go" ${K.act("ne", () => K.replace(read, id, i + 1, 0))}>${K.t("التالي")} ${K.arrow()}</button>` : "")}
      </div>${K.HELP}`, pg + 1 < pages.length ? "np" : "ne");
  }

  // ---- الاختبار: أسئلة مولَّدة آلياً من عناوين الكتاب ونصوصه فقط
  const words = (s) => s.split(/\s+/).filter(Boolean);
  const snippet = (e) => { const t = e.text.join(" "); if (t.length <= 190) return t; let c = t.lastIndexOf(" ", 190); return t.slice(0, c > 100 ? c : 190) + " …"; };
  function makeQuestions(id) {
    const ev = secById(id).events;
    const rich = ev.filter((e) => e.text.join(" ").length >= 140);
    const qs = [];
    for (const e of K.shuffle(rich).slice(0, QN / 2)) {
      const others = K.shuffle(ev.filter((x) => x.heading !== e.heading && x.id !== e.id)).slice(0, 3);
      const opts = K.shuffle([e, ...others]);
      qs.push({ kind: "A", prompt: `<div>${K.t("أيّ عنوان في الكتاب يناسب هذا المقطع؟")}</div><div lang="ar" dir="rtl">«${esc(snippet(e))}»</div>`,
        opts: opts.map((x) => ar(esc(bare(x.heading)))), answer: opts.indexOf(e), e });
    }
    const idx = new Map(ev.map((e, i) => [e.id, i]));
    let tries = 0;
    while (qs.length < QN && tries++ < 200) {
      const [a, b] = K.shuffle(ev).slice(0, 2);
      if (a.heading === b.heading) continue;
      const pa = a.source.vol * 10000 + a.source.page, pb = b.source.vol * 10000 + b.source.page;
      if (Math.abs(pa - pb) < 3) continue;
      const first = idx.get(a.id) < idx.get(b.id) ? a : b;
      const opts = K.shuffle([a, b]);
      qs.push({ kind: "B", prompt: `<div>${K.t("أيّ الخبرين جاء أولاً في سيرة ابن هشام؟")}</div>`, opts: opts.map((x) => ar(esc(bare(x.heading)))),
        answer: opts.indexOf(first), e: first, both: [a, b] });
    }
    return K.shuffle(qs);
  }
  function quiz(id) {
    const qs = makeQuestions(id); let q = 0, score = 0;
    const results = [];
    ask();
    function ask() {
      K.begin();
      const Q = qs[q]; let wrong = false, locked = false;
      const dots = qs.map((_, k) => `<i class="${k < q ? (results[k] ? "ok" : "") : k === q ? "now" : ""}"></i>`).join("");
      const choose = (j, el) => {
        if (locked || el.dataset.dead) return;
        const cheer = document.querySelector(".cheer");
        const line = document.querySelector(".srcline");
        if (j === Q.answer) {
          locked = true; el.classList.add("ok"); if (!wrong) score++; results[q] = !wrong;
          K.sfx.ok(); K.confetti(10);
          if (cheer) cheer.textContent = K.t("صحيح! ✅");
          if (line) line.textContent = Q.kind === "A" ? srcLine(Q.e) : Q.both.map((x) => bare(x.heading) + " — " + loc(x.source)).join("  |  ");
          K.later(() => { q++; if (q < qs.length) { K.top().focus = null; ask(); } else finish(); }, 2600);
        } else {
          wrong = true; el.classList.add("bad"); el.dataset.dead = "1"; K.sfx.bad();
          if (cheer) cheer.textContent = K.t("حاول مرة أخرى 💪");
        }
      };
      K.paint(`<div class="top">${K.backBtn()}<div class="dots">${dots}</div><span class="pill">${q + 1} / ${qs.length}</span></div>
        <div class="q">${Q.prompt}</div>
        <div class="qopts">${Q.opts.map((h, j) => `<button class="opt f" ${K.act("o" + j, (el) => choose(j, el))}>${h}</button>`).join("")}</div>
        <div class="cheer"></div><div class="srcline" lang="ar" dir="rtl"></div>${K.HELP}`, "o0");
    }
    function finish() {
      const pass = score >= PASS;
      const s = K.starsFor(score, qs.length);
      const extra = pass ? "" : `<div class="sub">${K.t("تحتاج {n} من {total} لتأخذ النجمة. راجع «اقرأ» وحاول مرة أخرى 💪", { n: PASS, total: QN })}</div>`;
      if (pass) save.passed[id] = true, save.save();
      K.replace(K.resultScreen, { s: pass ? s : 1, score, total: qs.length, extra, again: () => K.replace(quiz, id), title: K.t(NAMES[id]), key: key(id), learn: false, msg: pass ? undefined : K.t("جيد! لنحاول مرة أخرى 💪") });
      if (pass) K.lessonDone(NAMES[id], key(id)).then((n) => K.lessonBadge(n));
    }
  }
  K.start(home);
})();
