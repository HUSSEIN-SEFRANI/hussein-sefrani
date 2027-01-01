// إضافة «الحديث الشريف»: نافذة على سطح المكتب تعرض التطبيق نفسه (tv.html) بإطار
import { registerApp } from '/static/js/core.js';

registerApp({
  id: 'addon-hadith', title: 'الحديث الشريف', icon: 'book', color: 'linear-gradient(135deg,#0f766e,#065f46)', width: 900, height: 680,
  open(win) { win.body.innerHTML = '<iframe src="/addons/hadith/tv.html" style="border:0;width:100%;height:100%"></iframe>'; },
});
