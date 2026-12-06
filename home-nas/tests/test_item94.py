"""البند 94: قرص داخلي جديد في جهاز مستعمل ← تنبيه ونافذة، وخيارات (منفصل، RAID 1، RAID 0، نسخ احتياطي) مع الشرح والحجم،
والدمج مع قرص النظام بـ homenas-disk join-mirror/join-stripe (يُجرَّب هنا بأوامر مزيّفة: ترتيب الخطوات والتراجع)."""
import json, os, shutil, stat, subprocess, sys, tempfile
from pathlib import Path
os.environ["HSEF_EXTRAS_FAKE"] = "1"
APP = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(APP))
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
from homenas import create_app, storage
from homenas.core import connect, Paths
from werkzeug.security import generate_password_hash

GB = 1000 ** 3
T = Path(tempfile.mkdtemp())
FAKE_INFO = T / "disks.json"


def disks(new_size=500 * GB, used=40 * GB, system_type="part", **new):
    d = {"name": "sdb", "size": new_size, "model": "WD Blue", "serial": "WD-123", "tran": "sata", "rota": True, "role": "new",
         "mounts": [], "fstypes": [], "raid": None, "internal": True, "labels": [], "ours": False, "in_fstab": False, **new}
    info = {"disks": [
        {"name": "sda", "size": 500 * GB, "model": "Samsung SSD", "serial": "S1", "tran": "sata", "rota": False, "role": "system",
         "mounts": ["/"], "fstypes": ["ext4", "vfat"], "internal": True, "labels": ["hsef-root"], "ours": True, "in_fstab": True},
        d,
        {"name": "sdc", "size": 1000 * GB, "model": "USB stick", "serial": "U1", "tran": "usb", "rota": True, "role": "new",
         "mounts": [], "fstypes": [], "internal": False, "labels": [], "ours": False, "in_fstab": False}],
        "system": {"type": system_type, "disk": "sda", "disk_size": 500 * GB, "root_size": 500 * GB - 515 * 1048576,
                   "part_num": 3, "parts": 3, "esp": "sda2", "used": used, "efi": True}}
    FAKE_INFO.write_text(json.dumps(info))
    storage._info_cache.update(t=0, v=None)
    return info


os.environ["HSEF_DISK_FAKE"] = str(FAKE_INFO)
disks()
cfg = {"secret_key": "t", "data_dir": str(T / "d"), "port": 1, "host": "127.0.0.1", "max_upload_gb": 1}
app = create_app(cfg, start_indexer=False); app.testing = True; P = Paths(cfg["data_dir"]); db = connect(P.db)
db.execute("INSERT INTO users(username,password_hash,is_admin,created_at,display_name) VALUES ('admin',?,1,'x','بابا')", (generate_password_hash("pass1234"),)); db.commit()
c = app.test_client()
with c.session_transaction() as s: s["uid"] = 1; s["pwv"] = db.execute("SELECT password_hash FROM users WHERE id=1").fetchone()[0][-12:]
plan = lambda d: {o["op"]: o for o in d["plan"]}

# ---- مفتاح «تجريبي» مطفأ افتراضياً: لا خيارات دمج، والتشغيل مرفوض
r = c.get("/api/admin/storage/new-disks").get_json()
p0 = [o["op"] for o in r["disks"][0]["plan"]]
r0 = c.post("/api/admin/storage/run", json={"password": "pass1234", "confirm": "123", "op": "join-mirror", "devs": ["sdb"]})
res.append(ok(p0 == ["add", "backup-disk"] and r0.status_code == 400 and "تجريبي" in r0.get_json()["error"],
              f"«تجريبي» مطفأ: الخيارات {p0} والدمج مرفوض"))
r = c.post("/api/admin/storage/join-trial", json={"on": True})
res.append(ok(r.status_code == 200 and c.get("/api/admin/storage").get_json()["join_trial"], "تفعيل «تجريبي» من «التخزين ← متقدم»"))

# ---- الاكتشاف
info = disks()
fresh = [d["name"] for d in info["disks"] if storage.is_fresh(d)]
res.append(ok(fresh == ["sdb"], f"قرص داخلي جديد فقط (لا قرص النظام ولا USB): {fresh}"))
for k, v, why in (("ours", True, "ملصق HOMENAS/hsef"), ("in_fstab", True, "مذكور في fstab"), ("role", "data", "مُركّب"), ("internal", False, "ليس داخلياً")):
    res.append(ok(not storage.is_fresh({**info["disks"][1], k: v}), f"ليس جديداً: {why}"))
r = c.get("/api/admin/storage/new-disks").get_json()
res.append(ok([d["name"] for d in r["disks"]] == ["sdb"] and r["disks"][0]["key"] == "WD-123", "نافذة سطح المكتب: القرص الجديد بالرقم التسلسلي"))
with app.test_request_context():
    from homenas.health import build_alerts
    al = [a for a in storage.alerts() if a.get("go") == "storage"]
res.append(ok(len(al) == 1 and "قرص داخلي جديد" in al[0]["title"], "تنبيه في «نظرة عامة» يفتح «التخزين»"))

# ---- الخيارات حسب الأحجام
p = plan(r["disks"][0])
res.append(ok(list(p) == ["add", "join-mirror", "join-stripe", "backup-disk"], f"الخيارات الأربعة: {list(p)}"))
res.append(ok(p["join-mirror"]["ok"] and p["join-stripe"]["ok"], "قرص بحجم القرص الحالي: RAID 1 وRAID 0 مسموحان"))
comp = storage.component_bytes(500 * GB, 500 * GB - 515 * 1048576)
res.append(ok(p["join-mirror"]["result"] == comp and p["join-stripe"]["result"] == 2 * comp and comp > 498 * GB,
              f"الحجم الناتج: مرآة {comp / GB:.1f} GB، جمع {2 * comp / GB:.1f} GB"))
disks(new_size=250 * GB)
p = plan(c.get("/api/admin/storage/new-disks").get_json()["disks"][0])
res.append(ok(not p["join-mirror"]["ok"] and "أصغر" in p["join-mirror"]["why"] and p["join-stripe"]["ok"],
              "قرص أصغر: المرآة ممنوعة مع السبب، والجمع مسموح (البيانات تتسع)"))
disks(new_size=250 * GB, used=300 * GB)
p = plan(c.get("/api/admin/storage/new-disks").get_json()["disks"][0])
res.append(ok(not p["join-stripe"]["ok"] and "لا تتسع" in p["join-stripe"]["why"], "البيانات لا تتسع على الجديد: الجمع ممنوع"))
disks(system_type="raid1")
p = plan(c.get("/api/admin/storage/new-disks").get_json()["disks"][0])
res.append(ok(not p["join-mirror"]["ok"] and "مرآة RAID 1 أصلاً" in p["join-mirror"]["why"], "الجهاز مرآة أصلاً: لا دمج"))
p = {o["op"]: o for o in storage.join_plan(info["disks"][1], {"type": "raid1"}, [{"healthy": False}])}
res.append(ok("replace" in p and p["replace"]["ok"], "مرآة ناقصة: يقترح «استبدال»"))
p = {o["op"]: o for o in storage.join_plan(info["disks"][1], {"type": None})}
res.append(ok(not p["join-mirror"]["ok"] and "غير معروف" in p["join-mirror"]["why"], "تقسيم غير معروف: لا دمج"))

# ---- التنفيذ من لوحة التحكم
disks()
run = lambda **k: c.post("/api/admin/storage/run", json={"password": "pass1234", "confirm": "123", **k})
r = run(op="join-mirror", devs=["sdb"], confirm="نعم"); res.append(ok(r.status_code == 400, "بلا «123» ← مرفوض"))
r = run(op="join-mirror", devs=["sdc"]); res.append(ok(r.status_code == 400, "قرص USB لا يُدمج"))
disks(new_size=250 * GB)
r = run(op="join-mirror", devs=["sdb"]); res.append(ok(r.status_code == 400 and "أصغر" in r.get_json()["error"], "مرآة بقرص أصغر ← مرفوض بالسبب"))
disks()
r = run(op="join-stripe", devs=["sdb"], confirm="١٢٣"); j = r.get_json()
res.append(ok(r.status_code == 200 and j["op"]["op"] == "join-stripe" and "RAID 0" in j["op"]["label"], f"RAID 0 يبدأ («١٢٣» مقبولة): {j.get('op', {}).get('label')}"))
st = c.get("/api/admin/storage/op").get_json()
res.append(ok("homenas-disk join-stripe /dev/sdb" in st["op"]["log"], "السجل: homenas-disk join-stripe /dev/sdb"))

# ---- «لاحقاً»
r = c.post("/api/admin/storage/new-disks/later", json={"key": "WD-123"})
r2 = c.get("/api/admin/storage/new-disks").get_json()
with app.test_request_context():
    al = storage.alerts()
d = c.get("/api/admin/storage").get_json()
sdb = next(x for x in d["disks"] if x["name"] == "sdb")
res.append(ok(r.status_code == 200 and r2["disks"] == [] and al == [] and sdb.get("fresh") and sdb.get("plan"),
              "«لاحقاً»: لا نافذة ولا تنبيه لهذا القرص، ويبقى الاختيار في «التخزين»"))

# ---- homenas-disk بأوامر مزيّفة
SCRIPT = APP / "appliance" / "homenas-disk"
res.append(ok(subprocess.run(["bash", "-n", str(SCRIPT)]).returncode == 0, "homenas-disk: صياغة bash سليمة"))
fn = subprocess.run(["bash", "-c", "MIB=1048576; " + "".join(
    __import__("re").findall(r"(join_component_kib\(\) \{.*?\n\})", SCRIPT.read_text(), __import__("re").S)) +
    f"; join_component_kib {250 * GB} {500 * GB - 515 * 1048576}"], capture_output=True, text=True).stdout.strip()
res.append(ok(fn and int(fn) * 1024 == storage.component_bytes(250 * GB, 500 * GB - 515 * 1048576), "حساب الحجم في السكربت = حسابه في السيرفر"))

BIN = T / "bin"; BIN.mkdir(); LOG = T / "calls.log"; MNT = T / "mnt"
STUB = r'''#!/bin/bash
n=$(basename "$0"); echo "$n $*" >> "$STUB_LOG"
[ -n "${STUB_FAIL:-}" ] && [[ "$n $*" == *"$STUB_FAIL"* ]] && exit 1
case "$n" in
id) echo 0 ;;
findmnt) case "$*" in *"SOURCE /"*) echo "${STUB_ROOT:-/dev/sda3}" ;; *) echo "${STUB_ROOT:-/dev/sda3}" ;; esac ;;
blkid) echo "uuid-$(basename "${@: -1}")" ;;
df) echo Used; echo "${STUB_USED:-40000000000}" ;;
mdadm) case "$*" in *--detail*) echo "ARRAY /dev/md/hsef-root metadata=1.2 name=any:hsef-root UUID=aa:bb" ;; esac ;;
lsblk)
  a="$*"; dev="${@: -1}"
  case "$a" in
    *"-nso NAME,TYPE"*) echo "sda3 part"; echo "\`-sda disk" ;;
    *"-dno TYPE"*) case "$dev" in /dev/md*) echo raid1 ;; *[0-9]) echo part ;; *) echo disk ;; esac ;;
    *"-no MOUNTPOINT"*) ;;
    *"-no TYPE"*) echo disk ;;
    *"-dno TRAN"*) echo "${STUB_TRAN:-sata}" ;;
    *"-dno PKNAME"*) echo sda ;;
    *"-dno PARTTYPE"*) echo C12A7328-F81F-11D2-BA4B-00A0C93EC93B ;;
    *"-dbno SIZE"*) case "$dev" in /dev/sdb) echo "${STUB_NEW:-500000000000}" ;; /dev/sda) echo 500000000000 ;; *) echo 499459981312 ;; esac ;;
    *"-lnpo NAME"*) echo "$dev"; echo "${dev}1"; echo "${dev}2"; echo "${dev}3" ;;
  esac ;;
esac
exit 0
'''
for n in ("id findmnt blkid df mdadm lsblk wipefs sgdisk parted partprobe udevadm mkfs.vfat mkfs.ext4 mount umount rsync "
          "systemctl chroot grub-install update-grub update-initramfs systemd-run sync resize2fs").split():
    (BIN / n).write_text(STUB); (BIN / n).chmod(0o755)


def disk_sh(*args, **env):
    shutil.rmtree(MNT, ignore_errors=True)
    for d in ("etc/grub.d", "etc/systemd/system", "boot/efi"):
        (MNT / d).mkdir(parents=True, exist_ok=True)
    LOG.write_text("")
    fstab = T / "fstab"; fstab.write_text("UUID=old-root / ext4 errors=remount-ro 0 1\nUUID=old-esp /boot/efi vfat umask=0077 0 1\nUUID=x /srv/homenas/disks/extra1 ext4 defaults,nofail 0 2\n")
    e = {**os.environ, "PATH": f"{BIN}:{os.environ['PATH']}", "STUB_LOG": str(LOG), "HSEF_DISK_TEST": "1", "HOMENAS_DISK_CONFIRMED": "ERASE",
         "HSEF_JOIN_MNT": str(MNT), "HSEF_FSTAB": str(fstab), "HSEF_JOIN_STATE": "/var/lib/homenas/disk-join.json",
         "HOMENAS_CONFIG": str(T / "none.json"), **env}
    r = subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=60)
    return r, LOG.read_text().splitlines()


def order(calls, *subs):
    idx = []
    for sub in subs:
        i = next((n for n, l in enumerate(calls) if sub in l), -1)
        if i < 0 or (idx and i < idx[-1]):
            return False
        idx.append(i)
    return True


r, calls = disk_sh("join-mirror", "/dev/sdb")
res.append(ok(r.returncode == 0 and order(calls, "parted -s /dev/sdb mklabel gpt", "mdadm --create /dev/md/hsef-root --level=1",
                                           "rsync -aHAXx", "systemctl stop homenas.service", "rsync -aHAXx --numeric-ids --delete",
                                           "chroot", "update-initramfs", "update-grub", "systemd-run --on-active=20"),
              "join-mirror: تقسيم ← مصفوفة ← نسخ ← نسخ أخير ← initramfs/grub ← إعادة تشغيل" + ("" if r.returncode == 0 else f"\n{r.stderr[-400:]}")))
create = next((l for l in calls if "--create" in l), "")
res.append(ok("/dev/sdb3 missing" in create and "--size=" in create, f"المصفوفة على القرص الجديد وحده (missing): {create[:120]}"))
res.append(ok(not any(("/dev/sda" in l) and l.split()[0] in ("wipefs", "parted", "sgdisk", "mkfs.ext4", "mkfs.vfat") for l in calls),
              "القرص القديم لا يُمسح ولا يُقسَّم قبل الإقلاع من المصفوفة"))
fst = (MNT / "etc/fstab").read_text()
res.append(ok("UUID=uuid-hsef-root / ext4" in fst and "UUID=uuid-sdb2 /boot/efi" in fst and "extra1" in fst,
              "fstab الجديد: الجذر على المصفوفة وEFI على القرص الجديد، والأقراص الأخرى كما هي"))
stt = json.loads((MNT / "var/lib/homenas/disk-join.json").read_text())
res.append(ok(stt["mode"] == "mirror" and stt["old"] == "/dev/sda" and (MNT / "etc/systemd/system/multi-user.target.wants/hsef-disk-join.service").is_symlink()
              and "join-finish" in (MNT / "etc/systemd/system/hsef-disk-join.service").read_text(),
              "الخطوة الثانية: الحالة + خدمة join-finish مفعّلة في النظام الجديد فقط"))
res.append(ok("uuid-sda3" in (MNT / "etc/grub.d/42_hsef_old").read_text() and "GRUB_TIMEOUT=5" in (MNT / "etc/default/grub.d/hsef-join.cfg").read_text(),
              "احتياط: قائمة إقلاع 5 ث فيها النظام القديم"))
r, calls = disk_sh("join-mirror", "/dev/sdb", STUB_NEW="250000000000")
res.append(ok(r.returncode != 0 and "smaller" in r.stderr and not any(l.startswith("wipefs") for l in calls), "مرآة بقرص أصغر: يتوقف قبل أي مسح"))
r, calls = disk_sh("join-stripe", "/dev/sdb", STUB_USED="400000000000", STUB_NEW="250000000000")
res.append(ok(r.returncode != 0 and "does not fit" in r.stderr and not any(l.startswith("wipefs") for l in calls), "RAID 0 والبيانات لا تتسع: يتوقف قبل أي مسح"))
r, calls = disk_sh("join-mirror", "/dev/sdb", STUB_TRAN="usb")
res.append(ok(r.returncode != 0 and "USB" in r.stderr, "قرص USB: مرفوض"))
r, calls = disk_sh("join-mirror", "/dev/sdb", STUB_ROOT="/dev/md127")
res.append(ok(r.returncode != 0 and "already on RAID" in r.stderr, "النظام على RAID أصلاً: مرفوض"))
r, calls = disk_sh("join-stripe", "/dev/sdb", STUB_FAIL="update-initramfs")
res.append(ok(r.returncode == 1 and "Undoing" in r.stdout and order(calls, "update-initramfs", "mdadm --stop /dev/md/hsef-root", "systemctl start homenas.service")
              and not any(l.startswith("systemd-run") for l in calls),
              "فشل قبل إعادة التشغيل: تراجع (إيقاف المصفوفة، وتشغيل HOME ANAB) ولا إعادة تشغيل"))
st_file = T / "join.json"; st_file.write_text(json.dumps({"mode": "mirror", "old": "/dev/sda", "new": "/dev/sdb", "md": "/dev/md/hsef-root"}))
r, calls = disk_sh("join-finish", HSEF_JOIN_STATE=str(st_file), HSEF_DISK_OP=str(T / "op.json"), HSEF_DISK_LOG=str(T / "op.log"))
op = json.loads((T / "op.json").read_text())
res.append(ok(op["done"] and op["rc"] == 1 and "did not start from the RAID" in (T / "op.log").read_text()
              and not any(l.split()[0] in ("wipefs", "parted") for l in calls),
              "الخطوة الثانية والنظام لم يُقلع من المصفوفة: لا يُمس القرص القديم"))
r, calls = disk_sh("join-finish", HSEF_JOIN_STATE=str(st_file), HSEF_DISK_OP=str(T / "op.json"), HSEF_DISK_LOG=str(T / "op.log"), STUB_ROOT="/dev/md127")
res.append(ok(order(calls, "parted -s /dev/sda mklabel gpt", "mdadm --manage /dev/md/hsef-root --add /dev/sda3"),
              "بعد الإقلاع من المصفوفة: يُقسَّم القرص القديم ويُضاف إلى المرآة"))

# ---- الواجهة والترجمات
js = (APP / "static/js/apps/system.js").read_text(encoding="utf-8")
dk = (APP / "static/js/desktop.js").read_text(encoding="utf-8")
res.append(ok(all(x in js for x in ("join-mirror", "join-stripe", "op-stripe", "data-x=\"backup\"", "hsefUseDisk", "المساحة بعد الدمج", "join-trial")),
              "نافذة «التخزين»: RAID 1 وRAID 0 مع الشرح والتحذير الأحمر ورابط النسخ الاحتياطي والحجم الناتج"))
res.append(ok("/api/admin/storage/new-disks" in dk and "/new-disks/later" in dk and "اختر الآن" in dk, "نافذة سطح المكتب للمدير: «اختر الآن» و«لاحقاً»"))
dd = (APP / "static/js/i18n-dict.js").read_text(encoding="utf-8")
res.append(ok(all(f'"{k}"' in dd for k in ("وُجد قرص داخلي جديد", "لاحقاً", "اختر الآن", "افتح النسخ الاحتياطي")), "الترجمات"))
pk = (APP / "appliance/install.sh").read_text()
res.append(ok("gdisk" not in pk.split("PKGS=")[1].split('"')[1], "لا حزمة جديدة في PKGS"))

print(f"\n{sum(res)}/{len(res)} نجح"); shutil.rmtree(T, ignore_errors=True); sys.exit(0 if all(res) else 1)
