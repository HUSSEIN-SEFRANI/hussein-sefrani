"use strict";
// البند 97: تطبيق TV (البث المباشر من قوائم M3U التي يضيفها المدير). التنقل: أسهم/ريموت، يد التحكم، فأرة، لوحة مفاتيح.
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const app = $("#app"), player = $("#player"), video = $("#v");
let data = { lists: [], kid: false }, scr = "home", li = 0, ci = 0, col = "chan", cur = null, hls = null, bnTimer = 0, numBuf = "", numTimer = 0, pvTimer = 0, full = false;
// الصوت: يشارك مستوى التلفاز نفسه (tvvol) لأن الإطار لا يرث مستوى الصفحة الرئيسية
let vol = 0.8, userMute = false, volT = 0;
try { const v = parseFloat(localStorage.getItem("tvvol")); if (v >= 0 && v <= 1) vol = v; } catch { /* */ }
function applyVol() { video.volume = vol; video.muted = userMute || !(full || loudNow); }
let loudNow = false;
function showVol() {
  applyVol();
  try { localStorage.setItem("tvvol", vol); } catch { /* */ }
  const o = $("#vosd"); o.classList.remove("hide");
  $("#vfill").style.width = (userMute ? 0 : Math.round(vol * 100)) + "%";
  $("#vtxt").textContent = userMute ? "🔇 صامت" : (vol === 0 ? "🔈 " : "🔊 ") + Math.round(vol * 100) + "%";
  clearTimeout(volT); volT = setTimeout(() => o.classList.add("hide"), 1800);
}
const volUp = () => { userMute = false; vol = Math.min(1, Math.round((vol + 0.1) * 10) / 10); showVol(); };
const volDown = () => { vol = Math.max(0, Math.round((vol - 0.1) * 10) / 10); showVol(); };
const volMute = () => { userMute = !userMute; showVol(); };
const HOME = [
  { id: "live", t: "البث المباشر", em: "📺", a: "#7c3aed", b: "#4338ca" },
  { id: "series", t: "المسلسلات", em: "🎬", a: "#db2777", b: "#9d174d", soon: 1 },
  { id: "movies", t: "الأفلام", em: "🍿", a: "#ea580c", b: "#b45309", soon: 1 },
  { id: "more", t: "غير ذلك", em: "✨", a: "#0891b2", b: "#0e7490", soon: 1 },
  { id: "settings", t: "الإعدادات", em: "⚙️", a: "#475569", b: "#334155" },
];
const all = () => data.lists.flatMap((l) => l.channels.map((c) => ({ ...c, list: l.name })));
const lastKey = () => { try { return localStorage.getItem("tvch-last"); } catch { return null; } };

async function boot() {
  try { data = await (await fetch("/api/addons/tvch/tv", { credentials: "same-origin" })).json(); } catch { /* */ }
  render();
}

function topBar(title, sub) { return `<div class="top"><img src="/static/img/grape.svg" alt=""><h1>${esc(title)}</h1><small>${esc(sub || "")}</small></div>`; }

function render() {
  if (scr === "home") {
    app.innerHTML = topBar("TV", "HOME ANAB") + `<div class="home">${HOME.map((h, i) => `<div class="tile ${h.soon ? "soon" : ""}" data-i="${i}" style="--a:${h.a};--b:${h.b}"><span class="em">${h.em}</span>${h.t}${h.soon ? "<small>قريباً</small>" : ""}</div>`).join("")}</div><div class="hint">الأسهم للتنقل · موافق للفتح · رجوع للخروج</div>`;
    app.querySelectorAll(".tile").forEach((t, i) => { t.onclick = () => { hi = i; openHome(); }; t.onmouseenter = () => { hi = i; focusHome(); }; });
    focusHome();
  } else if (scr === "live") renderLive();
  else if (scr === "settings") {
    const n = all().length;
    app.innerHTML = topBar("الإعدادات", "TV") + `<div class="empty">${data.kid ? "القنوات التي تراها اختارها لك أحد الوالدين." : `القنوات الظاهرة الآن: <b>${n}</b> في <b>${data.lists.length}</b> قائمة.<br>لإضافة قوائم M3U أو تغيير القنوات: لوحة التحكم ← قنوات TV.`}</div><div class="hint">رجوع للعودة</div>`;
  }
}
let hi = 0;
function focusHome() { app.querySelectorAll(".tile").forEach((t, i) => t.classList.toggle("on", i === hi)); }
function openHome() {
  const h = HOME[hi];
  if (h.soon) { toast("هذا القسم قادم قريباً"); return; }
  scr = h.id; li = 0; ci = 0; col = data.lists.length > 1 ? "list" : "chan"; render();
}
function toast(m) { const d = document.createElement("div"); d.className = "empty"; d.style.cssText = "position:fixed;bottom:60px;left:20%;right:20%;background:#000c;border-radius:20px;padding:14px;font-size:24px;z-index:99"; d.textContent = m; document.body.appendChild(d); setTimeout(() => d.remove(), 1800); }

function renderLive() {
  if (!data.lists.length) { app.innerHTML = topBar("البث المباشر", "TV") + `<div class="empty">لا توجد قنوات بعد.<br>${data.kid ? "اطلب من أحد الوالدين اختيار القنوات." : "أضف قائمة M3U من لوحة التحكم ← قنوات TV."}</div>`; return; }
  const L = data.lists[li], ch = L.channels;
  app.innerHTML = topBar("البث المباشر", `${all().length} قناة`) + `<div class="live-wrap">
    <div class="col" id="cl"><h3>القوائم</h3>${data.lists.map((l, i) => `<div class="item ${i === li ? "sel" : ""}" data-i="${i}"><span class="t">${esc(l.name)}</span><span class="n">${l.channels.length}</span></div>`).join("")}</div>
    <div class="col" id="cc"><h3>القنوات</h3>${ch.map((c, i) => `<div class="item" data-i="${i}"><span class="n">${c.num}</span><span class="t">${esc(c.n)}</span></div>`).join("")}</div>
    <div class="prev"><div class="pbox" id="pbox"><div class="ph">اقف على قناة لتظهر مباشرة</div></div><div class="pinfo"><b id="pn"></b><small id="pl"></small></div></div></div>
    <div class="hint">◀ ▶ بين القائمة والقنوات · ▲ ▼ تنقل · موافق ملء الشاشة · في البث: ▲▼ أو L1/R1 أو عجلة الفأرة لتبديل القناة · أرقام للقفز</div>`;
  document.querySelectorAll("#cl .item").forEach((e) => { e.onclick = () => { li = +e.dataset.i; ci = 0; col = "chan"; renderLive(); }; });
  document.querySelectorAll("#cc .item").forEach((e) => { e.onclick = () => { ci = +e.dataset.i; col = "chan"; focusLive(true); enterFull(); }; e.onmouseenter = () => { ci = +e.dataset.i; col = "chan"; focusLive(false); }; });
  const last = lastKey(); if (last && !ci) { const k = ch.findIndex((c) => c.k === last); if (k > 0) ci = k; }
  focusLive(false);
}
function focusLive(now) {
  if (scr !== "live" || !data.lists.length) return;
  const cl = [...document.querySelectorAll("#cl .item")], cc = [...document.querySelectorAll("#cc .item")];
  cl.forEach((e, i) => e.classList.toggle("on", col === "list" && i === li));
  cc.forEach((e, i) => e.classList.toggle("on", col === "chan" && i === ci));
  const el = (col === "list" ? cl[li] : cc[ci]); if (el) el.scrollIntoView({ block: "nearest" });
  const c = data.lists[li].channels[ci];
  if (c && col === "chan") {
    $("#pn").textContent = c.num + " · " + c.n; $("#pl").textContent = data.lists[li].name;
    clearTimeout(pvTimer); pvTimer = setTimeout(() => play(c, false), now ? 0 : 450);   // معاينة حيّة عند الوقوف على القناة
  }
}

// ---------------------------------------------------------------- التشغيل
function stop() { if (hls) { try { hls.destroy(); } catch { /* */ } hls = null; } video.removeAttribute("src"); try { video.load(); } catch { /* */ } }
function setMsg(t) { const m = $("#msg"); m.textContent = t || ""; m.classList.toggle("hide", !t); }
function play(c, loud) {
  cur = c; try { localStorage.setItem("tvch-last", c.k); } catch { /* */ }
  place();
  stop(); setMsg("جارٍ التحميل…"); loudNow = !!loud; applyVol();
  const fail = (why) => setMsg("تعذّر تشغيل هذه القناة\n" + (why || "") + (full ? "\nجرّب قناة أخرى (▲ ▼)" : ""));
  const direct = () => { video.src = c.src; video.play().catch(() => {}); };
  if (window.Hls && Hls.isSupported() && !/\.(mp4|mp3|aac)(\?|$)/i.test(c.n)) {
    hls = new Hls({ maxBufferLength: 20, liveSyncDurationCount: 3, manifestLoadingTimeOut: 15000 });
    hls.loadSource(c.src); hls.attachMedia(video);
    hls.on(Hls.Events.MANIFEST_PARSED, () => video.play().catch(() => {}));
    hls.on(Hls.Events.ERROR, (_e, d) => {
      if (!d.fatal) return;
      if (d.type === Hls.ErrorTypes.NETWORK_ERROR && d.details === "manifestParsingError") { stop(); direct(); return; }
      if (d.type === Hls.ErrorTypes.MEDIA_ERROR) { try { hls.recoverMediaError(); return; } catch { /* */ } }
      fail(d.type === Hls.ErrorTypes.NETWORK_ERROR ? "تعذّر الاتصال بالبث (تأكد من الإنترنت)" : "صيغة غير مدعومة");
    });
  } else direct();
}
video.addEventListener("playing", () => setMsg(""));
video.addEventListener("error", () => { if (!hls) setMsg("تعذّر تشغيل هذه القناة"); });
function place() {
  const box = $("#pbox");
  if (full) { player.className = "full"; player.style.cssText = ""; }
  else if (box && scr === "live") { const r = box.getBoundingClientRect(); player.className = "pre"; player.style.cssText = `position:fixed;left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px;border-radius:20px;z-index:5`; }
  else { player.className = "hide"; }
}
function enterFull() {
  const c = data.lists[li].channels[ci]; if (!c) return;
  full = true; play(c, true); applyVol(); showBanner();
}
function leaveFull() { full = false; loudNow = false; const c = cur; place(); applyVol(); if (c) { /* تبقى المعاينة */ } }
function chIndex() { const l = data.lists[li].channels; return l.findIndex((c) => cur && c.k === cur.k); }
function step(d) {
  const l = data.lists[li].channels; if (!l.length) return;
  ci = (Math.max(0, chIndex()) + d + l.length) % l.length; col = "chan";
  if (scr === "live") { focusLive(false); }
  play(l[ci], true); applyVol(); showBanner();
  document.querySelectorAll("#cc .item")[ci]?.scrollIntoView({ block: "nearest" });
}
function gotoNum(n) {
  const c = all().find((x) => x.num === n); if (!c) { toast("لا توجد قناة بهذا الرقم"); return; }
  const lj = data.lists.findIndex((l) => l.channels.some((x) => x.k === c.k)); li = lj; ci = data.lists[lj].channels.findIndex((x) => x.k === c.k);
  play(c, true); applyVol(); showBanner(); if (scr === "live") { renderLiveKeepFull(); }
}
function renderLiveKeepFull() { const f = full; renderLive(); full = f; place(); }
function showBanner() {
  if (!cur) return; $("#bnum").textContent = cur.num; $("#bname").textContent = cur.n; $("#blist").textContent = cur.list || data.lists[li].name;
  const b = $("#banner"); b.classList.add("hide"); void b.offsetWidth; b.classList.remove("hide"); clearTimeout(bnTimer); bnTimer = setTimeout(() => b.classList.add("hide"), 4500);
}

// ---------------------------------------------------------------- الإدخال
function exitApp() { window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true, composed: true, _tv: 1 })); }
function back() {
  if (full) { leaveFull(); return true; }
  if (scr !== "home") { clearTimeout(pvTimer); stop(); player.className = "hide"; scr = "home"; render(); return true; }
  return false;
}
function nav(dir) {   // dir: up/down/left/right
  if (full) { if (dir === "up") step(-1); else if (dir === "down") step(1); else if (dir === "left") volDown(); else volUp(); return; }
  if (scr === "home") {
    const n = HOME.length; if (dir === "left") hi = Math.min(n - 1, hi + 1); else if (dir === "right") hi = Math.max(0, hi - 1);
    else if (dir === "down") hi = Math.min(n - 1, hi + 3); else hi = Math.max(0, hi - 3);
    focusHome(); return;
  }
  if (scr !== "live" || !data.lists.length) return;
  if (col === "list") {
    if (dir === "up") li = Math.max(0, li - 1); else if (dir === "down") li = Math.min(data.lists.length - 1, li + 1);
    else if (dir === "left") { col = "chan"; }
    if (dir === "up" || dir === "down") { ci = 0; renderLive(); return; }
    focusLive(false); return;
  }
  const n = data.lists[li].channels.length;
  if (dir === "up") ci = Math.max(0, ci - 1); else if (dir === "down") ci = Math.min(n - 1, ci + 1);
  else if (dir === "right" && data.lists.length > 1) col = "list";
  focusLive(false);
}
function ok() {
  if (scr === "home") return openHome();
  if (full) return showBanner();
  if (scr === "live") { if (col === "list") { col = "chan"; renderLive(); } else enterFull(); }
}
addEventListener("keydown", (e) => {
  if (e._tv || e.isTrusted === false) return;
  const k = e.key; let used = true;
  if (k === "ArrowUp") nav("up"); else if (k === "ArrowDown") nav("down"); else if (k === "ArrowLeft") nav("left"); else if (k === "ArrowRight") nav("right");
  else if (k === "ChannelUp" || k === "PageUp") { if (full) step(-1); else nav("up"); }
  else if (k === "ChannelDown" || k === "PageDown") { if (full) step(1); else nav("down"); }
  else if (k === "AudioVolumeUp" || k === "VolumeUp" || k === "+" || k === "=") volUp();
  else if (k === "AudioVolumeDown" || k === "VolumeDown" || k === "-") volDown();
  else if (k === "AudioVolumeMute" || k === "VolumeMute" || k === "m" || k === "M") volMute();
  else if (k === "Enter" || k === " ") ok();
  else if (/^\d$/.test(k) && (full || scr === "live")) { numBuf += k; const n = $("#num"); n.textContent = numBuf; n.classList.remove("hide"); clearTimeout(numTimer); numTimer = setTimeout(() => { const v = +numBuf; numBuf = ""; n.classList.add("hide"); gotoNum(v); }, 1400); }
  else if (k === "Escape" || k === "Backspace" || k === "BrowserBack" || k === "GoBack") { if (back()) { e.preventDefault(); e.stopImmediatePropagation(); } used = false; }
  else used = false;
  if (used) e.preventDefault();
});
addEventListener("wheel", (e) => { if (full) { step(e.deltaY > 0 ? 1 : -1); e.preventDefault(); } }, { passive: false });
addEventListener("contextmenu", (e) => { if (full) { e.preventDefault(); back(); } });
video.addEventListener("click", () => { if (full) showBanner(); });
addEventListener("mousemove", () => { if (full) { document.body.style.cursor = ""; clearTimeout(window._cur); window._cur = setTimeout(() => (document.body.style.cursor = "none"), 3000); } });
addEventListener("resize", place);

// يد التحكم: الأسهم، السفلي = موافق، الأيمن = رجوع، L1/R1 = تبديل القناة (قاعدة الأزرار بالموقع، البند 52)
const prev = {}, rep = {};
setInterval(() => {
  const pads = (navigator.getGamepads ? [...navigator.getGamepads()] : []).filter(Boolean);
  for (const p of pads) {
    const b = (i) => !!(p.buttons[i] && p.buttons[i].pressed), ax = (i) => p.axes[i] || 0;
    const s = { up: b(12) || ax(1) < -0.6, down: b(13) || ax(1) > 0.6, left: b(14) || ax(0) < -0.6, right: b(15) || ax(0) > 0.6, ok: b(0), back: b(1), l1: b(4), r1: b(5), l2: b(6) || ax(4) > 0.5, r2: b(7) || ax(5) > 0.5, left2: b(2) };
    const o = prev[p.index] || {}, now = performance.now();
    for (const k in s) {
      if (s[k] && (!o[k] || (/up|down|left|right|l2|r2/.test(k) && now - (rep[p.index + k] || 0) > 200 && now - (rep[p.index + k + "s"] || 0) > 450))) {
        if (!o[k]) rep[p.index + k + "s"] = now; rep[p.index + k] = now;
        if (/^(up|down|left|right)$/.test(k)) nav(k); else if (k === "ok") ok();
        else if (k === "l2") volDown(); else if (k === "r2") volUp(); else if (k === "left2") { if (full) volMute(); }
        else if (k === "back") { if (!back()) exitApp(); }
        else if (k === "l1") { if (full) step(-1); } else if (k === "r1") { if (full) step(1); }
      }
    }
    prev[p.index] = s;
  }
}, 60);
boot();
