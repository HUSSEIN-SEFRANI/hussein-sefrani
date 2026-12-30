// بنك الكلمات والجمل للمستويين 2–3 (كلمات مشكولة مع صورة). [العربية، النطق، English، Français، رمز]. الفرنسية تحتاج مراجعة ناطق.
(function () {
  const W = [
    ["بَاب", "baab", "door", "porte", "🚪"], ["كِتَاب", "kitaab", "book", "livre", "📖"], ["قَلَم", "qalam", "pen", "stylo", "✏️"], ["بَيْت", "bayt", "house", "maison", "🏠"],
    ["شَمْس", "shams", "sun", "soleil", "☀️"], ["قَمَر", "qamar", "moon", "lune", "🌙"], ["نَجْمَة", "najma", "star", "étoile", "⭐"], ["شَجَرَة", "shajara", "tree", "arbre", "🌳"],
    ["زَهْرَة", "zahra", "flower", "fleur", "🌸"], ["كَلْب", "kalb", "dog", "chien", "🐶"], ["قِطّ", "qitt", "cat", "chat", "🐱"], ["سَمَك", "samak", "fish", "poisson", "🐟"],
    ["طَائِر", "taa'ir", "bird", "oiseau", "🐦"], ["فِيل", "feel", "elephant", "éléphant", "🐘"], ["أَسَد", "asad", "lion", "lion", "🦁"], ["جَمَل", "jamal", "camel", "chameau", "🐪"],
    ["حِصَان", "hisaan", "horse", "cheval", "🐴"], ["بَقَرَة", "baqara", "cow", "vache", "🐄"], ["خُبْز", "khubz", "bread", "pain", "🍞"], ["مَاء", "maa'", "water", "eau", "💧"],
    ["حَلِيب", "haleeb", "milk", "lait", "🥛"], ["تُفَّاحَة", "tuffaaha", "apple", "pomme", "🍎"], ["مَوْز", "mawz", "banana", "banane", "🍌"], ["عِنَب", "'inab", "grapes", "raisin", "🍇"],
    ["لَيْمُون", "laymoon", "lemon", "citron", "🍋"], ["سَيَّارَة", "sayyaara", "car", "voiture", "🚗"], ["طَائِرَة", "taa'ira", "airplane", "avion", "✈️"], ["قِطَار", "qitaar", "train", "train", "🚆"],
    ["دَرَّاجَة", "darraaja", "bicycle", "vélo", "🚲"], ["سَاعَة", "saa'a", "clock", "horloge", "⏰"], ["كُرْسِيّ", "kursiyy", "chair", "chaise", "🪑"], ["مِفْتَاح", "miftaah", "key", "clé", "🔑"],
    ["هَاتِف", "haatif", "phone", "téléphone", "📱"], ["نَظَّارَة", "nazzaara", "glasses", "lunettes", "👓"], ["حَقِيبَة", "haqeeba", "bag", "sac", "🎒"], ["يَد", "yad", "hand", "main", "✋"],
    ["عَيْن", "'ayn", "eye", "œil", "👁️"], ["قَلْب", "qalb", "heart", "cœur", "❤️"], ["وَرْدَة", "warda", "rose", "rose", "🌹"], ["نَار", "naar", "fire", "feu", "🔥"],
    ["ثَلْج", "thalj", "snow", "neige", "❄️"], ["مَطَر", "matar", "rain", "pluie", "🌧️"], ["جَبَل", "jabal", "mountain", "montagne", "⛰️"], ["بَحْر", "bahr", "sea", "mer", "🌊"],
    ["مَدْرَسَة", "madrasa", "school", "école", "🏫"], ["مُسْتَشْفَى", "mustashfa", "hospital", "hôpital", "🏥"],
  ];
  const S = [
    ["هَذَا بَيْتٌ", "haadhaa baytun", "This is a house.", "Ceci est une maison.", "🏠"], ["هَذِهِ شَجَرَةٌ", "haadhihi shajaratun", "This is a tree.", "Ceci est un arbre.", "🌳"],
    ["الشَّمْسُ كَبِيرَةٌ", "ash-shamsu kabeeratun", "The sun is big.", "Le soleil est grand.", "☀️"], ["القَمَرُ جَمِيلٌ", "al-qamaru jameelun", "The moon is beautiful.", "La lune est belle.", "🌙"],
    ["الكَلْبُ صَغِيرٌ", "al-kalbu sagheerun", "The dog is small.", "Le chien est petit.", "🐶"], ["المَاءُ بَارِدٌ", "al-maa'u baaridun", "The water is cold.", "L'eau est froide.", "🧊"],
    ["الوَلَدُ فِي البَيْتِ", "al-waladu fil-bayti", "The boy is in the house.", "Le garçon est dans la maison.", "👦"], ["القِطَّةُ تَشْرَبُ الحَلِيبَ", "al-qittatu tashrabu al-haleeba", "The cat drinks the milk.", "La chatte boit le lait.", "🥛"],
    ["الطَّائِرُ يَطِيرُ", "at-taa'iru yateeru", "The bird flies.", "L'oiseau vole.", "🕊️"], ["أَنَا أُحِبُّ التُّفَّاحَ", "anaa uhibbu at-tuffaaha", "I like apples.", "J'aime les pommes.", "🍎"],
  ];
  AR9.bank = W.map((w) => ({ a: w[0], t: w[1], en: w[2], fr: w[3], e: w[4], lv: 3 }));
  AR9.sentences = S.map((w) => ({ a: w[0], t: w[1], en: w[2], fr: w[3], e: w[4] }));
  AR9.bank.forEach((w) => AR9.words.push(w));
})();
