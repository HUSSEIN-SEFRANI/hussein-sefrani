/* البند 89: عريشة العنب على طرفي الصفحة (أسلوب HOME ANAB).
   الغصن يمتد مع الصفحة كلها: كلما نزل الزائر يرى أغصاناً جديدة بأوراق وعناقيد، وفي آخر الصفحة جذع الشجرة.
   SVG يُبنى حسب طول الصفحة، بلا صور ولا مكتبات. زخرفة فقط: aria-hidden ولا يلتقط اللمس. */
(function () {
  var NS = 'http://www.w3.org/2000/svg';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var css = document.createElement('style');
  css.textContent =
    '.vine{position:absolute;top:0;width:var(--vw,92px);z-index:4;pointer-events:none}' +
    '.vine.s0{left:0}.vine.s1{right:0}' +
    '.vine svg{display:block;width:100%;height:100%;overflow:visible}' +
    '.vine .br{opacity:0;transform-box:fill-box;transform-origin:var(--o,left) center;transform:scale(.2) rotate(var(--r0,-20deg));transition:opacity .6s ease-out,transform .9s cubic-bezier(.2,1.4,.4,1)}' +
    '.vine .br.in{opacity:1;transform:none}' +
    '.vine .sway{transform-box:fill-box;transform-origin:top center;animation:vsway 5s ease-in-out infinite alternate}' +
    '@keyframes vsway{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}' +
    '@media (prefers-reduced-motion:reduce){.vine .br{opacity:1;transform:none;transition:none}.vine .sway{animation:none}}' +
    'body{position:relative}' +
    '@media (max-width:760px){.vine{--vw:30px}body{padding-inline:26px}}' +
    '@media (min-width:761px) and (max-width:1250px){body{padding-inline:64px}}';
  document.head.appendChild(css);

  function el(n, a) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); return e; }

  function defs(svg, p) {
    var d = el('defs', {});
    [['0', '#e9d5ff', '#a855f7', '#581c87'], ['1', '#d8b4fe', '#9333ea', '#4c1d95'], ['2', '#c084fc', '#7e22ce', '#3b0764']].forEach(function (c) {
      var g = el('radialGradient', { id: p + 'g' + c[0], cx: '35%', cy: '30%', r: '75%' });
      g.appendChild(el('stop', { offset: '0', 'stop-color': c[1] }));
      g.appendChild(el('stop', { offset: '.55', 'stop-color': c[2] }));
      g.appendChild(el('stop', { offset: '1', 'stop-color': c[3] }));
      d.appendChild(g);
    });
    var bark = el('linearGradient', { id: p + 'bark', x1: '0', x2: '1' });
    bark.appendChild(el('stop', { offset: '0', 'stop-color': '#4a2e17' }));
    bark.appendChild(el('stop', { offset: '.5', 'stop-color': '#8b5a2b' }));
    bark.appendChild(el('stop', { offset: '1', 'stop-color': '#4a2e17' }));
    d.appendChild(bark);
    svg.appendChild(d);
  }

  function leaf(x, y, s, r) {
    var g = el('g', { transform: 'translate(' + x + ' ' + y + ') rotate(' + r + ') scale(' + s + ')' });
    g.appendChild(el('path', {
      d: 'M0 0 C-6-4-14-4-18 2 C-24 0-28 6-24 12 C-30 16-26 24-18 22 C-16 30-6 30-2 24 C2 30 12 30 14 22 C22 24 26 16 20 12 C24 6 20 0 14 2 C10-4 4-4 0 0 Z',
      fill: '#22c55e', stroke: '#15803d', 'stroke-width': '1.6', 'stroke-linejoin': 'round'
    }));
    g.appendChild(el('path', { d: 'M0 2 L0 22 M0 10 L-14 6 M0 10 L14 6 M0 16 L-12 18 M0 16 L12 18', stroke: '#15803d', 'stroke-width': '1.2', fill: 'none', 'stroke-linecap': 'round' }));
    return g;
  }

  function cluster(x, y, s, p) {
    var g = el('g', { transform: 'translate(' + x + ' ' + y + ') scale(' + s + ')' });
    var sw = el('g', { class: 'sway' });
    sw.appendChild(el('path', { d: 'M0 0 Q2 6 0 12', stroke: '#6b4423', 'stroke-width': '2.4', fill: 'none', 'stroke-linecap': 'round' }));
    var rows = [[-10, 0, 10], [-15, -5, 5, 15], [-10, 0, 10], [-5, 5], [0]], i = 0;
    rows.forEach(function (row, j) {
      row.forEach(function (dx) {
        sw.appendChild(el('circle', { cx: dx, cy: 18 + j * 10, r: 6.2, fill: 'url(#' + p + 'g' + (i++ % 3) + ')' }));
        sw.appendChild(el('circle', { cx: dx - 2, cy: 16 + j * 10, r: 1.6, fill: '#fff', opacity: '.55' }));
      });
    });
    g.appendChild(sw);
    return g;
  }

  var boxes = [], branches = [];

  // غصن واحد على طرف (side 0 = يسار، 1 = يمين؛ الرسم دائماً من الحافة x=0 ثم يُقلب)
  function build(side, H) {
    var box = document.createElement('div');
    box.className = 'vine s' + side; box.setAttribute('aria-hidden', 'true');
    box.style.height = H + 'px';
    document.body.appendChild(box);
    boxes.push(box);
    var W = box.clientWidth || 92, small = W < 60, p = 'v' + side;
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, preserveAspectRatio: 'none' });
    defs(svg, p);
    var g = el('g', { transform: side ? 'translate(' + W + ' 0) scale(-1 1)' : '' });
    svg.appendChild(g);

    var cx = W * 0.4, amp = small ? 4 : 11, phase = side ? 2.1 : 0, top = small ? 60 : 50;
    var trunkH = small ? 120 : 230, base = H - trunkH;
    var X = function (y) { return cx + amp * Math.sin((y + phase * 60) / 75); };

    // الجذع في آخر الصفحة
    var tw = small ? 9 : 20;
    g.appendChild(el('path', {
      d: 'M' + (X(base) - 3) + ' ' + base + ' C' + (cx - tw * .4) + ' ' + (base + trunkH * .4) + ' ' + (cx - tw) + ' ' + (H - 40) + ' ' + (cx - tw * 1.4) + ' ' + H +
        ' L' + (cx + tw * 1.5) + ' ' + H + ' C' + (cx + tw * .9) + ' ' + (H - 40) + ' ' + (cx + tw * .5) + ' ' + (base + trunkH * .4) + ' ' + (X(base) + 3) + ' ' + base + ' Z',
      fill: 'url(#' + p + 'bark)'
    }));
    // جذور صغيرة
    if (!small) g.appendChild(el('path', { d: 'M' + (cx - tw) + ' ' + (H - 6) + ' q-14 2 -22 6 M' + (cx + tw) + ' ' + (H - 6) + ' q16 2 26 6', stroke: '#4a2e17', 'stroke-width': 4, fill: 'none', 'stroke-linecap': 'round' }));

    // الغصن الرئيسي من الجذع إلى أعلى الصفحة، ثم ينحني عند الأعلى
    var d = 'M' + X(base).toFixed(1) + ' ' + base;
    for (var y = base - 8; y >= top; y -= 8) d += ' L' + X(y).toFixed(1) + ' ' + y;
    d += ' Q' + (cx + 6) + ' ' + (top - 30) + ' ' + (W + 4) + ' ' + (top - 26);
    g.appendChild(el('path', { d: d, fill: 'none', stroke: '#6b4423', 'stroke-width': small ? 3.5 : 6, 'stroke-linecap': 'round' }));

    // أغصان جانبية على طول الصفحة: تظهر عند النزول
    var step = small ? 150 : 190, k = side;
    for (y = top + 60; y < base - 40; y += step, k++) {
      var x = X(y), out = k % 2 === 0;            // للخارج نحو الحافة أو للداخل نحو المحتوى
      var dir = out ? -1 : 1, len = small ? 14 : (out ? 26 : 40);
      var bg = el('g', { class: 'br', style: '--o:' + (side ? 'right' : 'left') + ';--r0:' + (dir * 25) + 'deg' });
      bg.dataset.y = y;
      // الغصن الصغير
      var ex = x + dir * len, ey = y - (small ? 10 : 18);
      bg.appendChild(el('path', { d: 'M' + x + ' ' + y + ' Q' + (x + dir * len * .5) + ' ' + (y + 4) + ' ' + ex + ' ' + ey, stroke: '#6b4423', 'stroke-width': small ? 2 : 3.5, fill: 'none', 'stroke-linecap': 'round' }));
      bg.appendChild(leaf(ex, ey, small ? .42 : .85, dir * 40 - 20));
      bg.appendChild(leaf(x + dir * len * .45, y - 2, small ? .32 : .62, dir * 70 + 10));
      if (k % 2 === 1 || small) bg.appendChild(cluster(x + dir * len * .7, y + 2, small ? .42 : .9, p));
      if (!small && k % 3 === 0) bg.appendChild(el('path', { d: 'M' + (x - dir * 5) + ' ' + (y - 30) + ' q' + (-dir * 9) + ' -6 ' + (-dir * 7) + ' -15 q-2 -6 ' + (dir * 6) + ' -3', stroke: '#16a34a', 'stroke-width': 1.6, fill: 'none' }));
      g.appendChild(bg);
      branches.push(bg);
    }
    // عند الأعلى: أوراق وعنقود على العريشة
    var tg = el('g', { class: 'br', style: '--o:center' }); tg.dataset.y = 0;
    tg.appendChild(leaf(W * .72, top - 24, small ? .42 : .8, 80));
    if (!small) tg.appendChild(cluster(W * .55, top - 16, .85, p));
    g.appendChild(tg); branches.push(tg);
    box.appendChild(svg);
  }

  function reveal() {
    var limit = window.scrollY + window.innerHeight * 0.92;
    for (var i = 0; i < branches.length; i++) {
      var b = branches[i];
      if (!b.classList.contains('in') && +b.dataset.y < limit) b.classList.add('in');
    }
  }

  var lastH = 0;
  function draw() {
    // طول الصفحة بلا العريشة نفسها
    boxes.forEach(function (b) { b.style.display = 'none'; });
    var H = Math.max(document.documentElement.scrollHeight, document.body.scrollHeight);
    boxes.forEach(function (b) { b.style.display = ''; });
    if (Math.abs(H - lastH) < 4 && boxes.length) return;
    boxes.forEach(function (b) { b.remove(); }); boxes = []; branches = [];
    lastH = H;
    build(0, H); build(1, H);
    if (reduce) branches.forEach(function (b) { b.classList.add('in'); });
    else requestAnimationFrame(reveal);
  }

  var t, ticking = false;
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; reveal(); }); } }, { passive: true });
  window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(function () { lastH = 0; draw(); }, 200); });
  if ('ResizeObserver' in window) new ResizeObserver(function () { clearTimeout(t); t = setTimeout(draw, 200); }).observe(document.body);
  draw();
})();
