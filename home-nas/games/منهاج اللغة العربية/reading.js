// أقسام «اقرأ النص»: نص عربي كامل على الصفحة ثم 10 أسئلة اختيار من متعدد عنه. الأسئلة والخيارات بالعربية مع ترجمة بلغة المتعلم.
// كل سؤال: a (العربية)، en، fr، o: خيارات [{a,en,fr}]، k: فهرس الصحيح. gloss: كلمات مساعدة بلغة المتعلم.
(function () {
  const AR9 = window.AR9;
  const o = (a, en, fr) => ({ a, en, fr });
  const g = (a, t, en, fr) => ({ a, t, en, fr });
  const Q = (a, en, fr, opts, k) => ({ a, en, fr, o: opts, k });
  const story1 = {
    title: "في السوق",
    paras: ["ذَهَبَ سَامِي إِلَى السُّوقِ يَوْمَ السَّبْتِ. اشْتَرَى خَمْسَ تُفَّاحَاتٍ حَمْرَاءَ وَثَلَاثَ مَوْزَاتٍ. ثُمَّ اشْتَرَى خُبْزًا وَحَلِيبًا لِأُمِّهِ.",
      "كَانَ الجَوُّ جَمِيلًا وَالشَّمْسُ سَاطِعَةٌ. فِي الطَّرِيقِ رَأَى صَدِيقَهُ كَرِيمًا. قَالَ كَرِيمٌ: «مَرْحَبًا يَا سَامِي!» فَابْتَسَمَ سَامِي وَقَالَ: «مَرْحَبًا يَا كَرِيمُ، كَيْفَ حَالُكَ؟» قَالَ كَرِيمٌ: «أَنَا بِخَيْرٍ، شُكْرًا». ثُمَّ رَجَعَ سَامِي إِلَى البَيْتِ."],
    gloss: [g("السُّوق", "as-suuq", "the market", "le marché"), g("اشْتَرَى", "ishtaraa", "he bought", "il a acheté"), g("تُفَّاحَات", "tuffaahaat", "apples", "pommes"), g("خُبْز", "khubz", "bread", "pain"), g("حَلِيب", "haleeb", "milk", "lait"),
      g("الجَوّ", "al-jaww", "the weather", "le temps"), g("سَاطِعَة", "saati'a", "bright", "éclatante"), g("صَدِيق", "sadeeq", "friend", "ami"), g("ابْتَسَمَ", "ibtasama", "he smiled", "il a souri"), g("رَجَعَ", "raja'a", "he returned", "il est rentré")],
    qs: [
      Q("مَنْ ذَهَبَ إِلَى السُّوقِ؟", "Who went to the market?", "Qui est allé au marché ?", [o("سَامِي", "Sami", "Sami"), o("كَرِيم", "Karim", "Karim"), o("أَبُوهُ", "His father", "Son père"), o("أُمُّهُ", "His mother", "Sa mère")], 0),
      Q("فِي أَيِّ يَوْمٍ ذَهَبَ؟", "On which day did he go?", "Quel jour y est-il allé ?", [o("يَوْمَ السَّبْتِ", "Saturday", "samedi"), o("يَوْمَ الأَحَدِ", "Sunday", "dimanche"), o("يَوْمَ الخَمِيسِ", "Thursday", "jeudi"), o("يَوْمَ الاثْنَيْنِ", "Monday", "lundi")], 0),
      Q("كَمْ تُفَّاحَةً اشْتَرَى؟", "How many apples did he buy?", "Combien de pommes a-t-il achetées ?", [o("خَمْسَ تُفَّاحَاتٍ", "five apples", "cinq pommes"), o("ثَلَاثَ تُفَّاحَاتٍ", "three apples", "trois pommes"), o("عَشْرَ تُفَّاحَاتٍ", "ten apples", "dix pommes"), o("تُفَّاحَتَيْنِ", "two apples", "deux pommes")], 0),
      Q("مَا لَوْنُ التُّفَّاحِ؟", "What colour are the apples?", "De quelle couleur sont les pommes ?", [o("أَحْمَر", "red", "rouge"), o("أَخْضَر", "green", "vert"), o("أَصْفَر", "yellow", "jaune"), o("أَزْرَق", "blue", "bleu")], 0),
      Q("مَاذَا اشْتَرَى لِأُمِّهِ؟", "What did he buy for his mother?", "Qu'a-t-il acheté pour sa mère ?", [o("خُبْزًا وَحَلِيبًا", "bread and milk", "du pain et du lait"), o("سَمَكًا", "fish", "du poisson"), o("قَهْوَةً", "coffee", "du café"), o("لَحْمًا", "meat", "de la viande")], 0),
      Q("كَيْفَ كَانَ الجَوُّ؟", "What was the weather like?", "Quel temps faisait-il ?", [o("جَمِيلًا", "beautiful", "beau"), o("بَارِدًا", "cold", "froid"), o("مُمْطِرًا", "rainy", "pluvieux"), o("مُظْلِمًا", "dark", "sombre")], 0),
      Q("مَنْ رَأَى سَامِي فِي الطَّرِيقِ؟", "Whom did Sami see on the way?", "Qui Sami a-t-il vu en chemin ?", [o("كَرِيمًا", "Karim", "Karim"), o("أَخَاهُ", "his brother", "son frère"), o("مُعَلِّمَهُ", "his teacher", "son professeur"), o("جَدَّهُ", "his grandfather", "son grand-père")], 0),
      Q("مَاذَا قَالَ كَرِيمٌ؟", "What did Karim say?", "Qu'a dit Karim ?", [o("مَرْحَبًا يَا سَامِي", "Hello, Sami", "Bonjour, Sami"), o("إِلَى اللِّقَاءِ", "See you", "À bientôt"), o("شُكْرًا", "Thank you", "Merci"), o("صَبَاحُ الخَيْرِ", "Good morning", "Bonjour (matin)")], 0),
      Q("كَيْفَ حَالُ كَرِيمٍ؟", "How is Karim?", "Comment va Karim ?", [o("بِخَيْرٍ", "fine", "bien"), o("مَرِيضٌ", "sick", "malade"), o("تَعِبٌ", "tired", "fatigué"), o("حَزِينٌ", "sad", "triste")], 0),
      Q("إِلَى أَيْنَ رَجَعَ سَامِي؟", "Where did Sami go back to?", "Où Sami est-il rentré ?", [o("إِلَى البَيْتِ", "home", "à la maison"), o("إِلَى المَدْرَسَةِ", "to school", "à l'école"), o("إِلَى السُّوقِ", "to the market", "au marché"), o("إِلَى المَطَارِ", "to the airport", "à l'aéroport")], 0),
    ],
  };
  const story2 = {
    title: "موعد عند الطبيب",
    paras: ["اسْمِي لَيْلَى وَأَنَا أَسْكُنُ فِي مَدِينَةٍ جَدِيدَةٍ. مُنْذُ يَوْمَيْنِ وَأَنَا أَشْعُرُ بِأَلَمٍ فِي رَأْسِي. اتَّصَلْتُ بِالعِيَادَةِ وَسَأَلْتُ: «هَلْ عِنْدَكُمْ مَوْعِدٌ اليَوْمَ؟» قَالَتِ المُوَظَّفَةُ: «نَعَمْ، السَّاعَةَ الثَّالِثَةَ».",
      "ذَهَبْتُ إِلَى العِيَادَةِ بِالقِطَارِ وَمَعِي صَدِيقَتِي. سَأَلَنِي الطَّبِيبُ: «مَا المُشْكِلَةُ؟» قُلْتُ: «عِنْدِي أَلَمٌ فِي رَأْسِي». فَحَصَنِي الطَّبِيبُ وَكَتَبَ لِي دَوَاءً. ثُمَّ شَكَرْتُهُ وَذَهَبْتُ إِلَى الصَّيْدَلِيَّةِ."],
    gloss: [g("عِيَادَة", "'iyaada", "clinic", "cabinet médical"), g("أَلَم", "alam", "pain", "douleur"), g("أَشْعُرُ", "ash'uru", "I feel", "je ressens"), g("مَوْعِد", "maw'id", "appointment", "rendez-vous"), g("المُوَظَّفَة", "al-muwazzafa", "the employee (f.)", "l'employée"),
      g("طَبِيب", "tabeeb", "doctor", "médecin"), g("فَحَصَ", "fahasa", "he examined", "il a examiné"), g("دَوَاء", "dawaa'", "medicine", "médicament"), g("شَكَرَ", "shakara", "he thanked", "il a remercié"), g("صَيْدَلِيَّة", "saydaliyya", "pharmacy", "pharmacie")],
    qs: [
      Q("مَا اسْمُ المُتَحَدِّثَةِ؟", "What is the speaker's name?", "Comment s'appelle la narratrice ?", [o("لَيْلَى", "Layla", "Layla"), o("سَلْمَى", "Salma", "Salma"), o("مَرْيَم", "Maryam", "Maryam"), o("هِنْد", "Hind", "Hind")], 0),
      Q("أَيْنَ تَسْكُنُ؟", "Where does she live?", "Où habite-t-elle ?", [o("فِي مَدِينَةٍ جَدِيدَةٍ", "in a new city", "dans une nouvelle ville"), o("فِي قَرْيَةٍ صَغِيرَةٍ", "in a small village", "dans un petit village"), o("فِي مَدِينَةٍ قَدِيمَةٍ", "in an old city", "dans une vieille ville"), o("عَلَى جَبَلٍ", "on a mountain", "sur une montagne")], 0),
      Q("أَيْنَ تَشْعُرُ بِالأَلَمِ؟", "Where does she feel pain?", "Où a-t-elle mal ?", [o("فِي رَأْسِهَا", "in her head", "à la tête"), o("فِي يَدِهَا", "in her hand", "à la main"), o("فِي رِجْلِهَا", "in her leg", "à la jambe"), o("فِي أُذُنِهَا", "in her ear", "à l'oreille")], 0),
      Q("مُنْذُ مَتَى تَشْعُرُ بِالأَلَمِ؟", "Since when does she feel pain?", "Depuis quand a-t-elle mal ?", [o("مُنْذُ يَوْمَيْنِ", "for two days", "depuis deux jours"), o("مُنْذُ سَنَةٍ", "for a year", "depuis un an"), o("مُنْذُ سَاعَةٍ", "for an hour", "depuis une heure"), o("مُنْذُ شَهْرٍ", "for a month", "depuis un mois")], 0),
      Q("بِمَنِ اتَّصَلَتْ؟", "Whom did she call?", "Qui a-t-elle appelé ?", [o("بِالعِيَادَةِ", "the clinic", "le cabinet"), o("بِالمَدْرَسَةِ", "the school", "l'école"), o("بِالمَطَارِ", "the airport", "l'aéroport"), o("بِالسُّوقِ", "the market", "le marché")], 0),
      Q("فِي أَيِّ سَاعَةٍ المَوْعِدُ؟", "At what time is the appointment?", "À quelle heure est le rendez-vous ?", [o("الثَّالِثَةِ", "three o'clock", "trois heures"), o("الأُولَى", "one o'clock", "une heure"), o("الخَامِسَةِ", "five o'clock", "cinq heures"), o("العَاشِرَةِ", "ten o'clock", "dix heures")], 0),
      Q("كَيْفَ ذَهَبَتْ إِلَى العِيَادَةِ؟", "How did she get to the clinic?", "Comment est-elle allée au cabinet ?", [o("بِالقِطَارِ", "by train", "en train"), o("بِالسَّيَّارَةِ", "by car", "en voiture"), o("بِالطَّائِرَةِ", "by plane", "en avion"), o("بِالدَّرَّاجَةِ", "by bicycle", "à vélo")], 0),
      Q("مَعَ مَنْ ذَهَبَتْ؟", "Who went with her?", "Avec qui est-elle allée ?", [o("مَعَ صَدِيقَتِهَا", "with her friend", "avec son amie"), o("مَعَ أُمِّهَا", "with her mother", "avec sa mère"), o("مَعَ أَخِيهَا", "with her brother", "avec son frère"), o("وَحْدَهَا", "alone", "seule")], 0),
      Q("مَاذَا كَتَبَ الطَّبِيبُ؟", "What did the doctor write?", "Qu'a écrit le médecin ?", [o("دَوَاءً", "a medicine", "un médicament"), o("رِسَالَةً", "a letter", "une lettre"), o("كِتَابًا", "a book", "un livre"), o("اسْمًا", "a name", "un nom")], 0),
      Q("إِلَى أَيْنَ ذَهَبَتْ بَعْدَ العِيَادَةِ؟", "Where did she go after the clinic?", "Où est-elle allée après le cabinet ?", [o("إِلَى الصَّيْدَلِيَّةِ", "to the pharmacy", "à la pharmacie"), o("إِلَى البَيْتِ", "home", "à la maison"), o("إِلَى السُّوقِ", "to the market", "au marché"), o("إِلَى المَدْرَسَةِ", "to school", "à l'école")], 0),
    ],
  };
  const add = (lv, id, ic, ti, story) => { const arr = AR9.sec[lv], at = arr.findIndex((x) => x.id === "test"); arr.splice(at, 0, { id, ic, ti, story }); };
  add(4, "story", "📖", "اقرأ النص: في السوق", story1);
  add(5, "story", "📖", "اقرأ النص: موعد عند الطبيب", story2);
  AR9.stories = [story1, story2];
})();
