"use strict";
// البند 153: «الحديث الشريف». لا يُولَّد هنا أي نص: كل ما يُعرض يأتي من data/*.json مع مصدره، وما ينقص يُكتب NA.
// على التلفاز: أسهم/ريموت/قبضة. وعلى الكمبيوتر والهاتف: فأرة ولمس ولوحة مفاتيح. لا حسابات ولا تتبع: الإعدادات في localStorage فقط.
const DORAR = "https://dorar.net/hadith/search?q=";   // رابط بحث فقط (لا نسخ لمحتواه)؛ يُفتح بنقر المستخدم
const NA = "غير متوفر في المصادر";
const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const app = $("#app");
const store = {
  get(k, d) { try { const v = localStorage.getItem("hadith-" + k); return v === null ? d : v; } catch { return d; } },
  set(k, v) { try { localStorage.setItem("hadith-" + k, v); } catch { /* */ } },
};
let fs = +store.get("fs", 26);
function applyLook() {
  document.body.classList.toggle("light", store.get("theme", "dark") === "light");
  document.documentElement.style.setProperty("--fs", fs + "px");
}

// التشكيل بالأحمر: المتصفح يلوّن الحركة بلون حرفها إن لُفّت بوسم، فنرسم طبقتين فوق بعض: السفلى النص الكامل بالأحمر
// (وهي النص الحقيقي القابل للنسخ)، والعليا النص نفسه بلا حركات بلون الخط فتغطي الحروف وتبقى الحركات حمراء. النص لا يتغير.
const TASHKEEL = /[\u064B-\u065F\u0670\u06D6-\u06ED]/g;
const mark = (t) => `<div class="l2">${esc(t)}</div><div class="l1" aria-hidden="true">${esc(t.replace(TASHKEEL, ""))}</div>`;

// تطبيع البحث: يتجاهل التشكيل والتطويل وصور الهمزة (أإآٱ←ا، ؤ←و، ئ←ي، ى←ي، ة←ه)
function norm(s) {
  return String(s).normalize("NFC").replace(/[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]/g, "")
    .replace(/[أإآٱ]/g, "ا").replace(/ؤ/g, "و").replace(/ئ/g, "ي").replace(/ى/g, "ي").replace(/ة/g, "ه").replace(/\s+/g, " ").trim();
}

let meta = null;                 // books.json
const cache = {};                // كتاب ← سجلات
const stack = [];                // شاشات سابقة
let cur = { s: "home" };
const PAGE = 20;

async function getJSON(p) {
  const r = await fetch("data/" + p, { credentials: "same-origin" });
  if (!r.ok) throw new Error(p);
  return r.json();
}
async function book(id) {
  if (!cache[id]) {
    const d = await getJSON(id + ".json");
    cache[id] = d.hadith.filter((h) => h && h.text && h.source && meta.sources[h.source]);   // سجل بلا مصدر موثّق لا يُعرض أبداً
    cache[id].forEach((h) => (h.nt = norm(h.text)));
  }
  return cache[id];
}
const bookOf = (id) => meta.books.find((b) => b.id === id);

function go(s) { stack.push(cur); cur = s; render(); }
function back() { if (!stack.length) return false; cur = stack.pop(); render(); return true; }
function exitApp() { window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true, composed: true, _tv: 1 })); }

const header = (title, extra = "") => `<div class="top"><h1>${esc(title)}</h1>${extra}
  <button class="btn" data-a="fsm" aria-label="تصغير الخط">أ−</button><button class="btn" data-a="fsp" aria-label="تكبير الخط">أ+</button>
  <button class="btn" data-a="theme">🌓</button></div>`;
const NOTE = `<div class="note">⚠️ تطبيق تعليمي ولا يغني عن أهل العلم. النصوص من ملفات بيانات موثّقة المصدر، وما لا يوجد فيها نكتب فيه «${NA}».</div>`;

async function render() {
  applyLook();
  const c = cur;
  if (!meta) { app.innerHTML = '<p class="muted">جارٍ التحميل…</p>'; try { meta = await getJSON("books.json"); } catch { app.innerHTML = `<p>تعذّر تحميل بيانات الكتب.</p>`; return; } }
  if (c.s === "home") {
    app.innerHTML = header("الحديث الشريف") + NOTE +
      `<input class="q" id="q" placeholder="ابحث في الأحاديث (بلا تشكيل)…" value="${esc(c.q || "")}">
       <div class="tiles">${meta.books.map((b) => `<button class="tile" data-book="${esc(b.id)}">${esc(b.name)}<small>${b.in_sample} حديثاً في العيّنة</small></button>`).join("")}</div>
       <p class="muted">هذه نسخة أولى على عيّنة صغيرة: أول ${meta.books[0].in_sample} حديثاً بحسب التسلسل في المصدر من كل كتاب. الأبواب والأسانيد المفصّلة والأحكام: ${NA}.</p>`;
    $("#q").onkeyup = (e) => { if (e.key === "Enter") { const q = e.target.value.trim(); if (q) go({ s: "search", q }); } };
  } else if (c.s === "book") {
    const b = bookOf(c.id), all = await book(c.id), off = c.off || 0, part = all.slice(off, off + PAGE);
    app.innerHTML = header(b.name) +
      `<p class="muted">الأبواب: ${NA}. الرقم تسلسلي في المصدر (${esc(meta.sources[b.source].name)}) وقد لا يطابق ترقيم الطبعات.</p>
       <div class="row"><input class="q" id="go" type="number" min="1" placeholder="اذهب إلى رقم…" style="max-width:220px"><button class="btn" data-a="go">اذهب</button><span class="muted" id="gomsg"></span></div>
       <div class="row" aria-label="فهرس الأرقام">${ranges(all).map((r) => `<button class="btn${r.off === off ? " on" : ""}" data-off="${r.off}">${r.a}–${r.b}</button>`).join("")}</div>
       <div class="list">${part.map((h) => row(h)).join("")}</div>
       <div class="row">${off > 0 ? '<button class="btn" data-a="prev">السابق</button>' : ""}${off + PAGE < all.length ? '<button class="btn" data-a="next">التالي</button>' : ""}</div>`;
    bindRows();
    for (const el of app.querySelectorAll("[data-off]")) el.onclick = () => { cur = { ...c, off: +el.dataset.off }; render(); };
    const goNum = () => {
      const n = parseInt($("#go").value, 10), h = all.find((x) => x.n === n);
      if (h) go({ s: "hadith", book: c.id, id: h.id });
      else $("#gomsg").textContent = n ? `الحديث ${n}: غير متوفر في العيّنة (الأرقام المتوفرة ${all[0].n}–${all[all.length - 1].n}).` : "اكتب رقماً.";
    };
    $("[data-a=go]").onclick = goNum;
    $("#go").onkeyup = (e) => { if (e.key === "Enter") goNum(); };
    $("[data-a=prev]") && ($("[data-a=prev]").onclick = () => { cur = { ...c, off: off - PAGE }; render(); });
    $("[data-a=next]") && ($("[data-a=next]").onclick = () => { cur = { ...c, off: off + PAGE }; render(); });
  } else if (c.s === "search") {
    const nq = norm(c.q);
    let hits = [];
    for (const b of meta.books) for (const h of await book(b.id)) if (nq && h.nt.includes(nq)) hits.push({ h, b });
    app.innerHTML = header("نتائج البحث") + `<p class="muted">«${esc(c.q)}»: ${hits.length} نتيجة ضمن العيّنة المتوفرة فقط (ليست كل الكتب).${hits.length ? "" : " لم نجده في قاعدتنا."}</p>
      <div class="list">${hits.slice(0, 40).map(({ h, b }) => row(h, b.name)).join("")}</div>`;
    bindRows();
  } else if (c.s === "hadith") {
    const b = bookOf(c.book), all = await book(c.book), i = all.findIndex((x) => x.id === c.id), h = all[i], src = meta.sources[h.source];
    app.innerHTML = header(b.name) + NOTE +
      `<div class="hd" id="hd">${mark(h.text)}</div>
       <div class="meta"><b>الكتاب</b><span>${esc(b.name)}</span><b>الرقم في المصدر</b><span>${h.n}</span>
         <b>الباب</b><span>${NA}</span><b>الإسناد المفصّل</b><span>${NA} (النص أعلاه كما ورد في المصدر بسنده ومتنه)</span>
         <b>الحكم</b><span>${NA}</span>
         <b>المصدر</b><span>${esc(src.name)} · ${esc(src.license)} · التزام ${esc(src.commit.slice(0, 7))}</span></div>
       <p class="muted">${esc(src.note)}</p>
       <div class="row"><input class="q" id="dq" value="${esc(h.text.split(" ").slice(-10).join(" "))}" style="flex:1;min-width:260px" aria-label="عبارة البحث في الدرر السنية">
         <a class="btn" id="dorar" target="_blank" rel="noopener noreferrer">🔎 ابحث في الدرر السنية</a></div>
       <p class="muted">يفتح موقع الدرر السنية في صفحة جديدة ويحتاج اتصالاً بالإنترنت، ولا يُرسَل إليه شيء إلا العبارة أعلاه حين تضغط. عدّلها لتطابق متن الحديث. الأحكام تُقرأ هناك من أصحابها، ولا ننسخها. تنبيه: صيغة رابط البحث لم نتحقق منها بعد؛ إن لم تفتح نتائج فابحث يدوياً في الموقع.</p>
       <div class="row">${i > 0 ? '<button class="btn" data-a="p">السابق</button>' : ""}${i < all.length - 1 ? '<button class="btn" data-a="n">التالي</button>' : ""}</div>`;
    const dl = $("#dorar"), dq = $("#dq");
    const setLink = () => { dl.href = DORAR + encodeURIComponent(dq.value.trim()); };
    dq.oninput = setLink; setLink();
    $("[data-a=p]") && ($("[data-a=p]").onclick = () => { cur = { ...c, id: all[i - 1].id }; render(); });
    $("[data-a=n]") && ($("[data-a=n]").onclick = () => { cur = { ...c, id: all[i + 1].id }; render(); });
  }
  bindTop();
  for (const el of app.querySelectorAll("[data-book]")) el.onclick = () => go({ s: "book", id: el.dataset.book });
  const f = app.querySelector(".tile") || app.querySelector(".item") || app.querySelector("input") || app.querySelector(".btn"); if (f) f.focus({ preventScroll: true });
}
// فهرس الأرقام: نطاقات من الأرقام الموجودة فعلاً في العيّنة (لا أرقام غير متوفرة)
function ranges(all) {
  const out = [];
  for (let i = 0; i < all.length; i += PAGE) out.push({ off: i, a: all[i].n, b: all[Math.min(i + PAGE, all.length) - 1].n });
  return out;
}
function row(h, bname) {
  const t = h.text.length > 90 ? h.text.slice(0, 90) + "…" : h.text;
  return `<button class="item" data-h="${esc(h.id)}" data-bk="${esc(h.id.split("-")[0])}"><span class="n">${h.n}</span><span class="t">${bname ? esc(bname) + " · " : ""}${esc(t)}</span></button>`;
}
function bindRows() { for (const el of app.querySelectorAll("[data-h]")) el.onclick = () => go({ s: "hadith", book: el.dataset.bk, id: el.dataset.h }); }
function bindTop() {
  for (const el of app.querySelectorAll("[data-a]")) {
    const a = el.dataset.a;
    if (a === "fsp") el.onclick = () => { fs = Math.min(56, fs + 4); store.set("fs", fs); applyLook(); };
    else if (a === "fsm") el.onclick = () => { fs = Math.max(18, fs - 4); store.set("fs", fs); applyLook(); };
    else if (a === "theme") el.onclick = () => { store.set("theme", store.get("theme", "dark") === "light" ? "dark" : "light"); applyLook(); };
  }
}

// التنقل بالأسهم بين العناصر القابلة للتركيز (أقرب عنصر في الاتجاه)
function nav(dir) {
  const els = [...app.querySelectorAll("button,input")].filter((e) => e.offsetParent), a = document.activeElement;
  if (!a || !els.includes(a)) { if (els[0]) els[0].focus(); return; }
  const r = a.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
  let best = null, bd = 1e9;
  for (const e of els) {
    if (e === a) continue;
    const q = e.getBoundingClientRect(), x = q.left + q.width / 2, y = q.top + q.height / 2, dx = x - cx, dy = y - cy;
    const ok = dir === "up" ? dy < -4 : dir === "down" ? dy > 4 : dir === "left" ? dx < -4 : dx > 4;
    if (!ok) continue;
    const d = (dir === "up" || dir === "down") ? Math.abs(dy) + Math.abs(dx) * 0.3 : Math.abs(dx) + Math.abs(dy) * 0.6;
    if (d < bd) { bd = d; best = e; }
  }
  if (best) { best.focus(); best.scrollIntoView({ block: "nearest" }); }
}
addEventListener("keydown", (e) => {
  if (e._tv || e.isTrusted === false) return;
  const k = e.key, typing = document.activeElement && document.activeElement.tagName === "INPUT";
  if (k === "ArrowUp") { nav("up"); e.preventDefault(); }
  else if (k === "ArrowDown") { nav("down"); e.preventDefault(); }
  else if ((k === "ArrowLeft" || k === "ArrowRight") && !typing) { nav(k === "ArrowLeft" ? "left" : "right"); e.preventDefault(); }
  else if (k === "Escape" || k === "BrowserBack" || k === "GoBack" || (k === "Backspace" && !typing)) { if (back()) { e.preventDefault(); e.stopImmediatePropagation(); } }
});
// يد التحكم (قاعدة الأزرار بالموقع): الأسهم، السفلي = موافق، الأيمن = رجوع
const prev = {};
setInterval(() => {
  for (const p of (navigator.getGamepads ? [...navigator.getGamepads()] : []).filter(Boolean)) {
    const b = (i) => !!(p.buttons[i] && p.buttons[i].pressed), ax = (i) => p.axes[i] || 0;
    const s = { up: b(12) || ax(1) < -0.6, down: b(13) || ax(1) > 0.6, left: b(14) || ax(0) < -0.6, right: b(15) || ax(0) > 0.6, ok: b(0), back: b(1) };
    const o = prev[p.index] || {};
    for (const k in s) if (s[k] && !o[k]) {
      if (k === "ok") { const a = document.activeElement; if (a && a.click) a.click(); }
      else if (k === "back") { if (!back()) exitApp(); }
      else nav(k);
    }
    prev[p.index] = s;
  }
}, 90);
render();
