// بيانات الحروف الـ28 (المستوى 1). المحتوى العربي مشكول؛ المعاني بالإنجليزية والفرنسية (الفرنسية تحتاج مراجعة ناطق).
// n = اسم الحرف، nt = اسمه بحروف لاتينية، s = أقرب صوت (en/fr)، sd = الصوت بحروف لاتينية بسيطة،
// j = هل يتصل بما بعده، d = [عدد النقاط, "a" فوق | "b" تحت]، g = مجموعة الشكل المتشابه، w = كلمة مثال.
window.AR9 = window.AR9 || {}; AR9.words = AR9.words || []; AR9.sec = AR9.sec || {};
(function () {
  const L = [
    { c: "ا", n: "أَلِف", nt: "alif", sd: "aa", s: { en: "long “a” as in “father”", fr: "« a » long comme dans « pâte »" }, j: 0, d: [0], g: "a", w: { a: "أَسَد", t: "asad", en: "lion", fr: "lion", e: "🦁" } },
    { c: "ب", n: "بَاء", nt: "baa", sd: "b", s: { en: "“b” as in “book”", fr: "« b » comme dans « bateau »" }, j: 1, d: [1, "b"], g: "b", w: { a: "بَيْت", t: "bayt", en: "house", fr: "maison", e: "🏠" } },
    { c: "ت", n: "تَاء", nt: "taa", sd: "t", s: { en: "“t” as in “tea”", fr: "« t » comme dans « table »" }, j: 1, d: [2, "a"], g: "b", w: { a: "تُفَّاحَة", t: "tuffaaha", en: "apple", fr: "pomme", e: "🍎" } },
    { c: "ث", n: "ثَاء", nt: "thaa", sd: "th", s: { en: "“th” as in “think”", fr: "comme le « th » anglais de « think »" }, j: 1, d: [3, "a"], g: "b", w: { a: "ثَعْلَب", t: "tha'lab", en: "fox", fr: "renard", e: "🦊" } },
    { c: "ج", n: "جِيم", nt: "jeem", sd: "j", s: { en: "“j” as in “jam”", fr: "« dj » comme dans « djinn »" }, j: 1, d: [1, "b"], g: "j", w: { a: "جَمَل", t: "jamal", en: "camel", fr: "chameau", e: "🐪" } },
    { c: "ح", n: "حَاء", nt: "Haa", sd: "H", s: { en: "a breathy “h” from the middle of the throat", fr: "un « h » soufflé du fond de la gorge" }, j: 1, d: [0], g: "j", w: { a: "حِصَان", t: "hisaan", en: "horse", fr: "cheval", e: "🐴" } },
    { c: "خ", n: "خَاء", nt: "khaa", sd: "kh", s: { en: "like “ch” in Scottish “loch”", fr: "comme la « jota » espagnole ou le « ch » allemand de « Bach »" }, j: 1, d: [1, "a"], g: "j", w: { a: "خُبْز", t: "khubz", en: "bread", fr: "pain", e: "🍞" } },
    { c: "د", n: "دَال", nt: "daal", sd: "d", s: { en: "“d” as in “door”", fr: "« d » comme dans « dos »" }, j: 0, d: [0], g: "d", w: { a: "دُبّ", t: "dubb", en: "bear", fr: "ours", e: "🐻" } },
    { c: "ذ", n: "ذَال", nt: "dhaal", sd: "dh", s: { en: "“th” as in “this”", fr: "comme le « th » anglais de « this »" }, j: 0, d: [1, "a"], g: "d", w: { a: "ذُرَة", t: "dhura", en: "corn", fr: "maïs", e: "🌽" } },
    { c: "ر", n: "رَاء", nt: "raa", sd: "r", s: { en: "a rolled “r” (tongue taps the roof)", fr: "un « r » roulé (comme en espagnol ou en italien)" }, j: 0, d: [0], g: "r", w: { a: "رَجُل", t: "rajul", en: "man", fr: "homme", e: "👨" } },
    { c: "ز", n: "زَاي", nt: "zaay", sd: "z", s: { en: "“z” as in “zoo”", fr: "« z » comme dans « zèbre »" }, j: 0, d: [1, "a"], g: "r", w: { a: "زَهْرَة", t: "zahra", en: "flower", fr: "fleur", e: "🌸" } },
    { c: "س", n: "سِين", nt: "seen", sd: "s", s: { en: "“s” as in “sun”", fr: "« s » comme dans « soleil »" }, j: 1, d: [0], g: "s", w: { a: "سَمَكَة", t: "samaka", en: "fish", fr: "poisson", e: "🐟" } },
    { c: "ش", n: "شِين", nt: "sheen", sd: "sh", s: { en: "“sh” as in “ship”", fr: "« ch » comme dans « chat »" }, j: 1, d: [3, "a"], g: "s", w: { a: "شَمْس", t: "shams", en: "sun", fr: "soleil", e: "☀️" } },
    { c: "ص", n: "صَاد", nt: "saad", sd: "S", s: { en: "a heavy, deep “s” (mouth is full)", fr: "un « s » lourd et profond (bouche pleine)" }, j: 1, d: [0], g: "S", w: { a: "صَقْر", t: "saqr", en: "falcon", fr: "faucon", e: "🦅" } },
    { c: "ض", n: "ضَاد", nt: "daad", sd: "D", s: { en: "a heavy, deep “d”", fr: "un « d » lourd et profond" }, j: 1, d: [1, "a"], g: "S", w: { a: "ضِفْدَع", t: "difda'", en: "frog", fr: "grenouille", e: "🐸" } },
    { c: "ط", n: "طَاء", nt: "Taa", sd: "T", s: { en: "a heavy, deep “t”", fr: "un « t » lourd et profond" }, j: 1, d: [0], g: "T", w: { a: "طَائِرَة", t: "taa'ira", en: "airplane", fr: "avion", e: "✈️" } },
    { c: "ظ", n: "ظَاء", nt: "Zaa", sd: "Z", s: { en: "a heavy “th” as in “this”", fr: "un « th » lourd, comme dans « this »" }, j: 1, d: [1, "a"], g: "T", w: { a: "ظَرْف", t: "zarf", en: "envelope", fr: "enveloppe", e: "✉️" } },
    { c: "ع", n: "عَيْن", nt: "'ayn", sd: "'", s: { en: "a deep sound squeezed from the throat (no English match)", fr: "un son profond serré dans la gorge (sans équivalent en français)" }, j: 1, d: [0], g: "e", w: { a: "عِنَب", t: "'inab", en: "grapes", fr: "raisin", e: "🍇" } },
    { c: "غ", n: "غَيْن", nt: "ghayn", sd: "gh", s: { en: "like a gargled “r” (as French “r”)", fr: "comme le « r » français, grasseyé" }, j: 1, d: [1, "a"], g: "e", w: { a: "غَيْمَة", t: "ghayma", en: "cloud", fr: "nuage", e: "☁️" } },
    { c: "ف", n: "فَاء", nt: "faa", sd: "f", s: { en: "“f” as in “fish”", fr: "« f » comme dans « feu »" }, j: 1, d: [1, "a"], g: "f", w: { a: "فِيل", t: "feel", en: "elephant", fr: "éléphant", e: "🐘" } },
    { c: "ق", n: "قَاف", nt: "qaaf", sd: "q", s: { en: "a “k” made far back in the throat", fr: "un « k » prononcé tout au fond de la gorge" }, j: 1, d: [2, "a"], g: "f", w: { a: "قَمَر", t: "qamar", en: "moon", fr: "lune", e: "🌙" } },
    { c: "ك", n: "كَاف", nt: "kaaf", sd: "k", s: { en: "“k” as in “key”", fr: "« k » comme dans « kilo »" }, j: 1, d: [0], g: "k", w: { a: "كَلْب", t: "kalb", en: "dog", fr: "chien", e: "🐶" } },
    { c: "ل", n: "لَام", nt: "laam", sd: "l", s: { en: "“l” as in “lemon”", fr: "« l » comme dans « lune »" }, j: 1, d: [0], g: "k", w: { a: "لَيْمُون", t: "laymoon", en: "lemon", fr: "citron", e: "🍋" } },
    { c: "م", n: "مِيم", nt: "meem", sd: "m", s: { en: "“m” as in “moon”", fr: "« m » comme dans « mer »" }, j: 1, d: [0], g: "m", w: { a: "مَوْز", t: "mawz", en: "banana", fr: "banane", e: "🍌" } },
    { c: "ن", n: "نُون", nt: "noon", sd: "n", s: { en: "“n” as in “name”", fr: "« n » comme dans « nuit »" }, j: 1, d: [1, "a"], g: "b", w: { a: "نَجْمَة", t: "najma", en: "star", fr: "étoile", e: "⭐" } },
    { c: "ه", n: "هَاء", nt: "haa", sd: "h", s: { en: "“h” as in “hello”", fr: "un « h » aspiré léger" }, j: 1, d: [0], g: "h", w: { a: "هَاتِف", t: "haatif", en: "phone", fr: "téléphone", e: "📱" } },
    { c: "و", n: "وَاو", nt: "waaw", sd: "w", s: { en: "“w” as in “water”", fr: "« ou » comme dans « oiseau »" }, j: 0, d: [0], g: "w", w: { a: "وَرْدَة", t: "warda", en: "rose", fr: "rose", e: "🌹" } },
    { c: "ي", n: "يَاء", nt: "yaa", sd: "y", s: { en: "“y” as in “yes”", fr: "« y » comme dans « yoga »" }, j: 1, d: [2, "b"], g: "b", w: { a: "يَد", t: "yad", en: "hand", fr: "main", e: "✋" } },
  ];
  const ZWJ = "\u0640";   // تطويل: يُظهر الاتصال بوضوح
  L.forEach((x, i) => {
    x.i = i + 1;
    x.f = x.j ? { iso: x.c, ini: x.c + ZWJ, mid: ZWJ + x.c + ZWJ, fin: ZWJ + x.c } : { iso: x.c, ini: x.c, mid: x.c, fin: ZWJ + x.c };
  });
  AR9.letters = L;
  AR9.byChar = Object.fromEntries(L.map((x) => [x.c, x]));
  // الحروف التي لا تتصل بما بعدها
  AR9.nonJoin = L.filter((x) => !x.j).map((x) => x.c);
  // مجموعات الأشكال المتشابهة (الهيكل نفسه، تختلف النقاط)
  AR9.groups = [["ب", "ت", "ث", "ن", "ي"], ["ج", "ح", "خ"], ["د", "ذ"], ["ر", "ز"], ["س", "ش"], ["ص", "ض"], ["ط", "ظ"], ["ع", "غ"], ["ف", "ق"]];
})();
