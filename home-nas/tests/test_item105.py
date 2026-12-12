"""البند 105: قرص مستعمل من جهاز آخر (مصفوفات RAID/LVM قديمة، مثل أقراص جهاز تخزين شبكي) ← «جديد» مع foreign، يُسأل عنه بتحذير،
وhomenas-disk يوقف المصفوفات القديمة ويمسح توقيعاتها بعد التأكيد فقط. لا يُعدّ قرصاً «غريباً» عند أي شك."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
os.environ["HSEF_EXTRAS_FAKE"] = "1"
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
GB = 1000 ** 3
T = Path(tempfile.mkdtemp())
EXTRAS = APP / "appliance" / "hsef-extras"

# ---- الشكل الحقيقي: sda قرص 500 GB من جهاز آخر: sda1/sda2 (مصفوفتان غير نشطتين) وsda5 ← md126 raid1 بعضو واحد ← LVM
def tree(mount_lv=None, sys_disk="sdb"):
    lv = {"name": "vg1-volume_1", "type": "lvm", "fstype": "ext4", "mountpoint": mount_lv}
    return {"blockdevices": [
        {"name": "sdb", "type": "disk", "size": 256 * GB, "model": "SSD SYS", "tran": "sata", "rota": False, "rm": False, "children": [
            {"name": "sdb1", "type": "part"}, {"name": "sdb2", "type": "part", "fstype": "vfat", "mountpoint": "/boot/efi"},
            {"name": "sdb3", "type": "part", "fstype": "ext4", "label": "hsef-root", "mountpoint": "/"}]},
        {"name": "sda", "type": "disk", "size": 500 * GB, "model": "WD Blue 500", "serial": "WD-OLD", "tran": "sata", "rota": True, "rm": False, "children": [
            {"name": "sda1", "type": "part", "fstype": "linux_raid_member", "children": [{"name": "md127", "type": "md"}]},
            {"name": "sda2", "type": "part", "fstype": "linux_raid_member", "children": [{"name": "md125", "type": "md"}]},
            {"name": "sda5", "type": "part", "fstype": "linux_raid_member", "children": [
                {"name": "md126", "type": "raid1", "fstype": "LVM2_member", "children": [lv]}]}]}]}


SYSB = T / "sys"
def slaves(extra=None):
    shutil.rmtree(SYSB, ignore_errors=True)
    for md, part in (("md127", "sda1"), ("md125", "sda2"), ("md126", "sda5")):
        (T / "devices/block/sda" / part).mkdir(parents=True, exist_ok=True)
        (SYSB / md / "slaves").mkdir(parents=True)
        (SYSB / md / "slaves" / part).symlink_to(T / "devices/block/sda" / part)
    if extra:   # عضو على قرص آخر
        (T / "devices/block/sdc/sdc5").mkdir(parents=True, exist_ok=True)
        (SYSB / "md126/slaves/sdc5").symlink_to(T / "devices/block/sdc/sdc5")


CONF = T / "mdadm.conf"
UUIDS = {"sda1": "11111111:22222222:33333333:44444444", "sda2": "55555555:66666666:77777777:88888888", "sda5": "aaaaaaaa:bbbbbbbb:cccccccc:dddddddd"}


def info(t=None, conf="ARRAY /dev/md/hsef-root metadata=1.2 UUID=99999999:99999999:99999999:99999999\n", uuids=UUIDS, sysd="sdb"):
    lj = T / "lsblk.json"; lj.write_text(json.dumps(t or tree())); CONF.write_text(conf)
    env = {**os.environ, "HSEF_LSBLK_JSON": str(lj), "HSEF_SYS_DISKS": sysd, "HSEF_SYS_BLOCK": str(SYSB),
           "HSEF_MDADM_CONF": str(CONF), "HSEF_MD_UUIDS": json.dumps(uuids)}
    env.pop("HSEF_DISK_FAKE", None)
    r = subprocess.run([sys.executable, str(EXTRAS), "disk-info"], capture_output=True, text=True, env=env, timeout=60)
    return {d["name"]: d for d in json.loads(r.stdout)["disks"]}


slaves()
d = info()["sda"]
res.append(ok(d["role"] == "new" and d["foreign"] == {"kinds": ["raid", "lvm"], "arrays": ["md125", "md126", "md127"], "fstypes": ["ext4"]} and d["raid"] is None,
              f"قرص جهاز تخزين شبكي القديم ← «جديد» مع ما وُجد عليه: {d['role']} {d.get('foreign')}"))
res.append(ok(info()["sdb"]["role"] == "system" and info()["sdb"]["foreign"] is None, "قرص النظام كما هو"))
slaves(extra=True)
res.append(ok(info()["sda"]["role"] == "raid", "مصفوفة تمتد إلى قرص آخر ← تبقى «raid» (لا تُمسح)"))
slaves()
res.append(ok(info(tree(mount_lv="/mnt/old"))["sda"]["role"] != "new", "عليه شيء مركّب ← ليس جديداً"))
res.append(ok(info(conf=f"ARRAY /dev/md126 UUID={UUIDS['sda5']}\n")["sda"]["role"] == "raid", "UUID المصفوفة في mdadm.conf (مصفوفتنا) ← «raid»"))
res.append(ok(info(uuids={"sda1": UUIDS["sda1"], "sda2": UUIDS["sda2"]})["sda"]["role"] == "raid", "لم يُقرأ UUID عضو ← شك ← «raid»"))
res.append(ok(info(sysd="sda,sdb")["sda"]["role"] == "system", "قرص النظام لا يُعدّ غريباً أبداً"))
shutil.rmtree(SYSB / "md126")
res.append(ok(info()["sda"]["role"] == "raid", "أعضاء المصفوفة غير معروفة (لا slaves) ← «raid»"))
slaves()

# ---- السيرفر: النافذة والتنبيه والخيارات والتشغيل
from homenas import create_app, storage
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash
FAKE_INFO = T / "disks.json"
disk = {"name": "sda", "size": 500 * GB, "model": "WD Blue 500", "serial": "WD-OLD", "tran": "sata", "rota": True, "role": "new", "mounts": [],
        "fstypes": ["LVM2_member", "ext4", "linux_raid_member"], "raid": None, "internal": True, "labels": [], "ours": False, "in_fstab": False,
        "foreign": {"kinds": ["raid", "lvm"], "arrays": ["md125", "md126", "md127"], "fstypes": ["ext4"]}}
FAKE_INFO.write_text(json.dumps({"disks": [
    {"name": "sdb", "size": 500 * GB, "model": "SSD SYS", "serial": "S1", "tran": "sata", "role": "system", "mounts": ["/"], "internal": True, "ours": True, "in_fstab": True}, disk],
    "system": {"type": "part", "disk": "sdb", "disk_size": 500 * GB, "root_size": 500 * GB - 540016640, "part_num": 3, "parts": 3, "esp": "sdb2", "used": 40 * GB}}))
os.environ["HSEF_DISK_FAKE"] = str(FAKE_INFO)
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); app.testing = True; P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,display_name) VALUES ('admin',?,1,'x','بابا')", (generate_password_hash("pass1234"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
nd = c.get("/api/admin/storage/new-disks").get_json()["disks"]
res.append(ok(len(nd) == 1 and nd[0]["foreign"]["arrays"] == ["md125", "md126", "md127"], "نافذة سطح المكتب: يُسأل عن القرص المستعمل مع ما وُجد عليه"))
plan = {o["op"]: o for o in nd[0]["plan"]}
res.append(ok(plan["add"]["ok"] and plan["join-mirror"]["ok"] and plan["backup-disk"]["ok"], "الخيارات الأربعة والحجوم كما للقرص الجديد"))
with app.test_request_context():
    al = storage.alerts()
res.append(ok(len(al) == 1 and al[0]["title"] == "وُجد قرص مستعمل من جهاز آخر" and "مصفوفة RAID وLVM وext4" in al[0]["text"] and "يُمسح" in al[0]["text"],
              f"التنبيه: {al[0]['text'][:70] if al else ''}"))
run = lambda **k: c.post("/api/admin/storage/run", json={"password": "pass1234", "confirm": "123", **k})
r = run(op="add", devs=["sda"], name="old1"); res.append(ok(r.status_code == 200, "«قرص منفصل» يبدأ للقرص المستعمل (بعد كلمة المرور و123)"))
r = run(op="join-mirror", devs=["sda"]); res.append(ok(r.status_code == 200, "«RAID 1 مع القرص الحالي» يبدأ للقرص المستعمل"))
st = c.get("/api/admin/storage").get_json()
sda = next(x for x in st["disks"] if x["name"] == "sda")
res.append(ok(sda.get("foreign") and sda["actions"]["wipe"]["ok"] and not sda["actions"]["detach"]["ok"], "«إدارة»: يُمسح، ولا «فصل عن المصفوفة» (ليس مرآة لقرص النظام)"))

# ---- homenas-disk بأوامر مزيّفة
SCRIPT = APP / "appliance" / "homenas-disk"
BIN = T / "bin"; BIN.mkdir(); LOG = T / "calls.log"
STUB = r'''#!/bin/bash
n=$(basename "$0"); echo "$n $*" >> "$STUB_LOG"
[ -n "${STUB_FAIL:-}" ] && [[ "$n $*" == *"$STUB_FAIL"* ]] && exit 1
case "$n" in
id) echo 0 ;;
findmnt) echo /dev/sdb3 ;;
blkid) echo "uuid-$(basename "${@: -1}")" ;;
pvs) case "$*" in *md126*) echo "  vg1" ;; esac ;;
mdadm) case "$*" in *"--examine --export"*) p=$(basename "${@: -1}"); v="STUB_UUID_$p"; [ -n "${!v:-}" ] && echo "MD_UUID=${!v}" ;; esac ;;
lsblk)
  a="$*"; dev="${@: -1}"
  case "$a" in
    *"-nso NAME,TYPE"*) printf 'sdb3 part\n`-sdb disk\n' ;;
    *"-dno TYPE"*) case "$dev" in *[0-9]) echo part ;; *) echo disk ;; esac ;;
    *"-dno TRAN"*) echo sata ;;
    *"-no MOUNTPOINT"*) ;;
    *"-lnpo NAME,TYPE"*) printf '/dev/sda disk\n/dev/sda1 part\n/dev/md127 md\n/dev/sda2 part\n/dev/md125 md\n/dev/sda5 part\n/dev/md126 raid1\n/dev/mapper/vg1-volume_1 lvm\n' ;;
    *"-lnpo NAME,FSTYPE"*) printf '/dev/sda\n/dev/sda1 linux_raid_member\n/dev/sda2 linux_raid_member\n/dev/sda5 linux_raid_member\n/dev/md126 LVM2_member\n' ;;
    *"-lnpo NAME"*) printf '/dev/sda\n/dev/sda1\n/dev/sda2\n/dev/sda5\n' ;;
  esac ;;
esac
exit 0
'''
for n in "id findmnt blkid pvs vgchange mdadm lsblk wipefs sgdisk parted partprobe udevadm mkfs.ext4 mount umount systemctl chown".split():
    (BIN / n).write_text(STUB); (BIN / n).chmod(0o755)


def disk_sh(*args, **env):
    LOG.write_text("")
    fstab = T / "fstab"; fstab.write_text("UUID=old-root / ext4 errors=remount-ro 0 1\n")
    e = {**os.environ, "PATH": f"{BIN}:{os.environ['PATH']}", "STUB_LOG": str(LOG), "HSEF_DISK_TEST": "1", "HOMENAS_DISK_CONFIRMED": "ERASE",
         "HSEF_FSTAB": str(fstab), "HSEF_SYS_BLOCK": str(SYSB), "HSEF_MDADM_CONF": str(CONF), "HSEF_DISKS_DIR": str(T / "disks"),
         "HOMENAS_CONFIG": str(T / "none.json"), **{f"STUB_UUID_{k}": v for k, v in UUIDS.items()}, **env}
    r = subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=60)
    return r, LOG.read_text().splitlines()


def order(calls, *subs):
    last = -1
    for sub in subs:
        i = next((n for n, l in enumerate(calls) if sub in l and n > last), -1)
        if i < 0:
            return False
        last = i
    return True


CONF.write_text("ARRAY /dev/md/hsef-root metadata=1.2 UUID=99999999:99999999:99999999:99999999\n")
r, calls = disk_sh("add", "/dev/sda", "old1")
res.append(ok(r.returncode == 0 and order(calls, "lsblk -o NAME,SIZE", "vgchange -an vg1", "mdadm --stop /dev/md126", "mdadm --zero-superblock /dev/sda5",
                                           "wipefs -aq /dev/sda5", "parted -s /dev/sda mklabel gpt") and order(calls, "lsblk -o NAME,SIZE", "mdadm --stop /dev/md127"),
              "قرص منفصل: التأكيد ← إيقاف LVM ← إيقاف المصفوفات القديمة ← مسح توقيعاتها ← تقسيم جديد" + ("" if r.returncode == 0 else "\n" + r.stderr[-300:])))
r, calls = disk_sh("add", "/dev/sda", "old1", STUB_FAIL="mdadm --stop /dev/md126")
res.append(ok(r.returncode != 0 and "busy" in r.stderr and not any(l.startswith(("wipefs", "parted")) for l in calls), "مصفوفة قديمة مشغولة ← توقف بلا أي مسح"))
CONF.write_text(f"ARRAY /dev/md126 UUID={UUIDS['sda5']}\n")
r, calls = disk_sh("add", "/dev/sda", "old1")
res.append(ok(r.returncode != 0 and not any("lsblk -o NAME,SIZE" in l or l.startswith(("mdadm --stop", "wipefs")) for l in calls),
              "مصفوفة لهذا الجهاز (mdadm.conf) ← مرفوض قبل التأكيد"))
CONF.write_text("")
slaves(extra=True)
r, calls = disk_sh("backup-disk", "/dev/sda")
res.append(ok(r.returncode != 0 and not any(l.startswith(("mdadm --stop", "wipefs")) for l in calls), "مصفوفة تمتد إلى قرص آخر ← مرفوض بلا مسح"))
slaves()
r, calls = disk_sh("add", "/dev/sda", "old1", STUB_UUID_sda2="")
res.append(ok(r.returncode != 0 and not any(l.startswith("mdadm --stop") for l in calls), "UUID عضو غير مقروء ← شك ← مرفوض"))
src = SCRIPT.read_text()
res.append(ok(src.count('release_disk "$') >= 7, "release_disk بعد التأكيد في: add، backup-disk، move-data، mirror، replace، الدمج، والمسح"))

js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
dk = (APP / "static/js/desktop.js").read_text(encoding="utf-8")
res.append(ok("قرص مستعمل من جهاز آخر" in js and "foreignText" in js and "يمسح كل ما عليه نهائياً" in js and "وُجد قرص مستعمل من جهاز آخر" in dk,
              "الواجهة: «قرص مستعمل من جهاز آخر» في الجدول، وتحذير أحمر في النافذتين"))
dd = (APP / "static/js/i18n-dict.js").read_text(encoding="utf-8")
res.append(ok(all(f'"{k}"' in dd for k in ("قرص مستعمل من جهاز آخر", "وُجد قرص مستعمل من جهاز آخر")), "الترجمات"))
print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(T, ignore_errors=True); sys.exit(0 if all(res) else 1)
