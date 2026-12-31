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
    la: t("لَبِيدُ بْنُ رَبِيعَة", "Labid ibn Rabi'a", "Labîd ibn Rabî'a"), ak: t("عَمْرُو بْنُ كُلْثُوم", "Amr ibn Kulthum", "Amr ibn Koulthoum"), hz: t("الحَارِثُ بْنُ حِلِّزَة", "Al-Harith ibn Hilliza", "Al-Hârith ibn Hilliza"),
    bu: t("البُحْتُرِيّ", "Al-Buhturi", "Al-Bouhtouri"), af: t("أَبُو فِرَاسٍ الحَمْدَانِيّ", "Abu Firas al-Hamdani", "Abou Firâs al-Hamdâni"),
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
    iq3: ["iq", "j", "مِكَرٍّ مِفَرٍّ مُقْبِلٍ مُدْبِرٍ مَعًا", "كَجُلْمُودِ صَخْرٍ حَطَّهُ السَّيْلُ مِنْ عَلِ", "Attacking, retreating, advancing, turning, all at once, like a boulder the torrent hurls down from on high.", "Il charge, se replie, avance, tourne, tout à la fois, tel un rocher que le torrent précipite d'en haut.", "معلقة امرئ القيس"],
    tr0: ["tr", "j", "لِخَوْلَةَ أَطْلَالٌ بِبُرْقَةِ ثَهْمَدِ", "تَلُوحُ كَبَاقِي الوَشْمِ فِي ظَاهِرِ اليَدِ", "Khawla has ruins at Burqat Thahmad, showing like the remains of a tattoo on the back of the hand.", "Khawla a des ruines à Burqat Thahmad, visibles comme les restes d'un tatouage sur le dos de la main.", "معلقة طرفة بن العبد", "the ruins of the beloved, the she-camel and his own fate", "les ruines de la bien-aimée, la chamelle et son propre destin"],
    tr2: ["tr", "j", "وَظُلْمُ ذَوِي القُرْبَى أَشَدُّ مَضَاضَةً", "عَلَى المَرْءِ مِنْ وَقْعِ الحُسَامِ المُهَنَّدِ", "The injustice of relatives is more painful to a man than the blow of a sharpened sword.", "L'injustice des proches est plus douloureuse pour l'homme que le coup d'un sabre aiguisé.", "معلقة طرفة بن العبد"],
    zu0: ["zu", "j", "أَمِنْ أُمِّ أَوْفَى دِمْنَةٌ لَمْ تَكَلَّمِ", "بِحَوْمَانَةِ الدَّرَّاجِ فَالمُتَثَلَّمِ", "Is it the deserted camp of Umm Awfa, which does not speak, at Hawmanat ad-Darraj and al-Mutathallam?", "Est-ce le campement abandonné d'Umm Awfa, qui ne parle pas, à Hawmanat ad-Darraj et al-Moutathallam ?", "معلقة زهير بن أبي سلمى", "wisdom, and making peace between two tribes (Abs and Dhubyan)", "la sagesse et la paix entre deux tribus (Abs et Dhoubyân)"],
    zu2: ["zu", "j", "وَمَنْ يَجْعَلِ المَعْرُوفَ مِنْ دُونِ عِرْضِهِ", "يَفِرْهُ وَمَنْ لَا يَتَّقِ الشَّتْمَ يُشْتَمِ", "Whoever puts generosity as a shield before his honour keeps it whole; whoever does not guard against insulting is insulted.", "Qui met la générosité en rempart de son honneur le préserve ; qui ne se garde pas d'insulter sera insulté.", "معلقة زهير بن أبي سلمى"],
    la0: ["la", "j", "عَفَتِ الدِّيَارُ مَحَلُّهَا فَمُقَامُهَا", "بِمِنًى تَأَبَّدَ غَوْلُهَا فَرِجَامُهَا", "The abodes are effaced, both their temporary and permanent camps, at Mina; Ghawl and Rijam lie desolate.", "Les demeures sont effacées, campements d'été comme d'hiver, à Mina ; Ghawl et Rijâm sont désertés.", "معلقة لبيد بن ربيعة", "ruins, the camel, pride and the passing of life", "les ruines, la chamelle, la fierté et la fuite de la vie"],
    la1: ["la", "j", "وَمَا المَرْءُ إِلَّا كَالشِّهَابِ وَضَوْئِهِ", "يَحُورُ رَمَادًا بَعْدَ إِذْ هُوَ سَاطِعُ", "A man is only like a flame and its light: he turns to ashes after having shone.", "L'homme n'est qu'une flamme et sa lumière : il devient cendre après avoir brillé.", "قصيدة للبيد بن ربيعة"],
    ak0: ["ak", "j", "أَلَا هُبِّي بِصَحْنِكِ فَاصْبَحِينَا", "وَلَا تُبْقِي خُمُورَ الأَنْدَرِينَا", "Rise with your large cup and give us our morning drink, and spare none of the wines of Andarin.", "Lève-toi avec ta grande coupe et sers-nous le breuvage du matin, n'épargne aucun des vins d'Andarîn.", "معلقة عمرو بن كلثوم", "tribal pride (the tribe of Taghlib)", "la fierté tribale (tribu de Taghlib)"],
    an0: ["an", "j", "هَلْ غَادَرَ الشُّعَرَاءُ مِنْ مُتَرَدَّمِ", "أَمْ هَلْ عَرَفْتَ الدَّارَ بَعْدَ تَوَهُّمِ", "Have the poets left any patch un-mended? Or did you recognise the abode after doubt?", "Les poètes ont-ils laissé une brèche à réparer ? Ou as-tu reconnu la demeure après un doute ?", "معلقة عنترة بن شداد", "bravery in battle and love for Abla", "le courage au combat et l'amour pour Abla"],
    an2: ["an", "j", "أَثْنِي عَلَيَّ بِمَا عَلِمْتِ فَإِنَّنِي", "سَمْحٌ مُخَالَطَتِي إِذَا لَمْ أُظْلَمِ", "Praise me for what you know of me, for I am easy to live with when I am not wronged.", "Loue-moi pour ce que tu sais de moi, car je suis d'un commerce facile tant qu'on ne me fait pas de tort.", "معلقة عنترة بن شداد"],
    an3: ["an", "j", "وَلَقَدْ شَفَى نَفْسِي وَأَبْرَأَ سُقْمَهَا", "قِيلُ الفَوَارِسِ وَيْكَ عَنْتَرَ أَقْدِمِ", "What healed my soul and cured its sickness was the horsemen's cry: “Antar, charge!”", "Ce qui a guéri mon âme et soigné son mal, c'est le cri des cavaliers : « Antar, en avant ! »", "معلقة عنترة بن شداد"],
    hz0: ["hz", "j", "آذَنَتْنَا بِبَيْنِهَا أَسْمَاءُ", "رُبَّ ثَاوٍ يُمَلُّ مِنْهُ الثَّوَاءُ", "Asma announced her parting to us; many a resident wearies the one who stays with him.", "Asma' nous a annoncé sa séparation ; maint résident lasse celui qui reste auprès de lui.", "معلقة الحارث بن حلزة", "a defence of his tribe (Bakr) before the king", "la défense de sa tribu (Bakr) devant le roi"],
    mu4: ["mu", "a", "مَا كُلُّ مَا يَتَمَنَّى المَرْءُ يُدْرِكُهُ", "تَجْرِي الرِّيَاحُ بِمَا لَا تَشْتَهِي السُّفُنُ", "Not everything a man wishes for does he attain; the winds blow in ways the ships do not desire.", "L'homme n'obtient pas tout ce qu'il désire ; les vents soufflent comme les navires ne le souhaitent pas.", "قصيدة للمتنبي"],
    mu5: ["mu", "a", "أَنَامُ مِلْءَ جُفُونِي عَنْ شَوَارِدِهَا", "وَيَسْهَرُ الخَلْقُ جَرَّاهَا وَيَخْتَصِمُ", "I sleep soundly, unconcerned about my far-flying verses, while people stay awake over them and quarrel.", "Je dors à poings fermés sans me soucier de mes vers vagabonds, tandis que les gens veillent et se disputent à leur sujet.", "قصيدة للمتنبي"],
    mu6: ["mu", "a", "وَإِذَا أَتَتْكَ مَذَمَّتِي مِنْ نَاقِصٍ", "فَهِيَ الشَّهَادَةُ لِي بِأَنِّي كَامِلُ", "If blame of me reaches you from someone lacking, it is testimony for me that I am complete.", "Si un blâme te parvient de la part d'un homme imparfait, c'est un témoignage que je suis accompli.", "قصيدة للمتنبي"],
    bu1: ["bu", "a", "صُنْتُ نَفْسِي عَمَّا يُدَنِّسُ نَفْسِي", "وَتَرَفَّعْتُ عَنْ جَدَا كُلِّ جِبْسِ", "I guarded my soul from whatever sullies it, and I rose above the favours of every petty man.", "J'ai préservé mon âme de ce qui la souille, et je me suis élevé au-dessus des faveurs de tout être vil.", "سينية البحتري"],
    af1: ["af", "a", "أَرَاكَ عَصِيَّ الدَّمْعِ شِيمَتُكَ الصَّبْرُ", "أَمَا لِلْهَوَى نَهْيٌ عَلَيْكَ وَلَا أَمْرُ", "I see you stubborn with tears, patience is your nature; does love have no command or prohibition over you?", "Je te vois retenir tes larmes, la patience est ta nature ; l'amour n'a-t-il sur toi ni ordre ni interdit ?", "قصيدة لأبي فراس الحمداني"],
    sh3: ["sh", "m", "وَلِلْأَوْطَانِ فِي دَمِ كُلِّ حُرٍّ", "يَدٌ سَلَفَتْ وَدَيْنٌ مُسْتَحَقُّ", "For homelands, in the blood of every free man, there is a hand that was given before and a debt that is due.", "Pour les patries, dans le sang de tout homme libre, il y a un bienfait ancien et une dette exigible.", "قصيدة لأحمد شوقي"],
    sh4: ["sh", "m", "قُمْ لِلْمُعَلِّمِ وَفِّهِ التَّبْجِيلَا", "كَادَ المُعَلِّمُ أَنْ يَكُونَ رَسُولَا", "Rise for the teacher and give him due honour; the teacher almost was a messenger.", "Lève-toi pour le maître et rends-lui l'hommage qui lui est dû ; le maître a failli être un messager.", "قصيدة لأحمد شوقي"],
    sb2: ["sb", "m", "وَمَنْ لَا يُحِبُّ صُعُودَ الجِبَالِ", "يَعِشْ أَبَدَ الدَّهْرِ بَيْنَ الحُفَرْ", "Whoever does not love climbing mountains will live forever among the potholes.", "Qui n'aime pas gravir les montagnes vivra pour toujours parmi les trous.", "إرادة الحياة (أبو القاسم الشابي)"],
  };
  AR9.verses = Object.entries(V).map(([k, v]) => ({ k, p: POET[v[0]], e: ERA[v[1]], a1: v[2], a2: v[3], en: v[4], fr: v[5], src: v[6], th: v[7] ? { en: v[7], fr: v[8] } : null }));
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
      <div class="snd2"><span class="ar">${K.esc(AR9.V(x.p.a))}</span> · <span class="ar">${K.esc(AR9.V(x.e.a))}</span> · <span class="ar">${K.esc(x.src)}</span></div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(x[K.lang] || x.en)}</div>`}${x.th && K.lang !== "ar" ? `<div class="snd2"><b>${T("موضوعها")}:</b> ${K.esc(x.th[K.lang] || x.th.en)}</div>` : ""}`));
    const slow = (f) => () => { const x = f(); if (x) x.slow = true; return x; };
    const sp = [slow(pq), slow(eq), slow(lq), slow(mq)];
    return { learn: cards, quiz: mix(sp), makers: sp };
  };
  const jahili = poetry(["iq1", "iq2", "iq3", "tr1", "tr2", "zu1", "zu2", "an1", "an2", "an3", "la1"]), islamic = poetry(["ha1", "ka1"]), abb = poetry(["mu1", "mu2", "mu3", "mu4", "mu5", "mu6", "at1", "bu1", "af1", "iz1"]), modern = poetry(["sh1", "sh2", "sh3", "sh4", "hf1", "hf2", "sb1", "sb2"]);
  const mualla = poetry(["iq1", "tr0", "zu0", "la0", "ak0", "an0", "hz0"]);

  // ---- الشعراء: العصر وأشهر القصائد (معلومات عامة بلا أبيات)
  const PI = [
    ["iq", "j", ["معلقة «قِفَا نَبْكِ»"], "the most famous poet of pre-Islamic Arabia; his Mu'allaqa opens by weeping at a beloved's ruins", "le plus célèbre poète de l'Arabie préislamique ; sa Mu'allaqa s'ouvre sur les ruines de la bien-aimée"],
    ["tr", "j", ["معلقة «لِخَوْلَةَ أَطْلَالٌ»"], "a young pre-Islamic poet who died in his twenties; famous for his Mu'allaqa", "un jeune poète préislamique mort vers vingt ans ; célèbre pour sa Mu'allaqa"],
    ["zu", "j", ["معلقة «أَمِنْ أُمِّ أَوْفَى»"], "the poet of wisdom among the pre-Islamic poets", "le poète de la sagesse parmi les préislamiques"],
    ["an", "j", ["معلقة «هَلْ غَادَرَ الشُّعَرَاءُ»"], "poet and knight, known for courage and for his love of Abla", "poète et chevalier, connu pour son courage et son amour pour Abla"],
    ["la", "j", ["معلقة «عَفَتِ الدِّيَارُ»"], "a pre-Islamic poet who lived a long life; his Mu'allaqa mixes ruins, camel and wisdom", "poète préislamique à la longue vie ; sa Mu'allaqa mêle ruines, chamelle et sagesse"],
    ["ak", "j", ["معلقة «أَلَا هُبِّي بِصَحْنِكِ»"], "chief of the Taghlib tribe; his Mu'allaqa is a poem of tribal pride", "chef de la tribu de Taghlib ; sa Mu'allaqa est un poème de fierté tribale"],
    ["ka", "i", ["«بَانَتْ سُعَادُ»"], "a poet who lived at the turn from pre-Islamic to Islamic times; famous for this ode", "poète à la charnière du préislamique et de l'islam ; célèbre pour cette ode", true],
    ["ha", "i", ["ديوان حَسَّان"], "the poet of the early Islamic community, known for praise and pride poems", "le poète de la première communauté, connu pour ses poèmes de louange et de fierté", true],
    ["mu", "a", ["«عَلَى قَدْرِ أَهْلِ العَزْمِ»", "«مَا كُلُّ مَا يَتَمَنَّى المَرْءُ»"], "the most famous Abbasid-era poet, known for pride and wisdom", "le plus célèbre poète de l'époque abbasside, connu pour la fierté et la sagesse"],
    ["at", "a", ["قصيدة «فَتْحِ عَمُّورِيَّة»"], "an Abbasid poet known for rich, ornate style", "poète abbasside au style riche et ornementé"],
    ["bu", "a", ["سينية البُحْتُرِيّ"], "an Abbasid poet admired for smooth, melodious verse", "poète abbasside admiré pour ses vers fluides et mélodieux"],
    ["af", "a", ["«أَرَاكَ عَصِيَّ الدَّمْعِ»"], "a prince-poet of the Hamdanid court, known for poems written in captivity", "prince-poète de la cour hamdanide, connu pour ses poèmes écrits en captivité"],
    ["iz", "u", ["النُّونِيَّة «أَضْحَى التَّنَائِي»"], "the best-known poet of Andalusia; his Nuniyya is a famous love poem", "le plus célèbre poète d'al-Andalus ; sa Nûniyya est un célèbre poème d'amour"],
    ["sh", "m", ["«قُمْ لِلْمُعَلِّمِ»"], "“the Prince of Poets”, a leader of the modern Arabic poetry revival", "« le Prince des poètes », figure de la renaissance de la poésie arabe moderne"],
    ["hf", "m", ["«اللُّغَةُ العَرَبِيَّةُ تَتَحَدَّثُ عَنْ نَفْسِهَا»"], "“the Poet of the Nile”, a modern Egyptian poet", "« le Poète du Nil », poète égyptien moderne"],
    ["sb", "m", ["«إِرَادَةُ الحَيَاةِ»"], "a young Tunisian poet of the modern era, famous for this poem", "jeune poète tunisien de l'époque moderne, célèbre pour ce poème"],
  ].map((x) => ({ p: POET[x[0]], e: ERA[x[1]], works: x[2], en: x[3], fr: x[4], islamic: !!x[5] }));
  const piOn = () => PI.filter((x) => !x.islamic || AR9.islamic);
  AR9.words.push(...PI.map((x) => ({ a: x.p.a, t: "", en: x.p.en + " — " + x.en, fr: x.p.fr + " — " + x.fr, e: "🖋️", lv: 8 })));
  const poetEra = () => { const x = R(piOn()); return G.termQ("pe:" + x.p.a, `<div class="word">${AR9.A(x.p.a)}</div>` + q(T("من أيّ عصر هذا الشاعر؟")), Object.values(ERA).filter((e) => e !== ERA.i || AR9.islamic), x.e, 4); };
  const poetWork = () => { const l = piOn(), x = R(l), right = x.works[0], wr = K.shuffle(l.filter((y) => y !== x).map((y) => y.works[0])).slice(0, 3);
    return G.wordQ("pw:" + x.p.a, `<div class="word">${AR9.A(x.p.a)}</div>` + q(T("ما أشهر قصائد هذا الشاعر؟")), right, wr); };
  const workPoet = () => { const l = piOn(), x = R(l), pool = [...new Map(l.map((y) => [y.p.a, y.p])).values()];
    return G.termQ("wp:" + x.p.a, `<div class="word">${AR9.A(x.works[0])}</div>` + q(T("من صاحب هذه القصيدة؟")), pool, x.p, 4); };
  const poetMean = () => { if (K.lang === "ar") return null; const l = piOn(), x = R(l), all = K.shuffle([x, ...K.shuffle(l.filter((y) => y !== x)).slice(0, 3)]);
    return AR9.Q("pm:" + x.p.a, `<div class="word">${AR9.A(x.p.a)}</div>` + q(T("ما الذي تعرفه عن هذا الشاعر؟")), all.map((y) => `<span class="ml2">${K.esc(y[K.lang] || y.en)}</span>`), all.indexOf(x), { optsCls: "wide" }); };
  const poetCards = () => piOn().map((x) => AR9.card(`<div class="word">${AR9.A(x.p.a)}</div><div class="snd2"><span class="ar">${K.esc(AR9.V(x.e.a))}</span>${K.lang === "ar" ? "" : ` · ${K.esc(x.e[K.lang] || x.e.en)}`}</div>
    <div class="exlist">${x.works.map((w) => `<div class="exl"><span class="ar">${K.esc(AR9.V(w))}</span></div>`).join("")}</div>${K.lang === "ar" ? "" : `<div class="snd2">${K.esc(x[K.lang] || x.en)}</div>`}`));
  const muaCards = () => [G.explain("المعلقات", "المعلقات سبع قصائد جاهلية طويلة اشتهرت بجودتها ونفاستها، لذلك سُمّيت بذلك. ولكل معلقة شاعر ومطلع مشهور.", []), ...mualla.learn()];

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
    { id: "poets", ic: "🖋️", ti: "الشعراء وعصورهم وأشهر قصائدهم", learn: poetCards, quiz: mix([poetEra, poetWork, workPoet, poetMean]) },
    { id: "mualla", hold: true, ic: "📜", ti: "المعلقات", learn: muaCards, quiz: mualla.quiz },
    { id: "jahili", hold: true, ic: "🏜️", ti: "الشعر الجاهلي", learn: jahili.learn, quiz: jahili.quiz },
    { id: "islamic", hold: true, ic: "🌙", ti: "شعر صدر الإسلام", learn: islamic.learn, quiz: islamic.quiz, islamic: true },
    { id: "abbasid", hold: true, ic: "🏛️", ti: "الشعر العباسي والأندلسي", learn: abb.learn, quiz: abb.quiz },
    { id: "modern", hold: true, ic: "🖋️", ti: "الشعر الحديث", learn: modern.learn, quiz: modern.quiz },
    { id: "rhet", ic: "🎭", ti: "البلاغة: التشبيه والاستعارة والكناية", learn: fgCards, quiz: mix([fgQ, knQ, tashQ, fgQ]) },
    { id: "test", ic: "🏁", ti: "اختبار المستوى 8", test: () => AR9.mix([pvLast, pvMean, poetEra, poetWork, workPoet, ...(AR9.poetryOn ? [...jahili.makers, ...abb.makers, ...modern.makers, ...mualla.makers] : []), fgQ, knQ, tashQ].map((f) => () => f()), 10) },
  ];
  AR9.proverbs = PV;
})();
