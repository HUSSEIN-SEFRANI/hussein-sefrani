// المستوى 4: المفردات والجمل البسيطة (الصفان 3–4): ألوان، أرقام، أيام، أشهر ميلادية (بالاسمين) وهجرية، فصول ووقت، عائلة وجسم، طعام، أماكن واتجاهات.
(function () {
  const AR9 = window.AR9, K = window.K;
  const V = AR9.vocab;
  const I = (a, t, en, fr, x = {}) => Object.assign({ a, t, en, fr }, x);
  const colors = V([I("أَحْمَر", "ahmar", "red", "rouge", { c: "#dc2626" }), I("أَزْرَق", "azraq", "blue", "bleu", { c: "#2563eb" }), I("أَخْضَر", "akhdar", "green", "vert", { c: "#16a34a" }), I("أَصْفَر", "asfar", "yellow", "jaune", { c: "#eab308" }),
    I("أَبْيَض", "abyad", "white", "blanc", { c: "#ffffff" }), I("أَسْوَد", "aswad", "black", "noir", { c: "#111827" }), I("بُرْتُقَالِيّ", "burtuqaaliyy", "orange", "orange", { c: "#f97316" }), I("بَنَفْسَجِيّ", "banafsajiyy", "purple", "violet", { c: "#7c3aed" }),
    I("وَرْدِيّ", "wardiyy", "pink", "rose", { c: "#ec4899" }), I("بُنِّيّ", "bunniyy", "brown", "marron", { c: "#92400e" }), I("رَمَادِيّ", "ramaadiyy", "gray", "gris", { c: "#6b7280" })]);
  const N = [[1, "وَاحِد", "waahid", "one", "un"], [2, "اثْنَان", "ithnaan", "two", "deux"], [3, "ثَلَاثَة", "thalaatha", "three", "trois"], [4, "أَرْبَعَة", "arba'a", "four", "quatre"], [5, "خَمْسَة", "khamsa", "five", "cinq"],
    [6, "سِتَّة", "sitta", "six", "six"], [7, "سَبْعَة", "sab'a", "seven", "sept"], [8, "ثَمَانِيَة", "thamaaniya", "eight", "huit"], [9, "تِسْعَة", "tis'a", "nine", "neuf"], [10, "عَشَرَة", "'ashara", "ten", "dix"],
    [20, "عِشْرُون", "'ishruun", "twenty", "vingt"], [30, "ثَلَاثُون", "thalaathuun", "thirty", "trente"], [50, "خَمْسُون", "khamsuun", "fifty", "cinquante"], [100, "مِئَة", "mi'a", "one hundred", "cent"], [1000, "أَلْف", "alf", "one thousand", "mille"]];
  const numbers = V(N.map((x) => I(x[1], x[2], x[3], x[4], { n: x[0] })));
  const days = V([I("الأَحَد", "al-ahad", "Sunday", "dimanche"), I("الاثْنَيْن", "al-ithnayn", "Monday", "lundi"), I("الثُّلَاثَاء", "ath-thulaathaa'", "Tuesday", "mardi"), I("الأَرْبِعَاء", "al-arbi'aa'", "Wednesday", "mercredi"),
    I("الخَمِيس", "al-khamees", "Thursday", "jeudi"), I("الجُمُعَة", "al-jumu'a", "Friday", "vendredi"), I("السَّبْت", "as-sabt", "Saturday", "samedi")], { order: true });
  const MS = [["يَنَايِر", "yanaayir", "كَانُون الثَّانِي", "kaanuun ath-thaani", "January", "janvier"], ["فِبْرَايِر", "fibraayir", "شُبَاط", "shubaat", "February", "février"], ["مَارِس", "maaris", "آذَار", "aathaar", "March", "mars"],
    ["أَبْرِيل", "abriil", "نِيسَان", "niisaan", "April", "avril"], ["مَايُو", "maayuu", "أَيَّار", "ayyaar", "May", "mai"], ["يُونْيُو", "yuunyuu", "حَزِيرَان", "hazeeraan", "June", "juin"],
    ["يُولْيُو", "yuulyuu", "تَمُّوز", "tammuuz", "July", "juillet"], ["أَغُسْطُس", "aghustus", "آب", "aab", "August", "août"], ["سِبْتَمْبَر", "sibtambar", "أَيْلُول", "aylool", "September", "septembre"],
    ["أُكْتُوبَر", "uktuubar", "تِشْرِين الأَوَّل", "tishreen al-awwal", "October", "octobre"], ["نُوفَمْبَر", "nufambar", "تِشْرِين الثَّانِي", "tishreen ath-thaani", "November", "novembre"], ["دِيسَمْبَر", "disambar", "كَانُون الأَوَّل", "kaanuun al-awwal", "December", "décembre"]];
  // سؤال إضافي: الاسم الشامي ↔ الاسم الآخر
  const levantQ = (items, four) => { const it = items[(Math.random() * items.length) | 0], p = four(it);
    return AR9.Q("lv:" + it.t, `<div class="word">${AR9.A(it.alt)}</div><div class="tl">${AR9.LT(it.altt)}</div><div class="q">${K.t("أيّ شهر هو هذا؟ (في الشام والعراق)")}</div>`, p.all.map((x) => AR9.A(x.a)), p.ans, { optsCls: "txt" }); };
  const months = V(MS.map((x, i) => I(x[0], x[1], x[4], x[5], { n: i + 1, alt: x[2], altt: x[3], altk: "في الشام والعراق" })), { order: true, extra: [levantQ] });
  const HJ = [["مُحَرَّم", "muharram", "Muharram", "Mouharram"], ["صَفَر", "safar", "Safar", "Safar"], ["رَبِيع الأَوَّل", "rabee' al-awwal", "Rabi' al-awwal", "Rabi' al-awwal"], ["رَبِيع الآخِر", "rabee' al-aakhir", "Rabi' al-thani", "Rabi' ath-thani"],
    ["جُمَادَى الأُولَى", "jumaada al-oola", "Jumada al-ula", "Joumada al-oula"], ["جُمَادَى الآخِرَة", "jumaada al-aakhira", "Jumada al-thaniya", "Joumada ath-thania"], ["رَجَب", "rajab", "Rajab", "Rajab"], ["شَعْبَان", "sha'baan", "Sha'ban", "Chaabane"],
    ["رَمَضَان", "ramadaan", "Ramadan", "Ramadan"], ["شَوَّال", "shawwaal", "Shawwal", "Chawwal"], ["ذُو القَعْدَة", "dhu al-qa'da", "Dhu al-Qa'da", "Dhou al-qida"], ["ذُو الحِجَّة", "dhu al-hijja", "Dhu al-Hijja", "Dhou al-hidja"]];
  const hijri = V(HJ.map((x, i) => I(x[0], x[1], x[2], x[3], { n: i + 1 })), { order: true });
  const seasons = V([I("الرَّبِيع", "ar-rabee'", "spring", "printemps", { e: "🌸" }), I("الصَّيْف", "as-sayf", "summer", "été", { e: "☀️" }), I("الخَرِيف", "al-khareef", "autumn", "automne", { e: "🍂" }), I("الشِّتَاء", "ash-shitaa'", "winter", "hiver", { e: "❄️" }),
    I("صَبَاح", "sabaah", "morning", "matin", { e: "🌅" }), I("مَسَاء", "masaa'", "evening", "soir", { e: "🌆" }), I("لَيْل", "layl", "night", "nuit", { e: "🌃" }), I("اليَوْم", "al-yawm", "today", "aujourd'hui", { e: "📍" })]);
  const family = V([I("أَب", "ab", "father", "père"), I("أُمّ", "umm", "mother", "mère"), I("أَخ", "akh", "brother", "frère"), I("أُخْت", "ukht", "sister", "sœur"), I("جَدّ", "jadd", "grandfather", "grand-père"), I("جَدَّة", "jadda", "grandmother", "grand-mère"),
    I("ابْن", "ibn", "son", "fils"), I("بِنْت", "bint", "daughter", "fille"), I("عَيْن", "'ayn", "eye", "œil", { e: "👁️" }), I("أُذُن", "udhun", "ear", "oreille", { e: "👂" }), I("أَنْف", "anf", "nose", "nez", { e: "👃" }), I("فَم", "fam", "mouth", "bouche", { e: "👄" }),
    I("يَد", "yad", "hand", "main", { e: "✋" }), I("رِجْل", "rijl", "leg", "jambe", { e: "🦵" }), I("قَلْب", "qalb", "heart", "cœur", { e: "❤️" })], { noPic: true });
  const food = V([I("خُبْز", "khubz", "bread", "pain", { e: "🍞" }), I("حَلِيب", "haleeb", "milk", "lait", { e: "🥛" }), I("مَاء", "maa'", "water", "eau", { e: "💧" }), I("قَهْوَة", "qahwa", "coffee", "café", { e: "☕" }), I("شَاي", "shaay", "tea", "thé", { e: "🍵" }),
    I("لَحْم", "lahm", "meat", "viande", { e: "🥩" }), I("أَرُزّ", "aruzz", "rice", "riz", { e: "🍚" }), I("بَيْضَة", "bayda", "egg", "œuf", { e: "🥚" }), I("جُبْن", "jubn", "cheese", "fromage", { e: "🧀" }), I("سَمَك", "samak", "fish", "poisson", { e: "🐟" })]);
  const places = V([I("بَاب", "baab", "door", "porte", { e: "🚪" }), I("نَافِذَة", "naafidha", "window", "fenêtre", { e: "🪟" }), I("سَرِير", "sareer", "bed", "lit", { e: "🛏️" }), I("مِصْبَاح", "misbaah", "lamp", "lampe", { e: "💡" }),
    I("مَدْرَسَة", "madrasa", "school", "école", { e: "🏫" }), I("مُسْتَشْفَى", "mustashfa", "hospital", "hôpital", { e: "🏥" }), I("سُوق", "suuq", "market", "marché", { e: "🛒" }), I("مَطَار", "mataar", "airport", "aéroport", { e: "🛫" }), I("مَحَطَّة", "mahatta", "station", "gare", { e: "🚉" }),
    I("يَمِين", "yameen", "right", "droite", { e: "➡️" }), I("يَسَار", "yasaar", "left", "gauche", { e: "⬅️" }), I("فَوْق", "fawq", "above", "au-dessus", { e: "⬆️" }), I("تَحْت", "taht", "below", "au-dessous", { e: "⬇️" })]);
  const S = (id, ic, ti, v, x = {}) => Object.assign({ id, ic, ti, learn: v.learn, quiz: v.quiz }, x);
  AR9.sec[4] = [
    S("colors", "🎨", "الألوان", colors), S("numbers", "🔢", "الأرقام والأعداد", numbers), S("days", "📅", "أيام الأسبوع", days), S("months", "🗓️", "الأشهر الميلادية", months),
    S("hijri", "🌙", "الأشهر الهجرية", hijri, { islamic: true }), S("seasons", "🍂", "الفصول والوقت", seasons), S("family", "👪", "العائلة والجسم", family), S("food", "🍽️", "الطعام والشراب", food), S("places", "📍", "الأماكن والاتجاهات", places),
    { id: "test", ic: "🏁", ti: "اختبار المستوى 4", test: () => AR9.mix([...colors.makers, ...numbers.makers, ...days.makers, ...months.makers, ...seasons.makers, ...family.makers, ...food.makers, ...places.makers].map((f) => () => f()), 10) },
  ];
})();
