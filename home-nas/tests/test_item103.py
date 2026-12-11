"""البند 103: «إدارة» قرص موجود: حالته (SMART)، وفصله عن المصفوفة، ومسحه، ثم استعماله من جديد (منفصل/مصفوفة/نسخ).
homenas-disk detach/wipe يُجرَّبان بأوامر مزيّفة (ترتيب الخطوات، ونقل EFI، والرفض قبل أي تغيير)."""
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
T = Path(tempfile.mkdtemp())
FAKE_INFO = T / "disks.json"
base = dict(internal=True, ours=False, in_fstab=False, tran="sata", rota=True, fstypes=[], labels=[])
FAKE_INFO.write_text(json.dumps({"disks": [
    {**base, "name": "sda", "size": 500 * GB, "model": "SSD A", "serial": "A1", "role": "system", "mounts": ["/"], "raid": "md127", "ours": True, "in_fstab": True},
    {**base, "name": "sdb", "size": 500 * GB, "model": "SSD B", "serial": "B1", "role": "raid", "mounts": [], "raid": "md127", "ours": True},
    {**base, "name": "sdc", "size": 1000 * GB, "model": "WD extra", "serial": "C1", "role": "data", "mounts": ["/srv/homenas/disks/extra1"], "raid": None, "in_fstab": True},
    {**base, "name": "sdd", "size": 2000 * GB, "model": "USB backup", "serial": "D1", "role": "backup", "mounts": [], "raid": None, "tran": "usb", "internal": False},
    {**base, "name": "sde", "size": 1000 * GB, "model": "New disk", "serial": "E1", "role": "new", "mounts": [], "raid": None}],
    "system": {"type": "raid1"}}))
os.environ["HSEF_DISK_FAKE"] = str(FAKE_INFO)
ARR = {"name": "md127", "level": "raid1", "healthy": True, "action": None,
       "members": [{"dev": "sda3", "failed": False, "spare": False}, {"dev": "sdb3", "failed": False, "spare": False}]}
arrays = [dict(ARR)]
health.raid_arrays = lambda: arrays

cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); app.testing = True; P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,display_name) VALUES ('admin',?,1,'x','بابا')", (generate_password_hash("pass1234"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]


def acts():
    storage._info_cache.update(t=0, v=None)
    return {x["name"]: x["actions"] for x in c.get("/api/admin/storage").get_json()["disks"]}


a = acts()
res.append(ok(a["sdb"]["detach"]["ok"] and a["sda"]["detach"]["ok"], "مرآة سليمة: يمكن فصل أي قرص منها"))
res.append(ok(not a["sda"]["wipe"]["ok"] and "النظام" in a["sda"]["wipe"]["why"], "قرص النظام لا يُمسح"))
res.append(ok(not a["sdb"]["wipe"]["ok"] and "افصله" in a["sdb"]["wipe"]["why"], "قرص في المصفوفة: «افصله أولاً» قبل المسح"))
res.append(ok(a["sdc"]["wipe"]["ok"] and a["sdd"]["wipe"]["ok"] and a["sde"]["wipe"]["ok"], "يُمسح: القرص المنفصل، وقرص النسخ، والجديد"))
res.append(ok(a["sde"]["use"] and not a["sdc"]["use"], "«استعماله» (منفصل/مصفوفة/نسخ) للقرص الجديد"))
res.append(ok(not a["sdc"]["detach"]["ok"] and "ليس في مصفوفة" in a["sdc"]["detach"]["why"], "قرص ليس في مصفوفة: لا فصل"))
db.execute("INSERT INTO folders(name, path) VALUES ('أفلام', '/srv/homenas/disks/extra1/movies')"); db.commit()
a = acts()
res.append(ok(not a["sdc"]["wipe"]["ok"] and "أفلام" in a["sdc"]["wipe"]["why"], f"مجلد مشترك على القرص يمنع المسح: {a['sdc']['wipe']['why'][:50]}"))
db.execute("DELETE FROM folders WHERE name='أفلام'"); db.commit()
arrays[:] = [{**ARR, "healthy": False}]
a = acts(); res.append(ok(not a["sdb"]["detach"]["ok"] and "ناقصة" in a["sdb"]["detach"]["why"], "مرآة ناقصة أو تُبنى: لا فصل"))
arrays[:] = [{**ARR, "level": "raid0"}]
a = acts(); res.append(ok(not a["sdb"]["detach"]["ok"] and "RAID0" in a["sdb"]["detach"]["why"], "RAID 0: لا فصل (يضيع كل شيء)"))
arrays[:] = [dict(ARR)]

run = lambda **k: c.post("/api/admin/storage/run", json={"password": "pass1234", "confirm": "123", **k})
r = run(op="wipe", devs=["sda"]); res.append(ok(r.status_code == 400 and "النظام" in r.get_json()["error"], "مسح قرص النظام ← مرفوض"))
r = run(op="detach", devs=["sdb"], confirm="لا"); res.append(ok(r.status_code == 400, "بلا «123» ← مرفوض"))
r = run(op="detach", devs=["sdb"], password="bad"); res.append(ok(r.status_code == 403, "كلمة مرور خاطئة ← مرفوض"))
r = run(op="detach", devs=["sdb"]); j = r.get_json()
res.append(ok(r.status_code == 200 and j["op"]["label"] == "فصل القرص عن المصفوفة", f"الفصل يبدأ: {j.get('op', {}).get('label')}"))
res.append(ok("homenas-disk detach /dev/sdb" in c.get("/api/admin/storage/op").get_json()["op"]["log"], "السجل: homenas-disk detach /dev/sdb"))
r = run(op="wipe", devs=["sdc"]); res.append(ok(r.status_code == 200 and r.get_json()["op"]["label"] == "مسح القرص", "مسح القرص المنفصل يبدأ"))
sm = c.get("/api/admin/storage/smart/sdb").get_json()
res.append(ok(sm["available"] and sm["passed"] and sm["hours"] == 12034 and sm["crc"] == 3 and sm["reallocated"] == 0 and sm["attrs"],
              "حالة القرص (SMART): سليم، ساعات التشغيل، أخطاء الكابل، والقيم كلها"))
res.append(ok(c.get("/api/admin/storage/smart/zzz").status_code == 404, "قرص غير موجود ← 404"))

# ---- homenas-disk بأوامر مزيّفة
SCRIPT = APP / "appliance" / "homenas-disk"
BIN = T / "bin"; BIN.mkdir(); LOG = T / "calls.log"
STUB = r'''#!/bin/bash
n=$(basename "$0"); echo "$n $*" >> "$STUB_LOG"
case "$n" in
id) echo 0 ;;
findmnt) case "$*" in *"/boot/efi"*) echo "${STUB_EFI:-/dev/sda2}" ;; *) echo /dev/md127 ;; esac ;;
blkid) echo "uuid-$(basename "${@: -1}")" ;;
mdadm) case "$*" in *--detail*) printf 'Raid Level : %s\n State : %s\n Active Devices : 2\n   0  8  3  0  active sync   /dev/sda3\n   1  8 19  1  active sync   /dev/sdb3\n' "${STUB_LEVEL:-raid1}" "${STUB_STATE:-clean}" ;; esac ;;
lsblk)
  a="$*"; dev="${@: -1}"
  case "$a" in
    *"-nso NAME,TYPE"*) printf 'md127 raid1\n`-sda3 part\n  `-sda disk\n`-sdb3 part\n  `-sdb disk\n' ;;
    *"-dno TYPE"*) case "$dev" in *[0-9]) echo part ;; *) echo disk ;; esac ;;
    *"-lnpo NAME,TYPE"*) echo "$dev part"; case "$dev" in /dev/sda3|/dev/sdb3) echo "/dev/md127 raid1" ;; esac ;;
    *"-lnpo NAME,PARTTYPE"*) echo "${dev}2 c12a7328-f81f-11d2-ba4b-00a0c93ec93b" ;;
    *"-lnpo NAME"*) echo "$dev"; echo "${dev}1"; echo "${dev}2"; echo "${dev}3" ;;
    *"-dno PKNAME"*) b=$(basename "$dev"); echo "${b%%[0-9]*}" ;;
    *"-lno MOUNTPOINT"*) [ -n "${STUB_MP:-}" ] && echo "$STUB_MP" ;;
  esac ;;
esac
exit 0
'''
for n in ("id findmnt blkid mdadm lsblk wipefs sgdisk partprobe udevadm mount umount cp systemctl systemd-escape grub-install update-initramfs").split():
    (BIN / n).write_text(STUB); (BIN / n).chmod(0o755)


def disk_sh(*args, **env):
    LOG.write_text("")
    fstab = T / "fstab"
    fstab.write_text("UUID=uuid-md / ext4 errors=remount-ro 0 1\nUUID=uuid-sdb2 /boot/efi vfat umask=0077 0 1\n"
                     "UUID=uuid-sdc1 /srv/homenas/disks/extra1 ext4 defaults,noatime,nofail 0 2\nUUID=uuid-sdd1 /srv/homenas/backup ext4 defaults,x-systemd.automount 0 2\n")
    e = {**os.environ, "PATH": f"{BIN}:{os.environ['PATH']}", "STUB_LOG": str(LOG), "HSEF_DISK_TEST": "1", "HOMENAS_DISK_CONFIRMED": "ERASE",
         "HSEF_FSTAB": str(fstab), "HOMENAS_CONFIG": str(T / "none.json"), **env}
    r = subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=60)
    return r, LOG.read_text().splitlines(), fstab.read_text()


def order(calls, *subs):
    last = -1
    for sub in subs:
        i = next((n for n, l in enumerate(calls) if sub in l and n > last), -1)
        if i < 0:
            return False
        last = i
    return True


res.append(ok(subprocess.run(["bash", "-n", str(SCRIPT)]).returncode == 0, "homenas-disk: صياغة bash سليمة"))
r, calls, fst = disk_sh("detach", "/dev/sdb", STUB_EFI="/dev/sda2")
res.append(ok(r.returncode == 0 and order(calls, "mdadm --manage /dev/md127 --fail /dev/sdb3", "mdadm --manage /dev/md127 --remove /dev/sdb3", "mdadm --zero-superblock /dev/sdb3")
              and not any(l.startswith("wipefs") for l in calls), "فصل: fail ← remove ← zero-superblock، بلا مسح" + ("" if r.returncode == 0 else "\n" + r.stderr[-300:])))
r, calls, fst = disk_sh("detach", "/dev/sdb", STUB_EFI="/dev/sdb2")
res.append(ok(r.returncode == 0 and order(calls, "mount /dev/sda2 /mnt/hsef-efi2", "cp -a /boot/efi/.", "umount /boot/efi", "mount /boot/efi", "mdadm --manage /dev/md127 --fail")
              and "UUID=uuid-sda2 /boot/efi" in fst, "ملفات الإقلاع (EFI) على القرص المفصول ← تُنقل إلى القرص الآخر أولاً وfstab يتبعها"))
r, calls, _ = disk_sh("detach", "/dev/sdb", STUB_LEVEL="raid0")
res.append(ok(r.returncode != 0 and "only RAID 1" in r.stderr and not any("--fail" in l for l in calls), "RAID 0: الفصل مرفوض قبل أي تغيير"))
r, calls, _ = disk_sh("detach", "/dev/sdb", STUB_STATE="clean, degraded")
res.append(ok(r.returncode != 0 and not any("--fail" in l for l in calls), "مرآة ناقصة: الفصل مرفوض"))
r, calls, _ = disk_sh("detach", "/dev/sdc")
res.append(ok(r.returncode != 0 and "not part of a RAID" in r.stderr, "قرص ليس في مصفوفة: مرفوض"))
r, calls, fst = disk_sh("wipe", "/dev/sdc", STUB_MP="/srv/homenas/disks/extra1")
res.append(ok(r.returncode == 0 and order(calls, "umount /srv/homenas/disks/extra1", "wipefs -aq /dev/sdc1", "wipefs -aq /dev/sdc") and "extra1" not in fst and "/boot/efi" in fst,
              "مسح القرص المنفصل: فك التركيب ← مسح الأقسام والقرص، وسطره في fstab يُحذف وحده" + ("" if r.returncode == 0 else "\n" + r.stderr[-300:])))
r, calls, fst = disk_sh("wipe", "/dev/sdd")
res.append(ok(r.returncode == 0 and "backup" not in fst and any("automount" in l for l in calls), "مسح قرص النسخ (يُركَّب عند الحاجة): يُعرف من fstab ويُوقف"))
r, calls, _ = disk_sh("wipe", "/dev/sdb")
res.append(ok(r.returncode != 0 and not any(l.startswith("wipefs") for l in calls), "مسح قرص النظام/المصفوفة ← مرفوض قبل أي مسح"))
r, calls, _ = disk_sh("wipe", "/dev/sde", STUB_MP="/srv/homenas/data")
res.append(ok(r.returncode != 0 and "HOME ANAB data" in r.stderr and not any(l.startswith("wipefs") for l in calls), "قرص بيانات HOME ANAB الرئيسية ← لا يُمسح"))

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
res.append(ok(all(k in js for k in ("manageDisk", "data-manage", "حالة القرص (SMART)", "فصل القرص عن المصفوفة", "🧹 مسح القرص", "/api/admin/storage/smart/")),
              "الواجهة: زر «إدارة» لكل قرص: الحالة، والفصل، والمسح، والاستعمال"))
dd = (APP / "static/js/i18n-dict.js").read_text(encoding="utf-8")
res.append(ok(all(f'"{k}"' in dd for k in ("إدارة القرص", "ماذا تريد أن تفعل بالقرص؟", "مسح القرص")), "الترجمات"))
print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(T, ignore_errors=True); sys.exit(0 if all(res) else 1)
