// المستوى 8: الأدب والبلاغة والشعر (الصفوف 10–12). نصوص الشعر من الملك العام فقط (شعراء توفوا قبل 1955) وأبياتها كاملة معروفة؛ تُراجَع قبل الإصدار (انظر الأرشيف).
// الأمثال شعبية عامة. شعر صدر الإسلام قسم إسلامي يُخفى مع خيار «المحتوى الإسلامي».
(function () {
  const AR9 = window.AR9, K = window.K, G = AR9.G, T = (k, v) => K.t(k, v), R = G.R, q = G.q;
  const t = (a, en, fr) => ({ a, en, fr });
  const mix = (fns) => (n) => AR9.mix(fns, n);
  // أبيات الشعر لم يراجعها صاحب المشروع بعد: مخفية افتراضياً (لا تصل إلى أجهزة العائلة) حتى يُضبط REVIEWED = true.
  // للمراجعة على الكمبيوتر: افتح التطبيق بالمعامل ?poetry=1
  const REVIEWED = false;
  AR9.poetryOn = REVIEWED || /[?&]poetry=1/.test(location.search);
  const POET = {
    iq: t("امْرُؤُ القَيْس", "Imru' al-Qais", "Imrou' al-Qaïs"), tr: t("طَرَفَة بْنُ العَبْد", "Tarafa ibn al-'Abd", "Tarafa ibn al-'Abd"), zu: t("زُهَيْرُ بْنُ أَبِي سُلْمَى", "Zuhayr ibn Abi Sulma", "Zouhaïr ibn Abi Soulma"),
    an: t("عَنْتَرَةُ بْنُ شَدَّاد", "Antara ibn Shaddad", "Antara ibn Chaddad"), ha: t("حَسَّانُ بْنُ ثَابِت", "Hassan ibn Thabit", "Hassan ibn Thabit"), ka: t("كَعْبُ بْنُ زُهَيْر", "Ka'b ibn Zuhayr", "Ka'b ibn Zouhaïr"),
    mu: t("المُتَنَبِّي", "Al-Mutanabbi", "Al-Moutanabbi"), at: t("أَبُو تَمَّام", "Abu Tammam", "Abou Tammam"), iz: t("ابْنُ زَيْدُون", "Ibn Zaydun", "Ibn Zaydoun"),
    sh: t("أَحْمَدُ شَوْقِي", "Ahmad Shawqi", "Ahmad Chawqi"), hf: t("حَافِظ إِبْرَاهِيم", "Hafiz Ibrahim", "Hafez Ibrahim"), sb: t("أَبُو القَاسِمِ الشَّابِّي", "Abu al-Qasim al-Shabbi", "Abou al-Qassim al-Chabbi"),
  };
  const ERA = { j: t("الجَاهِلِيّ", "pre-Islamic (Jahili)", "préislamique (jahilî)"), i: t("صَدْرُ الإِسْلَام", "early Islamic", "début de l'islam"), a: t("العَبَّاسِيّ", "Abbasid", "abbasside"), u: t("الأَنْدَلُسِيّ", "Andalusian", "andalou"), m: t("الحَدِيث", "modern", "moderne") };
  // [شاعر، عصر، الشطر الأول، الشطر الثاني، المعنى بالإنجليزية والفرنسية، القصيدة]
  const V = {
    iq1: ["iq", "j", "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", "بِسِقْطِ اللِّوَى بَيْنَ الدَّخُولِ فَحَوْمَلِ", "Stop, let us weep at the memory of a beloved and a dwelling, at the edge of the dune between ad-Dakhul and Hawmal.", "Arrêtons-nous, pleurons au souvenir d'une bien-aimée et d'une demeure, au bord de la dune entre ad-Dakhoul et Hawmal.", "معلقة امرئ القيس"],
    iq2: ["iq", "j", "وَلَيْلٍ كَمَوْجِ البَحْرِ أَرْخَى سُدُولَهُ", "عَلَيَّ بِأَنْوَاعِ الهُمُومِ لِيَبْتَلِي", "Many a night, like the waves of the sea, let down its curtains on me with all kinds of worries to test me.", "Mainte nuit, pareille aux vagues de la mer, a baissé ses rideaux sur moi avec toutes sortes de soucis pour m'éprouver.", "معلقة امرئ القيس"],
    tr1: ["tr", "j", "سَتُبْدِي لَكَ الأَيَّامُ مَا كُنْتَ جَاهِلًا", "وَيَأْتِيكَ بِالأَخْبَارِ مَنْ لَمْ تُزَوِّدِ", "The days will show you what you did not know, and someone you never gave provisions to will bring you news.", "Les jours te montreront ce que tu ignorais, et celui que tu n'as pas pourvu t'apportera des nouvelles.", "معلقة طرفة بن العبد"],
    zu1: ["zu", "j", "وَمَهْمَا تَكُنْ عِنْدَ امْرِئٍ مِنْ خَلِيقَةٍ", "وَإِنْ خَالَهَا تَخْفَى عَلَى النَّاسِ تُعْلَمِ", "Whatever trait a man has, even if he thinks it is hidden from people, it becomes known.", "Quelque trait qu'un homme possède, même s'il le croit caché aux gens, il finit par être connu.", "معلقة زهير بن أبي سلمى"],
    an1: ["an", "j", "وَلَقَدْ ذَكَرْتُكِ وَالرِّمَاحُ نَوَاهِلٌ مِنِّي", "وَبِيضُ الهِنْدِ تَقْطُرُ مِنْ دَمِي", "I remembered you while the spears drank from me and the Indian swords dripped with my blood.", "Je me suis souvenu de toi tandis que les lances s'abreuvaient de moi et que les sabres indiens dégouttaient de mon sang.", "معلقة عنترة بن شداد"],
    ha1: ["ha", "i", "وَأَحْسَنُ مِنْكَ لَمْ تَرَ قَطُّ عَيْنِي", "وَأَجْمَلُ مِنْكَ لَمْ تَلِدِ النِّسَاءُ", "My eye has never seen anyone more handsome than you, and women have never borne anyone more beautiful.", "Mon œil n'a jamais vu plus beau que toi, et les femmes n'ont jamais enfanté plus beau.", "من شعر حسان بن ثابت"],
    ka1: ["ka", "i", "بَانَتْ سُعَادُ فَقَلْبِي اليَوْمَ مَتْبُولُ", "مُتَيَّمٌ إِثْرَهَا لَمْ يُفْدَ مَكْبُولُ", "Su'ad has gone far; my heart today is sick, enslaved after her, a captive never ransomed.", "Souad s'est éloignée ; mon cœur est aujourd'hui malade, épris d'elle, captif jamais racheté.", "بانت سعاد (كعب بن زهير)"],
    mu1: ["mu", "a", "عَلَى قَدْرِ أَهْلِ العَزْمِ تَأْتِي العَزَائِمُ", "وَتَأْتِي عَلَى قَدْرِ الكِرَامِ المَكَارِمُ", "Great deeds come in proportion to the resolute, and noble acts come in proportion to the noble.", "Les grandes entreprises sont à la mesure des gens résolus, et les actes nobles à la mesure des nobles.", "قصيدة للمتنبي"],
    mu2: ["mu", "a", "الخَيْلُ وَاللَّيْلُ وَالبَيْدَاءُ تَعْرِفُنِي", "وَالسَّيْفُ وَالرُّمْحُ وَالقِرْطَاسُ وَالقَلَمُ", "The horses, the night and the desert know me, and the sword, the spear, the paper and the pen.", "Les chevaux, la nuit et le désert me connaissent, ainsi que le sabre, la lance, le papier et la plume.", "قصيدة للمتنبي"],
    mu3: ["mu", "a", "إِذَا غَامَرْتَ فِي شَرَفٍ مَرُومٍ", "فَلَا تَقْنَعْ بِمَا دُونَ النُّجُومِ", "If you venture for a lofty honour, do not settle for anything less than the stars.", "Si tu t'aventures pour un honneur élevé, ne te contente pas de moins que les étoiles.", "قصيدة للمتنبي"],
    at1: ["at", "a", "السَّيْفُ أَصْدَقُ أَنْبَاءً مِنَ الكُتُبِ", "فِي حَدِّهِ الحَدُّ بَيْنَ الجِدِّ وَاللَّعِبِ", "The sword is more truthful in reports than books; in its edge lies the line between earnestness and play.", "Le sabre est plus véridique que les livres ; dans son tranchant est la limite entre le sérieux et le jeu.", "قصيدة لأبي تمام"],
    iz1: ["iz", "u", "أَضْحَى التَّنَائِي بَدِيلًا مِنْ تَدَانِينَا", "وَنَابَ عَنْ طِيبِ لُقْيَانَا تَجَافِينَا", "Separation has replaced our closeness, and estrangement has taken the place of the sweetness of our meeting.", "L'éloignement a remplacé notre proximité, et la froideur a pris la place de la douceur de nos retrouvailles.", "نونية ابن زيدون"],
    sh1: ["sh", "m", "وَمَا نَيْلُ المَطَالِبِ بِالتَّمَنِّي", "وَلَكِنْ تُؤْخَذُ الدُّنْيَا غِلَابَا", "Goals are not obtained by wishing, but the world is taken by striving.", "On n'obtient pas ses buts en souhaitant, mais le monde se prend par l'effort.", "قصيدة لأحمد شوقي"],
    sh2: ["sh", "m", "وَإِنَّمَا الأُمَمُ الأَخْلَاقُ مَا بَقِيَتْ", "فَإِنْ هُمُ ذَهَبَتْ أَخْلَاقُهُمْ ذَهَبُوا", "Nations are only their morals as long as they last; if their morals go, they go.", "Les nations ne valent que par leur morale tant qu'elle dure ; si leur morale disparaît, elles disparaissent.", "قصيدة لأحمد شوقي"],
    hf1: ["hf", "m", "الأُمُّ مَدْرَسَةٌ إِذَا أَعْدَدْتَهَا", "أَعْدَدْتَ شَعْبًا طَيِّبَ الأَعْرَاقِ", "The mother is a school: if you prepare her, you have prepared a people of good roots.", "La mère est une école : si tu la prépares, tu prépares un peuple de bonnes racines.", "قصيدة لحافظ إبراهيم"],
    hf2: ["hf", "m", "أَنَا البَحْرُ فِي أَحْشَائِهِ الدُّرُّ كَامِنٌ", "فَهَلْ سَاءَلُوا الغَوَّاصَ عَنْ صَدَفَاتِي", "I am the sea, with the pearl hidden in its depths; did they ask the diver about my shells?", "Je suis la mer, la perle repose en mon sein ; ont-ils interrogé le plongeur sur mes coquillages ?", "اللغة العربية تتحدث عن نفسها (حافظ إبراهيم)"],
    sb1: ["sb", "m", "إِذَا الشَّعْبُ يَوْمًا أَرَادَ الحَيَاةَ", "فَلَا بُدَّ أَنْ يَسْتَجِيبَ القَدَرْ", "If the people one day want life, then fate must answer.", "Si le peuple veut un jour la vie, le destin doit répondre.", "إرادة الحياة (أبو القاسم الشابي)"],
  };
  AR9.verses = Object.entries(V).map(([k, v]) => ({ k, p: POET[v[0]], e: ERA[v[1]], a1: v[2], a2: v[3], en: v[4], fr: v[5], src: v[6] }));
  const last = (s) => s.trim().split(" ").pop();
  if (AR9.poetryOn) AR9.words.push(...AR9.verses.map((x) => ({ a: x.a1 + " … " + x.a2, t: "", en: x.en, fr: x.fr, e: "📜", lv: 8 })));
  const poetry = (keys) => {
    const items = keys.map((k) => AR9.verses.find((x) => x.k === k)), poets = [...new Map(items.map((x) => [x.p.a, x.p])).values()], eras = [...new Map(items.map((x) => [x.e.a, x.e])).values()];
    const allEras = Object.values(ERA).filter((e) => e !== ERA.i || AR9.islamic), allPoets = Object.values(POET), tail = AR9.verses.map((x) => last(x.a2));
    const pq = () => { const x = R(items), pool = poets.length >= 4 ? poets : allPoets; return G.termQ("pq:" + x.k, `<div class="verse"><div class="ar">${K.esc(AR9.V(x.a1))}</div><div class="ar">${K.esc(AR9.V(x.a2))}</div></div>` + q(T("من قائل هذا البيت؟")), pool, x.p, 4); };
    const eq = () => { const x = R(items); return G.termQ("eq:" + x.k, `<div class="verse"><div class="ar">${K.esc(AR9.V(x.a1))}</div><div class="ar">${K.esc(AR9.V(x.a2))}</div></div>` + q(T("إلى أي عصر ينتمي هذا الشاعر؟")), allEras, x.e, 4); };
    const lq = () => { const x = R(items), right = last(x.a2), wr = K.shuffle(tail.filter((w) => w !== right)).slice(0, 3);
      return G.wordQ("lq:" + x.k, `<div class="verse"><div class="ar">${K.esc(AR9.V(x.a1))}</div><div class="ar">${K.esc(AR9.V(x.a2.split(" ").slice(0, -1).join(" ")))} <span class="hl">……</span></div></div>` + q(T("أكمل البيت بالكلمة الأخيرة")), right, wr); };
    const mq = () => { if (K.lang === "ar") return null; const x = R(items), others = K.shuffle(items.filter((y) => y !== x)).slice(0, 3), all = K.shuffle([x, ...others]);
      return AR9.Q("vm:" + x.k, `<div class="verse"><div class="ar">${K.esc(AR9.V(x.a1))}</div><div class="ar">${K.esc(AR9.V(x.a2))}</div></div>` + q(T("ما معنى هذا البيت؟")), all.map((y) => `<span class="ml2">${K.esc(y[K.lang] || y.en)}</span>`), all.indexOf(x), { optsCls: "wide" }); };
    const cards = () => items.map((x) => AR9.card(`<div class="verse big"><div class="ar">${K.esc(AR9.V(x.a1))}</div><div class="ar">${K.esc(AR9.V(x.a2))}</div></div>
      <div class="snd2"><span class="ar">${K.esc(AR9.V(x.p.a))}</span> · <span class="ar">${K.esc(AR9.V(x.e.a))}</span> · <span class="ar">${K.esc(x.src)}</span></div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(x[K.lang] || x.en)}</div>`}`));
    return { learn: cards, quiz: mix([pq, eq, lq, mq]), makers: [pq, eq, lq, mq] };
  };
  const jahili = poetry(["iq1", "iq2", "tr1", "zu1", "an1"]), islamic = poetry(["ha1", "ka1"]), abb = poetry(["mu1", "mu2", "mu3", "at1", "iz1"]), modern = poetry(["sh1", "sh2", "hf1", "hf2", "sb1"]);

  // ---- أمثال وحكم
  const PV = [["العِلْمُ فِي الصِّغَرِ كَالنَّقْشِ عَلَى الحَجَرِ", "Learning in youth is like carving in stone.", "Apprendre dans la jeunesse, c'est comme graver dans la pierre."], ["الوَقْتُ كَالسَّيْفِ إِنْ لَمْ تَقْطَعْهُ قَطَعَكَ", "Time is like a sword: if you do not cut it, it cuts you.", "Le temps est comme une épée : si tu ne le coupes pas, il te coupe."],
    ["مَنْ جَدَّ وَجَدَ", "Whoever strives, finds.", "Qui s'efforce trouve."], ["الجَارُ قَبْلَ الدَّارِ", "The neighbour before the house.", "Le voisin avant la maison."], ["خَيْرُ الكَلَامِ مَا قَلَّ وَدَلَّ", "The best speech is what is short and meaningful.", "La meilleure parole est celle qui est brève et pleine de sens."],
    ["الحَاجَةُ أُمُّ الاخْتِرَاعِ", "Necessity is the mother of invention.", "La nécessité est la mère de l'invention."], ["لَيْسَ كُلُّ مَا يَلْمَعُ ذَهَبًا", "All that glitters is not gold.", "Tout ce qui brille n'est pas or."], ["الصَّبْرُ مِفْتَاحُ الفَرَجِ", "Patience is the key to relief.", "La patience est la clé du soulagement."]];
  const pvLast = () => { const p = R(PV), right = last(p[0]), wr = K.shuffle(PV.filter((x) => x !== p).map((x) => last(x[0]))).slice(0, 3);
    return G.wordQ("pv:" + p[0], `<div class="word"><span class="ar">${K.esc(AR9.V(p[0].split(" ").slice(0, -1).join(" ")))} <span class="hl">……</span></span></div>` + q(T("أكمل المثل بالكلمة الأخيرة")), right, wr); };
  const pvMean = () => { if (K.lang === "ar") return null; const p = R(PV), all = K.shuffle([p, ...K.shuffle(PV.filter((x) => x !== p)).slice(0, 3)]);
    return AR9.Q("pm:" + p[0], `<div class="word">${AR9.A(p[0])}</div>` + q(T("ما معنى هذا المثل؟")), all.map((y) => `<span class="ml2">${K.esc(K.lang === "fr" ? y[2] : y[1])}</span>`), all.indexOf(p), { optsCls: "wide" }); };
  AR9.words.push(...PV.map((p) => ({ a: p[0], t: "", en: p[1], fr: p[2], e: "💬", lv: 8 })));
  const pvCards = () => PV.map((p) => AR9.card(`<div class="word">${AR9.A(p[0])}</div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(K.lang === "fr" ? p[2] : p[1])}</div>`}`));

  // ---- بلاغة: تشبيه، استعارة، كناية
  const FG = { t: t("تَشْبِيه", "simile (tashbih)", "comparaison (tashbîh)"), s: t("اسْتِعَارَة", "metaphor (isti'ara)", "métaphore (isti'âra)"), k: t("كِنَايَة", "metonymy / allusion (kinaya)", "allusion (kinâya)") };
  const FX = [["هُوَ كَالأَسَدِ فِي الشَّجَاعَةِ", "t"], ["العِلْمُ كَالنُّورِ يُضِيءُ الطَّرِيقَ", "t"], ["ابْتَسَمَتِ الشَّمْسُ فِي الصَّبَاحِ", "s"], ["رَأَيْتُ أَسَدًا يَخْطُبُ فِي النَّاسِ", "s"], ["الرِّيحُ تَهْمِسُ بَيْنَ الأَشْجَارِ", "s"], ["فُلَانٌ كَثِيرُ الرَّمَادِ", "k"], ["هُوَ طَوِيلُ النِّجَادِ", "k"], ["هِيَ نَقِيَّةُ الثَّوْبِ", "k"]];
  const fgQ = () => { const x = R(FX); return G.termQ("fg:" + x[0], `<div class="word">${AR9.A(x[0])}</div>` + q(T("ما نوع الصورة البلاغية في هذه الجملة؟")), Object.values(FG), FG[x[1]], 3); };
  const KN = [["فُلَانٌ كَثِيرُ الرَّمَادِ", t("الكَرَم", "generosity", "la générosité")], ["هُوَ طَوِيلُ النِّجَادِ", t("طُولُ القَامَةِ", "being tall", "la grande taille")], ["هِيَ نَقِيَّةُ الثَّوْبِ", t("العِفَّة", "purity of conduct", "la pureté de conduite")]];
  const knQ = () => { const x = R(KN); return G.termQ("kn:" + x[0], `<div class="word">${AR9.A(x[0])}</div>` + q(T("ما معنى هذه الكناية؟")), KN.map((y) => y[1]), x[1], 3); };
  const tashQ = () => { const parts = [t("الكَاف", "the particle “ka” (like)", "la particule « ka » (comme)"), t("الأَسَد", "the lion", "le lion"), t("الشَّجَاعَة", "courage", "le courage"), t("هُوَ", "he", "lui")];
    const asks = [["ما أداة التشبيه في «هو كالأسدِ في الشجاعة»؟", 0], ["ما المشبَّه به في «هو كالأسدِ في الشجاعة»؟", 1], ["ما وجه الشبه في «هو كالأسدِ في الشجاعة»؟", 2], ["ما المشبَّه في «هو كالأسدِ في الشجاعة»؟", 3]], a = R(asks);
    return G.termQ("ts:" + a[1], q(T(a[0])), parts, parts[a[1]], 4); };
  const fgCards = () => [G.explain("التشبيه", "التشبيه: مقارنة بين شيئين بأداة (الكاف، مثل…): هو كالأسد. أركانه: المشبَّه، المشبَّه به، الأداة، وجه الشبه.", [{ a: "هُوَ كَالأَسَدِ فِي الشَّجَاعَةِ", t: "", en: "He is like a lion in courage.", fr: "Il est comme un lion par le courage." }]),
    G.explain("الاستعارة", "الاستعارة: تشبيه حُذف أحد طرفيه، فنقول: «ابتسمت الشمس» ونحن نشبّه الشمس بإنسان يبتسم.", [{ a: "ابْتَسَمَتِ الشَّمْسُ فِي الصَّبَاحِ", t: "", en: "The sun smiled in the morning.", fr: "Le soleil a souri le matin." }]),
    G.explain("الكناية", "الكناية: لفظ نريد به معنى آخر لازماً له: «كثير الرماد» كناية عن الكرم.", [{ a: "فُلَانٌ كَثِيرُ الرَّمَادِ", t: "", en: "(a generous man)", fr: "(un homme généreux)" }])];

  // ---- قراءة: نص أدبي قصير (قيمة الوقت)
  AR9.sec[8] = [
    { id: "proverbs", ic: "💬", ti: "الأمثال والحكم", learn: pvCards, quiz: mix([pvLast, pvMean, pvLast]) },
    { id: "jahili", hold: true, ic: "🏜️", ti: "الشعر الجاهلي", learn: jahili.learn, quiz: jahili.quiz },
    { id: "islamic", hold: true, ic: "🌙", ti: "شعر صدر الإسلام", learn: islamic.learn, quiz: islamic.quiz, islamic: true },
    { id: "abbasid", hold: true, ic: "🏛️", ti: "الشعر العباسي والأندلسي", learn: abb.learn, quiz: abb.quiz },
    { id: "modern", hold: true, ic: "🖋️", ti: "الشعر الحديث", learn: modern.learn, quiz: modern.quiz },
    { id: "rhet", ic: "🎭", ti: "البلاغة: التشبيه والاستعارة والكناية", learn: fgCards, quiz: mix([fgQ, knQ, tashQ, fgQ]) },
    { id: "test", ic: "🏁", ti: "اختبار المستوى 8", test: () => AR9.mix([pvLast, pvMean, ...(AR9.poetryOn ? [...jahili.makers, ...abb.makers, ...modern.makers] : []), fgQ, knQ, tashQ].map((f) => () => f()), 10) },
  ];
  AR9.proverbs = PV;
})();
