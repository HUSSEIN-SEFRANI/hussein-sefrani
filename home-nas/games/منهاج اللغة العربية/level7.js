// المستوى 7: الإعراب (الصفوف 8–10): الحالات والعلامات الأصلية والفرعية، إعراب المضارع، وتدريب تفاعلي: الكلمة الملوّنة ما موقعها الإعرابي؟
(function () {
  const AR9 = window.AR9, K = window.K, G = AR9.G, T = (k, v) => K.t(k, v), R = G.R, q = G.q;
  const t = (a, en, fr) => ({ a, en, fr });
  const mix = (fns) => (n) => AR9.mix(fns, n);
  const ex = (a, en, fr) => ({ a, t: "", en, fr });
  const S = (id, ic, ti, learn, quiz) => ({ id, ic, ti, learn, quiz });

  // ---- 1) الحالات والعلامات الأصلية
  const CS = { r: t("مَرْفُوع", "nominative (raf')", "nominatif (raf')"), n: t("مَنْصُوب", "accusative (nasb)", "accusatif (nasb)"), j: t("مَجْرُور", "genitive (jarr)", "génitif (jarr)") };
  const SG = { r: t("الضَّمَّة", "damma", "damma"), n: t("الفَتْحَة", "fatha", "fatha"), j: t("الكَسْرَة", "kasra", "kasra") };
  const CW = [["الطَّالِبُ", "r"], ["الطَّالِبَ", "n"], ["الطَّالِبِ", "j"], ["الكِتَابُ", "r"], ["الكِتَابَ", "n"], ["الكِتَابِ", "j"], ["المُعَلِّمُ", "r"], ["المُعَلِّمَ", "n"], ["المُعَلِّمِ", "j"], ["البَيْتُ", "r"], ["البَيْتَ", "n"], ["البَيْتِ", "j"]];
  const caseQ = () => { const w = R(CW); return G.termQ("cs:" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T("ما حالة إعراب هذه الكلمة؟")), Object.values(CS), CS[w[1]], 3); };
  const signQ = () => { const w = R(CW); return G.termQ("sg:" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T("ما علامة إعراب هذه الكلمة؟")), Object.values(SG), SG[w[1]], 3); };
  const caseCards = () => [G.explain("حالات الاسم الثلاث", "الاسم المفرد يتغير آخره بحسب موقعه: رفع بالضمة، ونصب بالفتحة، وجر بالكسرة.", [ex("جَاءَ الطَّالِبُ", "The student came (raf').", "L'étudiant est venu (raf')."), ex("رَأَيْتُ الطَّالِبَ", "I saw the student (nasb).", "J'ai vu l'étudiant (nasb)."), ex("مَرَرْتُ بِالطَّالِبِ", "I passed by the student (jarr).", "Je suis passé près de l'étudiant (jarr).")])];

  // ---- 2) العلامات الفرعية
  const SU = { w: t("الوَاو", "waw", "waw"), y: t("اليَاء", "yaa'", "yaa'"), a: t("الأَلِف", "alif", "alif"), d: t("الضَّمَّة", "damma", "damma"), k: t("الكَسْرَة", "kasra", "kasra") };
  const SW = [["المُعَلِّمُونَ", "w"], ["المُعَلِّمِينَ", "y"], ["المُعَلِّمَانِ", "a"], ["المُعَلِّمَيْنِ", "y"], ["المُعَلِّمَاتُ", "d"], ["المُعَلِّمَاتِ", "k"], ["أَبُوكَ", "w"], ["أَبَاكَ", "a"], ["أَبِيكَ", "y"]];
  const subQ = () => { const w = R(SW); return G.termQ("sb:" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T("ما علامة إعراب هذه الكلمة؟")), Object.values(SU), SU[w[1]], 4); };
  const subCards = () => [G.explain("جمع المذكر السالم والمثنى", "المثنى يُرفع بالألف (المعلمان) وينصب ويجر بالياء (المعلمين). جمع المذكر السالم يُرفع بالواو (المعلمون) وينصب ويجر بالياء (المعلمين).", [ex("جَاءَ المُعَلِّمُونَ", "The teachers came.", "Les professeurs sont venus."), ex("رَأَيْتُ المُعَلِّمِينَ", "I saw the teachers.", "J'ai vu les professeurs.")]),
    G.explain("جمع المؤنث السالم والأسماء الخمسة", "جمع المؤنث السالم: يُرفع بالضمة وينصب ويجر بالكسرة. الأسماء الخمسة (أب، أخ…): ترفع بالواو، وتنصب بالألف، وتجر بالياء.", [ex("أَبُوكَ", "your father (raf')", "ton père (raf')"), ex("أَبَاكَ", "your father (nasb)", "ton père (nasb)"), ex("أَبِيكَ", "your father (jarr)", "ton père (jarr)")])];

  // ---- 3) إعراب الأفعال المضارعة
  const MD = { r: t("مَرْفُوع بِالضَّمَّة", "nominative (damma)", "indicatif (damma)"), n: t("مَنْصُوب بِالفَتْحَة", "subjunctive (fatha)", "subjonctif (fatha)"), j: t("مَجْزُوم بِالسُّكُون", "jussive (sukun)", "apocopé (soukoun)") };
  const MV = [["يَذْهَبُ سَامِي", 0, "r"], ["لَنْ يَذْهَبَ سَامِي", 1, "n"], ["لَمْ يَذْهَبْ سَامِي", 1, "j"], ["تَكْتُبُ سَارَةُ الرِّسَالَةَ", 0, "r"], ["لَنْ تَكْتُبَ سَارَةُ الرِّسَالَةَ", 1, "n"], ["لَمْ تَكْتُبْ سَارَةُ الرِّسَالَةَ", 1, "j"]];
  const moodQ = () => { const s = R(MV); return G.termQ("md:" + s[0], G.sent(s[0], s[1]) + q(T("ما حالة إعراب الفعل الملوّن؟")), Object.values(MD), MD[s[2]], 3); };
  const moodCards = () => [G.explain("إعراب الفعل المضارع", "المضارع مرفوع بالضمة في الأصل. بعد «لن» ينصب بالفتحة، وبعد «لم» يُجزم بالسكون.", [ex("يَذْهَبُ سَامِي", "Sami goes.", "Sami va."), ex("لَنْ يَذْهَبَ سَامِي", "Sami will not go.", "Sami n'ira pas."), ex("لَمْ يَذْهَبْ سَامِي", "Sami did not go.", "Sami n'est pas allé.")])];

  // ---- 4–5) تدريب إعرابي: الكلمة الملوّنة ما موقعها؟
  const LB = {
    fa: t("فَاعِل مَرْفُوع", "subject (doer), nominative", "sujet (agent), nominatif"), mf: t("مَفْعُول بِهِ مَنْصُوب", "direct object, accusative", "complément d'objet, accusatif"),
    jr: t("اسْم مَجْرُور بِحَرْفِ الجَرّ", "noun in the genitive after a preposition", "nom au génitif après une préposition"), mi: t("مُضَاف إِلَيْهِ مَجْرُور", "second term of an idafa, genitive", "complément du nom (idafa), génitif"),
    na: t("نَعْت صِفَة", "adjective (qualifier)", "adjectif qualificatif"), ha: t("حَال مَنْصُوب", "circumstantial accusative (hal)", "complément de manière (hal), accusatif"),
    mb: t("مُبْتَدَأ مَرْفُوع", "subject of a nominal sentence, nominative", "sujet de la phrase nominale, nominatif"), kh: t("خَبَر مَرْفُوع", "predicate, nominative", "prédicat, nominatif"),
    kk: t("خَبَر كَانَ مَنْصُوب", "predicate of kana, accusative", "prédicat de kana, accusatif"), ii: t("اسْم إِنَّ مَنْصُوب", "subject of inna, accusative", "sujet de inna, accusatif"),
  };
  const VERBAL = [["كَتَبَ الطَّالِبُ الدَّرْسَ", 1, "fa"], ["كَتَبَ الطَّالِبُ الدَّرْسَ", 2, "mf"], ["أَكَلَ الوَلَدُ التُّفَّاحَةَ", 1, "fa"], ["أَكَلَ الوَلَدُ التُّفَّاحَةَ", 2, "mf"], ["ذَهَبَ الأَوْلَادُ إِلَى المَدْرَسَةِ", 3, "jr"],
    ["هَذَا كِتَابُ الطَّالِبِ", 2, "mi"], ["رَأَيْتُ رَجُلًا كَرِيمًا", 2, "na"], ["جَاءَ الطَّالِبُ مُسْرِعًا", 2, "ha"], ["فَتَحَ الرَّجُلُ البَابَ", 2, "mf"], ["بَابُ البَيْتِ جَدِيدٌ", 2, "mi"]];
  const NOMINAL = [["الطَّالِبُ مُجْتَهِدٌ", 0, "mb"], ["الطَّالِبُ مُجْتَهِدٌ", 1, "kh"], ["البَيْتُ كَبِيرٌ", 0, "mb"], ["البَيْتُ كَبِيرٌ", 1, "kh"], ["كَانَ الجَوُّ جَمِيلًا", 2, "kk"], ["إِنَّ العِلْمَ نُورٌ", 1, "ii"], ["إِنَّ العِلْمَ نُورٌ", 2, "kh"], ["لَيْسَ الجَوُّ بَارِدًا", 2, "kk"]];
  const irQ = (list, pool, tag) => () => { const s = R(list), right = LB[s[2]], wrongs = pool.filter((k) => k !== s[2]).map((k) => LB[k]);
    return G.termQ(tag + ":" + s[0] + s[1], G.sent(s[0], s[1]) + q(T("ما إعراب الكلمة الملوّنة؟")), [right, ...K.shuffle(wrongs).slice(0, 3)], right, 4); };
  const irVerbal = irQ(VERBAL, ["fa", "mf", "jr", "mi", "na", "ha", "mb", "kh"], "iv"), irNominal = irQ(NOMINAL, ["mb", "kh", "kk", "ii", "fa", "mf", "ha", "na"], "in");
  const irCards = (list, keys) => () => keys.map((k) => { const s = list.find((x) => x[2] === k); return G.explain(LB[k].a, "", [ex(s[0], "", "")]); });
  const verbalCards = () => [G.explain("إعراب الجملة الفعلية", "الفاعل مرفوع بعد الفعل، والمفعول به منصوب، والاسم بعد حرف الجر مجرور، والمضاف إليه مجرور، والحال منصوب.", []), ...["fa", "mf", "jr", "mi", "na", "ha"].map((k) => { const s = VERBAL.find((x) => x[2] === k); return AR9.card(`${G.sent(s[0], s[1])}<p class="ar">${AR9.V(LB[k].a)}</p><p>${K.lang === "ar" ? "" : K.esc(LB[k][K.lang] || LB[k].en)}</p>`); })];
  const nominalCards = () => [G.explain("إعراب الجملة الاسمية", "المبتدأ والخبر مرفوعان. بعد «كان» يُرفع الاسم ويُنصب الخبر، وبعد «إنّ» يُنصب الاسم ويُرفع الخبر.", []), ...["mb", "kh", "kk", "ii"].map((k) => { const s = NOMINAL.find((x) => x[2] === k); return AR9.card(`${G.sent(s[0], s[1])}<p class="ar">${AR9.V(LB[k].a)}</p><p>${K.lang === "ar" ? "" : K.esc(LB[k][K.lang] || LB[k].en)}</p>`); })];

  AR9.sec[7] = [
    S("cases", "🔄", "حالات الاسم وعلاماته الأصلية", caseCards, mix([caseQ, signQ])), S("sub", "🔀", "العلامات الفرعية", subCards, mix([subQ])), S("mood", "⏩", "إعراب الفعل المضارع", moodCards, mix([moodQ])),
    S("verbal", "👆", "تدريب: إعراب الجملة الفعلية", verbalCards, mix([irVerbal])), S("nominal", "👆", "تدريب: إعراب الجملة الاسمية", nominalCards, mix([irNominal])),
    { id: "test", ic: "🏁", ti: "اختبار المستوى 7", test: () => AR9.mix([caseQ, signQ, subQ, moodQ, irVerbal, irNominal], 10) },
  ];
})();
