"""البند 127: الوايفاي: توفير الطاقة مطفأ افتراضياً، وعرض النطاق والسرعة الحقيقيين، واختيار النطاق (تلقائي / 5 أولاً / 2.4 فقط)
وبلد التنظيم، وكل تغيير في النطاق يمر بالرجوع التلقائي. بمخرجات iw مزيفة."""
import json, os, runpy, subprocess, sys, tempfile
from pathlib import Path

APP = Path(sys.argv[1])
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
H = str(APP / "appliance/hsef-extras")
os.environ.pop("HSEF_EXTRAS_FAKE", None)
g = runpy.run_path(H, run_name="nomain")
src = Path(H).read_text(encoding="utf-8")
tmp = Path(tempfile.mkdtemp())

LINK_5 = """Connected to 00:11:22:33:44:55 (on wlan0)
\tSSID: TestNet
\tfreq: 5180
\tsignal: -50 dBm
\trx bitrate: 866.7 MBit/s VHT-MCS 9 80MHz short GI VHT-NSS 2
\ttx bitrate: 1201.0 MBit/s HE-MCS 11 HE-NSS 2 HE-GI 0 HE-DCM 0
"""
INFO_5 = "Interface wlan0\n\twiphy 0\n\tchannel 36 (5180 MHz), width: 80 MHz, center1: 5210 MHz\n"
LINK_24 = """Connected to 00:11:22:33:44:55 (on wlan0)
\tSSID: TestNet
\tfreq: 2437
\trx bitrate: 144.4 MBit/s MCS 15 short GI
\ttx bitrate: 130.0 MBit/s MCS 14
"""
INFO_24 = "Interface wlan0\n\twiphy 0\n\tchannel 6 (2437 MHz), width: 20 MHz, center1: 2437 MHz\n"

# 1) التحليل: النطاق والقناة والعرض والمعيار والسرعة
r = g["parse_wifi_radio"](LINK_5, INFO_5)
res.append(ok(r["band"] == "5" and r["channel"] == 36 and r["width"] == 80 and r["standard"] == "ax" and r["rx"] == 866.7 and r["tx"] == 1201.0,
              f"5 غيغاهرتز: {r['band']} ch{r['channel']} {r['width']}MHz {r['standard']} {r['rx']}/{r['tx']}"))
r = g["parse_wifi_radio"](LINK_24, INFO_24)
res.append(ok(r["band"] == "2.4" and r["channel"] == 6 and r["width"] == 20 and r["standard"] == "n", "2.4 غيغاهرتز: المعيار n والقناة 6"))
r = g["parse_wifi_radio"]("Connected to x\n\tfreq: 5745\n\trx bitrate: 433.3 MBit/s VHT-MCS 9 80MHz short GI VHT-NSS 1\n")
res.append(ok(r["standard"] == "ac" and r["width"] == 80 and r["channel"] == 149, "بلا iw info: القناة من التردد والعرض من السرعة، والمعيار ac"))
res.append(ok(g["parse_wifi_radio"]("Not connected.") == {}, "غير متصل: لا بيانات"))

# 2) الشريحة تدعم 5 غيغاهرتز؟ (من iw phy)
PHY = """Wiphy phy0
\tBand 1:
\t\tFrequencies:
\t\t\t* 2412 MHz [1] (22.0 dBm)
\t\t\t* 2437 MHz [6] (22.0 dBm)
\tBand 2:
\t\tFrequencies:
\t\t\t* 5180 MHz [36] (22.0 dBm)
\t\t\t* 5200 MHz [40] (22.0 dBm)
"""
b = g["parse_phy_bands"](PHY)
res.append(ok(b["chip24"] and b["chip5"] and not b["chip6"] and not b["blocked5"], "phy: يدعم 2.4 و5 ولا 6"))
b = g["parse_phy_bands"](PHY.replace("(22.0 dBm)\n\t\t\t* 5200", "(disabled)\n\t\t\t* 5200").replace("5200 MHz [40] (22.0 dBm)", "5200 MHz [40] (disabled)"))
res.append(ok(b["chip5"] and b["blocked5"], "phy: قنوات 5 معطّلة كلها ← blocked5 (بلد التنظيم)"))
b = g["parse_phy_bands"]("\tBand 1:\n\t\t\t* 2412 MHz [1] (20.0 dBm)\n")
res.append(ok(not b["chip5"], "شريحة 2.4 فقط ← chip5 خطأ"))

# 3) مسح: هل ظهر الاسم نفسه على 5 غيغاهرتز؟ (dump بلا مسح جديد)
SCAN = "BSS aa:aa:aa:aa:aa:01(on wlan0)\n\tfreq: 2437\n\tSSID: TestNet\nBSS aa:aa:aa:aa:aa:02(on wlan0)\n\tfreq: 5180\n\tSSID: TestNet\nBSS aa:aa:aa:aa:aa:03(on wlan0)\n\tfreq: 5200\n\tSSID: Other\n"
res.append(ok(g["scan_bands"](SCAN, "TestNet") == ["2.4", "5"] and g["scan_bands"](SCAN, "Other") == ["5"] and g["scan_bands"](SCAN, "None") == [], "scan_bands: النطاقات لكل اسم"))

# 4) التلميح بلغة بسيطة (رمز تترجمه الواجهة)
H_ = g["radio_hint"]
res.append(ok(H_({"band": "2.4", "chip5": True, "seen": ["2.4", "5"]}) == "try5", "تلميح: على 2.4 والشبكة ظاهرة على 5 ← try5"))
res.append(ok(H_({"band": "2.4", "chip5": True, "seen": ["2.4"]}) == "", "تلميح: لا 5 في الجوار ← لا شيء"))
res.append(ok(H_({"band": "2.4", "chip5": False, "seen": ["5"]}) == "chip2", "تلميح: الشريحة 2.4 فقط ← chip2"))
res.append(ok(H_({"band": "2.4", "chip5": True, "blocked5": True, "seen": []}) == "reg5", "تلميح: قنوات 5 محجوبة بالبلد ← reg5"))
res.append(ok(H_({"band": "5", "chip5": True, "reg": "00"}) == "reg00" and H_({"band": "5", "reg": "BE"}) == "", "تلميح: البلد «00» ← reg00"))

# 5) ملف wpa_supplicant لكل خيار: «5 أولاً» لا يقيّد الجهاز (كتلة ثانية بلا قيد)، و«2.4 فقط» مقيّد
auto = g["wifi_conf_text"]("TestNet", "password1", "auto", "")
res.append(ok(auto.count("network={") == 1 and "freq_list" not in auto and "country=" not in auto, "تلقائي: كتلة واحدة بلا قيد ولا بلد ثابت"))
f5 = g["wifi_conf_text"]("TestNet", "password1", "5", "XX")
blocks = f5.split("network={")[1:]
res.append(ok(len(blocks) == 2 and "freq_list=5180" in blocks[0] and "priority=2" in blocks[0] and "freq_list" not in blocks[1] and "priority=1" in blocks[1],
              "5 أولاً: كتلة 5 غيغاهرتز بأولوية أعلى + كتلة احتياطية بلا قيد (لا يخرج من الشبكة)"))
res.append(ok(all('ssid="TestNet"' in x and 'psk="password1"' in x for x in blocks) and "2412" not in blocks[0], "5 أولاً: الاسم وكلمة السر في الكتلتين، بلا ترددات 2.4"))
f24 = g["wifi_conf_text"]("TestNet", "", "24", "")
res.append(ok("freq_list=2412" in f24 and "5180" not in f24 and "key_mgmt=NONE" in f24 and f24.count("network={") == 1, "2.4 فقط: كتلة مقيّدة (والشبكة المفتوحة تعمل)"))
res.append(ok("country=XX\n" in f5 and g["wifi_conf_parse"](f5) == ("TestNet", "password1") and g["wifi_conf_parse"](f24) == ("TestNet", ""), "البلد في الملف، وقراءة الاسم والكلمة من أي صيغة"))

# 6) بلد التنظيم: اختيار المدير ثم المنطقة الزمنية، ولا بلد ثابتاً
tzf = tmp / "timezone"; tzf.write_text("Europe/Testville\n")
zt = tmp / "zone.tab"; zt.write_text("# c\nAA\t+0000+00000\tAsia/Other\nBB\t+0000+00000\tEurope/Testville\tcomment\nCC\t+0\tEurope/Else\n")
res.append(ok(g["tz_country"](tzf, zt) == "BB", "البلد من المنطقة الزمنية (zone.tab)"))
res.append(ok(g["tz_country"](tmp / "none", zt) == "" and g["tz_country"](tzf, tmp / "none") == "", "بلا منطقة زمنية ← لا بلد (لا نثبّت بلداً)"))
tzf.write_text("Unknown/Zone\n")
res.append(ok(g["tz_country"](tzf, zt) == "", "منطقة غير معروفة ← لا بلد"))
tzf.write_text("Europe/Testville\n")
res.append(ok(g["wifi_country"]({"country": "ZZ"}, tz_file=tzf, zone_tab=zt) == ("ZZ", "manual") and g["wifi_country"]({"country": ""}, tz_file=tzf, zone_tab=zt) == ("BB", "timezone"),
              "اختيار المدير أولاً ثم المنطقة الزمنية"))
res.append(ok("US" not in src.split("def wifi_country")[1].split("def wifi_conf_text")[0] and "country=\"" not in src, "لا بلد ثابتاً في الكود"))

# 7) الخيارات: الافتراضي مطفأ، والحفظ يتحقق من القيم
g["WIFI_OPTS"] = tmp / "opts.json"
gl = g["wifi_opts"].__globals__
gl["WIFI_OPTS"] = tmp / "opts.json"
res.append(ok(g["wifi_opts"]() == {"power_save": False, "band": "auto", "country": ""}, "الافتراضي: توفير الطاقة مطفأ، النطاق تلقائي، البلد تلقائي"))
(tmp / "opts.json").write_text('{"power_save": true, "band": "9", "country": "be"}')
res.append(ok(g["wifi_opts"]() == {"power_save": True, "band": "auto", "country": ""}, "قيم تالفة ← الافتراضي"))
env = {**os.environ, "HSEF_EXTRAS_FAKE": "1", "HSEF_WIFI_OPTS": str(tmp / "o2.json")}
def run(*a): return subprocess.run([sys.executable, H, *a], capture_output=True, text=True, env=env)
p = run("wifi-options", "on", "5", "BE")
res.append(ok(p.returncode == 0 and json.loads((tmp / "o2.json").read_text()) == {"power_save": True, "band": "5", "country": "BE"}, "wifi-options يحفظ الخيارات"))
p = run("wifi-options", "off", "auto", "auto")
res.append(ok(json.loads((tmp / "o2.json").read_text()) == {"power_save": False, "band": "auto", "country": ""}, "«auto» للبلد ← يُحذف الاختيار"))
bad = [run("wifi-options", "maybe", "auto", "auto"), run("wifi-options", "off", "6", "auto"), run("wifi-options", "off", "auto", "bel"), run("wifi-options", "off", "auto", "b;")]
res.append(ok(all(x.returncode != 0 and "invalid options" in x.stderr for x in bad), "قيم غير سليمة مرفوضة"))
p = run("wifi-power", "wl p;rm")
res.append(ok(p.returncode != 0, "wifi-power يرفض اسم واجهة غير سليم"))

# 8) إطفاء توفير الطاقة يُستدعى بـ iw (مع بلد التنظيم) لكل بطاقة، بما فيها USB
calls = []
class R: returncode = 0; stdout = ""; stderr = ""
gl2 = g["wifi_power"].__globals__
gl2["FAKE"] = False
gl2["WIFI_OPTS"] = tmp / "opts2.json"
gl2["tz_country"] = lambda *a, **k: "BB"
gl2["wifi_ifaces"] = lambda: ["wlan0", "wlx001122334455"]
real = subprocess.run
gl2["subprocess"] = type("S", (), {"run": staticmethod(lambda c, **k: calls.append(c) or R()), "SubprocessError": Exception, "TimeoutExpired": Exception})
g["wifi_power"]()
res.append(ok(["iw", "dev", "wlan0", "set", "power_save", "off"] in calls and ["iw", "dev", "wlx001122334455", "set", "power_save", "off"] in calls,
              "wifi-power: power_save off لكل بطاقة (الداخلية وUSB)"))
res.append(ok(["iw", "reg", "set", "BB"] in calls, "wifi-power: يضبط بلد التنظيم من المنطقة الزمنية"))
calls.clear(); (tmp / "opts2.json").write_text('{"power_save": true}')
g["wifi_power"]("wlan0")
res.append(ok(calls[0] == ["iw", "dev", "wlan0", "set", "power_save", "on"], "إن فعّله المدير: power_save on"))
gl2["subprocess"] = real; gl2["FAKE"] = True

# 9) يبقى بعد كل تغيير في الشبكة وبعد الإقلاع والتحديث
w = g["net_up_cmd"]("wlp7s0", "wifi", "/run/hsef-net-snap/wifi.conf")
res.append(ok(w.rstrip().endswith("wifi-power wlp7s0") and w.index("ifup wlp7s0") < w.index("wifi-power wlp7s0"), "net_up_cmd (تطبيق/رجوع) يطفئ توفير الطاقة بعد ifup"))
c = g["net_up_cmd"]("eno1", "wired", None)
res.append(ok("wifi-power" not in c, "الكابل لا يتأثر"))
res.append(ok("#!/bin/sh" in g["WIFI_HOOK_SH"] and 'wl*' in g["WIFI_HOOK_SH"] and "wifi-power" in g["WIFI_HOOK_SH"] and str(g["WIFI_HOOK"]).startswith("/etc/network/if-up.d/"),
              "خطّاف if-up.d لبطاقات wl* (الإقلاع وكل ifup)"))
nf = src.split("def net_fixups", 1)[1].split("\ndef ", 1)[0]
res.append(ok("wifi_hardening()" in nf and "wifi_power()" in nf, "net_fixups (كل تحديث) يثبّت الخطّاف ويطبّق الإطفاء"))
wc = src.split("def wifi_connect", 1)[1].split("\n# ---", 1)[0]
res.append(ok("wifi_power(wi)" in wc and "wifi_conf_text(" in wc, "الاتصال بشبكة يطبّق الإطفاء ويحترم النطاق المختار"))
wh = src.split("def wifi_hotplug", 1)[1].split("\ndef ", 1)[0]
res.append(ok("wifi_power(name)" in wh, "توصيل بطاقة USB يطفئ توفير الطاقة"))

# 10) تغيير النطاق/البلد عبر الرجوع التلقائي
wo = src.split("def wifi_options", 1)[1].split("\n\n\ndef ", 1)[0]
res.append(ok("WIFI_CONF_BAK" in wo and "net-revert" in wo and "--on-active=180" in wo and "NET_PENDING.write_text" in wo and "net_up_cmd(wi, 'wifi', snap)" in wo,
              "wifi_options: نسخة احتياطية + مؤقّت الرجوع (3 دقائق) + معلّق التأكيد + إعادة تشغيل الوايفاي"))
nr = src.split("def net_restore_files", 1)[1].split("\ndef ", 1)[0]
res.append(ok("WIFI_CONF_BAK" in nr and "copyfile(WIFI_CONF_BAK, WIFI_CONF)" in nr, "الرجوع التلقائي يعيد ملف wpa_supplicant القديم"))
nc = src.split("def net_confirm", 1)[1].split("\ndef ", 1)[0]
res.append(ok("WIFI_CONF_BAK.unlink" in nc, "«تأكيد» يحذف النسخة الاحتياطية"))
# اختبار فعلي للاسترجاع على ملفات مؤقتة
gl3 = g["net_restore_files"].__globals__
d3 = tmp / "rv"; d3.mkdir()
for k, v in {"IFACES_BAK": d3 / "ib", "WIFI_BAK": d3 / "wb", "WIFI_FILE": d3 / "wf", "WIFI_CONF": d3 / "wc", "WIFI_CONF_BAK": d3 / "wcb", "DNS_BAK": d3 / "db", "RESOLV_BAK": d3 / "rb", "NET_PENDING": d3 / "np"}.items():
    gl3[k] = v
(d3 / "wcb").write_text("OLD-CONF"); (d3 / "wc").write_text("NEW-CONF"); (d3 / "wf").write_text("iface wlan0 inet dhcp\n")
gl3["configured_wifi_iface"] = lambda: "wlan0"
todo = g["net_restore_files"]()
res.append(ok((d3 / "wc").read_text() == "OLD-CONF" and not (d3 / "wcb").exists() and ("wlan0", "wifi") in todo, "الاسترجاع الفعلي: الملف القديم يعود والوايفاي يُعاد تشغيله"))

# 11) الواجهة والمسارات والتقرير والترجمة
sa = (APP / "homenas/sysadmin.py").read_text(encoding="utf-8")
res.append(ok('"/api/admin/wifi/options"' in sa and "@admin_required" in sa.split("/api/admin/wifi/options")[1][:80] and 'helper("wifi-options"' in sa, "مسار خيارات الوايفاي للمدير فقط"))
dev = (APP / "static/js/apps/device.js").read_text(encoding="utf-8")
res.append(ok("radioInfo" in dev and "wifiOptions" in dev and "r.standard" in dev and "r.chip5" in dev and "'/api/admin/wifi/options'" in dev, "بطاقة الوايفاي: النطاق والقناة والمعيار والسرعة ودعم 5 والخيارات"))
res.append(ok("wifi-diag" in src and 'me("wifi-radio"' in src and '"get", "power_save"' in src, "تقرير الدعم يسجّل حالة power_save"))
import re
RUN = re.compile(r"[؀-ۿ](?:[؀-ۿً-ٟ«»،؛؟\s\-]*[؀-ۿً-ٟ»])?")
d = "".join((APP / f"static/js/{f}").read_text(encoding="utf-8") for f in ("i18n-dict.js", "i18n-more.js", "i18n-tv.js", "i18n-tv-more.js"))
seg = dev.split("function radioInfo", 1)[1].split("function wifiCard", 1)[0]
miss = sorted({re.sub(r"\s+", " ", m.group(0)).strip() for m in RUN.finditer(seg)} - {k for k in {re.sub(r"\s+", " ", m.group(0)).strip() for m in RUN.finditer(seg)} if json.dumps(k, ensure_ascii=False) + ":" in d})
res.append(ok(not miss, f"كل نص جديد له ترجمة إنجليزية وفرنسية {miss[:3]}"))
cl = (APP / "CHANGELOG.md").read_text(encoding="utf-8")
# السطر يبقى في السجل بعد الإصدار (يتحول عنوانه من «قيد التحضير» إلى رقم الإصدار)، فنبحث في كل الأقسام
res.append(ok(any(l.startswith("- ") and "الوايفاي" in l and "توفير الطاقة" in l for l in cl.splitlines()), "سطر في السجل"))

print(f"\n{sum(res)}/{len(res)} نجح")
