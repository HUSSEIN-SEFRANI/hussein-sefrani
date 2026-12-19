// الكسور — 9 أقسام متدرجة من «ما هو الكسر؟» حتى المسائل الكلامية. لكل قسم: تعلّم، وثلاثة تمارين (سهل ← صعب)، واختبار القسم.
// النجمة: واحدة لكل قسم بمفتاح ثابت (sec.key)، تُعطى عند اجتياز اختبار القسم فقط (5 من 8 من أول محاولة)، وإعادته لا تعطي ثانية.
// الأسئلة من fractions-gen.js (أعداد صحيحة فقط). التلوين: نقر أو سحب (لمس/فأرة) أو الأسهم وزر الموافقة.
(() => {
  "use strict";
  const G = window.FractionsGen;
  const save = K.store("fractions", { passed: {}, best: {} });
  G.lang = K.lang;   // البند 136: نصوص الأسئلة والتلميحات المولَّدة بلغة الشخص
  // البند 129: واجهة التطبيق (القوائم والأزرار والرسائل) بلغة الشخص. نصوص الدروس والأسئلة المولَّدة تبقى بالعربية حالياً.
  K.strings({
    en: {
      "لم تُنجَز بعد": "Not done yet", "الكسور": "Fractions", "✅ أُنجز": "✅ Done", "⭐ نجمة للاختبار": "⭐ Star for the test",
      "🌱 سهل": "🌱 Easy", "🌿 متوسط": "🌿 Medium", "🌳 صعب": "🌳 Hard", "تعلّم": "Learn", "تمرين {n}": "Exercise {n}",
      "اختبار القسم": "Section test", "انجح بـ {n} من 8 لتأخذ ⭐": "Get {n} of 8 right to earn ⭐",
      "التالي ←": "Next →", "جرّب تمريناً ←": "Try an exercise →", "القسم": "Section", "📝 اختبار": "📝 Test",
      "لوّنت <b>0</b> من {d}": "Coloured <b>0</b> of {d}", "تم ✔": "Done ✔", "مسح": "Clear",
      "تحتاج {n} من {total} لتأخذ النجمة. راجع «تعلّم» وحاول مرة أخرى 💪": "You need {n} of {total} to earn the star. Review «Learn» and try again 💪",
      "هذا تمرين للتدرّب. النجمة في «اختبار القسم».": "This is practice. The star is in the «Section test».",
      "التمرين التالي": "Next exercise", "القسم التالي": "Next section",
    },
    fr: {
      "لم تُنجَز بعد": "Pas encore fait", "الكسور": "Les fractions", "✅ أُنجز": "✅ Terminé", "⭐ نجمة للاختبار": "⭐ Une étoile au test",
      "🌱 سهل": "🌱 Facile", "🌿 متوسط": "🌿 Moyen", "🌳 صعب": "🌳 Difficile", "تعلّم": "Apprendre", "تمرين {n}": "Exercice {n}",
      "اختبار القسم": "Test de la section", "انجح بـ {n} من 8 لتأخذ ⭐": "Réussis {n} sur 8 pour gagner ⭐",
      "التالي ←": "Suivant →", "جرّب تمريناً ←": "Essaie un exercice →", "القسم": "Section", "📝 اختبار": "📝 Test",
      "لوّنت <b>0</b> من {d}": "Colorié <b>0</b> sur {d}", "تم ✔": "Terminé ✔", "مسح": "Effacer",
      "تحتاج {n} من {total} لتأخذ النجمة. راجع «تعلّم» وحاول مرة أخرى 💪": "Il faut {n} sur {total} pour gagner l'étoile. Revois « Apprendre » et réessaie 💪",
      "هذا تمرين للتدرّب. النجمة في «اختبار القسم».": "C'est un entraînement. L'étoile est dans le « Test de la section ».",
      "التمرين التالي": "Exercice suivant", "القسم التالي": "Section suivante",
    },
  });
  // البند 136: صفحات «تعلّم» (المفتاح هو نص الصفحة العربي كما في LEARN)
  K.strings({
    en: {
      "الكسر يعني **جزءاً من كل**: نقسم الشكل إلى أجزاء متساوية ونأخذ بعضها. هنا قُسمت البيتزا إلى 4 أجزاء وأخذنا جزءاً واحداً: ⟦1/4⟧ (ربع).": "A fraction means **a part of a whole**: we split the shape into equal parts and take some of them. Here the pizza is split into 4 parts and we took one part: ⟦1/4⟧ (one quarter).",
      "**المقام** (تحت الخط) = عدد الأجزاء كلها. **البسط** (فوق الخط) = عدد الأجزاء التي أخذناها. هنا ⟦3/5⟧: أخذنا 3 من 5.": "The **denominator** (below the line) = the number of all the parts. The **numerator** (above the line) = the number of parts we took. Here ⟦3/5⟧: we took 3 out of 5.",
      "نقرأ الكسر بالكلمات: ⟦1/2⟧ نصف · ⟦1/3⟧ ثلث · ⟦1/4⟧ ربع · ⟦1/5⟧ خمس · ⟦1/6⟧ سدس.": "We read fractions in words: ⟦1/2⟧ one half · ⟦1/3⟧ one third · ⟦1/4⟧ one quarter · ⟦1/5⟧ one fifth · ⟦1/6⟧ one sixth.",
      "إذا زاد البسط نقول: ⟦2/3⟧ ثلثان · ⟦3/4⟧ ثلاثة أرباع · ⟦5/8⟧ خمسة أثمان.": "When the numerator grows we say: ⟦2/3⟧ two thirds · ⟦3/4⟧ three quarters · ⟦5/8⟧ five eighths.",
      "**المقام نفسه**: الكسر الأكبر هو الذي بسطه أكبر. ⟦5/8⟧ أكبر من ⟦3/8⟧.": "**Same denominator**: the bigger fraction is the one with the bigger numerator. ⟦5/8⟧ is bigger than ⟦3/8⟧.",
      "**البسط نفسه**: كلما كبر المقام صارت القطع أصغر. ⟦1/2⟧ أكبر من ⟦1/4⟧.": "**Same numerator**: the bigger the denominator, the smaller the pieces. ⟦1/2⟧ is bigger than ⟦1/4⟧.",
      "نضرب البسط والمقام في العدد نفسه فيبقى الكسر بالقيمة نفسها: ⟦1/2⟧ = ⟦2/4⟧ (× 2).": "We multiply the numerator and denominator by the same number and the fraction keeps the same value: ⟦1/2⟧ = ⟦2/4⟧ (× 2).",
      "وللاختصار نقسم البسط والمقام على العدد نفسه: ⟦4/8⟧ = ⟦1/2⟧ (÷ 4).": "To simplify, we divide the numerator and denominator by the same number: ⟦4/8⟧ = ⟦1/2⟧ (÷ 4).",
      "**المقام نفسه**: نجمع البسطين ونترك المقام كما هو. ⟦1/5⟧ + ⟦2/5⟧ = ⟦3/5⟧.": "**Same denominator**: we add the numerators and keep the denominator as it is. ⟦1/5⟧ + ⟦2/5⟧ = ⟦3/5⟧.",
      "والطرح مثله: ⟦4/5⟧ − ⟦1/5⟧ = ⟦3/5⟧. وإن صار البسط أكبر من المقام فالجواب أكبر من واحد صحيح.": "Subtraction works the same way: ⟦4/5⟧ − ⟦1/5⟧ = ⟦3/5⟧. And if the numerator becomes bigger than the denominator, the answer is more than one whole.",
      "المقامان مختلفان؟ نوحّد المقام أولاً بالضرب: ⟦1/2⟧ = ⟦2/4⟧.": "Different denominators? First we make them the same by multiplying: ⟦1/2⟧ = ⟦2/4⟧.",
      "الآن المقام واحد: ⟦1/2⟧ + ⟦1/4⟧ = ⟦2/4⟧ + ⟦1/4⟧ = ⟦3/4⟧. ثم نختصر إن أمكن.": "Now the denominator is the same: ⟦1/2⟧ + ⟦1/4⟧ = ⟦2/4⟧ + ⟦1/4⟧ = ⟦3/4⟧. Then we simplify if we can.",
      "لإيجاد ⟦1/4⟧ من 12 نقسم 12 على 4 فيصير 3.": "To find ⟦1/4⟧ of 12 we divide 12 by 4 and get 3.",
      "ولإيجاد ⟦3/4⟧ من 12 نأخذ ⟦1/4⟧ = 3 ثم نضربها في 3 فتصير 9.": "To find ⟦3/4⟧ of 12 we take ⟦1/4⟧ = 3 and multiply it by 3 to get 9.",
      "⟦1/2⟧ = 0.5 = 50%  ·  ⟦1/4⟧ = 0.25 = 25%  ·  ⟦3/4⟧ = 0.75 = 75%.": "⟦1/2⟧ = 0.5 = 50%  ·  ⟦1/4⟧ = 0.25 = 25%  ·  ⟦3/4⟧ = 0.75 = 75%.",
      "النسبة المئوية هي الكسر من 100: ⟦1/10⟧ = 0.1 = 10%، و ⟦1/5⟧ = 0.2 = 20%.": "A percentage is the fraction out of 100: ⟦1/10⟧ = 0.1 = 10%, and ⟦1/5⟧ = 0.2 = 20%.",
      "في المسألة الكلامية: حدّد **الكل** و**الكسر**. كسر من عدد = نقسم على المقام ثم نضرب في البسط.": "In a word problem: find the **whole** and the **fraction**. A fraction of a number = divide by the denominator, then multiply by the numerator.",
      "الباقي = الكل − ما أُخذ. وللمقارنة نوحّد المقام أو ننظر إلى الأشرطة.": "What is left = the whole − what was taken. To compare, we make the denominators the same or look at the bars.",
    },
    fr: {
      "الكسر يعني **جزءاً من كل**: نقسم الشكل إلى أجزاء متساوية ونأخذ بعضها. هنا قُسمت البيتزا إلى 4 أجزاء وأخذنا جزءاً واحداً: ⟦1/4⟧ (ربع).": "Une fraction, c'est **une partie d'un tout** : on partage la forme en parts égales et on en prend quelques-unes. Ici, la pizza est partagée en 4 parts et on en a pris une : ⟦1/4⟧ (un quart).",
      "**المقام** (تحت الخط) = عدد الأجزاء كلها. **البسط** (فوق الخط) = عدد الأجزاء التي أخذناها. هنا ⟦3/5⟧: أخذنا 3 من 5.": "Le **dénominateur** (sous la barre) = le nombre de toutes les parts. Le **numérateur** (au-dessus de la barre) = le nombre de parts prises. Ici ⟦3/5⟧ : on en a pris 3 sur 5.",
      "نقرأ الكسر بالكلمات: ⟦1/2⟧ نصف · ⟦1/3⟧ ثلث · ⟦1/4⟧ ربع · ⟦1/5⟧ خمس · ⟦1/6⟧ سدس.": "On lit les fractions avec des mots : ⟦1/2⟧ un demi · ⟦1/3⟧ un tiers · ⟦1/4⟧ un quart · ⟦1/5⟧ un cinquième · ⟦1/6⟧ un sixième.",
      "إذا زاد البسط نقول: ⟦2/3⟧ ثلثان · ⟦3/4⟧ ثلاثة أرباع · ⟦5/8⟧ خمسة أثمان.": "Quand le numérateur augmente, on dit : ⟦2/3⟧ deux tiers · ⟦3/4⟧ trois quarts · ⟦5/8⟧ cinq huitièmes.",
      "**المقام نفسه**: الكسر الأكبر هو الذي بسطه أكبر. ⟦5/8⟧ أكبر من ⟦3/8⟧.": "**Même dénominateur** : la plus grande fraction est celle qui a le plus grand numérateur. ⟦5/8⟧ est plus grand que ⟦3/8⟧.",
      "**البسط نفسه**: كلما كبر المقام صارت القطع أصغر. ⟦1/2⟧ أكبر من ⟦1/4⟧.": "**Même numérateur** : plus le dénominateur est grand, plus les parts sont petites. ⟦1/2⟧ est plus grand que ⟦1/4⟧.",
      "نضرب البسط والمقام في العدد نفسه فيبقى الكسر بالقيمة نفسها: ⟦1/2⟧ = ⟦2/4⟧ (× 2).": "On multiplie le numérateur et le dénominateur par le même nombre et la fraction garde la même valeur : ⟦1/2⟧ = ⟦2/4⟧ (× 2).",
      "وللاختصار نقسم البسط والمقام على العدد نفسه: ⟦4/8⟧ = ⟦1/2⟧ (÷ 4).": "Pour simplifier, on divise le numérateur et le dénominateur par le même nombre : ⟦4/8⟧ = ⟦1/2⟧ (÷ 4).",
      "**المقام نفسه**: نجمع البسطين ونترك المقام كما هو. ⟦1/5⟧ + ⟦2/5⟧ = ⟦3/5⟧.": "**Même dénominateur** : on additionne les numérateurs et on garde le dénominateur. ⟦1/5⟧ + ⟦2/5⟧ = ⟦3/5⟧.",
      "والطرح مثله: ⟦4/5⟧ − ⟦1/5⟧ = ⟦3/5⟧. وإن صار البسط أكبر من المقام فالجواب أكبر من واحد صحيح.": "La soustraction fonctionne pareil : ⟦4/5⟧ − ⟦1/5⟧ = ⟦3/5⟧. Et si le numérateur devient plus grand que le dénominateur, la réponse est supérieure à un entier.",
      "المقامان مختلفان؟ نوحّد المقام أولاً بالضرب: ⟦1/2⟧ = ⟦2/4⟧.": "Dénominateurs différents ? On les met d'abord en commun en multipliant : ⟦1/2⟧ = ⟦2/4⟧.",
      "الآن المقام واحد: ⟦1/2⟧ + ⟦1/4⟧ = ⟦2/4⟧ + ⟦1/4⟧ = ⟦3/4⟧. ثم نختصر إن أمكن.": "Maintenant le dénominateur est le même : ⟦1/2⟧ + ⟦1/4⟧ = ⟦2/4⟧ + ⟦1/4⟧ = ⟦3/4⟧. Puis on simplifie si possible.",
      "لإيجاد ⟦1/4⟧ من 12 نقسم 12 على 4 فيصير 3.": "Pour trouver ⟦1/4⟧ de 12, on divise 12 par 4 et on obtient 3.",
      "ولإيجاد ⟦3/4⟧ من 12 نأخذ ⟦1/4⟧ = 3 ثم نضربها في 3 فتصير 9.": "Pour trouver ⟦3/4⟧ de 12, on prend ⟦1/4⟧ = 3 puis on le multiplie par 3 pour obtenir 9.",
      "⟦1/2⟧ = 0.5 = 50%  ·  ⟦1/4⟧ = 0.25 = 25%  ·  ⟦3/4⟧ = 0.75 = 75%.": "⟦1/2⟧ = 0,5 = 50 %  ·  ⟦1/4⟧ = 0,25 = 25 %  ·  ⟦3/4⟧ = 0,75 = 75 %.",
      "النسبة المئوية هي الكسر من 100: ⟦1/10⟧ = 0.1 = 10%، و ⟦1/5⟧ = 0.2 = 20%.": "Un pourcentage est la fraction sur 100 : ⟦1/10⟧ = 0,1 = 10 %, et ⟦1/5⟧ = 0,2 = 20 %.",
      "في المسألة الكلامية: حدّد **الكل** و**الكسر**. كسر من عدد = نقسم على المقام ثم نضرب في البسط.": "Dans un problème : repère le **tout** et la **fraction**. Une fraction d'un nombre = on divise par le dénominateur puis on multiplie par le numérateur.",
      "الباقي = الكل − ما أُخذ. وللمقارنة نوحّد المقام أو ننظر إلى الأشرطة.": "Le reste = le tout − ce qui a été pris. Pour comparer, on met les dénominateurs en commun ou on regarde les barres.",
    },
  });
  const secOf = (id) => G.SECTIONS.find((s) => s.id === id);
  const PASS = G.PASS_FRACTION;

  // ---------------------------------------------------------------- رسم الكسور والنصوص
  const frHtml = (n, d) => {
    if (d === 1) return `<span class="wn" dir="ltr">${n}</span>`;
    const part = (x) => `<b${x === "?" ? ' class="q"' : ""}>${x}</b>`;
    return `<span class="fr" dir="ltr">${part(n)}<i></i>${part(d)}</span>`;
  };
  const txt = (s) => K.esc(s).replace(/⟦([^/]+)\/([^⟧]+)⟧/g, (_, n, d) => frHtml(n === "?" ? "?" : +n, d === "?" ? "?" : +d));
  const optHtml = (o) => {
    switch (o.t) {
      case "f": return frHtml(o.n, o.d);
      case "i": return `<span class="wn">${o.v}</span>`;
      case "dec": return `<span class="wn" dir="ltr">${G.decStr(o.n, o.d)}</span>`;
      case "pct": return `<span class="wn" dir="ltr">${G.pctStr(o.n, o.d)}</span>`;
      case "seq": return `<span class="seq" dir="ltr">${o.items.map((x) => frHtml(x.n, x.d)).join(`<em>${o.sep}</em>`)}</span>`;
      default: return K.esc(o.s);
    }
  };
  const optsCls = (Q) => (Q.opts.some((o) => o.t === "seq") ? "wide" : Q.opts.every((o) => o.t === "s") && Q.opts.some((o) => o.s.length > 2) ? "txt" : "");

  const COLORS = { pizza: ["#ef4444", "#fde68a"], choc: ["#7c3f1d", "#f3e3cc"], cup: ["#38bdf8", "#e0f2fe"] };
  // قطع الشكل: pizza (قطاعات) · choc (مربعات شوكولاتة) · cup (طبقات كوب). attr(i) يعطي سمات القطعة (للتلوين التفاعلي)
  function shapeSvg(shape, d, on, attr) {
    const [c1, c0] = COLORS[shape], cls = (i) => `piece${attr ? " f" : ""}${on(i) ? " on" : ""}`, A = attr || (() => ""), fill = (i) => (on(i) ? c1 : c0);
    let body = "", vb = "0 0 200 200";
    if (shape === "pizza") {
      vb = "-6 -6 212 212";
      const P = (a) => [100 + 92 * Math.cos(a), 100 + 92 * Math.sin(a)];
      for (let i = 0; i < d; i++) {
        const a0 = -Math.PI / 2 + (2 * Math.PI * i) / d, a1 = -Math.PI / 2 + (2 * Math.PI * (i + 1)) / d, [x0, y0] = P(a0), [x1, y1] = P(a1), m = (a0 + a1) / 2;
        body += `<path class="${cls(i)}" ${A(i)} d="M100 100 L${x0.toFixed(1)} ${y0.toFixed(1)} A92 92 0 0 1 ${x1.toFixed(1)} ${y1.toFixed(1)} Z" fill="${fill(i)}"/>`;
        if (on(i)) body += `<circle class="dec" cx="${(100 + 55 * Math.cos(m)).toFixed(1)}" cy="${(100 + 55 * Math.sin(m)).toFixed(1)}" r="9" fill="#fff" opacity=".85"/>`;
      }
    } else if (shape === "choc") {
      vb = "0 0 400 130";
      const w = 380 / d;
      for (let i = 0; i < d; i++) body += `<rect class="${cls(i)}" ${A(i)} x="${10 + i * w}" y="15" width="${w}" height="100" rx="10" fill="${fill(i)}"/>`;
    } else {
      vb = "0 0 200 260";
      const X = (y) => [20 + ((y - 20) / 220) * 20, 180 - ((y - 20) / 220) * 20], h = 220 / d;
      for (let i = 0; i < d; i++) {
        const y2 = 240 - i * h, y1 = y2 - h, [l1, r1] = X(y1), [l2, r2] = X(y2);
        body += `<polygon class="${cls(i)}" ${A(i)} points="${l1},${y1} ${r1},${y1} ${r2},${y2} ${l2},${y2}" fill="${fill(i)}"/>`;
      }
    }
    return `<svg class="shape ${shape}" viewBox="${vb}" dir="ltr">${body}</svg>`;
  }
  const barHtml = (n, d) => `<div class="bar" dir="ltr" style="--d:${d}">${K.range(0, d).map((i) => `<i class="${i < n ? "on" : ""}"></i>`).join("")}</div>`;
  function dotsHtml(total, d, n) {
    const per = total / d;
    return `<div class="dots9" dir="ltr">${K.range(0, d).map((g) => `<span class="${g < n ? "on" : ""}">${"<i></i>".repeat(per)}</span>`).join("")}</div>`;
  }
  function visHtml(v) {
    if (!v) return "";
    if (v.type === "shape") return `<div class="vis">${shapeSvg(v.shape, v.d, (i) => i < v.n)}</div>`;
    if (v.type === "dots") return `<div class="vis">${dotsHtml(v.total, v.d, v.n)}</div>`;
    if (v.type === "bars") {
      const rows = v.rows.map((r) => `<div class="brow${r.ghost ? " ghost" : ""}">${barHtml(r.n, r.d)}<span class="lbl">${frHtml(r.n, r.d)}</span></div>`);
      return `<div class="vis bars">${rows.join(v.op ? `<div class="op">${v.op}</div>` : "")}</div>`;
    }
    return "";
  }

  // ---------------------------------------------------------------- الخريطة
  const total = () => G.SECTIONS.filter((s) => save.passed[s.id]).length;
  function mapScreen() {
    K.begin();
    let focus = null;
    const cards = G.SECTIONS.map((s, i) => {
      const done = !!save.passed[s.id];
      if (!done && !focus) focus = "s" + i;
      return `<button class="sec f${done ? " done" : ""}" style="--c:${s.color}" ${K.act("s" + i, () => K.show(sectionScreen, s.id))}>
        <span class="ic emo">${s.icon}</span><b>${i + 1}</b><span class="nm">${s.title}</span>
        <span class="st">${done ? K.starsHtml(save.best[s.id] || 1) : `<small>${K.t("لم تُنجَز بعد")}</small>`}</span></button>`;
    }).join("");
    K.paint(`<div class="top"><span class="pill">⭐ <bdi dir="ltr">${total()} / ${G.SECTIONS.length}</bdi></span><h2 class="ttl"><span class="emo">🍕</span> ${K.t("الكسور")} <span class="emo">🧩</span></h2><span class="pill">🦉</span></div>
      <div class="secs">${cards}</div>${K.HELP}`, focus || "s0");
  }

  function sectionScreen(id) {
    K.begin();
    const s = secOf(id), done = !!save.passed[id], names = ["🌱 سهل", "🌿 متوسط", "🌳 صعب"].map((x) => K.t(x));
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl2" style="color:${s.color}"><span class="emo">${s.icon}</span> ${s.title}</h2><span class="pill">${K.t(done ? "✅ أُنجز" : "⭐ نجمة للاختبار")}</span></div>
      <div class="menu">
        <button class="btn f big" ${K.act("learn", () => K.show(learnScreen, id, 0))}><span class="emo">📖</span> ${K.t("تعلّم")}</button>
        ${G.LEVELS.map((L) => `<button class="btn f big" ${K.act("p" + L, () => K.show(playPractice, id, L))}>${K.t("تمرين {n}", { n: L })}<small>${names[L - 1]}</small></button>`).join("")}
        <button class="btn f big go" ${K.act("test", () => K.show(playTest, id))}><span class="emo">📝</span> ${K.t("اختبار القسم")}<small>${K.t("انجح بـ {n} من 8 لتأخذ ⭐", { n: Math.ceil(8 * PASS) })}</small></button>
      </div>${K.HELP}`, "learn");
  }

  // ---------------------------------------------------------------- تعلّم
  const LEARN = {
    what: [["الكسر يعني **جزءاً من كل**: نقسم الشكل إلى أجزاء متساوية ونأخذ بعضها. هنا قُسمت البيتزا إلى 4 أجزاء وأخذنا جزءاً واحداً: ⟦1/4⟧ (ربع).", { type: "shape", shape: "pizza", d: 4, n: 1 }],
      ["**المقام** (تحت الخط) = عدد الأجزاء كلها. **البسط** (فوق الخط) = عدد الأجزاء التي أخذناها. هنا ⟦3/5⟧: أخذنا 3 من 5.", { type: "shape", shape: "choc", d: 5, n: 3 }]],
    read: [["نقرأ الكسر بالكلمات: ⟦1/2⟧ نصف · ⟦1/3⟧ ثلث · ⟦1/4⟧ ربع · ⟦1/5⟧ خمس · ⟦1/6⟧ سدس.", null],
      ["إذا زاد البسط نقول: ⟦2/3⟧ ثلثان · ⟦3/4⟧ ثلاثة أرباع · ⟦5/8⟧ خمسة أثمان.", { type: "bars", rows: [{ n: 3, d: 4 }] }]],
    cmp: [["**المقام نفسه**: الكسر الأكبر هو الذي بسطه أكبر. ⟦5/8⟧ أكبر من ⟦3/8⟧.", { type: "bars", rows: [{ n: 5, d: 8 }, { n: 3, d: 8 }] }],
      ["**البسط نفسه**: كلما كبر المقام صارت القطع أصغر. ⟦1/2⟧ أكبر من ⟦1/4⟧.", { type: "bars", rows: [{ n: 1, d: 2 }, { n: 1, d: 4 }] }]],
    equiv: [["نضرب البسط والمقام في العدد نفسه فيبقى الكسر بالقيمة نفسها: ⟦1/2⟧ = ⟦2/4⟧ (× 2).", { type: "bars", rows: [{ n: 1, d: 2 }, { n: 2, d: 4 }] }],
      ["وللاختصار نقسم البسط والمقام على العدد نفسه: ⟦4/8⟧ = ⟦1/2⟧ (÷ 4).", { type: "bars", rows: [{ n: 4, d: 8 }, { n: 1, d: 2 }] }]],
    addsame: [["**المقام نفسه**: نجمع البسطين ونترك المقام كما هو. ⟦1/5⟧ + ⟦2/5⟧ = ⟦3/5⟧.", { type: "bars", rows: [{ n: 1, d: 5 }, { n: 2, d: 5 }], op: "+" }],
      ["والطرح مثله: ⟦4/5⟧ − ⟦1/5⟧ = ⟦3/5⟧. وإن صار البسط أكبر من المقام فالجواب أكبر من واحد صحيح.", { type: "bars", rows: [{ n: 4, d: 5 }, { n: 1, d: 5 }], op: "−" }]],
    adddiff: [["المقامان مختلفان؟ نوحّد المقام أولاً بالضرب: ⟦1/2⟧ = ⟦2/4⟧.", { type: "bars", rows: [{ n: 1, d: 2 }, { n: 2, d: 4 }] }],
      ["الآن المقام واحد: ⟦1/2⟧ + ⟦1/4⟧ = ⟦2/4⟧ + ⟦1/4⟧ = ⟦3/4⟧. ثم نختصر إن أمكن.", { type: "bars", rows: [{ n: 2, d: 4 }, { n: 1, d: 4 }], op: "+" }]],
    ofnum: [["لإيجاد ⟦1/4⟧ من 12 نقسم 12 على 4 فيصير 3.", { type: "dots", total: 12, d: 4, n: 1 }],
      ["ولإيجاد ⟦3/4⟧ من 12 نأخذ ⟦1/4⟧ = 3 ثم نضربها في 3 فتصير 9.", { type: "dots", total: 12, d: 4, n: 3 }]],
    decpct: [["⟦1/2⟧ = 0.5 = 50%  ·  ⟦1/4⟧ = 0.25 = 25%  ·  ⟦3/4⟧ = 0.75 = 75%.", { type: "bars", rows: [{ n: 1, d: 2 }, { n: 1, d: 4 }] }],
      ["النسبة المئوية هي الكسر من 100: ⟦1/10⟧ = 0.1 = 10%، و ⟦1/5⟧ = 0.2 = 20%.", { type: "bars", rows: [{ n: 1, d: 10 }, { n: 1, d: 5 }] }]],
    words: [["في المسألة الكلامية: حدّد **الكل** و**الكسر**. كسر من عدد = نقسم على المقام ثم نضرب في البسط.", null],
      ["الباقي = الكل − ما أُخذ. وللمقارنة نوحّد المقام أو ننظر إلى الأشرطة.", null]],
  };
  const rich = (s) => txt(s).replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  function learnScreen(id, i) {
    K.begin();
    const s = secOf(id), pages = LEARN[id], [t, v] = pages[i];
    K.paint(`<div class="top">${K.backBtn()}<h2 class="ttl2" style="color:${s.color}"><span class="emo">${s.icon}</span> ${s.title}</h2><span class="pill"><bdi dir="ltr">${i + 1} / ${pages.length}</bdi></span></div>
      <div class="prompt qcol"><div class="q learn">${rich(K.t(t))}</div>${visHtml(v)}</div>
      <div class="nav">
        ${i + 1 < pages.length ? `<button class="btn f go" ${K.act("n", () => K.replace(learnScreen, id, i + 1))}>${K.t("التالي ←")}</button>`
          : `<button class="btn f go" ${K.act("n", () => K.replace(playPractice, id, 1))}>${K.t("جرّب تمريناً ←")}</button>`}
        <button class="btn f" ${K.act("h", K.back)}>${K.t("القسم")}</button>
      </div>${K.HELP}`, "n");
  }

  // ---------------------------------------------------------------- الأسئلة
  const GOOD = ["أحسنت! 👏", "رائع! 🌟", "ممتاز! 🎉", "بطل! 🏆", "شاطر! 💪", "صحيح! ✅"];
  function playPractice(id, L) { run({ sec: secOf(id), qs: G.practice(id, L), mode: "practice", level: L }); }
  function playTest(id) { run({ sec: secOf(id), qs: G.test(id), mode: "test" }); }

  function run(spec) {
    const { sec, qs, mode } = spec;
    let q = 0, score = 0;
    const results = [];
    const label = mode === "test" ? K.t("📝 اختبار") : K.t("تمرين {n}", { n: spec.level });
    ask();

    function ask() {
      K.begin();
      const Q = qs[q];
      let wrong = false, locked = false;
      const dots = qs.map((_, k) => `<i class="${k < q ? (results[k] ? "ok" : "no") : k === q ? "now" : ""}"></i>`).join("");
      const cmp = Q.cmpA ? `<div class="cmprow" dir="ltr">${frHtml(Q.cmpA.n, Q.cmpA.d)}<span class="slot">؟</span>${frHtml(Q.cmpB.n, Q.cmpB.d)}</div>` : "";
      const big = /^⟦[^⟧]+⟧( [=+−] ⟦[^⟧]+⟧)+$/.test(Q.text) ? " eq" : "";
      const head = `<div class="top">${K.backBtn()}<div class="dots">${dots}</div><span class="pill">${label} · <bdi dir="ltr">${q + 1} / ${qs.length}</bdi></span></div>`;
      const say = (m) => { const h = K.app.querySelector(".hint"); h.innerHTML = `<span class="emo">💡</span> ${txt(m)}`; h.hidden = false; };
      const finishQ = () => {
        K.later(() => { q++; if (q < qs.length) { K.top().focus = null; ask(); } else finish(); }, wrong ? 3000 : 1800);
      };
      const win = () => {
        locked = true;
        if (!wrong) score++;
        results[q] = !wrong;
        K.sfx.ok(); K.confetti(10);
        K.app.querySelector(".cheer").textContent = (K.lang === "ar" ? K.pick(GOOD) : K.pick(K.t("GOOD")));
        K.app.querySelector(".screen").classList.add("reveal");
        if (wrong) say(Q.hint);
        finishQ();
      };
      const miss = (msg) => {
        wrong = true; K.sfx.bad();
        K.app.querySelector(".cheer").textContent = K.t("حاول مرة أخرى 💪");
        say(msg || Q.hint);
      };

      if (Q.fmt === "shade") {
        const on = Array(Q.d).fill(false);
        let lastPaint = -1e9, paintTo = null;
        const count = () => on.filter(Boolean).length;
        const refresh = () => {
          K.app.querySelectorAll(".piece").forEach((el, i) => el.classList.toggle("on", on[i]));
          K.app.querySelectorAll(".piece").forEach((el, i) => el.setAttribute("fill", COLORS[Q.shape][on[i] ? 0 : 1]));
          K.app.querySelectorAll(".dec").forEach((el) => el.remove());
          K.app.querySelector(".cnt b").textContent = count();
        };
        const setPiece = (i, v) => { if (on[i] !== v && !locked) { on[i] = v; K.sfx.pop(); refresh(); } };
        const attr = (i) => K.act("p" + i, () => { if (performance.now() - lastPaint > 600) setPiece(i, !on[i]); });
        K.paint(`${head}<div class="prompt qcol"><div class="q">${txt(Q.text)}</div><div class="sub2">${txt(Q.sub)}</div>
            <div class="vis">${shapeSvg(Q.shape, Q.d, (i) => on[i], attr)}</div><div class="cnt">${K.t("لوّنت <b>0</b> من {d}", { d: Q.d })}</div></div>
          <div class="nav"><button class="btn f go" ${K.act("done", check)}>${K.t("تم ✔")}</button>
            <button class="btn f" ${K.act("clr", () => { on.fill(false); refresh(); })}>${K.t("مسح")}</button></div>
          <div class="hint" hidden></div><div class="cheer"></div>${K.HELP}`, "p0");
        const svg = K.app.querySelector("svg.shape"), pieceAt = (x, y) => { const e = document.elementFromPoint(x, y); return e && e.closest && e.closest(".piece"); };
        const idx = (el) => [...svg.querySelectorAll(".piece")].indexOf(el);
        svg.addEventListener("pointerdown", (e) => {
          const p = pieceAt(e.clientX, e.clientY); if (!p) return;
          paintTo = !on[idx(p)]; lastPaint = performance.now(); setPiece(idx(p), paintTo);
        });
        svg.addEventListener("pointermove", (e) => {
          if (paintTo === null || !(e.buttons || e.pointerType === "touch")) return;
          const p = pieceAt(e.clientX, e.clientY); if (p) { lastPaint = performance.now(); setPiece(idx(p), paintTo); }
        });
        const stop = () => { paintTo = null; };
        svg.addEventListener("pointerup", stop); svg.addEventListener("pointercancel", stop); svg.addEventListener("pointerleave", stop);
        function check() {
          if (locked) return;
          if (count() === Q.n) { K.app.querySelector(".cnt").classList.add("good"); win(); }
          else miss(count() === 0 ? "اضغط على القطع (أو اسحب فوقها) لتلوينها." : count() > Q.n ? `لوّنت ${count()} قطع، والمطلوب ${Q.n} فقط. اضغط على قطعة ملوّنة لتزيل لونها.` : `لوّنت ${count()} فقط، والمطلوب ${Q.n} قطع.`);
        }
        return;
      }

      const choose = (j, el) => {
        if (locked || el.dataset.dead) return;
        if (j === Q.answer) {
          el.classList.add("ok");
          const slot = K.app.querySelector(".slot");
          if (slot) { slot.textContent = Q.opts[Q.answer].s === "=" ? "=" : Q.opts[Q.answer].s; slot.classList.add("got"); }
          win();
        } else { el.classList.add("bad"); el.dataset.dead = "1"; miss(); }
      };
      K.paint(`${head}<div class="prompt qcol"><div class="q${big}">${txt(Q.text)}</div>${cmp}${visHtml(Q.vis)}</div>
        <div class="opts ${optsCls(Q)}">${Q.opts.map((o, j) => `<button class="opt f" ${K.act("o" + j, (el) => choose(j, el))}>${optHtml(o)}</button>`).join("")}</div>
        <div class="hint" hidden></div><div class="cheer"></div>${K.HELP}`, "o0");
      if (Q.vis || Q.cmpA) K.app.querySelector(".screen").classList.add("dense");
    }

    function finish() {
      const s = K.starsFor(score, qs.length), pass = score >= Math.ceil(qs.length * PASS);
      const again = () => (mode === "test" ? K.replace(playTest, sec.id) : K.replace(playPractice, sec.id, spec.level));
      if (mode === "test") {
        save.best[sec.id] = Math.max(save.best[sec.id] || 0, pass ? s : 0);
        if (pass) save.passed[sec.id] = true;
        save.save();
        K.replace(K.resultScreen, { s, score, total: qs.length, title: sec.title, key: sec.key, learn: pass, again,
          msg: pass ? undefined : K.t("تحتاج {n} من {total} لتأخذ النجمة. راجع «تعلّم» وحاول مرة أخرى 💪", { n: Math.ceil(qs.length * PASS), total: qs.length }),
          next: pass ? nextSection(sec) : { label: K.t("تعلّم"), fn: () => K.replace(learnScreen, sec.id, 0) } });
      } else {
        K.replace(K.resultScreen, { s, score, total: qs.length, title: `${sec.title} · ${K.t("تمرين {n}", { n: spec.level })}`, learn: false, again,
          extra: `<div class="sub">${K.t("هذا تمرين للتدرّب. النجمة في «اختبار القسم».")}</div>`,
          next: s >= 2 ? (spec.level < 3 ? { label: K.t("التمرين التالي"), fn: () => K.replace(playPractice, sec.id, spec.level + 1) } : { label: K.t("اختبار القسم"), fn: () => K.replace(playTest, sec.id) }) : null });
      }
    }
  }
  function nextSection(sec) {
    const i = G.SECTIONS.findIndex((s) => s.id === sec.id), n = G.SECTIONS[i + 1];
    return n ? { label: K.t("القسم التالي"), fn: () => K.replace(sectionScreen, n.id) } : null;
  }

  K.start(mapScreen);
})();
