"""البند 106: مجمّعات التخزين مثل Synology (المرحلة 1): أقراص جديدة ← Basic أو RAID 0/1/5/6/10 في /srv/homenas/disks/<الاسم>،
للبيانات فقط (قرص النظام لا يدخل)، مع حالتها وحذفها وإصلاحها. homenas-disk pool/pool-delete تُجرَّب بأوامر مزيّفة."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
os.environ["HSEF_EXTRAS_FAKE"] = "1"
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, storage, health
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

GB = 1000 ** 3
TB = 1000 * GB
T = Path(tempfile.mkdtemp())
FAKE_INFO = T / "disks.json"
base = dict(internal=True, ours=False, in_fstab=False, tran="sata", rota=True, fstypes=[], labels=[], raid=None, mounts=[])
P1 = "/srv/homenas/disks/p1"
FAKE_INFO.write_text(json.dumps({"disks": [
    {**base, "name": "sda", "size": 500 * GB, "model": "SSD", "serial": "A", "role": "system", "mounts": ["/"], "ours": True, "in_fstab": True},
    {**base, "name": "sdb", "size": 4 * TB, "model": "WD Red 1", "serial": "B", "role": "raid", "mounts": [P1], "raid": "md126"},
    {**base, "name": "sdc", "size": 4 * TB, "model": "WD Red 2", "serial": "C", "role": "raid", "mounts": [P1], "raid": "md126"},
    {**base, "name": "sdd", "size": 4 * TB, "model": "WD Red 3", "serial": "D", "role": "raid", "mounts": [P1], "raid": "md126"},
    {**base, "name": "sde", "size": 1 * TB, "model": "Old disk", "serial": "E", "role": "data", "mounts": ["/srv/homenas/disks/extra1"], "in_fstab": True},
    {**base, "name": "sdf", "size": 8 * TB, "model": "New 1", "serial": "F", "role": "new"},
    {**base, "name": "sdg", "size": 8 * TB, "model": "New 2", "serial": "G", "role": "new"},
    {**base, "name": "sdh", "size": 6 * TB, "model": "New 3", "serial": "H", "role": "new"},
    {**base, "name": "sdi", "size": 2 * TB, "model": "USB disk", "serial": "I", "role": "new", "tran": "usb", "internal": False}],
    "system": {"type": "part", "part_num": 3, "esp": "sda2"}}))
os.environ["HSEF_DISK_FAKE"] = str(FAKE_INFO)
ARR = {"name": "md126", "level": "raid5", "healthy": True, "action": None, "slots": "UUU", "progress": None, "finish": None,
       "members": [{"dev": f"sd{x}1", "failed": False, "spare": False} for x in "bcd"]}
arrays = [dict(ARR)]
health.raid_arrays = lambda: arrays

cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); app.testing = True; P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,display_name) VALUES ('admin',?,1,'x','بابا')", (generate_password_hash("pass1234"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]


def get():
    storage._info_cache.update(t=0, v=None)
    return c.get("/api/admin/storage").get_json()


j = get()
pl = {x["name"]: x for x in j["pools"]}
res.append(ok(set(pl) == {"p1", "extra1"}, f"المجمّعات: ما هو مركّب في /srv/homenas/disks ({sorted(pl)})"))
res.append(ok(pl["p1"]["level"] == "raid5" and pl["p1"]["label"] == "RAID 5" and pl["p1"]["members"] == 3 and pl["p1"]["lose"] == 1 and pl["p1"]["state"] == "ok",
              "مجمّع RAID 5 من 3 أقراص: سليم ويتحمّل تعطّل قرص واحد"))
res.append(ok(pl["extra1"]["level"] == "basic" and pl["extra1"]["lose"] == 0, "القرص المنفصل القديم يظهر مجمّعاً Basic بلا حماية"))
res.append(ok(not any(d["name"] == "sda" for x in j["pools"] for d in x["disks"]), "قرص النظام ليس في أي مجمّع"))
res.append(ok([x["id"] for x in j["pool_levels"]] == ["basic", "raid1", "raid5", "raid6", "raid10", "raid0"] and all("desc" in x for x in j["pool_levels"]),
              "الصيغ الست مع شرحها، وRAID 0 آخرها"))
a = {x["name"]: x["actions"] for x in j["disks"]}
res.append(ok(not a["sdb"]["wipe"]["ok"] and "مجمّع" in a["sdb"]["wipe"]["why"], "قرص في مجمّع: لا مسح وحده («احذف المجمّع كله»)"))

# pool_plan: المساحة والحماية والرفض
d8, d6, usb = {"size": 8 * TB}, {"size": 6 * TB}, {"size": 2 * TB, "tran": "usb", "internal": False}
s6 = 6 * TB - storage.MD_OVERHEAD
pp = storage.pool_plan
res.append(ok(pp("raid5", [d8, d8, d6])["result"] == 2 * s6 and pp("raid5", [d8, d8, d6])["lose"] == 1 and pp("raid5", [d8, d8, d6])["unused"] == 4 * TB,
              "RAID 5 من 8+8+6: مساحة قرصين بحجم الأصغر، و4 TB لا تُستعمل (مختلفة الحجم)"))
res.append(ok(pp("raid6", [d8] * 4)["result"] == 2 * (8 * TB - storage.MD_OVERHEAD) and pp("raid6", [d8] * 4)["lose"] == 2, "RAID 6 من 4: نصف المساحة ويتحمّل قرصين"))
res.append(ok(pp("raid1", [d8, d8, d8])["lose"] == 2 and pp("raid10", [d8] * 4)["lose"] == 1 and pp("raid0", [d8, d8])["lose"] == 0, "RAID 1/10/0: الحماية"))
res.append(ok(not pp("raid6", [d8] * 3)["ok"] and "4" in pp("raid6", [d8] * 3)["why"], "RAID 6 بثلاثة أقراص ← مرفوض (4 على الأقل)"))
res.append(ok(not pp("raid10", [d8] * 5)["ok"] and "زوجي" in pp("raid10", [d8] * 5)["why"], "RAID 10 بعدد فردي ← مرفوض"))
res.append(ok(not pp("basic", [d8, d8])["ok"] and pp("basic", [usb])["ok"], "Basic: قرص واحد (وUSB مسموح)"))
res.append(ok(not pp("raid1", [d8, usb])["ok"] and "USB" in pp("raid1", [d8, usb])["why"], "RAID مع قرص USB ← مرفوض"))

run = lambda **k: c.post("/api/admin/storage/run", json={"password": "pass1234", "confirm": "123", **k})
r = run(op="pool", level="raid5", name="tank", devs=["sdf", "sdg", "sdh"]); jj = r.get_json()
res.append(ok(r.status_code == 200 and jj["op"]["label"] == "إنشاء مجمّع تخزين", f"إنشاء RAID 5 من 3 أقراص جديدة يبدأ ({r.status_code})"))
res.append(ok("homenas-disk pool raid5 tank /dev/sdf /dev/sdg /dev/sdh" in c.get("/api/admin/storage/op").get_json()["op"]["log"], "السجل: homenas-disk pool raid5 tank …"))
r = run(op="pool", level="raid6", name="tank", devs=["sdf", "sdg", "sdh"]); res.append(ok(r.status_code == 400, "RAID 6 بثلاثة ← 400"))
r = run(op="pool", level="raid1", name="tank", devs=["sdf", "sdb"]); res.append(ok(r.status_code == 400 and "مستعمل" in r.get_json()["error"], "قرص مستعمل في مجمّع آخر ← 400"))
r = run(op="pool", level="raid1", name="tank", devs=["sdf", "sda"]); res.append(ok(r.status_code == 400, "قرص النظام ← 400"))
r = run(op="pool", level="raid1", name="tank", devs=["sdf", "sdi"]); res.append(ok(r.status_code == 400 and "USB" in r.get_json()["error"], "RAID مع USB ← 400"))
r = run(op="pool", level="basic", name="extra1", devs=["sdf"]); res.append(ok(r.status_code == 400 and "extra1" in r.get_json()["error"], "اسم موجود ← 400"))
r = run(op="pool", level="basic", name="مجمع", devs=["sdf"]); res.append(ok(r.status_code == 400, "اسم بغير الإنجليزية ← 400"))
r = run(op="pool", level="raid5", name="tank", devs=["sdf", "sdg", "sdh"], confirm="لا"); res.append(ok(r.status_code == 400, "بلا «123» ← 400"))
r = run(op="pool", level="raid5", name="tank", devs=["sdf", "sdg", "sdh"], password="x"); res.append(ok(r.status_code == 403, "كلمة مرور خاطئة ← 403"))
db.execute("INSERT INTO folders(name, path) VALUES ('أفلام', ?)", (P1 + "/movies",)); db.commit()
j = get(); p1 = next(x for x in j["pools"] if x["name"] == "p1")
res.append(ok(p1["folders"] == ["أفلام"] and not p1["delete"]["ok"] and "أفلام" in p1["delete"]["why"], "مجلد مشترك على المجمّع يمنع حذفه"))
r = run(op="pool-delete", name="p1"); res.append(ok(r.status_code == 400 and "أفلام" in r.get_json()["error"], "حذف مجمّع عليه مجلد ← 400"))
db.execute("DELETE FROM folders"); db.commit()
r = run(op="pool-delete", name="p1"); res.append(ok(r.status_code == 200 and r.get_json()["op"]["label"] == "حذف مجمّع التخزين", "حذف المجمّع الفارغ يبدأ"))
res.append(ok("homenas-disk pool-delete p1" in c.get("/api/admin/storage/op").get_json()["op"]["log"], "السجل: homenas-disk pool-delete p1"))
r = run(op="pool-delete", name="nope"); res.append(ok(r.status_code == 400, "مجمّع غير موجود ← 400"))
arrays[:] = [{**ARR, "healthy": False, "slots": "UU_", "members": ARR["members"][:2]}]
j = get(); p1 = next(x for x in j["pools"] if x["name"] == "p1")
res.append(ok(p1["state"] == "degraded" and p1["repair"] and p1["members"] == 3, "مجمّع ناقص: «ناقص» وزر «إصلاح» (والعدد الكامل 3)"))
arrays[:] = [{**ARR, "action": "resync", "progress": 12.5, "finish": "300min"}]
j = get(); p1 = next(x for x in j["pools"] if x["name"] == "p1")
res.append(ok(p1["state"] == "building" and p1["progress"] == 12.5, "مجمّع يتزامن: «يُبنى الآن» مع النسبة"))
arrays[:] = [{**ARR, "healthy": False, "slots": "UU_", "action": "recovery", "progress": 3.0, "finish": "900min"}]
j = get(); p1 = next(x for x in j["pools"] if x["name"] == "p1")
res.append(ok(p1["state"] == "building" and not p1["repair"], "RAID 5 جديد يُبنى (mdstat: ناقص + recovery): «يُبنى الآن» لا «ناقص»، وبلا زر إصلاح"))
arrays[:] = [dict(ARR)]

# hsef-extras: فحص الوسائط
HX = APP / "appliance" / "hsef-extras"
hx = lambda *a: subprocess.run(["python3", str(HX), "disk-run", *a], capture_output=True, text=True, env={**os.environ, "HSEF_EXTRAS_FAKE": "1"}, timeout=30)
res.append(ok(hx("pool", "raid7", "x", "/dev/sdf").returncode != 0 and hx("pool", "raid1", "bad name", "/dev/sdf").returncode != 0
              and hx("pool", "raid1", "x", "/dev/sdf", "/dev/sdf").returncode != 0 and hx("pool", "raid1", "x", "/dev/sd;f").returncode != 0
              and hx("pool-delete", "a/b").returncode != 0, "hsef-extras يرفض: صيغة غير معروفة، اسم خاطئ، قرص مكرر، اسم جهاز خاطئ"))

# ---- homenas-disk بأوامر مزيّفة
SCRIPT = APP / "appliance" / "homenas-disk"
BIN = T / "bin"; BIN.mkdir(); LOG = T / "calls.log"; DD = T / "disks"
STUB = r'''#!/bin/bash
n=$(basename "$0"); echo "$n $*" >> "$STUB_LOG"
case "$n" in
id) echo 0 ;;
findmnt) case "$*" in *"/boot/efi"*) echo /dev/sda2 ;; *"$HSEF_DISKS_DIR"*) echo "${STUB_SRC:-}" ;; *) echo /dev/sda3 ;; esac ;;
blkid) case "$*" in *-U*) echo "${STUB_SRC:-}" ;; *) echo "uuid-$(basename "${@: -1}")" ;; esac ;;
mdadm) case "$*" in *"--detail --scan"*) echo "ARRAY /dev/md/hsef-pool-tank metadata=1.2 name=any:hsef-pool-tank UUID=aaaa" ;; esac ;;
lsblk)
  a="$*"; dev="${@: -1}"
  case "$a" in
    *"-nso NAME,TYPE"*) printf 'sda3 part\n`-sda disk\n' ;;
    *"-lnspo NAME,TYPE"*) printf '%s raid5\n/dev/sdb1 part\n/dev/sdb disk\n/dev/sdc1 part\n/dev/sdc disk\n/dev/sdd1 part\n/dev/sdd disk\n' "$dev" ;;
    *"-dno TYPE"*) case "$dev" in /dev/md*) echo raid5 ;; *[0-9]) echo part ;; *) echo disk ;; esac ;;
    *"-dno PKNAME"*) b=$(basename "$dev"); echo "${b%%[0-9]*}" ;;
    *"-no TYPE"*) echo disk ;;
    *"-lnpo NAME"*) echo "$dev"; echo "${dev}1" ;;
  esac ;;
esac
exit 0
'''
for n in "id findmnt blkid mdadm lsblk wipefs sgdisk parted partprobe udevadm mount umount mkfs.ext4 chown systemctl update-initramfs".split():
    (BIN / n).write_text(STUB); (BIN / n).chmod(0o755)


def disk_sh(*args, **env):
    LOG.write_text("")
    fstab, mconf = T / "fstab", T / "mdadm.conf"
    fstab.write_text("UUID=uuid-sda3 / ext4 errors=remount-ro 0 1\nUUID=uuid-md /srv/homenas/disks/p1 ext4 defaults,noatime,nofail 0 2\n"
                     f"UUID=uuid-sde1 {DD}/extra1 ext4 defaults,noatime,nofail 0 2\nUUID=uuid-md2 {DD}/p1 ext4 defaults,noatime,nofail 0 2\n")
    mconf.write_text("MAILADDR root\nARRAY /dev/md/hsef-root metadata=1.2 name=any:hsef-root UUID=r\nARRAY /dev/md/hsef-pool-p1 metadata=1.2 name=any:hsef-pool-p1 UUID=p\n")
    e = {**os.environ, "PATH": f"{BIN}:{os.environ['PATH']}", "STUB_LOG": str(LOG), "HSEF_DISK_TEST": "1", "HOMENAS_DISK_CONFIRMED": "ERASE",
         "HSEF_FSTAB": str(fstab), "HSEF_MDADM_CONF": str(mconf), "HSEF_DISKS_DIR": str(DD), "HOMENAS_CONFIG": str(T / "none.json"), **env}
    r = subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=60)
    return r, LOG.read_text().splitlines(), fstab.read_text(), mconf.read_text()


def order(calls, *subs):
    last = -1
    for sub in subs:
        i = next((n for n, l in enumerate(calls) if sub in l and n > last), -1)
        if i < 0:
            return False
        last = i
    return True


res.append(ok(subprocess.run(["bash", "-n", str(SCRIPT)]).returncode == 0, "homenas-disk: صياغة bash سليمة"))
r, calls, fst, mc = disk_sh("pool", "raid5", "tank", "/dev/sdf", "/dev/sdg", "/dev/sdh")
res.append(ok(r.returncode == 0 and order(calls, "parted -s /dev/sdf mklabel gpt", "parted -s /dev/sdg mklabel gpt", "parted -s /dev/sdh mklabel gpt",
              "mdadm --create /dev/md/hsef-pool-tank --level=5 --raid-devices=3", "mkfs.ext4 -q -F -L tank -m 1 /dev/md/hsef-pool-tank", f"mount {DD}/tank")
              and any("/dev/sdf1 /dev/sdg1 /dev/sdh1" in l for l in calls if l.startswith("mdadm --create")),
              "RAID 5: تقسيم الأقراص الثلاثة ← mdadm --create --level=5 ← ext4 ← تركيب" + ("" if r.returncode == 0 else "\n" + r.stderr[-300:])))
res.append(ok(f"UUID=uuid-hsef-pool-tank {DD}/tank ext4 defaults,noatime,nofail 0 2" in fst and "hsef-pool-tank" in mc and "UUID=uuid-sda3 /" in fst,
              "fstab (nofail) وmdadm.conf يُضاف إليهما، والباقي كما هو"))
res.append(ok(not any(l.startswith(("parted -s /dev/sda", "wipefs -aq /dev/sda")) for l in calls), "قرص النظام لا يُلمس"))
r, calls, fst, _ = disk_sh("pool", "basic", "data2", "/dev/sdf")
res.append(ok(r.returncode == 0 and order(calls, "parted -s /dev/sdf mklabel gpt", "mkfs.ext4 -q -F -L data2 -m 1 /dev/sdf1") and not any(l.startswith("mdadm --create") for l in calls)
              and f"UUID=uuid-sdf1 {DD}/data2" in fst, "Basic: قسم ext4 واحد بلا mdadm"))
r, calls, _, _ = disk_sh("pool", "raid1", "x", "/dev/sdf", "/dev/sda")
res.append(ok(r.returncode != 0 and "operating system" in r.stderr and not any(l.startswith(("parted", "wipefs")) for l in calls), "قرص النظام ← مرفوض قبل أي مسح"))
r, calls, _, _ = disk_sh("pool", "raid6", "x", "/dev/sdf", "/dev/sdg", "/dev/sdh")
res.append(ok(r.returncode != 0 and "at least 4" in r.stderr and not any(l.startswith("parted") for l in calls), "RAID 6 بثلاثة ← مرفوض"))
r, calls, _, _ = disk_sh("pool", "raid10", "x", "/dev/sdf", "/dev/sdg", "/dev/sdh", "/dev/sdj", "/dev/sdk")
res.append(ok(r.returncode != 0 and "even" in r.stderr, "RAID 10 بعدد فردي ← مرفوض"))
r, calls, _, _ = disk_sh("pool", "basic", "extra1", "/dev/sdf")
res.append(ok(r.returncode != 0 and "already exists" in r.stderr and not any(l.startswith("parted") for l in calls), "اسم موجود في fstab ← مرفوض"))
r, calls, _, _ = disk_sh("pool", "raid1", "x", "/dev/sdf", "/dev/sdf")
res.append(ok(r.returncode != 0 and "twice" in r.stderr, "القرص نفسه مرتين ← مرفوض"))
r, calls, fst, mc = disk_sh("pool-delete", "p1", STUB_SRC="/dev/md/hsef-pool-p1")
res.append(ok(r.returncode == 0 and order(calls, f"umount {DD}/p1", "mdadm --stop /dev/md/hsef-pool-p1", "mdadm --zero-superblock /dev/sdb1", "mdadm --zero-superblock /dev/sdd1",
              "wipefs -aq /dev/sdb", "wipefs -aq /dev/sdd") and f"{DD}/p1" not in fst and "hsef-pool-p1" not in mc and "hsef-root" in mc and "extra1" in fst,
              "حذف مجمّع RAID: فك التركيب ← إيقاف المصفوفة ← مسح الأعضاء، وسطراه في fstab وmdadm.conf يُحذفان وحدهما" + ("" if r.returncode == 0 else "\n" + r.stderr[-300:])))
r, calls, fst, _ = disk_sh("pool-delete", "extra1", STUB_SRC="/dev/sde1")
res.append(ok(r.returncode == 0 and order(calls, f"umount {DD}/extra1", "wipefs -aq /dev/sde") and not any("mdadm --stop" in l for l in calls) and "extra1" not in fst,
              "حذف مجمّع Basic: قرص واحد بلا mdadm"))
r, calls, _, _ = disk_sh("pool-delete", "p1", STUB_SRC="/dev/sda3")
res.append(ok(r.returncode != 0 and "operating system" in r.stderr and not any(l.startswith("wipefs") for l in calls), "مجمّع على قرص النظام ← لا يُحذف"))
r, calls, _, _ = disk_sh("pool-delete", "nope")
res.append(ok(r.returncode != 0 and "not found" in r.stderr, "مجمّع غير موجود ← مرفوض"))

# ---- الواجهة في Chromium (إن وُجد Playwright): البطاقة، ونافذة الإنشاء، والصيغة المقترحة، ولا أخطاء
node = shutil.which("node")
if node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0:
    import threading, logging; logging.getLogger("werkzeug").setLevel(logging.ERROR)
    from werkzeug.serving import make_server
    storage.available = lambda: True
    srv = make_server("127.0.0.1", 0, app, threaded=True); threading.Thread(target=srv.serve_forever, daemon=True).start()
    shots = os.environ.get("T_SHOTS", "")
    pjs = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const o = { errs: [] };
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  await ctx.addCookies([{ name: 'session', value: process.env.T_COOKIE, domain: '127.0.0.1', path: '/' }]);
  const p = await ctx.newPage(); p.on('pageerror', (e) => o.errs.push(String(e)));
  await p.route('**/api/admin/disk-io', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: '{"available":false}' }));
  await p.goto(process.env.T_URL); await p.waitForLoadState('networkidle');
  await p.evaluate(() => import('/static/js/core.js').then((m) => m.openApp('control', { section: 'storage' })));
  await p.waitForSelector('.pools .pool', { timeout: 15000 });
  o.pools = await p.$$eval('.pools .pool', (x) => x.map((e) => e.dataset.pool));
  o.p1 = await p.$eval('.pool[data-pool=p1]', (e) => e.textContent);
  if (process.env.T_SHOTS) await (await p.$('.pools')).screenshot({ path: process.env.T_SHOTS + '/pools.png' });
  await p.click('[data-x=newpool]'); await p.waitForSelector('.pl-levels');
  const st = () => p.evaluate(() => ({ dis: [...document.querySelectorAll('[name=lv]')].filter((x) => x.disabled).map((x) => x.value),
    on: (document.querySelector('[name=lv]:checked') || {}).value || null, sum: document.querySelector('.pl-sum').hidden ? '' : document.querySelector('.pl-sum').textContent,
    danger: !document.querySelector('.pl-danger').hidden }));
  for (const n of ['sdf', 'sdg', 'sdh']) await p.check(`[name=dk][value=${n}]`);
  o.three = await st();
  if (process.env.T_SHOTS) await (await p.$('.modal')).screenshot({ path: process.env.T_SHOTS + '/create.png' });
  await p.check('[name=lv][value=raid0]'); o.r0 = await st();
  await p.uncheck('[name=dk][value=sdh]'); await p.uncheck('[name=dk][value=sdg]'); o.one = await st();
  console.log(JSON.stringify(o)); await b.close();
})();
"""
    pr = subprocess.run([node, "-e", pjs], capture_output=True, text=True, timeout=240,
                        env={**os.environ, "T_COOKIE": c.get_cookie("session").value, "T_URL": f"http://127.0.0.1:{srv.server_port}/", "T_SHOTS": shots})
    srv.shutdown()
    try:
        o = json.loads(pr.stdout.strip().splitlines()[-1])
    except Exception:
        print(pr.stdout[-500:], pr.stderr[-900:]); o = {"errs": ["?"]}
    res.append(ok(not o["errs"] and o.get("pools") == ["extra1", "p1"] and "RAID 5" in o.get("p1", "") and "قرص واحد" in o.get("p1", ""),
                  f"Chromium: بطاقة «مجمّعات التخزين» بلا أخطاء ({o.get('pools')}، {o['errs'][:1]})"))
    t = o.get("three") or {}
    res.append(ok(t.get("on") == "raid5" and set(t.get("dis", [])) == {"basic", "raid6", "raid10"} and "RAID 5" in t.get("sum", "") and "بلا استعمال" in t.get("sum", ""),
                  f"3 أقراص: الاقتراح RAID 5، وBasic/6/10 معطّلة، والملخص يذكر المساحة غير المستعملة ({t.get('on')}، {t.get('dis')})"))
    res.append(ok((o.get("r0") or {}).get("danger") and (o.get("one") or {}).get("on") == "basic" and not (o.get("one") or {}).get("danger"),
                  "RAID 0 يُظهر التحذير الأحمر، وقرص واحد ← Basic"))
else:
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحصت الواجهة نصاً فقط)"))

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok(all(k in js for k in ("مجمّعات التخزين", "createPool", "deletePool", "repairPool", "poolPlan", "'pool-delete'", "pl-danger", "pl-foreign", "data-x=\"pool\"")),
              "الواجهة: «مجمّعات التخزين»: إنشاء (الأقراص، الصيغة، الاسم)، والحذف، والإصلاح، وتحذير RAID 0"))
dd = (APP / "static/js/i18n-dict.js").read_text(encoding="utf-8")
res.append(ok(all(f'"{k}"' in dd for k in ("مجمّعات التخزين", "إنشاء مجمّع تخزين", "حذف المجمّع", "إصلاح المجمّع")), "الترجمات"))
print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(T, ignore_errors=True); sys.exit(0 if all(res) else 1)
