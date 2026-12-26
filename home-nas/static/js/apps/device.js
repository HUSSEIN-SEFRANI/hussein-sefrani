// ====================================================================
// لوحة التحكم: الشبكة (الاتصال، فحص الكابل)، والنظام (الوقت)، والأمان (بدون إنترنت)، والأجهزة (البلوتوث، التشخيص)
// ====================================================================
import { $, $$, h, esc, icon, api, guard, toast, confirmBox, modal } from '../core.js';

// البند 91 ثم البند 93: كل جزء يظهر في قسمه من لوحة التحكم (part). بلا part = كل شيء (كما كان).
//   net = الاتصال (العنوان والوايفاي) · cable = فحص الكابل · time = الوقت · privacy = العمل بدون إنترنت والاتصالات الخارجية
//   bt = البلوتوث والقبضات · hw = التعريفات والتشخيص وسرعة الإقلاع
const PARTS = {
  net: ['الاتصال', 'عنوان السيرفر في الشبكة (تلقائي أو ثابت) والوايفاي.'],
  cable: ['فحص الكابل', 'هل ينقطع الكابل؟ وسرعة المنفذ ونوع الكرت ورسائل النظام.'],
  time: ['الوقت', 'وقت السيرفر وضبطه.'],
  privacy: ['العمل بدون إنترنت', 'ما يتصل به الجهاز وحده بالخارج، ووضع العمل بدون إنترنت.'],
  bt: ['البلوتوث والقبضات', 'أجهزة البلوتوث مثل يد بلايستيشن والسماعات.'],
  hw: ['التعريفات والتشخيص', 'التعريفات والقطع الموصولة، وسرعة الإقلاع.'],
};
export async function deviceSection(sc, section, part) {
  const [title, desc] = PARTS[part] || ['الشبكة والأجهزة', 'عنوان السيرفر في الشبكة، والوايفاي، والوقت، ووضع العمل بدون إنترنت، وأجهزة البلوتوث مثل يد بلايستيشن.'];
  const d = await guard(() => api.get('/api/admin/device')); if (!d) return;
  const reload = () => { sc.innerHTML = ''; deviceSection(sc, section, part); };
  const p = section(sc, title, desc);
  if (!d.available) {
    p.appendChild(h(`<div class="card">${icon('info')} هذه الإعدادات متاحة على جهاز HOME ANAB المخصص (المثبّت من ملف ISO).</div>`));
    return;
  }
  const all = !PARTS[part];
  const sys = { ...d.sys, weather: !!d.weather };
  if (all || part === 'net') { p.appendChild(netCard(d.net, reload)); p.appendChild(wifiCard(d.net.wifi || {}, reload)); }
  if (all || part === 'cable') p.appendChild(cableCard());
  if (all || part === 'time') p.appendChild(timeCard(sys, reload));
  if (all || part === 'privacy') p.appendChild(privacyCard(sys, reload));
  if (all || part === 'bt') p.appendChild(btCard());
  if (all || part === 'hw') { p.appendChild(diagCard()); p.appendChild(bootCard()); }
}

// ------------------------------------------------------------------ البند 33: فحص الكابل
// هل ينقطع الكابل؟ كم مرة منذ التشغيل، ونوع الكرت، وآخر رسائل النظام. صورة شاشة لهذه البطاقة تكفي لمعرفة السبب.
// البند 78: الانقطاعات بعد خط الأساس فقط (السيرفر يطرحه). بلا `downs` (سيرفر قديم جداً) نقدّر من التغيّرات.
function cableDrops(x) {
  return x.downs != null ? x.downs : Math.floor((x.changes || 0) / 2);
}
function cableCard() {
  const c = h(`<div class="card" style="max-width:640px;margin-top:14px"><h4>${icon('activity')} فحص الكابل</h4><div class="cb muted small">جارٍ الفحص…</div>
    <button class="btn ghost sm" data-x="re" style="margin-top:8px">${icon('refresh')} فحص مرة أخرى</button></div>`);
  const b = $('.cb', c);
  const draw = async () => {
    const r = await api.get('/api/admin/net/diag').catch(() => null);
    if (!r || !r.available) { b.textContent = 'تعذر الفحص.'; return; }
    b.classList.remove('muted', 'small');
    const up = r.uptime_min != null ? (r.uptime_min >= 120 ? `${Math.round(r.uptime_min / 60)} ساعة` : `${r.uptime_min} دقيقة`) : '';
    const ports = (r.ports || []).map((x) => {
      const drops = cableDrops(x);
      const st = !x.carrier ? '<span class="badge err">غير موصول</span>'
        : drops > 0 ? `<span class="badge warn">انقطع ${drops} مرة</span>` : '<span class="badge ok">ثابت</span>';
      return `<div style="padding:8px 0;border-bottom:1px solid var(--border)"><div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <b dir="ltr" translate="no">${esc(x.iface)}</b> ${st}
          ${x.speed ? `<span class="muted small" dir="ltr">${x.speed >= 1000 ? x.speed / 1000 + ' Gb/s' : x.speed + ' Mb/s'}${x.duplex && x.duplex !== 'full' ? ' · ' + esc(x.duplex) : ''}</span>` : ''}</div>
        <div class="muted small" dir="ltr" translate="no">${[x.driver, x.bus === 'usb' ? 'USB adapter' : x.bus, x.eee ? 'EEE ' + x.eee : '', x.ip, x.mac].filter(Boolean).map(esc).join(' · ')}</div>
        ${x.speed && x.speed < 1000 && x.carrier ? '<div class="small" style="margin-top:4px">السرعة أقل من 1 Gb/s: جرّب كابلاً آخر أو منفذاً آخر في الراوتر.</div>' : ''}</div>`;
    }).join('');
    const tip = (r.ports || []).some((x) => x.carrier && cableDrops(x) > 0)
      ? `<p class="small" style="margin:8px 0 0">انقطع الكابل بعد التشغيل. جرّب بالترتيب: كابلاً آخر، ثم منفذاً آخر في الراوتر. وإن كان المنفذ عبر محوّل USB فصِله بمنفذ USB آخر (يفضّل الخلفي).</p>` : '';
    // البند 37: جهاز آخر يرد على عنوان هذا الجهاز ← الكابل «يتقطع» لأن الجهازين يتنازعان العنوان
    const cf = (r.ports || []).find((x) => x.conflict && x.conflict.length);
    const same = cf ? `<div class="alert err small" style="margin-top:8px"><b>جهاز آخر في الشبكة يستعمل نفس العنوان <bdi dir="ltr">${esc(cf.ip)}</bdi></b>
        (<bdi dir="ltr" translate="no">${esc(cf.conflict.join(', '))}</bdi>). هذا سبب الانقطاع. الحل: في «الشبكة ← الاتصال» اختر «تلقائي من الراوتر»، أو عنواناً ثابتاً آخر (مثل .200)، وأعطِ الجهاز الآخر عنواناً مختلفاً.</div>`
      : r.same_ip ? '<div class="alert err small" style="margin-top:8px">يبدو أن جهازاً آخر في الشبكة يستعمل نفس العنوان. أطفئ الجهاز الآخر أو أعطِ هذا الجهاز عنواناً ثابتاً مختلفاً.</div>' : '';
    // البند 78: الرسائل بأوقاتها مرتّبة، و«عند التشغيل» للدقيقة الأولى، و«لا يُحسب» لما قبل خط الأساس
    const log = [...(r.log || []), ...(r.dhcp_log || [])].map((e) => (typeof e === 'string' ? { msg: e } : e))
      .sort((a, b) => (a.up || 0) - (b.up || 0))
      .map((e) => (e.t ? e.t + '  ' : '') + e.msg + (e.boot ? '   ← عند التشغيل' : e.counted === false && e.up != null ? '   ← لا يُحسب' : ''));
    b.innerHTML = (ports || '<p class="muted small" style="margin:0">لا يوجد منفذ كابل في هذا الجهاز.</p>')
      + (up ? `<p class="muted small" style="margin:8px 0 0">منذ التشغيل: ${up}${r.hardening ? ' · حماية الانقطاع مفعّلة' : ''}</p>` : '') + tip + same
      + (log.length ? `<details style="margin-top:8px"><summary class="small">رسائل النظام (${log.length})</summary>
          <p class="muted small" style="margin:6px 0 0">انقطاعات التشغيل وحفظ إعدادات الشبكة لا تُحسب.</p>
          <pre class="small" dir="ltr" translate="no" style="white-space:pre-wrap;margin:6px 0 0;max-height:220px;overflow:auto">${log.map(esc).join('\n')}</pre></details>` : '');
  };
  $('[data-x=re]', c).onclick = () => { b.innerHTML = '<span class="muted small">جارٍ الفحص…</span>'; draw(); };
  draw();
  return c;
}

// ------------------------------------------------------------------ البند 48: سرعة الإقلاع
function bootCard() {
  const c = h(`<div class="card" style="max-width:640px;margin-top:14px"><h4>${icon('activity')} سرعة الإقلاع</h4><div class="bt muted small">جارٍ القراءة…</div></div>`);
  const b = $('.bt', c);
  api.get('/api/admin/boot-time').then((r) => {
    if (!r.available) { b.textContent = r.busy ? 'الجهاز ما زال يكمل الإقلاع. افتح هذه الصفحة بعد دقيقة.' : 'غير متاح.'; return; }
    const sec = (x) => (x >= 60 ? `${Math.floor(x / 60)} د ${Math.round(x % 60)} ث` : `${x < 10 ? x.toFixed(1) : Math.round(x)} ث`);
    const P = r.parts || {};
    const lbl = { firmware: 'شاشة الجهاز (BIOS)', loader: 'GRUB', kernel: 'النواة', initrd: 'تحميل النظام', userspace: 'الخدمات' };
    b.classList.remove('muted', 'small');
    b.innerHTML = `<div style="font-size:22px;font-weight:800">${sec(r.total || 0)}</div>
      <div class="muted small">${Object.keys(lbl).filter((k) => P[k] != null).map((k) => `${lbl[k]}: ${sec(P[k])}`).join(' · ')}</div>
      ${(P.firmware || 0) > 15 ? '<p class="small" style="margin:8px 0 0">أغلب الوقت قبل أن يبدأ النظام (شاشة BIOS للجهاز نفسه). من إعدادات BIOS: فعّل Fast Boot واجعل القرص أول جهاز إقلاع.</p>' : ''}
      ${r.slow && r.slow.length ? `<div class="small" style="margin-top:8px"><b>أبطأ الخدمات:</b>${r.slow.map((x) => `<div style="display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--border);padding:3px 0">
        <span>${esc(x.name || '')} <bdi dir="ltr" class="muted" translate="no">${esc(x.unit)}</bdi></span><b>${sec(x.secs)}</b></div>`).join('')}</div>` : ''}`;
  }).catch(() => { b.textContent = 'تعذرت القراءة.'; });
  return c;
}

// البند 83: حكم القطعة (من قاعدة المعرفة في homenas/hwdb.py)، وسبب وحل الوايفاي والبلوتوث
const VERDICT = { ok: '✅', warn: '⚠️', bad: '❌' };
const advice = (a) => (a && a.fix ? `<div class="small" style="margin:2px 0 4px">${a.state === 'bad' ? '❌' : '⚠️'} ${esc(a.text)} — <b>${esc(a.fix)}</b></div>` : '');

// ------------------------------------------------------------------ تشخيص الأجهزة
// لماذا لا يعمل الوايفاي أو البلوتوث أو صوت التلفاز؟ صورة واحدة (لقطة شاشة) تكفي لمعرفة السبب
function diagCard() {
  const c = h(`<div class="card" style="max-width:640px;margin-top:14px"><h4>${icon('activity')} تشخيص الأجهزة</h4>
    <p class="muted small" style="margin:0 0 8px">إن لم يعمل الوايفاي أو البلوتوث أو صوت التلفاز: اضغط «فحص»، ثم صوّر النتيجة وأرسلها.</p>
    <button class="btn" data-x="run">${icon('search')} فحص</button> <button class="btn ghost hidden" data-x="copy">نسخ النتيجة</button>
    <div class="dg" style="margin-top:10px;font-size:13px;line-height:1.7"></div></div>`);
  const box = $('.dg', c);
  let raw = '';
  $('[data-x=run]', c).onclick = async () => {
    box.innerHTML = '<p class="muted">جارٍ الفحص…</p>';
    const r = await guard(() => api.get('/api/admin/hwdiag')); if (!r) { box.innerHTML = ''; return; }
    raw = JSON.stringify(r, null, 1);
    $('[data-x=copy]', c).classList.remove('hidden');
    const ok = (b) => (b ? '✅' : '❌');
    const wl = r.net.filter((n) => n.wireless);
    const cd = r.usb.filter((u) => u.drivers.includes('usb-storage') && /^(0bda|0e8d|2357|148f|7392):/.test(u.id));
    const nodrv = r.usb.filter((u) => !u.drivers.length);
    const outs = (r.audio && r.audio.outputs) || [];
    box.innerHTML = `
      <div>${ok(wl.length)} <b>الوايفاي:</b> ${wl.length ? wl.map((n) => `<span class="ltr">${esc(n.name)}</span> (${esc(n.state)})`).join('، ') : 'لا توجد بطاقة'}${advice(r.advice && r.advice.wifi)}</div>
      <div>${ok(r.bt.length)} <b>البلوتوث:</b> ${r.bt.length ? esc(r.bt.join('، ')) : 'لا يوجد'}${advice(r.advice && r.advice.bt)}</div>
      ${(r.known || []).map((k) => `<div class="hw-known ${k.verdict}">${VERDICT[k.verdict]} <b>${esc(k.model || k.name || k.chip)}</b>
        <span class="muted small">${esc(k.chip)}${k.id ? ` · <span class="ltr" translate="no">${esc(k.id)}</span>` : ''}</span><div class="small">${esc(k.tip)}</div></div>`).join('')}
      ${r.rfkill.filter((x) => x.soft || x.hard).map((x) => `<div>⚠️ ${esc(x.type)} <span class="ltr">${esc(x.name)}</span> مقفول ${x.hard ? '(بمفتاح في الجهاز)' : '(برمجياً)'}</div>`).join('')}
      ${cd.length ? `<div>⚠️ <b>بطاقة USB تظهر كقرص تعريفات</b> (<span class="ltr">${cd.map((u) => esc(u.id)).join(', ')}</span>): ${r.modeswitch ? 'أخرجها وأدخلها مرة أخرى.' : 'تحتاج أداة التحويل: حدّث النظام ثم أعد إدخالها.'}</div>` : ''}
      <div>${ok(r.monitors.length)} <b>الشاشة على منفذ الصوت (HDMI/DP):</b> ${r.monitors.length ? r.monitors.map((m) => `${esc(m.name || 'شاشة')} <span class="ltr">(${esc(m.card)} ${esc(m.pin)})</span>`).join('، ') : 'لم تُكتشف شاشة تدعم الصوت'}</div>
      <div>${ok(outs.some((o) => o.active && o.plugged))} <b>مخرج الصوت:</b> ${outs.length ? outs.map((o) => `${o.active ? '🔊' : '🔈'} ${esc(o.name)}${o.plugged ? ' (موصول)' : ''}`).join('، ') : 'لا توجد مخارج (شاشة التلفاز غير مفعّلة أو الصوت لا يعمل)'}</div>
      ${(r.gpu || []).length ? `<div>${ok(r.gpu.some((g) => g.driver))} <b>كرت الشاشة:</b> ${r.gpu.map((g) => `<span translate="no">${esc(g.name || g.id)}</span> <span class="muted ltr">(${esc(g.driver || 'بلا تعريف')})</span>`).join('، ')}</div>` : ''}
      ${r.vaapi !== undefined ? `<div>${ok(r.vaapi && r.vaapi.decode && r.vaapi.decode.length)} <b>تسريع الفيديو بكرت الشاشة:</b> ${!r.vaapi ? 'لا يوجد' : r.vaapi.decode && r.vaapi.decode.length
        ? `تشغيل <span class="ltr">${esc(r.vaapi.decode.join(' '))}</span>${r.vaapi.encode.length ? ` · تجهيز الفيديو للتلفاز أسرع (<span class="ltr">${esc(r.vaapi.encode.join(' '))}</span>)` : ''}`
        : 'تعريفه غير مثبت (زر «تثبيت التعريفات الناقصة» أدناه)'}</div>` : ''}
      ${(r.nodriver || []).map((x) => `<div>⚠️ <b>${x.kind === 'wifi' ? 'بطاقة وايفاي' : x.kind === 'ethernet' ? 'كرت شبكة' : 'كرت شاشة'} بلا تعريف:</b>
        <span translate="no">${esc(x.name || '')}</span> <span class="ltr muted">${esc(x.id)}</span>
        ${x.kind === 'wifi' ? '— غالباً أحدث من نظام التشغيل (وايفاي 6E/7). الحل الأسهل: الكابل، أو قطعة وايفاي USB صغيرة مدعومة. صوّر هذه الصفحة وأرسلها.' : '— صوّر هذه الصفحة وأرسلها.'}</div>`).join('')}
      ${r.cameras !== undefined ? `<div>${(r.cameras || []).length ? '📷' : '▫️'} <b>كاميرا USB:</b> ${(r.cameras || []).length ? r.cameras.map((x) => `<span translate="no">${esc(x)}</span>`).join('، ') : 'لا توجد (كاميرات الشبكة لا تحتاج تعريفاً)'}</div>` : ''}
      <details style="margin-top:6px"><summary>أجهزة USB (${r.usb.length})</summary>${r.usb.map((u) => `<div class="ltr" style="text-align:left">${esc(u.id)} ${esc(u.name)} → ${u.drivers.length ? esc(u.drivers.join(', ')) : '<b style="color:#dc2626">بلا تعريف</b>'}</div>`).join('')}</details>
      ${nodrv.length ? `<div>⚠️ ${nodrv.length} جهاز USB بلا تعريف</div>` : ''}
      ${r.firmware.length ? `<details open style="margin-top:6px"><summary>أخطاء التعريفات</summary>${r.firmware.map((l) => `<div class="ltr small" style="text-align:left">${esc(l)}</div>`).join('')}</details>` : ''}
      <pre class="small muted ltr" style="text-align:left;white-space:pre-wrap;margin-top:6px">${esc(r.sound)}</pre>
      ${(r.missing || []).length ? `<div class="alert warn small" style="margin-top:8px">🧩 تعريفات ناقصة لهذا الجهاز: <span class="ltr">${r.missing.map((m) => esc(m.pkg)).join(', ')}</span>
        <button class="btn primary sm" data-x="fwi">تثبيت التعريفات الناقصة (يحتاج إنترنت)</button></div>` : ''}
      ${r.sof_missing ? `<div class="alert warn small" style="margin-top:8px">🔇 لا توجد بطاقة صوت: تعريف الصوت في هذا الجهاز يحتاج ملفاً ناقصاً (SOF).
        <button class="btn primary sm" data-x="afix">إصلاح الصوت</button></div>` : ''}`;
    const fwi = $('[data-x=fwi]', box);
    if (fwi) fwi.onclick = async () => {
      fwi.disabled = true; toast('جارٍ تثبيت التعريفات… قد يستغرق دقائق');
      const x = await guard(() => api.post('/api/admin/fw-install', {})); fwi.disabled = false; if (!x) return;
      if (x.failed.length) toast('لم تُثبَّت: ' + x.failed.join(', '), 'err');
      if (x.reboot && await confirmBox('ثُبّتت التعريفات. يجب إعادة تشغيل الجهاز لتعمل. إعادة التشغيل الآن؟')) {
        await guard(() => api.post('/api/admin/power', { action: 'reboot' })); toast('يعاد التشغيل… انتظر دقيقتين', 'ok');
      }
    };
    const af = $('[data-x=afix]', box);
    if (af) af.onclick = async () => {
      af.disabled = true; toast('جارٍ الإصلاح… قد يستغرق دقائق');
      const x = await guard(() => api.post('/api/admin/audio-fix', {})); af.disabled = false; if (!x) return;
      if (await confirmBox('تم. يجب إعادة تشغيل الجهاز ليعمل الصوت. إعادة التشغيل الآن؟')) {
        await guard(() => api.post('/api/admin/power', { action: 'reboot' })); toast('يعاد التشغيل… انتظر دقيقتين', 'ok');
      }
    };
  };
  $('[data-x=copy]', c).onclick = async () => { try { await navigator.clipboard.writeText(raw); toast('نُسخت النتيجة', 'ok'); } catch { toast('تعذّر النسخ، صوّر الشاشة بدلاً منه', 'err'); } };
  return c;
}

// ------------------------------------------------------------------ البند 91: خصائص الشبكة (الكابل والوايفاي)
// لكل منفذ موصول: الطريقة والعنوان والقناع والبوابة وDNS وMAC (والوايفاي: الشبكة والإشارة)، وعنوان ثابت أو تلقائي
// بنفس الحمايات: الرجوع بعد 3 دقائق بلا تأكيد، ورفض عنوان مستعمل أو عنوان الراوتر.
function netPorts(n) {
  if (Array.isArray(n.ports) && n.ports.length) return n.ports;
  // سيرفر قديم بلا `ports`: الكابل وحده كما كان
  return n.iface ? [{ iface: n.iface, kind: 'wired', mode: n.mode, ip: n.ip, prefix: n.prefix, gateway: n.gateway, dns: n.dns, supported: n.supported }] : [];
}
function maskOf(p) {
  const n = +p; if (!(n >= 0 && n <= 32)) return '';
  const v = n ? (0xFFFFFFFF << (32 - n)) >>> 0 : 0;
  return [24, 16, 8, 0].map(s => (v >>> s) & 255).join('.');
}
function signalText(s) {
  if (s == null) return '';
  const q = s > -55 ? 'ممتازة' : s > -67 ? 'جيدة' : s > -75 ? 'متوسطة' : 'ضعيفة';
  return `${q} <span class="ltr muted">(${s} dBm)</span>`;
}
// البند 145: شريط «تأكيد العنوان» مع عدّاد تنازلي يظهر أعلى كل أقسام لوحة التحكم (ومنها كل تبويبات الشبكة) ما دام تغيير الشبكة معلَّقاً.
export async function netPendingBar(host) {
  const r = await api.get('/api/admin/net/pending').catch(() => null);
  const pend = r && r.pending;
  if (!pend || !host.isConnected) return null;
  const url = pend.ip ? `http://${pend.ip}${location.port ? ':' + location.port : ''}/` : '';
  const bar = h(`<div class="alert small net-pending-bar" style="background:var(--accent-soft);padding:10px;border-radius:10px;margin-bottom:10px;position:sticky;top:0;z-index:5">
    ${pend.mode === 'band' ? '<b>الاتصال يعمل؟</b> إن عاد الاتصال اضغط «تأكيد» قبل انتهاء المهلة، وإلا يعود إعداد الوايفاي القديم تلقائياً.' : '<b>العنوان الجديد يعمل؟</b> اضغط «تأكيد العنوان» قبل انتهاء المهلة، وإلا يعود الإعداد القديم تلقائياً.'}
    <b class="np-left ltr" style="margin:0 8px"></b>
    ${url ? `<span>العنوان الجديد: <a class="ltr" href="${esc(url)}">${esc(url)}</a></span>` : ''}
    <div style="margin-top:8px"><button class="btn primary sm" data-x="confirm">${icon('check')} تأكيد العنوان</button></div></div>`);
  host.insertBefore(bar, host.firstChild);
  let left = pend.left;
  const lab = $('.np-left', bar);
  const tick = () => {
    if (!bar.isConnected) { clearInterval(t); return; }
    if (left == null) { lab.textContent = ''; return; }
    lab.textContent = left > 0 ? `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}` : 'انتهت المهلة';
    left = Math.max(0, left - 1);
  };
  const t = setInterval(tick, 1000); tick();
  $('[data-x=confirm]', bar).onclick = async () => {
    if (await guard(() => api.post('/api/admin/net/confirm', {}))) { clearInterval(t); bar.remove(); toast('تم تثبيت العنوان', 'ok'); }
  };
  return bar;
}
function netCard(n, reload) {
  const ports = netPorts(n);
  const c = h(`<div class="card net-props" style="max-width:640px"><h4>${icon('wifi')} خصائص الشبكة: الكابل والوايفاي</h4>
    ${n.resolv && n.resolv.servers ? `<p class="small np-resolv">DNS المستعمل الآن: <b class="ltr">${esc(n.resolv.servers.join(', ') || '—')}</b>
      <span class="muted">${n.resolv.by === 'dhcpcd' ? '(من الراوتر)' : n.resolv.by === 'homeanab' ? '(من HOME ANAB)' : ''}</span></p>` : ''}
    <div class="np-list"></div>
    <p class="muted small">${icon('info')} الطريقة الأفضل: <b>حجز العنوان في الراوتر</b> (DHCP Reservation) لعنوان MAC الظاهر هنا، وتبقى الطريقة هنا «تلقائي». العنوان الثابت هنا يفيد إن لم يكن في الراوتر هذا الخيار.</p></div>`);
  const list = $('.np-list', c);
  if (!ports.length) list.innerHTML = '<p class="muted">لا يوجد منفذ شبكة ظاهر.</p>';
  for (const p of ports) list.appendChild(portBox(p, n));
  return c;
}
function portBox(p, n) {
  const wifi = p.kind === 'wifi';
  const here = !!p.ip && location.hostname === p.ip;
  const title = wifi ? `الوايفاي${p.ssid ? ` · ${esc(p.ssid)}` : ''}` : 'الكابل';
  const row = (k, v) => v ? `<tr><td class="muted">${k}</td><td>${v}</td></tr>` : '';
  const b = h(`<div class="np-port" data-port="${esc(p.iface)}" style="border:1px solid var(--border);border-radius:12px;padding:12px;margin-bottom:12px">
    <b>${icon(wifi ? 'wifi' : 'activity')} ${title}</b> <span class="ltr muted small">${esc(p.iface)}</span>
    ${here ? ' <span class="badge">تتصل الآن عبر هذا المنفذ</span>' : ''}
    <table class="small" style="margin:8px 0;border-spacing:10px 2px">
      ${row('الطريقة', p.mode === 'static' ? 'ثابت' : 'تلقائي (DHCP)')}
      ${row('العنوان', p.ip ? `<span class="ltr">${esc(p.ip)}</span>` : '<span class="badge warn">بلا عنوان</span>')}
      ${row('القناع', p.ip ? `<span class="ltr">${esc(p.mask || maskOf(p.prefix))}</span>` : '')}
      ${row('البوابة (الراوتر)', p.gateway ? `<span class="ltr">${esc(p.gateway)}</span>` : '')}
      ${row('DNS', (p.dns || []).length ? `<span class="ltr">${esc(p.dns.join(', '))}</span> <span class="muted">${p.dns_mode === 'manual' ? '(يدوي)' : p.dns_mode === 'pinned' ? '(من الراوتر، مثبَّت)' : '(من الراوتر)'}</span>` : '')}
      ${row('MAC', p.mac ? `<span class="ltr">${esc(p.mac)}</span>` : '')}
      ${wifi ? row('الإشارة', signalText(p.signal)) : ''}
    </table>
    ${p.supported === false ? `<p class="muted small">${wifi ? 'اتصل بشبكة وايفاي أولاً (في بطاقة «الوايفاي»)، ثم يمكنك تثبيت عنوانها هنا.' : 'لا يمكن تغيير العنوان على هذا الجهاز.'}</p>` : `
    <details class="np-edit"><summary class="small">تغيير الطريقة (تلقائي / ثابت)</summary>
      <label class="check"><input type="radio" name="m-${esc(p.iface)}" value="dhcp"> تلقائي من الراوتر (DHCP)</label>
      <label class="check"><input type="radio" name="m-${esc(p.iface)}" value="static"> عنوان ثابت</label>
      <div class="tv-grid st">
        <label>العنوان<input class="field" name="ip" dir="ltr" placeholder="192.168.1.50"></label>
        <label>البادئة (24 = 255.255.255.0)<input class="field" name="prefix" dir="ltr" value="24"></label>
        <label>البوابة (الراوتر)<input class="field" name="gateway" dir="ltr"></label>
      </div>
      <div class="np-dns" style="margin:8px 0">
        <b class="small">DNS (ترجمة الأسماء)</b>
        <label class="check"><input type="radio" name="d-${esc(p.iface)}" value="router"> من الراوتر</label>
        <label class="check"><input type="radio" name="d-${esc(p.iface)}" value="manual"> يدوي</label>
        <input class="field dnsf" name="dns" dir="ltr" placeholder="1.1.1.1, 8.8.8.8" style="max-width:260px">
        <p class="muted small" style="margin:4px 0 0">إن لم تعمل الأسماء (والشبكة تعمل) اختر «يدوي» واكتب 1.1.1.1.</p>
      </div>
      <p class="muted small">اختر عنواناً خارج نطاق التوزيع التلقائي في الراوتر (مثل .50 أو .200).
        ${here ? '<b>أنت متصل عبر هذا المنفذ:</b> بعد الحفظ تنقطع الصفحة لحظات؛ افتح العنوان الجديد واضغط «تأكيد» خلال 3 دقائق.' : 'بعد الحفظ اضغط «تأكيد» خلال 3 دقائق، وإلا يعود الإعداد القديم.'}
        ${wifi ? 'إن اتصلت لاحقاً بشبكة وايفاي أخرى يرجع الوايفاي إلى «تلقائي».' : ''}</p>
      <button class="btn primary" data-x="save">حفظ</button>
    </details>`}</div>`);
  if (p.supported === false) return b;
  const f = (k) => $(`[name=${k}]`, b);
  f('ip').value = p.ip || ''; f('prefix').value = p.prefix || 24; f('gateway').value = p.gateway || n.gateway || ''; f('dns').value = (p.dns || []).join(', ');
  const radios = $$(`input[name="m-${CSS.escape(p.iface)}"]`, b);
  const dradios = $$(`input[name="d-${CSS.escape(p.iface)}"]`, b);
  const dmode = () => dradios.find(r => r.checked)?.value || 'router';
  dradios.forEach(r => { r.checked = r.value === (p.dns_mode === 'manual' ? 'manual' : 'router'); r.onchange = sync; });
  if (p.dns_mode !== 'manual') f('dns').value = '';
  const mode = () => radios.find(r => r.checked)?.value || 'dhcp';
  radios.forEach(r => { r.checked = r.value === (p.mode || 'dhcp'); r.onchange = sync; });
  function sync() { $('.st', b).style.display = mode() === 'static' ? '' : 'none'; $('.dnsf', b).style.display = dmode() === 'manual' ? '' : 'none'; }
  sync();
  $('[data-x=save]', b).onclick = async () => {
    const m = mode();
    const data = { iface: p.iface, mode: m, ip: f('ip').value.trim(), prefix: f('prefix').value.trim(), gateway: f('gateway').value.trim(),
      dns_mode: dmode(), dns: dmode() === 'manual' ? f('dns').value : '' };
    if (data.dns_mode === 'manual' && !/\d+\.\d+\.\d+\.\d+/.test(data.dns)) { toast('اكتب عنوان DNS، مثل 1.1.1.1', 'err'); return; }
    const target = m === 'static' ? data.ip : null;
    const url = target ? `http://${target}${location.port ? ':' + location.port : ''}/` : '';
    const name = wifi ? 'الوايفاي' : 'الكابل';
    if (!await confirmBox(m === 'static'
      ? `سيصبح عنوان ${name} ${target}.${here ? ` ستنقطع هذه الصفحة لحظات، ثم افتح ${url}` : ''} واضغط «تأكيد العنوان» خلال 3 دقائق، وإلا يعود الإعداد القديم.`
      : `سيأخذ ${name} عنوانه من الراوتر تلقائياً. قد يتغير العنوان، فاستخدم اسم الجهاز (مثل home-anab.local) للوصول إليه. اضغط «تأكيد العنوان» خلال 3 دقائق.`, { ok: 'تطبيق' })) return;
    if (!await guard(() => api.post('/api/admin/net', data))) return;
    toast('جارٍ تطبيق الإعداد…', 'ok');
    if (here && target) {
      // الصفحة ستنقطع: نعرض العنوان الجديد ورابطه ثم نذهب إليه
      b.appendChild(h(`<div class="alert small" style="margin-top:10px">العنوان الجديد: <a class="ltr" href="${esc(url)}">${esc(url)}</a> — افتحه واضغط «تأكيد العنوان» خلال 3 دقائق.</div>`));
      setTimeout(() => { location.href = url; }, 6000);
    } else setTimeout(() => location.reload(), here ? 8000 : 4000);
  };
  return b;
}

// ------------------------------------------------------------------ الوايفاي
function radioInfo(w) {
  const r = w.radio || {};
  if (!r.band) return '';
  const row = (k, v) => v ? `<tr><td class="muted">${k}</td><td>${v}</td></tr>` : '';
  const std = { n: 'Wi-Fi 4 (n)', ac: 'Wi-Fi 5 (ac)', ax: 'Wi-Fi 6 (ax)', be: 'Wi-Fi 7 (be)', a: 'a', g: 'g' }[r.standard] || '';
  const sp = (v) => v ? `${Math.round(v)} Mbps` : '';
  const hints = { try5: 'جهازك متصل بالنطاق الأبطأ والأكثر ازدحاماً مع أن شبكتك ظاهرة على النطاق الأسرع. جرّب خيار «النطاق الأسرع أولاً» في الخيارات أدناه.',
    chip2: 'بطاقة الوايفاي هذه تدعم النطاق الأبطأ فقط، فلا تتصل بالنطاق الأسرع. بطاقة أحدث أو قطعة وايفاي خارجية تعطي سرعة أعلى.',
    reg5: 'بطاقتك تدعم النطاق الأسرع لكن بلد التنظيم الحالي يمنع قنواته. اضبط «البلد» في الخيارات أدناه ثم أعد المحاولة.',
    reg00: 'بلد الوايفاي غير مضبوط فيستعمل النظام «العالم»، وقد يخفي بعض قنوات النطاق الأسرع. اضبط «البلد» في الخيارات أدناه.' };
  return `<h5 style="margin:14px 0 4px">حالة الاتصال الفعلية</h5>
    <table class="small" style="border-spacing:10px 2px">
      ${row('النطاق', `<b class="ltr">${r.band} GHz</b>`)}
      ${row('القناة والعرض', `<span class="ltr">${r.channel || ''}${r.width ? ` · ${r.width} MHz` : ''}</span>`)}
      ${row('المعيار', std ? `<span class="ltr">${std}</span>` : '')}
      ${row('السرعة', r.rx || r.tx ? `<span class="ltr">↓ ${sp(r.rx)} · ↑ ${sp(r.tx)}</span>` : '')}
      ${row('دعم النطاق الأسرع', r.chip5 == null ? '' : r.chip5 ? 'نعم' : 'لا')}
      ${row('توفير الطاقة', w.power_save == null ? '' : w.power_save ? 'مفعّل' : 'مطفأ')}
    </table>${hints[r.hint] ? `<p class="alert small" style="padding:8px;border-radius:10px;background:var(--accent-soft)">💡 ${hints[r.hint]}</p>` : ''}`;
}
function wifiOptions(w) {
  const o = w.opts || {};
  const cs = { manual: 'اختيارك', timezone: 'من المنطقة الزمنية' }[w.country_src] || '';
  return `<details style="margin-top:12px"><summary class="small">خيارات الوايفاي (النطاق، توفير الطاقة، البلد)</summary>
    <label class="check" style="display:block;margin-top:8px"><input type="checkbox" name="wpower" ${o.power_save ? 'checked' : ''}> تفعيل توفير الطاقة <span class="muted small">(غير مستحسن للسيرفر، قد يسبب تذبذب الاتصال)</span></label>
    <label style="display:block;margin-top:8px">النطاق<select class="field" name="wband" style="max-width:260px">
      <option value="auto" ${o.band === 'auto' || !o.band ? 'selected' : ''}>تلقائي</option>
      <option value="5" ${o.band === '5' ? 'selected' : ''}>5 GHz · النطاق الأسرع أولاً</option>
      <option value="24" ${o.band === '24' ? 'selected' : ''}>2.4 GHz · النطاق الأبطأ فقط</option></select></label>
    <p class="muted small" style="margin:2px 0">خيار «النطاق الأسرع أولاً» يفضّل النطاق الأسرع إن ظهرت الشبكة عليه، وإلا يتصل بالنطاق الأبطأ كالمعتاد.</p>
    <label style="display:block;margin-top:8px">البلد <span class="muted small">(رمز من حرفين، أو اتركه فارغاً للتلقائي)</span><input class="field" name="wcountry" dir="ltr" maxlength="2" style="max-width:120px" value="${esc(o.country || '')}" placeholder="auto"></label>
    <p class="muted small" style="margin:2px 0">البلد المستعمل الآن: <b class="ltr">${esc(w.country || '—')}</b> ${cs ? `<span>(${cs})</span>` : ''}</p>
    <p class="muted small" style="margin:2px 0">بلد خاطئ يخفي قنوات أو يخالف أنظمة بلدك.</p>
    <button class="btn primary sm" data-x="wopt" style="margin-top:8px">حفظ</button></details>`;
}
function wifiCard(w, reload) {
  const c = h(`<div class="card" style="max-width:640px;margin-top:14px"><h4>${icon('wifi')} الوايفاي</h4><div class="wb"></div></div>`);
  const b = $('.wb', c);
  if (!w.iface) {
    // بطاقة وايفاي USB: تظهر هنا تلقائياً خلال ثوانٍ من توصيلها
    const t = setInterval(async () => {
      if (!c.isConnected) return clearInterval(t);
      const r = await api.get('/api/admin/device').catch(() => null);
      if (r && r.net && r.net.wifi && r.net.wifi.iface) { clearInterval(t); toast('ظهرت بطاقة الوايفاي', 'ok'); reload(); }
    }, 5000);
    b.innerHTML = `<p class="muted">لا توجد بطاقة وايفاي ظاهرة في هذا الجهاز. يمكنك وصل بطاقة وايفاي USB فتظهر هنا خلال ثوانٍ. إن لم تظهر فقد تحتاج تعريفاً:</p>
      <button class="btn" data-x="inst">${icon('download')} تثبيت تعريفات الوايفاي (يحتاج إنترنت)</button>
      <p class="muted small">بعد التثبيت أعد تشغيل الجهاز. الكابل أسرع وأثبت للسيرفر دائماً.</p>`;
  } else if (!w.installed) {
    b.innerHTML = `<p>بطاقة الوايفاي <b class="ltr">${esc(w.iface)}</b> موجودة. ثبّت أدوات الاتصال أولاً (يحتاج إنترنت عبر الكابل):</p>
      <button class="btn primary" data-x="inst">${icon('download')} تثبيت الوايفاي</button>`;
  } else {
    b.innerHTML = `${w.usb ? `<p class="muted small">${icon('wifi')} بطاقة وايفاي USB <span class="ltr">${esc(w.iface)}</span></p>` : ''}${w.ssid ? `<p>متصل بـ <b>${esc(w.ssid)}</b> ${w.ip ? `· <span class="ltr">${esc(w.ip)}</span>` : '<span class="badge warn">بلا عنوان</span>'}
        <button class="btn ghost sm" data-x="forget">نسيان الشبكة</button></p>` : '<p class="muted">غير متصل بأي شبكة وايفاي.</p>'}
      <button class="btn" data-x="scan">${icon('search')} البحث عن الشبكات</button><div class="nets" style="margin-top:10px"></div>
      ${w.ssid ? radioInfo(w) : ''}${wifiOptions(w)}`;
  }
  const wsave = $('[data-x=wopt]', c);
  if (wsave) wsave.onclick = async () => {
    const band = $('[name=wband]', c).value, cc = $('[name=wcountry]', c).value.trim().toUpperCase() || 'auto';
    if (cc !== 'auto' && !/^[A-Z]{2}$/.test(cc)) { toast('اكتب رمز البلد من حرفين', 'err'); return; }
    const changed = band !== ((w.opts || {}).band || 'auto') || (cc === 'auto' ? '' : cc) !== ((w.opts || {}).country || '');
    if (changed && !await confirmBox('تغيير النطاق أو البلد يعيد اتصال الوايفاي لحظات. اضغط «تأكيد» خلال ثلاث دقائق بعد عودة الاتصال، وإلا يعود الإعداد القديم تلقائياً.', { ok: 'تطبيق' })) return;
    if (await guard(() => api.post('/api/admin/wifi/options', { power_save: $('[name=wpower]', c).checked, band, country: cc }))) {
      toast(changed ? 'جارٍ تطبيق الإعداد…' : 'تم الحفظ', 'ok'); setTimeout(reload, changed ? 6000 : 500);
    }
  };
  const inst = $('[data-x=inst]', c);
  if (inst) inst.onclick = async () => { inst.disabled = true; toast('جارٍ التثبيت… قد يستغرق دقائق'); if (await guard(() => api.post('/api/admin/wifi/install', {}))) { toast('تم. أعد تشغيل الجهاز إن لم تظهر البطاقة', 'ok'); reload(); } inst.disabled = false; };
  const fg = $('[data-x=forget]', c);
  if (fg) fg.onclick = async () => { if (await guard(() => api.del('/api/admin/wifi'))) reload(); };
  const scan = $('[data-x=scan]', c);
  if (scan) scan.onclick = async () => {
    scan.disabled = true; $('.nets', c).innerHTML = '<p class="muted">جارٍ البحث…</p>';
    const r = await guard(() => api.get('/api/admin/wifi/scan')); scan.disabled = false;
    if (!r) { $('.nets', c).innerHTML = ''; return; }
    $('.nets', c).innerHTML = r.networks.length ? '' : '<p class="muted">لم تُعثر على شبكات.</p>';
    for (const n of r.networks) {
      const bars = n.signal > -55 ? '▂▄▆█' : n.signal > -70 ? '▂▄▆' : '▂▄';
      const row = h(`<div class="tv-tile"><span class="ltr" style="width:40px">${bars}</span><div class="tv-tt"><b></b></div><button class="btn sm">اتصال</button></div>`);
      $('b', row).textContent = n.ssid;
      $('button', row).onclick = async () => {
        const pw = prompt(`كلمة مرور «${n.ssid}» (اتركها فارغة للشبكة المفتوحة)`); if (pw === null) return;
        toast('جارٍ الاتصال…');
        if (await guard(() => api.post('/api/admin/wifi', { ssid: n.ssid, password: pw }))) { toast('تم الاتصال', 'ok'); reload(); }
      };
      $('.nets', c).appendChild(row);
    }
  };
  return c;
}

// ------------------------------------------------------------------ الوقت ووضع بدون إنترنت
function timeCard(s, reload) {
  const sync = s.ntp_synced ? 'الساعة متزامنة الآن' : 'لم تتزامن بعد';
  const c = h(`<div class="card" style="max-width:640px;margin-top:14px"><h4>${icon('clock')} الوقت</h4>
    <p class="muted small">وقت السيرفر الآن: <b class="ltr">${esc(s.now)}</b> · ${s.ntp ? 'يُضبط تلقائياً من الإنترنت' : 'يُضبط يدوياً'}</p>
    <label class="sw check"><input type="checkbox" name="ntp" ${s.ntp ? 'checked' : ''} ${s.ntp_available === false ? 'disabled' : ''}> <b>وقت الإنترنت</b></label>
    <p class="muted small">${s.ntp ? `${sync}${s.ntp_last ? ` · آخر مزامنة: <b class="ltr">${esc(s.ntp_last)}</b>` : ''}` : 'متوقف: الساعة تُضبط يدوياً.'}
      ${s.ntp ? ' <button class="btn sm" data-x="sync">زامن الآن</button>' : ''}</p>
    <p class="muted small">${icon('shield')} عند تشغيله يتصل الجهاز بخوادم الوقت على الإنترنت ليضبط ساعته وحده (لا يُرسل أي بيانات عنك). وهو مطفأ ما لم تشغّله، ولا يعمل في وضع «بدون إنترنت».</p>
    <button class="btn" data-x="mine">${icon('clock')} خذ الوقت من هذا الجهاز</button>
    <div style="display:flex;gap:8px;align-items:center;margin-top:10px;flex-wrap:wrap"><input class="field" type="datetime-local" name="dt" style="max-width:260px"><button class="btn sm" data-x="set">ضبط</button></div></div>`);
  $('[name=ntp]', c).onchange = async (e) => {
    if (await guard(() => api.post('/api/admin/ntp', { on: e.target.checked }))) { toast(e.target.checked ? 'تم تشغيل وقت الإنترنت' : 'تم إيقاف وقت الإنترنت', 'ok'); reload(); }
    else e.target.checked = !e.target.checked;
  };
  const sb = $('[data-x=sync]', c);
  if (sb) sb.onclick = async () => { if (await guard(() => api.post('/api/admin/ntp/sync', {}))) { toast('طُلبت المزامنة', 'ok'); setTimeout(reload, 3000); } };
  const pad = (x) => String(x).padStart(2, '0');
  const now = new Date();
  $('[name=dt]', c).value = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}T${pad(now.getHours())}:${pad(now.getMinutes())}`;
  const setTime = async (v) => { if (await guard(() => api.post('/api/admin/time', { datetime: v }))) { toast('تم ضبط الوقت', 'ok'); reload(); } };
  $('[data-x=mine]', c).onclick = () => { const n = new Date(); setTime(`${n.getFullYear()}-${pad(n.getMonth() + 1)}-${pad(n.getDate())} ${pad(n.getHours())}:${pad(n.getMinutes())}:${pad(n.getSeconds())}`); };
  $('[data-x=set]', c).onclick = () => setTime($('[name=dt]', c).value);
  return c;
}

// ------------------------------------------------------------------ وضع بدون إنترنت، والاتصالات التي يبدؤها الجهاز وحده (البند 57)
function privacyCard(s, reload) {
  const c = h(`<div class="card" style="max-width:640px;margin-top:14px"><h4>${icon('shield')} العمل بدون إنترنت</h4>
    <label class="check sw"><input type="checkbox" name="off" ${s.offline ? 'checked' : ''}> <b>وضع بدون إنترنت</b></label>
    <p class="muted small">يوقف كل اتصال يبدؤه السيرفر بالخارج: التحديثات التلقائية، وضبط الوقت من الإنترنت، والبحث عن تحديثات HOME ANAB. التحديث بعدها من فلاشة (لوحة التحكم ← النظام ← التحديث).</p>
    <hr style="border:0;border-top:1px solid var(--border);margin:14px 0">
    <p class="muted small">${icon('shield')} لا يتصل الجهاز وحده بأي جهة خارجية إلا بما تشغّله هنا. متصفح التلفاز لا يتصل إلا بالسيرفر نفسه.</p>
    <label class="check sw"><input type="checkbox" name="au" ${s.auto_updates ? 'checked' : ''}> <b>تحديثات الأمان التلقائية</b></label>
    <p class="muted small">مرة كل يوم من خوادم ديبيان (تسد ثغرات النظام). لا تُرسل أي بيانات للعائلة. مطفأة افتراضياً.</p>
    <label class="check sw"><input type="checkbox" name="wx" ${s.weather ? 'checked' : ''}> <b>الطقس على التلفاز</b></label>
    <p class="muted small">كل نصف ساعة من Open-Meteo، ويُرسل إحداثيات مدينة المواقيت فقط (لا البيت). مطفأ افتراضياً.</p></div>`);
  $('[name=off]', c).onchange = async (e) => {
    if (await guard(() => api.post('/api/admin/offline', { on: e.target.checked }))) { toast(e.target.checked ? 'وضع بدون إنترنت مفعّل' : 'تم إيقاف وضع بدون إنترنت', 'ok'); reload(); }
    else e.target.checked = !e.target.checked;
  };
  const sw = (name, url, onMsg, offMsg) => {
    $(`[name=${name}]`, c).onchange = async (e) => {
      if (await guard(() => api.post(url, { on: e.target.checked }))) toast(e.target.checked ? onMsg : offMsg, 'ok');
      else e.target.checked = !e.target.checked;
    };
  };
  sw('au', '/api/admin/auto-updates', 'تحديثات الأمان التلقائية مفعّلة', 'تم إيقاف تحديثات الأمان التلقائية');
  sw('wx', '/api/admin/weather', 'الطقس مفعّل على التلفاز', 'تم إيقاف الطقس');
  return c;
}

// ------------------------------------------------------------------ البلوتوث
function btCard() {
  const c = h(`<div class="card" style="max-width:640px;margin-top:14px"><h4>${icon('activity')} البلوتوث ويد الألعاب</h4><div class="bb muted">جارٍ القراءة…</div></div>`);
  const b = $('.bb', c);
  const draw = (r) => {
    b.classList.remove('muted');
    if (!r.installed) {
      b.innerHTML = `<p>ثبّت دعم البلوتوث مرة واحدة (يحتاج إنترنت):</p><button class="btn primary" data-a="install">${icon('download')} تثبيت البلوتوث</button>`;
    } else if (!r.adapter) {
      b.innerHTML = '<p class="muted">لا يوجد محوّل بلوتوث في الجهاز. يمكنك شراء قطعة USB صغيرة للبلوتوث ووصلها.</p>';
    } else {
      b.innerHTML = `<button class="btn primary" data-a="pairpad">🎮 ربط يد جديدة</button>
        <p class="small muted" style="margin:8px 0 10px">ضع اليد في وضع الربط ثم اضغط الزر، والجهاز يجدها ويربطها وحده (45 ثانية):
          بلايستيشن 5 <b>Create + PS</b> · بلايستيشن 4 <b>Share + PS</b> · إكس بوكس زر الربط أعلى اليد · سويتش زر <b>Sync</b>. بعدها تكفي ضغطة على <b>PS</b> أو <b>Home</b> لتتصل.</p>
        <div class="devs"></div>
        <div style="margin-top:10px"><button class="btn ghost" data-x="others"></button>
        <button class="btn ghost" data-x="diag">🩺 تشخيص يد التحكم</button></div>
        <div class="others hidden" style="margin-top:8px"><button class="btn" data-a="scan">${icon('search')} البحث عن أجهزة أخرى</button><div class="devs2"></div></div>`;
      const isPad = (dv) => dv.pad ?? dv.icon === 'input-gaming';
      const padBox = $('.devs', b), box = $('.devs2', b);
      const nOther = r.devices.filter((dv) => !(isPad(dv) && dv.paired)).length;
      $('[data-x=others]', b).textContent = `أجهزة أخرى${nOther ? ` (${nOther})` : ''}: سماعات، لوحة مفاتيح…`;
      $('[data-x=others]', b).onclick = () => $('.others', b).classList.toggle('hidden');
      if (!r.devices.some((dv) => isPad(dv) && dv.paired)) padBox.innerHTML = '<p class="muted small">لا توجد يد مربوطة بعد.</p>';
      if (!nOther) box.innerHTML = '<p class="muted small">لا توجد أجهزة أخرى.</p>';
      // الأجهزة بلا اسم (عنوان MAC فقط) مطوية: غالباً هواتف وأجهزة الجيران
      const nameless = r.devices.filter((dv) => dv.named === false && !dv.paired);
      const shown = r.devices.filter((dv) => !(dv.named === false && !dv.paired));
      if (nameless.length) {
        const more = h(`<button class="btn ghost sm" style="margin-top:6px">إظهار ${nameless.length} أجهزة بلا اسم</button>`);
        more.onclick = () => { more.remove(); draw({ ...r, devices: r.devices.map((dv) => ({ ...dv, named: true })) }); };
        setTimeout(() => box.appendChild(more));
      }
      for (const dv of shown) {
        const row = h(`<div class="tv-tile"><span style="font-size:22px">${dv.icon === 'input-gaming' ? '🎮' : dv.icon && dv.icon.startsWith('audio') ? '🎧' : dv.icon === 'input-keyboard' ? '⌨️' : '🔵'}</span>
          <div class="tv-tt"><b></b><div class="muted small ltr">${esc(dv.mac)}${dv.rssi != null ? ` · ${dv.rssi > -60 ? '▂▄▆█' : dv.rssi > -75 ? '▂▄▆' : '▂▄'}` : ''}</div></div>
          ${dv.connected ? '<span class="badge ok">متصل</span>' : dv.paired ? '<span class="badge">مقترن</span>' : ''}
          ${dv.paired ? '' : '<button class="btn primary sm" data-p="pair">ربط</button>'}
          ${dv.paired && !dv.connected ? '<button class="btn sm" data-p="pair">اتصال</button>' : ''}
          <button class="btn ghost icon sm danger" data-p="remove" title="إزالة من القائمة">${icon('trash')}</button></div>`);
        $('b', row).textContent = dv.name;
        const bat = (window.__padBat || []).find((x) => x.mac && x.mac === (dv.mac || '').toUpperCase());   // البند 4
        if (bat) $('.tv-tt', row).insertAdjacentHTML('beforeend', `<div class="small ${bat.status !== 'Charging' && bat.capacity != null && bat.capacity <= 15 ? 'bad' : 'muted'}">${bat.status === 'Charging' ? '⚡ يشحن' : bat.status === 'Full' ? '🔋 مشحونة' : '🔋 البطارية'} ${bat.capacity != null ? bat.capacity + '%' : esc(bat.level || '')}${bat.model ? ` · <span translate="no">${esc(bat.model)}</span>` : ''}</div>`);
        $$('[data-p]', row).forEach(x => x.onclick = async () => {
          if (x.dataset.p === 'remove' && dv.paired && !(await confirmBox(`إزالة «${dv.name}»؟ ${dv.icon === 'input-gaming' ? 'لاستعمال اليد مرة أخرى ستحتاج إلى ربطها من جديد.' : 'لاستعماله مرة أخرى ستحتاج إلى ربطه من جديد.'}`, { ok: 'إزالة', danger: true }))) return;
          act(x.dataset.p, dv.mac);
        });
        (isPad(dv) && dv.paired ? padBox : box).appendChild(row);
      }
    }
    $$('[data-a]', b).forEach(x => x.onclick = () => act(x.dataset.a));
    const dg = $('[data-x=diag]', b); if (dg) dg.onclick = padDiag;
  };
  const padDiag = async () => {
    const d = await guard(() => api.get('/api/admin/pad/diag')); if (!d) return;
    const ok = (v) => (v ? '✅' : '❌');
    const k = d.kernel || [], m = d.modules || {}, bt = d.bt || {};
    const line = (t, v) => `<div style="margin:4px 0">${t} <span class="ltr" style="unicode-bidi:isolate">${esc(v)}</span></div>`;
    modal({ title: 'تشخيص يد التحكم', wide: true, body: `<div style="font-size:14px">
      ${line(`${ok(k.length)} النظام يرى اليد:`, k.map((x) => `${x.name} (${x.bus}, ${x.handlers})`).join(' | ') || 'لا')}
      ${line(`${ok(k.some((x) => /js\d/.test(x.handlers)))} ملف اليد للألعاب:`, (d.js || []).join(' | ') || '—')}
      ${line(`${ok(/\binput\b/.test(d.tv_groups || ''))} صلاحية التلفاز:`, d.tv_groups || '—')}
      ${line(`${ok(m.joydev && m.hid_playstation)} التعريفات:`, Object.entries(m).map(([n, v]) => n + (v ? '✓' : '✗')).join(' '))}
      ${line('🔵 البلوتوث:', bt.adapter || '—')}
      ${(bt.devices || []).map((x) => line('', `${x.name || x.mac} — paired:${x.paired} bonded:${x.bonded || '?'} trusted:${x.trusted} connected:${x.connected}`)).join('')}
      ${(d.log || []).length ? `<pre class="ltr" style="white-space:pre-wrap;font-size:12px;max-height:220px;overflow:auto;background:var(--bg2,#0001);padding:8px;border-radius:8px">${esc(d.log.join('\n'))}</pre>` : ''}
      <p class="muted small">صوّر هذه النافذة وأرسلها إن لم تعمل اليد.</p></div>` });
  };
  const act = async (a, mac) => {
    $$('button', b).forEach(x => { x.disabled = true; });
    toast({ install: 'جارٍ التثبيت…', scan: 'جارٍ البحث 15 ثانية…', pair: 'جارٍ الربط…', remove: 'جارٍ الإزالة…', pairpad: 'أبحث عن يد في وضع الربط (حتى 45 ثانية)…' }[a]);
    let r = null;
    try { r = await api.post(`/api/admin/bt/${a}`, { mac }); } catch (e) {
      const m = String(e.message || e);
      toast(/press the PS/i.test(m) ? 'تم الربط، لكن اليد لم تتصل بعد: اضغط زر PS في اليد مرة واحدة'
        : /not found|not available/i.test(m) ? 'لم نجد اليد: اضغط Create و PS معاً حتى يومض الضوء بسرعة، ثم «البحث» ثم «ربط» مباشرة'
        : /no controller/i.test(m) ? 'لم أجد يداً في وضع الربط. تأكد أن ضوءها يومض بسرعة، ثم جرّب مرة أخرى'
        : /could not remove/i.test(m) ? 'لم تنجح الإزالة. أطفئ الجهاز أو أبعده ثم حاول مرة أخرى'
        : /pairing failed/i.test(m) ? 'لم ينجح الربط. احذف اليد إن وُجدت، ثم ضعها في وضع الربط (Create + PS) وأعد المحاولة' : m, 'err');
    }
    if (r) { draw(r); if (a === 'pair' || a === 'pairpad') toast(`تم ربط ${(r.paired && r.paired.name) || 'اليد'} ✓ اضغط أي زر فيها`, 'ok'); }
    else $$('button', b).forEach(x => { x.disabled = false; });
  };
  api.get('/api/admin/pads/battery').then((r) => { window.__padBat = r.pads || []; }).catch(() => {})
    .finally(() => api.get('/api/admin/bt').then(draw).catch(e => { b.textContent = e.message; }));
  return c;
}
