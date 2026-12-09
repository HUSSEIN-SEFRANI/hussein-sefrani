"""البند 99: تجهيز الفيديو للتلفاز لا يتوقف كله إذا علق ffmpeg على ملف واحد.
قبل الإصلاح: لا مهلة على ffmpeg، فملف يعلق (كرت الشاشة أو ملف تالف) يوقف الطابور كله عند 0% ولا يُجهَّز بعده شيء.
بعده: مراقب تقدّم يقتل العملية العالقة، فتُجرَّب الطريقة التالية (المعالج بدل كرت الشاشة)، وإلا يُعلَّم الملف «تعذّر» ويكمل الباقي."""
import os, stat, subprocess, sys, tempfile, threading, time
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP)); os.chdir(APP)
os.environ["HSEF_PREP_DELAY"] = "0"
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, tv, tvvideo
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
T = Path(tempfile.mkdtemp())
REAL = tvvideo.FFMPEG
# ffmpeg وهمي: يعلق إذا كان في أوامره الكلمة HANG_ALWAYS (ملف تالف)، أو في أول محاولة فقط إذا وُجد HANG_ONCE (كرت شاشة يعلق)
fake = T / "ffmpeg"
fake.write_text(f"""#!/bin/bash
args="$*"
if [[ "$args" == *HANG_ALWAYS* ]]; then exec sleep 600; fi
if [[ "$args" == *HANG_ONCE* ]] && [ ! -e "{T}/once" ]; then touch "{T}/once"; exec sleep 600; fi
if [[ "$args" == *SLOW_PAUSED* ]]; then sleep 5; fi
exec "{REAL}" "$@"
""")
fake.chmod(0o755)
tvvideo.FFMPEG = str(fake)
tvvideo.STALL_SECS = 3          # الافتراضي 240 ث؛ هنا ثوانٍ للاختبار

cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 80, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,tv_role) VALUES ('baba',?,1,'x','adult')", (generate_password_hash("p"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["tv_uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
c.post("/api/admin/tv/users/1/defaults", json={"role": "adult"})
vt = db.execute("SELECT id FROM tv_tiles WHERE title='الفيديو'").fetchone()["id"]
folder = P.homes / "baba" / "التلفاز" / "الفيديو"; folder.mkdir(parents=True, exist_ok=True)
def mk(name, vcodec):
    subprocess.run([REAL, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=2:size=320x240:rate=15", "-c:v", vcodec, "-pix_fmt", "yuv420p", str(folder / name)], check=True)
mk("a_HANG_ALWAYS.avi", "mpeg4")      # يعلق دائماً: تالف
mk("b_good.avi", "mpeg4")             # سليم، يأتي بعد التالف
mk("c_HANG_ONCE.mkv", "libx264")      # h264 في MKV: المحاولة الأولى (نقل بلا تحويل) تعلق ثم تنجح التالية
v = tvvideo.get(P.cache)
tv.start_tv_prep(P)
t0 = time.time()
for _ in range(120):
    time.sleep(0.5)
    if v.prep["state"] == "done": break
took = time.time() - t0
st = {k: v.prep[k] for k in ("total", "ready", "todo", "failed")}
res.append(ok(v.prep["state"] == "done", f"التجهيز يكمل ولا يعلق عند الملف التالف (الحالة {v.prep['state']}، {st}، خلال {took:.0f} ث)"))
mode = lambda n: c.get(f"/api/tv/tile/{vt}/vinfo?p={n}").get_json().get("mode")
res.append(ok(mode("b_good.avi") == "ready", "الملف السليم الذي بعد التالف جُهّز (يفتحه التلفاز فوراً)"))
res.append(ok(mode("c_HANG_ONCE.mkv") == "ready", "كرت الشاشة علق مرة ← قُتلت العملية وجُرّبت الطريقة التالية ونجح"))
res.append(ok(st["failed"] == 1, "الملف التالف وحده عُلّم «تعذّر» (لا يُعاد كل مرة)"))
import psutil
left = [p for p in psutil.process_iter(["cmdline"]) if (p.info.get("cmdline") or [])[:2] == ["sleep", "600"]]
res.append(ok(not left, "لا تبقى عمليات ffmpeg عالقة بعد الانتهاء"))

# ما دام التجهيز موقوفاً مؤقتاً (التلفاز يُستعمل: SIGSTOP) لا تُحسب مدة الإيقاف كأنها تعليق
(folder / "a_HANG_ALWAYS.avi").unlink(); (folder / "b_good.avi").unlink(); (folder / "c_HANG_ONCE.mkv").unlink()
mk("d_SLOW_PAUSED.avi", "mpeg4")
f = folder / "d_SLOW_PAUSED.avi"; key = v.key(f)
v.jobs[key] = {"progress": 0}
th = threading.Thread(target=lambda: v.transcode(key, f, bg=True), daemon=True); th.start()
time.sleep(0.8); v.bg_paused = True          # كأن التلفاز طلب فيديو: التجهيز في الخلفية موقوف مؤقتاً (أطول من STALL_SECS)
time.sleep(5.5); v.bg_paused = False
th.join(30)
res.append(ok(v.out(key).exists() and not v.jobs[key].get("error"), "التوقف المؤقت المشروع لا يُقتل كأنه تعليق"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
