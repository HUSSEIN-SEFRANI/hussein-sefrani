// المفجّرون — لاعبان يضعان القنابل والألغام ويفجّر كل منهما الآخر (ضد بعض)، أو يتعاونان ضد وحوش مضحكة (معاً)،
// أو لاعب واحد ضد الكمبيوتر. ست خرائط، وفي كل خريطة أسلحة وخطر جديد. أول من يفجّر خصمه 3 مرات يفوز بالمرحلة،
// والتفجير يعيد الخصم فوراً. الأزرار بالموقع: السفلي قنبلة، الأيسر/العلوي سلاح خاص، الأيمن استراحة.
// اللاعب 1: الأسهم + Enter + Shift الأيمن. اللاعب 2: W A S D + المسافة + Q.
(() => {
  "use strict";
  const GAME = "المفجّرون";
  const A = window.BMART;
  const save = K.store("bombers", { wins: [0, 0], cpu: { easy: 0, mid: 0, hard: 0 }, coop: 0 });
  const COLS = 15, ROWS = 11, T = 60, OX = 190, OY = 34, W = 1280, H = 720;
  const DIRV = [[1, 0], [0, 1], [-1, 0], [0, -1]]; // يمين، أسفل، يسار، أعلى
  const KEYDIR = { u: [0, -1], d: [0, 1], l: [-1, 0], r: [1, 0] };
  const rnd = (a, b) => a + Math.random() * (b - a);
  const ri = (a, b) => Math.floor(rnd(a, b + 1));
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const pick = (a) => a[(Math.random() * a.length) | 0];
  const inb = (c, r) => c >= 0 && r >= 0 && c < COLS && r < ROWS;
  const FONT = '"Baloo", "Noto Sans Arabic", Tahoma, sans-serif', EMO = '"Noto Color Emoji", "Apple Color Emoji", sans-serif';

  // ---------------------------------------------------------------- الأسلحة والمراحل
  const WP = {
    mega: { name: "القنبلة الكبيرة", ammo: 3, fuse: 2.5, more: 2, desc: "انفجارها أوسع بكثير" },
    mine: { name: "اللغم", ammo: 3, desc: "خفيّ: يفجّر من يدوس عليه" },
    ice: { name: "قنبلة الثلج", ammo: 3, fuse: 2.2, range: 3, desc: "تجمّد من تصيبه ثانيتين" },
    cluster: { name: "قنبلة العنقود", ammo: 2, fuse: 2.4, range: 2, desc: "تنفجر ثم تنثر قنابل صغيرة" },
    banana: { name: "قشرة الموز", ammo: 3, desc: "من يدوسها ينزلق ويدور" },
    dizzy: { name: "قنبلة الدوار", ammo: 3, fuse: 2.2, range: 3, desc: "تعكس أزرار من تصيبه" },
  };
  const UNLOCK = [["mega"], ["mine"], ["ice"], ["cluster"], ["banana", "dizzy"], []];
  const STAGES = [
    { name: "حديقة الألعاب", emo: "🌳", layout: "classic", sky: ["#7dd3fc", "#e0f2fe"], floor: ["#86efac", "#6ee7a0"], wall: ["#6b7280", "#9ca3af"], brick: ["#f59e0b", "#b45309"], brickP: 0.62, deco: "cloud" },
    { name: "صحراء الكنز", emo: "🏜️", layout: "blocks", sky: ["#fdba74", "#fef3c7"], floor: ["#fde68a", "#fcd34d"], wall: ["#a16207", "#ca8a04"], brick: ["#ea580c", "#9a3412"], brickP: 0.6, deco: "sun" },
    { name: "قطب الثلج", emo: "🧊", layout: "classic", ice: true, sky: ["#bae6fd", "#f0f9ff"], floor: ["#e0f2fe", "#cfeafe"], wall: ["#64748b", "#94a3b8"], brick: ["#60a5fa", "#1d4ed8"], brickP: 0.58, deco: "snow" },
    { name: "بركان الحمم", emo: "🌋", layout: "lava", sky: ["#7f1d1d", "#f97316"], floor: ["#57534e", "#4a4540"], wall: ["#292524", "#57534e"], brick: ["#b45309", "#78350f"], brickP: 0.6, deco: "ember" },
    { name: "ملاهي الحلوى", emo: "🎡", layout: "candy", sky: ["#f9a8d4", "#fdf2f8"], floor: ["#fbcfe8", "#f9a8d4"], wall: ["#a855f7", "#c084fc"], brick: ["#fb7185", "#be123c"], brickP: 0.6, deco: "cloud" },
    { name: "قاعدة الفضاء", emo: "🚀", layout: "space", sky: ["#1e1b4b", "#4338ca"], floor: ["#334155", "#2b3647"], wall: ["#0f172a", "#475569"], brick: ["#22d3ee", "#0e7490"], brickP: 0.6, deco: "star" },
  ];
  const BOMB_FUSE = { normal: 2.2, mega: 2.5, ice: 2.2, dizzy: 2.2, cluster: 2.4, mini: 0.9 };
  const LV = {
    easy: { name: "سهل", emo: "🐣", think: 0.34, err: 0.22, aggr: 0.45, esc: 1.7 },
    mid: { name: "متوسط", emo: "🦊", think: 0.2, err: 0.08, aggr: 0.7, esc: 2.2 },
    hard: { name: "صعب", emo: "🦁", think: 0.12, err: 0.02, aggr: 0.95, esc: 2.6 },
  };
  const unlocked = (si, all) => (all ? Object.keys(WP) : UNLOCK.slice(0, si + 1).flat());
  const SPAWNS = { vs: [[0, 0], [COLS - 1, ROWS - 1]], coop: [[0, 0], [0, ROWS - 1]] };
  const PORTAL = [7, 4];
  const FUNNY = ["بوووم! 💥", "طار في الهواء! 🚀", "احترقت الفطيرة! 🥧", "آخ! 😵", "يا للهول! 🙈", "قفزة عالية! 🦘"];

  // ---------------------------------------------------------------- القوائم
  function homeScreen() {
    K.begin();
    const pads = K.pads().length;
    K.paint(`
      <div class="title"><canvas class="hero" width="400" height="200"></canvas><div><h1>${GAME}</h1><div class="sub">ضع القنابل والألغام وفجّر خصمك قبل أن يفجّرك!</div></div></div>
      <div class="modes">
        <button class="mode f" style="background:linear-gradient(135deg,#3b82f6,#f97316)" ${K.act("vs", () => K.show(charScreen, "vs"))}>
          <span class="big emo">💥</span><b>ضد بعض</b><small>لاعبان · أول من يفجّر 3 مرات</small></button>
        <button class="mode f" style="background:linear-gradient(135deg,#22c55e,#0ea5e9)" ${K.act("coop", () => K.show(charScreen, "coop"))}>
          <span class="big emo">🤝</span><b>معاً ضد الوحوش</b><small>فريق واحد · افتحا البوابة</small></button>
        <button class="mode f" style="background:linear-gradient(135deg,#a855f7,#ec4899)" ${K.act("cpu", () => K.show(levelScreen))}>
          <span class="big emo">🤖</span><b>ضد الكمبيوتر</b><small>لاعب واحد · ٣ مستويات</small></button>
      </div>
      <div class="mini" style="display:flex;gap:2vw;margin-top:2vh">
        <span class="pill">🏆 ${save.wins[0]} : ${save.wins[1]}</span>
        <span class="pill">🤝 أفضل مرحلة: ${save.coop}</span>
        <span class="pill">🎮 ${pads ? `${pads} يد تحكم متصلة` : "لا توجد يد تحكم"}</span>
      </div>
      <div class="legend">🎁 فجّر الجدران لتجد الهدايا: قنابل وسرعة وأسلحة وأحياناً مقلب! · 6 خرائط لكل واحدة سلاح وخطر جديد</div>
      ${K.HELP}`, "vs");
    const c = K.app.querySelector(".hero"), x = c.getContext("2d");
    let raf = 0;
    const loop = (t) => {
      x.clearRect(0, 0, 400, 200);
      A.drawChar(x, A.CHARS[4], 90, 118, 110, { t, walk: t / 90, fx: 1 });
      A.drawBomb(x, "normal", 200, 135, 100, t, 0.5);
      A.drawChar(x, A.CHARS[0], 310, 118, 110, { t, happy: true, fx: -1 });
      const k = (t / 700) % 1;
      x.globalAlpha = 1 - k; x.fillStyle = "#f97316"; x.beginPath(); x.arc(200, 135, 20 + k * 60, 0, 7); x.fill(); x.globalAlpha = 1;
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    K.mode = { stop: () => cancelAnimationFrame(raf) };
  }

  function levelScreen() {
    K.begin();
    const card = (k, bg) => `<button class="mode f" style="background:${bg}" ${K.act(k, () => K.show(charScreen, "cpu", k))}>
      <span class="big emo">${LV[k].emo}</span><b>${LV[k].name}</b><small>فزت ${save.cpu[k]} مرة</small></button>`;
    K.paint(`
      <div class="top">${K.backBtn()}<h2>🤖 ضد الكمبيوتر: اختر المستوى</h2><span></span></div>
      <div class="modes">
        ${card("easy", "linear-gradient(135deg,#22c55e,#84cc16)")}
        ${card("mid", "linear-gradient(135deg,#f59e0b,#f97316)")}
        ${card("hard", "linear-gradient(135deg,#ef4444,#a855f7)")}
      </div>
      <div class="legend">الكمبيوتر يهرب من قنابله ويجمع الهدايا ويضع لك الفخاخ، والأصعب أسرع تفكيراً وأقل أخطاءً.</div>
      ${K.HELP}`, "mid");
  }

  // اختيار الشخصية: لكل لاعب مؤشره بيده (اللاعب 1 الأسهم/اليد الأولى، اللاعب 2 WASD/اليد الثانية)
  function charScreen(mode, lvl) {
    K.begin();
    const two = mode !== "cpu";
    const N = A.CHARS.length;
    K.paint(`
      <div class="chooser">
        <div class="top">${K.backBtn()}<h2>${two ? "اختر شخصيتك" : "اختر شخصيتك للعب ضد الكمبيوتر"}</h2><span></span></div>
        <div class="chars">${A.CHARS.map((ch, i) => `<div class="chc" data-i="${i}"><span class="tag t1">1</span><span class="tag t2">2</span><canvas width="200" height="200"></canvas>${ch.name}</div>`).join("")}</div>
        <div class="pickhelp">${two
          ? "🔵 اللاعب 1: الأسهم + <b>Enter</b> (أو يد التحكم) &nbsp;·&nbsp; 🟠 اللاعب 2: <b>W A S D</b> + <b>المسافة</b> (أو اليد الثانية)<br>اضغطا زر التأكيد معاً ليبدأ اللعب · الزر الأيمن للتراجع"
          : "الأسهم أو <b>W A S D</b> للتنقل · <b>Enter</b> أو <b>المسافة</b> للتأكيد · الزر الأيمن للتراجع"}</div>
      </div>`, "back");
    const cards = [...K.app.querySelectorAll(".chc")];
    const cur = [0, 3], ready = [false, !two];
    const nameOf = (i) => A.CHARS[i].name;
    if (!two) cur[1] = -1;
    const mark = () => cards.forEach((el, i) => {
      el.classList.toggle("p1", cur[0] === i); el.classList.toggle("p2", two && cur[1] === i);
      el.classList.toggle("r1", ready[0] && cur[0] === i); el.classList.toggle("r2", two && ready[1] && cur[1] === i);
    });
    let raf = 0;
    const paint = (t) => {
      cards.forEach((el, i) => {
        const cv = el.querySelector("canvas"), x = cv.getContext("2d"), sel = cur[0] === i || (two && cur[1] === i);
        x.clearRect(0, 0, 200, 200);
        A.drawChar(x, A.CHARS[i], 100, 108, 150, { t, walk: sel ? t / 80 : 0, happy: sel && (ready[0] && cur[0] === i || ready[1] && cur[1] === i), fx: sel ? Math.sin(t / 500) : 0 });
      });
      raf = requestAnimationFrame(paint);
    };
    raf = requestAnimationFrame(paint);
    mark();
    const shake = (i) => { const el = cards[i]; if (!el) return; el.classList.remove("shake"); void el.offsetWidth; el.classList.add("shake"); K.sfx.bad(); };
    const move = (p, dx, dy) => {
      if (ready[p]) return;
      let i = cur[p], c = i % 3, r = (i / 3) | 0;
      c = (c + dx + 3) % 3; r = clamp(r + dy, 0, 1);
      cur[p] = r * 3 + c; K.tone(500, 0.04, "sine", 0.05); mark();
    };
    const confirm = (p) => {
      K.audioCtx();
      if (ready[p]) return;
      const o = 1 - p;
      if (two && ready[o] && cur[o] === cur[p]) { shake(cur[p]); return; }
      ready[p] = true; K.sfx.pop(); mark();
      if (ready[0] && ready[1]) {
        const ch = two ? [cur[0], cur[1]] : [cur[0], pick(K.range(0, N).filter((k) => k !== cur[0]))];
        K.later(() => K.show(playScreen, { mode, lvl, ch }), 350);
      }
    };
    const cancel = (p) => { if (ready[p]) { ready[p] = false; mark(); } else if (!ready[0] && !ready[1]) K.back(); else if (two) { ready[1 - p] = ready[1 - p] && false; mark(); } };
    const MAP = [{ ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }, { KeyA: [-1, 0], KeyD: [1, 0], KeyW: [0, -1], KeyS: [0, 1] }];
    const padPrev = [{}, {}], padNext = [0, 0];
    K.mode = {
      key(e) {
        if (e.key === "Backspace") { cancel(0); return true; }
        const code = e.code || e.key;
        for (let p = 0; p < (two ? 2 : 1); p++) {
          const maps = !two ? [MAP[0], MAP[1]] : [MAP[p]];
          for (const m of maps) if (m[code]) { move(p, m[code][0], m[code][1]); return true; }
          if (p === 0 && !two && ["Enter", "NumpadEnter", "Space"].includes(code)) { confirm(0); return true; }
          if (two && p === 0 && ["Enter", "NumpadEnter", "Numpad0"].includes(code)) { confirm(0); return true; }
          if (two && p === 1 && code === "Space") { confirm(1); return true; }
        }
        return false;
      },
      poll(pads, ts) {
        pads.slice(0, two ? 2 : 1).forEach((pd, p) => {
          const b = (n) => !!(pd.buttons[n] && pd.buttons[n].pressed), prev = padPrev[p], edge = (n) => b(n) && !prev[n];
          const ax = pd.axes[0] || 0, ay = pd.axes[1] || 0;
          const dx = b(14) || ax < -0.5 ? -1 : b(15) || ax > 0.5 ? 1 : 0, dy = b(12) || ay < -0.5 ? -1 : b(13) || ay > 0.5 ? 1 : 0;
          if ((dx || dy) && ts > padNext[p]) { move(p, dx, dy); padNext[p] = ts + 230; } else if (!dx && !dy) padNext[p] = 0;
          if (edge(0)) confirm(p);
          if (edge(1)) cancel(p);
          pd.buttons.forEach((_, n) => (prev[n] = b(n)));
        });
        return true;
      },
      stop: () => cancelAnimationFrame(raf),
    };
  }

  // ---------------------------------------------------------------- اللعب
  function playScreen(o) {
    K.begin();
    K.paint(`<canvas class="bm"></canvas>`);
    const cv = K.app.querySelector("canvas"), g = cv.getContext("2d");
    const COOP = o.mode === "coop", CPU = o.mode === "cpu";
    const wins = [0, 0];
    let dpr = 1, sc = 1, ox = 0, oy = 0, raf = 0, last = performance.now(), tms = 0, paused = false, stageNo = 0, G = null, dead = false, frozenSim = false;
    const fit = () => {
      dpr = Math.min(2, devicePixelRatio || 1);
      cv.width = Math.round(innerWidth * dpr); cv.height = Math.round(innerHeight * dpr);
      sc = Math.min(innerWidth / W, innerHeight / H); ox = (innerWidth - W * sc) / 2; oy = (innerHeight - H * sc) / 2;
    };
    fit();

    // ------------------------------------------------ بناء الخريطة
    function buildGrid(si, spawns) {
      const S = STAGES[si], L = S.layout, gr = [], fl = [];
      for (let r = 0; r < ROWS; r++) { gr.push([]); fl.push([]); for (let c = 0; c < COLS; c++) { gr[r].push(0); fl[r].push(null); } }
      const lavaZone = (c, r) => c >= 5 && c <= 9 && r >= 3 && r <= 7;
      for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
        let wall = false;
        if (L === "blocks") wall = r % 4 >= 1 && r % 4 <= 2 && c % 4 >= 1 && c % 4 <= 2 && r < ROWS - 1 && c < COLS - 1;
        else wall = r % 2 === 1 && c % 2 === 1;
        if (L === "lava" && lavaZone(c, r)) wall = false;
        gr[r][c] = wall ? 1 : 0;
      }
      const reserved = new Set([PORTAL.join(",")]);
      const lava = [], teles = [];
      if (S.ice) for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (!gr[r][c]) fl[r][c] = { k: "ice" };
      if (L === "lava") for (let r = 3; r <= 7; r++) for (let c = 5; c <= 9; c++) if (!(c === PORTAL[0] && r === PORTAL[1])) { fl[r][c] = { k: "lava" }; lava.push([c, r]); reserved.add(c + "," + r); }
      if (L === "candy") {
        for (let c = 0; c < COLS; c++) { if (!gr[4][c]) fl[4][c] = { k: "conv", d: 0 }; if (!gr[6][c]) fl[6][c] = { k: "conv", d: 2 }; }
        for (let r = 0; r < ROWS; r++) { if (!gr[r][4] && !fl[r][4]) fl[r][4] = { k: "conv", d: 1 }; if (!gr[r][10] && !fl[r][10]) fl[r][10] = { k: "conv", d: 3 }; }
      }
      if (L === "space") {
        const pairs = [[[2, 4], [12, 6]], [[6, 0], [8, 10]]];
        pairs.forEach(([a, b], id) => { fl[a[1]][a[0]] = { k: "tele", id, to: b }; fl[b[1]][b[0]] = { k: "tele", id, to: a }; reserved.add(a.join(",")); reserved.add(b.join(",")); teles.push(a, b); });
      }
      for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
        if (gr[r][c] || reserved.has(c + "," + r)) continue;
        if (spawns.some(([sc2, sr]) => Math.abs(c - sc2) + Math.abs(r - sr) <= 2)) continue;
        if (Math.random() < S.brickP) gr[r][c] = 2;
      }
      return { gr, fl, lava, teles };
    }

    function mkPlayer(i, chIdx, sp) {
      return { i, ci: chIdx, ch: A.CHARS[chIdx], name: A.CHARS[chIdx].name, spawn: sp, x: sp[0] + 0.5, y: sp[1] + 0.5, fx: i ? -1 : 1, fy: 0, speed: 4, maxB: 1, range: 2, kick: false, shield: 0, sp: null,
        kills: 0, frozen: 0, dizzy: 0, slip: null, inv: 0, walk: 0, tele: 0, iceT: 0, lastDir: null, spin: 0, ctl: { dx: 0, dy: 0 }, want: { bomb: false, sp: false }, ai: null };
    }

    function startStage(si, tag) {
      const S = STAGES[si], spawns = COOP ? SPAWNS.coop : SPAWNS.vs;
      const b = buildGrid(si, spawns);
      const prev = G;
      G = { si, S, tag: tag || "", g: b.gr, fl: b.fl, lavaCells: b.lava, players: [], bombs: [], flames: [], traps: [], gifts: [], monsters: [], fx: [], msgs: [], state: "intro", stT: 0, time: 150, golden: false,
        hearts: 6, portal: COOP ? { c: PORTAL[0], r: PORTAL[1], open: false, hold: 0 } : null, lava: b.lava.length ? { t: 3, warn: [] } : null, winner: -2, shake: 0, uni: unlocked(si, !!tag), newW: tag ? [] : UNLOCK[si] };
      G.players = [0, 1].map((i) => mkPlayer(i, o.ch[i], spawns[i]));
      if (CPU) G.players[1].ai = { lv: LV[o.lvl], t: 0.6, path: [] };
      if (prev) G.players.forEach((p, i) => { p.i = i; });
      G.deco = K.range(0, 22).map(() => ({ x: rnd(0, W), y: rnd(0, H), r: rnd(0.5, 1.5), v: rnd(4, 14) }));
      if (COOP) {
        const n = Math.min(8, 3 + si), cells = [];
        for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (!G.g[r][c] && Math.abs(c - spawns[0][0]) + Math.abs(r - spawns[0][1]) > 7 && !(c === PORTAL[0] && r === PORTAL[1])) cells.push([c, r]);
        K.shuffle(cells).slice(0, n).forEach(([c, r], k) => G.monsters.push(mkMonster(c, r, si >= 2 && k % 3 === 2 ? "chaser" : "blob", si)));
        // خلّ المكان حول كل وحش مفتوحاً قليلاً ليتحرك
        G.monsters.forEach((m) => DIRV.slice(0, 2).forEach(([dx, dy]) => { if (inb(m.c + dx, m.r + dy) && G.g[m.r + dy][m.c + dx] === 2) G.g[m.r + dy][m.c + dx] = 0; }));
      }
      K.sfx.pop();
    }
    function mkMonster(c, r, type, si) {
      return { c, r, tc: c, tr: r, x: c + 0.5, y: r + 0.5, dir: [0, 0], type, speed: (type === "chaser" ? 1.9 : 1.4) + si * 0.1, frozen: 0, dx: 0, dy: 0, wait: 0 };
    }

    // ------------------------------------------------ دوال مساعدة للعالم
    const bombAt = (c, r) => G.bombs.find((b) => b.c === c && b.r === r);
    const trapAt = (c, r) => G.traps.find((t) => t.c === c && t.r === r);
    const say = (t) => { G.msgs.push({ t, life: 2.6 }); if (G.msgs.length > 3) G.msgs.shift(); };
    const outCount = (p) => G.bombs.filter((b) => b.owner === p && (b.type === "normal" || b.type === "mega")).length;
    const fx = (k, x, y, extra) => G.fx.push(Object.assign({ k, x, y, life: 0, max: 1 }, extra));
    const pop = (x, y, text, col) => fx("text", x, y - 0.3, { text, col: col || "#fff", max: 1.3, vy: -0.9 });

    function solid(c, r, p) {
      if (!inb(c, r)) return true;
      if (G.g[r][c]) return true;
      const b = bombAt(c, r);
      return !!(b && !(p && b.pass.has(p)));
    }
    const R = 0.34;
    function boxHit(x, y, p) {
      const x0 = Math.floor(x - R), x1 = Math.floor(x + R), y0 = Math.floor(y - R), y1 = Math.floor(y + R);
      for (let r = y0; r <= y1; r++) for (let c = x0; c <= x1; c++) if (solid(c, r, p)) return true;
      return false;
    }
    function tryMove(p, dx, dy, dist) {
      const nx = p.x + dx * dist, ny = p.y + dy * dist;
      if (!boxHit(nx, ny, p)) { p.x = nx; p.y = ny; return true; }
      if (p.kick) {
        const ac = Math.floor(p.x + dx * (R + 0.06)), ar = Math.floor(p.y + dy * (R + 0.06)), b = bombAt(ac, ar);
        if (b && !b.pass.has(p) && !b.mv) kickBomb(b, dx, dy);
      }
      const off = dx ? p.y - (Math.floor(p.y) + 0.5) : p.x - (Math.floor(p.x) + 0.5), a = Math.abs(off);
      const shift = (s) => {
        const sx = dx ? 0 : s, sy = dx ? s : 0;
        if (!boxHit(p.x + sx, p.y + sy, p) && !boxHit(nx + sx, ny + sy, p)) { p.x += sx; p.y += sy; return true; }
        return false;
      };
      if (a > 0.001 && a < 0.46) {
        if (shift(-Math.sign(off) * Math.min(dist, a))) return true;
        if (a > 0.1 && shift(Math.sign(off) * dist)) return true;
      }
      return false;
    }

    // ------------------------------------------------ القنابل
    function rangeFor(p, type) {
      if (type === "mega") return Math.max(4, p.range + WP.mega.more);
      if (type === "ice" || type === "dizzy") return WP[type].range;
      if (type === "cluster") return WP.cluster.range;
      if (type === "mini") return 1;
      return p.range;
    }
    function placeBomb(p, type) {
      if (G.state !== "run") return false;
      const c = Math.floor(p.x), r = Math.floor(p.y);
      if (!inb(c, r) || G.g[r][c] || bombAt(c, r) || trapAt(c, r)) return false;
      if (type === "normal" && outCount(p) >= p.maxB) return false;
      if (type === "mine" || type === "banana") {
        G.traps.push({ k: type, c, r, owner: p, arm: type === "mine" ? 1.1 : 0.4 });
        K.tone(type === "mine" ? 300 : 620, 0.08, "triangle", 0.1);
        return true;
      }
      G.bombs.push(newBomb(type, c, r, p, G.players.filter((q) => Math.abs(q.x - (c + 0.5)) < 0.84 && Math.abs(q.y - (r + 0.5)) < 0.84)));
      K.tone(180, 0.1, "square", 0.08);
      return true;
    }
    function newBomb(type, c, r, owner, pass) {
      const f = BOMB_FUSE[type];
      return { type, c, r, t: f, f, range: rangeFor(owner, type), owner, pass: new Set(pass), mv: null };
    }
    function kickBomb(b, dx, dy) {
      const nc = b.c + dx, nr = b.r + dy;
      if (solid(nc, nr) || G.players.some((q) => Math.floor(q.x) === nc && Math.floor(q.y) === nr)) return;
      b.mv = { dx, dy, t: 0 }; b.pass.clear(); K.tone(400, 0.05, "square", 0.08);
    }
    function blastCells(c, r, range, destroy) {
      const out = [[c, r]];
      for (const [dx, dy] of DIRV) {
        for (let k = 1; k <= range; k++) {
          const nc = c + dx * k, nr = r + dy * k;
          if (!inb(nc, nr)) break;
          const v = G.g[nr][nc];
          if (v === 1) break;
          out.push([nc, nr]);
          if (v === 2) { if (destroy) breakBrick(nc, nr); break; }
          const ob = bombAt(nc, nr);
          if (ob) { if (destroy) ob.t = Math.min(ob.t, 0.07); break; }
        }
      }
      return out;
    }
    function breakBrick(c, r) {
      G.g[r][c] = 0;
      for (let k = 0; k < 5; k++) fx("debris", c + 0.5, r + 0.5, { vx: rnd(-3, 3), vy: rnd(-4, -1), max: 0.7, col: G.S.brick[0] });
      if (Math.random() < (COOP ? 0.45 : 0.4)) G.gifts.push({ c, r, seed: Math.random() * 6 });
    }
    function detonate(b) {
      const i = G.bombs.indexOf(b); if (i < 0) return;
      G.bombs.splice(i, 1);
      const kind = b.type === "mini" ? "normal" : b.type;
      for (const [c, r] of blastCells(b.c, b.r, b.range, true)) G.flames.push({ c, r, life: 0.55, max: 0.55, owner: b.owner, kind });
      boom(b.type === "mega" ? 0.5 : 0.28);
      G.shake = Math.max(G.shake, b.type === "mega" ? 0.3 : 0.12);
      fx("ring", b.c + 0.5, b.r + 0.5, { max: 0.4, col: kind === "ice" ? "#bae6fd" : kind === "dizzy" ? "#ddd6fe" : "#fde047" });
      if (b.type === "cluster") for (const [dx, dy] of DIRV) {
        const c = b.c + dx * 2, r = b.r + dy * 2;
        if (inb(c, r) && !G.g[r][c] && !bombAt(c, r)) G.bombs.push(newBomb("mini", c, r, b.owner, []));
      }
    }
    function detonateTrap(tr) {
      const i = G.traps.indexOf(tr); if (i < 0) return;
      G.traps.splice(i, 1);
      for (const [c, r] of blastCells(tr.c, tr.r, 2, true)) G.flames.push({ c, r, life: 0.5, max: 0.5, owner: tr.owner, kind: "normal" });
      boom(0.3); G.shake = Math.max(G.shake, 0.15);
      fx("ring", tr.c + 0.5, tr.r + 0.5, { max: 0.4, col: "#fb923c" });
    }

    // ------------------------------------------------ الإصابة والإعادة
    function respawn(p) {
      p.x = p.spawn[0] + 0.5; p.y = p.spawn[1] + 0.5; p.inv = 2.2; p.frozen = 0; p.dizzy = 0; p.slip = null; p.sp = null; p.spin = 0; p.iceT = 0;
      p.ctl = { dx: 0, dy: 0 }; p.want = { bomb: false, sp: false };
      G.bombs.forEach((b) => { if (Math.abs(p.x - (b.c + 0.5)) < 0.84 && Math.abs(p.y - (b.r + 0.5)) < 0.84) b.pass.add(p); });
      if (p.ai) p.ai.path = [];
    }
    function hurt(p, owner, kind) {
      if (p.inv > 0 || G.state !== "run") return;
      if (p.shield > 0) { p.shield--; p.inv = 1; pop(p.x, p.y, "🛡️ الدرع حماك!", "#38bdf8"); K.tone(900, 0.12, "triangle", 0.1); return; }
      fx("ghost", p.x, p.y, { max: 1.1, ci: p.ci });
      pop(p.x, p.y - 0.5, pick(FUNNY), "#fde047");
      boom(0.22);
      if (COOP) {
        G.hearts--; say(`${p.name} انفجر! ❤️ بقي ${Math.max(0, G.hearts)}`);
        respawn(p);
        if (G.hearts <= 0) failStage();
        return;
      }
      let scorer = null, txt;
      if (kind === "lava") txt = `${p.name} سقط في الحمم! 🌋`;
      else if (owner && owner !== p) { owner.kills++; scorer = owner; txt = `${owner.name} فجّر ${p.name}! 💥`; }
      else if (owner === p) { const q = G.players.find((x) => x !== p); q.kills++; scorer = q; txt = `${p.name} فجّر نفسه! 🤦`; }
      else txt = `${p.name} انفجر!`;
      say(txt); respawn(p);
      if (scorer && (scorer.kills >= 3 || G.golden)) endStage(scorer.i);
    }
    function endStage(w) {
      G.state = "stageEnd"; G.stT = 0; G.winner = w; wins[w]++;
      K.sfx.win(); K.confetti(30);
    }
    function failStage() { G.state = "fail"; G.stT = 0; K.sfx.bad(); }
    function clearStage() { G.state = "stageEnd"; G.stT = 0; G.winner = -1; K.sfx.win(); K.confetti(40); save.coop = Math.max(save.coop, stageNo + 1); save.save(); }
    function timeUp() {
      const [a, b] = G.players;
      if (a.kills !== b.kills) endStage(a.kills > b.kills ? 0 : 1);
      else { G.golden = true; say("⭐ الهدف الذهبي! أول تفجير يفوز بالمرحلة"); K.sfx.ok(); }
    }
    function nextStage() {
      stageNo++;
      if (COOP) { if (stageNo >= 6) return finish(); return startStage(stageNo); }
      if (stageNo < 6) return startStage(stageNo);
      if (wins[0] !== wins[1]) return finish();
      startStage(ri(0, 5), "الحسم");
    }
    function finish() {
      const w = COOP ? -1 : wins[0] > wins[1] ? 0 : 1;
      K.replace(endScreen, { mode: o.mode, lvl: o.lvl, ch: o.ch, wins: wins.slice(), w, stages: Math.min(6, stageNo) });
    }

    // ------------------------------------------------ الهدايا
    function giftEffect(p) {
      const pool = [["bomb", 16], ["range", 16], ["speed", 12], ["kick", 9], ["shield", 9], ["special", 30], ["prank", 8]];
      if (COOP) pool.push(["heart", 9]);
      let n = Math.random() * pool.reduce((s, x) => s + x[1], 0), kind = "bomb";
      for (const [k, w] of pool) { if ((n -= w) <= 0) { kind = k; break; } }
      let txt = "", col = "#fde047";
      if (kind === "bomb") { p.maxB = Math.min(6, p.maxB + 1); txt = `💣 قنبلة إضافية (${p.maxB})`; }
      else if (kind === "range") { p.range = Math.min(7, p.range + 1); txt = `🔥 مدى أكبر (${p.range})`; }
      else if (kind === "speed") { p.speed = Math.min(6.2, p.speed + 0.45); txt = "👟 أسرع!"; }
      else if (kind === "kick") { p.kick = true; txt = "🦵 اركل القنابل بالمشي نحوها!"; }
      else if (kind === "shield") { p.shield = Math.min(2, p.shield + 1); txt = "🛡️ درع يحميك من تفجير"; col = "#7dd3fc"; }
      else if (kind === "heart") { G.hearts = Math.min(9, G.hearts + 1); txt = "❤️ قلب للفريق!"; col = "#fb7185"; }
      else if (kind === "special") {
        const type = pick(G.uni);
        if (p.sp && p.sp.type === type) p.sp.n += WP[type].ammo; else p.sp = { type, n: WP[type].ammo };
        txt = `✨ ${WP[type].name}!`; col = "#f0abfc";
      } else {
        const pr = pick(["dizzy", "frozen", "slip"]);
        if (pr === "dizzy") { p.dizzy = 4; txt = "🤡 مقلب! أُصبتَ بالدوار"; }
        else if (pr === "frozen") { p.frozen = 1.4; txt = "🤡 مقلب! تجمّدتَ"; }
        else { p.slip = { t: 0.9, dx: p.fx || 1, dy: p.fy }; txt = "🤡 مقلب! قشرة موز"; }
        col = "#fb923c";
      }
      pop(p.x, p.y - 0.4, txt, col); K.sfx.pop();
    }

    // ------------------------------------------------ الإدخال
    const stacks = [[], []], padDir = [[0, 0], [0, 0]], padPrev = [{}, {}];
    const KM = [
      { u: "ArrowUp", d: "ArrowDown", l: "ArrowLeft", r: "ArrowRight", b: ["Enter", "NumpadEnter", "Numpad0"], s: ["ShiftRight", "Slash", "Period", "NumpadDecimal", "Numpad1"] },
      { u: "KeyW", d: "KeyS", l: "KeyA", r: "KeyD", b: ["Space"], s: ["KeyQ", "KeyE", "ShiftLeft"] },
    ];
    const mapsOf = (i) => (CPU ? (i === 0 ? [KM[0], KM[1]] : []) : [KM[i]]);
    const readInput = (p) => {
      const st = stacks[p.i];
      let d = st.length ? KEYDIR[st[st.length - 1]] : padDir[p.i] || [0, 0];
      if (!st.length && !(padDir[p.i][0] || padDir[p.i][1])) d = [0, 0];
      p.ctl = { dx: d[0], dy: d[1] };
    };
    function togglePause() { if (G && G.state === "run") paused = !paused; else if (paused) paused = false; }
    K.mode = {
      key(e) {
        const code = e.code || e.key;
        if (e.key === "Backspace") { if (paused) K.back(); else if (G && G.state === "run") paused = true; else K.back(); return true; }
        if (code === "KeyP") { togglePause(); return true; }
        if (paused) { if (["Enter", "Space", "NumpadEnter"].includes(code)) paused = false; return true; }
        if (!G) return true;
        for (let i = 0; i < 2; i++) for (const m of mapsOf(i)) {
          for (const k of ["u", "d", "l", "r"]) if (code === m[k] && !stacks[i].includes(k)) stacks[i].push(k);
          if (!e.repeat) {
            if (m.b.includes(code)) G.players[i].want.bomb = true;
            if (m.s.includes(code)) G.players[i].want.sp = true;
          }
        }
        return true;
      },
      keyup(e) {
        for (let i = 0; i < 2; i++) for (const m of mapsOf(i)) for (const k of ["u", "d", "l", "r"]) if (e.code === m[k]) stacks[i] = stacks[i].filter((x) => x !== k);
      },
      poll(pads) {
        pads.slice(0, CPU ? 1 : 2).forEach((pd, j) => {
          const b = (n) => !!(pd.buttons[n] && pd.buttons[n].pressed), pv = padPrev[j], edge = (n) => b(n) && !pv[n];
          const ax = pd.axes[0] || 0, ay = pd.axes[1] || 0;
          let dx = b(14) || ax < -0.45 ? -1 : b(15) || ax > 0.45 ? 1 : 0, dy = b(12) || ay < -0.45 ? -1 : b(13) || ay > 0.45 ? 1 : 0;
          if (dx && dy) { if (Math.abs(ax) >= Math.abs(ay) && !(b(12) || b(13))) dy = 0; else dx = 0; }
          padDir[j] = [dx, dy];
          if (paused) { if (edge(0)) paused = false; else if (edge(1)) K.back(); }
          else if (G) {
            K.audioCtx();
            if (edge(1) || edge(9)) { if (G.state === "run") paused = true; }
            if (G.state === "run") {
              if (edge(0)) G.players[j].want.bomb = true;
              if (edge(2) || edge(3) || edge(4) || edge(5)) G.players[j].want.sp = true;
            }
          }
          pd.buttons.forEach((_, n) => (pv[n] = b(n)));
        });
        for (let j = pads.length; j < 2; j++) padDir[j] = [0, 0];
        return true;
      },
      stop() { dead = true; cancelAnimationFrame(raf); removeEventListener("resize", fit); removeEventListener("blur", onBlur); },
    };
    const onBlur = () => { stacks[0] = []; stacks[1] = []; if (G && G.state === "run") paused = true; };
    addEventListener("resize", fit); addEventListener("blur", onBlur);

    // ------------------------------------------------ حركة اللاعب
    const DIRC = DIRV; // 0 يمين 1 أسفل 2 يسار 3 أعلى
    function movePlayer(p, dt) {
      if (p.inv > 0) p.inv -= dt;
      if (p.tele > 0) p.tele -= dt;
      const cc = Math.floor(p.x), rr = Math.floor(p.y), f = inb(cc, rr) ? G.fl[rr][cc] : null;
      if (p.frozen > 0) { p.frozen -= dt; }
      else if (p.slip) {
        p.slip.t -= dt; p.spin += dt * 14; tryMove(p, p.slip.dx, p.slip.dy, p.speed * 1.5 * dt);
        if (p.slip.t <= 0) { p.slip = null; p.spin = 0; }
      } else {
        let { dx, dy } = p.ctl;
        if (p.dizzy > 0) { dx = -dx; dy = -dy; p.dizzy -= dt; }
        const onIce = f && f.k === "ice";
        if (dx || dy) {
          p.fx = dx; p.fy = dy; tryMove(p, dx, dy, p.speed * dt); p.walk += dt * 11;
          if (onIce) { p.lastDir = [dx, dy]; p.iceT = 0.5; }
        } else if (onIce && p.iceT > 0 && p.lastDir) {
          p.iceT -= dt; if (!tryMove(p, p.lastDir[0], p.lastDir[1], p.speed * 0.8 * dt)) p.iceT = 0;
        }
      }
      if (f && f.k === "conv") { const v = DIRC[f.d]; tryMove(p, v[0], v[1], 1.6 * dt); }
      if (f && f.k === "tele" && p.tele <= 0 && Math.hypot(p.x - (cc + 0.5), p.y - (rr + 0.5)) < 0.3) {
        fx("ring", p.x, p.y, { max: 0.4, col: "#c084fc" });
        p.x = f.to[0] + 0.5; p.y = f.to[1] + 0.5; p.tele = 1.2;
        fx("ring", p.x, p.y, { max: 0.4, col: "#c084fc" }); K.tone(900, 0.15, "sine", 0.08);
      }
    }

    // ------------------------------------------------ تحديث العالم
    function updateBombs(dt) {
      for (const b of G.bombs.slice()) {
        b.t -= dt;
        for (const q of [...b.pass]) if (!(Math.abs(q.x - (b.c + 0.5)) < 0.84 && Math.abs(q.y - (b.r + 0.5)) < 0.84)) b.pass.delete(q);
        if (b.mv) {
          b.mv.t += dt / 0.1;
          if (b.mv.t >= 1) {
            b.c += b.mv.dx; b.r += b.mv.dy;
            const nc = b.c + b.mv.dx, nr = b.r + b.mv.dy;
            if (solid(nc, nr) || G.players.some((q) => Math.floor(q.x) === nc && Math.floor(q.y) === nr)) b.mv = null; else b.mv.t -= 1;
          }
        }
        if (b.t <= 0) detonate(b);
      }
    }
    function updateTraps(dt) {
      for (const tr of G.traps.slice()) {
        tr.arm -= dt; if (tr.arm > 0) continue;
        for (const p of G.players) {
          if (p === tr.owner || p.inv > 0 || Math.abs(p.x - (tr.c + 0.5)) > 0.42 || Math.abs(p.y - (tr.r + 0.5)) > 0.42) continue;
          if (tr.k === "mine" && COOP) continue;
          if (tr.k === "mine") { detonateTrap(tr); break; }
          G.traps.splice(G.traps.indexOf(tr), 1);
          p.slip = { t: 0.9, dx: p.fx || 1, dy: p.fy }; pop(p.x, p.y - 0.4, "🍌 انزلاق!", "#fde047"); K.tone(250, 0.25, "sawtooth", 0.07);
          break;
        }
        if (!G.traps.includes(tr)) continue;
        for (const m of G.monsters) if (Math.abs(m.x - (tr.c + 0.5)) < 0.45 && Math.abs(m.y - (tr.r + 0.5)) < 0.45) {
          if (tr.k === "mine") detonateTrap(tr); else { m.frozen = 1.6; G.traps.splice(G.traps.indexOf(tr), 1); }
          break;
        }
      }
    }
    function updateFlames(dt) {
      for (const f of G.flames) {
        f.life -= dt;
        if (G.state !== "run") continue;
        for (const p of G.players) {
          if (Math.floor(p.x) !== f.c || Math.floor(p.y) !== f.r) continue;
          if (f.kind === "ice") { if (p.inv <= 0) p.frozen = Math.max(p.frozen, 2); }
          else if (f.kind === "dizzy") { if (p.inv <= 0) p.dizzy = Math.max(p.dizzy, 5); }
          else hurt(p, f.owner, f.kind);
        }
        for (const m of G.monsters.slice()) {
          if (Math.floor(m.x) !== f.c || Math.floor(m.y) !== f.r) continue;
          if (f.kind === "ice") m.frozen = 3;
          else if (f.kind !== "dizzy") { G.monsters.splice(G.monsters.indexOf(m), 1); fx("ghost", m.x, m.y, { max: 1, mon: true }); pop(m.x, m.y - 0.4, "💥", "#fde047"); }
        }
        for (const tr of G.traps.slice()) if (tr.c === f.c && tr.r === f.r && f.kind !== "ice") { if (tr.k === "mine") detonateTrap(tr); else G.traps.splice(G.traps.indexOf(tr), 1); }
      }
      G.flames = G.flames.filter((f) => f.life > 0);
    }
    function updMonster(m, dt) {
      if (m.frozen > 0) { m.frozen -= dt; return; }
      if (m.wait > 0) { m.wait -= dt; return; }
      const tx = m.tc + 0.5, ty = m.tr + 0.5, dx = tx - m.x, dy = ty - m.y, d = Math.hypot(dx, dy), step = m.speed * dt;
      if (d > step) { m.x += (dx / d) * step; m.y += (dy / d) * step; return; }
      m.x = tx; m.y = ty; m.c = m.tc; m.r = m.tr;
      const cand = [];
      for (const [ddx, ddy] of DIRV) { const nc = m.c + ddx, nr = m.r + ddy; if (inb(nc, nr) && !G.g[nr][nc] && !bombAt(nc, nr)) cand.push([ddx, ddy, nc, nr]); }
      if (!cand.length) { m.wait = 0.3; return; }
      const fwd = cand.filter((c) => !(c[0] === -m.dir[0] && c[1] === -m.dir[1]));
      const pool = fwd.length ? fwd : cand;
      let sel;
      if (m.type === "chaser" && Math.random() < 0.62) {
        const tgt = G.players.reduce((a, p) => (!a || Math.hypot(p.x - m.x, p.y - m.y) < Math.hypot(a.x - m.x, a.y - m.y) ? p : a), null);
        sel = pool.slice().sort((a, b) => Math.hypot(a[2] + 0.5 - tgt.x, a[3] + 0.5 - tgt.y) - Math.hypot(b[2] + 0.5 - tgt.x, b[3] + 0.5 - tgt.y))[0];
      } else sel = (Math.random() < 0.65 && pool.find((c) => c[0] === m.dir[0] && c[1] === m.dir[1])) || pick(pool);
      m.dir = [sel[0], sel[1]]; m.tc = sel[2]; m.tr = sel[3]; m.dx = sel[0]; m.dy = sel[1];
    }
    function updateLava(dt) {
      const L = G.lava; if (!L) return;
      L.t -= dt;
      if (L.t <= 0) {
        const cells = K.shuffle(G.lavaCells).slice(0, ri(3, 6));
        cells.forEach(([c, r]) => L.warn.push({ c, r, t: 1.4 })); L.t = rnd(5, 8); K.tone(150, 0.3, "sawtooth", 0.05);
      }
      for (const w of L.warn) { w.t -= dt; if (w.t <= 0) { G.flames.push({ c: w.c, r: w.r, life: 0.8, max: 0.8, owner: null, kind: "lava" }); G.shake = Math.max(G.shake, 0.1); } }
      L.warn = L.warn.filter((w) => w.t > 0);
    }

    function updateRun(dt) {
      if (!COOP && !G.golden) { G.time -= dt; if (G.time <= 0) { G.time = 0; timeUp(); } }
      for (const p of G.players) { if (p.ai) aiThink(p, dt); else readInput(p); }
      for (const p of G.players) {
        if (p.want.bomb) { p.want.bomb = false; if (p.frozen <= 0 && !p.slip) placeBomb(p, "normal"); }
        if (p.want.sp) { p.want.sp = false; if (p.sp && p.sp.n > 0 && p.frozen <= 0 && !p.slip && placeBomb(p, p.sp.type)) { p.sp.n--; if (p.sp.n <= 0) p.sp = null; } }
        movePlayer(p, dt);
      }
      updateBombs(dt); updateTraps(dt); updateFlames(dt); updateLava(dt);
      if (COOP) {
        G.monsters.forEach((m) => {
          updMonster(m, dt);
          for (const p of G.players) if (Math.hypot(p.x - m.x, p.y - m.y) < 0.62) hurt(p, null, "monster");
        });
        const po = G.portal;
        if (!po.open && !G.monsters.length) { po.open = true; say("🌀 البوابة فُتحت! قفا عليها معاً"); K.sfx.ok(); }
        if (po.open) {
          const on = G.players.every((p) => Math.abs(p.x - (po.c + 0.5)) < 0.55 && Math.abs(p.y - (po.r + 0.5)) < 0.55);
          po.hold = on ? po.hold + dt : 0;
          if (po.hold > 0.7) clearStage();
        }
      }
      for (const p of G.players) {
        const i = G.gifts.findIndex((gf) => gf.c === Math.floor(p.x) && gf.r === Math.floor(p.y));
        if (i >= 0) { G.gifts.splice(i, 1); giftEffect(p); }
      }
    }
    function updateFx(dt) {
      for (const e of G.fx) {
        e.life += dt;
        if (e.k === "debris") { e.vy += 14 * dt; e.x += e.vx * dt; e.y += e.vy * dt; }
        else if (e.k === "text" || e.k === "ghost") e.y += (e.vy || -1.4) * dt;
      }
      G.fx = G.fx.filter((e) => e.life < e.max);
      for (const m of G.msgs) m.life -= dt;
      G.msgs = G.msgs.filter((m) => m.life > 0);
      G.shake = Math.max(0, G.shake - dt);
    }
    function update(dt) {
      G.stT += dt;
      if (G.state === "intro") {
        if (G.stT > 3.4) { G.state = "run"; G.stT = 0; K.sfx.ok(); }
      } else if (G.state === "run") updateRun(dt);
      else {
        updateFlames(dt); updateBombs(dt);
        if (G.state === "stageEnd" && G.stT > 3.2) nextStage();
        else if (G.state === "fail" && G.stT > 3.2) startStage(G.si, G.tag);
      }
      for (const p of G.players) { if (G.state !== "run" && p.inv > 0) p.inv -= dt; }
      updateFx(dt);
    }

    // ------------------------------------------------ اللاعب الآلي
    function dangerMap() {
      const d = Array.from({ length: ROWS }, () => Array(COLS).fill(Infinity));
      const eff = new Map(G.bombs.map((b) => [b, b.t]));
      for (const f of G.flames) d[f.r][f.c] = 0;
      for (let pass = 0; pass < 3; pass++) {
        for (const b of G.bombs) for (const [c, r] of blastCells(b.c, b.r, b.range, false)) d[r][c] = Math.min(d[r][c], eff.get(b));
        for (const b of G.bombs) eff.set(b, Math.min(eff.get(b), d[b.r][b.c]));
      }
      if (G.lava) for (const w of G.lava.warn) d[w.r][w.c] = Math.min(d[w.r][w.c], w.t);
      return d;
    }
    function passableFor(dng, thr) {
      return (c, r) => inb(c, r) && !G.g[r][c] && !bombAt(c, r) && !trapAt(c, r) && dng[r][c] > thr;
    }
    function bfs(sc2, sr, goal, pass) {
      const par = new Int16Array(COLS * ROWS).fill(-2), id = (c, r) => r * COLS + c, s0 = id(sc2, sr);
      par[s0] = -1; const q = [s0];
      for (let qi = 0; qi < q.length; qi++) {
        const cur = q[qi], c = cur % COLS, r = (cur / COLS) | 0;
        if (cur !== s0 && goal(c, r)) { const path = []; let k = cur; while (par[k] >= 0) { path.push([k % COLS, (k / COLS) | 0]); k = par[k]; } return path.reverse(); }
        for (const [dx, dy] of DIRV) {
          const nc = c + dx, nr = r + dy; if (!inb(nc, nr)) continue;
          const n = id(nc, nr); if (par[n] !== -2 || !pass(nc, nr)) continue;
          par[n] = cur; q.push(n);
        }
      }
      return null;
    }
    function lineClear(c0, r0, c1, r1, range) {
      if (c0 !== c1 && r0 !== r1) return false;
      const dist = Math.abs(c0 - c1) + Math.abs(r0 - r1); if (dist > range) return false;
      const dx = Math.sign(c1 - c0), dy = Math.sign(r1 - r0);
      for (let k = 1; k < dist; k++) if (G.g[r0 + dy * k][c0 + dx * k]) return false;
      return true;
    }
    function safeAfter(p, cx, cy, type) {
      if (type === "mine" || type === "banana") return true;
      const set = new Set(blastCells(cx, cy, rangeFor(p, type), false).map(([c, r]) => c + "," + r));
      const dng = dangerMap(), base = passableFor(dng, 0.4);
      const path = bfs(cx, cy, (c, r) => !set.has(c + "," + r) && dng[r][c] > 3, (c, r) => base(c, r));
      return !!path && path.length <= 6;
    }
    function decide(p, foe) {
      const A2 = p.ai, cx = Math.floor(p.x), cy = Math.floor(p.y), dng = dangerMap(), lv = A2.lv;
      if (dng[cy][cx] < lv.esc) {
        let path = bfs(cx, cy, (c, r) => dng[r][c] > lv.esc + 1.2, passableFor(dng, 0.3));
        if (!path) path = bfs(cx, cy, (c, r) => dng[r][c] > dng[cy][cx] + 0.3, passableFor(dng, 0.15));
        A2.path = path || []; return;
      }
      if (Math.random() < lv.err) {
        const nb = DIRV.map(([dx, dy]) => [cx + dx, cy + dy]).filter(([c, r]) => passableFor(dng, 2)(c, r));
        if (nb.length) { A2.path = [pick(nb)]; return; }
      }
      const fc = foe ? Math.floor(foe.x) : -9, fr = foe ? Math.floor(foe.y) : -9;
      const rg = p.range, hasSp = p.sp && p.sp.n > 0;
      const foeLine = foe && lineClear(cx, cy, fc, fr, rg), foeNear = foe && Math.abs(cx - fc) + Math.abs(cy - fr) <= 3;
      const adj = DIRV.some(([dx, dy]) => inb(cx + dx, cy + dy) && G.g[cy + dy][cx + dx] === 2);
      const val = foeLine ? 3 : foeNear ? 2 : adj ? 1 : 0;
      if (val > 0 && Math.random() < lv.aggr * (val === 1 ? 0.85 : 1)) {
        let type = null;
        if (hasSp && (foeLine || foeNear) && Math.random() < 0.6) type = p.sp.type; else if (outCount(p) < p.maxB) type = "normal";
        if (type && safeAfter(p, cx, cy, type)) { p.want[type === "normal" ? "bomb" : "sp"] = true; A2.t = 0.05; return; }
      }
      const pass = passableFor(dng, 1.2);
      let path = bfs(cx, cy, (c, r) => G.gifts.some((gf) => gf.c === c && gf.r === r), pass);
      if (path && path.length <= 9) { A2.path = path; return; }
      path = bfs(cx, cy, (c, r) => DIRV.some(([dx, dy]) => inb(c + dx, r + dy) && G.g[r + dy][c + dx] === 2), pass);
      if (path && Math.random() < 0.85) { A2.path = path; return; }
      if (foe) { path = bfs(cx, cy, (c, r) => lineClear(c, r, fc, fr, rg), pass); if (path) { A2.path = path; return; } }
      A2.path = [];
    }
    function aiThink(p, dt) {
      const A2 = p.ai, foe = G.players.find((q) => q !== p);
      A2.t -= dt;
      if (A2.t <= 0) { A2.t = A2.lv.think * (0.7 + Math.random() * 0.7); decide(p, foe); }
      while (A2.path.length && Math.hypot(p.x - (A2.path[0][0] + 0.5), p.y - (A2.path[0][1] + 0.5)) < 0.13) A2.path.shift();
      if (!A2.path.length) { p.ctl = { dx: 0, dy: 0 }; return; }
      const [c, r] = A2.path[0], pc = Math.floor(p.x), pr = Math.floor(p.y), tx = c + 0.5, ty = r + 0.5;
      let dx = 0, dy = 0;
      if (c !== pc) { if (Math.abs(p.y - (pr + 0.5)) > 0.12) dy = Math.sign(pr + 0.5 - p.y); else dx = Math.sign(tx - p.x); }
      else if (r !== pr) { if (Math.abs(p.x - (pc + 0.5)) > 0.12) dx = Math.sign(pc + 0.5 - p.x); else dy = Math.sign(ty - p.y); }
      else if (Math.abs(tx - p.x) > Math.abs(ty - p.y)) dx = Math.sign(tx - p.x); else dy = Math.sign(ty - p.y);
      p.ctl = { dx, dy };
    }

    // ------------------------------------------------ الرسم
    const px = (x) => OX + x * T, py = (y) => OY + y * T;
    function txt(s, x, y, size, col, o2 = {}) {
      g.font = `${o2.w || 800} ${size}px ${FONT}`; g.textAlign = o2.a || "center"; g.textBaseline = "middle";
      if (o2.stroke) { g.lineWidth = o2.sw || size * 0.18; g.strokeStyle = o2.stroke; g.lineJoin = "round"; g.strokeText(s, x, y); }
      g.fillStyle = col; g.fillText(s, x, y);
    }
    function emo(s, x, y, size) { g.font = `${size}px ${EMO}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#000"; g.fillText(s, x, y); }

    function drawFloor(ts) {
      const S = G.S;
      for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
        const x = px(c), y = py(r), f = G.fl[r][c];
        g.fillStyle = S.floor[(r + c) & 1]; g.fillRect(x, y, T, T);
        if (!f) continue;
        if (f.k === "ice") { g.fillStyle = "rgba(255,255,255,.35)"; g.fillRect(x + 4, y + 4, T - 8, T - 8); g.strokeStyle = "rgba(255,255,255,.8)"; g.lineWidth = 2; g.beginPath(); g.moveTo(x + 10, y + 46); g.lineTo(x + 28, y + 28); g.moveTo(x + 36, y + 22); g.lineTo(x + 46, y + 14); g.stroke(); }
        else if (f.k === "lava") {
          const k = 0.5 + 0.5 * Math.sin(ts / 400 + c * 1.3 + r);
          g.fillStyle = `rgb(${200 + 40 * k | 0},${70 + 50 * k | 0},20)`; g.fillRect(x, y, T, T);
          g.fillStyle = "rgba(253,224,71,.55)"; g.beginPath(); g.arc(x + 16 + 20 * k, y + 20 + 10 * Math.sin(ts / 300 + c), 7, 0, 7); g.fill();
          g.beginPath(); g.arc(x + 42 - 12 * k, y + 42, 5, 0, 7); g.fill();
        } else if (f.k === "conv") {
          g.fillStyle = "rgba(30,41,59,.28)"; g.fillRect(x, y + 8, T, T - 16);
          const off = ((ts / 18) % 20) * 1, v = DIRV[f.d];
          g.save(); g.beginPath(); g.rect(x, y + 8, T, T - 16); g.clip(); g.strokeStyle = "rgba(255,255,255,.8)"; g.lineWidth = 4; g.lineCap = "round"; g.lineJoin = "round";
          for (let k = -1; k < 3; k++) {
            const cx2 = x + T / 2 + v[0] * (k * 20 + off - 10), cy2 = y + T / 2 + v[1] * (k * 20 + off - 10);
            g.beginPath(); g.moveTo(cx2 - v[0] * 6 - v[1] * 9, cy2 - v[1] * 6 - v[0] * 9); g.lineTo(cx2 + v[0] * 6, cy2 + v[1] * 6); g.lineTo(cx2 - v[0] * 6 + v[1] * 9, cy2 - v[1] * 6 + v[0] * 9); g.stroke();
          }
          g.restore();
        } else if (f.k === "tele") {
          const col = f.id ? ["#f472b6", "#fbcfe8"] : ["#a78bfa", "#ddd6fe"];
          for (let k = 3; k >= 1; k--) { g.beginPath(); g.arc(x + T / 2, y + T / 2, 8 + k * 6 + Math.sin(ts / 200 + k) * 2, 0, 7); g.fillStyle = col[k & 1]; g.globalAlpha = 0.45; g.fill(); }
          g.globalAlpha = 1; g.strokeStyle = "#fff"; g.lineWidth = 3; g.beginPath(); for (let a = 0; a < 12; a += 0.3) g.lineTo(x + T / 2 + Math.cos(a + ts / 250) * a * 1.8, y + T / 2 + Math.sin(a + ts / 250) * a * 1.8); g.stroke();
        }
      }
      if (G.lava) for (const w of G.lava.warn) {
        const x = px(w.c), y = py(w.r), k = 0.5 + 0.5 * Math.sin(ts / 70);
        g.fillStyle = `rgba(254,240,138,${0.35 + 0.4 * k})`; g.fillRect(x + 3, y + 3, T - 6, T - 6); txt("!", x + T / 2, y + T / 2, 34, "#b91c1c");
      }
      const po = G.portal;
      if (po) {
        const x = px(po.c), y = py(po.r), cx2 = x + T / 2, cy2 = y + T / 2;
        for (let k = 4; k >= 1; k--) { g.beginPath(); g.arc(cx2, cy2, 6 + k * 6 + (po.open ? Math.sin(ts / 150 + k) * 3 : 0), 0, 7); g.fillStyle = po.open ? (k & 1 ? "#fde047" : "#4ade80") : (k & 1 ? "#94a3b8" : "#cbd5e1"); g.globalAlpha = 0.55; g.fill(); }
        g.globalAlpha = 1; emo(po.open ? "🌀" : "🔒", cx2, cy2, 30);
      }
    }
    function drawBlock(c, r, v) {
      const x = px(c), y = py(r), S = G.S;
      if (v === 1) {
        g.fillStyle = S.wall[0]; A.rr(g, x + 1, y + 6, T - 2, T - 7, 9); g.fill();
        g.fillStyle = S.wall[1]; A.rr(g, x + 1, y + 1, T - 2, T - 14, 9); g.fill();
        g.fillStyle = "rgba(255,255,255,.25)"; A.rr(g, x + 7, y + 6, T - 22, 8, 4); g.fill();
      } else {
        g.fillStyle = S.brick[1]; A.rr(g, x + 2, y + 6, T - 4, T - 8, 7); g.fill();
        g.fillStyle = S.brick[0]; A.rr(g, x + 2, y + 2, T - 4, T - 12, 7); g.fill();
        g.strokeStyle = "rgba(0,0,0,.28)"; g.lineWidth = 2; g.beginPath();
        g.moveTo(x + 4, y + 24); g.lineTo(x + T - 4, y + 24); g.moveTo(x + T / 2, y + 4); g.lineTo(x + T / 2, y + 24); g.moveTo(x + 20, y + 24); g.lineTo(x + 20, y + T - 8); g.moveTo(x + 40, y + 24); g.lineTo(x + 40, y + T - 8); g.stroke();
      }
    }
    function drawFlame(f, ts) {
      const x = px(f.c), y = py(f.r), k = f.life / f.max, col = f.kind === "ice" ? ["#e0f2fe", "#38bdf8"] : f.kind === "dizzy" ? ["#f5d0fe", "#a855f7"] : f.kind === "lava" ? ["#fde047", "#dc2626"] : ["#fef08a", "#f97316"];
      g.save(); g.globalAlpha = Math.min(1, k * 1.6);
      const s = 0.8 + 0.2 * Math.sin(ts / 40 + f.c);
      g.fillStyle = col[1]; A.rr(g, x + 2, y + 2, T - 4, T - 4, 16); g.fill();
      g.fillStyle = col[0]; A.rr(g, x + 10 * (1 - s) + 10, y + 10 * (1 - s) + 10, (T - 20) * s + 0, (T - 20) * s, 12); g.fill();
      g.restore();
    }
    function drawWorld(ts) {
      drawFloor(ts);
      for (const tr of G.traps) A.drawTrap(g, tr, px(tr.c + 0.5), py(tr.r + 0.5), T, ts, tr.owner === G.players[0] || (CPU ? false : tr.owner === G.players[1]) ? true : COOP || false);
      for (const gf of G.gifts) A.drawGift(g, px(gf.c + 0.5), py(gf.r + 0.5), T, ts, gf.seed);
      for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (G.g[r][c]) drawBlock(c, r, G.g[r][c]);
      for (const b of G.bombs) {
        const mv = b.mv ? b.mv : { dx: 0, dy: 0, t: 0 };
        A.drawBomb(g, b.type, px(b.c + 0.5 + mv.dx * mv.t), py(b.r + 0.5 + mv.dy * mv.t), T, ts, b.t / b.f);
      }
      const ents = [];
      G.players.forEach((p) => ents.push({ y: p.y, d: () => { if (p.inv > 0 && Math.floor(ts / 90) % 2) return; A.drawChar(g, p.ch, px(p.x), py(p.y) - 4, T * 0.95, { fx: p.fx, fy: p.fy, walk: p.walk, t: ts, spin: p.spin, frozen: p.frozen, dizzy: p.dizzy, shield: p.shield, happy: G.state === "stageEnd" && G.winner === p.i }); } }));
      G.monsters.forEach((m) => ents.push({ y: m.y, d: () => A.drawMonster(g, m, px(m.x), py(m.y) - 2, T, ts) }));
      ents.sort((a, b) => a.y - b.y).forEach((e) => e.d());
      for (const f of G.flames) drawFlame(f, ts);
      for (const e of G.fx) {
        const k = e.life / e.max;
        if (e.k === "text") { g.save(); g.globalAlpha = Math.min(1, (1 - k) * 2); txt(e.text, px(e.x), py(e.y), 24, e.col, { stroke: "rgba(15,23,42,.85)" }); g.restore(); }
        else if (e.k === "debris") { g.save(); g.globalAlpha = 1 - k; g.fillStyle = e.col; g.fillRect(px(e.x) - 5, py(e.y) - 5, 10, 10); g.restore(); }
        else if (e.k === "ring") { g.save(); g.globalAlpha = 1 - k; g.strokeStyle = e.col; g.lineWidth = 6; g.beginPath(); g.arc(px(e.x), py(e.y), 14 + k * 46, 0, 7); g.stroke(); g.restore(); }
        else if (e.k === "ghost") { g.save(); g.globalAlpha = 1 - k; emo(e.mon ? "💨" : "👻", px(e.x), py(e.y), 44); g.restore(); }
      }
    }
    function panel(p, side, ts) {
      const cx2 = side ? W - 95 : 95, x0 = cx2 - 88;
      g.fillStyle = "rgba(255,255,255,.86)"; A.rr(g, x0, 34, 176, 652, 26); g.fill();
      g.lineWidth = 6; g.strokeStyle = side ? "#f97316" : "#3b82f6"; A.rr(g, x0, 34, 176, 652, 26); g.stroke();
      txt(`${side ? "🟠" : "🔵"} ${(CPU && side) ? "الكمبيوتر" : "اللاعب " + (side + 1)}`, cx2, 66, 22, "#1e3a8a");
      A.drawChar(g, p.ch, cx2, 150, 104, { t: ts, walk: p.walk, fx: p.fx, happy: G.state === "stageEnd" && G.winner === p.i, frozen: p.frozen, dizzy: p.dizzy });
      txt(p.name, cx2, 222, 28, "#1e3a8a");
      if (COOP) { txt("❤️".repeat(clamp(G.hearts, 0, 9)), cx2, 262, G.hearts > 4 ? 17 : 22, "#e11d48"); txt("قلوب الفريق", cx2, 290, 16, "#64748b"); }
      else {
        for (let k = 0; k < 3; k++) { g.beginPath(); g.arc(cx2 - 44 + k * 44, 262, 17, 0, 7); g.fillStyle = k < p.kills ? "#f59e0b" : "#e2e8f0"; g.fill(); g.lineWidth = 3; g.strokeStyle = k < p.kills ? "#b45309" : "#cbd5e1"; g.stroke(); if (k < p.kills) emo("💥", cx2 - 44 + k * 44, 262, 20); }
        txt(`🏆 ${wins[side]} مراحل`, cx2, 300, 20, "#92400e");
      }
      const row = (y, label) => txt(label, cx2, y, 22, "#334155");
      row(346, `💣 قنابل ${p.maxB}`); row(376, `🔥 المدى ${p.range}`); row(406, `👟 السرعة ${Math.round((p.speed - 4) / 0.45) + 1}`);
      row(436, `${p.kick ? "🦵 تركل القنابل" : "🦵 —"}   ${p.shield ? "🛡️×" + p.shield : ""}`);
      g.fillStyle = "#f1f5f9"; A.rr(g, x0 + 10, 462, 156, 96, 16); g.fill();
      if (p.sp) { A.drawWeapon(g, p.sp.type, cx2 - 46, 508, 54, ts); txt(`×${p.sp.n}`, cx2 + 8, 504, 28, "#7c3aed"); txt(WP[p.sp.type].name, cx2, 545, 16, "#334155"); }
      else txt("لا سلاح خاص", cx2, 510, 18, "#94a3b8");
      const hints = side === 0 || CPU ? ["الأسهم · Enter قنبلة", "Shift سلاح خاص"] : ["W A S D · مسافة قنبلة", "Q سلاح خاص"];
      txt(hints[0], cx2, 586, 14, "#64748b", { w: 600 }); txt(hints[1], cx2, 608, 14, "#64748b", { w: 600 });
      txt("يد: السفلي قنبلة", cx2, 634, 14, "#64748b", { w: 600 }); txt("الأيسر/العلوي سلاح", cx2, 654, 14, "#64748b", { w: 600 });
    }
    function drawHud(ts) {
      panel(G.players[0], 0, ts); panel(G.players[1], 1, ts);
      g.fillStyle = "rgba(255,255,255,.88)"; A.rr(g, W / 2 - 250, 2, 500, 30, 15); g.fill();
      const mm = Math.floor(G.time / 60), ss = String(Math.floor(G.time % 60)).padStart(2, "0");
      const tail = COOP ? `👾 ${G.monsters.length}` : G.golden ? "⭐ الهدف الذهبي" : `⏱ ${mm}:${ss}`;
      txt(`${G.S.emo} ${G.tag ? G.tag : "المرحلة " + Math.min(stageNo + 1, 6) + "/6"} · ${G.S.name} · ${tail}`, W / 2, 18, 19, "#1e3a8a");
      const m = G.msgs[G.msgs.length - 1];
      if (m) {
        g.save(); g.globalAlpha = Math.min(1, m.life * 2);
        g.font = `800 26px ${FONT}`; const w = g.measureText(m.t).width + 50;
        g.fillStyle = "rgba(15,23,42,.8)"; A.rr(g, W / 2 - w / 2, OY + 6, w, 40, 20); g.fill(); txt(m.t, W / 2, OY + 27, 26, "#fff");
        g.restore();
      }
    }
    function overlay(ts) {
      const dim = (a) => { g.fillStyle = `rgba(15,23,42,${a})`; g.fillRect(0, 0, W, H); };
      if (G.state === "intro") {
        dim(0.66);
        emo(G.S.emo, W / 2, 190, 110);
        txt(G.tag ? "⭐ مرحلة الحسم!" : `المرحلة ${Math.min(stageNo + 1, 6)} من 6`, W / 2, 285, 40, "#fde047", { stroke: "#1e293b" });
        txt(G.S.name, W / 2, 350, 62, "#fff", { stroke: "#1e293b" });
        const nw = G.newW;
        if (nw.length) {
          txt(nw.length > 1 ? "أسلحة جديدة!" : "سلاح جديد!", W / 2, 420, 30, "#f0abfc", { stroke: "#1e293b" });
          nw.forEach((k, i) => { const x = W / 2 + (i - (nw.length - 1) / 2) * 280; A.drawWeapon(g, k, x - 100, 476, 70, ts); txt(WP[k].name, x + 14, 466, 26, "#fff", { stroke: "#1e293b" }); txt(WP[k].desc, x + 14, 500, 17, "#e2e8f0", { w: 600 }); });
        } else if (G.si === 5 || G.tag) txt("كل الأسلحة والمقالب في الهدايا!", W / 2, 440, 28, "#e2e8f0");
        if (G.S.layout === "lava") txt("🌋 احذر الحمم: تتوهج ثم تنفجر!", W / 2, 548, 24, "#fed7aa");
        if (G.S.ice) txt("🧊 الأرض زلقة!", W / 2, 548, 24, "#bae6fd");
        if (G.S.layout === "candy") txt("🎡 السيور تدفعك: انتبه!", W / 2, 548, 24, "#fbcfe8");
        if (G.S.layout === "space") txt("🌀 البوابات تنقلك من مكان إلى مكان", W / 2, 548, 24, "#c7d2fe");
        if (COOP) txt("🤝 فجّرا كل الوحوش ثم قفا معاً على البوابة", W / 2, 592, 24, "#bbf7d0");
        else txt("🎯 أول من يفجّر خصمه 3 مرات يفوز بالمرحلة", W / 2, 592, 24, "#bbf7d0");
        const n = Math.ceil(3.4 - G.stT);
        if (G.stT > 0.5) txt(n > 0 ? String(n) : "", W / 2, 650, 64, "#fff", { stroke: "#be123c" });
      } else if (G.state === "stageEnd") {
        dim(0.5);
        if (G.winner === -1) { emo("🎉", W / 2, 250, 100); txt("أحسنتما! اكتملت المرحلة", W / 2, 370, 56, "#fde047", { stroke: "#1e293b" }); }
        else { const wp = G.players[G.winner]; A.drawChar(g, wp.ch, W / 2, 240, 150, { t: ts, happy: true }); txt(`فاز ${wp.name} بالمرحلة!`, W / 2, 370, 58, "#fde047", { stroke: "#1e293b" }); txt(`🏆 ${wins[0]} : ${wins[1]}`, W / 2, 440, 46, "#fff", { stroke: "#1e293b" }); }
        txt(stageNo + 1 >= 6 && (COOP || wins[0] !== wins[1]) ? "هذه كانت المرحلة الأخيرة!" : "الخريطة التالية بأسلحة جديدة...", W / 2, 510, 28, "#e2e8f0");
      } else if (G.state === "fail") {
        dim(0.55); emo("😵", W / 2, 250, 100); txt("انفجر الفريق! حاولا مرة أخرى", W / 2, 370, 52, "#fecaca", { stroke: "#1e293b" });
      }
      if (paused) {
        dim(0.6); txt("⏸️ استراحة", W / 2, 300, 72, "#fff", { stroke: "#1e293b" });
        txt("Enter أو الزر السفلي: أكمل اللعب", W / 2, 400, 32, "#fde047"); txt("Backspace أو الزر الأيمن: الخروج إلى القائمة", W / 2, 448, 28, "#e2e8f0");
      }
    }
    function draw(ts) {
      const S = G.S;
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      const gr = g.createLinearGradient(0, 0, 0, innerHeight); gr.addColorStop(0, S.sky[0]); gr.addColorStop(1, S.sky[1]);
      g.fillStyle = gr; g.fillRect(0, 0, innerWidth, innerHeight);
      g.setTransform(dpr * sc, 0, 0, dpr * sc, dpr * ox, dpr * oy);
      for (const d of G.deco) {
        const x = (d.x + ts * d.v / 1000 * (S.deco === "snow" ? 0.3 : 1)) % W, y = S.deco === "snow" || S.deco === "ember" ? (d.y + ts * d.v / 1000 * (S.deco === "ember" ? -2 : 2)) % H : d.y;
        g.globalAlpha = S.deco === "star" ? 0.5 + 0.5 * Math.sin(ts / 400 + d.x) : 0.7; g.fillStyle = S.deco === "ember" ? "#fdba74" : "#fff";
        g.beginPath(); g.arc(x, (y + H) % H, d.r * (S.deco === "cloud" || S.deco === "sun" ? 16 : 3), 0, 7); g.fill();
      }
      g.globalAlpha = 1;
      g.save();
      if (G.shake > 0) g.translate(rnd(-1, 1) * G.shake * 24, rnd(-1, 1) * G.shake * 24);
      g.fillStyle = "#0f172a"; A.rr(g, OX - 8, OY - 8, COLS * T + 16, ROWS * T + 16, 22); g.fill();
      drawWorld(ts);
      g.restore();
      drawHud(ts);
      overlay(ts);
    }
    function frame(ts) {
      const dt = Math.min(0.05, (ts - last) / 1000); last = ts; tms = ts;
      if (!paused && !frozenSim) update(dt);
      if (dead) return;
      draw(ts);
      raf = requestAnimationFrame(frame);
    }

    startStage(0);
    K.dbg = () => ({ G, wins, stageNo, p: G.players });
    K.dbgAct = { startStage, endStage, hurt, giftEffect, placeBomb, detonate, step: (dt) => update(dt), draw: (ts) => draw(ts), setStage: (n) => { stageNo = n; startStage(n); }, skipIntro: () => { G.state = "run"; G.stT = 0; }, aiOn: (i, lv) => { G.players[i].ai = { lv: LV[lv || "mid"], t: 0.3, path: [] }; }, freeze: (v) => { frozenSim = !!v; }, isPaused: () => paused };
    raf = requestAnimationFrame(frame);
  }

  // ---------------------------------------------------------------- نهاية المباراة
  function endScreen(r) {
    K.begin();
    const COOP = r.mode === "coop", CPU = r.mode === "cpu";
    const humanWon = COOP || !CPU || r.w === 0;
    if (!COOP) { if (CPU) { if (r.w === 0) save.cpu[r.lvl]++; } else save.wins[r.w]++; }
    else save.coop = Math.max(save.coop, 6);
    save.save();
    const wc = r.w >= 0 ? A.CHARS[r.ch[r.w]] : null;
    const title = COOP ? "فزتما معاً! 🏆" : CPU ? (r.w === 0 ? "فزت على الكمبيوتر! 🏆" : "فاز الكمبيوتر 🤖 هذه المرة!") : `فاز ${wc.name} بالمباراة! 🏆`;
    K.paint(`
      <div class="top">${K.backBtn()}<span></span><span class="pill">${COOP ? "🤝 معاً" : CPU ? `🤖 ${LV[r.lvl].emo} ${LV[r.lvl].name}` : "💥 ضد بعض"}</span></div>
      <h1 class="endh">${title}</h1>
      ${COOP ? `<div class="score">🌋 أنهيتما ${r.stages} مراحل</div>` : `<div class="score">${A.CHARS[r.ch[0]].name} ${r.wins[0]} : ${r.wins[1]} ${A.CHARS[r.ch[1]].name}</div>`}
      <canvas class="hero" width="400" height="200"></canvas>
      <div class="sub">${humanWon ? "أحسنتم! 🎉" : "حاول مرة أخرى، ستفوز في المرة القادمة 💪"}</div>
      <div class="nav">
        <button class="btn f go" ${K.act("again", () => K.replace(charScreen, r.mode, r.lvl))}><span class="emo">🔁</span> مباراة جديدة</button>
        <button class="btn f" ${K.act("home", K.home)}><span class="emo">🏠</span> القائمة</button>
      </div>
      ${K.HELP}`, "again");
    K.sfx.win(); K.confetti(humanWon ? 40 : 12);
    const c = K.app.querySelector(".hero"), x = c.getContext("2d");
    let raf = 0;
    const loop = (t) => {
      x.clearRect(0, 0, 400, 200);
      if (COOP) { A.drawChar(x, A.CHARS[r.ch[0]], 140, 120, 120, { t, happy: true }); A.drawChar(x, A.CHARS[r.ch[1]], 260, 120, 120, { t: t + 300, happy: true }); }
      else { A.drawChar(x, A.CHARS[r.ch[r.w]], 200, 120, 140, { t, happy: true }); }
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    K.mode = { stop: () => cancelAnimationFrame(raf) };
  }

  // ---------------------------------------------------------------- أصوات
  function boom(v) {
    const c = K.audioCtx(); if (!c) return;
    try {
      const n = Math.floor(c.sampleRate * 0.35), buf = c.createBuffer(1, n, c.sampleRate), a = buf.getChannelData(0);
      for (let i = 0; i < n; i++) a[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2;
      const s = c.createBufferSource(), f = c.createBiquadFilter(), gn = c.createGain();
      s.buffer = buf; f.type = "lowpass"; f.frequency.value = 500; gn.gain.value = v;
      s.connect(f).connect(gn).connect(c.destination); s.start();
    } catch {}
  }

  K.start(homeScreen);
})();
