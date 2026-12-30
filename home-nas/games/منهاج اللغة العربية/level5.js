// المستوى 5: الجمل والأساليب (الصفوف 4–6): ضمائر، أدوات استفهام، جملة اسمية وفعلية، نفي، حروف جر، عربية الحياة اليومية (للمقيمين في أوروبا).
(function () {
  const AR9 = window.AR9, K = window.K, T = (k, v) => K.t(k, v);
  const R = (a) => a[(Math.random() * a.length) | 0];
  const V = (items, o) => AR9.vocab(items, Object.assign({ lv: 5 }, o || {}));
  const I = (a, t, en, fr, x = {}) => Object.assign({ a, t, en, fr }, x);
  const q = (t) => `<div class="q">${t}</div>`;
  const tx = (o) => (K.lang === "ar" ? "" : `<small>${K.esc(o[K.lang] || o.en)}</small>`);
  const fourOf = (arr, it) => { const all = K.shuffle([it, ...K.shuffle(arr.filter((x) => x !== it)).slice(0, 3)]); return { all, ans: all.indexOf(it) }; };

  const pronouns = V([I("أَنَا", "ana", "I", "je"), I("أَنْتَ", "anta", "you (male)", "tu (masculin)"), I("أَنْتِ", "anti", "you (female)", "tu (féminin)"), I("هُوَ", "huwa", "he", "il"), I("هِيَ", "hiya", "she", "elle"),
    I("نَحْنُ", "nahnu", "we", "nous"), I("أَنْتُمْ", "antum", "you (plural)", "vous"), I("هُمْ", "hum", "they", "ils")], { noPic: true });

  // أدوات الاستفهام: حوارات قصيرة تحدد الأداة بالجواب
  const QW = [["مَا", "maa", "what", "quoi / que"], ["مَنْ", "man", "who", "qui"], ["أَيْنَ", "ayna", "where", "où"], ["مَتَى", "mataa", "when", "quand"], ["كَيْفَ", "kayfa", "how", "comment"], ["لِمَاذَا", "limaadhaa", "why", "pourquoi"], ["كَمْ", "kam", "how many / how much", "combien"], ["هَلْ", "hal", "(yes/no question)", "(question oui/non)"]];
  const DLG = [["___ اسْمُكَ؟", "أَحْمَدُ.", "What is your name?", "Comment t'appelles-tu ?", "مَا"], ["___ هَذَا؟", "صَدِيقِي.", "Who is this?", "Qui est-ce ?", "مَنْ"], ["___ تَذْهَبُ؟", "إِلَى المَدْرَسَةِ.", "Where are you going?", "Où vas-tu ?", "أَيْنَ"],
    ["___ تَصِلُ؟", "غَدًا.", "When do you arrive?", "Quand arrives-tu ?", "مَتَى"], ["___ حَالُكَ؟", "بِخَيْرٍ.", "How are you?", "Comment vas-tu ?", "كَيْفَ"], ["___ تَدْرُسُ العَرَبِيَّةَ؟", "لِأَنَّنِي أُحِبُّ اللُّغَاتِ.", "Why do you study Arabic?", "Pourquoi étudies-tu l'arabe ?", "لِمَاذَا"],
    ["___ عُمْرُكَ؟", "عِشْرُونَ سَنَةً.", "How old are you?", "Quel âge as-tu ?", "كَمْ"], ["___ أَنْتَ مِنَ المَغْرِبِ؟", "نَعَمْ.", "Are you from Morocco?", "Es-tu du Maroc ?", "هَلْ"]];
  const qwItems = V(QW.map((x) => I(x[0], x[1], x[2], x[3])), { noPic: true });
  const dlgQ = () => { const d = R(DLG), right = QW.find((x) => x[0] === d[4]), p = fourOf(QW, right);
    return AR9.Q("dl:" + d[4], `<div class="dlg"><div class="ar">${AR9.V(d[0].replace("___", "…… "))}</div><div class="ar a2">${AR9.V(d[1])}</div></div>` + (K.lang === "ar" ? "" : `<div class="tl"><small>${K.esc(K.lang === "fr" ? d[3] : d[2])}</small></div>`) + q(T("اختر أداة الاستفهام المناسبة")),
      p.all.map((x) => AR9.A(x[0])), p.ans, { optsCls: "txt" }); };
  qwItems.makers.push(dlgQ, dlgQ);
  const qwCards = () => qwItems.learn().concat(DLG.map((d) => AR9.card(`<div class="dlg"><div class="ar">${AR9.V(d[0].replace("___", d[4]))}</div><div class="ar a2">${AR9.V(d[1])}</div></div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(K.lang === "fr" ? d[3] : d[2])}</div>`}`)));

  // جملة اسمية وفعلية
  const SN = [["العِلْمُ نُورٌ", "al-'ilmu nuurun", "Knowledge is light.", "La connaissance est lumière.", "n"], ["الشَّمْسُ سَاطِعَةٌ", "ash-shamsu saati'atun", "The sun is bright.", "Le soleil est éclatant.", "n"], ["البَيْتُ كَبِيرٌ", "al-baytu kabeerun", "The house is big.", "La maison est grande.", "n"],
    ["كَتَبَ الطَّالِبُ الدَّرْسَ", "kataba at-taalibu ad-darsa", "The student wrote the lesson.", "L'étudiant a écrit la leçon.", "v"], ["ذَهَبَ أَحْمَدُ إِلَى المَدْرَسَةِ", "dhahaba ahmadu ilaa al-madrasati", "Ahmad went to school.", "Ahmad est allé à l'école.", "v"],
    ["يَقْرَأُ الوَلَدُ الكِتَابَ", "yaqra'u al-waladu al-kitaaba", "The boy reads the book.", "Le garçon lit le livre.", "v"], ["أَكَلَتْ فَاطِمَةُ التُّفَّاحَةَ", "akalat faatimatu at-tuffaaha", "Fatima ate the apple.", "Fatima a mangé la pomme.", "v"], ["القَمَرُ جَمِيلٌ", "al-qamaru jameelun", "The moon is beautiful.", "La lune est belle.", "n"]];
  const nvQ = () => { const s = R(SN); return AR9.Q("nv:" + s[1], `<div class="word">${AR9.A(s[0])}</div><div class="tl">${AR9.LT(s[1])}</div>` + q(T("هل هذه جملة اسمية أم فعلية؟")), [T("اسمية: تبدأ باسم"), T("فعلية: تبدأ بفعل")], s[4] === "n" ? 0 : 1, { optsCls: "txt" }); };
  const nvMean = () => { if (K.lang === "ar") return null; const s = R(SN), p = fourOf(SN, s);
    return AR9.Q("nm:" + s[1], `<div class="word">${AR9.A(s[0])}</div>` + q(T("ما معنى هذه الجملة؟")), p.all.map((x) => `<span class="ml2">${K.esc(K.lang === "fr" ? x[3] : x[2])}</span>`), p.ans, { optsCls: "wide" }); };
  const nvCards = () => [AR9.card(`<h2>${T("الجملة الاسمية")}</h2><div class="word">${AR9.A("العِلْمُ نُورٌ")}</div><p>${T("تبدأ باسم (المبتدأ) ثم الخبر.")}</p>`), AR9.card(`<h2>${T("الجملة الفعلية")}</h2><div class="word">${AR9.A("كَتَبَ الطَّالِبُ الدَّرْسَ")}</div><p>${T("تبدأ بفعل ثم الفاعل ثم المفعول به.")}</p>`)]
    .concat(SN.map((s) => AR9.card(`<div class="word">${AR9.A(s[0])}</div><div>${AR9.LT(s[1])}</div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(K.lang === "fr" ? s[3] : s[2])}</div>`}<div class="snd2">${T(s[4] === "n" ? "جملة اسمية" : "جملة فعلية")}</div>`)));

  // النفي
  const NG = [["لَسْتُ طَالِباً", "lastu taaliban", "I am not a student.", "Je ne suis pas étudiant.", "لَيْسَ"], ["لَا أَعْرِفُ", "laa a'rifu", "I do not know.", "Je ne sais pas.", "لَا"], ["لَمْ أَذْهَبْ", "lam adhhab", "I did not go.", "Je ne suis pas allé.", "لَمْ"],
    ["لَنْ أَذْهَبَ", "lan adhhaba", "I will not go.", "Je n'irai pas.", "لَنْ"], ["مَا رَأَيْتُ أَحَداً", "maa ra'aytu ahadan", "I saw no one.", "Je n'ai vu personne.", "مَا"]];
  const PART = [["لَيْسَ", "نفي الجملة الاسمية"], ["لَا", "نفي الفعل في الحاضر"], ["لَمْ", "نفي الماضي"], ["لَنْ", "نفي المستقبل"], ["مَا", "نفي الماضي أو الحاضر"]];
  const ngPartQ = () => { const s = R(NG), right = PART.find((x) => x[0] === s[4]), p = fourOf(PART, right);
    return AR9.Q("ng:" + s[1], `<div class="word">${AR9.A(s[0])}</div>` + q(T("ما أداة النفي في هذه الجملة؟")), p.all.map((x) => AR9.A(x[0])), p.ans, { optsCls: "txt" }); };
  const ngRuleQ = () => { const r = R([["لَنْ", "ما أداة نفي المستقبل؟"], ["لَمْ", "ما أداة نفي الماضي؟"], ["لَيْسَ", "ما أداة نفي الجملة الاسمية؟"]]), p = fourOf(PART, PART.find((x) => x[0] === r[0]));
    return AR9.Q("nr:" + r[0], q(T(r[1])), p.all.map((x) => AR9.A(x[0])), p.ans, { optsCls: "txt" }); };
  const neg = V(NG.map((x) => I(x[0], x[1], x[2], x[3])), { noPic: true });
  neg.makers.push(ngPartQ, ngRuleQ);
  const ngCards = () => PART.map((p) => AR9.card(`<div class="bigc ar">${AR9.V(p[0])}</div><p>${T(p[1])}</p>`)).concat(neg.learn());

  // حروف الجر
  const PR = [["فِي", "fii", "in", "dans / en"], ["عَلَى", "'alaa", "on", "sur"], ["إِلَى", "ilaa", "to", "vers / à"], ["مِنْ", "min", "from", "de"], ["مَعَ", "ma'a", "with", "avec"]];
  const FILL = [["الحَلِيبُ ___ الكَأْسِ", "فِي", "The milk is ___ the glass.", "Le lait est ___ le verre.", "🥛"], ["الكِتَابُ ___ الطَّاوِلَةِ", "عَلَى", "The book is ___ the table.", "Le livre est ___ la table.", "📖"], ["أَذْهَبُ ___ المَدْرَسَةِ", "إِلَى", "I go ___ school.", "Je vais ___ l'école.", "🏫"],
    ["أَسْكُنُ ___ أُسْرَتِي", "مَعَ", "I live ___ my family.", "J'habite ___ ma famille.", "🏠"], ["السَّمَكُ ___ المَاءِ", "فِي", "The fish is ___ the water.", "Le poisson est ___ l'eau.", "🐟"], ["المِفْتَاحُ ___ البَابِ", "عَلَى", "The key is ___ the door.", "La clé est ___ la porte.", "🔑"], ["ذَهَبْنَا ___ المَطَارِ", "إِلَى", "We went ___ the airport.", "Nous sommes allés ___ l'aéroport.", "✈️"]];
  const fillQ = () => { const f = R(FILL), pool = PR.filter((x) => x[0] !== "مِنْ"), right = pool.find((x) => x[0] === f[1]), p = fourOf(pool, right);
    return AR9.Q("pf:" + f[0], `<span class="emo">${f[4]}</span><div class="word">${AR9.V(f[0]).replace("___", "…… ")}</div>` + (K.lang === "ar" ? "" : `<div class="tl"><small>${K.esc(K.lang === "fr" ? f[3] : f[2])}</small></div>`) + q(T("اختر حرف الجر المناسب")), p.all.map((x) => AR9.A(x[0])), p.ans, { optsCls: "txt" }); };
  const prep = V(PR.map((x) => I(x[0], x[1], x[2], x[3])), { noPic: true });
  prep.makers.push(fillQ, fillQ, fillQ);
  const prCards = () => prep.learn().concat(FILL.slice(0, 5).map((f) => AR9.card(`<div class="vbig emo">${f[4]}</div><div class="word">${AR9.V(f[0]).replace("___", `<span class="hl">${AR9.V(f[1])}</span>`)}</div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc((K.lang === "fr" ? f[3] : f[2]).replace("___", ""))}</div>`}`)));

  // عربية الحياة اليومية في أوروبا
  const daily = V([I("مَرْحَباً", "marhaban", "Hello", "Bonjour", { e: "👋" }), I("صَبَاحُ الخَيْرِ", "sabaahu al-khayr", "Good morning", "Bonjour (le matin)", { e: "🌅" }), I("مَسَاءُ الخَيْرِ", "masaa'u al-khayr", "Good evening", "Bonsoir", { e: "🌆" }),
    I("كَيْفَ حَالُكَ؟", "kayfa haaluka", "How are you?", "Comment vas-tu ?", { e: "🙂" }), I("شُكْراً", "shukran", "Thank you", "Merci", { e: "🙏" }), I("بِكَمْ هَذَا؟", "bikam haadhaa", "How much is this?", "Combien ça coûte ?", { e: "💶" }),
    I("أُرِيدُ مَوْعِداً", "ureedu maw'idan", "I would like an appointment", "Je voudrais un rendez-vous", { e: "📅" }), I("أَيْنَ الصَّيْدَلِيَّةُ؟", "ayna as-saydaliyya", "Where is the pharmacy?", "Où est la pharmacie ?", { e: "💊" }),
    I("عِنْدِي أَلَمٌ فِي رَأْسِي", "'indii alamun fii ra'sii", "I have a pain in my head", "J'ai mal à la tête", { e: "🤕" }), I("هَلْ تَتَكَلَّمُ الإِنْجِلِيزِيَّةَ؟", "hal tatakallamu al-injiliziyya", "Do you speak English?", "Parlez-vous anglais ?", { e: "🗣️" }),
    I("لَا أَفْهَمُ", "laa afhamu", "I do not understand", "Je ne comprends pas", { e: "🤷" }), I("أَعِدْ مِنْ فَضْلِكَ", "a'id min fadlika", "Please repeat", "Répétez, s'il vous plaît", { e: "🔁" }), I("أَيْنَ مَحَطَّةُ القِطَارِ؟", "ayna mahattatu al-qitaar", "Where is the train station?", "Où est la gare ?", { e: "🚉" }),
    I("أُرِيدُ تَذْكِرَةً", "ureedu tadhkiratan", "I would like a ticket", "Je voudrais un billet", { e: "🎫" }), I("أَحْتَاجُ طَبِيباً", "ahtaaju tabeeban", "I need a doctor", "J'ai besoin d'un médecin", { e: "🩺" }), I("الحِسَابُ مِنْ فَضْلِكَ", "al-hisaabu min fadlika", "The bill, please", "L'addition, s'il vous plaît", { e: "🧾" })]);

  const S = (id, ic, ti, v, x = {}) => Object.assign({ id, ic, ti, learn: v.learn || v, quiz: v.quiz }, x);
  AR9.sec[5] = [
    S("pronouns", "🧍", "الضمائر", pronouns), S("qwords", "❓", "أدوات الاستفهام", { learn: qwCards, quiz: qwItems.quiz }),
    S("nomverb", "🧱", "الجملة الاسمية والفعلية", { learn: nvCards, quiz: (n) => AR9.mix([nvQ, nvMean, nvQ], n) }),
    S("negation", "🚫", "النفي", { learn: ngCards, quiz: neg.quiz }), S("prep", "📌", "حروف الجر", { learn: prCards, quiz: prep.quiz }), S("daily", "🏙️", "عربية الحياة اليومية", daily),
    { id: "test", ic: "🏁", ti: "اختبار المستوى 5", test: () => AR9.mix([...pronouns.makers, ...qwItems.makers, nvQ, nvMean, ...neg.makers, ...prep.makers, ...daily.makers].map((f) => () => f()), 10) },
  ];
})();
