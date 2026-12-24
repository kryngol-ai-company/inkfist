/* Drawing, input and menus. Reads the match from Sim and changes it only through Sim.command(). */
(function () {
  'use strict';
  const S = window.Sim, T = window.THREE, $ = id => document.getElementById(id);
  const ME = 0, GAP = 2;
  const wx = (s, x) => s === 0 ? x - S.FIELD.w - GAP / 2 : S.FIELD.w + GAP / 2 - x;   // field -> world
  const wz = z => z - S.FIELD.d / 2;

  // ---------- scene ----------
  const renderer = new T.WebGLRenderer({ canvas: $('view'), antialias: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene(); scene.background = new T.Color(0x1d6a73);
  const camera = new T.PerspectiveCamera(26, 1, 1, 200);
  scene.add(new T.HemisphereLight(0xffffff, 0x55745a, 1.9));
  const sun = new T.DirectionalLight(0xfff1cf, 2.4);
  sun.position.set(-9, 22, 8); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 13, bottom: -13, near: 1, far: 50 });
  sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; scene.add(sun);

  const mats = {}, mat = c => mats[c] || (mats[c] = new T.MeshLambertMaterial({ color: c }));
  const ball = new T.SphereGeometry(1, 20, 14), box = new T.BoxGeometry(1, 1, 1), disc = new T.CylinderGeometry(1, 1, 1, 28);
  function mesh(geo, color, sx, sy, sz, x, y, z, parent) {
    const m = new T.Mesh(geo, mat(color)); m.scale.set(sx, sy, sz); m.position.set(x || 0, y || 0, z || 0);
    m.castShadow = m.receiveShadow = true; (parent || scene).add(m); return m;
  }

  function groundTexture() {
    const c = document.createElement('canvas'), k = 80; c.width = S.FIELD.w * k; c.height = S.FIELD.d * k;
    const g = c.getContext('2d'); g.fillStyle = '#67b04a'; g.fillRect(0, 0, c.width, c.height);
    g.fillStyle = '#70ba51'; for (let x = 0; x < S.FIELD.w; x += 2) g.fillRect(x * k, 0, k, c.height);
    g.lineJoin = 'round';
    for (const [w, col] of [[S.PATH_HALF * 2 + .3, '#4b8737'], [S.PATH_HALF * 2, '#dcb877'], [S.PATH_HALF * 1.2, '#e6c88c']]) {
      g.strokeStyle = col; g.lineWidth = w * k; g.beginPath(); S.PATH.pts.forEach((p, i) => g[i ? 'lineTo' : 'moveTo'](p[0] * k, p[1] * k)); g.stroke();
    }
    return c;
  }
  const groundCanvas = groundTexture();
  for (const s of [0, 1]) {
    const tex = new T.CanvasTexture(groundCanvas); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8;
    if (s) { tex.wrapS = T.RepeatWrapping; tex.repeat.x = -1; }
    const mid = wx(s, S.FIELD.w / 2);
    mesh(box, 0x8a6137, S.FIELD.w, 1.2, S.FIELD.d, mid, -.62, 0);
    const top = new T.Mesh(new T.PlaneGeometry(S.FIELD.w, S.FIELD.d), new T.MeshLambertMaterial({ map: tex }));
    top.rotation.x = -Math.PI / 2; top.position.set(mid, 0, 0); top.receiveShadow = true; scene.add(top);
    // hole the bugs come out of, eggs they are after
    mesh(ball, 0x4a3020, 1.05, .9, .6, wx(s, 10.7), 0, wz(.1));
    for (const [x, z] of [[-.45, 0], [.45, 0], [0, -.4], [0, .35], [-.8, -.35], [.8, -.35]]) {
      mesh(ball, s ? 0xffc2ae : 0xd8f5c9, .36, .36, .36, wx(s, 4) + x, .3, wz(12) + z);
      mesh(ball, 0x1d3a2c, .15, .15, .15, wx(s, 4) + x, .55, wz(12) + z + .12);
    }
  }
  for (const [x, z, r] of [[-15.5, 4, 1], [15.6, -2, 1.1], [0, -4.5, .7], [0, 1, .6], [0, 5, .75], [-15.6, -4, .8], [15.5, 5, .7]]) mesh(disc, 0x3f9a4b, r, .1, r, x, -1.05, z);

  // ---------- placeholder frogs and bugs ----------
  function frogModel(type) {
    const g = new T.Group(), c = S.FROGS[type].color, fat = type === 'toad' ? 1.2 : 1;
    mesh(disc, 0x2f7f3c, .62, .1, .62, 0, .05, 0, g);
    const b = new T.Group(); g.add(b); g.userData.body = b;
    mesh(ball, c, .46 * fat, .38, .46, 0, .42, 0, b);
    for (const i of [-1, 1]) {
      mesh(ball, c, .2, .14, .28, i * .42 * fat, .2, .12, b);
      mesh(ball, 0xffffff, .16, .16, .16, i * .23, .8, .16, b);
      mesh(ball, 0x14211a, .085, .085, .085, i * .23, .86, .28, b);
    }
    if (type === 'tongue') mesh(ball, 0xff6f91, .22, .07, .1, 0, .45, .42, b);
    if (type === 'dart') { const t = mesh(disc, 0xffc928, .09, .6, .09, 0, .5, .6, b); t.rotation.x = Math.PI / 2; }
    if (type === 'toad') mesh(disc, 0x5c3b1e, .24, .3, .24, 0, .82, -.22, b);
    if (type === 'ice') for (const i of [-1, 0, 1]) mesh(box, 0xffffff, .13, .4, .13, i * .2, .82, -.25, b).rotation.z = -i * .4;
    return g;
  }
  function bugModel(type) {
    const g = new T.Group(), d = S.BUGS[type], r = d.size;
    const dark = type === 'beetle' ? 0xff8a3c : 0x1c2027;
    if (type === 'snail') {
      mesh(ball, 0xe9d3a4, r * .5, r * .3, r * 1.15, 0, r * .3, 0, g); mesh(ball, d.color, r * .62, r * .75, r * .75, 0, r * .85, -r * .15, g);
    } else {
      mesh(ball, d.color, r * .82, r * .72, r, 0, r * .75, 0, g);
      mesh(ball, dark, r * .5, r * .48, r * .45, 0, r * .7, r * .95, g);
      mesh(box, dark, r * .1, r * .1, r * 1.6, 0, r * 1.43, -r * .05, g);
    }
    for (const i of [-1, 1]) mesh(ball, 0xffffff, r * .2, r * .2, r * .2, i * r * .28, r * (type === 'snail' ? .75 : 1), r * 1.15, g);
    if (type === 'wasp') for (const i of [-1, 1]) mesh(ball, 0xe8fbff, r * .7, r * .08, r * .35, i * r * .8, r * 1.4, -r * .1, g);
    if (type === 'beetle') mesh(box, dark, r * .2, r * .9, r * .2, 0, r * 1.25, r * 1.3, g).rotation.x = .5;
    return g;
  }

  // ---------- match state ----------
  let game = null, bots = [], skill = 'easy', running = false, playing = false, clock = 0, last = 0;
  let placing = null, pointer = null, selected = null;
  const actors = new Map(), pool = {}, fx = [];

  function start(level) {
    clearScene(); game = S.createGame(); playing = !!level; skill = level || skill; running = true; clock = 0;
    bots = [playing ? null : S.createBot('normal'), S.createBot(level || 'normal')];
    placing = selected = null;
    $('hud').hidden = !playing; $('menu').hidden = playing; $('paused').hidden = $('end').hidden = true;
    fit(); if (playing) { updateHud(); hint('Pick a frog below, then place it on your side (left)', 5); }
  }
  function clearScene() {
    for (const a of actors.values()) scene.remove(a.obj); actors.clear();
    for (const f of fx) scene.remove(f.obj); fx.length = 0;
  }
  function release(id, a) { scene.remove(a.obj); if (a.kind) (pool[a.kind] = pool[a.kind] || []).push(a.obj); actors.delete(id); }
  function actor(id, kind, make) {
    let a = actors.get(id);
    if (!a) { const p = pool[kind]; a = { obj: p && p.length ? p.pop() : make(), kind, kick: 0 }; scene.add(a.obj); actors.set(id, a); }
    a.seen = true; return a;
  }

  function draw(dt, ahead) {
    for (const a of actors.values()) a.seen = false;
    for (let s = 0; s < 2; s++) {
      const p = game.sides[s];
      for (const f of p.frogs) {
        const a = actor(f.id, 'frog-' + f.type, () => frogModel(f.type)), k = 1 + f.level * .1;
        a.obj.position.set(wx(s, f.x), 0, wz(f.z)); a.obj.scale.setScalar(k);
        a.kick = Math.max(0, a.kick - dt * 5);
        const b = a.obj.userData.body; b.scale.set(1 + a.kick * .18, 1 - a.kick * .25, 1 + a.kick * .18); b.rotation.y = a.face || 0;
      }
      for (const b of p.bugs) {
        const a = actor(b.id, 'bug-' + b.type, () => bugModel(b.type)), v = b.speed * (b.slowT > 0 ? b.slow : 1);
        const d = b.d + v * ahead, q = S.pathAt(d), n = S.pathAt(d + .15), x = wx(s, q[0]), z = wz(q[1]);
        a.obj.position.set(x, (b.type === 'wasp' ? .35 : 0) + Math.abs(Math.sin(d * 5)) * .07, z);
        if (d + .15 < S.PATH.length && d > 0) a.obj.rotation.y = Math.atan2(wx(s, n[0]) - x, wz(n[1]) - z);
        a.obj.visible = b.d > .5;
      }
      for (const q of p.shots) {
        const mud = q.kind === 'mud';
        const a = actor(q.id, q.kind, () => { const g = new T.Group(); mud ? mesh(ball, 0x6b4423, .26, .26, .26, 0, 0, 0, g) : mesh(ball, 0xffe14d, .09, .09, .3, 0, 0, 0, g); return g; });
        a.obj.position.set(wx(s, q.x), mud ? .7 + Math.sin(Math.min(1, q.t / q.T) * Math.PI) * 1.8 : .55, wz(q.z));
        if (!mud) a.obj.rotation.y = Math.atan2(s ? -q.vx : q.vx, q.vz);
      }
    }
    for (const [id, a] of actors) if (!a.seen) release(id, a);
    for (let i = fx.length - 1; i >= 0; i--) { const f = fx[i]; f.t += dt; if (f.t >= f.life) { scene.remove(f.obj); if (f.own) f.own.dispose(); fx.splice(i, 1); } else f.run(f.t / f.life, f.obj); }
  }

  const ringGeo = new T.RingGeometry(.82, 1, 40).rotateX(-Math.PI / 2), areaGeo = new T.CircleGeometry(1, 48).rotateX(-Math.PI / 2);
  function ring(x, z, r, color, life) {
    const m = new T.MeshBasicMaterial({ color, transparent: true, depthWrite: false }), o = new T.Mesh(ringGeo, m);
    o.position.set(x, .12, z); scene.add(o); fx.push({ obj: o, own: m, t: 0, life, run: k => { o.scale.setScalar(.01 + r * Math.sqrt(k)); m.opacity = 1 - k; } });
  }
  function handle(ev) {
    const x = wx(ev.s, ev.x), z = wz(ev.z);
    if (ev.e === 'fire') {
      const a = actors.get(ev.id), tx = wx(ev.s, ev.tx), tz = wz(ev.tz);
      if (a) { a.kick = 1; a.face = Math.atan2(tx - x, tz - z); }
      if (ev.type === 'tongue') {
        const g = new T.Group(), len = Math.hypot(tx - x, tz - z); g.position.set(x, .5, z); g.rotation.y = Math.atan2(tx - x, tz - z);
        mesh(box, 0xff6f91, .13, .1, 1, 0, 0, .5, g); scene.add(g);
        fx.push({ obj: g, t: 0, life: .16, run: k => { g.scale.z = Math.max(.01, len * Math.sin(k * Math.PI)); } }); g.scale.z = .01;
      }
      if (ev.type === 'ice') ring(x, z, 2.4, 0xd6f8ff, .4);
    } else if (ev.e === 'pop') {
      if (fx.length > 150) return;
      for (let i = 0; i < (ev.big ? 9 : 3); i++) {
        const o = mesh(ball, ev.color, .13, .13, .13, x, .5, z), a = Math.random() * 6.3, v = .5 + Math.random() * (ev.big ? 1.6 : .8);
        fx.push({ obj: o, t: 0, life: .35, run: k => { o.position.set(x + Math.cos(a) * v * k, .5 + Math.sin(k * Math.PI) * .6, z + Math.sin(a) * v * k); o.scale.setScalar(.14 * (1 - k)); } });
      }
    } else if (ev.e === 'boom') ring(x, z, ev.r, 0x6b4423, .3);
    else if (ev.e === 'leak') ring(wx(ev.s, 4), wz(12), 1.7, 0xff4b3a, .45);
    else if (ev.e === 'round' && playing) { const d = S.SENDS.find(q => q.round === ev.n && ev.n > 1); if (d) hint(d.name + ' unlocked: you can send them now', 3); }
    else if (ev.e === 'end') finish();
  }
  function finish() {
    if (!playing) { start(null); return; }
    running = false; stopPlacing(); select(null); $('paused').hidden = true;
    const [a, b] = game.sides, m = Math.floor(game.t / 60), s = String(Math.floor(game.t % 60)).padStart(2, '0');
    $('result').textContent = game.winner === ME ? 'You win' : game.winner === -1 ? 'Draw' : 'You lose';
    $('stats').textContent = `Round ${game.round}, ${m}:${s}. You popped ${a.popped} and sent ${a.sent}. The bot popped ${b.popped} and sent ${b.sent}.`;
    $('end').hidden = false;
  }

  // ---------- camera: keep both fields inside the space the panels leave free ----------
  function fit() {
    const W = innerWidth, H = innerHeight; renderer.setSize(W, H, false); camera.aspect = W / H; camera.clearViewOffset();
    const top = playing ? document.querySelector('header').offsetHeight : 0, bottom = playing ? document.querySelector('footer').offsetHeight : 0;
    const w = W - 16, h = H - top - bottom - 12, tilt = 58 * Math.PI / 180, v = new T.Vector3();
    let lo = 0, hi = 0;
    for (let dist = 24; dist < 160; dist += .5) {
      camera.position.set(0, Math.sin(tilt) * dist, Math.cos(tilt) * dist); camera.lookAt(0, 0, 0); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
      let mx = 0; lo = 9; hi = -9;
      for (const x of [-14.2, 14.2]) for (const [y, z] of [[1, -6.4], [-.8, 6.4]]) { v.set(x, y, z).project(camera); mx = Math.max(mx, Math.abs(v.x)); lo = Math.min(lo, v.y); hi = Math.max(hi, v.y); }
      if (mx * W <= w && (hi - lo) / 2 * H <= h) break;
    }
    const mid = H / 2 - (lo + hi) / 2 * H / 2;                       // where the fields sit now, in pixels
    camera.setViewOffset(W, H, 0, mid - (top + (H - top - bottom) / 2), W, H);
    placePanel();
  }
  addEventListener('resize', fit);

  // ---------- buying, placing, selecting ----------
  const ghost = new T.Group(); ghost.visible = false; scene.add(ghost);
  const rangeMat = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .3, depthWrite: false });
  const range = new T.Mesh(areaGeo, rangeMat); range.position.y = .06; range.visible = false; scene.add(range);
  const ray = new T.Raycaster(), floor = new T.Plane(new T.Vector3(0, 1, 0), 0), hitPoint = new T.Vector3();
  function toField(e) {
    ray.setFromCamera(new T.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), camera);
    return ray.ray.intersectPlane(floor, hitPoint) ? { x: hitPoint.x + S.FIELD.w + GAP / 2, z: hitPoint.z + S.FIELD.d / 2 } : null;
  }
  function beginPlacing(type) {
    select(null); placing = type; ghost.clear(); ghost.add(frogModel(type)); ghost.visible = false; pointer = null; updateHud();
  }
  function stopPlacing() { placing = null; ghost.visible = false; range.visible = false; if (playing) updateHud(); }
  function moveGhost(e) {
    pointer = toField(e); if (!pointer) return;
    ghost.visible = range.visible = pointer.x < S.FIELD.w + 1;
    ghost.position.set(wx(ME, pointer.x), 0, wz(pointer.z)); range.position.set(ghost.position.x, .06, ghost.position.z);
    range.scale.setScalar(S.FROGS[placing].levels[0].range);
    rangeMat.color.set(S.canPlace(game, ME, pointer.x, pointer.z) ? 0xffffff : 0xff3b2f);
  }
  function drop(e) {
    const p = toField(e), type = placing; if (!p) return;
    if (S.command(game, ME, { do: 'place', type, x: p.x, z: p.z })) stopPlacing();
    else hint(game.sides[ME].cash < S.FROGS[type].levels[0].cost ? 'Not enough cash' : p.x > S.FIELD.w ? 'Your side is on the left' : 'No room there', 1.5);
  }
  const live = () => playing && running;
  let dragStart = null;
  addEventListener('pointermove', e => { if (live() && placing) moveGhost(e); });
  addEventListener('pointerup', e => {                                // drag a card straight onto the field
    if (live() && placing && dragStart && Math.hypot(e.clientX - dragStart[0], e.clientY - dragStart[1]) > 30) {
      if (e.clientY < document.querySelector('footer').getBoundingClientRect().top) drop(e); else stopPlacing();
    }
    dragStart = null;
  });
  addEventListener('pointercancel', () => { dragStart = null; if (placing) stopPlacing(); });
  $('view').addEventListener('pointerdown', e => {
    if (!live()) return;
    if (e.button === 2) { stopPlacing(); return; }
    if (placing) { moveGhost(e); drop(e); return; }
    const p = toField(e); if (!p) return;
    const f = game.sides[ME].frogs.map(f => [f, Math.hypot(f.x - p.x, f.z - p.z - .25)]).filter(q => q[1] < 1).sort((a, b) => a[1] - b[1])[0];
    select(f ? f[0].id : null);
  });
  $('view').addEventListener('contextmenu', e => e.preventDefault());

  const chosen = () => selected && game.sides[ME].frogs.find(f => f.id === selected);
  function select(id) { selected = id; range.visible = false; $('frogPanel').hidden = !id; if (id) { buildPanel(); placePanel(); } }
  function buildPanel() {
    const f = chosen(); if (!f) return select(null);
    const def = S.FROGS[f.type], next = def.levels[f.level + 1];
    $('frogPanel').innerHTML = `<b>${def.name}</b><p>Level ${f.level + 1} of ${def.levels.length}</p>` +
      (next ? `<button data-a="upgrade">${next.name}: $${next.cost}</button>` : '<p>Fully upgraded</p>') +
      `<button class="sell" data-a="sell">Sell for $${Math.floor(f.spent * .7)}</button>`;
    range.visible = true; rangeMat.color.set(0xffffff); range.position.set(wx(ME, f.x), .06, wz(f.z)); range.scale.setScalar(f.st.range);
    updateHud();
  }
  function placePanel() {
    const f = selected && chosen(); if (!f) return;
    const v = new T.Vector3(wx(ME, f.x), .5, wz(f.z)); camera.updateMatrixWorld(); v.project(camera);
    const el = $('frogPanel'), x = (v.x + 1) / 2 * innerWidth, y = (1 - v.y) / 2 * innerHeight, head = document.querySelector('header').offsetHeight, foot = document.querySelector('footer').offsetHeight;
    el.style.left = Math.min(innerWidth - el.offsetWidth - 8, x + 45) + 'px';
    el.style.top = Math.max(head + 8, Math.min(innerHeight - foot - el.offsetHeight - 8, y - el.offsetHeight / 2)) + 'px';
  }
  $('frogPanel').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || !live()) return;
    if (S.command(game, ME, { do: b.dataset.a, frog: selected })) { if (b.dataset.a === 'sell') select(null); else buildPanel(); updateHud(); }
    else hint('Not enough cash', 1.5);
  });

  // ---------- panels ----------
  const hex = c => '#' + c.toString(16).padStart(6, '0');
  const frogCards = Object.entries(S.FROGS).map(([type, d], i) => {
    const b = document.createElement('button'); b.className = 'card'; b.title = `${d.info} (key ${i + 1})`;
    b.innerHTML = `<i class="dot" style="background:${hex(d.color)}"></i><span>${d.name}</span><span class="cost">$${d.levels[0].cost}</span><small class="info">${d.info.split(',')[0]}</small>`;
    const pick = () => { if (!live()) return; if (placing === type) stopPlacing(); else if (game.sides[ME].cash < d.levels[0].cost) hint('Not enough cash', 1.5); else beginPlacing(type); };
    b.addEventListener('pointerdown', e => { if (e.button) return; if (b.hasPointerCapture(e.pointerId)) b.releasePointerCapture(e.pointerId); dragStart = [e.clientX, e.clientY]; pick(); });
    b.addEventListener('click', e => { if (e.detail === 0) pick(); });     // keyboard press
    $('frogs').append(b); return { b, type, cost: d.levels[0].cost, pick };
  });
  const sendCards = S.SENDS.map(d => {
    const b = document.createElement('button'); b.className = 'card';
    b.innerHTML = `<i class="dot" style="background:${hex(S.BUGS[d.id].color)}"></i><span>${d.name}${d.count > 1 ? ' x' + d.count : ''}</span><span class="cost">$${d.cost}</span><small></small>`;
    b.addEventListener('click', () => {
      if (!live()) return; const me = game.sides[ME];
      if (S.command(game, ME, { do: 'send', id: d.id })) updateHud();
      else hint(game.round < d.round ? `${d.name} unlock in round ${d.round}` : me.sends.length >= S.MAX_QUEUE ? 'Send queue is full' : 'Not enough cash', 1.5);
    });
    $('sends').append(b); return { b, d, note: b.lastChild };
  });
  const text = (el, t) => { if (el.textContent !== t) el.textContent = t; };
  function updateHud() {
    if (!game || !playing) return; const me = game.sides[ME];
    for (const s of [0, 1]) { text($('lives' + s), game.sides[s].lives + ' eggs'); $('bar' + s).style.width = game.sides[s].lives / S.START_LIVES * 100 + '%'; }
    text($('round'), game.round ? 'Round ' + game.round : 'Get ready'); text($('next'), 'Next round in ' + Math.ceil(game.roundT) + 's');
    text($('cash'), '$' + Math.floor(me.cash)); text($('income'), `+$${me.income} in ${Math.ceil(game.payT)}s`);
    for (const c of frogCards) { c.b.classList.toggle('off', me.cash < c.cost); c.b.classList.toggle('on', placing === c.type); }
    for (const c of sendCards) { const locked = game.round < c.d.round; c.b.classList.toggle('off', locked || me.cash < c.d.cost || me.sends.length >= S.MAX_QUEUE); text(c.note, locked ? 'Round ' + c.d.round : c.d.income ? `+$${c.d.income} income` : 'No income'); }
    const f = chosen(), up = $('frogPanel').querySelector('[data-a=upgrade]'); if (f && up) up.classList.toggle('off', me.cash < S.FROGS[f.type].levels[f.level + 1].cost);
  }
  let hintT = 0;
  function hint(t, sec) { text($('hint'), t); $('hint').classList.add('on'); clearTimeout(hintT); hintT = setTimeout(() => $('hint').classList.remove('on'), sec * 1000); }

  function pause(on) { if (!playing || game.winner !== null) return; running = !on; $('paused').hidden = !on; if (on) stopPlacing(); if (selected) buildPanel(); }
  $('pause').onclick = () => pause(true); $('resume').onclick = () => pause(false);
  $('quit').onclick = $('toMenu').onclick = () => { select(null); start(null); };
  $('again').onclick = () => { select(null); start(skill); };
  document.querySelectorAll('[data-play]').forEach(b => b.onclick = () => start(b.dataset.play));
  addEventListener('keydown', e => {
    if (!playing) return;
    if (e.key === 'Escape') { if (placing) stopPlacing(); else if (selected) select(null); else pause(running); }
    else if (live() && frogCards[+e.key - 1]) frogCards[+e.key - 1].pick();
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(true); });

  // ---------- main loop ----------
  let hudT = 0;
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(.1, (now - last) / 1000 || 0); last = now;
    if (running) {
      clock += dt;
      while (clock >= S.DT && running) {
        clock -= S.DT; bots.forEach((b, s) => b && b(game, s)); S.step(game);
        const evs = game.events; game.events = []; evs.forEach(handle);
      }
      draw(dt, running ? clock : 0);
      if ((hudT += dt) > .1) { hudT = 0; updateHud(); }
    }
    renderer.render(scene, camera);
  }
  start(null); requestAnimationFrame(frame);
  window.__game = { get state() { return game; }, screen(x, z) { const v = new T.Vector3(wx(ME, x), 0, wz(z)).project(camera); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; } };
})();
