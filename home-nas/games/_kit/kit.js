// kit.js — أدوات مشتركة لألعاب الأطفال على تلفاز H.SEF (نسخة في كل مجلد لعبة، تعمل بدون إنترنت)
// التحكم: الأسهم للتنقل، Enter أو ✕ للاختيار، Backspace أو ○ للرجوع (أو العكس كما في إعداد التلفاز).
// زر PS وEscape محجوزان للتلفاز: الخروج من اللعبة بعد رسالة تأكيد (البند 51).
(() => {
  "use strict";
  const K = (window.K = {});
  const app = (K.app = document.getElementById("app"));
  const fx = document.getElementById("fx");

  // ---------------------------------------------------------------- أدوات
  K.range = (a, b) => Array.from({ length: b - a }, (_, i) => a + i);
  K.shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = (Math.random() * (i + 1)) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
  K.pick = (a) => a[(Math.random() * a.length) | 0];
  K.esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  K.starsHtml = (n, max = 3) => "⭐".repeat(n) + `<span class="off">${"⭐".repeat(Math.max(0, max - n))}</span>`;
  K.starsFor = (score, total) => (score >= total * 0.85 ? 3 : score >= total * 0.6 ? 2 : 1);
  // أمثلة: K.options(صحيح, كل_الخيارات, 3) => [صحيح + خياران مختلفان] بترتيب عشوائي
  K.options = (right, pool, n, same = (a, b) => a === b) => K.shuffle([right, ...K.shuffle(pool.filter((x) => !same(x, right))).filter((x, i, arr) => arr.findIndex((y) => same(x, y)) === i).slice(0, n - 1)]);

  // ---------------------------------------------------------------- الترجمة (البند 129)
  // لغة الشخص: معامل ?lang= ثم لغة صفحة التلفاز الأم (FORCE_LANG = لغة الشخص أو لغة التلفاز، البند 116) ثم لغة لوحة التحكم
  // المحفوظة في المتصفح (عند فتح اللعبة من الكمبيوتر) ثم العربية. ما بلا ترجمة يبقى بالعربية.
  const LANGS = ["ar", "en", "fr"];
  K.lang = (() => {
    const ok = (l) => { l = String(l || "").toLowerCase().slice(0, 2); return LANGS.includes(l) ? l : null; };
    let l = null;
    try { l = ok(new URLSearchParams(location.search).get("lang")); } catch {}
    try { if (!l && window.parent !== window) l = ok(window.parent.FORCE_LANG); } catch {}
    try { if (!l) l = ok(localStorage.getItem("lang")); } catch {}
    // اللعبة التي لم تُترجم (بلا data-i18n في وسم html) تبقى عربية كاملة بلا أي تغيير
    if (!document.documentElement.hasAttribute("data-i18n")) return "ar";
    return l || "ar";
  })();
  const D = { ar: {}, en: {}, fr: {} };
  // K.strings({ en: { "نص عربي": "English" }, fr: { "نص عربي": "Français" } }): مفتاح النص هو العربية نفسها (فيبقى النص عربياً بلا ترجمة)
  K.strings = (d) => { for (const l of LANGS) if (d && d[l]) Object.assign(D[l], d[l]); };
  // K.t("نص", { n: 3 }) يبدّل {n}. يرجع إلى العربية إن لم توجد ترجمة للغة الشخص
  K.t = (key, vars) => {
    let s = (D[K.lang] && D[K.lang][key]) ?? key;
    if (Array.isArray(s)) s = s[(Math.random() * s.length) | 0];
    if (vars) s = s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m));
    return s;
  };
  // ترجمة تلقائية (البند 136): بعد تحميل قاموس التطبيق (K.strings) تُترجم نصوص الصفحة وخصائصها (placeholder/title/aria-label/alt) ونصوص Canvas
  // التي يطابق نصّها مفتاحاً في القاموس (كاملاً، أو بقالب فيه {n}). ما لا مفتاح له يبقى عربياً. لا تمسّ document.title ولا الحقول (value).
  const AR = /[\u0600-\u06FF]/;
  let PAT = null;
  const pats = () => {
    if (PAT) return PAT;
    PAT = [];
    for (const k of Object.keys(D[K.lang] || {})) if (/\{\w+\}/.test(k) && typeof D[K.lang][k] === "string") {
      const names = []; const re = k.split(/(\{\w+\})/).map((p) => { const m = /^\{(\w+)\}$/.exec(p); if (m) { names.push(m[1]); return /^num/.test(m[1]) ? "(\\d+(?:[.,]\\d+)?)" : "([\\s\\S]+?)"; } return p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\s+/g, "\\s+"); }).join("");
      PAT.push({ re: new RegExp("^" + re + "$"), names, to: D[K.lang][k], lit: k.replace(/\{\w+\}/g, "").length });
    }
    PAT.sort((a, b) => b.lit - a.lit);
    return PAT;
  };
  const hit = (t) => {
    const v = D[K.lang][t];
    if (typeof v === "string") return v;
    for (const p of pats()) { const m = p.re.exec(t); if (m) return p.to.replace(/\{(\w+)\}/g, (x, n) => { const i = p.names.indexOf(n); return i < 0 ? x : K.tr(m[i + 1]); }); }
    return null;
  };
  // نص بلا مطابقة كاملة: نجرّب بعد نزع الرموز والأرقام حول الجزء العربي (🔬 العالِم · 5 {·} الملعب)
  const one = (t) => {
    const r = hit(t); if (r !== null) return r;
    const cm = (x) => x.replace(/،/g, ",");
    const m = /^([^\u0600-\u06FF]|[\u060C\u061B])*/.exec(t), lead = m ? m[0] : "", rest = t.slice(lead.length);
    const m2 = /^([\s\S]*[\u0600-\u060B\u060D-\u061A\u061C-\u06FF])([^\u0600-\u06FF]|[\u060C\u061B])*$/.exec(rest), core = m2 ? m2[1] : rest, trail = rest.slice(core.length);
    if (rest.length > 1 && lead) { const c = hit(rest); if (c !== null) return cm(lead) + c; }
    if (core.length > 1 && trail) { const c = hit(lead ? rest.slice(0, core.length) : core); if (c !== null) return cm(lead) + c + cm(trail); }
    if (core.length > 1 && (lead || trail)) { const c = hit(core); if (c !== null) return cm(lead) + c + cm(trail); }
    return null;
  };
  // نص بلا مطابقة كاملة: جمل متتابعة ثم قوائم بفواصل عربية (، أو ·)، وكل جزء يُترجم بالطريقة نفسها
  const full = (t) => {
    let r = one(t); if (r !== null) return r;
    const each = (items, sep) => { let any = false; const out = items.map((q) => { const y = full(q); if (y === null) return q; any = true; return y; }); return any ? out.join(sep) : null; };
    const parts = t.split(/(?<=[.!؟?])\s+/);
    if (parts.length > 1) { r = each(parts, " "); if (r !== null) return r; }
    for (const [re, sep] of [[/\s*،\s*/, ", "], [/\s*·\s*/, " · "]]) {
      const items = t.split(re);
      if (items.length > 1) { r = each(items, sep); if (r !== null) return r; }
    }
    return null;
  };
  const lookup = (s) => {
    // حرف واحد (مثل «و» أو «ك») قد يكون حرف محتوى تعليمي لا كلمة واجهة: لا يُترجم تلقائياً (K.t الصريح يبقى يعمل)
    // «و» محاطة بمسافات (بين عنصرين) حرف عطف لا حرف محتوى: تُترجم إن وُجد لها مفتاح
    if (s.trim() === "و" && s !== s.trim() && typeof D[K.lang]["و"] === "string") return s.replace("و", D[K.lang]["و"]);
    if (s.trim().length < 2) return /^[٠-٩]$/.test(s.trim()) ? lat(s) : s.trim() === "؟" ? s.replace("؟", "?") : s;
    const r = full(s.trim().replace(/\s+/g, " "));
    return r === null ? s : s.replace(s.trim(), () => r);
  };
  // الأرقام الهندية (٠–٩ و٫) تصير لاتينية في الإنجليزية والفرنسية بعد محاولة المطابقة كما هي
  const lat = (s) => s.replace(/[٠-٩]/g, (d) => d.charCodeAt(0) - 1632).replace(/٫/g, ".");
  K.tr = (s) => {
    if (K.lang === "ar" || typeof s !== "string" || !AR.test(s)) return s;
    const r = lookup(s);
    if (r !== s) return r;
    return /[٠-٩٫]/.test(s) ? lookup(lat(s)) : s;
  };
  const _strings = K.strings;
  K.strings = (d) => { _strings(d); PAT = null; if (K.lang !== "ar") K.retranslate(); };
  const ATTRS = ["placeholder", "title", "aria-label", "alt"];
  const fixNode = (n) => {
    if (n.nodeType === 3) { const v = n.nodeValue; if (v && AR.test(v)) { const r = K.tr(v); if (r !== v) n.nodeValue = r; } return; }
    if (n.nodeType !== 1 || /^(SCRIPT|STYLE|TEXTAREA)$/.test(n.tagName)) return;
    for (const a of ATTRS) if (n.hasAttribute && n.hasAttribute(a)) { const v = n.getAttribute(a); if (AR.test(v)) { const r = K.tr(v); if (r !== v) n.setAttribute(a, r); } }
    for (let c = n.firstChild; c; c = c.nextSibling) fixNode(c);
  };
  K.retranslate = () => { try { if (document.body) fixNode(document.body); } catch {} };
  if (K.lang !== "ar") {
    try {
      const P = window.CanvasRenderingContext2D && window.CanvasRenderingContext2D.prototype;
      if (P) for (const f of ["fillText", "strokeText", "measureText"]) { const o = P[f]; if (o) P[f] = function (t, ...r) { return o.call(this, K.tr(String(t)), ...r); }; }
    } catch {}
    try {
      const go = () => { K.retranslate(); new MutationObserver((ms) => { for (const m of ms) { if (m.type === "attributes" || m.type === "characterData") fixNode(m.target); else m.addedNodes.forEach(fixNode); } })
        .observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS }); };
      if (document.body) go(); else document.addEventListener("DOMContentLoaded", go);
    } catch {}
  }
  K.dir = K.lang === "ar" ? "rtl" : "ltr";
  try { if (document.documentElement.hasAttribute("data-i18n")) { document.documentElement.lang = K.lang; document.documentElement.dir = K.dir; } } catch {}
  K.arrow = () => (K.lang === "ar" ? "←" : "→");   // «التالي»: السهم يتبع اتجاه اللغة
  // أجزاء سطر المساعدة الشائعة (تظهر عقداً نصية منفصلة بين وسوم <b>) وكلمات عامة
  K.strings({
    en: { "الأسهم": "Arrows", "للتنقل ·": "to move ·", "للتنقل": "to move", "أو": "or", "و": "and", "للاختيار ·": "to choose ·", "للاختيار": "to choose", "للرجوع ·": "to go back ·", "للرجوع": "to go back", "للخروج من اللعبة": "to leave the game", "للخروج": "to exit", "رجوع": "Back", "موافق": "OK", "العربية": "Arabic", "نعم": "Yes", "لا": "No" },
    fr: { "الأسهم": "Flèches", "للتنقل ·": "pour se déplacer ·", "للتنقل": "pour se déplacer", "أو": "ou", "و": "et", "للاختيار ·": "pour choisir ·", "للاختيار": "pour choisir", "للرجوع ·": "pour revenir ·", "للرجوع": "pour revenir", "للخروج من اللعبة": "pour quitter le jeu", "للخروج": "pour quitter", "رجوع": "Retour", "موافق": "OK", "العربية": "Arabe", "نعم": "Oui", "لا": "Non" },
  });
  K.strings({
    en: {
      "→ رجوع": "← Back", "حاول مرة أخرى 💪": "Try again 💪",
      "مرة أخرى": "Play again", "القائمة": "Menu", "التالي": "Next",
      "ممتاز! أنت بطل 🏆": "Excellent! You're a champion 🏆", "أحسنت! 👏": "Well done! 👏", "جيد! لنحاول مرة أخرى 💪": "Good! Let's try again 💪",
      "أجبت {score} من {total} من أول محاولة": "You got {score} of {total} on the first try",
      "+{n} ⭐ في رصيدك": "+{n} ⭐ added to your balance",
      "تطبيق": "App", "الدرس": "Lesson",
      "<b>الأسهم</b> للتنقل · <b>Enter</b> أو <b>✕</b> للاختيار · <b>Backspace</b> أو <b>○</b> للرجوع · <b>PS</b> للخروج من اللعبة":
        "<b>Arrows</b> to move · <b>Enter</b> or <b>✕</b> to choose · <b>Backspace</b> or <b>○</b> to go back · <b>PS</b> to leave the game",
      "GOOD": ["Well done! 👏", "Great! 🌟", "Excellent! 🎉", "Champion! 🏆", "Nice one! 💪", "Correct! ✅"],
    },
    fr: {
      "→ رجوع": "← Retour", "حاول مرة أخرى 💪": "Essaie encore 💪",
      "مرة أخرى": "Rejouer", "القائمة": "Menu", "التالي": "Suivant",
      "ممتاز! أنت بطل 🏆": "Excellent ! Tu es un champion 🏆", "أحسنت! 👏": "Bravo ! 👏", "جيد! لنحاول مرة أخرى 💪": "Bien ! Essayons encore 💪",
      "أجبت {score} من {total} من أول محاولة": "{score} bonnes réponses sur {total} du premier coup",
      "+{n} ⭐ في رصيدك": "+{n} ⭐ ajoutée à ton solde",
      "تطبيق": "Application", "الدرس": "Leçon",
      "<b>الأسهم</b> للتنقل · <b>Enter</b> أو <b>✕</b> للاختيار · <b>Backspace</b> أو <b>○</b> للرجوع · <b>PS</b> للخروج من اللعبة":
        "<b>Flèches</b> pour bouger · <b>Entrée</b> ou <b>✕</b> pour choisir · <b>Retour</b> ou <b>○</b> pour revenir · <b>PS</b> pour quitter le jeu",
      "GOOD": ["Bravo ! 👏", "Super ! 🌟", "Excellent ! 🎉", "Champion ! 🏆", "Bien joué ! 💪", "Correct ! ✅"],
    },
  });

  // ---------------------------------------------------------------- الحفظ (لكل طفل حسب مسار اللعبة)
  // إذا نُقلت اللعبة إلى مربع آخر (مثلاً من «الألعاب» إلى «التعليم») يتغير رقم المربع في العنوان:
  // نأخذ التقدّم المحفوظ تحت الرقم القديم حتى لا يضيع
  K.carry = (key) => {
    try {
      if (localStorage.getItem(key) !== null) return;
      const m = key.match(/^(.*:)\/tv\/game\/\d+\/(.+)$/);
      if (!m) return;
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i), o = k && k.match(/^(.*:)\/tv\/game\/\d+\/(.+)$/);
        if (o && o[1] === m[1] && o[2] === m[2]) { localStorage.setItem(key, localStorage.getItem(k)); return; }
      }
    } catch {}
  };
  // البند 50: التقدّم يُحفظ في السيرفر لكل فرد (يدخل في النسخ الاحتياطي ولا يضيع مع إعادة التنصيب)،
  // ونسخة في المتصفح احتياطاً. المفتاح في السيرفر بلا رقم المربع: «الاسم:مسار التطبيق».
  K.saveKey = (name) => {
    let p = location.pathname;
    try { p = decodeURIComponent(p); } catch {}
    const m = p.match(/^\/tv\/game\/\d+\/(.*)$/);
    return m ? name + ":" + m[1].replace(/(\/index\.html)?\/?$/, "") : null;
  };
  K.store = (name, def) => {
    const key = name + ":" + location.pathname, skey = K.saveKey(name);
    K.carry(key);
    let local = null, remote;   // remote: undefined = السيرفر لا يحفظ (قديم أو خارج التلفاز)، null = لا شيء محفوظ بعد
    try { local = JSON.parse(localStorage.getItem(key) || "null"); } catch {}
    if (skey) {
      try {
        const x = new XMLHttpRequest();
        x.open("GET", "/api/tv/save?key=" + encodeURIComponent(skey), false);   // مرة واحدة عند بدء اللعبة (السيرفر في البيت)
        x.send();
        if (x.status === 200) { const r = JSON.parse(x.responseText); remote = r.found ? r.value : null; }
      } catch {}
    }
    const data = def;
    try { Object.assign(data, remote || local || {}); } catch {}
    const push = () => {
      if (!skey || remote === undefined) return;
      try {
        const { save, ...rest } = data;
        const body = JSON.stringify({ key: skey, value: rest });
        fetch("/api/tv/save", { method: "PUT", credentials: "same-origin", headers: { "Content-Type": "application/json" },
          keepalive: body.length < 60000, body }).catch(() => {});
      } catch {}
    };
    data.save = () => { try { const { save, ...rest } = data; localStorage.setItem(key, JSON.stringify(rest)); } catch {} push(); };
    if (remote === null && local) push();   // تقدّم قديم على التلفاز: يُنقل إلى السيرفر مرة واحدة
    return data;
  };

  // ---------------------------------------------------------------- الأصوات
  let ac = null;
  K.audioCtx = () => { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === "suspended") ac.resume(); } catch {} return ac; };
  K.tone = (f, d = 0.12, type = "sine", v = 0.15, when = 0) => {
    const c = K.audioCtx(); if (!c) return;
    try {
      const o = c.createOscillator(), g = c.createGain(), t = c.currentTime + when;
      o.type = type; o.frequency.value = f;
      g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + d);
      o.connect(g).connect(c.destination); o.start(t); o.stop(t + d + 0.02);
    } catch {}
  };
  K.sfx = {
    ok() { K.tone(660, 0.12); K.tone(880, 0.12, "sine", 0.15, 0.1); K.tone(1320, 0.22, "sine", 0.12, 0.2); },
    bad() { K.tone(200, 0.28, "square", 0.05); },
    tick() { K.tone(520, 0.04, "sine", 0.035); },
    pop() { K.tone(760, 0.08, "triangle", 0.12); },
    win() { [523, 659, 784, 1047].forEach((f, i) => K.tone(f, 0.28, "triangle", 0.12, i * 0.15)); },
  };

  // النطق: ملف صوتي إن وُجد، وإلا صوت النظام للغة المطلوبة إن توفر
  let audio = null;
  const voices = () => { try { return speechSynthesis.getVoices(); } catch { return []; } };
  if ("speechSynthesis" in window) { voices(); speechSynthesis.onvoiceschanged = voices; }
  // البند 70: لا قراءة عربية آلية أبداً، ولو كان في المتصفح صوت عربي (صاحب المشروع: «احذفه نهائياً»).
  // فتختفي أزرار «اسمع» العربية ولا تُقرأ الجمل. النطق بلغة أخرى في ألعاب اللغات يبقى للتعلم، والملفات الصوتية المسجّلة تبقى.
  const NO_VOICE = /^ar/i;
  K.voice = (lang = "ar") => NO_VOICE.test(String(lang)) ? null : (voices().find((v) => v.lang && v.lang.toLowerCase().startsWith(lang)) || null);
  // البند 66: لا صوت آلي من السيرفر (أُلغي البند 58 بطلب صاحب المشروع): القراءة بصوت المتصفح العربي فقط إن وُجد
  K.tts = (text, lang = "ar", rate = 0.85) => {
    // تطبيق مترجم بلغة غير العربية: النص العربي الذي له ترجمة يُنطق بلغة الشخص (والعربي بلا ترجمة يبقى بصوته العربي)
    if (lang === "ar" && K.lang !== "ar" && typeof text === "string") { const t = K.tr(text); if (t !== text && !AR.test(t)) { text = t; lang = K.lang; } }
    const v = K.voice(lang);
    if (!v || !text) return false;
    try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(text); u.voice = v; u.lang = v.lang; u.rate = rate; speechSynthesis.speak(u); return true; } catch { return false; }
  };
  K.stopSound = () => { try { audio && audio.pause(); } catch {} try { speechSynthesis.cancel(); } catch {} };
  // files: قائمة ملفات بالترتيب (مثل ["sounds/ب.m4a","sounds/ب.mp3"])؛ onEnd يُستدعى عند انتهاء الملف (لا يُستدعى مع صوت النظام)
  K.play = (files, fallbackText, lang = "ar", onEnd, onFail) => {
    K.stopSound();
    let i = 0;
    const next = () => {
      if (i >= files.length) { if (!(fallbackText && K.tts(fallbackText, lang)) && onFail) onFail(); return; }
      const a = new Audio(files[i++]);
      let failed = false;
      const fail = () => { if (!failed) { failed = true; next(); } };
      audio = a; a.onerror = fail; if (onEnd) a.onended = onEnd;
      a.play().catch((e) => { if (e && e.name !== "NotAllowedError" && e.name !== "AbortError") fail(); });
    };
    next();
  };

  K.confetti = (n = 24, set = "⭐🎉✨🌟🎈") => {
    const arr = [...set];
    for (let i = 0; i < n; i++) {
      const e = document.createElement("i");
      e.className = "emo";
      e.textContent = arr[(Math.random() * arr.length) | 0];
      e.style.left = Math.random() * 100 + "vw";
      e.style.animationDuration = 1.6 + Math.random() * 1.6 + "s";
      e.style.animationDelay = Math.random() * 0.4 + "s";
      fx.appendChild(e);
      setTimeout(() => e.remove(), 4200);
    }
  };

  // ---------------------------------------------------------------- الشاشات والتركيز
  const stack = [];
  let acts = {}, cur = null, timers = [];
  K.mode = null; // شاشة تتحكم بالأزرار بنفسها: { key(e)->bool, keyup(e), poll(pads, ts)->bool, stop() }
  K.later = (fn, ms) => { const id = setTimeout(fn, ms); timers.push(id); return id; };
  K.every = (fn, ms) => { const id = setInterval(fn, ms); timers.push(id); return id; };
  const stopAll = () => {
    timers.forEach((t) => { clearTimeout(t); clearInterval(t); }); timers = [];
    if (K.mode && K.mode.stop) K.mode.stop();
    K.mode = null;
    K.stopSound();
  };
  K.top = () => stack[stack.length - 1];
  K.render = () => { stopAll(); const t = K.top(); t.fn(...t.args); };
  K.show = (fn, ...args) => { stack.push({ fn, args }); K.render(); };
  K.replace = (fn, ...args) => { stack.pop(); K.show(fn, ...args); };
  K.back = () => { if (stack.length > 1) { stack.pop(); K.render(); } };
  K.home = () => { stack.length = 0; K.show(K.homeScreen); };
  K.start = (homeFn) => { K.homeScreen = homeFn; K.show(homeFn); };
  K.act = (k, fn) => { acts[k] = fn; return `data-k="${k}"`; };

  K.paint = (html, def) => {
    acts = acts || {};
    app.innerHTML = `<section class="screen">${html}</section>`;
    cur = null;
    const k = K.top() && K.top().focus || def;
    K.focus((k && app.querySelector(`.f[data-k="${k}"]`)) || app.querySelector(".f"));
  };
  K.begin = () => { acts = {}; }; // تُستدعى في بداية كل شاشة قبل K.act
  K.focus = (el) => {
    if (!el) return;
    if (cur) cur.classList.remove("sel");
    cur = el; el.classList.add("sel");
    if (K.top()) K.top().focus = el.dataset.k;
    if (K.onFocus) K.onFocus(el);
  };
  K.current = () => cur;
  K.move = (dir) => {
    const els = [...app.querySelectorAll(".f")].filter((e) => e.offsetParent !== null || e instanceof SVGElement);
    if (!cur || !app.contains(cur)) return K.focus(els[0]);
    const r = cur.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    let best = null, bs = Infinity;
    for (const e of els) {
      if (e === cur) continue;
      const q = e.getBoundingClientRect(), x = q.left + q.width / 2 - cx, y = q.top + q.height / 2 - cy;
      const main = dir === "left" ? -x : dir === "right" ? x : dir === "up" ? -y : y;
      const side = dir === "left" || dir === "right" ? Math.abs(y) : Math.abs(x);
      if (main <= 4) continue;
      const s = main + side * 2.5;
      if (s < bs) { bs = s; best = e; }
    }
    if (best) { K.focus(best); K.sfx.tick(); }
  };
  K.press = () => { if (cur) fire(cur); };
  let last = { el: null, t: 0 };
  function fire(el) {
    const now = performance.now();
    if (last.el === el && now - last.t < 250) return;
    last = { el, t: now };
    K.focus(el);
    const fn = acts[el.dataset.k];
    if (fn) fn(el);
  }
  app.addEventListener("click", (e) => { const el = e.target.closest(".f"); if (el && acts[el.dataset.k]) fire(el); });
  app.addEventListener("mousemove", (e) => { const el = e.target.closest(".f"); if (el && el !== cur) K.focus(el); });

  const DIRS = { ArrowLeft: "left", ArrowRight: "right", ArrowUp: "up", ArrowDown: "down" };
  document.addEventListener("keydown", (e) => {
    K.audioCtx();
    if (e.key === "Escape") return; // للتلفاز
    if (K.mode && K.mode.key && K.mode.key(e)) { e.preventDefault(); return; }
    if (DIRS[e.key]) K.move(DIRS[e.key]);
    else if (e.key === "Enter" || e.key === " ") K.press();
    else if (e.key === "Backspace") K.back();
    else return;
    e.preventDefault();
  });
  document.addEventListener("keyup", (e) => { if (K.mode && K.mode.keyup) K.mode.keyup(e); });

  // يد التحكم (بلايستيشن وغيرها)
  const pad = { dir: null, next: 0, a: false, b: false };
  // ترتيب الأيادي حسب أول ضغطة: يد موصولة لا يُضغط فيها شيء (مثل يد سلكية منسية) لا تأخذ مكان اللاعب الأول
  const padOrder = [];
  const padTouched = (g) => g.buttons.some((x) => x && x.pressed) || Math.abs(g.axes[0] || 0) > 0.5 || Math.abs(g.axes[1] || 0) > 0.5;
  // ترتيب أزرار اليد: يد معروفة (standard) كما هي، ويد عامة بلا ماركة حسب «إعداد يد جديدة» المحفوظ لاسمها
  const PAD_ORDER = ["a", "b", "x", "y", "l1", "r1", "l2", "r2", "select", "start", "ls", "rs", "up", "down", "left", "right", "home"];
  function padNorm(g, maps) {
    const m = maps && maps[g.id];
    if (!m) return g;
    const on = (c) => !!c && (c.t === "b" ? !!(g.buttons[c.i] && g.buttons[c.i].pressed) : (g.axes[c.i] || 0) * c.s > 0.6);
    const used = new Set(Object.values(m).filter((c) => c && c.t === "a").map((c) => c.i));
    const ax = (i) => (used.has(i) ? 0 : g.axes[i] || 0);
    const buttons = PAD_ORDER.map((k) => { const p = on(m[k]); return { pressed: p, value: p ? 1 : 0, touched: p }; });
    return { id: g.id, index: g.index, connected: g.connected, mapping: "standard", timestamp: g.timestamp, raw: g,
      vibrationActuator: g.vibrationActuator, buttons, axes: [ax(0), ax(1), ax(2), ax(3)] };
  }
  let padMaps = {};
  try { padMaps = JSON.parse(localStorage.getItem("hsef-padmaps") || "{}"); } catch {}
  // اللاعب 1 = اليد الأساسية في التلفاز (window.hsefPadOrder في الصفحة الأم)، فيبقى نفسه في كل الألعاب
  const tvOrder = () => { try { return window.parent !== window && typeof window.parent.hsefPadOrder === "function" ? window.parent.hsefPadOrder() : null; } catch { return null; } };
  // مستشعر الحركة ولوحة اللمس في يد PS4/PS5 يظهران في لينكس كـ«يد» ثانية تتحرك أرقامها وحدها: ليست لاعباً
  const NOT_PAD = /motion sensors|touchpad|accelerometer|gyro/i;
  K.pads = () => {
    const all = [];
    try { for (const g of navigator.getGamepads ? navigator.getGamepads() : []) if (g && g.connected && !NOT_PAD.test(g.id || "")) all.push(padNorm(g, padMaps)); } catch {}
    for (const g of all) if (!padOrder.includes(g.index) && padTouched(g)) padOrder.push(g.index);
    // اللاعبون = الأيادي التي ضُغط فيها شيء في هذه اللعبة فقط. ترتيب التلفاز (اليد الأساسية أولاً) يرتّبها فيما بينها،
    // فيد موضوعة جانباً (ولو كانت «الأساسية» في الشاشة الرئيسية) لا تأخذ مكان من يلعب فعلاً
    const tv = (tvOrder() || []).filter((i) => padOrder.includes(i));
    const ord = [...tv, ...padOrder].filter((i, k, x) => x.indexOf(i) === k);
    return ord.map((i) => all.find((g) => g.index === i)).filter(Boolean);
  };
  K.mainPad = () => K.pads()[0] || null;
  // البند 51: «موافق» و«رجوع» كما في التلفاز (إعداد «الموافقة بزر ○»، ويد نينتندو معكوسة)، فلا يختلط الزران بين القوائم واللعبة
  const tvSwap = (g) => { try { return window.parent !== window && typeof window.parent.hsefPadSwap === "function" && !!window.parent.hsefPadSwap(g); } catch { return false; } };
  function poll(ts) {
    const pads = K.pads();
    if (!(K.mode && K.mode.poll && K.mode.poll(pads, ts)) && pads.length) {
      // القوائم تتحرك بأي يد يلعب بها أحد (لا اليد الأولى وحدها)
      const b = (i) => pads.some((g) => g.buttons[i] && g.buttons[i].pressed);
      const big = (k) => pads.reduce((m, g) => (Math.abs(g.axes[k] || 0) > Math.abs(m) ? g.axes[k] || 0 : m), 0);
      const ax = big(0), ay = big(1);
      const dir = b(12) || ay < -0.6 ? "up" : b(13) || ay > 0.6 ? "down" : b(14) || ax < -0.6 ? "left" : b(15) || ax > 0.6 ? "right" : null;
      if (dir && (dir !== pad.dir || ts > pad.next)) {
        if (!(K.mode && K.mode.key && K.mode.key({ key: "Arrow" + dir[0].toUpperCase() + dir.slice(1), pad: true }))) K.move(dir);
        pad.next = ts + (dir !== pad.dir ? 400 : 170);
      }
      pad.dir = dir;
      const sw = pads.map(tvSwap);
      const okOn = pads.some((g, k) => g.buttons[sw[k] ? 1 : 0] && g.buttons[sw[k] ? 1 : 0].pressed);
      const backOn = pads.some((g, k) => g.buttons[sw[k] ? 0 : 1] && g.buttons[sw[k] ? 0 : 1].pressed);
      if (okOn && !pad.a) { K.audioCtx(); if (!(K.mode && K.mode.key && K.mode.key({ key: "Enter", pad: true }))) K.press(); }
      if (backOn && !pad.b) { if (!(K.mode && K.mode.key && K.mode.key({ key: "Backspace", pad: true }))) K.back(); }
      pad.a = okOn; pad.b = backOn;
    }
    requestAnimationFrame(poll);
  }
  requestAnimationFrame(poll);

  K.HELP = `<div class="help">${K.t("<b>الأسهم</b> للتنقل · <b>Enter</b> أو <b>✕</b> للاختيار · <b>Backspace</b> أو <b>○</b> للرجوع · <b>PS</b> للخروج من اللعبة")}</div>`;
  K.backBtn = (label = K.t("→ رجوع")) => `<button class="btn f" ${K.act("back", K.back)}>${label}</button>`;

  // ---------------------------------------------------------------- صور من السيرفر
  // مكان اللعبة على التلفاز: /tv/game/<رقم المربع>/<المجلد>/index.html
  K.gameInfo = () => {
    const m = location.pathname.match(/^\/tv\/game\/(\d+)\/(.*)$/);
    if (!m) return null;
    const parts = m[2].split("/").map((p) => { try { return decodeURIComponent(p); } catch { return p; } });
    parts.pop();
    return { tid: m[1], sub: parts.filter(Boolean).join("/") };
  };
  // صور مجلد داخل مجلد اللعبة (مثل family أو photos)
  K.listImages = async (folder) => {
    const g = K.gameInfo();
    if (!g) return [];
    const sub = g.sub ? g.sub + "/" + folder : folder;
    try {
      const r = await fetch(`/api/tv/tile/${g.tid}/list?sub=${encodeURIComponent(sub)}`, { credentials: "same-origin" });
      if (!r.ok) return [];
      const d = await r.json();
      return (d.items || []).filter((x) => x.type === "image").map((x) => ({ name: x.name, url: folder + "/" + encodeURIComponent(x.name) }));
    } catch { return []; }
  };
  // صور الطفل من مكتبته على السيرفر (المفضلة أولاً)
  K.myPhotos = async (what = "view") => {
    try {
      const r = await fetch("/api/tv/wallpaper", { credentials: "same-origin" });
      if (!r.ok) return [];
      const d = await r.json();
      return (d.ids || []).map((id) => `/api/tv/photo/${id}/${what}`);
    } catch { return []; }
  };
  K.loadImage = (url) => new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = url; });
  // قص الصورة مربعاً وإرجاعها كرابط بيانات
  K.squareImage = async (url, size = 720) => {
    const im = await K.loadImage(url);
    if (!im) return null;
    const c = document.createElement("canvas"); c.width = c.height = size;
    const s = Math.min(im.naturalWidth, im.naturalHeight);
    c.getContext("2d").drawImage(im, (im.naturalWidth - s) / 2, (im.naturalHeight - s) / 2, s, s, 0, 0, size, size);
    try { return c.toDataURL("image/jpeg", 0.9); } catch { return null; }
  };

  // ---------------------------------------------------------------- نجمة إنهاء الدرس
  // تُستدعى مرة واحدة عند نهاية الدرس أو الجولة. السيرفر يقرر: التطبيق التعليمي (في مجلد «التعليم») يأخذ
  // نجمة واحدة ضمن الحد اليومي، واللعبة لا تأخذ شيئاً. يرجع عدد ما أُضيف فعلاً (0 أو 1)، وأي خطأ يُتجاهل.
  // key = مفتاح القسم الثابت («سورة النبأ:رتّب»، «المستوى 3»): السيرفر يعطي نجمة واحدة لكل قسم مدى الحياة، وإعادته = 0.
  // بلا key يُشتقّ من reason (عنوان القسم)، فالأفضل أن يمرّر كل تطبيق مفتاحاً صريحاً.
  K.lessonDone = (reason = "", key = "") => {
    if (!K.gameInfo()) return Promise.resolve(0);
    return fetch("/api/tv/stars/earn", {
      method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ amount: 1, game: document.title || "تطبيق", reason: String(reason).replace(/<[^>]+>/g, "").slice(0, 80),
        lesson: String(key || reason).replace(/<[^>]+>/g, "").trim().slice(0, 80) }),
    }).then((r) => (r.ok ? r.json() : null)).then((d) => (d && d.added > 0 ? d.added : 0)).catch(() => 0);
  };
  // شارة «+1 ⭐ في رصيدك» داخل الشاشة الحالية (إن أُضيفت النجمة فعلاً)
  K.lessonBadge = (n, where = ".stars") => {
    if (!n) return;
    const el = app.querySelector(where);
    if (el) el.insertAdjacentHTML("afterend", `<div class="sub lesson-star">${K.t("+{n} ⭐ في رصيدك", { n })}</div>`);
  };

  // ---------------------------------------------------------------- محرك الأسئلة
  // o = { make: () => [{ prompt, opts:[html], answer, say?, sayOk?, reveal?(app) }], optsCls, title, done(score, stars, total) -> html? , next?: {label, fn} }
  const GOOD = ["أحسنت! 👏", "رائع! 🌟", "ممتاز! 🎉", "بطل! 🏆", "شاطر! 💪", "صحيح! ✅"];
  const cheerGood = () => (K.lang === "ar" ? K.pick(GOOD) : K.pick(K.t("GOOD")));
  K.quizScreen = (o) => {
    const qs = o.make();
    let q = 0, score = 0;
    const results = [];
    ask();
    function ask() {
      K.begin();
      const Q = qs[q];
      let wrong = false, locked = false;
      const dots = qs.map((_, k) => `<i class="${k < q ? (results[k] ? "ok" : "") : k === q ? "now" : ""}"></i>`).join("");
      const choose = (j, el) => {
        if (locked || el.dataset.dead) return;
        const cheer = app.querySelector(".cheer");
        if (j === Q.answer) {
          locked = true;
          el.classList.add("ok");
          if (!wrong) score++;
          results[q] = !wrong;
          K.sfx.ok(); K.confetti(10);
          cheer.textContent = cheerGood();
          if (Q.reveal) Q.reveal(app);
          if (Q.sayOk) Q.sayOk();
          K.later(() => { q++; if (q < qs.length) { K.top().focus = null; ask(); } else finish(); }, o.delay || 1700);
        } else {
          wrong = true;
          el.classList.add("bad"); el.dataset.dead = "1";
          K.sfx.bad();
          cheer.textContent = K.t("حاول مرة أخرى 💪");
        }
      };
      K.paint(`
        <div class="top">${K.backBtn()}<div class="dots">${dots}</div>
          ${Q.say ? `<button class="btn f" ${K.act("say", () => Q.say())}><span class="emo">🔊</span></button>` : ""}
          <span class="pill">${q + 1} / ${qs.length}</span></div>
        <div class="prompt ${Q.pcls || ""}">${Q.prompt}</div>
        <div class="opts ${Q.optsCls || o.optsCls || ""}">${Q.opts.map((h, j) => `<button class="opt f" ${K.act("o" + j, (el) => choose(j, el))}>${h}</button>`).join("")}</div>
        <div class="cheer"></div>
        ${o.help ?? K.HELP}`, "o0");
      if (Q.say) Q.say();
    }
    function finish() {
      const s = K.starsFor(score, qs.length);
      const extra = o.done ? o.done(score, s, qs.length) || "" : "";
      K.replace(K.resultScreen, { s, score, total: qs.length, extra, again: () => K.replace(K.quizScreen, o), next: o.next, title: o.title, key: o.key });
    }
  };

  // r = { s, score, total, extra, again, next: {label, fn}, title, msg, learn?, key? }  (key = مفتاح القسم؛ الافتراضي title)
  K.resultScreen = (r) => {
    K.begin();
    const msg = r.msg || K.t(r.s === 3 ? "ممتاز! أنت بطل 🏆" : r.s === 2 ? "أحسنت! 👏" : "جيد! لنحاول مرة أخرى 💪");
    K.paint(`
      <div class="top">${K.backBtn()}<span></span>${r.title ? `<span class="pill">${r.title}</span>` : "<span></span>"}</div>
      <h1>${msg}</h1>
      <div class="stars">${K.starsHtml(r.s)}</div>
      ${r.total ? `<div class="sub">${K.t("أجبت {score} من {total} من أول محاولة", { score: r.score, total: r.total })}</div>` : ""}
      ${r.extra || ""}
      <div class="nav">
        ${r.again ? `<button class="btn f" ${K.act("again", r.again)}><span class="emo">🔁</span> ${K.t("مرة أخرى")}</button>` : ""}
        ${r.next ? `<button class="btn f go" ${K.act("next", r.next.fn)}>${r.next.label} ${K.arrow()}</button>` : ""}
        <button class="btn f" ${K.act("home", K.home)}><span class="emo">🏠</span> ${K.t("القائمة")}</button>
      </div>
      ${K.HELP}`, r.next && r.s >= 2 ? "next" : "again");
    K.sfx.win(); K.confetti(r.s * 16);
    // نهاية درس: نجمة واحدة إن كان التطبيق تعليمياً (r.learn === false لإيقافها في شاشة نتيجة ليست نهاية درس)
    if (r.learn !== false && !r.earned) {   // مرة واحدة حتى لو أُعيد رسم الشاشة (رجوع إليها)
      r.earned = true;
      const shown = K.top();
      K.lessonDone(r.title || r.msg || "", r.key || r.title || "الدرس").then((n) => { if (K.top() === shown) K.lessonBadge(n); });
    }
  };
})();
