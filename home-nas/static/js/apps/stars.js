// HOME ANAB — نجوم العائلة: الرصيد، الإهداء، والإضافة والخصم للأب والأم (من الهاتف أو الكمبيوتر)
import { ME, $, h, esc, icon, api, guard, toast, form, registerApp, fmtDateTime } from '../core.js';

const REASONS = {
  give: ['ترتيب الغرفة 🧹', 'المساعدة في البيت 🏠', 'الصلاة في وقتها 🕌', 'قراءة القرآن 📖', 'إنهاء الواجبات 📚', 'إنهاء الطعام 🍽️', 'النوم مبكراً 😴', 'الكلام اللطيف 💬', 'مشاركة الإخوة 🤝'],
  take: ['عدم سماع الكلام', 'الشجار', 'التأخر عن النوم', 'عدم ترتيب الأغراض', 'الكلام غير اللطيف'],
  transfer: ['هدية 🎁', 'شكراً لمساعدتك 🙏', 'لأنك لطيف 💖', 'تهنئة 🎉', 'أردّ ما استلفته 🤝'],
};

registerApp({
  id: 'stars', title: 'نجوم العائلة', icon: 'star', color: 'linear-gradient(135deg,#fbbf24,#f97316)', width: 820, height: 640,
  open(win) {
    win.body.innerHTML = '<div class="scroll stars-app"></div>';
    const box = $('.scroll', win.body);
    let d = null;
    const face = (p) => `<span class="st-ava" translate="no">${p.photo_v ? `<img src="/api/users/${p.id}/photo?v=${p.photo_v}" alt="">` : esc((p.name || '?').slice(0, 1))}</span>`;
    const line = (x) => {
      const n = (v) => `<bdi translate="no">${esc(v || '?')}</bdi>`;
      const who = x.kind === 'transfer' ? `${n(x.from)} ← ${n(x.to)}` : x.kind === 'give' ? `${n(x.by)} <span>أعطى</span> ${n(x.to)}`
        : x.kind === 'learn' ? `📚 ${n(x.to)} <span>أنهى درساً</span>` : x.kind === 'game' ? `🎮 ${n(x.to)} <span>ربح من لعبة</span>` : `${n(x.by)} <span>خصم من</span> ${n(x.to)}`;
      return `<tr><td>${who}</td><td class="${x.kind === 'take' ? 'bad' : 'good'}" translate="no">${x.kind === 'take' ? '−' : '+'}${x.amount} ⭐</td><td translate="no">${esc(x.reason)}</td><td class="muted small">${fmtDateTime(x.ts)}</td></tr>`;
    };
    const draw = () => {
      const top1 = Math.max(0, ...d.people.map((p) => p.balance));
      box.innerHTML = `
        <div class="st-people">${[...d.people].sort((a, b) => b.balance - a.balance).map((p) => `<div class="st-p ${p.id === d.me ? 'me' : ''}">
          ${p.balance === top1 && top1 > 0 ? '<span class="st-crown">👑</span>' : ''}${face(p)}<b translate="no">${esc(p.name)}</b><span class="st-bal" translate="no">⭐ ${p.balance}</span></div>`).join('')
          || '<p class="muted">لا يوجد أفراد بعد. أضف ملفات العائلة من لوحة التحكم ← التلفاز والشاشة والصوت.</p>'}</div>
        <div class="st-acts">
          ${d.can_manage ? '<button class="btn primary" data-a="give">⭐ أعطِ نجوماً</button><button class="btn" data-a="take">➖ اخصم نجوماً</button>' : ''}
          ${d.my_balance != null ? `<button class="btn ${d.can_manage ? '' : 'primary'}" data-a="transfer">🎁 أهدِ من رصيدي (<span translate="no">${d.my_balance}</span>)</button>` : ''}
        </div>
        ${d.can_manage ? '<p class="muted small" style="margin:6px 0 0">«أعطِ نجوماً» لا ينقص من رصيدك. «أهدِ من رصيدي» ينقل من رصيدك أنت.</p>' : ''}
        ${d.can_manage ? `<div class="st-game muted small">📚 التطبيقات التعليمية تعطي نجمة واحدة عند إنهاء كل درس (الألعاب بلا نجوم): ${d.game_daily ? `حتى <b translate="no">${d.game_daily}</b> نجمة في اليوم لكل شخص` : '<b>متوقفة</b>'}
          <button class="btn sm" data-x="gd">تغيير</button></div>` : ''}
        <h4 style="margin:18px 0 8px">${icon('list')} آخر الحركات</h4>
        ${d.log.length ? `<table class="tbl"><tbody>${d.log.map(line).join('')}</tbody></table>` : `<p class="muted">لا توجد حركات بعد. كل شخص يبدأ بـ <span translate="no">${d.start}</span> نجوم ⭐</p>`}`;
      box.querySelectorAll('[data-a]').forEach((b) => (b.onclick = () => act(b.dataset.a)));
      const gd = box.querySelector('[data-x=gd]');
      if (gd) gd.onclick = async () => {
        const v = await form('نجوم التعليم', [
          { name: 'n', label: 'أكثر عدد من النجوم يربحه كل شخص من التطبيقات التعليمية في اليوم (0 = لا نجوم)', type: 'number', value: d.game_daily },
        ], { ok: 'حفظ' });
        if (!v) return;
        const r = await guard(() => api.post('/api/stars/settings', { game_daily: +v.n || 0 }));
        if (r) { d = r; draw(); toast('تم الحفظ', 'ok'); }
      };
    };
    const act = async (kind) => {
      const people = d.people.filter((p) => kind !== 'transfer' || p.id !== d.me);
      const title = { transfer: 'أهدِ من رصيدك', give: 'أعطِ نجوماً', take: 'اخصم نجوماً' }[kind];
      const maxMove = d.max_move || 1000;
      const amounts = [1, 2, 3, 5, 10, 20].filter((n) => kind !== 'transfer' || n <= d.my_balance);
      if (!amounts.length) {
        toast(d.can_manage ? 'رصيدك صفر. لتعطي نجوماً دون أن ينقص رصيدك اختر «⭐ أعطِ نجوماً»' : 'رصيدك صفر، لا تستطيع الإهداء الآن', 'err');
        return;
      }
      const v = await form(title, [
        { name: 'to', label: 'لمن؟', type: 'select', options: people.map((p) => ({ value: p.id, label: `${p.name} (⭐ ${p.balance})` })) },
        { name: 'amount', label: kind === 'transfer' ? `كم نجمة؟ (رصيدك ${d.my_balance})` : 'كم نجمة؟', type: 'select', value: 1, options: amounts.map((n) => ({ value: n, label: String(n) })) },
        { name: 'custom', label: 'أو اكتب رقماً آخر', type: 'number', placeholder: 'مثلاً 7', hint: 'اختياري، ويغلب الاختيار أعلاه' },
        { name: 'preset', label: 'السبب', type: 'select', value: REASONS[kind][0], options: [...REASONS[kind].map((r) => ({ value: r, label: r })), { value: '', label: 'سبب آخر (اكتبه أدناه)' }] },
        { name: 'reason', label: 'سبب آخر', placeholder: 'اختياري إذا اخترت سبباً من القائمة' },
      ], { ok: title });
      if (!v) return;
      const reason = (v.reason || '').trim() || v.preset;
      if (!reason) { toast('اكتب السبب', 'err'); return; }
      // الرقم الاختياري يغلب القائمة؛ ويُرفض ما ليس عدداً صحيحاً بين 1 والحد
      const typed = String(v.custom ?? '').trim();
      let amount = +v.amount;
      if (typed) {
        amount = Number(typed);
        if (!Number.isInteger(amount) || amount < 1 || amount > maxMove) { toast(`اكتب عدداً صحيحاً من 1 إلى ${maxMove}`, 'err'); return; }
      }
      const r = await guard(() => api.post(kind === 'transfer' ? '/api/stars/transfer' : '/api/stars/adjust', { to: +v.to, amount, reason, kind }));
      if (r) { d = r; draw(); toast(kind === 'take' ? 'تم الخصم' : 'تم ⭐', 'ok'); }
    };
    (async () => { d = await guard(() => api.get('/api/stars')); if (d) draw(); })();
  },
});
