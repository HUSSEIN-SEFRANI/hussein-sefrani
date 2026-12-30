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
  const story3 = {
    title: "رسالة إلى صديق",
    paras: ["عَزِيزِي كَرِيمُ، أَكْتُبُ إِلَيْكَ مِنْ مَدِينَةٍ جَمِيلَةٍ عَلَى شَاطِئِ البَحْرِ. سَكَنْتُ فِي بَيْتٍ صَغِيرٍ مَعَ صَدِيقَيْنِ مِنَ الجَامِعَةِ. فِي الصَّبَاحِ نَذْهَبُ إِلَى الجَامِعَةِ بِالدَّرَّاجَةِ، وَفِي المَسَاءِ نَقْرَأُ الكُتُبَ وَنَطْبُخُ العَشَاءَ.",
      "أُحِبُّ المَكْتَبَةَ الكَبِيرَةَ فِي وَسَطِ المَدِينَةِ، وَقَدِ اشْتَرَيْتُ مِنْهَا ثَلَاثَةَ كُتُبٍ جَدِيدَةٍ. لَمْ أَزُرِ المَتْحَفَ بَعْدُ، لَكِنَّنِي سَأَزُورُهُ يَوْمَ الأَحَدِ. اُكْتُبْ لِي قَرِيبًا وَأَخْبِرْنِي عَنْ أَخْبَارِكَ. صَدِيقُكَ، سَلِيمٌ."],
    gloss: [g("شَاطِئ", "shaati'", "shore, beach", "rivage, plage"), g("سَكَنْتُ", "sakantu", "I live / I settled", "j'habite"), g("الجَامِعَة", "al-jaami'a", "the university", "l'université"), g("نَطْبُخ", "natbukh", "we cook", "nous cuisinons"), g("العَشَاء", "al-'ashaa'", "dinner", "le dîner"),
      g("المَكْتَبَة", "al-maktaba", "the library", "la bibliothèque"), g("اشْتَرَيْتُ", "ishtaraytu", "I bought", "j'ai acheté"), g("المَتْحَف", "al-mathaf", "the museum", "le musée"), g("أَخْبِرْنِي", "akhbirnii", "tell me", "dis-moi"), g("أَخْبَار", "akhbaar", "news", "nouvelles")],
    qs: [
      Q("مَنْ يَكْتُبُ الرِّسَالَةَ؟", "Who writes the letter?", "Qui écrit la lettre ?", [o("سَلِيمٌ", "Salim", "Salim"), o("كَرِيمٌ", "Karim", "Karim"), o("مُعَلِّمٌ", "a teacher", "un professeur"), o("أَخُوهُ", "his brother", "son frère")], 0),
      Q("أَيْنَ تَقَعُ المَدِينَةُ؟", "Where is the city?", "Où se trouve la ville ?", [o("عَلَى شَاطِئِ البَحْرِ", "on the seashore", "au bord de la mer"), o("عَلَى جَبَلٍ", "on a mountain", "sur une montagne"), o("فِي صَحْرَاءَ", "in a desert", "dans un désert"), o("بِجَانِبِ نَهْرٍ", "next to a river", "près d'un fleuve")], 0),
      Q("مَعَ مَنْ يَسْكُنُ؟", "Who does he live with?", "Avec qui habite-t-il ?", [o("مَعَ صَدِيقَيْنِ", "with two friends", "avec deux amis"), o("مَعَ أُسْرَتِهِ", "with his family", "avec sa famille"), o("وَحْدَهُ", "alone", "seul"), o("مَعَ أَخِيهِ", "with his brother", "avec son frère")], 0),
      Q("كَيْفَ يَذْهَبُونَ إِلَى الجَامِعَةِ؟", "How do they go to university?", "Comment vont-ils à l'université ?", [o("بِالدَّرَّاجَةِ", "by bicycle", "à vélo"), o("بِالقِطَارِ", "by train", "en train"), o("بِالسَّيَّارَةِ", "by car", "en voiture"), o("سَيْرًا عَلَى الأَقْدَامِ", "on foot", "à pied")], 0),
      Q("مَاذَا يَفْعَلُونَ فِي المَسَاءِ؟", "What do they do in the evening?", "Que font-ils le soir ?", [o("نَقْرَأُ الكُتُبَ وَنَطْبُخُ العَشَاءَ", "read books and cook dinner", "lisent des livres et cuisinent le dîner"), o("نَلْعَبُ كُرَةَ القَدَمِ", "play football", "jouent au football"), o("نُشَاهِدُ التِّلْفَازَ", "watch TV", "regardent la télévision"), o("نَنَامُ مُبَكِّرًا", "go to bed early", "se couchent tôt")], 0),
      Q("أَيْنَ المَكْتَبَةُ؟", "Where is the library?", "Où est la bibliothèque ?", [o("فِي وَسَطِ المَدِينَةِ", "in the city centre", "au centre-ville"), o("عِنْدَ الشَّاطِئِ", "at the beach", "à la plage"), o("قُرْبَ الجَامِعَةِ", "near the university", "près de l'université"), o("فِي البَيْتِ", "at home", "à la maison")], 0),
      Q("كَمْ كِتَابًا اشْتَرَى؟", "How many books did he buy?", "Combien de livres a-t-il achetés ?", [o("ثَلَاثَةَ كُتُبٍ", "three books", "trois livres"), o("كِتَابَيْنِ", "two books", "deux livres"), o("خَمْسَةَ كُتُبٍ", "five books", "cinq livres"), o("كِتَابًا وَاحِدًا", "one book", "un livre")], 0),
      Q("هَلْ زَارَ المَتْحَفَ؟", "Has he visited the museum?", "A-t-il visité le musée ?", [o("لَا، لَمْ يَزُرْهُ بَعْدُ", "No, not yet", "Non, pas encore"), o("نَعَمْ، زَارَهُ أَمْسِ", "Yes, yesterday", "Oui, hier"), o("نَعَمْ، زَارَهُ اليَوْمَ", "Yes, today", "Oui, aujourd'hui"), o("لَا يُحِبُّ المَتَاحِفَ", "He does not like museums", "Il n'aime pas les musées")], 0),
      Q("مَتَى سَيَزُورُ المَتْحَفَ؟", "When will he visit the museum?", "Quand visitera-t-il le musée ?", [o("يَوْمَ الأَحَدِ", "on Sunday", "dimanche"), o("يَوْمَ السَّبْتِ", "on Saturday", "samedi"), o("غَدًا", "tomorrow", "demain"), o("أَمْسِ", "yesterday", "hier")], 0),
      Q("مَاذَا يَطْلُبُ مِنْ صَدِيقِهِ؟", "What does he ask his friend to do?", "Que demande-t-il à son ami ?", [o("أَنْ يَكْتُبَ لَهُ قَرِيبًا", "to write to him soon", "de lui écrire bientôt"), o("أَنْ يَزُورَهُ", "to visit him", "de lui rendre visite"), o("أَنْ يُرْسِلَ نُقُودًا", "to send money", "d'envoyer de l'argent"), o("أَنْ يَشْتَرِيَ كُتُبًا", "to buy books", "d'acheter des livres")], 0),
    ],
  };
  const story4 = {
    title: "رحلة إلى الجبل",
    paras: ["فِي صَبَاحٍ مُشْمِسٍ خَرَجَتِ العَائِلَةُ إِلَى الجَبَلِ. حَمَلَ الأَبُ الطَّعَامَ وَحَمَلَتِ الأُمُّ المَاءَ البَارِدَ. صَعِدَ الأَوْلَادُ الطَّرِيقَ الطَّوِيلَ مَسْرُورِينَ.",
      "عِنْدَ القِمَّةِ جَلَسُوا تَحْتَ شَجَرَةٍ كَبِيرَةٍ وَأَكَلُوا بِشَهِيَّةٍ. قَالَتِ البِنْتُ: «مَا أَجْمَلَ الجَبَلَ!» وَقَالَ الوَلَدُ: «لَنْ أَنْسَى هَذَا اليَوْمَ». فِي المَسَاءِ نَزَلُوا وَهُمْ تَعِبُونَ وَلَكِنَّهُمْ سُعَدَاءُ."],
    gloss: [g("مُشْمِس", "mushmis", "sunny", "ensoleillé"), g("خَرَجَتْ", "kharajat", "she went out", "elle est sortie"), g("حَمَلَ", "hamala", "he carried", "il a porté"), g("صَعِدَ", "sa'ida", "he climbed", "il a gravi"), g("مَسْرُورِينَ", "masroorin", "happy (pl.)", "joyeux"),
      g("القِمَّة", "al-qimma", "the summit", "le sommet"), g("بِشَهِيَّةٍ", "bishahiyya", "with appetite", "avec appétit"), g("مَا أَجْمَلَ", "maa ajmala", "how beautiful!", "comme c'est beau !"), g("أَنْسَى", "ansaa", "I forget", "j'oublie"), g("نَزَلُوا", "nazaluu", "they went down", "ils sont descendus")],
    qs: [
      Q("إِلَى أَيْنَ خَرَجَتِ العَائِلَةُ؟", "Where did the family go?", "Où la famille est-elle allée ?", [o("إِلَى الجَبَلِ", "to the mountain", "à la montagne"), o("إِلَى البَحْرِ", "to the sea", "à la mer"), o("إِلَى السُّوقِ", "to the market", "au marché"), o("إِلَى الغَابَةِ", "to the forest", "à la forêt")], 0),
      Q("كَيْفَ كَانَ الصَّبَاحُ؟", "What was the morning like?", "Comment était le matin ?", [o("مُشْمِسًا", "sunny", "ensoleillé"), o("مُمْطِرًا", "rainy", "pluvieux"), o("بَارِدًا", "cold", "froid"), o("ثَلْجِيًّا", "snowy", "neigeux")], 0),
      Q("مَنْ حَمَلَ الطَّعَامَ؟", "Who carried the food?", "Qui a porté la nourriture ?", [o("الأَبُ", "the father", "le père"), o("الأُمُّ", "the mother", "la mère"), o("البِنْتُ", "the girl", "la fille"), o("الوَلَدُ", "the boy", "le garçon")], 0),
      Q("مَاذَا حَمَلَتِ الأُمُّ؟", "What did the mother carry?", "Qu'a porté la mère ?", [o("المَاءَ البَارِدَ", "the cold water", "l'eau froide"), o("الطَّعَامَ", "the food", "la nourriture"), o("الكُتُبَ", "the books", "les livres"), o("الحَقَائِبَ", "the bags", "les sacs")], 0),
      Q("كَيْفَ صَعِدَ الأَوْلَادُ؟", "In what state did the children climb?", "Dans quel état les enfants ont-ils gravi ?", [o("مَسْرُورِينَ", "happy", "joyeux"), o("غَاضِبِينَ", "angry", "en colère"), o("خَائِفِينَ", "afraid", "effrayés"), o("نَائِمِينَ", "asleep", "endormis")], 0),
      Q("أَيْنَ جَلَسُوا؟", "Where did they sit?", "Où se sont-ils assis ?", [o("تَحْتَ شَجَرَةٍ كَبِيرَةٍ", "under a big tree", "sous un grand arbre"), o("فِي كَهْفٍ", "in a cave", "dans une grotte"), o("عَلَى صَخْرَةٍ", "on a rock", "sur un rocher"), o("فِي خَيْمَةٍ", "in a tent", "dans une tente")], 0),
      Q("مَاذَا قَالَتِ البِنْتُ؟", "What did the girl say?", "Qu'a dit la fille ?", [o("مَا أَجْمَلَ الجَبَلَ", "How beautiful the mountain is!", "Que la montagne est belle !"), o("مَا أَبْرَدَ الطَّقْسَ", "How cold the weather is!", "Qu'il fait froid !"), o("مَا أَطْوَلَ الطَّرِيقَ", "How long the road is!", "Que la route est longue !"), o("مَا أَجْمَلَ البَحْرَ", "How beautiful the sea is!", "Que la mer est belle !")], 0),
      Q("مَاذَا قَالَ الوَلَدُ؟", "What did the boy say?", "Qu'a dit le garçon ?", [o("لَنْ أَنْسَى هَذَا اليَوْمَ", "I will not forget this day", "Je n'oublierai pas ce jour"), o("سَأَنَامُ الآنَ", "I will sleep now", "Je vais dormir maintenant"), o("أُرِيدُ العَوْدَةَ", "I want to go back", "Je veux rentrer"), o("أَنَا جَائِعٌ", "I am hungry", "J'ai faim")], 0),
      Q("مَتَى نَزَلُوا؟", "When did they come down?", "Quand sont-ils descendus ?", [o("فِي المَسَاءِ", "in the evening", "le soir"), o("فِي الصَّبَاحِ", "in the morning", "le matin"), o("عِنْدَ الظُّهْرِ", "at noon", "à midi"), o("فِي اللَّيْلِ", "at night", "la nuit")], 0),
      Q("كَيْفَ كَانَ شُعُورُهُمْ فِي النِّهَايَةِ؟", "How did they feel at the end?", "Comment se sentaient-ils à la fin ?", [o("تَعِبُونَ وَلَكِنَّهُمْ سُعَدَاءُ", "tired but happy", "fatigués mais heureux"), o("حَزَانَى وَغَاضِبُونَ", "sad and angry", "tristes et en colère"), o("خَائِفُونَ وَحِيدُونَ", "afraid and alone", "effrayés et seuls"), o("مَلُّوا مِنَ الرِّحْلَةِ", "bored of the trip", "las du voyage")], 0),
    ],
  };
  const add = (lv, id, ic, ti, story) => { const arr = AR9.sec[lv], at = arr.findIndex((x) => x.id === "test"); arr.splice(at, 0, { id, ic, ti, story }); };
  add(4, "story", "📖", "اقرأ النص: في السوق", story1);
  add(5, "story", "📖", "اقرأ النص: موعد عند الطبيب", story2);
  add(6, "story", "📖", "اقرأ النص: رسالة إلى صديق", story3);
  add(7, "story", "📖", "اقرأ النص: رحلة إلى الجبل", story4);
  AR9.stories = [story1, story2, story3, story4];
})();
