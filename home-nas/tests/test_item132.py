"""البند 132: خيارات تشغيل الفيديو في التلفاز: تكرار، عشوائي، حجم الصورة، سرعة."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve()
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
js = (APP / "static/js/tv.js").read_text(encoding="utf-8")
css = (APP / "static/css/tv.css").read_text(encoding="utf-8")
a = js.index("// البند 132: تكرار")
b = js.index("// ============================================================== الصوتيات")
code = js[a:b]
vs = code.split("function videoScreen(")[1]
node = shutil.which("node")

# 1) فحوص ثابتة
res.append(ok(all(k in vs for k in ["hsef-vrep", "hsef-vshuf", "hsef-vfit"]) and vs.count("localStorage.") == 4 and vs.count("try {") >= 2, "الحفظ في localStorage بمفاتيح hsef-v… داخل try/catch"))
res.append(ok(all(k in code for k in ['"contain"', '"cover"', '"fill"', "0.75, 1, 1.25, 1.5, 2", "playbackRate"]), "حجم الصورة (ملاءمة/تقريب/تمديد) والسرعات الخمس"))
res.append(ok('k === "F2"' in vs and 'faceIcon("left"' in vs and 'faceIcon("up"' in vs and "ContextMenu" in vs, "اختصارات وجه القبضة (الأيسر: تكرار، العلوي: خيارات) في التلميحات"))
res.append(ok(all(k in vs for k in ["MediaPlayPause", "MediaFastForward", "MediaRewind", "volUp()", "volDown()", "MediaTrackNext", "PageUp"]), "المفاتيح القديمة باقية"))
res.append(ok(".vopts" in css and "vopts" in vs and "tvvideo" not in code, "تنسيق صف الخيارات، ولا مساس بتجهيز الفيديو"))

# 2) الدوال النقية في node + 3) متصفح
if not node:
    res.append(ok(False, "node غير متوفر"))
else:
    pure = code.split("const VID_FITS")[0]
    t = f"""{pure}
const A=[];const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
const T=(c,m)=>A.push([!!c,m]);
const seq=[0,1,2];
T(nextIndex('none',false,0,3,[])===1,'تسلسل: التالي');
T(nextIndex('none',false,2,3,[])===-1,'تسلسل بلا تكرار: آخر مقطع يخرج');
T(nextIndex('all',false,2,3,[])===0,'تكرار الكل: يعود للأول');
T(nextIndex('one',false,1,3,[])===1,'تكرار المقطع');
T(nextIndex('one',false,2,3,[],true)===-1,'زر التالي لا يكرر المقطع');
T(nextIndex('one',false,0,3,[],true)===1,'زر التالي مع تكرار المقطع يتقدم');
T(nextIndex('none',false,0,1,[])===-1,'مقطع واحد بلا تكرار يخرج');
T(nextIndex('all',false,0,1,[])===0,'مقطع واحد وتكرار الكل يعيده');
const o=[2,0,1];
T(nextIndex('none',true,2,3,o)===0&&nextIndex('none',true,0,3,o)===1,'عشوائي: يتبع الترتيب');
T(nextIndex('none',true,1,3,o)===-1,'عشوائي بلا تكرار: انتهى');
T(nextIndex('all',true,1,3,o)===-2,'عشوائي وتكرار الكل: إعادة خلط');
T(nextIndex('all',true,0,1,[0])===0,'عشوائي بمقطع واحد');
T(prevIndex(false,2,[])===1&&prevIndex(false,0,[])===-1,'السابق تسلسلاً');
T(prevIndex(true,0,o)===2&&prevIndex(true,2,o)===-1,'السابق عشوائياً');
let ok1=true,ok2=true,ok3=true;
for(let n=1;n<=9;n++)for(let f=0;f<n;f++){{const s=shuffleOrder(n,f);if(s[0]!==f||!eq([...s].sort((x,y)=>x-y),[...Array(n).keys()]))ok1=false;}}
T(ok1,'خلط يبدأ بالمقطع الجاري ويشمل الكل مرة واحدة');
for(let n=2;n<=9;n++)for(let l=0;l<n;l++)for(let r=0;r<20;r++){{const s=shuffleOrder(n,-1,l,()=>Math.random());if(s[0]===l)ok2=false;}}
T(ok2,'إعادة الخلط لا تبدأ بالمقطع الأخير نفسه');
for(let r=0;r<50;r++){{let order=shuffleOrder(5,2),i=2,played=[2];while(true){{let j=nextIndex('all',true,i,5,order);if(j===-2){{order=shuffleOrder(5,-1,i);j=order[0];}}if(played.length>=15)break;if(j===i)ok3=false;played.push(j);i=j;}}}}
T(ok3,'عشوائي متكرر: لا يتكرر مقطع متتالياً');
console.log(JSON.stringify(A));"""
    r = subprocess.run([node, "-e", t], capture_output=True, text=True)
    try:
        for c, m in json.loads(r.stdout.strip().splitlines()[-1]): res.append(ok(c, m))
    except Exception:
        res.append(ok(False, "الدوال النقية: " + (r.stderr or r.stdout)[-300:]))

    has_pw = subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0
    if not has_pw:
        res.append(ok(True, "Playwright غير متوفر: تخطّي فحوص المتصفح"))
    else:
        tmp = tempfile.mkdtemp()
        runner = Path(tmp) / "run.js"
        runner.write_text(r"""
const { chromium } = require('playwright');
let b;
(async () => {
  b = await chromium.launch(); const p = await b.newPage();
  await p.route('http://t.test/', (r) => r.fulfill({ contentType: 'text/html', body: '<html dir="rtl"><body></body></html>' }));
  await p.goto('http://t.test/');
  const out = await p.evaluate((code) => {
    const R = []; const T = (c, m) => R.push([!!c, m]);
    window.__scr = null; let popped = 0, loaded = [];
    const h = (s) => { const d = document.createElement('div'); d.innerHTML = s.trim(); const e = d.firstChild; document.body.appendChild(e); return e; };
    const env = { h, A: { PAUSE: '' }, PREP: '', pad: (n) => String(n).padStart(2, '0'), faceIcon: () => '<i></i>', stopBg() {}, toast() {},
      videoSource: async (...a) => { loaded.push(a[0]); return undefined; }, vinfoUrl: (t, q) => q, fileUrl: (t, q) => q,
      volUp() { env.vol = (env.vol || 0) + 1; }, volDown() {}, pop() { popped++; }, push(s) { window.__scr = s; } };
    const names = Object.keys(env);
    const f = new Function(...names, code + '; return videoScreen;');
    const vs = f(...names.map((k) => env[k]));
    try { localStorage.clear(); } catch (e) {}
    vs({}, ['a.mp4', 'b.mp4', 'c.mp4'], 0);
    const s = window.__scr, v = document.querySelector('video'), key = (k) => s.key({ key: k });
    const btn = (c) => document.querySelector('.' + c);
    T(v.style.objectFit === 'contain', 'الافتراضي: ملاءمة');
    T(btn('js-vrep').textContent.includes('بلا تكرار') && btn('js-vshuf').textContent.includes('بالتسلسل'), 'الافتراضي: بلا تكرار وبالتسلسل');
    T(key('ContextMenu') === true && !document.querySelector('.vopts').hidden, 'زر الخيارات يفتح الصف');
    key('Enter'); T(btn('js-vrep').textContent.includes('تكرار المقطع'), 'موافق على «تكرار» يغيّر الحالة');
    key('ArrowLeft'); key('Enter');   // RTL: اليسار = التالي (الترتيب)
    T(btn('js-vshuf').textContent.includes('عشوائي'), 'التنقل بالسهم ثم موافق: عشوائي');
    key('ArrowLeft'); key('Enter'); T(v.style.objectFit === 'cover', 'تقريب: object-fit: cover');
    key('Enter'); T(v.style.objectFit === 'fill', 'تمديد: object-fit: fill');
    key('Enter'); T(v.style.objectFit === 'contain', 'ثم ملاءمة');
    key('ArrowLeft'); key('Enter'); T(v.playbackRate === 1.25, 'سرعة 1.25×');
    const before = v.playbackRate; key('Enter'); T(v.playbackRate !== before, 'السرعة تتغير بموافق');
    T(v.defaultPlaybackRate === v.playbackRate, 'defaultPlaybackRate يتبع (تبقى بين المقاطع)');
    T(key('Escape') === true && document.querySelector('.vopts').hidden, 'رجوع يغلق صف الخيارات أولاً');
    T(key('Escape') === false, 'رجوع ثانية تخرج (غير مُستهلكة)');
    T(localStorage.getItem('hsef-vrep') === 'one' && localStorage.getItem('hsef-vshuf') === '1' && localStorage.getItem('hsef-vfit') === 'contain', 'القيم محفوظة');
    T(key('ArrowRight') === true && key('ArrowUp') === true && env.vol === 1 && key('MediaPlayPause') === true && key('x') === false, 'الترجيع والصوت والإيقاف كما كانت');
    // انتهاء المقطع مع تكرار المقطع: لا خروج
    v.dispatchEvent(new Event('ended')); T(popped === 0, 'تكرار المقطع: لا يخرج عند الانتهاء');
    key('F2'); key('F2'); // one -> all -> none
    T(btn('js-vrep').textContent.includes('بلا تكرار'), 'F2 يدور على حالات التكرار');
    // شاشة جديدة: القيم المحفوظة تُقرأ، السرعة تعود 1×
    document.body.innerHTML = '';
    vs({}, ['a.mp4', 'b.mp4'], 0);
    const v2 = document.querySelector('video');
    T(v2.playbackRate === 1 && document.querySelector('.js-vshuf').textContent.includes('عشوائي'), 'شاشة جديدة: السرعة 1× والباقي محفوظ');
    // تقدّم بلا تكرار حتى النهاية يخرج
    localStorage.setItem('hsef-vshuf', '0'); localStorage.setItem('hsef-vrep', 'none');
    document.body.innerHTML = ''; loaded = []; vs({}, ['a.mp4', 'b.mp4'], 1);
    window.__scr.key({ key: 'MediaTrackNext' }); T(popped === 0, 'زر التالي في آخر مقطع لا يخرج');
    document.querySelector('video').dispatchEvent(new Event('ended')); T(popped === 1, 'انتهاء آخر مقطع بلا تكرار يخرج');
    localStorage.setItem('hsef-vrep', 'all'); document.body.innerHTML = ''; loaded = []; vs({}, ['a.mp4', 'b.mp4'], 1);
    document.querySelector('video').dispatchEvent(new Event('ended')); T(popped === 1 && loaded[loaded.length - 1] === 'a.mp4', 'تكرار الكل يعود للأول');
    return R;
  }, require('fs').readFileSync(process.argv[2], 'utf8'));
  console.log(JSON.stringify(out)); await b.close();
})().catch((e) => { console.log(JSON.stringify([[false, 'متصفح: ' + e.message.slice(0, 200)]])); }).finally(() => b && b.close());
""", encoding="utf-8")
        cf = Path(tmp) / "code.js"; cf.write_text(code, encoding="utf-8")
        r = subprocess.run([node, str(runner), str(cf)], capture_output=True, text=True, cwd=tmp, timeout=120,
                           env={**__import__("os").environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()})
        try:
            for c, m in json.loads(r.stdout.strip().splitlines()[-1]): res.append(ok(c, m))
        except Exception:
            res.append(ok(False, "المتصفح: " + (r.stderr or r.stdout)[-300:]))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
