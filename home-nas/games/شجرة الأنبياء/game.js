// شجرة الأنبياء — الدفعة 1: ما ورد في القرآن فقط. كل نص هنا من data.js (مولَّد من نص القرآن)، ولا شيء مكتوب من الذاكرة.
// الأسئلة تُولَّد من البيانات نفسها. ما ليس في المصادر المضمّنة (القصص، الترتيب الزمني، الأنساب من التراث، الفهم غير الإسلامي) يُكتب «غير متوفر في المصادر».
(() => {
  "use strict";
  const T = window.TREE, P = T.prophets, byId = Object.fromEntries(P.map((p) => [p.id, p]));
  const ar = (n) => Number(n).toLocaleString("ar-EG");
  const sname = (s) => T.surahs[s];
  const vtext = (s, a) => T.verses[`${s}:${a}`];
  const ref = (s, a) => `${sname(s)} ${ar(a)}`;
  const SA = "عليه السلام";
  const NA = "غير متوفر في المصادر";
    const mark = (text, q) => { const i = q ? text.indexOf(q) : -1; return i < 0 ? text : `${text.slice(0, i)}<mark>${q}</mark>${text.slice(i + q.length)}`; };
  const COL = { adam: "#0f766e", nuh: "#2563eb", ibrahim: "#b45309", ismail: "#7c3aed", ishaq: "#be185d", yaqub: "#0e7490" };
  const WARN = "تطبيق تعليمي للتعريف، ولا يغني عن أهل العلم.";

  // ---------------------------------------------------------------- الرئيسية
  function homeScreen() {
    K.begin();
    K.paint(`
      <div class="title"><span class="mascot emo">🌳</span><h1>شجرة الأنبياء</h1></div>
      <div class="sub">الدفعة الأولى: ما ورد في القرآن الكريم عن ${ar(P.length)} من الأنبياء ${SA}</div>
      <div class="modes">
        <button class="mode f" style="background:linear-gradient(135deg,#0f766e,#065f46)" ${K.act("tree", () => K.show(treeScreen))}><span class="big emo">🌳</span><b>الشجرة</b><small>الصلات المذكورة في الآيات</small></button>
        <button class="mode f" style="background:linear-gradient(135deg,#1d4ed8,#1e3a8a)" ${K.act("list", () => K.show(listScreen))}><span class="big emo">📖</span><b>الأنبياء</b><small>مواضع الذكر والاختبار</small></button>
        <button class="mode f" style="background:linear-gradient(135deg,#64748b,#334155)" ${K.act("about", () => K.show(aboutScreen))}><span class="big emo">ℹ️</span><b>عن التطبيق</b><small>المصادر وما ليس فيه بعد</small></button>
      </div>
      <div class="warn">${WARN}</div>
      ${K.HELP}`, "tree");
  }

  // ---------------------------------------------------------------- قائمة الأنبياء
  function listScreen() {
    K.begin();
    K.paint(`
      <div class="top">${K.backBtn()}<h2>الأنبياء</h2><span class="pill">${ar(P.length)}</span></div>
      <div class="sub">الترتيب هنا للعرض فقط وليس ترتيباً زمنياً</div>
      <div class="grid" style="--cols:3">${P.map((p) => `
        <button class="tile pcard f" style="--c:${COL[p.id]}" ${K.act(p.id, () => K.show(prophetScreen, p.id))}>
          <b class="qr">${p.name}</b><small>${SA}</small><span class="st">${ar(p.all.length)} موضعاً</span>
        </button>`).join("")}</div>
      ${K.HELP}`, P[0].id);
  }

  // ---------------------------------------------------------------- الشجرة
  // مواضع العقد (٪ من الإطار). الخطوط لا تُرسم إلا لصلة تذكرها آية حرفياً (EDGES في data.js)؛ آدم ونوح بلا خط: لا آية في المصادر المضمّنة تصلهما بغيرهما.
  const POS = { adam: [12, 22], nuh: [12, 70], ibrahim: [52, 14], ismail: [32, 52], ishaq: [72, 52], yaqub: [72, 86] };
  function treeScreen() {
    K.begin();
    const node = (p) => `<button class="node f" style="--c:${COL[p.id]};left:${POS[p.id][0]}%;top:${POS[p.id][1]}%" ${K.act(p.id, () => K.show(prophetScreen, p.id))}><b class="qr">${p.name}</b></button>`;
    const lines = T.edges.map((e) => { const a = POS[e.from], b = POS[e.to];
      return `<line x1="${a[0]}" y1="${a[1] + 5}" x2="${b[0]}" y2="${b[1] - 5}" />`; }).join("");
    // خطّان من آية واحدة (مثل 14:39) يأخذان شارة واحدة تحت العقدة الأم؛ غير ذلك شارة في منتصف الخط
    const seen = {};
    const tags = T.edges.map((e, i) => { const k = e.s + ":" + e.a; if (seen[k]) return ""; seen[k] = 1;
      const a = POS[e.from], b = POS[e.to], same = T.edges.filter((x) => x.s === e.s && x.a === e.a && x.from === e.from).length > 1;
      const x = same ? a[0] : (a[0] + b[0]) / 2, y = same ? a[1] + 16 : (a[1] + b[1]) / 2;
      return `<button class="etag f" style="left:${x}%;top:${y}%" ${K.act("e" + i, () => K.show(edgeScreen, i))}>📖 ${ref(e.s, e.a)}</button>`; }).join("");
    K.paint(`
      <div class="top">${K.backBtn()}<h2>الشجرة</h2><span class="pill">🟢 من القرآن</span></div>
      <div class="treebox"><svg viewBox="0 0 100 100" preserveAspectRatio="none">${lines}</svg>${P.map(node).join("")}${tags}</div>
      <div class="sub2">الخط بين نبيّين يعني أن آية تذكر صلتهما، ويُفتح بالنقر على رقم الآية. آدم ونوح بلا خط لأن ${NA} المضمّنة تصلهما بغيرهما.</div>
      ${K.HELP}`, "ibrahim");
  }
  function edgeScreen(i) {
    K.begin();
    const e = T.edges[i], from = byId[e.from], to = byId[e.to];
    K.paint(`
      <div class="top">${K.backBtn()}<h2 class="qr">${from.name} ${SA} ↔ ${to.name} ${SA}</h2><span class="pill">🟢 قرآن</span></div>
      <div class="verse"><div class="qr ayah">${mark(vtext(e.s, e.a), e.q)}</div><div class="vref">سورة ${sname(e.s)}، الآية ${ar(e.a)}</div></div>
      ${e.ctx ? `<div class="verse small"><div class="qr ayah">${vtext(e.ctx[0], e.ctx[1])}</div><div class="vref">السياق: سورة ${sname(e.ctx[0])}، الآية ${ar(e.ctx[1])}</div></div>` : ""}
      <div class="note">الآية تذكر الاسمين في سياق واحد. ما يقوله المفسرون عن هذه الصلة ${NA} المضمّنة في هذه الدفعة.</div>
      ${K.HELP}`, "back");
  }

  // ---------------------------------------------------------------- نبي
  function prophetScreen(id) {
    K.begin();
    const p = byId[id];
    const card = (bg, icon, title, desc, fn) => `<button class="mode f" style="background:${bg}" ${K.act(title, fn)}><span class="big emo">${icon}</span><b>${title}</b><small>${desc}</small></button>`;
    K.paint(`
      <div class="top">${K.backBtn()}<h2 class="qr">${p.name} ${SA}</h2><span class="pill">${ar(p.all.length)} موضعاً</span></div>
      <div class="modes">
        ${card("linear-gradient(135deg,#10b981,#0f766e)", "📖", "مواضع الذكر", "كل آية ورد فيها الاسم", () => K.show(surahsScreen, id))}
        ${card("linear-gradient(135deg,#f59e0b,#ea580c)", "🔗", "ما تقوله الآيات", "صلات وأوصاف بنص الآية", () => K.show(factsScreen, id, 0))}
        ${card("linear-gradient(135deg,#8b5cf6,#6d28d9)", "📝", "اختبار", "نجمة عند إنهائه", () => K.show(K.quizScreen, quiz(id)))}
      </div>
      <div class="note">القصة والترتيب الزمني والأنساب من كتب التراث والفهم غير الإسلامي: ${NA} في هذه الدفعة.</div>
      ${K.HELP}`, "مواضع الذكر");
  }

  function surahsScreen(id) {
    K.begin();
    const p = byId[id], by = {};
    p.all.forEach(([s, a]) => { (by[s] = by[s] || []).push(a); });
    const ss = Object.keys(by).map(Number).sort((x, y) => x - y);
    K.paint(`
      <div class="top">${K.backBtn()}<h2 class="qr">${p.name}: السور</h2><span class="pill">${ar(ss.length)} سورة</span></div>
      <div class="grid" style="--cols:5">${ss.map((s) => `
        <button class="tile surah f" ${K.act("s" + s, () => K.show(verseScreen, id, p.all.findIndex((x) => x[0] === s)))}>
          <b class="qr">${sname(s)}</b><small>${ar(by[s].length)} ${by[s].length > 2 ? "مواضع" : by[s].length === 2 ? "موضعان" : "موضع"}</small>
        </button>`).join("")}</div>
      ${K.HELP}`, "s" + ss[0]);
  }

  function verseScreen(id, i) {
    K.begin();
    const p = byId[id], [s, a] = p.all[i], n = p.all.length;
    K.paint(`
      <div class="top">${K.backBtn()}<h2 class="qr">${p.name}</h2><span class="pill">${ar(i + 1)} / ${ar(n)}</span></div>
      <div class="verse"><div class="qr ayah">${vtext(s, a)}</div><div class="vref">سورة ${sname(s)}، الآية ${ar(a)}</div></div>
      <div class="nav">
        ${i > 0 ? `<button class="btn f" ${K.act("prev", () => K.replace(verseScreen, id, i - 1))}>→ السابق</button>` : ""}
        ${i < n - 1 ? `<button class="btn f go" ${K.act("next", () => K.replace(verseScreen, id, i + 1))}>التالي ${K.arrow()}</button>` : ""}
      </div>
      ${K.HELP}`, i < n - 1 ? "next" : "prev");
  }

  function factsScreen(id, i) {
    K.begin();
    const p = byId[id], n = p.facts.length, f = p.facts[i];
    K.paint(`
      <div class="top">${K.backBtn()}<h2 class="qr">${p.name}</h2><span class="pill">${ar(i + 1)} / ${ar(n)}</span></div>
      <div class="verse"><div class="qr ayah">${mark(vtext(f.s, f.a), f.q)}</div><div class="vref">سورة ${sname(f.s)}، الآية ${ar(f.a)} · 🟢 قرآن</div></div>
      <div class="nav">
        ${i > 0 ? `<button class="btn f" ${K.act("prev", () => K.replace(factsScreen, id, i - 1))}>→ السابق</button>` : ""}
        ${i < n - 1 ? `<button class="btn f go" ${K.act("next", () => K.replace(factsScreen, id, i + 1))}>التالي ${K.arrow()}</button>` : ""}
      </div>
      <div class="note">المقطع المظلَّل هو موضع الشاهد. الآيات تُعرض كما وردت دون شرح من عندنا.</div>
      ${K.HELP}`, i < n - 1 ? "next" : "prev");
  }

  // ---------------------------------------------------------------- الاختبار (يُولَّد من البيانات)
  function quiz(id) {
    const p = byId[id];
    return {
      title: p.name, key: "النبي " + p.name, optsCls: "qopts",
      make() {
        const qs = [];
        const singles = K.shuffle(p.m.filter((m) => m[2]));
        const nN = Math.min(3, singles.length);
        singles.slice(0, nN).forEach(([s, a, tokn]) => {
          const txt = vtext(s, a).replace(tokn, "＿＿＿＿");
          const names = K.options(p.name, P.map((x) => x.name), 3);
          qs.push({ prompt: `<div class="qcol"><div class="q">أيّ نبيّ يُذكر في موضع الفراغ؟</div><div class="qr qv">${txt}</div><div class="vref">سورة ${sname(s)}، الآية ${ar(a)}</div></div>`,
            pcls: "qcol", opts: names, answer: names.indexOf(p.name) });
        });
        const has = [...new Set(p.all.map((x) => x[0]))];
        K.shuffle(has).slice(0, 5 - nN).forEach((s) => {
          const wrong = K.shuffle(p.without).slice(0, 2).map(sname);
          const opts = K.shuffle([sname(s), ...wrong]);
          qs.push({ prompt: `<div class="qcol"><div class="q">في أيّ سورة ورد اسم «${p.name}»؟</div></div>`, pcls: "qcol", opts, answer: opts.indexOf(sname(s)) });
        });
        return K.shuffle(qs);
      },
      next: { label: "النبي التالي", fn: () => { const j = P.findIndex((x) => x.id === id); K.replace(prophetScreen, P[(j + 1) % P.length].id); } },
    };
  }

  // ---------------------------------------------------------------- عن التطبيق
  function aboutScreen() {
    K.begin();
    K.paint(`
      <div class="top">${K.backBtn()}<h2>عن التطبيق</h2><span></span></div>
      <div class="about">
        <p>${WARN} اقرأ القرآن وتعلّم من أهل العلم.</p>
        <p><b>المصدر الوحيد في هذه الدفعة:</b> نص القرآن الكريم (الرسم العثماني) من حزمة quran-json ${T.source.package.split(" ")[1]}، عن ${T.source.text}. منقول دون أي تعديل. بصمة الملف الأصلي: <span class="hash">${T.source.sha256.slice(0, 16)}…</span></p>
        <p><b>كيف نجد مواضع الذكر؟</b> بمطابقة كلمة الاسم في نص القرآن آلياً؛ فلا نكتب رقم آية من الذاكرة. «بنو آدم» (البشر) لا تُحسب موضعاً لآدم ${SA}.</p>
        <p><b>ليس في هذه الدفعة بعد (${NA}):</b> قصة كل نبي، والترتيب الزمني، والأنساب من كتب التفسير والتاريخ، وبقية الأنبياء، والفهم غير الإسلامي لبعضهم، وترجمة المحتوى. تُضاف لاحقاً بعد توثيق مصادرها ومراجعتها.</p>
        <p><b>ألوان المصادر:</b> 🟢 قرآن. (سيُضاف لون للسنة ولون للتفسير والتاريخ ولون للفهم غير الإسلامي حين تُضاف.)</p>
        <p>لا صور لأشخاص في التطبيق، ولا تسجيل دخول ولا تتبع.</p>
      </div>
      ${K.HELP}`, "back");
  }

  K.start(homeScreen);
})();
