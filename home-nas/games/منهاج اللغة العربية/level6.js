// المستوى 6: القواعد (الصفوف 5–8): اسم/فعل/حرف، مذكر/مؤنث، مفرد/مثنى/جمع، معرفة/نكرة، مبتدأ/خبر، فاعل/مفعول به، نعت وحال، إضافة، أزمنة الفعل، كان وإنّ.
(function () {
  const AR9 = window.AR9, K = window.K, G = AR9.G, T = (k, v) => K.t(k, v), R = G.R, q = G.q;
  const t = (a, en, fr) => ({ a, en, fr });
  const S = (id, ic, ti, learn, quiz) => ({ id, ic, ti, learn, quiz });
  const mix = (fns) => (n) => AR9.mix(fns, n);
  const ex = (a, tt, en, fr) => ({ a, t: tt, en, fr });

  // ---- 1) اسم وفعل وحرف
  const TY = { n: t("اسْم", "noun", "nom"), v: t("فِعْل", "verb", "verbe"), p: t("حَرْف", "particle", "particule") }, TYL = Object.values(TY);
  const POS = [["كِتَاب", "n"], ["مَدْرَسَة", "n"], ["وَلَد", "n"], ["شَجَرَة", "n"], ["بَيْت", "n"], ["كَتَبَ", "v"], ["ذَهَبَ", "v"], ["يَلْعَبُ", "v"], ["أَكَلَ", "v"], ["يَقْرَأُ", "v"], ["فِي", "p"], ["عَلَى", "p"], ["مِنْ", "p"], ["إِلَى", "p"], ["هَلْ", "p"]];
  const posQ = () => { const w = R(POS); return G.termQ("ps:" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T("ما نوع هذه الكلمة؟")), TYL, TY[w[1]], 3); };
  const posCards = () => [G.explain("الاسم", "الاسم يدل على إنسان أو حيوان أو شيء أو مكان.", [ex("كِتَاب", "", "book", "livre"), ex("مَدْرَسَة", "", "school", "école")]),
    G.explain("الفعل", "الفعل يدل على عمل أو حدث مرتبط بزمن.", [ex("كَتَبَ", "", "he wrote", "il a écrit"), ex("يَقْرَأُ", "", "he reads", "il lit")]),
    G.explain("الحرف", "الحرف لا معنى له وحده، بل يربط الكلمات.", [ex("فِي", "", "in", "dans"), ex("هَلْ", "", "(question)", "(question)")])];

  // ---- 2) مذكر ومؤنث
  const GN = [["وَلَد", "m", "boy", "garçon"], ["كِتَاب", "m", "book", "livre"], ["قَلَم", "m", "pen", "stylo"], ["بَاب", "m", "door", "porte"], ["رَجُل", "m", "man", "homme"], ["بِنْت", "f", "girl", "fille"], ["مَدْرَسَة", "f", "school", "école"], ["شَجَرَة", "f", "tree", "arbre"], ["سَيَّارَة", "f", "car", "voiture"], ["مُعَلِّمَة", "f", "teacher (f.)", "professeure"]];
  const MF = { m: t("مُذَكَّر", "masculine", "masculin"), f: t("مُؤَنَّث", "feminine", "féminin") };
  const genderQ = () => { const w = R(GN); return G.termQ("gn:" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T("هل هذه الكلمة مذكر أم مؤنث؟")), [MF.m, MF.f], MF[w[1]], 2); };
  const FEM = [["طَالِب", "طَالِبَة"], ["مُعَلِّم", "مُعَلِّمَة"], ["كَبِير", "كَبِيرَة"], ["صَغِير", "صَغِيرَة"], ["جَمِيل", "جَمِيلَة"], ["طَبِيب", "طَبِيبَة"], ["مُمَرِّض", "مُمَرِّضَة"], ["صَدِيق", "صَدِيقَة"]];
  const femQ = () => { const w = R(FEM), others = FEM.filter((x) => x !== w).map((x) => x[1]); return G.wordQ("fm:" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T("ما مؤنث هذه الكلمة؟")), w[1], K.shuffle(others).slice(0, 3)); };
  const genderCards = () => [G.explain("المذكر والمؤنث", "أغلب المؤنث ينتهي بتاء مربوطة (ـة): طالب ← طالبة.", [ex("طَالِب", "", "student (m.)", "étudiant"), ex("طَالِبَة", "", "student (f.)", "étudiante")]),
    G.explain("أسماء مؤنثة بلا تاء", "بعض الكلمات مؤنثة بلا تاء مربوطة، مثل: أُمّ، شَمْس، يَد.", [ex("أُمّ", "", "mother", "mère"), ex("شَمْس", "", "sun", "soleil")])];

  // ---- 3) مفرد، مثنى، جمع
  const DU = [["كِتَاب", "كِتَابَانِ"], ["قَلَم", "قَلَمَانِ"], ["مُعَلِّم", "مُعَلِّمَانِ"], ["طَالِبَة", "طَالِبَتَانِ"], ["سَيَّارَة", "سَيَّارَتَانِ"], ["وَلَد", "وَلَدَانِ"]];
  const SM = [["مُعَلِّم", "مُعَلِّمُونَ"], ["مُهَنْدِس", "مُهَنْدِسُونَ"], ["طَالِب", "طَالِبُونَ"], ["عَامِل", "عَامِلُونَ"], ["مُمَرِّض", "مُمَرِّضُونَ"]];
  const SF = [["مُعَلِّمَة", "مُعَلِّمَاتٌ"], ["طَالِبَة", "طَالِبَاتٌ"], ["سَيَّارَة", "سَيَّارَاتٌ"], ["مُهَنْدِسَة", "مُهَنْدِسَاتٌ"], ["طَبِيبَة", "طَبِيبَاتٌ"]];
  const BR = [["كِتَاب", "كُتُب"], ["قَلَم", "أَقْلَام"], ["بَيْت", "بُيُوت"], ["وَلَد", "أَوْلَاد"], ["رَجُل", "رِجَال"], ["مَدْرَسَة", "مَدَارِس"], ["شَجَرَة", "أَشْجَار"]];
  const numQ = (label, list, kind) => () => { const w = R(list), others = list.filter((x) => x !== w).map((x) => x[1]); return G.wordQ(kind + ":" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T(label)), w[1], K.shuffle(others).slice(0, 3)); };
  const duQ = numQ("ما مثنى هذه الكلمة؟", DU, "du"), smQ = numQ("ما جمع المذكر السالم لهذه الكلمة؟", SM, "sm"), sfQ = numQ("ما جمع المؤنث السالم لهذه الكلمة؟", SF, "sf"), brQ = numQ("ما جمع التكسير لهذه الكلمة؟", BR, "br");
  const PT = { sm: t("جَمْع مُذَكَّر سَالِم", "sound masculine plural", "pluriel masculin régulier"), sf: t("جَمْع مُؤَنَّث سَالِم", "sound feminine plural", "pluriel féminin régulier"), br: t("جَمْع تَكْسِير", "broken plural", "pluriel irrégulier (brisé)"), du: t("مُثَنَّى", "dual", "duel") };
  const ptQ = () => { const k = R(["sm", "sf", "br", "du"]), list = { sm: SM, sf: SF, br: BR, du: DU }[k], w = R(list);
    return G.termQ("pt:" + w[1], `<div class="word">${AR9.A(w[1])}</div>` + q(T("ما نوع هذا الاسم؟")), Object.values(PT), PT[k], 4); };
  const numCards = () => [G.explain("المثنى", "المثنى يدل على اثنين: نزيد «ـانِ» في آخر الاسم.", [ex("كِتَاب", "", "book", "livre"), ex("كِتَابَانِ", "", "two books", "deux livres")]),
    G.explain("جمع المذكر السالم", "نزيد «ـونَ» (مرفوع) في آخر الاسم المذكر العاقل.", [ex("مُعَلِّم", "", "teacher", "professeur"), ex("مُعَلِّمُونَ", "", "teachers", "professeurs")]),
    G.explain("جمع المؤنث السالم", "نزيد «ـاتٌ» في آخر الاسم.", [ex("مُعَلِّمَة", "", "teacher (f.)", "professeure"), ex("مُعَلِّمَاتٌ", "", "teachers (f.)", "professeures")]),
    G.explain("جمع التكسير", "تتغير صورة الاسم داخلياً عند الجمع، ويُحفظ بالسماع.", [ex("كِتَاب", "", "book", "livre"), ex("كُتُب", "", "books", "livres")])];

  // ---- 4) معرفة ونكرة
  const DF = [["كِتَابٌ", 0], ["وَلَدٌ", 0], ["بَيْتٌ", 0], ["مَدْرَسَةٌ", 0], ["الكِتَابُ", 1], ["الوَلَدُ", 1], ["البَيْتُ", 1], ["المَدْرَسَةُ", 1]];
  const defQ = () => { const w = R(DF); return G.termQ("df:" + w[0], `<div class="word">${AR9.A(w[0])}</div>` + q(T("هل هذه الكلمة معرفة أم نكرة؟")), [t("نَكِرَة", "indefinite", "indéfini"), t("مَعْرِفَة", "definite", "défini")], w[1] ? t("مَعْرِفَة", "definite", "défini") : t("نَكِرَة", "indefinite", "indéfini"), 2); };
  const defPick = () => { const d = R(DF.filter((x) => x[1])), n = DF.filter((x) => !x[1]);
    return G.wordQ("dp:" + d[0], q(T("أيّ هذه الكلمات معرفة؟")), d[0], K.shuffle(n).slice(0, 3).map((x) => x[0])); };
  const defCards = () => [G.explain("النكرة", "النكرة اسم غير محدد، وتنتهي غالباً بتنوين: كتابٌ.", [ex("كِتَابٌ", "", "a book", "un livre")]), G.explain("المعرفة", "المعرفة اسم محدد: بـ«ال» (الكتابُ) أو اسم علم (أحمدُ).", [ex("الكِتَابُ", "", "the book", "le livre"), ex("أَحْمَدُ", "", "Ahmad (a name)", "Ahmad (un nom)")])];

  // ---- 5) مبتدأ وخبر
  const MB = [["الطَّالِبُ مُجْتَهِدٌ", 0, 1], ["البَيْتُ كَبِيرٌ", 0, 1], ["السَّمَاءُ صَافِيَةٌ", 0, 1], ["العِلْمُ نُورٌ", 0, 1], ["الحَدِيقَةُ جَمِيلَةٌ", 0, 1], ["المُعَلِّمُ مَاهِرٌ", 0, 1]];
  const mbQ = (which) => () => { const s = R(MB), ws = s[0].split(" "), right = ws[which], pool = MB.filter((x) => x !== s).flatMap((x) => x[0].split(" ")).filter((x) => x !== ws[0] && x !== ws[1]);
    return G.wordQ((which ? "kh:" : "mb:") + s[0], G.sent(s[0], -1) + q(T(which ? "ما الخبر في هذه الجملة؟" : "ما المبتدأ في هذه الجملة؟")), right, [ws[1 - which], ...K.shuffle(pool).slice(0, 2)]); };
  const mbCards = () => [G.explain("المبتدأ والخبر", "الجملة الاسمية: المبتدأ اسم مرفوع في أولها، والخبر يكمل معناه ويكون مرفوعاً أيضاً.", [ex("الطَّالِبُ مُجْتَهِدٌ", "", "The student is hard-working.", "L'étudiant est studieux.")]), G.explain("أمثلة", "", MB.slice(1, 5).map((s) => ex(s[0], "", "", "")))];

  // ---- 6) فاعل ومفعول به
  const FM = [["كَتَبَ الطَّالِبُ الدَّرْسَ", "كَتَبَ", "الطَّالِبُ", "الدَّرْسَ"], ["أَكَلَ الوَلَدُ التُّفَّاحَةَ", "أَكَلَ", "الوَلَدُ", "التُّفَّاحَةَ"], ["فَتَحَ الرَّجُلُ البَابَ", "فَتَحَ", "الرَّجُلُ", "البَابَ"], ["شَرِبَ الطِّفْلُ الحَلِيبَ", "شَرِبَ", "الطِّفْلُ", "الحَلِيبَ"], ["قَرَأَتِ البِنْتُ القِصَّةَ", "قَرَأَتِ", "البِنْتُ", "القِصَّةَ"]];
  const fmQ = (idx, label) => () => { const s = R(FM), ws = s[0].split(" "), right = s[idx], wr = ws.filter((w) => w !== right).concat(R(FM.filter((x) => x !== s))[3]);
    return G.wordQ(label + ":" + s[0], G.sent(s[0], -1) + q(T(idx === 2 ? "من الفاعل في هذه الجملة؟" : "ما المفعول به في هذه الجملة؟")), right, wr.slice(0, 3)); };
  const fmCards = () => [G.explain("الفاعل", "الفاعل اسم مرفوع يدل على من قام بالفعل، ويأتي بعد الفعل.", [ex("كَتَبَ الطَّالِبُ", "", "The student wrote.", "L'étudiant a écrit.")]),
    G.explain("المفعول به", "المفعول به اسم منصوب يدل على من وقع عليه الفعل.", [ex("كَتَبَ الطَّالِبُ الدَّرْسَ", "", "The student wrote the lesson.", "L'étudiant a écrit la leçon.")])];

  // ---- 7) صفة وحال
  const NA = [["رَأَيْتُ رَجُلًا كَرِيمًا", "كَرِيمًا", "رَجُلًا"], ["هَذِهِ سَيَّارَةٌ سَرِيعَةٌ", "سَرِيعَةٌ", "سَيَّارَةٌ"], ["قَرَأْتُ كِتَابًا مُفِيدًا", "مُفِيدًا", "كِتَابًا"], ["سَكَنْتُ فِي بَيْتٍ كَبِيرٍ", "كَبِيرٍ", "بَيْتٍ"]];
  const HA = [["جَاءَ الطَّالِبُ مُسْرِعًا", "مُسْرِعًا"], ["عَادَ الوَلَدُ سَعِيدًا", "سَعِيدًا"], ["دَخَلَ الرَّجُلُ ضَاحِكًا", "ضَاحِكًا"], ["خَرَجَتِ البِنْتُ مَسْرُورَةً", "مَسْرُورَةً"]];
  const naQ = () => { const s = R(NA), ws = s[0].split(" "), wr = ws.filter((w) => w !== s[1]); return G.wordQ("na:" + s[0], G.sent(s[0], -1) + q(T("ما الصفة (النعت) في هذه الجملة؟")), s[1], wr.slice(0, 3)); };
  const haQ = () => { const s = R(HA), ws = s[0].split(" "), wr = ws.filter((w) => w !== s[1]); return G.wordQ("ha:" + s[0], G.sent(s[0], -1) + q(T("ما الحال في هذه الجملة؟ (كيف كان؟)")), s[1], wr.slice(0, 3)); };
  const naCards = () => [G.explain("الصفة (النعت)", "الصفة تصف الاسم وتتبعه في العدد والجنس والإعراب والتعريف.", [ex("رَجُلٌ كَرِيمٌ", "", "a generous man", "un homme généreux"), ex("بِنْتٌ جَمِيلَةٌ", "", "a beautiful girl", "une belle fille")]),
    G.explain("الحال", "الحال اسم منصوب يبيّن هيئة صاحبه وقت الفعل، ويجيب عن «كيف؟».", HA.slice(0, 2).map((s) => ex(s[0], "", "", "")))];

  // ---- 8) إضافة
  const ID = [["كِتَابُ الطَّالِبِ", "كِتَابُ", "الطَّالِبِ"], ["بَابُ البَيْتِ", "بَابُ", "البَيْتِ"], ["مِفْتَاحُ السَّيَّارَةِ", "مِفْتَاحُ", "السَّيَّارَةِ"], ["حَقِيبَةُ المُعَلِّمِ", "حَقِيبَةُ", "المُعَلِّمِ"], ["قَلَمُ أَحْمَدَ", "قَلَمُ", "أَحْمَدَ"]];
  const idQ = (idx, label, lbl) => () => { const s = R(ID), right = s[idx], wr = [s[3 - idx]].concat(K.shuffle(ID.filter((x) => x !== s)).slice(0, 2).map((x) => x[idx])); return G.wordQ(label + ":" + s[0], G.sent(s[0], -1) + q(T(lbl)), right, wr); };
  const idCards = () => [G.explain("الإضافة", "الإضافة اسمان: الأول مضاف (يكون بلا «ال» وبلا تنوين)، والثاني مضاف إليه مجرور دائماً.", ID.slice(0, 3).map((s) => ex(s[0], "", "", "")))];

  // ---- 9) أزمنة الفعل
  const VB = [["كَتَبَ", "يَكْتُبُ", "اُكْتُبْ"], ["ذَهَبَ", "يَذْهَبُ", "اِذْهَبْ"], ["قَرَأَ", "يَقْرَأُ", "اِقْرَأْ"], ["فَتَحَ", "يَفْتَحُ", "اِفْتَحْ"]];
  const TN = [t("مَاضٍ", "past", "passé"), t("مُضَارِع", "present", "présent"), t("أَمْر", "imperative", "impératif")];
  const tnQ = () => { const v = R(VB), k = (Math.random() * 3) | 0; return G.termQ("tn:" + v[k], `<div class="word">${AR9.A(v[k])}</div>` + q(T("ما زمن هذا الفعل؟")), TN, TN[k], 3); };
  const prQ = () => { const v = R(VB), others = VB.filter((x) => x !== v).map((x) => x[1]); return G.wordQ("pr:" + v[0], `<div class="word">${AR9.A(v[0])}</div>` + q(T("ما مضارع هذا الفعل؟")), v[1], others.slice(0, 3)); };
  const tnCards = () => [G.explain("الماضي والمضارع والأمر", "الماضي: حدث وانتهى. المضارع: يحدث الآن أو بعده. الأمر: طلب حدوث الفعل.", VB.map((v) => ex(v.join(" ← "), "", "", "")).slice(0, 3))];

  // ---- 10) كان وإنّ
  const KI = [["كَانَ الطَّقْسُ ___", "بَارِدًا", ["بَارِدٌ", "بَارِدٍ", "بَارِدَةٌ"], "كان تنصب الخبر"], ["كَانَ البَيْتُ ___", "كَبِيرًا", ["كَبِيرٌ", "كَبِيرٍ", "كَبِيرَةٌ"], ""], ["لَيْسَ الجَوُّ ___", "بَارِدًا", ["بَارِدٌ", "بَارِدٍ", "بَارِدَةٌ"], ""],
    ["إِنَّ العِلْمَ ___", "نُورٌ", ["نُورًا", "نُورٍ", "نُورَةٌ"], "إن ترفع الخبر"], ["إِنَّ الشَّمْسَ ___", "سَاطِعَةٌ", ["سَاطِعَةً", "سَاطِعَةٍ", "سَاطِعٌ"], ""]];
  const kiQ = () => { const s = R(KI); return G.wordQ("ki:" + s[0], `<div class="word">${AR9.V(s[0]).split(" ").map((w) => (w === "___" ? "<span class=\"ar hl\">……</span>" : `<span class="ar">${w}</span>`)).join(" ")}</div>` + q(T("أكمل الجملة بالحركة الصحيحة")), s[1], s[2]); };
  const kiCards = () => [G.explain("كان وأخواتها", "تدخل على الجملة الاسمية: ترفع المبتدأ (اسمها) وتنصب الخبر (خبرها): كان الطقسُ بارداً.", [ex("كَانَ الطَّقْسُ بَارِدًا", "", "The weather was cold.", "Le temps était froid.")]),
    G.explain("إنّ وأخواتها", "تدخل على الجملة الاسمية: تنصب المبتدأ (اسمها) وترفع الخبر (خبرها): إنّ العلمَ نورٌ.", [ex("إِنَّ العِلْمَ نُورٌ", "", "Knowledge is light.", "La connaissance est lumière.")])];


  // ---- 11) الجذر الثلاثي: عائلة الكلمة
  const RT = [
    { r: "ك ت ب", w: [["كَتَبَ", "kataba", "he wrote", "il a écrit"], ["كِتَاب", "kitaab", "book", "livre"], ["كَاتِب", "kaatib", "writer", "écrivain"], ["مَكْتَبَة", "maktaba", "library", "bibliothèque"], ["مَكْتُوب", "maktuub", "written", "écrit"], ["مَكْتَب", "maktab", "office, desk", "bureau"]] },
    { r: "د ر س", w: [["دَرَسَ", "darasa", "he studied", "il a étudié"], ["دَرْس", "dars", "lesson", "leçon"], ["مَدْرَسَة", "madrasa", "school", "école"], ["مُدَرِّس", "mudarris", "teacher (m.)", "enseignant"], ["دِرَاسَة", "diraasa", "study", "étude"]] },
    { r: "ع ل م", w: [["عَلِمَ", "'alima", "he knew", "il a su"], ["عِلْم", "'ilm", "knowledge, science", "savoir, science"], ["مُعَلِّم", "mu'allim", "teacher", "professeur"], ["تَعْلِيم", "ta'leem", "education", "enseignement"], ["عَالِم", "'aalim", "scholar, scientist", "savant"], ["مَعْلُومَات", "ma'luumaat", "information", "informations"]] },
    { r: "ج ل س", w: [["جَلَسَ", "jalasa", "he sat", "il s'est assis"], ["جَالِس", "jaalis", "sitting", "assis"], ["مَجْلِس", "majlis", "council, sitting room", "conseil, salon"], ["جَلْسَة", "jalsa", "session, sitting", "séance"]] },
    { r: "ف ت ح", w: [["فَتَحَ", "fataha", "he opened", "il a ouvert"], ["مِفْتَاح", "miftaah", "key", "clé"], ["مَفْتُوح", "maftuuh", "open", "ouvert"], ["فَتْحَة", "fatha", "an opening", "une ouverture"]] },
    { r: "ط ب خ", w: [["طَبَخَ", "tabakha", "he cooked", "il a cuisiné"], ["مَطْبَخ", "matbakh", "kitchen", "cuisine"], ["طَبَّاخ", "tabbaakh", "cook (m.)", "cuisinier"], ["طَبْخَة", "tabkha", "a cooked dish", "un plat cuisiné"]] },
  ].map((x) => ({ ...x, words: x.w.map((a) => ({ a: a[0], t: a[1], en: a[2], fr: a[3], root: x.r })) }));
  const rtAll = RT.flatMap((x) => x.words);
  AR9.words.push(...rtAll.map((w) => ({ a: w.a, t: w.t, en: w.en, fr: w.fr, e: "🌱", lv: 6 })));
  const rtOf = (r) => ({ a: r, en: r, fr: r });
  const rootQ = () => { const w = R(rtAll), roots = RT.map((x) => ({ a: x.r, en: x.r, fr: x.r })), right = roots.find((x) => x.a === w.root);
    return G.termQ("rt:" + w.a, `<div class="word">${AR9.A(w.a)}</div>` + q(T("ما جذر هذه الكلمة؟")), roots, right, 4); };
  const famQ = () => { const x = R(RT), w = R(x.words), others = K.shuffle(rtAll.filter((y) => y.root !== x.r)).slice(0, 3);
    return G.wordQ("rf:" + x.r + w.a, `<div class="word"><span class="ar rootbig">${x.r}</span></div>` + q(T("أيّ هذه الكلمات من الجذر نفسه؟")), w.a, others.map((y) => y.a)); };
  const rtMean = () => { if (K.lang === "ar") return null; const w = R(rtAll), all = K.shuffle([w, ...K.shuffle(rtAll.filter((y) => y !== w && y.en !== w.en)).slice(0, 3)]);
    return AR9.Q("rm:" + w.a, `<div class="word">${AR9.A(w.a)}</div>` + q(T("ما معنى هذه الكلمة؟")), all.map((y) => `<span class="ml2">${K.esc(K.lang === "fr" ? y.fr : y.en)}</span>`), all.indexOf(w), { optsCls: "txt" }); };
  const rtCards = () => [G.explain("الجذر الثلاثي", "أغلب كلمات العربية تُبنى من جذر من ثلاثة حروف. إذا عرفتَ الجذر فهمتَ معنى عائلة كاملة من الكلمات: ك ت ب ← كتب، كتاب، كاتب، مكتبة.", []),
    ...RT.map((x) => AR9.card(`<div class="rootbig ar">${x.r}</div><div class="rootfam">${x.words.map((w) => `<div class="exl"><span class="ar">${K.esc(AR9.V(w.a))}</span>${AR9.LT(w.t)}${AR9.ML(AR9.pickL(w))}</div>`).join("")}</div>`))];

  AR9.sec[6] = [
    S("pos", "🏷️", "اسم وفعل وحرف", posCards, mix([posQ])), S("gender", "⚥", "المذكر والمؤنث", genderCards, mix([genderQ, femQ])), S("number", "🔢", "المفرد والمثنى والجمع", numCards, mix([duQ, smQ, sfQ, brQ, ptQ])),
    S("definite", "🔖", "المعرفة والنكرة", defCards, mix([defQ, defPick])), S("mubtada", "🧩", "المبتدأ والخبر", mbCards, mix([mbQ(0), mbQ(1)])), S("fail", "🎯", "الفاعل والمفعول به", fmCards, mix([fmQ(2, "fa"), fmQ(3, "mf")])),
    S("nat", "🎨", "الصفة والحال", naCards, mix([naQ, haQ])), S("idafa", "🔗", "الإضافة", idCards, mix([idQ(1, "md", "ما المضاف في هذه العبارة؟"), idQ(2, "mi", "ما المضاف إليه في هذه العبارة؟")])),
    S("tenses", "⏳", "الماضي والمضارع والأمر", tnCards, mix([tnQ, prQ])), S("kana", "⚙️", "كان وإنّ", kiCards, mix([kiQ])),
    S("roots", "🌱", "الجذر الثلاثي: عائلة الكلمة", rtCards, mix([rootQ, famQ, rtMean, rootQ])),
    { id: "test", ic: "🏁", ti: "اختبار المستوى 6", test: () => AR9.mix([posQ, genderQ, femQ, duQ, smQ, ptQ, defQ, mbQ(0), fmQ(2, "fa"), naQ, haQ, idQ(2, "mi", "ما المضاف إليه في هذه العبارة؟"), tnQ, kiQ, rootQ, famQ], 10) },
  ];
})();
