"""البند 3: توقيع التحديثات (Ed25519).
- الجهاز (hsef-extras): تحقق Ed25519 بـ Python وحده (أمثلة RFC 8032 ومفاتيح عشوائية)، وحالات latest.json (ok/bad/missing/nokeys)،
  وفي المرحلة 2 (SIG_ENFORCE) يُرفض التحديث غير الموقّع قبل التنزيل ويُغلق الطريق الاحتياطي.
- النشر (homenas-iso.yml): خطوة التوقيع نفسها تُشغَّل هنا بمفتاح تجريبي: تنتج latest.json يقبله الجهاز، وتتوقف إن لم يطابق
  المفتاحُ السري المفاتيحَ العامة، وتوقّع بلا مفتاح بتحذير (المرحلة 1) وتتوقف بلا مفتاح في المرحلة 2.
- tools/update-keys.html: يصنع المفتاحين في Chromium بلا أي اتصال، والمفتاح السري الذي يصنعه يوقّع توقيعاً يقبله الجهاز."""
import base64, importlib.machinery, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
APP = Path(sys.argv[1]).resolve(); ROOT = APP.parent
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
os.environ["HSEF_EXTRAS_FAKE"] = "1"
EXTRAS = APP / "appliance/hsef-extras"


def load(path=EXTRAS):
    loader = importlib.machinery.SourceFileLoader("hx_" + str(abs(hash(str(path)))), str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader); m = importlib.util.module_from_spec(spec); loader.exec_module(m)
    return m


hx = load()
T = Path(tempfile.mkdtemp())

# 1) RFC 8032 (اختبار 1) + تعديل بايت واحد
pub = bytes.fromhex("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
sig = bytes.fromhex("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
res.append(ok(hx.ed25519_verify(pub, b"", sig) and not hx.ed25519_verify(pub, b"\x00", sig)
              and not hx.ed25519_verify(pub, b"", sig[:-1] + bytes([sig[-1] ^ 1])), "Ed25519 بـ Python وحده: مثال RFC 8032 يُقبل، وأي تعديل يُرفض"))


# مفتاح تجريبي بـ openssl (موجود على GitHub وفي هذه البيئة)
def genkey(name):
    pem = T / f"{name}.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(pem)], check=True, capture_output=True)
    der = subprocess.run(["openssl", "pkey", "-in", str(pem), "-pubout", "-outform", "DER"], check=True, capture_output=True).stdout
    return pem, der[-32:].hex()


def sign(pem, msg: bytes) -> str:
    (T / "m").write_bytes(msg)
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(pem), "-rawin", "-in", str(T / "m"), "-out", str(T / "s")], check=True, capture_output=True)
    return base64.b64encode((T / "s").read_bytes()).decode()


pem1, pub1 = genkey("k1"); pem2, pub2 = genkey("k2"); pem3, pub3 = genkey("other")
d = {"version": "2.0.4", "file": "hsef-app-2.0.4.tar.gz", "sha256": "ab" * 32}
signed = d | {"sig": sign(pem1, hx.sig_message(d["version"], d["file"], d["sha256"]))}
signed2 = d | {"sig": sign(pem2, hx.sig_message(d["version"], d["file"], d["sha256"]))}
os.environ["HSEF_UPDATE_KEYS"] = f"{pub1},{pub2}"
states = [hx.sig_state(signed), hx.sig_state(signed2), hx.sig_state(d),
          hx.sig_state(signed | {"version": "9.9"}), hx.sig_state(signed | {"sha256": "cd" * 32}), hx.sig_state(signed | {"file": "evil.tar.gz"}),
          hx.sig_state(d | {"sig": sign(pem3, hx.sig_message(d["version"], d["file"], d["sha256"]))}), hx.sig_state(signed | {"sig": "@@"})]
res.append(ok(states == ["ok", "ok", "missing", "bad", "bad", "bad", "bad", "bad"],
              f"latest.json: الموقّع بالأساسي أو الاحتياطي يُقبل، وغير الموقّع «missing»، وتعديل الإصدار أو البصمة أو الملف أو مفتاح غريب «bad» ← {states}"))
del os.environ["HSEF_UPDATE_KEYS"]
REAL = ["d23e676a532c468389e31d3b8e45d052015213a915e1a96985b239a138a3b364", "61fa1b8b9aed922fc888b5bf9bf8fc17935263d207d958b97cfb1d0b3b0173e1"]
res.append(ok(hx.UPDATE_KEYS == REAL and len(hx.update_keys()) == 2,
              "المفتاحان العامّان لصاحب المشروع (الأساسي ثم الاحتياطي، 2026-12-01) في hsef-extras، وكلاهما صالح"))
secret_hits = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and p.suffix in ("", ".pem", ".py", ".yml", ".txt", ".json", ".md")
               and p.stat().st_size < 3_000_000 and "BEGIN PRIVATE KEY-----\nMC4" in p.read_text(errors="ignore")]
res.append(ok(not secret_hits, f"لا مفتاح Ed25519 سري في أي ملف من المستودع ← {secret_hits or 'لا شيء'}"))

# 2) الجهاز: المرحلة 1 تسجّل فقط، والمرحلة 2 ترفض قبل التنزيل، والطريق الاحتياطي يُغلق
hx.UPD_SIG = T / "update-signature"
calls = []
hx.latest_release = lambda: {"version": "2.0.4", "url": "http://x/pkg", "sha256": None, "signature": "missing"}
import urllib.request as _u
_u.urlopen = lambda *a, **k: calls.append(a) or (_ for _ in ()).throw(OSError("no network in test"))
hx.SIG_ENFORCE = True
try:
    hx.update_apply(); refused = False
except SystemExit:
    refused = True
rec = json.loads(hx.UPD_SIG.read_text())
res.append(ok(refused and not calls and rec["state"] == "missing", f"المرحلة 2: تحديث غير موقّع يُرفض قبل أي تنزيل، وتُسجَّل الحالة ← {rec}"))
hx.SIG_ENFORCE = False; calls.clear()
try:
    hx.update_apply()
except (SystemExit, OSError):
    pass
res.append(ok(len(calls) == 1, "المرحلة 1 (2.0.4–2.0.5): غير الموقّع كان يُسجَّل فقط ويكمل التحديث"))
src = EXTRAS.read_text(encoding="utf-8")
res.append(ok("\nSIG_ENFORCE = True\n" in src and "if SIG_ENFORCE:   # الطريق الاحتياطي" in src and '"sig_blocked"' in src,
              "هذا الإصدار في المرحلة 2 (SIG_ENFORCE = True)، والطريق الاحتياطي (صفحة الإصدار بلا بصمة) مغلق، وsig_blocked للواجهة"))

# 3) النشر: خطوة التوقيع من homenas-iso.yml تُشغَّل كما هي حتى `cd "$D"`
wf = (ROOT / ".github/workflows/homenas-iso.yml").read_text(encoding="utf-8")
step = wf.split('- name: Publish the update package (branch "updates", read by the devices)')[1]
script = step.split("run: |\n", 1)[1].split('\n          cd "$D"')[0]
script = "\n".join(l[10:] for l in script.splitlines()).replace("${{ steps.meta.outputs.version }}", "2.0.4")


def run_ci(keys, secret, enforce=False):
    w = Path(tempfile.mkdtemp()); (w / "home-nas/appliance").mkdir(parents=True)
    s = re.sub(r"UPDATE_KEYS: list\[str\] = \[.*?\n\]|UPDATE_KEYS: list\[str\] = \[\]", lambda m: f"UPDATE_KEYS: list[str] = {keys!r}", src, count=1, flags=re.S)
    assert repr(keys) in s
    s = re.sub(r"^SIG_ENFORCE = (True|False)$", f"SIG_ENFORCE = {enforce}", s, count=1, flags=re.M)
    (w / "home-nas/appliance/hsef-extras").write_text(s, encoding="utf-8")
    (w / "home-nas/hsef-app-2.0.4.tar.gz").write_bytes(b"package")
    env = {k: v for k, v in os.environ.items() if k not in ("HSEF_EXTRAS_FAKE", "HSEF_UPDATE_KEYS")}
    env |= {"RUNNER_TEMP": str(w / "tmp"), "UPDATE_SIGNING_KEY": secret}
    (w / "tmp").mkdir()
    r = subprocess.run(["bash", "-e", "-c", script], cwd=w, env=env, capture_output=True, text=True)
    lj = w / "tmp/updates/latest.json"
    return r.returncode, (json.loads(lj.read_text()) if lj.exists() else None), r.stdout + r.stderr, w


rc, lj, out, w = run_ci([pub1, pub2], pem1.read_text(), enforce=True)
hx2 = load(w / "home-nas/appliance/hsef-extras")
res.append(ok(rc == 0 and lj and lj.get("sig") and hx2.sig_state(lj) == "ok" and lj["sha256"] == __import__("hashlib").sha256(b"package").hexdigest()
              and not (w / "tmp/k.pem").exists(), f"النشر بالمفتاح الأساسي: latest.json موقّع ويقبله الجهاز، وملف المفتاح يُحذف فوراً ← rc={rc} {out.strip()[-80:]}"))
rc, lj, out, _ = run_ci([pub2], pem1.read_text())
res.append(ok(rc != 0 and "does not match" in out, "النشر بمفتاح سري لا يطابق المفاتيح العامة في الجهاز يتوقف (فلا تصل الأجهزة تحديثاً سترفضه)"))
rc, lj, out, _ = run_ci([pub1], "")
res.append(ok(rc == 0 and lj and "sig" not in lj and "NOT signed" in out, "المرحلة 1 بلا مفتاح في GitHub Secrets: ينشر بلا توقيع مع تحذير (كما قبل البند 3)"))
rc, lj, out, _ = run_ci([pub1], "", enforce=True)
res.append(ok(rc != 0 and "missing" in out, "المرحلة 2 بلا مفتاح: النشر يتوقف"))

# 3ب) فحص السر: tools/check-signing-key.sh (في كل بناء، وفي الفحص السريع check-signing-key.yml)
cscript = (ROOT / "tools/check-signing-key.sh").read_text(encoding="utf-8")
res.append(ok("run: bash tools/check-signing-key.sh" in wf and "run: bash tools/check-signing-key.sh" in (ROOT / ".github/workflows/check-signing-key.yml").read_text(encoding="utf-8"),
              "الفحص نفسه في كل بناء وفي الفحص السريع (أقل من دقيقة، يدوياً من Actions)"))


def run_check(keys, secret):
    w = Path(tempfile.mkdtemp()); (w / "home-nas/appliance").mkdir(parents=True)
    s = re.sub(r"UPDATE_KEYS: list\[str\] = \[.*?\n\]", lambda m: f"UPDATE_KEYS: list[str] = {keys!r}", src, count=1, flags=re.S)
    (w / "home-nas/appliance/hsef-extras").write_text(s, encoding="utf-8"); (w / "tmp").mkdir()
    env = {k: v for k, v in os.environ.items() if k not in ("HSEF_EXTRAS_FAKE", "HSEF_UPDATE_KEYS")} | {"RUNNER_TEMP": str(w / "tmp"), "UPDATE_SIGNING_KEY": secret}
    r = subprocess.run(["bash", "-e", "-c", cscript], cwd=w, env=env, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr, not (w / "tmp/k.pem").exists()


c_ok = run_check([pub2, pub1], pem1.read_text()); c_bad = run_check([pub2], pem1.read_text())
c_none = run_check([pub1], ""); c_junk = run_check([pub1], "-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----")
c_pub = run_check([pub1], pub1); c_pubs = run_check([pub1], f"الأساسي: {pub1}\nالاحتياطي: {pub2}")
c_dots = run_check([pub1], "-----BEGIN PRIVATE KEY-----\n" + "•" * 64 + "\n-----END PRIVATE KEY-----")
c_head = run_check([pub1], "Aa-some-password-1"); c_tail = run_check([pub1], pem1.read_text().split("-----END")[0])
hints = [("PUBLIC key (64" in c_pub[1]), ("two PUBLIC keys" in c_pubs[1]), ("BEGIN PRIVATE KEY----- is missing" in c_head[1]),
         ("END PRIVATE KEY----- is missing" in c_tail[1]), ("damaged" in c_junk[1]), ("dots (•)" in c_dots[1])]
leak = any(s in out for s, out in [(pub1, c_pub[1]), ("Aa-some-password-1", c_head[1]), (pem1.read_text().split("\n")[1], c_tail[1])])
res.append(ok(all(hints) and not leak and all(c[0] != 0 for c in (c_pub, c_pubs, c_head, c_tail)),
              f"إن كان السر خاطئاً يقول البناء السبب بالضبط (مفتاح عام، السطران العامّان، بلا أول سطر، بلا آخر سطر، تالف) ولا يكشف شيئاً منه ← {hints}"))
res.append(ok(c_ok[0] == 0 and "matches" in c_ok[1] and c_ok[2] and c_bad[0] != 0 and "does not match" in c_bad[1]
              and c_none[0] == 0 and "not set" in c_none[1] and c_junk[0] != 0 and "not a valid" in c_junk[1] and c_junk[2],
              "كل بناء يفحص السر: مطابق ← ملاحظة، غير مطابق أو تالف ← البناء يفشل، غير موجود ← تحذير؛ وملف المفتاح يُحذف دائماً"))

# 4) tools/update-keys.html في Chromium: بلا اتصال، والمفتاح الذي يصنعه يقبله الجهاز
node = shutil.which("node")
tool = ROOT / "tools/update-keys.html"
if not (node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0):
    res.append(ok(tool.exists(), "(لا يوجد Playwright هنا: فُحص وجود الأداة فقط)"))
else:
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const net = [];
  p.on('request', (r) => { if (!r.url().startsWith('file:')) net.push(r.url()); });
  await p.goto('file://' + process.env.T_TOOL); await p.click('#gen'); await p.waitForFunction(() => window.hsefKeys);
  const k = await p.evaluate(() => ({ ...window.hsefKeys, shown: document.querySelector('#pubs').textContent, priv: document.querySelector('#priv1').value,
    unsupported: !document.querySelector('#unsupported').classList.contains('hidden') }));
  console.log(JSON.stringify({ k, net })); await b.close();
})();
"""
    r = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=120, env={**os.environ, "T_TOOL": str(tool)})
    try:
        o = json.loads(r.stdout.strip().splitlines()[-1]); k = o["k"]
    except Exception:
        o, k = {"net": ["?"]}, {}
        print(r.stderr[-400:])
    good = False
    if k.get("k1"):
        p = T / "tool.pem"; p.write_text(k["k1"]["priv"])
        os.environ["HSEF_UPDATE_KEYS"] = f'{k["k1"]["pub"]},{k["k2"]["pub"]}'
        good = hx.sig_state(d | {"sig": sign(p, hx.sig_message(d["version"], d["file"], d["sha256"]))}) == "ok"
        del os.environ["HSEF_UPDATE_KEYS"]
    res.append(ok(good and k["k1"]["ok"] and k["k2"]["ok"] and k["k1"]["pub"] != k["k2"]["pub"] and not o["net"] and not k["unsupported"]
                  and k["k1"]["pub"] in k["shown"] and k["k2"]["pub"] in k["shown"] and k["priv"].startswith("-----BEGIN PRIVATE KEY-----"),
                  f"أداة المفتاحين: مفتاحان مختلفان بلا أي اتصال، وopenssl يوقّع بالمفتاح السري الذي صنعته فيقبله الجهاز ← اتصالات {o['net']}"))

# 5) الواجهة
sysjs = (APP / "static/js/apps/system.js").read_text(encoding="utf-8"); tvjs = (APP / "static/js/tv.js").read_text(encoding="utf-8")
res.append(ok("SIG_NOTE[r.signature]" in sysjs and "r.sig_blocked" in sysjs and "r.sig_blocked" in tvjs and 'r.signature === "ok"' in tvjs,
              "لوحة التحكم و«عن الجهاز» في التلفاز تعرضان حالة التوقيع (موقّع ✔، غير موقّع، خاطئ، مرفوض)"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
