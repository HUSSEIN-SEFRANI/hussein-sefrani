// اختبار تحديد المستوى: 20 سؤالاً من السهل إلى الصعب (سؤالان إلى ثلاثة لكل مستوى). المستوى المقترح = أول مستوى لم تُجب عنه كاملاً من أول محاولة.
(function () {
  const AR9 = window.AR9, K = window.K, T = (k, v) => K.t(k, v);
  const ml = (o) => (K.lang === "ar" ? o.ar : o[K.lang] || o.en);
  const mq = (lv, id, prompt, right, wrongs, o = {}) => {
    const all = K.shuffle([right, ...wrongs]);
    return AR9.Q("pl:" + id, prompt, all.map((x) => (typeof x === "string" ? x : x.h)), all.indexOf(right), { lv, noReview: true, optsCls: o.cls || "txt", expl: o.expl });
  };
  const big = (c) => `<div class="bigq ar">${c}</div>`, q = (t) => `<div class="q">${t}</div>`;
  const A = (s) => AR9.A(s);
  const nm = (n, t) => ({ h: A(n) + (AR9.S.set.latin ? `<small>${t}</small>` : "") });
  const mean = (ar, en, fr) => ({ ar, en, fr });
  const mo = (o) => ({ h: `<span class="ml2">${ml(o)}</span>`, k: o.en });
  const meanQ = (lv, id, prompt, right, wrongs) => { const r = mo(right); return mq(lv, id, prompt, r, wrongs.map(mo)); };
  const L = (c) => ({ h: A(c) });
  const lat = (t) => ({ h: `<span class="lt big2">${t}</span>` });
  AR9.placement = () => {
    const D = AR9.byChar;
    return [
      // المستوى 1: الحروف
      mq(1, "n-jeem", big("ج") + q(T("ما اسم هذا الحرف؟")), nm("جِيم", "jeem"), [nm("حَاء", "Haa"), nm("خَاء", "khaa"), nm("عَيْن", "'ayn")]),
      mq(1, "start-qamar", `<span class="emo">🌙</span><div class="word">${A("قَمَر")}</div>` + q(T("بأيّ حرف تبدأ هذه الكلمة؟")), L("ق"), [L("ف"), L("ك"), L("غ")], { cls: "" }),
      // المستوى 2: الحركات والنطق
      mq(2, "bi", big("بِ") + q(T("كيف تُقرأ؟")), lat("bi"), [lat("ba"), lat("bu"), lat("b")], { cls: "" }),
      mq(2, "saad", q(T("أيّ حرف هو «السين الثقيلة» (صاد)؟")), L("ص"), [L("س"), L("ث"), L("ش")], { cls: "" }),
      mq(2, "ayn", q(T("أيّ حرف يخرج صوته من عمق الحلق؟")), L("ع"), [L("ك"), L("ب"), L("ف")], { cls: "" }),
      // المستوى 3: القراءة الأولى
      mq(3, "kataba", big("كَتَبَ") + q(T("كيف تُقرأ؟")), lat("kataba"), [lat("kutiba"), lat("katub"), lat("kitab")]),
      meanQ(3, "bab", big("بَابٌ") + q(T("ما معنى هذه الكلمة؟")), mean("الباب", "door", "porte"), [mean("النافذة", "window", "fenêtre"), mean("الطاولة", "table", "table"), mean("الكتاب", "book", "livre")]),
      // المستوى 4: المفردات
      meanQ(4, "ahmar", big("أَحْمَر") + q(T("ما معنى هذه الكلمة؟")), mean("أحمر", "red", "rouge"), [mean("أزرق", "blue", "bleu"), mean("أخضر", "green", "vert"), mean("أصفر", "yellow", "jaune")]),
      meanQ(4, "tuesday", big("الثُّلَاثَاء") + q(T("ما معنى هذه الكلمة؟")), mean("يوم الثلاثاء", "Tuesday", "mardi"), [mean("يوم الاثنين", "Monday", "lundi"), mean("يوم الجمعة", "Friday", "vendredi"), mean("يوم الأحد", "Sunday", "dimanche")]),
      // المستوى 5: الجمل والأساليب
      meanQ(5, "ayna", big("أَيْنَ") + q(T("ما معنى هذه الكلمة؟")), mean("أين", "where", "où"), [mean("من", "who", "qui"), mean("متى", "when", "quand"), mean("لماذا", "why", "pourquoi")]),
      meanQ(5, "taalib", big("أَنَا طَالِبٌ") + q(T("ما معنى هذه الجملة؟")), mean("أنا طالب", "I am a student", "je suis étudiant"), [mean("أنا معلم", "I am a teacher", "je suis professeur"), mean("هو طالب", "He is a student", "il est étudiant"), mean("أنت طالب", "You are a student", "tu es étudiant")]),
      meanQ(5, "kayfa", big("كَيْفَ حَالُكَ؟") + q(T("ما معنى هذه الجملة؟")), mean("كيف حالك؟", "How are you?", "Comment vas-tu ?"), [mean("ما اسمك؟", "What is your name?", "Comment t'appelles-tu ?"), mean("أين أنت؟", "Where are you?", "Où es-tu ?"), mean("بكم هذا؟", "How much is this?", "Combien ça coûte ?")]),
      // المستوى 6: القواعد
      mq(6, "verb", q(T("أيّ كلمة من هذه فعل؟")), L("كَتَبَ"), [L("كِتَابٌ"), L("مَدْرَسَةٌ"), L("فِي")], { cls: "" }),
      mq(6, "plural", big("مُعَلِّم") + q(T("ما جمع المذكر السالم؟")), L("مُعَلِّمُونَ"), [L("مُعَلِّمَاتٌ"), L("مَعَالِمُ"), L("مُعَلِّمَانِ")], { cls: "" }),
      // المستوى 7: الإعراب
      mq(7, "faail", `<div class="word">${A("ذَهَبَ الوَلَدُ")}</div>` + q(T("ما إعراب كلمة «الوَلَدُ» في الجملة؟")), { h: A("فَاعِل") + `<small>${T("الذي قام بالفعل")}</small>` }, [{ h: A("مَفْعُولٌ بِهِ") + `<small>${T("الذي وقع عليه الفعل")}</small>` }, { h: A("مُبْتَدَأ") + `<small>${T("أول الجملة الاسمية")}</small>` }, { h: A("نَعْت") + `<small>${T("صفة")}</small>` }]),
      mq(7, "raf", q(T("ما علامة الرفع في جمع المذكر السالم؟")), L("الوَاو"), [L("اليَاء"), L("الأَلِف"), L("الضَّمَّة")], { cls: "" }),
      // المستوى 8: الأدب
      mq(8, "imru", `<div class="word">${A("امْرُؤُ القَيْسِ")}</div>` + q(T("من أيّ عصر هذا الشاعر؟")), { h: A("الجَاهِلِيّ") + `<small>${T("قبل الإسلام")}</small>` }, [{ h: A("العَبَّاسِيّ") }, { h: A("الأَنْدَلُسِيّ") }, { h: A("الحَدِيث") }]),
      mq(8, "mutanabbi", `<div class="word">${A("المُتَنَبِّي")}</div>` + q(T("من أيّ عصر هذا الشاعر؟")), { h: A("العَبَّاسِيّ") }, [{ h: A("الجَاهِلِيّ") + `<small>${T("قبل الإسلام")}</small>` }, { h: A("الأَنْدَلُسِيّ") }, { h: A("الحَدِيث") }]),
      // المستوى 9: اللهجات
      meanQ(9, "shu", big("شُو") + q(T("في اللهجة الشامية، ما معنى هذه الكلمة؟")), mean("ماذا", "what", "quoi"), [mean("أين", "where", "où"), mean("من", "who", "qui"), mean("متى", "when", "quand")]),
      meanQ(9, "izzay", big("إِزَّاي") + q(T("في اللهجة المصرية، ما معنى هذه الكلمة؟")), mean("كيف", "how", "comment"), [mean("لماذا", "why", "pourquoi"), mean("أين", "where", "où"), mean("متى", "when", "quand")]),
    ];
  };
})();
