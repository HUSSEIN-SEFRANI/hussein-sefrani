// المستوى 2: الحركات والمدود والنطق (الصفان 1–2). مقاطع، سكون وشدّة، تنوين، مدود، حروف شمسية وقمرية. بلا تقييم نطق: اختيار القراءة الصحيحة.
(function () {
  const AR9 = window.AR9, K = window.K, G = AR9.G, T = (k, v) => K.t(k, v);
  const FA = "\u064E", DA = "\u064F", KA = "\u0650";
  const V3 = [[FA, "a", "فَتْحَة"], [DA, "u", "ضَمَّة"], [KA, "i", "كَسْرَة"]];
  const SYL = ["ب", "ت", "م", "ن", "ل", "ك", "س", "ر", "د", "ف"];
  const R = (a) => a[(Math.random() * a.length) | 0];
  const q = (t) => `<div class="q">${t}</div>`, lat = (t) => `<span class="lt big2">${t}</span>`;
  const sd = (c) => AR9.byChar[c].sd.toLowerCase();
  const bigq = (c) => `<div class="bigq ar">${c}</div>`;
  const latOpts = (right, wrongs) => { const all = K.shuffle([right, ...wrongs]); return { opts: all.map(lat), ans: all.indexOf(right) }; };

  // ---- مقطع قصير: حرف + حركة
  const shortQ = () => { const c = R(SYL), v = R(V3), right = sd(c) + v[1], wr = [...new Set(V3.filter((x) => x !== v).map((x) => sd(c) + x[1]).concat([sd(R(SYL.filter((y) => y !== c))) + v[1]]))];
    const p = latOpts(right, wr); return AR9.Q("sh:" + c + v[1], bigq(c + v[0]) + q(T("كيف يُقرأ هذا المقطع؟")), p.opts, p.ans); };
  const vowelOf = () => { const c = R(SYL), v = R(V3), opts = K.shuffle(V3.slice());
    return AR9.Q("vw:" + c + v[1], bigq(c + v[0]) + q(T("ما الحركة على هذا الحرف؟")), opts.map((x) => AR9.A(x[2])), opts.indexOf(v), { optsCls: "txt" }); };
  const vowelCards = () => V3.map((v) => AR9.card(`<h2>${AR9.A(v[2])}</h2><div class="forms">${["ب", "م", "ل"].map((c) => `<div><span class="ar">${c + v[0]}</span><small>${sd(c) + v[1]}</small></div>`).join("")}</div>
    <p>${T(v[1] === "a" ? "الفتحة: صوت «a» قصير فوق الحرف" : v[1] === "u" ? "الضمة: صوت «u» قصير فوق الحرف" : "الكسرة: صوت «i» قصير تحت الحرف")}</p>`));

  // ---- سكون وشدّة
  const SS = [["كَلْب", "kalb", ["kalab", "kilb", "kulb"], "🐶"], ["شَمْس", "shams", ["shamas", "shims", "shums"], "☀️"], ["قِرْد", "qird", ["qarad", "qurd", "qirad"], "🐒"], ["بَيْت", "bayt", ["bayat", "bit", "bayit"], "🏠"],
    ["دُبّ", "dubb", ["dub", "dabb", "dubab"], "🐻"], ["أُمّ", "umm", ["um", "amm", "umam"], "👩"], ["جَدّ", "jadd", ["jad", "judd", "jidd"], "👴"], ["قِطّ", "qitt", ["qit", "qatt", "qutt"], "🐱"]];
  const sukShadQ = () => { const w = R(SS), p = latOpts(w[1], w[2]); return AR9.Q("ss:" + w[1], `<span class="emo">${w[3]}</span><div class="word">${AR9.A(w[0])}</div>` + q(T("كيف تُقرأ هذه الكلمة؟")), p.opts, p.ans); };
  const sukCards = () => [
    AR9.card(`<h2>${T("السكون")}</h2><div class="forms"><div><span class="ar">بْ</span><small>b</small></div><div><span class="ar">كَلْب</span><small>kalb</small></div></div><p>${T("السكون ( ْ ) يعني أن الحرف بلا حركة: نقرؤه ساكناً ونصله بما بعده.")}</p>`),
    AR9.card(`<h2>${T("الشدّة")}</h2><div class="forms"><div><span class="ar">دُبّ</span><small>dubb</small></div><div><span class="ar">أُمّ</span><small>umm</small></div></div><p>${T("الشدّة ( ّ ) تعني أن الحرف مكرَّر: حرف ساكن ثم حرف متحرك. نقرؤه مرتين وبصوت أقوى.")}</p>`),
  ];

  // ---- تنوين
  const TN = [["كِتَابٌ", "kitaabun", "ـٌ"], ["كِتَابًا", "kitaaban", "ـً"], ["كِتَابٍ", "kitaabin", "ـٍ"], ["بَيْتٌ", "baytun", "ـٌ"], ["بَيْتًا", "baytan", "ـً"], ["بَيْتٍ", "baytin", "ـٍ"], ["وَلَدٌ", "waladun", "ـٌ"], ["وَلَدًا", "waladan", "ـً"], ["وَلَدٍ", "waladin", "ـٍ"]];
  const tanQ = () => { const w = R(TN), base = w[1].replace(/(un|an|in)$/, ""), wr = ["un", "an", "in"].map((s) => base + s).filter((x) => x !== w[1]).concat([base + "a"]);
    const p = latOpts(w[1], wr); return AR9.Q("tn:" + w[1], bigq(w[0]) + q(T("كيف تُقرأ هذه الكلمة؟")), p.opts, p.ans); };
  const tanCards = () => [AR9.card(`<h2>${T("التنوين")}</h2><div class="forms"><div><span class="ar">كِتَابٌ</span><small>-un</small></div><div><span class="ar">كِتَابًا</span><small>-an</small></div><div><span class="ar">كِتَابٍ</span><small>-in</small></div></div>
    <p>${T("التنوين صوت «n» ساكن في آخر الاسم: نسمعه ولا نكتبه حرفاً.")}</p>`)];

  // ---- مدود
  const LONG = [["ا", FA, "aa"], ["و", DA, "uu"], ["ي", KA, "ii"]];
  const longQ = () => { const c = R(SYL), v = R(LONG), right = sd(c) + v[2], wr = [sd(c) + (v[2] === "aa" ? "a" : v[2] === "uu" ? "u" : "i"), sd(c) + R(LONG.filter((x) => x !== v))[2], sd(R(SYL.filter((y) => y !== c))) + v[2]];
    const p = latOpts(right, wr); return AR9.Q("lg:" + c + v[2], bigq(c + v[1] + v[0]) + q(T("كيف يُقرأ هذا المقطع؟")), p.opts, p.ans); };
  const shortLong = () => { const c = R(SYL), v = R(LONG), isLong = Math.random() < .5, s = isLong ? c + v[1] + v[0] : c + v[1];
    return AR9.Q("sl:" + s, bigq(s) + q(T("هل الصوت قصير أم طويل؟")), [T("قصير"), T("طويل")], isLong ? 1 : 0, { optsCls: "txt" }); };
  const LW = [["بَاب", "baab", ["bab", "baabi", "buub"]], ["نُور", "nuur", ["nur", "naar", "noor"]], ["فِيل", "feel", ["fil", "fiil", "fal"]], ["دَار", "daar", ["dar", "duur", "diir"]], ["سُور", "suur", ["sur", "saar", "siir"]], ["ذِيب", "dheeb", ["dhib", "dhaab", "dhuub"]]];
  const longWord = () => { const w = R(LW), alt = w[1] === "feel" ? "fiil" : null, p = latOpts(w[1], w[2].filter((x) => x !== w[1] && x !== alt)); return AR9.Q("lw2:" + w[1], bigq(w[0]) + q(T("كيف تُقرأ هذه الكلمة؟")), p.opts, p.ans); };
  const longCards = () => LONG.map((v) => AR9.card(`<h2>${T(v[0] === "ا" ? "المدّ بالألف" : v[0] === "و" ? "المدّ بالواو" : "المدّ بالياء")}</h2>
    <div class="forms"><div><span class="ar">بَ</span><small>ba</small></div><div><span class="ar">${"ب" + v[1] + v[0]}</span><small>b${v[2]}</small></div></div><p>${T("الحرف الطويل يُمدّ صوته ضعف القصير تقريباً.")}</p>`));

  // ---- شمسية وقمرية
  const SUN = [["الشَّمْس", "ash-shams"], ["النَّجْمَة", "an-najma"], ["الدَّرْس", "ad-dars"], ["الرَّجُل", "ar-rajul"], ["السَّمَك", "as-samak"], ["التُّفَّاحَة", "at-tuffaaha"], ["الطَّائِرَة", "at-taa'ira"], ["الصَّقْر", "as-saqr"]];
  const MOON = [["القَمَر", "al-qamar"], ["الكِتَاب", "al-kitaab"], ["البَيْت", "al-bayt"], ["الجَمَل", "al-jamal"], ["الفِيل", "al-feel"], ["المَوْز", "al-mawz"], ["الوَرْدَة", "al-warda"], ["العِنَب", "al-'inab"], ["الغَيْمَة", "al-ghayma"], ["الخُبْز", "al-khubz"]];
  const sunQ = () => { const sun = Math.random() < .5, w = R(sun ? SUN : MOON);
    return AR9.Q("sm:" + w[1], bigq(w[0]) + q(T("هل هذه الكلمة بحرف شمسي أم قمري؟")), [T("شمسي: اللام لا تُنطق"), T("قمري: اللام تُنطق")], sun ? 0 : 1, { optsCls: "txt" }); };
  const sunRead = () => { const sun = Math.random() < .5, w = R(sun ? SUN : MOON), base = w[1].split("-").slice(1).join("-");
    const wr = sun ? ["al-" + base, "il-" + base, base.replace(/-/g, "")] : ["a-" + base, "il-" + base, "ash-" + base];
    const p = latOpts(w[1], [...new Set(wr)].filter((x) => x !== w[1]).slice(0, 3));
    return AR9.Q("sr:" + w[1], bigq(w[0]) + q(T("كيف تُقرأ هذه الكلمة؟")), p.opts, p.ans); };
  const sunCards = () => [
    AR9.card(`<h2>${T("الحروف الشمسية والقمرية")}</h2><p>${T("بعد «ال»: إن جاء حرف شمسي لا تُنطق اللام ونكرّر الحرف الشمسي (الشَّمْس: ash-shams). وإن جاء حرف قمري ننطق اللام (القَمَر: al-qamar).")}</p>`),
    AR9.card(`<h2>${T("حروف شمسية")}</h2><div class="bigc ar" style="font-size:9vh">ت ث د ذ ر ز س ش ص ض ط ظ ل ن</div><div class="forms">${SUN.slice(0, 3).map((w) => `<div><span class="ar">${w[0]}</span><small>${w[1]}</small></div>`).join("")}</div>`),
    AR9.card(`<h2>${T("حروف قمرية")}</h2><div class="bigc ar" style="font-size:9vh">أ ب ج ح خ ع غ ف ق ك م ه و ي</div><div class="forms">${MOON.slice(0, 3).map((w) => `<div><span class="ar">${w[0]}</span><small>${w[1]}</small></div>`).join("")}</div>`),
  ];


  // ---- مخارج الحروف: رسم جانبي للفم والحلق مع نقطة المخرج، ولكل مخرج حروفه (التقسيم الكلاسيكي المبسّط)
  const Z = [
    { a: "أَقْصَى الحَلْق", en: "deepest throat", fr: "fond de la gorge", L: "ه", x: 300, y: 245 }, { a: "وَسَطُ الحَلْق", en: "middle of the throat", fr: "milieu de la gorge", L: "ع ح", x: 300, y: 200 },
    { a: "أَدْنَى الحَلْق", en: "upper throat", fr: "haut de la gorge", L: "غ خ", x: 300, y: 155 }, { a: "أَقْصَى اللِّسَان", en: "back of the tongue", fr: "fond de la langue", L: "ق ك", x: 255, y: 128 },
    { a: "وَسَطُ اللِّسَان", en: "middle of the tongue", fr: "milieu de la langue", L: "ج ش ي", x: 185, y: 100 }, { a: "حَافَّةُ اللِّسَان", en: "edge of the tongue", fr: "bord de la langue", L: "ض ل", x: 150, y: 122 },
    { a: "طَرَفُ اللِّسَان مَعَ اللِّثَة", en: "tongue tip at the gum ridge", fr: "pointe de la langue aux alvéoles", L: "ن ر ط د ت", x: 90, y: 105 }, { a: "طَرَفُ اللِّسَان مَعَ الثَّنَايَا", en: "tongue tip at the teeth", fr: "pointe de la langue aux dents", L: "ظ ذ ث", x: 58, y: 128 },
    { a: "صَفِيرُ الأَسْنَان", en: "whistling sounds", fr: "sons sifflants", L: "ص س ز", x: 70, y: 176 }, { a: "الشَّفَتَان", en: "the lips", fr: "les lèvres", L: "ب م و ف", x: 30, y: 156 },
  ].map((z) => ({ ...z, letters: z.L.split(" ") }));
  const zoneOf = (c) => Z.find((z) => z.letters.includes(c));
  const mouth = (z) => `<svg class="mouth" viewBox="0 0 340 290" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M296 124 L300 30 Q300 6 262 6 L112 6 Q44 6 36 70 L34 96 Q22 104 28 116 L26 200 Q26 226 52 238" fill="none" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/><path d="M52 108 Q150 62 250 98 L292 124" fill="none" stroke="#475569" stroke-width="5" stroke-linecap="round"/>
    <path d="M58 88 Q150 50 286 78 L296 124" fill="#e0f2fe" stroke="#94a3b8" stroke-width="3" opacity=".7"/>
    <rect x="46" y="110" width="12" height="26" rx="4" fill="#fff" stroke="#94a3b8" stroke-width="3"/><rect x="46" y="170" width="12" height="26" rx="4" fill="#fff" stroke="#94a3b8" stroke-width="3"/>
    <path d="M62 180 Q120 150 185 158 Q245 150 280 200 L282 250 L96 238 Z" fill="#fda4af" stroke="#be123c" stroke-width="3"/>
    <rect x="280" y="124" width="40" height="150" rx="14" fill="#fecdd3" stroke="#be123c" stroke-width="3" opacity=".6"/>
    <rect x="20" y="120" width="26" height="24" rx="12" fill="#f87171"/><rect x="20" y="166" width="26" height="24" rx="12" fill="#f87171"/>
    ${z ? `<circle cx="${z.x}" cy="${z.y}" r="17" fill="#fde047" stroke="#dc2626" stroke-width="5"/><circle cx="${z.x}" cy="${z.y}" r="6" fill="#dc2626"/>` : ""}</svg>`;
  const zname = (z) => G.term(z);
  const znameQ = () => { const c = R(AR9.letters.filter((x) => zoneOf(x.c))), z = zoneOf(c.c); return G.termQ("mz:" + c.c, `<div class="bigq ar">${c.c}</div>` + q(T("من أين يخرج صوت هذا الحرف؟")), Z, z, 4); };
  const zdiagQ = () => { const z = R(Z); return G.termQ("md:" + z.a, `<div class="mouthbox">${mouth(z)}</div>` + q(T("ما اسم هذا المخرج؟")), Z, z, 4); };
  const zletQ = () => { const z = R(Z), right = R(z.letters), wr = K.shuffle(AR9.letters.map((x) => x.c).filter((c) => zoneOf(c) && zoneOf(c) !== z)).slice(0, 3);
    return G.wordQ("ml:" + z.a + right, `<div class="mouthbox">${mouth(z)}</div><div class="q">${T("أيّ حرف يخرج من هذا المخرج؟")}</div>`, right, wr, { optsCls: "" }); };
  const zoneCards = () => [G.explain("مخارج الحروف", "لكل حرف مكان يخرج منه الصوت في الحلق أو اللسان أو الشفتين. الألف حرف مدّ يخرج من الجوف (فراغ الفم والحلق).", []), ...Z.map((z) => AR9.card(`<div class="zone"><div class="mouthbox">${mouth(z)}</div>
    <div class="zinfo"><div class="nm">${AR9.A(z.a)}</div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(z[K.lang] || z.en)}</div>`}<div class="zl">${z.letters.map((c) => `<span class="ar">${c}</span>`).join("")}</div></div></div>`))];

  const mk = (fns) => (n) => AR9.mix(fns, n);
  AR9.sec[2] = [
    { id: "vowels", ic: "🔠", ti: "الحركات القصيرة", learn: vowelCards, quiz: mk([shortQ, vowelOf, shortQ]) },
    { id: "sukshad", ic: "⏸️", ti: "السكون والشدّة", learn: sukCards, quiz: mk([sukShadQ]) },
    { id: "tanween", ic: "🔚", ti: "التنوين", learn: tanCards, quiz: mk([tanQ]) },
    { id: "long", ic: "〰️", ti: "المدود", learn: longCards, quiz: mk([longQ, shortLong, longWord]) },
    { id: "sunmoon", ic: "🌗", ti: "الحروف الشمسية والقمرية", learn: sunCards, quiz: mk([sunQ, sunRead, sunQ]) },
    { id: "zones", ic: "👄", ti: "مخارج الحروف", learn: zoneCards, quiz: mk([znameQ, zdiagQ, zletQ]) },
    { id: "test", ic: "🏁", ti: "اختبار المستوى 2", test: () => AR9.mix([shortQ, vowelOf, sukShadQ, tanQ, longQ, shortLong, longWord, sunQ, sunRead, znameQ, zletQ], 10) },
  ];
})();
