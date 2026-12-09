// المفجّرون — الرسوم (كلها أصلية بأشكال canvas: شخصيات، قنابل، ألغام، هدايا، وحوش)
(() => {
  "use strict";
  const A = (window.BMART = {});
  const TAU = Math.PI * 2;

  function rr(g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  }
  function circ(g, x, y, r, fill, stroke, lw) {
    g.beginPath(); g.arc(x, y, r, 0, TAU);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.lineWidth = lw || 2; g.strokeStyle = stroke; g.stroke(); }
  }
  A.rr = rr; A.circ = circ;

  // ---------------------------------------------------------------- الشخصيات
  A.CHARS = [
    { id: "ninja", name: "النينجا", body: "#1f2937", skin: "#fcd9b6", acc: "#ef4444" },
    { id: "knight", name: "الفارس", body: "#64748b", skin: "#fcd9b6", acc: "#ef4444" },
    { id: "wizard", name: "الساحر", body: "#7c3aed", skin: "#fcd9b6", acc: "#fbbf24" },
    { id: "robot", name: "روبو", body: "#94a3b8", skin: "#cbd5e1", acc: "#22d3ee" },
    { id: "girl", name: "نور", body: "#ec4899", skin: "#fcd9b6", acc: "#f9a8d4" },
    { id: "boy", name: "سامي", body: "#2563eb", skin: "#fcd9b6", acc: "#16a34a" },
  ];

  // s = قطر الشخصية بالبكسل. o: { fx, fy, walk, t, spin, frozen, dizzy, shield, happy, dead }
  A.drawChar = (g, ch, x, y, s, o = {}) => {
    g.save(); g.translate(x, y);
    const t = o.t || 0;
    const bob = Math.sin(o.walk || 0) * s * 0.035 + (o.happy ? -Math.abs(Math.sin(t / 130)) * s * 0.18 : 0);
    // الظل
    g.fillStyle = "rgba(0,0,0,.22)"; g.beginPath(); g.ellipse(0, s * 0.43, s * 0.34, s * 0.09, 0, 0, TAU); g.fill();
    if (o.spin) g.rotate(o.spin);
    const step = Math.sin(o.walk || 0) * s * 0.07;
    // القدمان
    circ(g, -s * 0.16, s * 0.4 + step * 0.5, s * 0.11, "#1e293b"); circ(g, s * 0.16, s * 0.4 - step * 0.5, s * 0.11, "#1e293b");
    // الجسم
    rr(g, -s * 0.3, s * 0.04 + bob, s * 0.6, s * 0.4, s * 0.16); g.fillStyle = ch.body; g.fill();
    g.lineWidth = s * 0.03; g.strokeStyle = "rgba(0,0,0,.35)"; g.stroke();
    // اليدان
    circ(g, -s * 0.33, s * 0.2 + bob + step, s * 0.08, ch.skin); circ(g, s * 0.33, s * 0.2 + bob - step, s * 0.08, ch.skin);
    // الرأس
    const hy = -s * 0.13 + bob, hr = s * 0.34;
    const robot = ch.id === "robot";
    if (robot) { rr(g, -hr, hy - hr * 0.95, hr * 2, hr * 1.9, s * 0.1); g.fillStyle = ch.skin; g.fill(); g.lineWidth = s * 0.03; g.strokeStyle = "#475569"; g.stroke(); }
    else if (ch.id === "ninja") { circ(g, 0, hy, hr, "#111827"); rr(g, -hr * 0.82, hy - hr * 0.3, hr * 1.64, hr * 0.78, s * 0.1); g.fillStyle = ch.skin; g.fill(); }
    else circ(g, 0, hy, hr, ch.skin, "rgba(0,0,0,.3)", s * 0.03);
    // العينان تنظران في اتجاه الحركة
    const ex = (o.fx || 0) * s * 0.035, ey = (o.fy || 0) * s * 0.03 + (o.fy ? 0 : s * 0.01);
    for (const sx of [-1, 1]) {
      const px = sx * s * 0.125;
      if (robot) { rr(g, px - s * 0.06, hy - s * 0.07 + ey, s * 0.12, s * 0.12, s * 0.03); g.fillStyle = ch.acc; g.fill(); }
      else {
        circ(g, px, hy - s * 0.02, s * 0.085, "#fff", "#1e293b", s * 0.015);
        if (o.dead || o.frozen > 0) { g.strokeStyle = "#1e293b"; g.lineWidth = s * 0.03; g.beginPath(); g.moveTo(px - s * 0.04, hy - s * 0.06); g.lineTo(px + s * 0.04, hy + s * 0.02); g.moveTo(px + s * 0.04, hy - s * 0.06); g.lineTo(px - s * 0.04, hy + s * 0.02); g.stroke(); }
        else circ(g, px + ex, hy - s * 0.02 + ey, s * 0.045, "#1e293b");
      }
    }
    // الفم
    g.strokeStyle = "#7f1d1d"; g.lineWidth = s * 0.03; g.lineCap = "round"; g.beginPath();
    if (o.dizzy > 0 || o.frozen > 0) { g.moveTo(-s * 0.07, hy + s * 0.15); g.lineTo(s * 0.07, hy + s * 0.15); }
    else g.arc(0, hy + s * 0.07, s * 0.09, 0.15 * Math.PI, 0.85 * Math.PI);
    g.stroke();
    if (!robot && ch.id !== "ninja") { circ(g, -s * 0.22, hy + s * 0.07, s * 0.05, "rgba(244,114,182,.55)"); circ(g, s * 0.22, hy + s * 0.07, s * 0.05, "rgba(244,114,182,.55)"); }
    // الإكسسوار
    const top = hy - hr;
    switch (ch.id) {
      case "ninja":
        g.fillStyle = ch.acc; g.fillRect(-hr, hy - hr * 0.42, hr * 2, hr * 0.26);
        g.beginPath(); g.moveTo(hr, hy - hr * 0.3); g.quadraticCurveTo(hr + s * 0.22, hy - hr * 0.5 + Math.sin(t / 120) * s * 0.04, hr + s * 0.3, hy + hr * 0.05 + Math.sin(t / 140) * s * 0.05); g.lineWidth = s * 0.07; g.strokeStyle = ch.acc; g.stroke();
        break;
      case "knight":
        g.beginPath(); g.arc(0, hy, hr * 1.02, Math.PI, TAU); g.closePath(); g.fillStyle = "#94a3b8"; g.fill(); g.lineWidth = s * 0.025; g.strokeStyle = "#475569"; g.stroke();
        g.fillStyle = "#475569"; g.fillRect(-hr * 0.7, hy - hr * 0.2, hr * 1.4, hr * 0.14);
        g.beginPath(); g.moveTo(0, top); g.quadraticCurveTo(s * 0.12, top - s * 0.2 + Math.sin(t / 200) * s * 0.02, s * 0.26, top - s * 0.04); g.lineWidth = s * 0.08; g.strokeStyle = ch.acc; g.stroke();
        break;
      case "wizard":
        g.beginPath(); g.moveTo(-hr * 1.1, top + s * 0.1); g.lineTo(0, top - s * 0.42); g.lineTo(hr * 1.1, top + s * 0.1); g.closePath(); g.fillStyle = "#6d28d9"; g.fill();
        g.fillStyle = ch.acc; g.fillRect(-hr * 1.1, top + s * 0.02, hr * 2.2, s * 0.08);
        circ(g, 0, top - s * 0.16, s * 0.05, ch.acc);
        g.fillStyle = "#f8fafc"; g.beginPath(); g.moveTo(-hr * 0.6, hy + s * 0.13); g.quadraticCurveTo(0, hy + s * 0.46, hr * 0.6, hy + s * 0.13); g.quadraticCurveTo(0, hy + s * 0.2, -hr * 0.6, hy + s * 0.13); g.fill();
        break;
      case "robot":
        g.fillStyle = "#475569"; g.fillRect(-s * 0.015, top - s * 0.14, s * 0.03, s * 0.14); circ(g, 0, top - s * 0.16, s * 0.05 + Math.sin(t / 150) * s * 0.008, ch.acc);
        break;
      case "girl":
        g.beginPath(); g.arc(0, hy - hr * 0.1, hr * 1.04, Math.PI * 1.02, Math.PI * 1.98); g.fillStyle = "#7c2d12"; g.fill();
        for (const sx of [-1, 1]) { const bx = sx * hr * 0.88, by = hy - hr * 0.62; g.fillStyle = ch.acc; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + sx * s * 0.16, by - s * 0.09); g.lineTo(bx + sx * s * 0.16, by + s * 0.09); g.closePath(); g.fill(); circ(g, bx, by, s * 0.04, "#db2777"); }
        break;
      case "boy":
        g.beginPath(); g.arc(0, hy - hr * 0.08, hr * 1.04, Math.PI, TAU); g.closePath(); g.fillStyle = "#1d4ed8"; g.fill();
        g.fillStyle = "#1e40af"; g.beginPath(); g.ellipse(hr * 0.55, hy - hr * 0.1, hr * 0.62, hr * 0.17, 0, 0, TAU); g.fill();
        circ(g, 0, top + s * 0.03, s * 0.035, ch.acc);
        break;
    }
    g.restore();
    // حالات
    if (o.frozen > 0) { g.save(); g.globalAlpha = 0.55; rr(g, x - s * 0.42, y - s * 0.5, s * 0.84, s * 1.0, s * 0.12); g.fillStyle = "#bae6fd"; g.fill(); g.lineWidth = 3; g.strokeStyle = "#e0f2fe"; g.stroke(); g.restore(); }
    if (o.dizzy > 0) { g.font = `${s * 0.26}px "Noto Color Emoji", sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; for (let k = 0; k < 3; k++) { const a = t / 260 + (k * TAU) / 3; g.fillText("⭐", x + Math.cos(a) * s * 0.34, y - s * 0.56 + Math.sin(a) * s * 0.09); } }
    if (o.shield > 0) { g.save(); g.globalAlpha = 0.45 + Math.sin(t / 120) * 0.1; circ(g, x, y, s * 0.56, "rgba(125,211,252,.35)", "#38bdf8", 3); g.restore(); }
  };

  // ---------------------------------------------------------------- القنابل
  // type: normal | mega | ice | dizzy | cluster | mini. s = حجم الخلية. k = الوقت المتبقي/الكلي (0..1) للنبض
  A.drawBomb = (g, type, x, y, s, t, k) => {
    k = k === undefined ? 1 : k;
    const pulse = 1 + 0.07 * Math.sin(t * (0.014 + (1 - k) * 0.03));
    let r = s * 0.34, col = "#1f2937", hi = "#64748b";
    if (type === "mega") { r = s * 0.42; col = "#7f1d1d"; hi = "#fca5a5"; }
    else if (type === "ice") { col = "#0ea5e9"; hi = "#e0f2fe"; }
    else if (type === "dizzy") { col = "#7c3aed"; hi = "#ddd6fe"; }
    else if (type === "cluster") { col = "#14532d"; hi = "#86efac"; }
    else if (type === "mini") { r = s * 0.22; }
    g.save(); g.translate(x, y); g.scale(pulse, pulse);
    g.fillStyle = "rgba(0,0,0,.2)"; g.beginPath(); g.ellipse(0, r * 0.95, r * 0.95, r * 0.28, 0, 0, TAU); g.fill();
    circ(g, 0, 0, r, col, "rgba(0,0,0,.4)", 2);
    circ(g, -r * 0.35, -r * 0.35, r * 0.28, hi);
    if (type === "ice") { g.strokeStyle = "#fff"; g.lineWidth = 3; for (let a = 0; a < 3; a++) { g.beginPath(); g.moveTo(Math.cos(a * 1.047) * r * 0.7, Math.sin(a * 1.047) * r * 0.7); g.lineTo(-Math.cos(a * 1.047) * r * 0.7, -Math.sin(a * 1.047) * r * 0.7); g.stroke(); } }
    if (type === "dizzy") { g.strokeStyle = "#fff"; g.lineWidth = 3; g.beginPath(); for (let a = 0; a < 11; a += 0.4) g.lineTo(Math.cos(a + t / 300) * a * r * 0.07, Math.sin(a + t / 300) * a * r * 0.07); g.stroke(); }
    if (type === "cluster") for (const [dx, dy] of [[0.45, 0.1], [-0.2, 0.5], [0.25, 0.5], [-0.5, 0.05]]) circ(g, dx * r, dy * r, r * 0.16, "#bbf7d0");
    if (type === "mega") { g.fillStyle = "#fde047"; g.font = `800 ${r}px Baloo, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("!", r * 0.1, r * 0.1); }
    // الفتيل
    g.strokeStyle = "#a16207"; g.lineWidth = 3; g.lineCap = "round"; g.beginPath(); g.moveTo(0, -r); g.quadraticCurveTo(r * 0.4, -r * 1.3, r * 0.6, -r * 1.25); g.stroke();
    const f = (t / 60) % 3;
    circ(g, r * 0.62, -r * 1.27, r * (0.2 + 0.08 * Math.sin(t / 50)), f < 1 ? "#fde047" : f < 2 ? "#fb923c" : "#fff");
    g.restore();
  };

  // أيقونة سلاح للوحة اللاعب
  A.drawWeapon = (g, type, x, y, s, t) => A.drawBomb(g, type === "mine" || type === "banana" ? "normal" : type, x, y, s, t || 0, 1);

  // ألغام وقشور الموز. visible = كامل الظهور (لصاحبها)، وإلا نصف شفاف
  A.drawTrap = (g, tr, x, y, s, t, visible) => {
    g.save(); g.translate(x, y); g.globalAlpha = visible ? 1 : 0.3 + Math.sin(t / 300) * 0.05;
    if (tr.k === "mine") {
      const armed = tr.arm <= 0;
      g.fillStyle = "rgba(0,0,0,.2)"; g.beginPath(); g.ellipse(0, s * 0.16, s * 0.3, s * 0.09, 0, 0, TAU); g.fill();
      for (let a = 0; a < 8; a++) { const an = (a * TAU) / 8; g.fillStyle = "#475569"; g.beginPath(); g.arc(Math.cos(an) * s * 0.28, Math.sin(an) * s * 0.17, s * 0.045, 0, TAU); g.fill(); }
      g.beginPath(); g.ellipse(0, 0, s * 0.26, s * 0.17, 0, 0, TAU); g.fillStyle = "#64748b"; g.fill(); g.lineWidth = 2; g.strokeStyle = "#334155"; g.stroke();
      circ(g, 0, 0, s * 0.07, armed ? (Math.sin(t / 160) > 0 ? "#ef4444" : "#7f1d1d") : "#fde047");
    } else {
      g.font = `${s * 0.62}px "Noto Color Emoji", sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("🍌", 0, 0);
    }
    g.restore();
  };

  // هدية
  A.drawGift = (g, x, y, s, t, seed) => {
    const b = Math.sin(t / 220 + seed) * s * 0.04;
    g.save(); g.translate(x, y + b);
    g.fillStyle = "rgba(0,0,0,.2)"; g.beginPath(); g.ellipse(0, s * 0.3 - b, s * 0.26, s * 0.07, 0, 0, TAU); g.fill();
    rr(g, -s * 0.27, -s * 0.12, s * 0.54, s * 0.4, s * 0.06); g.fillStyle = "#ec4899"; g.fill(); g.lineWidth = 2; g.strokeStyle = "#9d174d"; g.stroke();
    rr(g, -s * 0.3, -s * 0.24, s * 0.6, s * 0.15, s * 0.05); g.fillStyle = "#f472b6"; g.fill(); g.stroke();
    g.fillStyle = "#fde047"; g.fillRect(-s * 0.04, -s * 0.24, s * 0.08, s * 0.52);
    g.beginPath(); g.ellipse(-s * 0.1, -s * 0.3, s * 0.1, s * 0.06, -0.4, 0, TAU); g.ellipse(s * 0.1, -s * 0.3, s * 0.1, s * 0.06, 0.4, 0, TAU); g.fill();
    const sp = (t / 400 + seed) % 1;
    g.globalAlpha = 1 - sp; g.fillStyle = "#fff"; g.font = `${s * 0.22}px "Noto Color Emoji", sans-serif`; g.textAlign = "center"; g.fillText("✨", s * 0.22, -s * 0.28 - sp * s * 0.15);
    g.restore();
  };

  // وحش مضحك: blob أخضر أو chaser أحمر غاضب
  A.drawMonster = (g, m, x, y, s, t) => {
    g.save(); g.translate(x, y);
    const w = Math.sin(t / 130 + m.x * 3) * s * 0.03;
    g.fillStyle = "rgba(0,0,0,.2)"; g.beginPath(); g.ellipse(0, s * 0.36, s * 0.3, s * 0.08, 0, 0, TAU); g.fill();
    const chaser = m.type === "chaser", body = chaser ? "#ef4444" : "#84cc16", dark = chaser ? "#991b1b" : "#4d7c0f";
    g.beginPath(); g.moveTo(-s * 0.32, s * 0.34);
    g.bezierCurveTo(-s * 0.4, -s * 0.2 + w, -s * 0.2, -s * 0.42, 0, -s * 0.42 + w);
    g.bezierCurveTo(s * 0.2, -s * 0.42, s * 0.4, -s * 0.2 + w, s * 0.32, s * 0.34);
    g.closePath(); g.fillStyle = body; g.fill(); g.lineWidth = 3; g.strokeStyle = dark; g.stroke();
    if (chaser) { g.fillStyle = dark; for (const sx of [-1, 0, 1]) { g.beginPath(); g.moveTo(sx * s * 0.17 - s * 0.06, -s * 0.38); g.lineTo(sx * s * 0.17, -s * 0.52); g.lineTo(sx * s * 0.17 + s * 0.06, -s * 0.38); g.fill(); } }
    for (const sx of [-1, 1]) { circ(g, sx * s * 0.13, -s * 0.1, s * 0.1, "#fff", dark, 2); circ(g, sx * s * 0.13 + (m.dx || 0) * 2, -s * 0.09 + (m.dy || 0) * 2, s * 0.05, "#111827"); }
    if (chaser) { g.strokeStyle = dark; g.lineWidth = 4; g.beginPath(); g.moveTo(-s * 0.24, -s * 0.24); g.lineTo(-s * 0.06, -s * 0.18); g.moveTo(s * 0.24, -s * 0.24); g.lineTo(s * 0.06, -s * 0.18); g.stroke(); }
    g.fillStyle = "#7f1d1d"; g.beginPath(); g.ellipse(0, s * 0.12, s * 0.12, s * 0.07 + Math.abs(w) * 0.5, 0, 0, TAU); g.fill();
    g.fillStyle = "#fb7185"; g.beginPath(); g.ellipse(s * 0.04, s * 0.2 + w, s * 0.05, s * 0.07, 0, 0, TAU); g.fill();
    if (m.frozen > 0) { g.globalAlpha = 0.5; rr(g, -s * 0.38, -s * 0.46, s * 0.76, s * 0.84, s * 0.1); g.fillStyle = "#bae6fd"; g.fill(); }
    g.restore();
  };
})();
