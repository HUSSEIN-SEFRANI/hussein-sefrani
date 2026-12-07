// إضافة «قنوات TV»: نافذة المدير على سطح المكتب (إضافة القوائم واختيار القنوات). التطبيق نفسه على التلفاز في tv.html
import { $, $$, h, esc, icon, api, guard, toast, registerApp, modal, confirmBox } from '/static/js/core.js';

// البند 97: قنوات TV. المدير يضيف رابط M3U (أو ملفاً) ثم يختار القنوات التي تظهر على التلفاز وما يراه الأطفال
async function tvch(sc) {
    const p = h(`<div class="tvch" style="padding:18px 22px;max-width:760px;margin:0 auto"><h2 style="margin:0 0 6px">قنوات TV</h2>
      <p class="muted small" style="margin:0 0 12px">أضف رابط قائمة M3U من اشتراكك أو من مصدر تثق به، ثم اختر القنوات التي تظهر على التلفاز (لا القائمة كلها). يظهر مربع «TV» في التلفاز حين تختار قناة واحدة على الأقل. الأطفال لا يرون إلا ما تحدده لهم.</p>
      <button class="btn primary" data-a="add">${icon('plus')} إضافة قائمة M3U</button></div>`);
    sc.appendChild(p);
    const box = h('<div class="muted">جارٍ القراءة…</div>'); p.appendChild(box);
    const load = async () => {
      const r = await guard(() => api.get('/api/addons/tvch/admin')); if (!r) return;
      box.className = '';
      box.innerHTML = r.lists.length ? r.lists.map((L) => `<div class="card" style="max-width:640px;margin-bottom:12px">
        <h4>${esc(L.name)} <span class="badge">${L.count} قناة</span></h4>
        <div class="muted small">على التلفاز: <b>${L.selected}</b> · للأطفال: <b>${L.kids}</b></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">
          <button class="btn primary" data-pick="${L.id}">اختيار القنوات</button>
          ${L.url ? `<button class="btn" data-ref="${L.id}">${icon('refresh')} تحديث القائمة</button>` : ''}
          <button class="btn ghost" data-rm="${L.id}">${icon('trash')} حذف</button></div></div>`).join('')
        : '<p class="muted">لا توجد قوائم بعد. اضغط «إضافة قائمة M3U».</p>';
      $$('[data-pick]', box).forEach((b) => (b.onclick = () => pick(r.lists.find((x) => x.id === b.dataset.pick))));
      $$('[data-ref]', box).forEach((b) => (b.onclick = async () => { b.disabled = true; if (await guard(() => api.post(`/api/addons/tvch/admin/list/${b.dataset.ref}/refresh`, {}))) toast('حُدّثت القائمة', 'ok'); load(); }));
      $$('[data-rm]', box).forEach((b) => (b.onclick = async () => {
        const r2 = await fetch(`/api/addons/tvch/admin/list/${b.dataset.rm}`, { method: 'DELETE', headers: { 'X-Requested-With': 'fetch' } });
        if (!r2.ok) toast('تعذر الحذف', 'err'); load();
      }));
    };
    const pick = async (L) => {
      let q = '', g = '', only = false, off = 0;
      const body = h(`<div><div style="display:flex;gap:6px;flex-wrap:wrap"><input class="field" data-q placeholder="بحث باسم القناة…" style="flex:1;min-width:160px">
        <select class="field" data-g style="max-width:200px"><option value="">كل المجموعات</option></select>
        <label class="check"><input type="checkbox" data-only> المختارة فقط</label></div>
        <div class="muted small" data-n style="margin:6px 0"></div>
        <div style="display:flex;gap:6px;margin-bottom:6px"><button class="btn" data-all>تحديد النتائج الظاهرة للتلفاز</button><button class="btn ghost" data-none>إلغاء تحديدها</button></div>
        <div data-list style="max-height:50vh;overflow:auto"></div>
        <div style="margin-top:6px"><button class="btn" data-more style="display:none">المزيد</button></div></div>`);
      const list = $('[data-list]', body), n = $('[data-n]', body), more = $('[data-more]', body);
      const row = (c) => `<div class="tvch-row" data-k="${c.k}" style="display:flex;gap:10px;align-items:center;padding:5px 2px;border-bottom:1px solid var(--line,#e5e7eb)">
        <label class="check" style="flex:1;min-width:0"><input type="checkbox" data-sel ${c.sel ? 'checked' : ''}> <b>${esc(c.n)}</b> <span class="muted small">${esc(c.g)}</span></label>
        <label class="check small"><input type="checkbox" data-kid ${c.kid ? 'checked' : ''}> أطفال</label></div>`;
      const bind = (root) => $$('.tvch-row', root).forEach((r) => {
        const k = r.dataset.k, s = $('[data-sel]', r), kd = $('[data-kid]', r);
        s.onchange = async () => { if (!s.checked) kd.checked = false; await api.post('/api/addons/tvch/admin/select', { list: L.id, keys: [k], on: s.checked }); };
        kd.onchange = async () => { if (kd.checked) s.checked = true; await api.post('/api/addons/tvch/admin/select', { list: L.id, keys: [k], on: kd.checked, kids: true }); };
      });
      const fetchPage = async (append) => {
        if (!append) { off = 0; list.innerHTML = ''; }
        const r = await guard(() => api.get(`/api/addons/tvch/admin/list/${L.id}/channels?q=${encodeURIComponent(q)}&g=${encodeURIComponent(g)}&only=${only ? 1 : 0}&off=${off}`)); if (!r) return;
        const gs = $('[data-g]', body);
        if (gs.options.length === 1) r.groups.forEach((x) => gs.add(new Option(x, x)));
        const frag = h(`<div>${r.items.map(row).join('')}</div>`); bind(frag);
        while (frag.firstChild) list.appendChild(frag.firstChild);
        off += r.items.length; n.textContent = `${r.total} قناة`; more.style.display = off < r.total ? '' : 'none';
      };
      let t; $('[data-q]', body).oninput = (e) => { clearTimeout(t); t = setTimeout(() => { q = e.target.value.trim(); fetchPage(false); }, 300); };
      $('[data-g]', body).onchange = (e) => { g = e.target.value; fetchPage(false); };
      $('[data-only]', body).onchange = (e) => { only = e.target.checked; fetchPage(false); };
      more.onclick = () => fetchPage(true);
      const bulk = (on) => async () => {
        const keys = $$('.tvch-row', list).map((r) => r.dataset.k);
        if (!keys.length) return;
        await api.post('/api/addons/tvch/admin/select', { list: L.id, keys, on });
        $$('.tvch-row', list).forEach((r) => { $('[data-sel]', r).checked = on; if (!on) $('[data-kid]', r).checked = false; });
      };
      $('[data-all]', body).onclick = bulk(true); $('[data-none]', body).onclick = bulk(false);
      fetchPage(false);
      await modal({ title: `قنوات «${L.name}»`, body, buttons: [{ label: 'تم', cls: 'primary', value: true }] });
      load();
    };
    $('[data-a=add]', p).onclick = async () => {
      const body = h(`<div><label class="lbl">اسم القائمة</label><input class="field" name="name" placeholder="مثلاً: قنوات الأخبار">
        <label class="lbl">رابط M3U</label><input class="field ltr" name="url" placeholder="https://…">
        <label class="lbl">أو ملف M3U من جهازك</label><input class="field" type="file" name="f" accept=".m3u,.m3u8,.txt">
        <p class="muted small">يُجلب الرابط الآن مرة واحدة فقط (يحتاج إنترنت). لا يُرسل الجهاز شيئاً عنك.</p></div>`);
      const ok = await modal({ title: 'إضافة قائمة M3U', body, buttons: [{ label: 'إلغاء', value: null }, { label: 'إضافة', cls: 'primary', value: true, validate: async (b) => {
        const f = $('[name=f]', b).files[0], url = $('[name=url]', b).value.trim(), name = $('[name=name]', b).value.trim();
        if (!f && !url) { toast('ضع الرابط أو اختر ملفاً', 'err'); return false; }
        let r;
        if (f) { const fd = new FormData(); fd.append('file', f); fd.append('name', name); r = await fetch('/api/addons/tvch/admin/list', { method: 'POST', body: fd, headers: { 'X-Requested-With': 'fetch' } }); }
        else r = await fetch('/api/addons/tvch/admin/list', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'fetch' }, body: JSON.stringify({ name, url }) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok) { toast(j.error || 'تعذرت الإضافة', 'err', 9000); return false; }
        toast(`أُضيفت «${j.list.name}»: ${j.list.count} قناة. اختر الآن ما يظهر على التلفاز`, 'ok', 7000); return true;
      } }] });
      if (ok) load();
    };
    load();
  }

registerApp({
  id: 'addon-tvch', title: 'قنوات TV', icon: 'video', color: 'linear-gradient(135deg,#0ea5e9,#6366f1)', width: 760, height: 640, admin: true,
  open(win) { win.body.innerHTML = '<div class="scroll"></div>'; tvch($('.scroll', win.body)); },
});
