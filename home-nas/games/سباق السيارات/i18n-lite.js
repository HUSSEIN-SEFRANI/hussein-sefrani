// i18n-lite.js — الترجمة التلقائية وحدها (البند 136) للتطبيقات التي لا تحمّل kit.js (مثل «سباق السيارات»). نفس منطق kit.js:
// لغة الشخص (?lang= ثم صفحة التلفاز الأم ثم لغة اللوحة)، وقاموس I18N.strings({en:{},fr:{}}) مفتاحه النص العربي،
// ويترجم عقد النص وخصائص placeholder/title/aria-label/alt ونصوص Canvas. بلا data-i18n في وسم html تبقى العربية.
(() => {
  "use strict";
  const LANGS = ["ar", "en", "fr"], I = (window.I18N = {}), D = { ar: {}, en: {}, fr: {} };
  const AR = /[\u0600-\u06FF]/;
  I.lang = (() => {
    const ok = (l) => { l = String(l || "").toLowerCase().slice(0, 2); return LANGS.includes(l) ? l : null; };
    let l = null;
    try { l = ok(new URLSearchParams(location.search).get("lang")); } catch {}
    try { if (!l && window.parent !== window) l = ok(window.parent.FORCE_LANG); } catch {}
    try { if (!l) l = ok(localStorage.getItem("lang")); } catch {}
    if (!document.documentElement.hasAttribute("data-i18n")) return "ar";
    return l || "ar";
  })();
  I.dir = I.lang === "ar" ? "rtl" : "ltr";
  try { if (document.documentElement.hasAttribute("data-i18n")) { document.documentElement.lang = I.lang; document.documentElement.dir = I.dir; } } catch {}
  let PAT = null;
  const pats = () => {
    if (PAT) return PAT;
    PAT = [];
    for (const k of Object.keys(D[I.lang] || {})) if (/\{\w+\}/.test(k) && typeof D[I.lang][k] === "string") {
      const names = []; const re = k.split(/(\{\w+\})/).map((p) => { const m = /^\{(\w+)\}$/.exec(p); if (m) { names.push(m[1]); return /^num/.test(m[1]) ? "(\\d+(?:[.,]\\d+)?)" : "([\\s\\S]+?)"; } return p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\s+/g, "\\s+"); }).join("");
      PAT.push({ re: new RegExp("^" + re + "$"), names, to: D[I.lang][k], lit: k.replace(/\{\w+\}/g, "").length });
    }
    PAT.sort((a, b) => b.lit - a.lit);
    return PAT;
  };
  const hit = (t) => {
    const v = D[I.lang][t];
    if (typeof v === "string") return v;
    for (const p of pats()) { const m = p.re.exec(t); if (m) return p.to.replace(/\{(\w+)\}/g, (x, n) => { const i = p.names.indexOf(n); return i < 0 ? x : I.tr(m[i + 1]); }); }
    return null;
  };
  // نص بلا مطابقة كاملة: نجرّب بعد نزع الرموز والأرقام حول الجزء العربي (🔬 العالِم · 5 {·} الملعب)
  const one = (t) => {
    const r = hit(t); if (r !== null) return r;
    const cm = (x) => x.replace(/،/g, ",");
    const m = /^([^\u0600-\u06FF]|[\u060C\u061B])*/.exec(t), lead = m ? m[0] : "", rest = t.slice(lead.length);
    const m2 = /^([\s\S]*[\u0600-\u060B\u060D-\u061A\u061C-\u06FF])([^\u0600-\u06FF]|[\u060C\u061B])*$/.exec(rest), core = m2 ? m2[1] : rest, trail = rest.slice(core.length);
    if (rest.length > 1 && lead) { const c = hit(rest); if (c !== null) return cm(lead) + c; }
    if (core.length > 1 && trail) { const c = hit(lead ? rest.slice(0, core.length) : core); if (c !== null) return cm(lead) + c + cm(trail); }
    if (core.length > 1 && (lead || trail)) { const c = hit(core); if (c !== null) return cm(lead) + c + cm(trail); }
    return null;
  };
  // نص بلا مطابقة كاملة: جمل متتابعة ثم قوائم بفواصل عربية (، أو ·)، وكل جزء يُترجم بالطريقة نفسها
  const full = (t) => {
    let r = one(t); if (r !== null) return r;
    const each = (items, sep) => { let any = false; const out = items.map((q) => { const y = full(q); if (y === null) return q; any = true; return y; }); return any ? out.join(sep) : null; };
    const parts = t.split(/(?<=[.!؟?])\s+/);
    if (parts.length > 1) { r = each(parts, " "); if (r !== null) return r; }
    for (const [re, sep] of [[/\s*،\s*/, ", "], [/\s*·\s*/, " · "]]) {
      const items = t.split(re);
      if (items.length > 1) { r = each(items, sep); if (r !== null) return r; }
    }
    return null;
  };
  const lookup = (s) => {
    const r = full(s.trim().replace(/\s+/g, " "));
    return r === null ? s : s.replace(s.trim(), () => r);
  };
  const lat = (s) => s.replace(/[٠-٩]/g, (d) => d.charCodeAt(0) - 1632).replace(/٫/g, ".");
  I.tr = (s) => {
    if (I.lang === "ar" || typeof s !== "string" || !AR.test(s)) return s;
    if (s.trim() === "و" && s !== s.trim() && typeof D[I.lang]["و"] === "string") return s.replace("و", D[I.lang]["و"]);
    if (s.trim().length < 2) return /^[٠-٩]$/.test(s.trim()) ? lat(s) : s.trim() === "؟" ? s.replace("؟", "?") : s;
    const r = lookup(s);
    if (r !== s) return r;
    return /[٠-٩٫]/.test(s) ? lookup(lat(s)) : s;
  };
  const ATTRS = ["placeholder", "title", "aria-label", "alt"];
  const fixNode = (n) => {
    if (n.nodeType === 3) { const v = n.nodeValue; if (v && AR.test(v)) { const r = I.tr(v); if (r !== v) n.nodeValue = r; } return; }
    if (n.nodeType !== 1 || /^(SCRIPT|STYLE|TEXTAREA)$/.test(n.tagName)) return;
    for (const a of ATTRS) if (n.hasAttribute && n.hasAttribute(a)) { const v = n.getAttribute(a); if (AR.test(v)) { const r = I.tr(v); if (r !== v) n.setAttribute(a, r); } }
    for (let c = n.firstChild; c; c = c.nextSibling) fixNode(c);
  };
  I.retranslate = () => { try { if (document.body) fixNode(document.body); } catch {} };
  I.strings = (d) => { for (const l of LANGS) if (d && d[l]) Object.assign(D[l], d[l]); PAT = null; if (I.lang !== "ar") I.retranslate(); };
  if (I.lang !== "ar") {
    try {
      const P = window.CanvasRenderingContext2D && window.CanvasRenderingContext2D.prototype;
      if (P) for (const f of ["fillText", "strokeText", "measureText"]) { const o = P[f]; if (o) P[f] = function (t, ...r) { return o.call(this, I.tr(String(t)), ...r); }; }
    } catch {}
    try {
      const go = () => { I.retranslate(); new MutationObserver((ms) => { for (const m of ms) { if (m.type === "attributes" || m.type === "characterData") fixNode(m.target); else m.addedNodes.forEach(fixNode); } })
        .observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS }); };
      if (document.body) go(); else document.addEventListener("DOMContentLoaded", go);
    } catch {}
  }
})();
