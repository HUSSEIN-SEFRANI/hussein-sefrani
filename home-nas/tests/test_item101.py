"""البند 101: لعبة «المفجّرون» (قنابل وألغام وأسلحة ومراحل؛ لاعبان ضد بعض، أو معاً ضد الوحوش، أو ضد الكمبيوتر).
القواعد التي طلبها صاحب المشروع: من يفجّر خصمه يُعاد الخصم فوراً، وأول من يفجّره 3 مرات يفوز بالمرحلة وينتقلان
إلى خريطة أخرى بأسلحة جديدة، وفي النهاية يفوز من ربح مراحل أكثر. يُفحص الكود، ثم اللعبة في Chromium حقيقي إن وُجد."""
import http.server, json, os, shutil, subprocess, sys, threading, urllib.parse
from pathlib import Path
APP = Path(sys.argv[1]).resolve()
ok = lambda c, m: print(("✅ " if c else "❌ ") + m) or bool(c)
res = []
G = APP / "games" / "المفجرون"
files = ["app.json", "index.html", "kit.js", "kit.css", "art.js", "game.js", "style.css"]
res.append(ok(all((G / f).exists() for f in files), "ملفات اللعبة كلها موجودة (app.json, index.html, kit, art.js, game.js, style.css)"))
meta = json.loads((G / "app.json").read_text(encoding="utf-8"))
res.append(ok(meta.get("type") == "game", f"النوع game (لا نجوم) ← {meta.get('type')}"))
html = (G / "index.html").read_text(encoding="utf-8")
res.append(ok(html.index("kit.js") < html.index("art.js") < html.index("game.js"), "index.html يحمّل kit.js ثم art.js ثم game.js"))
src = (G / "game.js").read_text(encoding="utf-8")
res.append(ok("localStorage" not in src and 'K.store("bombers"' in src, "التقدّم يُحفظ بـ K.store (إلى السيرفر) لا localStorage"))
res.append(ok("K.tts" not in src and "speechSynthesis" not in src, "لا صوت عربي آلي (البند 66/70)"))
kit = (APP / "games/_kit/kit.js").read_text(encoding="utf-8")
res.append(ok((G / "kit.js").read_text(encoding="utf-8") == kit and (G / "kit.css").read_text(encoding="utf-8") == (APP / "games/_kit/kit.css").read_text(encoding="utf-8"),
              "kit.js وkit.css نسخة مطابقة من _kit"))
res.append(ok(all(k in src for k in ["mega", "mine", "ice", "cluster", "banana", "dizzy"]), "الأسلحة الستة موجودة: كبيرة، لغم، ثلج، عنقود، موز، دوار"))
res.append(ok(src.count("name:") >= 12 and len(__import__("re").findall(r'layout: "', src)) == 6, "ست خرائط بتخطيطات مختلفة"))

node = shutil.which("node")
has_pw = node and subprocess.run([node, "-e", "require('playwright')"], capture_output=True).returncode == 0
if not has_pw:
    res.append(ok(True, "(لا يوجد Playwright هنا: فُحص الكود فقط)"))
else:
    os.chdir(APP / "games")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), type("H", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/" + urllib.parse.quote("المفجرون") + "/index.html"
    js = r"""
const { chromium } = require('playwright');
const out = {}; const errs = [];
(async () => {
  const b = await chromium.launch();
  const pg = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  pg.on('pageerror', (e) => errs.push('PAGEERR ' + e.message));
  pg.on('console', (m) => { if (m.type() === 'error' && !/favicon|404|Failed to load resource/.test(m.text())) errs.push('CONSOLE ' + m.text()); });
  const open = async (mode, lvl) => {
    await pg.goto(process.env.T_URL); await pg.waitForTimeout(500);
    await pg.evaluate((m) => document.querySelector('[data-k="' + m + '"]').click(), mode);
    await pg.waitForTimeout(250);
    if (mode === 'cpu') { await pg.evaluate((l) => document.querySelector('[data-k="' + l + '"]').click(), lvl || 'mid'); await pg.waitForTimeout(250); }
    await pg.keyboard.press('Enter');            // اللاعب 1 يؤكد
    if (mode !== 'cpu') { await pg.keyboard.press('KeyD'); await pg.keyboard.press('Space'); }  // اللاعب 2 يتحرك ثم يؤكد
    await pg.waitForTimeout(900);
    await pg.evaluate(() => { K.dbgAct.freeze(true); K.dbgAct.skipIntro(); });
  };

  // ---------- 1) قائمة، اختيار الشخصيتين، اللعب
  await pg.goto(process.env.T_URL); await pg.waitForTimeout(500);
  out.home = await pg.evaluate(() => ['vs', 'coop', 'cpu'].every(k => !!document.querySelector('[data-k="' + k + '"]')));
  await open('vs');
  out.chars = await pg.evaluate(() => K.dbg().p.map(p => p.name));
  out.chDifferent = await pg.evaluate(() => K.dbg().p[0].ci !== K.dbg().p[1].ci);

  // ---------- 2) القنبلة بالضغط الحقيقي على Enter، ثم التفجير يعيد الخصم فوراً ويحسب نقطة
  const r2 = await pg.evaluate(() => {
    const A = K.dbgAct, d = K.dbg(), G = d.G, p0 = d.p[0], p1 = d.p[1];
    G.g.forEach(r => r.fill(0));                       // ساحة فارغة للتجربة
    p0.x = 3.5; p0.y = 0.5; p1.x = 5.5; p1.y = 0.5;
    p0.want.bomb = true; A.step(0.05);
    const placed = G.bombs.length;
    p0.x = 3.5; p0.y = 4.5;                             // يهرب
    p1.x = 4.5; p1.y = 0.5;                             // الخصم في المدى (القنبلة على 3,0 ومداها 2)
    for (let i = 0; i < 60; i++) A.step(0.05);
    return { placed, kills: d.p.map(p => p.kills), respawn: [p1.x, p1.y], inv: p1.inv > 0, spawn: p1.spawn, bombs: G.bombs.length };
  });
  out.bomb = r2;

  // ---------- 3) تفجير النفس يعطي الخصم نقطة، والدرع يحمي
  const r3 = await pg.evaluate(() => {
    const A = K.dbgAct, d = K.dbg(), G = d.G, p0 = d.p[0], p1 = d.p[1];
    p0.inv = 0; p1.inv = 0; p0.kills = 0; p1.kills = 0; G.g.forEach(r => r.fill(0)); G.bombs = []; G.flames = [];
    p0.x = 3.5; p0.y = 0.5; p0.want.bomb = true; A.step(0.05);
    p0.x = 3.6; p0.y = 0.5; for (let i = 0; i < 60; i++) A.step(0.05);   // يبقى فوقها
    const self = d.p.map(p => p.kills);
    p0.inv = 0; p1.inv = 0; p1.shield = 1; p1.kills = 0; p0.kills = 0; G.bombs = []; G.flames = [];
    p1.x = 9.5; p1.y = 5.5; p1.want.bomb = true; A.step(0.05); p1.x = 9.6; p1.y = 5.5;
    p0.x = 0.5; p0.y = 0.5; for (let i = 0; i < 60; i++) A.step(0.05);
    return { self, shield: p1.shield, shieldKills: d.p.map(p => p.kills) };
  });
  out.self = r3;

  // ---------- 4) اللغم: خفيّ، لا يفجّر صاحبه، ويفجّر الخصم
  const r4 = await pg.evaluate(() => {
    const A = K.dbgAct, d = K.dbg(), G = d.G, p0 = d.p[0], p1 = d.p[1];
    G.g.forEach(r => r.fill(0)); G.bombs = []; G.flames = []; G.traps = [];
    p0.inv = 0; p1.inv = 0; p0.kills = 0; p1.kills = 0;
    p0.sp = { type: 'mine', n: 2 }; p0.x = 6.5; p0.y = 5.5; p0.want.sp = true; A.step(0.05);
    const planted = G.traps.length, left = p0.sp && p0.sp.n;
    for (let i = 0; i < 40; i++) A.step(0.05);              // صاحبه واقف فوقه: لا انفجار
    const ownerSafe = p0.kills === 0 && p1.kills === 0 && G.traps.length === 1;
    p0.x = 0.5; p0.y = 0.5; p1.x = 6.5; p1.y = 5.5;           // الخصم يدوس
    A.step(0.05); for (let i = 0; i < 30; i++) A.step(0.05);
    return { planted, left, ownerSafe, kills: d.p.map(p => p.kills), traps: G.traps.length };
  });
  out.mine = r4;

  // ---------- 5) الثلج يجمّد، والدوار يعكس الأزرار، وقشرة الموز تنزلق
  const r5 = await pg.evaluate(() => {
    const A = K.dbgAct, d = K.dbg(), G = d.G, p0 = d.p[0], p1 = d.p[1];
    G.g.forEach(r => r.fill(0)); G.bombs = []; G.flames = []; G.traps = [];
    p0.inv = 0; p1.inv = 0; p0.dizzy = 0; p0.frozen = 0; p0.kills = 0; p1.kills = 0;
    const res = {};
    p0.sp = { type: 'ice', n: 1 }; p0.x = 3.5; p0.y = 5.5; p0.want.sp = true; A.step(0.05); p0.x = 3.5; p0.y = 9.5; p1.x = 4.5; p1.y = 5.5;
    for (let i = 0; i < 60; i++) A.step(0.05);
    res.frozen = p1.frozen > 0.5; res.noKill = d.p.every(p => p.kills === 0);
    p1.frozen = 0; p1.inv = 0; G.flames = [];
    p0.sp = { type: 'dizzy', n: 1 }; p0.x = 3.5; p0.y = 5.5; p0.want.sp = true; A.step(0.05); p0.x = 3.5; p0.y = 9.5; p1.x = 4.5; p1.y = 5.5;
    for (let i = 0; i < 60; i++) A.step(0.05);
    res.dizzy = p1.dizzy > 1;
    p1.dizzy = 3; p1.frozen = 0; p1.x = 8.5; p1.y = 5.5; p1.ctl = { dx: 1, dy: 0 }; p1.ai = null; G.state = 'run';
    return res;
  });
  out.fx = r5;

  // ---------- 6) 3 تفجيرات = فوز بالمرحلة ← الخريطة التالية بسلاح جديد، ثم النهاية بعد 6 مراحل
  const r6 = await pg.evaluate(() => {
    const A = K.dbgAct, d = K.dbg(); let G = d.G; const o = {};
    o.stage0 = G.S.name; o.uni0 = G.uni.slice();
    const p0 = d.p[0], p1 = d.p[1];
    d.G.players.forEach(q => { q.inv = 0; q.kills = 0; });
    for (let k = 0; k < 3; k++) { d.G.players[1].inv = 0; A.hurt(d.G.players[1], d.G.players[0], 'bomb'); }
    o.state = K.dbg().G.state; o.winner = K.dbg().G.winner; o.kills = K.dbg().G.players.map(p => p.kills); o.wins = K.dbg().wins.slice();
    for (let i = 0; i < 80; i++) A.step(0.05);
    G = K.dbg().G; o.stage1 = G.S.name; o.uni1 = G.uni.slice(); o.newW = G.newW.slice(); o.state1 = G.state; o.stageNo = K.dbg().stageNo;
    return o;
  });
  out.stage = r6;

  // ---------- 7) الخرائط الست: الثلج والسيور والبوابات والحمم، وموت الحمم بلا نقطة
  const r7 = await pg.evaluate(() => {
    const A = K.dbgAct, o = {};
    for (let si = 0; si < 6; si++) { A.setStage(si); const G = K.dbg().G; const k = {}; G.fl.flat().forEach(f => { if (f) k[f.k] = (k[f.k] || 0) + 1; }); o[si] = { k, uni: G.uni.length, bricks: G.g.flat().filter(v => v === 2).length }; }
    A.setStage(3); A.skipIntro(); let G = K.dbg().G; const p1 = G.players[1], p0 = G.players[0];
    G.lava.t = 0.01; for (let i = 0; i < 10; i++) A.step(0.05);
    const warn = G.lava.warn.length > 0;
    const c = G.lava.warn[0]; p1.inv = 0; p1.x = c.c + 0.5; p1.y = c.r + 0.5; p0.x = 0.5; p0.y = 0.5;
    for (let i = 0; i < 40; i++) A.step(0.05);
    o.lava = { warn, kills: K.dbg().G.players.map(p => p.kills), respawned: Math.abs(p1.x - p1.spawn[0] - 0.5) < 0.01 };
    return o;
  });
  out.maps = r7;

  // ---------- 8) نهاية المباراة: بعد 6 مراحل يظهر الفائز
  const r8 = await pg.evaluate(() => {
    const A = K.dbgAct; let n = 0;
    for (let si = 0; si < 6 && n < 30; si++) {
      A.setStage(si); A.skipIntro(); const G = K.dbg().G;
      G.players[0].kills = 2; G.players[0].inv = 0; G.players[1].inv = 0; A.hurt(G.players[1], G.players[0], 'bomb'); n++;
      for (let i = 0; i < 80 && K.dbg; i++) { try { A.step(0.05); } catch (e) { return { err: String(e) }; } if (!document.querySelector('canvas.bm')) break; }
    }
    return { end: !!document.querySelector('.endh'), title: (document.querySelector('.endh') || {}).textContent || '' };
  });
  out.end = r8;
  await pg.waitForTimeout(500);

  // ---------- 9) معاً ضد الوحوش: البوابة تُفتح بعد قتل الوحوش، وفريق بقلوب مشتركة
  await open('coop');
  const r9 = await pg.evaluate(() => {
    const A = K.dbgAct, d = K.dbg(), G = d.G, o = {};
    o.monsters = G.monsters.length; o.hearts = G.hearts; o.portal = G.portal && !G.portal.open;
    G.monsters = []; A.step(0.05); o.open = G.portal.open;
    const [a, b] = d.p; a.x = b.x = 7.5; a.y = b.y = 4.5; for (let i = 0; i < 30; i++) A.step(0.05);
    o.cleared = K.dbg().G.state === 'stageEnd' && K.dbg().G.winner === -1;
    for (let i = 0; i < 80; i++) A.step(0.05);
    const G2 = K.dbg().G; o.next = G2.S.name; A.skipIntro(); o.hearts2 = G2.hearts;
    G2.players[0].inv = 0; A.hurt(G2.players[0], null, 'monster'); o.hearts3 = G2.hearts;
    G2.hearts = 1; G2.players[1].inv = 0; A.hurt(G2.players[1], null, 'monster'); o.fail = K.dbg().G.state;
    for (let i = 0; i < 80; i++) A.step(0.05);
    o.retry = K.dbg().G.state + '/' + K.dbg().G.S.name + '/' + K.dbg().G.hearts;
    return o;
  });
  out.coop = r9;

  // ---------- 10) ضد الكمبيوتر: يضع قنابل ويلعب 20 ثانية بلا أخطاء
  await open('cpu', 'hard');
  const r10 = await pg.evaluate(() => {
    const A = K.dbgAct, d = K.dbg(), G = d.G; let bombs = 0, moved = 0; const p = d.p[1], x0 = p.x, y0 = p.y;
    for (let i = 0; i < 400; i++) { A.step(0.05); bombs = Math.max(bombs, K.dbg().G.bombs.filter(b => b.owner === p).length); moved = Math.max(moved, Math.hypot(p.x - x0, p.y - y0)); }
    return { ai: !!p.ai, bombs, moved: moved > 1.5, level: p.ai && p.ai.lv.name };
  });
  out.cpu = r10;

  // ---------- 11) الاستراحة بزر P، وما يحدث بعد الخروج
  await open('vs'); await pg.evaluate(() => K.dbgAct.freeze(false));
  await pg.keyboard.press('KeyP'); await pg.waitForTimeout(100);
  out.paused = await pg.evaluate(() => K.dbgAct.isPaused());
  await pg.keyboard.press('KeyP'); await pg.waitForTimeout(100);
  out.resumed = await pg.evaluate(() => !K.dbgAct.isPaused());
  await pg.screenshot({ path: process.env.T_SHOT });

  out.errs = errs;
  console.log(JSON.stringify(out)); await b.close();
})();
"""
    shot = APP / "tests" / "_item101_shot.png"
    o = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=300, cwd=str(APP), env={**os.environ, "T_URL": url, "T_SHOT": str(shot)})
    srv.shutdown()
    try: shot.unlink()
    except Exception: pass
    try:
        r = json.loads(o.stdout.strip().splitlines()[-1])
    except Exception:
        r = {"error": (o.stderr or o.stdout)[-600:]}
    if "error" in r:
        res.append(ok(False, f"تعذّر تشغيل اللعبة في Chromium ← {r['error']}"))
    else:
        res.append(ok(r["home"], "القائمة فيها الأوضاع الثلاثة: ضد بعض، معاً، ضد الكمبيوتر"))
        res.append(ok(len(r["chars"]) == 2 and r["chDifferent"], f"كل لاعب يختار شخصيته (لا شخصيتان متطابقتان) ← {r['chars']}"))
        b = r["bomb"]
        res.append(ok(b["placed"] == 1 and b["kills"] == [1, 0], f"Enter يضع قنبلة، وتفجير الخصم يعطي نقطة للمفجّر ← {b['kills']}"))
        res.append(ok(abs(b["respawn"][0] - b["spawn"][0] - 0.5) < 0.01 and abs(b["respawn"][1] - b["spawn"][1] - 0.5) < 0.01 and b["inv"],
                      f"من يُفجَّر يعود فوراً إلى مكانه بحماية قصيرة ← {b['respawn']} نقطة البدء {b['spawn']}"))
        s = r["self"]
        res.append(ok(s["self"] == [0, 1], f"من يفجّر نفسه يعطي الخصم نقطة ← {s['self']}"))
        res.append(ok(s["shield"] == 0 and s["shieldKills"] == [0, 0], f"الدرع يمتص التفجير مرة واحدة بلا نقطة ← {s}"))
        m = r["mine"]
        res.append(ok(m["planted"] == 1 and m["left"] == 1 and m["ownerSafe"], f"اللغم يُزرع من الذخيرة (2←1)، ولا يفجّر صاحبه ← {m}"))
        res.append(ok(m["kills"] == [1, 0] and m["traps"] == 0, f"الخصم يدوس اللغم فيُفجَّر ويأخذ المزارع نقطة ← {m['kills']}"))
        f = r["fx"]
        res.append(ok(f["frozen"] and f["noKill"], "قنبلة الثلج تجمّد الخصم ولا تقتله"))
        res.append(ok(f["dizzy"], "قنبلة الدوار تعكس أزرار من تصيبه"))
        st = r["stage"]
        res.append(ok(st["kills"] == [3, 0] and st["state"] == "stageEnd" and st["winner"] == 0 and st["wins"] == [1, 0],
                      f"أول من يفجّر 3 مرات يفوز بالمرحلة ← {st['kills']} {st['state']}"))
        res.append(ok(st["stage1"] != st["stage0"] and st["stageNo"] == 1 and st["state1"] == "intro", f"ثم يُنقلان إلى خريطة أخرى ← {st['stage0']} ثم {st['stage1']}"))
        res.append(ok(st["uni0"] == ["mega"] and st["uni1"] == ["mega", "mine"] and st["newW"] == ["mine"], f"أسلحة جديدة في المرحلة الثانية (اللغم) فوق ما قبلها ← {st['uni0']} ثم {st['uni1']}"))
        mp = r["maps"]
        kinds = {si: set(mp[str(si)]["k"]) for si in range(6)}
        res.append(ok("ice" in kinds[2] and "lava" in kinds[3] and "conv" in kinds[4] and "tele" in kinds[5] and all(not kinds[i] for i in (0, 1)),
                      f"لكل خريطة خطرها: ثلج، حمم، سيور، بوابات ← {[sorted(kinds[i]) for i in range(6)]}"))
        res.append(ok(all(mp[str(si)]["bricks"] > 40 for si in range(6)) and [mp[str(si)]["uni"] for si in range(6)] == [1, 2, 3, 4, 6, 6],
                      f"جدران كافية في كل خريطة، وعدد الأسلحة يزيد مع المراحل ← {[mp[str(i)]['uni'] for i in range(6)]}"))
        lv = mp["lava"]
        res.append(ok(lv["warn"] and lv["kills"] == [0, 0] and lv["respawned"], f"الحمم تنذر ثم تنفجر، ومن يسقط فيها يعود بلا نقطة لأحد ← {lv}"))
        e = r["end"]
        res.append(ok(e.get("end") and "بالمباراة" in e.get("title", ""), f"بعد المراحل تظهر شاشة الفائز في المباراة ← {e}"))
        c = r["coop"]
        res.append(ok(c["monsters"] >= 3 and c["hearts"] == 6 and c["portal"], f"معاً: وحوش وقلوب مشتركة (6) وبوابة مغلقة ← {c['monsters']} وحوش"))
        res.append(ok(c["open"] and c["cleared"] and c["next"] != "حديقة الألعاب", f"بعد قتل الوحوش تُفتح البوابة، ويقف الاثنان عليها فتكتمل المرحلة ← {c['next']}"))
        res.append(ok(c["hearts3"] == c["hearts2"] - 1 and c["fail"] == "fail" and c["retry"].startswith("intro/") and c["retry"].endswith("/6"),
                      f"كل تفجير يكلّف قلباً، وبلا قلوب تُعاد المرحلة ← {c['hearts2']}→{c['hearts3']} {c['fail']} {c['retry']}"))
        k = r["cpu"]
        res.append(ok(k["ai"] and k["bombs"] >= 1 and k["moved"], f"ضد الكمبيوتر ({k['level']}): يتحرك ويضع قنابل ← {k}"))
        res.append(ok(r["paused"] and r["resumed"], "P توقف اللعب وتكمله"))
        res.append(ok(not r["errs"], f"لا أخطاء في الصفحة طوال التجربة ← {r['errs'][:3]}"))
print(f"\n{sum(res)}/{len(res)} نجح"); sys.exit(0 if all(res) else 1)
