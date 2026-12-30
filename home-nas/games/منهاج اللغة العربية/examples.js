// ثلاثة أمثلة لكل حرف: في أول الكلمة ووسطها وآخرها، بصورة. كل مثال: [الكلمة، النطق، English، Français، رمز]
// يُلوَّن الحرف المقصود داخل الكلمة (AR9.mark). الفرنسية تحتاج مراجعة ناطق.
(function () {
  const X = {
    "ا": [["أَرْنَب", "arnab", "rabbit", "lapin", "🐰"], ["قَارِب", "qaarib", "boat", "bateau", "⛵"], ["بِيتْزَا", "biitzaa", "pizza", "pizza", "🍕"]],
    "ب": [["بَاب", "baab", "door", "porte", "🚪"], ["سِبَاحَة", "sibaaha", "swimming", "natation", "🏊"], ["كَلْب", "kalb", "dog", "chien", "🐶"]],
    "ت": [["تُفَّاحَة", "tuffaaha", "apple", "pomme", "🍎"], ["كِتَاب", "kitaab", "book", "livre", "📖"], ["بَيْت", "bayt", "house", "maison", "🏠"]],
    "ث": [["ثَعْلَب", "tha'lab", "fox", "renard", "🦊"], ["أَثَاث", "athaath", "furniture", "meubles", "🛋️"], ["غَيْث", "ghayth", "rain", "pluie", "🌧️"]],
    "ج": [["جَمَل", "jamal", "camel", "chameau", "🐪"], ["دَجَاجَة", "dajaaja", "chicken", "poule", "🐔"], ["ثَلْج", "thalj", "snow", "neige", "❄️"]],
    "ح": [["حِصَان", "hisaan", "horse", "cheval", "🐴"], ["سَحَابَة", "sahaaba", "cloud", "nuage", "☁️"], ["مِفْتَاح", "miftaah", "key", "clé", "🔑"]],
    "خ": [["خُبْز", "khubz", "bread", "pain", "🍞"], ["نَخْلَة", "nakhla", "palm tree", "palmier", "🌴"], ["مَطْبَخ", "matbakh", "kitchen", "cuisine", "🍳"]],
    "د": [["دُبّ", "dubb", "bear", "ours", "🐻"], ["وَرْدَة", "warda", "rose", "rose", "🌹"], ["أَسَد", "asad", "lion", "lion", "🦁"]],
    "ذ": [["ذُرَة", "dhura", "corn", "maïs", "🌽"], ["أُذُن", "udhun", "ear", "oreille", "👂"], ["لَذِيذ", "ladheedh", "delicious", "délicieux", "😋"]],
    "ر": [["رَجُل", "rajul", "man", "homme", "👨"], ["شَجَرَة", "shajara", "tree", "arbre", "🌳"], ["قَمَر", "qamar", "moon", "lune", "🌙"]],
    "ز": [["زَهْرَة", "zahra", "flower", "fleur", "🌸"], ["جَزَر", "jazar", "carrots", "carottes", "🥕"], ["مَوْز", "mawz", "banana", "banane", "🍌"]],
    "س": [["سَمَكَة", "samaka", "fish", "poisson", "🐟"], ["مَدْرَسَة", "madrasa", "school", "école", "🏫"], ["جَرَس", "jaras", "bell", "cloche", "🔔"]],
    "ش": [["شَمْس", "shams", "sun", "soleil", "☀️"], ["فَرَاشَة", "faraasha", "butterfly", "papillon", "🦋"], ["قِرْش", "qirsh", "shark", "requin", "🦈"]],
    "ص": [["صَقْر", "saqr", "falcon", "faucon", "🦅"], ["مِصْبَاح", "misbaah", "lamp", "lampe", "💡"], ["قَمِيص", "qameeS", "shirt", "chemise", "👕"]],
    "ض": [["ضِفْدَع", "difda'", "frog", "grenouille", "🐸"], ["بَيْضَة", "bayda", "egg", "œuf", "🥚"], ["أَبْيَض", "abyad", "white", "blanc", "⚪"]],
    "ط": [["طَائِرَة", "taa'ira", "airplane", "avion", "✈️"], ["بَطَّة", "batta", "duck", "canard", "🦆"], ["قِطّ", "qitt", "cat", "chat", "🐱"]],
    "ظ": [["ظَرْف", "zarf", "envelope", "enveloppe", "✉️"], ["نَظَّارَة", "nazzaara", "glasses", "lunettes", "👓"], ["حَظّ", "hazz", "luck", "chance", "🍀"]],
    "ع": [["عِنَب", "'inab", "grapes", "raisin", "🍇"], ["شَمْعَة", "sham'a", "candle", "bougie", "🕯️"], ["إِصْبَع", "isba'", "finger", "doigt", "👆"]],
    "غ": [["غَزَال", "ghazaal", "gazelle", "gazelle", "🦌"], ["بَبْغَاء", "babghaa'", "parrot", "perroquet", "🦜"], ["دِمَاغ", "dimaagh", "brain", "cerveau", "🧠"]],
    "ف": [["فِيل", "feel", "elephant", "éléphant", "🐘"], ["قُفَّاز", "quffaaz", "glove", "gant", "🧤"], ["خَرُوف", "kharoof", "sheep", "mouton", "🐑"]],
    "ق": [["قِرْد", "qird", "monkey", "singe", "🐒"], ["بَقَرَة", "baqara", "cow", "vache", "🐄"], ["بَرْق", "barq", "lightning", "éclair", "⚡"]],
    "ك": [["كُرَة", "kura", "ball", "ballon", "⚽"], ["سُكَّر", "sukkar", "sugar", "sucre", "🍬"], ["سَمَك", "samak", "fish", "poisson", "🐟"]],
    "ل": [["لَيْمُون", "laymoon", "lemon", "citron", "🍋"], ["بُلْبُل", "bulbul", "nightingale", "rossignol", "🐦"], ["جَمَل", "jamal", "camel", "chameau", "🐪"]],
    "م": [["مَدْرَسَة", "madrasa", "school", "école", "🏫"], ["نَمْلَة", "namla", "ant", "fourmi", "🐜"], ["قَلَم", "qalam", "pen", "stylo", "✏️"]],
    "ن": [["نَجْمَة", "najma", "star", "étoile", "⭐"], ["مَنْزِل", "manzil", "home", "maison", "🏡"], ["لَبَن", "laban", "milk", "lait", "🥛"]],
    "ه": [["هَاتِف", "haatif", "phone", "téléphone", "📱"], ["زَهْرَة", "zahra", "flower", "fleur", "🌸"], ["وَجْه", "wajh", "face", "visage", "🙂"]],
    "و": [["وَرْدَة", "warda", "rose", "rose", "🌹"], ["مَوْز", "mawz", "banana", "banane", "🍌"], ["دَلْو", "dalw", "bucket", "seau", "🪣"]],
    "ي": [["يَد", "yad", "hand", "main", "✋"], ["فِيل", "feel", "elephant", "éléphant", "🐘"], ["كُرْسِيّ", "kursiyy", "chair", "chaise", "🪑"]],
  };
  const EQ = { "ا": "اأإآ", "ي": "يى" };
  const TASH = /[\u064B-\u065F\u0670]/;
  AR9.positions = ["start", "mid", "end"];
  // يقسم الكلمة إلى مقاطع (حرف + حركاته)
  const clusters = (w) => { const out = []; for (const ch of w) { if (TASH.test(ch) && out.length) out[out.length - 1] += ch; else out.push(ch); } return out; };
  // يرجع فهرس المقطع المقصود: 0 أول، الأخير آخر، وإلا أول ظهور للحرف في الوسط؛ -1 إن لم يوجد
  AR9.markIndex = (w, c, pos) => {
    const cl = clusters(w), has = (k) => (EQ[c] || c).includes(cl[k][0]);
    if (pos === "start") return has(0) ? 0 : -1;
    if (pos === "end") return has(cl.length - 1) ? cl.length - 1 : -1;
    for (let k = 1; k < cl.length - 1; k++) if (has(k)) return k;
    return -1;
  };
  // الكلمة بالحرف الملوَّن (يحترم إخفاء التشكيل)
  AR9.mark = (w, c, pos) => {
    const k = AR9.markIndex(w, c, pos);
    return `<span class="ar">${clusters(w).map((x, i) => `<span class="${i === k ? "hl" : ""}">${AR9.V(x)}</span>`).join("")}</span>`;
  };
  AR9.letters.forEach((x) => {
    x.ex = (X[x.c] || []).map((e, i) => ({ a: e[0], t: e[1], en: e[2], fr: e[3], e: e[4], pos: AR9.positions[i] }));
    x.ex.forEach((e) => AR9.words.push({ a: e.a, t: e.t, en: e.en, fr: e.fr, e: e.e, lv: 1 }));
  });
})();
