// قسم خاص: اللهجات العربية: عبارات متطابقة المعنى في الشامية والمصرية والخليجية والعراقية والمغربية (الدارجة)، مع ملاحظات ثقافية. الكتابة تقريبية (الإملاء غير موحّد).
(function () {
  const AR9 = window.AR9, K = window.K, G = AR9.G, T = (k, v) => K.t(k, v), R = G.R, q = G.q;
  const t = (a, en, fr) => ({ a, en, fr });
  const mix = (fns) => (n) => AR9.mix(fns, n);
  const D = { lv: t("الشَّامِيَّة", "Levantine", "levantin"), eg: t("المِصْرِيَّة", "Egyptian", "égyptien"), gu: t("الخَلِيجِيَّة", "Gulf", "du Golfe"), iq: t("العِرَاقِيَّة", "Iraqi", "irakien"), ma: t("المَغْرِبِيَّة (الدَّارِجَة)", "Moroccan (Darija)", "marocain (darija)") };
  const KEYS = ["lv", "eg", "gu", "iq", "ma"];
  // لكل مفهوم: المعنى، والفصحى، ثم [العبارة، النطق] لكل لهجة
  const C = [
    { en: "How are you?", fr: "Comment vas-tu ?", fu: ["كَيْفَ حَالُكَ؟", "kayfa haaluka"], lv: ["كِيفَك؟", "kiifak"], eg: ["إِزَّيَّك؟", "izzayyak"], gu: ["وِشْ أَخْبَارَك؟", "wish akhbaarak"], iq: ["شْلُونَك؟", "shloonak"], ma: ["لَاباس؟", "labaas"] },
    { en: "Thank you", fr: "Merci", fu: ["شُكْرًا", "shukran"], lv: ["يِسْلَمُو", "yislamu"], eg: ["مُتْشَكِّر", "mutshakkir"], gu: ["مَشْكُور", "mashkuur"], iq: ["مَمْنُون", "mamnuun"], ma: ["شُكْرًا بَزَّاف", "shukran bzzaf"] },
    { en: "What do you want?", fr: "Que veux-tu ?", fu: ["مَاذَا تُرِيدُ؟", "maadhaa tureedu"], lv: ["شُو بِدَّك؟", "shu biddak"], eg: ["عَايِز إِيه؟", "'aayiz eih"], gu: ["وِشْ تَبِي؟", "wish tabi"], iq: ["شِتْرِيد؟", "shitreed"], ma: ["شْنُو بْغِيتِي؟", "shnu bghiti"] },
    { en: "How much is this?", fr: "Combien ça coûte ?", fu: ["بِكَمْ هَذَا؟", "bikam haadhaa"], lv: ["قَدِّيش هَادَا؟", "addeesh haada"], eg: ["بِكَام ده؟", "bikaam da"], gu: ["كَمْ سِعْرُه؟", "kam si'ruh"], iq: ["بِيش هَذَا؟", "beesh haadha"], ma: ["بِشْحَال هَادَا؟", "bshhaal haada"] },
    { en: "Now", fr: "Maintenant", fu: ["الآنَ", "al-aan"], lv: ["هَلَّأ", "halla'"], eg: ["دِلْوَقْتِي", "dilwa'ti"], gu: ["الحِين", "al-heen"], iq: ["هَسَّه", "hassa"], ma: ["دَابَا", "daba"] },
    { en: "What?", fr: "Quoi ?", fu: ["مَاذَا؟", "maadhaa"], lv: ["شُو؟", "shu"], eg: ["إِيه؟", "eih"], gu: ["وِشْ؟", "wish"], iq: ["شِنُو؟", "shinu"], ma: ["آش؟", "aash"] },
    { en: "Very / a lot", fr: "Très / beaucoup", fu: ["كَثِيرًا", "katheeran"], lv: ["كْتِير", "ktiir"], eg: ["أَوِي", "awi"], gu: ["مَرَّة", "marra"], iq: ["هَوَايَة", "hawaaya"], ma: ["بَزَّاف", "bzzaf"] },
  ];
  AR9.words.push(...C.flatMap((c) => KEYS.map((k) => ({ a: c[k][0], t: c[k][1], en: c.en + " (" + D[k].en + ")", fr: c.fr + " (" + D[k].fr + ")", e: "🗺️", lv: 10 }))));
  const dn = (k) => G.term(D[k]);
  const dpool = KEYS.map((k) => D[k]);
  const ph = (c, k) => `<span class="ar">${K.esc(AR9.V(c[k][0]))}</span>${AR9.LT(c[k][1])}`;
  const which = () => { const c = R(C), k = R(KEYS); return G.termQ("dw:" + c.en + k, `<div class="word">${ph(c, k)}</div>` + (K.lang === "ar" ? "" : `<div class="tl"><small>${K.esc(K.lang === "fr" ? c.fr : c.en)}</small></div>`) + q(T("في أي لهجة تُقال هذه العبارة؟")), dpool, D[k], 5); };
  const how = () => { const c = R(C), k = R(KEYS), right = c[k][0], wr = KEYS.filter((x) => x !== k).map((x) => c[x][0]);
    return G.wordQ("dh:" + c.en + k, `<div class="word">${AR9.A(c.fu[0])}</div>` + (K.lang === "ar" ? "" : `<div class="tl"><small>${K.esc(K.lang === "fr" ? c.fr : c.en)}</small></div>`) + q(T("كيف تُقال في اللهجة التالية؟") + ` <b>${K.esc(AR9.V(D[k].a))}</b>`), right, K.shuffle(wr).slice(0, 3)); };
  const fus = () => { const c = R(C), k = R(KEYS), others = C.filter((x) => x !== c).map((x) => x.fu[0]);
    return G.wordQ("df:" + c.en + k, `<div class="word">${ph(c, k)}</div>` + q(T("ما العبارة المقابلة في الفصحى؟")), c.fu[0], K.shuffle(others).slice(0, 3)); };
  const compare = () => C.map((c) => AR9.card(`<div class="cmp"><div class="cmph"><span class="ar">${AR9.V(c.fu[0])}</span>${K.lang === "ar" ? "" : `<small>${K.esc(K.lang === "fr" ? c.fr : c.en)}</small>`}</div>
    ${KEYS.map((k) => `<div class="cmpr"><span class="cmpd">${K.esc(AR9.V(D[k].a))}${K.lang === "ar" ? "" : ` · ${K.esc(D[k][K.lang] || D[k].en)}`}</span>${ph(c, k)}</div>`).join("")}</div>`));
  // ملاحظات ثقافية
  const NT = [["lv", "الشامية يتحدث بها أهل سوريا ولبنان والأردن وفلسطين.", "أيّ لهجة يتحدث بها أهل سوريا ولبنان والأردن وفلسطين؟"], ["eg", "المصرية مفهومة في كل بلد عربي تقريباً لأن كثيراً من الأفلام والمسلسلات تُنتَج بها.", "أيّ لهجة اشتهرت بالأفلام والمسلسلات؟"],
    ["gu", "الخليجية يتحدث بها أهل دول الخليج، ولكل بلد فيها اختلافات صغيرة.", "أيّ لهجة يتحدث بها أهل دول الخليج؟"], ["iq", "العراقية قريبة من الخليجية لكن لها كلمات خاصة بها مثل «هَسَّه» و«هَوَايَة».", "أيّ لهجة فيها كلمة «هَسَّه» بمعنى «الآن»؟"],
    ["ma", "الدارجة المغربية تخلط العربية بالأمازيغية والفرنسية والإسبانية، وقد تبدو بعيدة عن لهجات المشرق.", "أيّ لهجة تخلط العربية بالأمازيغية والفرنسية؟"]];
  const ntQ = () => { const n = R(NT); return G.termQ("nt:" + n[0], q(T(n[2])), dpool, D[n[0]], 5); };
  const ntCards = () => [G.explain("الفصحى والعامية", "الفصحى لغة الكتابة والأخبار والمدرسة ويفهمها العرب جميعاً. والعامية لغة الحديث اليومي وتختلف من بلد إلى آخر.", []), ...NT.map((n) => G.explain(K.lang === "ar" ? D[n[0]].a : D[n[0]][K.lang] || D[n[0]].en, n[1], []))];
  AR9.sec[10] = [
    { id: "compare", ic: "🔀", ti: "عبارات متطابقة المعنى", learn: compare, quiz: mix([which, how, fus, how]) },
    { id: "who", ic: "🕵️", ti: "في أي لهجة تُقال؟", learn: compare, quiz: mix([which, which, fus]) },
    { id: "culture", ic: "🌍", ti: "ملاحظات ثقافية", learn: ntCards, quiz: mix([ntQ]) },
    { id: "test", ic: "🏁", ti: "اختبار اللهجات", test: () => AR9.mix([which, how, fus, ntQ], 10) },
  ];
})();
