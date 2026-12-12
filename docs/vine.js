/* البند 89: عريشة العنب على جانب الصفحة (أسلوب HOME ANAB): جذع في الأسفل، وغصن يصعد إلى الأعلى بأوراق وعناقيد.
   رسم SVG يُبنى حسب طول الشاشة، بلا صور ولا مكتبات. زخرفة فقط: aria-hidden ولا يلتقط اللمس. */
(function () {
  var NS = 'http://www.w3.org/2000/svg';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var css = document.createElement('style');
  css.textContent =
    '.vine{position:fixed;top:0;bottom:0;inset-inline-start:0;width:var(--vw,96px);z-index:4;pointer-events:none}' +
    '.vine svg{display:block;width:100%;height:100%;overflow:visible}' +
    '.vine .stem{stroke-dasharray:var(--len);stroke-dashoffset:var(--len);animation:vgrow 2.4s ease-out .2s forwards}' +
    '.vine .lf,.vine .gr{opacity:0;transform-box:fill-box;transform-origin:center;animation:vpop .5s ease-out forwards}' +
    '@keyframes vgrow{to{stroke-dashoffset:0}}' +
    '@keyframes vpop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:scale(1)}}' +
    '.vine .sway{transform-box:fill-box;transform-origin:top center;animation:vsway 5s ease-in-out infinite alternate}' +
    '@keyframes vsway{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}' +
    '@media (prefers-reduced-motion:reduce){.vine .stem{animation:none;stroke-dashoffset:0}.vine .lf,.vine .gr{animation:none;opacity:1}.vine .sway{animation:none}}' +
    /* الهاتف: غصن أنحف، والمحتوى يبتعد عنه قليلاً */
    '@media (max-width:760px){.vine{--vw:34px}body{padding-inline-start:30px}}' +
    '@media (min-width:761px) and (max-width:1250px){body{padding-inline-start:70px}}';
  document.head.appendChild(css);

  var box = document.createElement('div');
  box.className = 'vine'; box.setAttribute('aria-hidden', 'true');
  document.body.appendChild(box);

  function el(n, a) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); return e; }

  function defs(svg) {
    var d = el('defs', {});
    [['vg0', '#e9d5ff', '#a855f7', '#581c87'], ['vg1', '#d8b4fe', '#9333ea', '#4c1d95'], ['vg2', '#c084fc', '#7e22ce', '#3b0764']].forEach(function (c) {
      var g = el('radialGradient', { id: c[0], cx: '35%', cy: '30%', r: '75%' });
      g.appendChild(el('stop', { offset: '0', 'stop-color': c[1] }));
      g.appendChild(el('stop', { offset: '.55', 'stop-color': c[2] }));
      g.appendChild(el('stop', { offset: '1', 'stop-color': c[3] }));
      d.appendChild(g);
    });
    var bark = el('linearGradient', { id: 'vbark', x1: '0', x2: '1' });
    bark.appendChild(el('stop', { offset: '0', 'stop-color': '#5b3a1e' }));
    bark.appendChild(el('stop', { offset: '.5', 'stop-color': '#8b5a2b' }));
    bark.appendChild(el('stop', { offset: '1', 'stop-color': '#4a2e17' }));
    d.appendChild(bark);
    svg.appendChild(d);
  }

  // ورقة عنب (خمسة فصوص) بحجم s، مدارة بزاوية r
  function leaf(x, y, s, r, delay) {
    // الموضع في مجموعة خارجية، والحركة في الداخلية (تحويل CSS يلغي تحويل SVG في العنصر نفسه)
    var pos = el('g', { transform: 'translate(' + x + ' ' + y + ') rotate(' + r + ') scale(' + s + ')' });
    var g = el('g', { class: 'lf', style: 'animation-delay:' + delay + 's' }); pos.appendChild(g);
    g.appendChild(el('path', {
      d: 'M0 0 C-6-4-14-4-18 2 C-24 0-28 6-24 12 C-30 16-26 24-18 22 C-16 30-6 30-2 24 C2 30 12 30 14 22 C22 24 26 16 20 12 C24 6 20 0 14 2 C10-4 4-4 0 0 Z',
      fill: '#22c55e', stroke: '#15803d', 'stroke-width': '1.6', 'stroke-linejoin': 'round'
    }));
    g.appendChild(el('path', { d: 'M0 2 L0 22 M0 10 L-14 6 M0 10 L14 6 M0 16 L-12 18 M0 16 L12 18', stroke: '#15803d', 'stroke-width': '1.2', fill: 'none', 'stroke-linecap': 'round' }));
    return pos;
  }

  // عنقود عنب معلّق من (x,y)
  function cluster(x, y, s, delay) {
    var pos = el('g', { transform: 'translate(' + x + ' ' + y + ') scale(' + s + ')' });
    var g = el('g', { class: 'gr', style: 'animation-delay:' + delay + 's' }); pos.appendChild(g);
    var sw = el('g', { class: 'sway' });
    sw.appendChild(el('path', { d: 'M0 0 Q2 6 0 12', stroke: '#6b4423', 'stroke-width': '2.4', fill: 'none', 'stroke-linecap': 'round' }));
    var rows = [[-10, 0, 10], [-15, -5, 5, 15], [-10, 0, 10], [-5, 5], [0]], r = 6.2, i = 0;
    rows.forEach(function (row, j) {
      row.forEach(function (dx) {
        sw.appendChild(el('circle', { cx: dx, cy: 18 + j * 10, r: r, fill: 'url(#vg' + (i++ % 3) + ')' }));
        sw.appendChild(el('circle', { cx: dx - 2, cy: 16 + j * 10, r: 1.6, fill: '#fff', opacity: '.55' }));
      });
    });
    g.appendChild(sw);
    return pos;
  }

  function draw() {
    box.textContent = '';
    var W = box.clientWidth || 96, H = window.innerHeight, small = W < 60;
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, preserveAspectRatio: 'none' });
    defs(svg);
    var rtl = getComputedStyle(document.documentElement).direction === 'rtl';
    var flip = el('g', { transform: rtl ? 'translate(' + W + ' 0) scale(-1 1)' : '' });   // الحافة دائماً عند x=0
    svg.appendChild(flip);

    var cx = W * 0.42, amp = small ? 5 : 12, base = H - (small ? 40 : 90), top = small ? 70 : 64;
    // الجذع في الأسفل
    var tw = small ? 10 : 22;
    flip.appendChild(el('path', {
      d: 'M' + (cx - tw) + ' ' + H + ' C' + (cx - tw * .6) + ' ' + (H - 40) + ' ' + (cx - tw * .4) + ' ' + (base + 20) + ' ' + (cx - 3) + ' ' + base +
        ' L' + (cx + 3) + ' ' + base + ' C' + (cx + tw * .5) + ' ' + (base + 20) + ' ' + (cx + tw * .7) + ' ' + (H - 40) + ' ' + (cx + tw * 1.2) + ' ' + H + ' Z',
      fill: 'url(#vbark)'
    }));
    // الغصن يصعد متموّجاً ثم ينحني عند الأعلى (العريشة)
    var pts = [], y;
    for (y = base; y >= top; y -= 8) pts.push([cx + amp * Math.sin((base - y) / 70), y]);
    var d = 'M' + pts.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L');
    d += ' Q' + (cx + 6) + ' ' + (top - 30) + ' ' + (W + 4) + ' ' + (top - 26);
    var len = 0; for (var i = 1; i < pts.length; i++) len += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    len += W + 40;
    var stem = el('path', { class: 'stem', d: d, fill: 'none', stroke: '#6b4423', 'stroke-width': small ? 3.5 : 6, 'stroke-linecap': 'round', style: '--len:' + Math.ceil(len) });
    flip.appendChild(stem);
    // محلاق صغير ملتفّ
    var tend = function (x, y2, sgn) {
      flip.appendChild(el('path', { class: 'lf', d: 'M' + x + ' ' + y2 + ' q' + (8 * sgn) + ' -6 ' + (6 * sgn) + ' -14 q-2 -6 ' + (-6 * sgn) + ' -3 q-2 4 ' + (2 * sgn) + ' 6', fill: 'none', stroke: '#16a34a', 'stroke-width': 1.6, style: 'animation-delay:1.4s' }));
    };
    // أوراق وعناقيد على طول الغصن (من الأسفل إلى الأعلى، فتظهر كأنها تنمو)
    var step = small ? 70 : 95, k = 0;
    for (y = base - 30; y > top + 20; y -= step, k++) {
      var x = cx + amp * Math.sin((base - y) / 70), side = k % 2 ? 1 : -1, t = 0.3 + 2.0 * (base - y) / (base - top);
      if (!reduce) t = Math.max(0.2, t);
      flip.appendChild(leaf(x + side * (small ? 6 : 14), y, small ? .5 : .95, side * 35 - 10, t));
      if (k % 3 === 1) flip.appendChild(cluster(x - side * (small ? 4 : 10), y + 6, small ? .55 : 1, t + .2));
      if (!small && k % 4 === 2) tend(x - side * 6, y - 20, -side);
    }
    // عند الأعلى: أوراق وعنقود على العريشة
    flip.appendChild(leaf(W * .7, top - 24, small ? .45 : .8, 80, 2.4));
    if (!small) flip.appendChild(cluster(W * .55, top - 16, .9, 2.5));
    box.appendChild(svg);
  }

  var t;
  draw();
  window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(draw, 150); });
})();
