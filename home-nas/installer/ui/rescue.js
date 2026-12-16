// وضع «إنقاذ HOME ANAB» (البند 119): يُحمَّل مع app.js ويعمل فقط حين تقول الخدمة mode=rescue.
// محلي على الشاشة الموصولة؛ لا يمسح شيئاً: القراءة فقط، وكل كتابة بتأكيد مكتوب (123).
(function () {
  "use strict";
  const R = {
    ar: {
      title: "إنقاذ HOME ANAB", sub: "لا يمسح شيئاً. يبدأ للقراءة فقط.", menu: ["نسخ الملفات", "كلمة المدير", "فحص القرص", "إصلاح الإقلاع"],
      h: "ماذا تريد أن تفعل؟", p: "هذه الفلاشة لا تنصّب ولا تمسح. اختر عملاً، وسيُركَّب قرص HOME ANAB للقراءة فقط.",
      b_copy: "نسخ الملفات إلى قرص USB", b_pw: "إعادة ضبط كلمة المدير", b_chk: "فحص القرص", b_boot: "إصلاح الإقلاع", reboot: "إعادة التشغيل", off: "إيقاف الجهاز", back: "رجوع", next: "التالي",
      scan: "جارٍ البحث عن قرص HOME ANAB…", none: "لم نجد قرص HOME ANAB. تأكد من تركيب القرص وكابله.", pick: "اختر النظام", ver: "الإصدار", inst: "نُصّب في", raid: "مرآة RAID 1", mounted: "مركّب للقراءة فقط",
      c_h: "اختر ما تريد نسخه", c_none: "لا توجد مجلدات.", home: "مجلد شخص", share: "مجلد مشترك", sys: "الإعدادات وقاعدة البيانات", u_h: "اختر قرص USB الوجهة",
      u_none: "لم نجد قرص USB. وصّل قرصاً خارجياً ثم اضغط «بحث من جديد».", rescan: "بحث من جديد", fmt: "هذا القرص بلا أقسام، أو أريد مسحه وتهيئته", fmt_w: "سيُمسح كل ما على هذا القرص الخارجي.",
      type123: "اكتب 123 للتأكيد", go_copy: "ابدأ النسخ", copying: "جارٍ النسخ…", done_c: "تم النسخ. المجلد على القرص:", space: "لا توجد مساحة كافية على قرص USB.",
      pw_h: "كلمة جديدة للمدير", pw_p: "اختر المدير ثم اكتب كلمة جديدة (6 أحرف على الأقل). تتغير على القرص بعد التأكيد.", pw_new: "الكلمة الجديدة", pw_go: "غيّر الكلمة", pw_ok: "تم تغيير كلمة {n}. سجّل الدخول بها بعد إعادة التشغيل.", weak: "الكلمة قصيرة: 6 أحرف على الأقل.", nodb: "لا توجد قاعدة بيانات على هذا القرص.",
      chk_h: "فحص القرص", chk_p: "حالة القرص (SMART) ثم فحص نظام الملفات بلا تغيير.", smart: "فحص الحالة", fsck: "فحص نظام الملفات (للقراءة فقط)", repair: "إصلاح الأخطاء", rep_w: "الإصلاح يكتب على القرص. انسخ ملفاتك أولاً إن أمكن.",
      h_ok: "سليم", h_warn: "تحذير: قطاعات تالفة", h_bad: "فاشل: غيّر القرص", h_unknown: "غير معروف", fs_clean: "نظام الملفات سليم.", fs_fixed: "أُصلحت أخطاء.", fs_errors: "فيه أخطاء لم تُصلح.", fs_reboot: "أعد التشغيل ثم افحص.", fs_error: "تعذّر الفحص.",
      boot_h: "إصلاح الإقلاع", boot_p: "يعيد تثبيت محمّل الإقلاع على قرص HOME ANAB دون مسح شيء. استعمله حين لا يقلع الجهاز.", boot_go: "أعد تثبيت محمّل الإقلاع", boot_ok: "تم. أعد تشغيل الجهاز وانزع الفلاشة.",
      busy: "جارٍ العمل…", err: "حدثت مشكلة", e_confirm: "اكتب 123 أولاً.", e_busy: "عمل آخر جارٍ.", e_tool: "أداة ناقصة في الفلاشة.", e_noesp: "لم نجد قسم الإقلاع (EFI).",
    },
    en: {
      title: "HOME ANAB Rescue", sub: "Erases nothing. Starts read-only.", menu: ["Copy files", "Admin password", "Check disk", "Repair boot"],
      h: "What do you want to do?", p: "This stick does not install or erase. Pick a job; the HOME ANAB disk is mounted read-only.",
      b_copy: "Copy files to a USB disk", b_pw: "Reset the admin password", b_chk: "Check the disk", b_boot: "Repair boot", reboot: "Restart", off: "Power off", back: "Back", next: "Next",
      scan: "Looking for a HOME ANAB disk…", none: "No HOME ANAB disk found. Check that the disk and its cable are connected.", pick: "Choose the system", ver: "Version", inst: "Installed", raid: "RAID 1 mirror", mounted: "mounted read-only",
      c_h: "Choose what to copy", c_none: "No folders.", home: "Person folder", share: "Shared folder", sys: "Settings and database", u_h: "Choose the destination USB disk",
      u_none: "No USB disk found. Plug in an external disk and press “Search again”.", rescan: "Search again", fmt: "This disk has no partitions, or I want to erase and format it", fmt_w: "Everything on this external disk will be erased.",
      type123: "Type 123 to confirm", go_copy: "Start copying", copying: "Copying…", done_c: "Copy finished. Folder on the disk:", space: "Not enough space on the USB disk.",
      pw_h: "New admin password", pw_p: "Choose the admin, then type a new password (at least 6 characters). It changes on the disk after you confirm.", pw_new: "New password", pw_go: "Change password", pw_ok: "Password of {n} changed. Sign in with it after restarting.", weak: "Too short: at least 6 characters.", nodb: "No database on this disk.",
      chk_h: "Check the disk", chk_p: "Disk health (SMART), then a read-only file system check.", smart: "Check health", fsck: "Check file system (read-only)", repair: "Repair errors", rep_w: "Repair writes to the disk. Copy your files first if you can.",
      h_ok: "Healthy", h_warn: "Warning: bad sectors", h_bad: "Failing: replace the disk", h_unknown: "Unknown", fs_clean: "File system is clean.", fs_fixed: "Errors were repaired.", fs_errors: "Errors remain.", fs_reboot: "Restart, then check again.", fs_error: "The check could not run.",
      boot_h: "Repair boot", boot_p: "Reinstalls the boot loader on the HOME ANAB disk without erasing anything. Use it when the computer does not start.", boot_go: "Reinstall the boot loader", boot_ok: "Done. Restart and remove the stick.",
      busy: "Working…", err: "Something went wrong", e_confirm: "Type 123 first.", e_busy: "Another job is running.", e_tool: "A tool is missing on the stick.", e_noesp: "No boot (EFI) partition found.",
    },
    fr: {
      title: "Secours HOME ANAB", sub: "N'efface rien. Démarre en lecture seule.", menu: ["Copier les fichiers", "Mot de passe admin", "Vérifier le disque", "Réparer le démarrage"],
      h: "Que voulez-vous faire ?", p: "Cette clé n'installe ni n'efface rien. Choisissez une action ; le disque HOME ANAB est monté en lecture seule.",
      b_copy: "Copier les fichiers vers un disque USB", b_pw: "Réinitialiser le mot de passe admin", b_chk: "Vérifier le disque", b_boot: "Réparer le démarrage", reboot: "Redémarrer", off: "Éteindre", back: "Retour", next: "Suivant",
      scan: "Recherche d'un disque HOME ANAB…", none: "Aucun disque HOME ANAB trouvé. Vérifiez le disque et son câble.", pick: "Choisissez le système", ver: "Version", inst: "Installé", raid: "miroir RAID 1", mounted: "monté en lecture seule",
      c_h: "Choisissez quoi copier", c_none: "Aucun dossier.", home: "Dossier personnel", share: "Dossier partagé", sys: "Réglages et base de données", u_h: "Choisissez le disque USB de destination",
      u_none: "Aucun disque USB. Branchez un disque externe puis « Chercher à nouveau ».", rescan: "Chercher à nouveau", fmt: "Ce disque n'a pas de partition, ou je veux l'effacer et le formater", fmt_w: "Tout sur ce disque externe sera effacé.",
      type123: "Tapez 123 pour confirmer", go_copy: "Lancer la copie", copying: "Copie en cours…", done_c: "Copie terminée. Dossier sur le disque :", space: "Pas assez de place sur le disque USB.",
      pw_h: "Nouveau mot de passe admin", pw_p: "Choisissez l'admin puis tapez un nouveau mot de passe (6 caractères minimum). Il change sur le disque après confirmation.", pw_new: "Nouveau mot de passe", pw_go: "Changer le mot de passe", pw_ok: "Mot de passe de {n} changé. Connectez-vous après le redémarrage.", weak: "Trop court : 6 caractères minimum.", nodb: "Pas de base de données sur ce disque.",
      chk_h: "Vérifier le disque", chk_p: "État du disque (SMART), puis vérification du système de fichiers sans modification.", smart: "Vérifier l'état", fsck: "Vérifier le système de fichiers (lecture seule)", repair: "Réparer les erreurs", rep_w: "La réparation écrit sur le disque. Copiez d'abord vos fichiers si possible.",
      h_ok: "Sain", h_warn: "Attention : secteurs défectueux", h_bad: "Défaillant : changez le disque", h_unknown: "Inconnu", fs_clean: "Système de fichiers sain.", fs_fixed: "Des erreurs ont été réparées.", fs_errors: "Des erreurs subsistent.", fs_reboot: "Redémarrez puis revérifiez.", fs_error: "Vérification impossible.",
      boot_h: "Réparer le démarrage", boot_p: "Réinstalle le chargeur de démarrage sur le disque HOME ANAB sans rien effacer. À utiliser quand l'ordinateur ne démarre pas.", boot_go: "Réinstaller le chargeur", boot_ok: "Terminé. Redémarrez et retirez la clé.",
      busy: "En cours…", err: "Un problème est survenu", e_confirm: "Tapez d'abord 123.", e_busy: "Une autre tâche est en cours.", e_tool: "Outil manquant sur la clé.", e_noesp: "Partition de démarrage (EFI) introuvable.",
    },
  };

  window.hsefRescue = function (h) {
    const { main, api, esc } = h;
    const L = () => R[h.lang()] || R.en;
    const t = (k, n) => String(L()[k] ?? R.en[k] ?? k).replace("{n}", n);
    const ERR = { confirm: "e_confirm", busy: "e_busy", tool: "e_tool", noesp: "e_noesp", space: "space", weak: "weak", nodb: "nodb" };
    let view = "home", action = null, sys = null, systems = null, inf = null, picked = new Set(), targets = null, tgt = null, fmt = false;
    let admins = null, adm = null, msg = "", err = "", timer = 0;

    const say = (e) => { err = e ? t(ERR[e.error] || "err") + (ERR[e.error] ? "" : ` (${e.error || ""})`) : ""; };
    const side = () => {
      document.querySelector("#steps").innerHTML = L().menu.map((m, i) =>
        `<li class="${action === i ? "now" : "todo"}"><span class="n">${i + 1}</span><span class="l">${esc(m)}</span></li>`).join("");
      document.querySelector("#overall").hidden = true;
      document.querySelectorAll("[data-t=setup]").forEach((e) => { e.textContent = t("title"); });
    };
    const bar = (p, d) => `<div class="bar" dir="ltr"><i style="width:${p}%"></i></div><div class="detail"><i></i><span>${esc(d || t("busy"))} · ${Math.round(p)}%</span></div>`;
    const errBox = () => (err ? `<div class="warn">⚠ ${esc(err)}</div>` : "");
    const draw = (html) => { side(); main.innerHTML = html; h.bind(); h.focusFirst(); };
    const home = () => { clearTimeout(timer); action = null; view = "home"; err = msg = ""; render(); };

    async function waitJob(onDone) {
      clearTimeout(timer);
      const j = await api("/api/rescue/job");
      if (j.running) {
        const el = main.querySelector("[data-prog]");
        if (el) el.innerHTML = bar(j.percent, j.detail);
        timer = setTimeout(() => waitJob(onDone), 1000);
      } else onDone(j);
    }

    async function ensureSystem(next) {
      if (sys) { next(); return; }
      view = "scan"; render();
      const r = await api("/api/rescue/scan"); systems = r.systems || [];
      if (systems.length === 1) { await mount(systems[0].dev, next); return; }
      view = "pick"; h.after = next; render();
    }
    async function mount(dev, next) {
      const r = await api("/api/rescue/mount", { dev });
      if (r.error) { say(r); view = "pick"; render(); return; }
      sys = dev; inf = r; picked = new Set(inf.folders.filter((f) => f.kind === "homes").map((f) => f.id));
      next();
    }

    function render() {
      if (view === "home") {
        draw(`<h1>${t("h")}</h1><p>${t("p")}</p>
          <div class="row">${[["b_copy", 0], ["b_pw", 1], ["b_chk", 2], ["b_boot", 3]].map(([k, i]) => `<button class="btn f ${i ? "" : "go"}" data-act="${i}">${t(k)}</button>`).join("")}</div>
          <div class="muted" style="margin-top:10px">${["ar", "en", "fr"].map((l) => `<button class="btn f ${l === h.lang() ? "gold" : ""}" data-l="${l}">${{ ar: "العربية", en: "English", fr: "Français" }[l]}</button>`).join(" ")}</div>
          <div class="bottom"><button class="btn f" data-pw="reboot">${t("reboot")}</button><button class="btn f" data-pw="poweroff">${t("off")}</button><span class="muted">${t("sub")}</span></div>`);
      } else if (view === "scan") {
        draw(`<h1>${t("title")}</h1><p>${t("scan")}</p>`);
      } else if (view === "pick") {
        draw(`<h1>${t("pick")}</h1>${errBox()}${systems.length ? systems.map((s) => `<button class="disk f" data-sys="${esc(s.dev)}"><span><b dir="ltr">${esc(s.dev)}</b><span class="d">${(s.size / 1e9).toFixed(0)} GB${s.raid ? " · " + t("raid") : ""}</span></span></button>`).join("")
          : `<div class="warn">${t("none")}</div>`}<div class="bottom"><button class="btn f" data-home="1">${t("back")}</button></div>`);
      } else if (view === "copy") {
        const lab = (f) => f.kind === "homes" ? t("home") : f.kind === "shares" ? t("share") : t("sys");
        draw(`<h1>${t("c_h")}</h1>${infoLine()}
          <div style="display:flex;flex-direction:column;gap:8px">${inf.folders.length ? inf.folders.map((f, i) => `<div class="check f ${picked.has(f.id) ? "on" : ""}" data-pick="${i}"><span class="box">${picked.has(f.id) ? "✓" : ""}</span><bdi dir="ltr">${esc(f.name)}</bdi> · ${lab(f)}</div>`).join("") : `<div class="warn">${t("c_none")}</div>`}</div>
          <div class="bottom"><button class="btn go f" data-next="usb" ${picked.size ? "" : "disabled"}>${t("next")}</button><button class="btn f" data-home="1">${t("back")}</button></div>`);
      } else if (view === "usb") {
        draw(`<h1>${t("u_h")}</h1>${errBox()}
          ${targets.length ? targets.map((d, i) => `<button class="disk f ${tgt === i ? "on" : ""}" data-tgt="${i}"><span><b dir="ltr">${esc(d.model || d.disk)} · ${(d.size / 1e9).toFixed(0)} GB</b><span class="d" dir="ltr">${esc(d.part)} · ${esc(d.fs || "—")} ${esc(d.label || "")}</span></span><span class="tag">✓</span></button>`).join("")
            : `<div class="warn">${t("u_none")}</div>`}
          ${tgt !== null ? `<div class="check f ${fmt || targets[tgt].whole ? "on" : ""}" data-fmt="1"><span class="box">${fmt || targets[tgt].whole ? "✓" : ""}</span>${t("fmt")}</div>` : ""}
          ${(fmt || (tgt !== null && targets[tgt].whole)) ? `<div class="warn">⚠ ${t("fmt_w")}</div><div class="hnrow"><label for="cf">${t("type123")}</label><input id="cf" class="f inp" dir="ltr" maxlength="6" autocomplete="off"></div>` : ""}
          <div class="bottom"><button class="btn go f" data-conn="1" data-docopy="1" ${tgt !== null ? "" : "disabled"}>${t("go_copy")}</button><button class="btn f" data-rescan="1">${t("rescan")}</button><button class="btn f" data-back="copy">${t("back")}</button></div>`);
      } else if (view === "job") {
        draw(`<h1>${esc(msg || t("busy"))}</h1><div data-prog="1">${bar(0)}</div>`);
      } else if (view === "result") {
        draw(`<h1>${esc(msg)}</h1>${errBox()}<div class="bottom"><button class="btn go f" data-home="1">${t("back")}</button></div>`);
      } else if (view === "pw") {
        draw(`<h1>${t("pw_h")}</h1><p>${t("pw_p")}</p>${errBox()}
          ${admins.length ? admins.map((a, i) => `<button class="disk f ${adm === i ? "on" : ""}" data-adm="${i}"><span><b dir="ltr">${esc(a.username)}</b></span><span class="tag">✓</span></button>`).join("") : `<div class="warn">${t("nodb")}</div>`}
          ${adm !== null ? `<div class="hnrow"><label for="np">${t("pw_new")}</label><input id="np" class="f inp" dir="ltr" autocomplete="off"></div>
          <div class="hnrow"><label for="cf">${t("type123")}</label><input id="cf" class="f inp" dir="ltr" maxlength="6" autocomplete="off"></div>` : ""}
          <div class="bottom"><button class="btn danger f" data-conn="1" data-dopw="1" ${adm !== null ? "" : "disabled"}>${t("pw_go")}</button><button class="btn f" data-home="1">${t("back")}</button></div>`);
      } else if (view === "chk") {
        draw(`<h1>${t("chk_h")}</h1><p>${t("chk_p")}</p>${errBox()}${chkOut}
          <div class="bottom"><button class="btn go f" data-smart="1">${t("smart")}</button><button class="btn f" data-fsck="0">${t("fsck")}</button><button class="btn f" data-home="1">${t("back")}</button></div>
          ${fsckDone && fsckDone.code ? `<div class="warn">⚠ ${t("rep_w")}</div><div class="hnrow"><label for="cf">${t("type123")}</label><input id="cf" class="f inp" dir="ltr" maxlength="6" autocomplete="off"></div><div class="bottom"><button class="btn danger f" data-conn="1" data-fsck="1">${t("repair")}</button></div>` : ""}`);
      } else if (view === "boot") {
        draw(`<h1>${t("boot_h")}</h1><p>${t("boot_p")}</p>${errBox()}<div class="hnrow"><label for="cf">${t("type123")}</label><input id="cf" class="f inp" dir="ltr" maxlength="6" autocomplete="off"></div>
          <div class="bottom"><button class="btn danger f" data-conn="1" data-doboot="1">${t("boot_go")}</button><button class="btn f" data-home="1">${t("back")}</button></div>`);
      }
    }
    let chkOut = "", fsckDone = null;
    const infoLine = () => `<div class="muted" dir="auto">HOME ANAB ${esc(inf.version || "?")} · ${esc(inf.installed || "")} · ${t("mounted")}</div>`;
    const cf = () => (document.querySelector("#cf") || {}).value || "";

    h.bind = function () {
      const q = (s, f) => main.querySelectorAll(s).forEach(f);
      q("[data-home]", (b) => b.onclick = home);
      q("[data-l]", (b) => b.onclick = () => { h.setLang(b.dataset.l); render(); });
      q("[data-pw]", (b) => b.onclick = () => api("/api/" + b.dataset.pw, {}));
      q("[data-act]", (b) => b.onclick = () => start(+b.dataset.act));
      q("[data-sys]", (b) => b.onclick = () => mount(b.dataset.sys, h.after));
      q("[data-pick]", (b) => b.onclick = () => { const id = inf.folders[+b.dataset.pick].id; picked.has(id) ? picked.delete(id) : picked.add(id); h.keep(`[data-pick="${b.dataset.pick}"]`); render(); });
      q("[data-next=usb]", (b) => b.onclick = async () => { tgt = null; fmt = false; err = ""; targets = (await api("/api/rescue/usb")).targets || []; view = "usb"; render(); });
      q("[data-tgt]", (b) => b.onclick = () => { tgt = +b.dataset.tgt; fmt = false; h.keep(`[data-tgt="${tgt}"]`); render(); });
      q("[data-fmt]", (b) => b.onclick = () => { fmt = !fmt; h.keep("[data-fmt]"); render(); });
      q("[data-rescan]", (b) => b.onclick = async () => { tgt = null; targets = (await api("/api/rescue/usb")).targets || []; render(); });
      q("[data-back=copy]", (b) => b.onclick = () => { view = "copy"; render(); });
      q("[data-docopy]", (b) => b.onclick = async () => {
        const d = targets[tgt], f = fmt || d.whole;
        const r = await api("/api/rescue/copy", { folders: [...picked], part: d.part, format: f, confirm: cf() });
        if (r.error) { say(r); render(); return; }
        msg = t("copying"); view = "job"; render();
        waitJob((j) => { if (j.error) { say(j); view = "usb"; } else { msg = `${t("done_c")} ${j.result.dest}`; err = ""; view = "result"; } render(); });
      });
      q("[data-adm]", (b) => b.onclick = () => { adm = +b.dataset.adm; h.keep("#np"); render(); });
      q("[data-dopw]", (b) => b.onclick = async () => {
        const np = (document.querySelector("#np") || {}).value || "";
        const r = await api("/api/rescue/password", { id: admins[adm].id, password: np, confirm: cf() });
        if (r.error) { say(r); render(); return; }
        msg = t("pw_ok", r.username); err = ""; view = "result"; render();
      });
      q("[data-smart]", (b) => b.onclick = async () => {
        const r = await api("/api/rescue/smart", {});
        if (r.error) { say(r); render(); return; }
        msg = t("busy"); view = "job"; render();
        waitJob((j) => {
          view = "chk"; err = j.error ? t("err") : "";
          chkOut = (j.result && j.result.disks || []).map((d) => `<div class="card"><b dir="ltr">${esc(d.disk)}</b> · ${t("h_" + d.health)}${d.temp ? ` · ${d.temp}°C` : ""}${d.realloc ? ` · realloc ${d.realloc}` : ""}${d.pending ? ` · pending ${d.pending}` : ""}</div>`).join("");
          render();
        });
      });
      q("[data-fsck]", (b) => b.onclick = async () => {
        const repair = b.dataset.fsck === "1";
        const r = await api("/api/rescue/fsck", { repair, confirm: cf() });
        if (r.error) { say(r); render(); return; }
        msg = t("busy"); view = "job"; render();
        waitJob((j) => {
          view = "chk"; err = j.error ? t("err") : ""; fsckDone = j.result || null;
          chkOut = j.result ? `<div class="card">${t("fs_" + j.result.state)}<div class="log" dir="ltr">${esc(j.result.tail || "")}</div></div>` : "";
          render();
        });
      });
      q("[data-doboot]", (b) => b.onclick = async () => {
        const r = await api("/api/rescue/boot", { confirm: cf() });
        if (r.error) { say(r); render(); return; }
        msg = t("busy"); view = "job"; render();
        waitJob((j) => { if (j.error) { say(j); view = "boot"; } else { msg = t("boot_ok"); err = ""; view = "result"; } render(); });
      });
    };

    function start(i) {
      action = i; err = "";
      ensureSystem(async () => {
        if (i === 0) view = "copy";
        else if (i === 1) { const r = await api("/api/rescue/admins"); if (r.error) { say(r); admins = []; } else admins = r.admins; adm = null; view = "pw"; }
        else if (i === 2) { chkOut = ""; fsckDone = null; view = "chk"; }
        else view = "boot";
        render();
      });
    }
    render();
  };
})();
