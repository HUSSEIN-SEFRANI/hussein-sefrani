<div align="center">

[anabhome](https://homeanab.com/)

<img src="docs/img/logo.svg" alt="HOME ANAB" width="360">

### منزل العنب · سيرفر العائلة في بيتك

**[⬇️ تحميل آخر إصدار](https://github.com/HUSSEIN-SEFRANI/hussein-sefrani/releases/latest)** · [Français](#français) · [Nederlands](#nederlands) · [English](#english)

</div>

<div dir="rtl">

## ما هو HOME ANAB؟

جهاز صغير في بيتك يحفظ صور العائلة وملفاتها، ويحوّل التلفاز إلى شاشة للعائلة كلها: صور وأفلام وقرآن ومواقيت صلاة،
وألعاب وتطبيقات تعليمية للأطفال. **يعمل بلا إنترنت، ولا يرسل أي شيء خارج البيت.** لا اشتراك شهري، ولا إعلانات.

<p align="center">
<img src="docs/img/tv-kid.jpg" width="49%" alt="صفحة الطفل على التلفاز">
<img src="docs/img/tv-home.jpg" width="49%" alt="الصفحة الرئيسية على التلفاز">
</p>

## ماذا يفعل؟

| الميزة | التفاصيل |
|---|---|
| **الصور والفيديو** | ترفع صور الهاتف وحدها (آيفون وأندرويد)، وصور HEIC وDNG، والتعرّف على الوجوه، و«في مثل هذا اليوم». |
| **الملفات** | مجلد لكل فرد ومجلدات مشتركة، تظهر كقرص في ويندوز والآيفون، وروابط مشاركة. |
| **النسخ الاحتياطي** | إلى قرص USB يومياً أو أسبوعياً، وسلة محذوفات 30 يوماً، والتصدير والاستيراد إلى جهاز جديد. |
| **التلفاز** | صفحة لكل فرد، وصور وفيديو وأفلام وصوتيات، والقرآن الكريم، ومواقيت الصلاة والأذان، وشاشات توقف. يُستعمل بالريموت أو بيد تحكم (بلايستيشن، إكس بوكس، سويتش). |
| **الأطفال** | 56 تطبيقاً مع النظام: 28 لعبة و28 تطبيقاً تعليمياً (العربية، القرآن، الرياضيات، العلوم، اللغات…)، ونجوم، ووقت شاشة، وتقرير أسبوعي للأهل. |
| **الكاميرات** | تسجيل كاميرات البيت وعرضها على التلفاز. |
| **مركز التطبيقات** | تطبيقات إضافية بضغطة: Home Assistant، وJellyfin، وFrigate، وغيرها. |
| **من خارج البيت** | عبر Tailscale، باتصال مشفّر. |
| **اللغات** | العربية، والفرنسية، والإنجليزية، والتركية، والهولندية. |

<p align="center">
<img src="docs/img/tv-who.jpg" width="49%" alt="من يشاهد الآن">
<img src="docs/img/tv-settings.jpg" width="49%" alt="إعدادات التلفاز">
</p>

## ماذا تحتاج؟

- كمبيوتر صغير أو قديم بمعالج 64-بت (جُرِّب على Lenovo ThinkCentre M720q وHP ProDesk 405 G6 Mini). ننصح بذاكرة 8 جيغا إن أردت الكاميرات أو مركز التطبيقات.
- فلاشة USB بحجم 8 جيغا أو أكثر.
- كابل شبكة إلى الراوتر (أو وايفاي).
- كابل HDMI إلى التلفاز إن أردت واجهة التلفاز.

> ⚠️ **التنصيب يمسح القرص الداخلي للكمبيوتر كاملاً.**

## التنصيب

1. حمّل ملف `.iso` من [صفحة آخر إصدار](https://github.com/HUSSEIN-SEFRANI/hussein-sefrani/releases/latest) (نحو 1.3 جيغا).
2. اكتبه على الفلاشة ببرنامج [balenaEtcher](https://etcher.balena.io/) أو [Rufus](https://rufus.ie/) (اختر **DD Image** إن سُئلت).
3. شغّل الكمبيوتر من الفلاشة (غالباً بزر F12 أو F9 عند التشغيل).
4. اتبع المثبّت: **اللغة ← الشبكة (كابل أو وايفاي) ← القرص** (وقرص ثانٍ للمرآة إن وُجد) **← اسم الجهاز على الشبكة ← التنصيب**. يأخذ بضع دقائق، ويمكنك ترك الجهاز وحده.
5. عند «تم التثبيت بنجاح» يظهر عنوان الجهاز. أخرج الفلاشة واضغط «إعادة التشغيل الآن».

## أول استعمال

1. من هاتفك أو كمبيوترك افتح العنوان الظاهر على شاشة الجهاز: اسم الجهاز الذي اخترته وبعده `.local` (مثل `http://anab.local`)، أو العنوان الرقمي (مثل `http://192.168.1.50`).
2. أنشئ حساب المدير. (عندك جهاز قديم؟ اختر «انقل كل شيء منه» بملف التصدير.)
3. **لوحة التحكم ← المستخدمون:** أضف أفراد العائلة. ثم في **وضع التلفاز** اختر لكل فرد صفحته (بالغ أو طفل).
4. **لوحة التحكم ← ربط الآيفون والأندرويد:** لرفع صور الهاتف وحدها.
5. **التلفاز:** صِل الجهاز بالتلفاز فتظهر واجهته وحدها. لربط يد تحكم: الإعدادات ← يد التحكم ← إضافة قبضة.
6. **لوحة التحكم ← النسخ الاحتياطي:** صِل قرص USB واختر ماذا يُنسخ ومتى.

<p align="center">
<img src="docs/img/control.jpg" width="49%" alt="لوحة التحكم">
<img src="docs/img/desktop.jpg" width="49%" alt="سطح المكتب في المتصفح">
</p>

## التحديث والتفعيل

- **التحديث:** لوحة التحكم ← عام ← تحديث النظام (أو من التلفاز: الإعدادات ← عن الجهاز). الجهاز لا يبحث عن تحديث إلا عندما تضغط، وإن لم يعمل التحديث يرجع وحده إلى النسخة السابقة.
- **التفعيل:** تجربة مجانية 14 يوماً. بعدها: لوحة التحكم ← التفعيل، وأرسل «رقم الجهاز» بالرابط الظاهر هناك لتحصل على كود التفعيل.

## الخصوصية

- كل البيانات على الجهاز في بيتك، ولا تُرسل إلى أي شركة.
- النظام لا يتصل بالإنترنت وحده. يتصل فقط عندما تطلب: فحص التحديث، أو تحميل تعريفات، أو تطبيق من مركز التطبيقات.
- لا حسابات سحابية ولا إعلانات ولا تتبّع.

## أسئلة شائعة

**هل يحتاج إنترنت؟** لا. يعمل كاملاً بلا إنترنت؛ الإنترنت فقط للتحديث إن أردته.

**لا يفتح العنوان الذي ينتهي بـ `.local`؟** استعمل العنوان الرقمي الظاهر على شاشة الجهاز (مثل `http://192.168.1.50`).

**يد التحكم لا تتصل؟** الإعدادات ← يد التحكم ← إضافة قبضة، ثم اضغط زر الاقتران في اليد حتى يومض ضوؤها.

**الصوت يخرج من الجهاز لا من التلفاز؟** إعدادات التلفاز ← الصوت، واختر مخرج HDMI.

**أريد نقل كل شيء إلى جهاز جديد؟** لوحة التحكم ← التصدير والاستيراد وإعادة الضبط.

---

[سجل الإصدارات](https://github.com/HUSSEIN-SEFRANI/hussein-sefrani/releases) · [سجل التغييرات](https://github.com/HUSSEIN-SEFRANI/hussein-sefrani/blob/claude/eager-wright-ytkzo1/home-nas/CHANGELOG.md) · صنعه SEFRANI HUSSEIN ([عنّي](about/HUSSEIN-SEFRANI.md))

© 2026 SEFRANI HUSSEIN. جميع الحقوق محفوظة ([الترخيص](LICENSE)). الكود معروض للعلن حتى تصل التحديثات إلى الأجهزة، ولا يمنح ذلك أي حق في نسخه أو توزيعه.

</div>

---

## Français

**HOME ANAB** est un serveur familial qui reste chez vous : photos et vidéos de la famille, fichiers partagés, sauvegardes, et une interface TV pour toute la famille (jeux éducatifs pour les enfants, films, musique et, si vous le souhaitez, le Coran et les horaires de prière). Il fonctionne sans internet et n'envoie aucune donnée à l'extérieur. Interface en arabe, français, anglais, turc et néerlandais.

**Installation :** téléchargez l'ISO depuis la [dernière version](https://github.com/HUSSEIN-SEFRANI/hussein-sefrani/releases/latest), écrivez-la sur une clé USB (balenaEtcher, ou Rufus en mode DD), démarrez le PC depuis la clé et suivez l'assistant. Ouvrez ensuite `http://<nom-de-l-appareil>.local` depuis votre téléphone. ⚠️ L'installation efface le disque interne. Essai gratuit de 14 jours.

## Nederlands

**HOME ANAB** is een gezinsserver die bij jou thuis blijft: foto's en video's van het gezin, gedeelde bestanden, back-ups en een tv-scherm voor het hele gezin (leerspellen voor de kinderen, films, muziek en, als je wilt, de Koran en gebedstijden). Hij werkt zonder internet en stuurt geen gegevens naar buiten. Beschikbaar in het Arabisch, Frans, Engels, Turks en Nederlands.

**Installatie:** download de ISO bij de [nieuwste versie](https://github.com/HUSSEIN-SEFRANI/hussein-sefrani/releases/latest), zet hem op een USB-stick (balenaEtcher, of Rufus in DD-modus), start de pc vanaf de stick en volg de stappen. Open daarna `http://<apparaatnaam>.local` op je telefoon. ⚠️ De installatie wist de interne schijf. 14 dagen gratis proberen.

## English

**HOME ANAB** is a family server that stays in your home: family photos and videos, shared files, backups, and a TV interface for the whole family (learning games for the kids, films, music and, if you wish, the Quran and prayer times). It works without internet and sends no data outside your home. Available in Arabic, French, English, Turkish and Dutch.

**Install:** download the ISO from the [latest release](https://github.com/HUSSEIN-SEFRANI/hussein-sefrani/releases/latest), write it to a USB stick (balenaEtcher, or Rufus in DD mode), boot the PC from it and follow the installer. Then open `http://<device-name>.local` from your phone. ⚠️ Installing erases the internal disk. 14-day free trial.
