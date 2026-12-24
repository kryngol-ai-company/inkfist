/* The heroes: HeroArt.parts(type, look, team) is the sculpted model in moving pieces (like FrogArt.parts, plus a sword and
   a shield arm around HeroArt.PIVOT), HeroArt.portrait / whole / icon are the drawn pictures. look() turns a level into one
   of four looks: new, level 3, level 10, level 20. */
(function () {
  'use strict';
  const T = window.THREE, { egg, limb, blend, skin, put, mark, once, wear, slice, torso, skull, eyes, capShape, LO, HI } = window.FrogArt.tools;
  const PIVOT = Object.assign({ sword: [-.42, .42, .08], shield: [.42, .4, .12] }, window.FrogArt.PIVOT), look = level => level >= 20 ? 3 : level >= 10 ? 2 : level >= 3 ? 1 : 0;
  const box = new T.BoxGeometry(1, 1, 1), ball = new T.SphereGeometry(1, 14, 10), up = new T.Vector3(0, 1, 0);

  // ---------- Sir Croaks, the knight ----------
  const STEEL = [{ iron: 0x9fb0c0, rim: 0x3a4653, trim: 0x74869a, cloth: 0x2f6fd8, blade: 0xe6eef6 }, { iron: 0xaebfd2, rim: 0x2c3850, trim: 0xffc12e, cloth: 0x2f6fd8, blade: 0xf2f7fb },
    { iron: 0x8fa9d6, rim: 0x1f2c5c, trim: 0xffb81f, cloth: 0x2459d6, blade: 0xffffff }, { iron: 0xffcf3f, rim: 0x7a4a06, trim: 0xffffff, cloth: 0xd8232f, blade: 0xa8f4ff }];
  // a flat shape pushed out into a plate with a thickness, its face towards +z
  const plate = (pts, deep) => { const h = new T.Shape(pts.map(q => new T.Vector2(...q))); return new T.ExtrudeGeometry(h, { depth: deep, bevelEnabled: true, bevelThickness: .025, bevelSize: .025, bevelSegments: 1 }); };
  const heater = k => { const p = []; for (const e of [1, -1]) { const side = [[0, .4], [.34, .43], [.38, .1], [.27, -.22], [0, -.46]].map(([x, y]) => [x * k * e, y * k]); p.push(...(e > 0 ? side : side.reverse().slice(1, -1))); } return p; };
  function croaks(n, team) {
    const base = window.FrogArt.parts([0, 0, 0], team), { body, head } = base, c = STEEL[n], sword = new T.Group(), shield = new T.Group();
    const [chest, , legL, armL, fistL, , legR, armR, fistR] = body.children.slice(), skinOf = legL.material.color.getHex(), hand = fistL.material.color.getHex();
    for (const m of [armL, fistL, armR, fistR]) body.remove(m);
    const paint = (m, col) => { m.material = new T.MeshBasicMaterial({ color: col }); }; paint(chest, c.iron); if (n > 1) for (const m of [legL, legR]) paint(m, c.iron);
    // breastplate edge, belt and shoulders
    put(body, once('k-belt', () => skin((x, y, z) => Math.max(torso(x, y, z) - .045, Math.abs(y - .2) - .055), [-.6, 0, -.8], [.6, .4, .5], .06)), n ? c.trim : 0x6b3a1c);
    for (const e of [-1, 1]) { put(body, ball, c.iron, { s: [n > 1 ? .24 : .19, n > 1 ? .19 : .15, n > 1 ? .25 : .2], p: [e * .46, .44, -.02] }); if (n) put(body, ball, c.trim, { s: [.075, .06, .075], p: [e * .54, .56, .0], flat: true }); }
    // cape, longer with every look
    const long = [.0, .16, .3, .42][n]; put(body, once('k-cape' + n, () => skin(blend(.3, limb([-.2, .46, -.42], [-.3 - long * .4, .16, -.62 - long], .14, .15), limb([.2, .46, -.42], [.3 + long * .4, .16, -.62 - long], .14, .15), limb([0, .46, -.44], [0, .14, -.66 - long], .15, .16)), [-.7, -.08, -1.3], [.7, .68, -.2], .07)), c.cloth);
    // ---- helmet: open at the front so his eyes show, a strip down to the nose, holes, plume
    wear(head, 'k-helm', .075, capShape, c.iron, c.rim);
    put(head, once('k-nose', () => slice(skin((x, y, z) => skull(x, y, z) - .1, LO, HI, .07), (x, y, z) => Math.max(Math.abs(x) - .075 + Math.max(0, z - .35) * .12, z - .56, .34 - y, .1 - z))[0]), c.trim, { flat: true });
    put(head, once('k-band', () => slice(skin((x, y, z) => skull(x, y, z) - .11, LO, HI, .07), (x, y, z) => Math.max(Math.abs((y - .5) * .5 + (z + .02) * .87) - .06, eyes(x, y, z), .2 - y))[0]), c.trim, { flat: true });
    for (const e of [-1, 1]) mark(head, skull, [e * .3, 1.3, -.28], [0, -1, 0], .05, .05, n ? c.trim : 0xe9eff5, .11);
    const lids = base.lids; for (const L of lids) paint(L.children[0], n === 2 ? c.trim : c.iron);
    if (n < 1) put(head, ball, c.trim, { s: [.09, .1, .09], p: [0, .86, -.16] });
    else {                                                         // plume: up, back and down, fuller each time
      const k = [0, .85, 1.08, 1.25][n]; put(head, once('k-stem', () => new T.CylinderGeometry(.075, .1, .16, 14)), c.trim, { p: [0, .86, -.14] });
      put(head, once('k-plume', () => skin(blend(.12, limb([0, 0, 0], [0, .2, -.1], .07, .13), limb([0, .2, -.1], [0, .22, -.36], .13, .16), limb([0, .22, -.36], [0, -.06, -.62], .16, .06)), [-.24, -.2, -.76], [.24, .46, .14], .06)), n === 3 ? 0xffffff : c.cloth, { p: [0, .9, -.12], s: [k, k, k] });
    }
    if (n === 3) for (const e of [-1, 1]) for (let i = 0; i < 3; i++) { const f = put(head, ball, 0xffffff, { s: [.07, .24 - i * .035, .1], p: [e * (.6 + i * .03), .72 - i * .13, -.16 - i * .12] }); f.rotation.set(-.6 - i * .3, 0, -e * (.45 + i * .25)); }
    // ---- sword arm: hand out to the side, blade up and a little forward
    const long2 = [.86, 1, 1.14, 1.28][n], wide = [.075, .085, .1, .12][n], grip = new T.Group(); grip.position.set(-.2, -.06, .24); grip.rotation.set(-.32, 0, .42); sword.add(grip);
    put(sword, once('k-armS', () => skin(limb([0, 0, 0], [-.18, -.08, .2], .12, .1), [-.36, -.24, -.16], [.16, .16, .36], .055)), n > 1 ? c.iron : skinOf); put(sword, ball, hand, { s: [.135, .125, .135], p: [-.2, -.06, .24] });
    put(grip, box, 0x6b3a1c, { s: [.075, .34, .075], p: [0, -.02, 0] }); put(grip, ball, c.trim, { s: [.075, .075, .075], p: [0, -.22, 0] }); put(grip, box, c.trim, { s: [.42, .085, .12], p: [0, .16, 0] });
    put(grip, once('k-blade' + n, () => plate([[-wide, 0], [wide, 0], [wide, long2 - .17], [0, long2], [-wide, long2 - .17]], .04).translate(0, .2, -.02)), c.blade, { edge: n === 3 ? 0x0a6fa0 : 0x5a6a7c });
    put(grip, box, n === 3 ? 0xffffff : 0xaab9c8, { s: [.035, long2 - .26, .1], p: [0, .2 + (long2 - .2) / 2, 0], flat: true });
    // ---- shield arm
    const k = [.72, .88, 1, 1.1][n], face = new T.Group(); face.position.set(.12, .0, .3); face.rotation.set(-.42, .3, 0); shield.add(face);
    put(shield, once('k-armH', () => skin(limb([0, 0, 0], [.1, -.06, .24], .12, .1), [-.16, -.22, -.16], [.28, .16, .4], .055)), n > 1 ? c.iron : skinOf);
    if (n) { put(face, once('k-rim' + n, () => plate(heater(k), .05)), c.trim); put(face, once('k-face' + n, () => plate(heater(k * .82), .02).translate(0, .01 * k, .075)), c.cloth, { flat: true }); }
    else { const wheel = r => new T.CylinderGeometry(r, r, .08, 26).rotateX(Math.PI / 2); put(face, once('k-wood0', () => wheel(.36)), c.trim, { p: [0, 0, .02] }); put(face, once('k-wood1', () => wheel(.29)), 0xb07a42, { p: [0, 0, .045], flat: true }); put(face, ball, c.iron, { s: [.11, .11, .09], p: [0, 0, .1] }); }
    if (n) {                                                       // a crown on the shield
      const q = k * .5; put(face, once('k-crown', () => new T.ShapeGeometry(new T.Shape([[-.36, -.2], [.36, -.2], [.42, .26], [.18, .02], [0, .36], [-.18, .02], [-.42, .26]].map(v => new T.Vector2(...v))))), n === 3 ? 0xffe27a : 0xffffff, { p: [0, .05 * k, .125], s: [q * .95, q * .95, 1], flat: true });
    }
    return { body, head, jaw: base.jaw, lids, sword, shield };
  }
  const MODELS = { croaks };

  // ---------- drawn pictures, in the style of the upgrade menu ----------
  const { INK, P, at, cel, oval, dot, boom, spark, rays, speed, ground, puff, rubble, bolt, ant, side, front, sheet } = window.UpgradeArt.tools;
  const DRAWN = [{ iron: ['#a9b9c8', '#66788b', '#fff'], trim: ['#8496a8', '#4a5866'], cloth: ['#3f82ea', '#1d4aa6'] }, { iron: ['#c9d6e3', '#7b8fa5', '#fff'], trim: ['#ffc631', '#c4780a'], cloth: ['#3f82ea', '#1d4aa6'] },
    { iron: ['#a9c0ea', '#5b76ad', '#fff'], trim: ['#ffc631', '#c4780a'], cloth: ['#2f66e4', '#173c94'] }, { iron: ['#ffd43f', '#d18a0c', '#fff6b8'], trim: ['#ffffff', '#c3ced8'], cloth: ['#ef3a3a', '#9c1220'] }];
  const crown = (g, k, c) => { g.save(); g.scale(k, k); g.fillStyle = c; g.fill(P('M-20 12L-24 -14 -10 -2 0 -20 10 -2 24 -14 20 12Z')); g.restore(); };
  function shield(g, n, k) {
    const c = DRAWN[n]; g.save(); g.scale(k, k);
    if (!n) { cel(g, oval(0, 0, 46, 46), c.iron[0], c.iron[1], '#fff', { dash: [40, 400] }); cel(g, oval(0, 0, 33, 33), '#c98a4a', '#8a5426', null, { ink: 5 }); cel(g, oval(0, 0, 13, 13), c.iron[0], c.iron[1], null, { ink: 6 }); }
    else { cel(g, P('M0 -50Q28 -40 48 -46C52 4 34 40 0 60C-34 40 -52 4 -48 -46Q-28 -40 0 -50Z'), c.trim[0], c.trim[1], '#fff', { dash: [36, 400] }); cel(g, P('M0 -36Q20 -29 35 -32C37 4 24 30 0 44C-24 30 -37 4 -35 -32Q-20 -29 0 -36Z'), c.cloth[0], c.cloth[1], null, { ink: 5 }); g.translate(0, -2); crown(g, .95, n === 3 ? '#ffe27a' : '#fff'); }
    g.restore();
  }
  function sword(g, n, k) {                                        // hilt at 0, 0, pointing up
    const c = DRAWN[n], blade = n === 3 ? ['#9df4ff', '#2fa6cf', '#fff'] : ['#f2f7fb', '#9fb2c6', '#fff']; g.save(); g.scale(k, k);
    cel(g, P('M-7 0H7V32H-7Z'), '#8a5426', '#5c3314', null, { ink: 8 }); cel(g, oval(0, 38, 10, 10), c.trim[0], c.trim[1], null, { ink: 8 }); cel(g, P('M-13 0V-104L0 -128 13 -104V0Z'), ...blade, { dash: [70, 400], off: -8 }); g.fillStyle = blade[1]; g.fill(P('M-2.500 -8V-96L0 -104 2.500 -96V-8Z')); cel(g, P('M-34 -9Q0 -2 34 -9L36 5Q0 11 -36 5Z'), c.trim[0], c.trim[1], '#fff', { dash: [24, 400], ink: 8 }); g.restore();
  }
  // the helmet from the front, to go over front(): plume, dome, brow band, nose guard
  function helm(g, n) {
    const c = DRAWN[n];
    if (n === 3) for (const e of [-1, 1]) at(g, 0, 0, 0, e, () => { for (const d of ['M70 -40C100 -40 122 -62 136 -100C104 -98 80 -84 66 -58Z', 'M72 -30C98 -26 118 -40 130 -66C104 -70 84 -60 70 -44Z']) cel(g, P(d), '#ffffff', '#c3d2e6', null, { ink: 8 }); });
    if (n) cel(g, P('M-8 -92C-34 -118 -30 -152 4 -160C46 -166 74 -140 78 -104C60 -118 44 -118 34 -108C24 -98 14 -92 8 -88Z'), n === 3 ? '#ffffff' : c.cloth[0], n === 3 ? '#c3d2e6' : c.cloth[1], '#ffffffa0', { dash: [40, 400], off: -30 });
    cel(g, P('M-92 6C-100 -72 -52 -102 0 -102C52 -102 100 -72 92 6L74 0C72 -30 34 -38 0 -42C-34 -38 -72 -30 -74 0Z'), c.iron[0], c.iron[1], c.iron[2], { dash: [54, 16, 12, 900], off: -90 });
    cel(g, n ? P('M-13 -106H13L11 -84H-11Z') : oval(0, -102, 12, 11), c.trim[0], c.trim[1], null, { ink: 8 });
  }
  const guard = (g, n) => { const c = DRAWN[n]; cel(g, P('M-94 -74Q-46 -78 0 -60Q46 -78 94 -74L92 -52Q50 -52 15 -34L9 -8Q0 2 -9 -8L-15 -34Q-50 -52 -92 -52Z'), c.trim[0], c.trim[1], '#ffffffc0', { dash: [40, 400], off: -26, ink: 7 }); };
  const facing = (g, n, o, team) => { const c = DRAWN[n]; front(g, Object.assign({ grand: team, helmet: c.iron[0], helmetDark: c.iron[1], coat: c.iron, gear: () => helm(g, n), over: () => guard(g, n) }, o)); };
  const CROAKS = {
    portrait: (g, n, team) => at(g, 122, 166, 0, 1.04, () => { cel(g, P('M-70 30C-104 60 -112 110 -108 150H108C112 110 104 60 70 30Z'), ...DRAWN[n].cloth, null); facing(g, n, { arms: 0, chest: () => cel(g, P('M-60 74Q0 92 60 74L62 92Q0 110 -62 92Z'), ...DRAWN[n].trim, null, { ink: 6 }) }, team); }),
    whole: (g, n) => at(g, 124, 134, 0, .77, () => {
      cel(g, P('M-66 30C-112 70 -124 130 -104 160H104C124 130 112 70 66 30Z'), ...DRAWN[n].cloth, null); at(g, -96, 92, -.34, 1, () => sword(g, n, 1.12));
      for (const e of [-1, 1]) at(g, 0, 0, 0, e, () => { cel(g, P('M40 104C78 92 98 116 90 148C80 160 52 160 40 150Z'), '#43c53f', '#259a35', null, { dx: 0 }); for (const [x, y] of [[92, 152], [78, 159], [62, 160]]) cel(g, oval(x, y, 13, 10), '#b9ee58', '#86cf38', null, { ink: 8 }); });
      facing(g, n, { arms: 0, chest: () => cel(g, P('M-66 82Q0 104 66 82L66 102Q0 124 -66 102Z'), ...DRAWN[n].trim, null, { ink: 6 }) }); cel(g, oval(-88, 104, 19, 17), '#b9ee58', '#86cf38', null, { ink: 9 }); at(g, 82, 98, .1, 1, () => shield(g, n, .98));
    }),
    bash: g => { const q = g.createRadialGradient(150, 150, 10, 150, 150, 330); q.addColorStop(0, '#b8ecff'); q.addColorStop(.55, '#2f86e0'); q.addColorStop(1, '#143a86'); g.fillStyle = q; g.fillRect(0, 0, 400, 300); rays(g, 200, 150, 12, '#ffffff30', .2); ground(g, 246, '#8edb3e', '#58b02c', '#3a8a22');
      g.save(); g.strokeStyle = '#ffffffd0'; g.lineCap = 'round'; for (const [r, w] of [[92, 15], [122, 10], [148, 6]]) { g.lineWidth = w; g.beginPath(); g.arc(196, 154, r, -.75, .75); g.stroke(); } g.restore();
      at(g, 92, 168, -.06, .98, () => side(g, { open: 0, helmet: DRAWN[1].iron[0], coat: DRAWN[1].iron[0], under: () => sideHelm(g, 1) })); at(g, 206, 160, -.06, 1, () => { g.scale(.86, 1); shield(g, 1, 1.7); }); ant(g, 330, 92, .92, -.7, { out: 1 }); ant(g, 352, 210, .86, .5, { out: 1 }); boom(g, 276, 150, 28, '#ffb020', '#fff27a'); },
    charge: g => { const q = g.createRadialGradient(270, 130, 10, 270, 130, 330); q.addColorStop(0, '#fff3a0'); q.addColorStop(.5, '#ffa21f'); q.addColorStop(1, '#a3301a'); g.fillStyle = q; g.fillRect(0, 0, 400, 300); rays(g, 290, 130, 14, '#ffffff38', .1); ground(g, 248, '#d9a05c', '#a9713a', '#7a4c22'); speed(g, [[4, 66, 74, 0], [0, 132, 46, 0, .8], [10, 206, 50, 0], [44, 30, 60, 0, .7]], '#fff', 9);
      ant(g, 344, 74, .85, -.9, { out: 1 }); ant(g, 356, 226, .8, .7, { out: 1 }); cel(g, P('M92 150C50 130 26 160 -14 146C8 176 0 196 -20 214C30 226 70 214 112 214Z'), ...DRAWN[2].cloth, null);
      at(g, 132, 160, .06, .98, () => side(g, { open: .5, helmet: DRAWN[2].iron[0], coat: DRAWN[2].iron[0], under: () => sideHelm(g, 2) })); at(g, 206, 212, 1.42, 1, () => sword(g, 2, 1.25)); cel(g, oval(206, 214, 19, 17), '#b9ee58', '#86cf38', null, { ink: 9 }); puff(g, 40, 262, .8); puff(g, 108, 272, .6); boom(g, 352, 176, 26, '#ff5a1f', '#fff27a'); }
  };
  /* Ability buttons, as in Battles 2: one bold thing at an angle, filling the tile (the tile itself is CSS). Every surface is cut
     into sharp planes of light and shade, the outline is a dark tint and not black, and movement is jagged white shards. */
  const EDGE = '#1d1038', ramp = (g, x, y, X, Y, ...c) => { const q = g.createLinearGradient(x, y, X, Y); c.forEach((k, i) => q.addColorStop(i / (c.length - 1), k)); return q; };
  const poly = (g, c, ...p) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]); g.closePath(); g.fill(); };
  const inside = (g, path, f) => { g.save(); g.clip(path); f(); g.restore(); }, edge = (g, path, w, c) => { g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = c || EDGE; g.stroke(path); };
  const shard = (g, a, r, R, w, c) => { const x = Math.cos(a), y = Math.sin(a), m = r + (R - r) * .32; poly(g, c, x * r, y * r, x * m - y * w, y * m + x * w, x * R, y * R, x * m + y * w, y * m - x * w); };
  // a jagged burst: spikes of uneven length, in layers
  const LONG = [1, .62, .88, .55, 1.08, .7, .92, .58, 1.02, .66, .84, .6, .96];
  const flare = (g, x, y, r, layers) => { for (const [k, c] of layers) { g.fillStyle = c; g.beginPath(); LONG.forEach((l, i) => { const a = i / LONG.length * Math.PI * 2 - .4, b = a + Math.PI / LONG.length; g.lineTo(x + Math.cos(a) * r * k * l, y + Math.sin(a) * r * k * l); g.lineTo(x + Math.cos(b) * r * k * .6, y + Math.sin(b) * r * k * .6); }); g.closePath(); g.fill(); } };
  function bigShield(g) {
    const O = P('M0 -94Q40 -76 86 -84C94 -10 66 60 0 102C-66 60 -94 -10 -86 -84Q-40 -76 0 -94Z'), I = P('M0 -68Q29 -55 62 -60.500C67 -7 47 43 0 74C-47 43 -67 -7 -62 -60.500Q-29 -55 0 -68Z');
    // its thickness, seen from the side
    g.save(); g.translate(13, 7); edge(g, O, 17); g.fillStyle = ramp(g, 0, -90, 0, 100, '#b3560a', '#6d2a06'); g.fill(O); g.restore(); edge(g, O, 17);
    inside(g, O, () => { poly(g, ramp(g, -80, -90, 0, -60, '#fff6b0', '#ffd23e'), 0, 0, -110, -107, 0, -120); poly(g, ramp(g, 0, -90, 90, -70, '#ffd84a', '#ffae14'), 0, 0, 0, -120, 110, -107); poly(g, ramp(g, -90, -60, 0, 100, '#ffd23e', '#f79a10', '#d9720a'), 0, 0, -110, -107, -130, 120, 0, 120); poly(g, ramp(g, 90, -70, 0, 100, '#f08c0c', '#c65c06', '#93390a'), 0, 0, 110, -107, 130, 120, 0, 120);
      g.save(); g.translate(3, 3.500); edge(g, O, 5, '#fffbd8'); g.restore(); });
    edge(g, I, 8);
    inside(g, I, () => { g.fillStyle = ramp(g, -50, -60, 0, 80, '#6cc4ff', '#2f7df2', '#2358d8'); g.fillRect(-80, -80, 80, 170); g.fillStyle = ramp(g, 20, -60, 20, 80, '#2c62e4', '#1a3bb0', '#152a86'); g.fillRect(0, -80, 80, 170); poly(g, '#ffffff4d', -70, -12, 8, -90, 30, -90, -70, 14); poly(g, '#ffffff38', -70, 24, 42, -90, 50, -90, -70, 34); g.save(); g.translate(-4, 6); edge(g, I, 7, '#0d1f6a80'); g.restore(); });
    for (const [x, y] of [[-73, -72], [73, -72], [0, 87], [-68, 3], [68, 3]]) { g.fillStyle = '#7a3206'; g.beginPath(); g.arc(x + 1, y + 1.500, 6, 0, 7); g.fill(); g.fillStyle = '#ffe98a'; g.beginPath(); g.arc(x, y, 4.300, 0, 7); g.fill(); }
    const C = P('M-36 30L-45 -22 -20 -3 0 -36 20 -3 45 -22 36 30Q0 38 -36 30Z'); g.save(); g.translate(3, 6); edge(g, C, 9, '#0c1a5c'); g.fillStyle = '#0c1a5c'; g.fill(C); g.restore(); edge(g, C, 9);
    inside(g, C, () => { g.fillStyle = ramp(g, 0, -36, 0, 34, '#ffffff', '#ffe99a', '#ffc02a'); g.fillRect(-50, -40, 100, 80); poly(g, '#e8890c8c', 0, -40, 20, -3, 45, -26, 50, 40, 0, 40); poly(g, '#b85a0670', -50, 17, 50, 17, 50, 40, -50, 40); });
    for (const [x, y] of [[-45, -25], [0, -40], [45, -25]]) { g.fillStyle = EDGE; g.beginPath(); g.arc(x, y, 9.500, 0, 7); g.fill(); g.fillStyle = '#ffd23e'; g.beginPath(); g.arc(x, y, 5.800, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x - 1.500, y - 2, 2.300, 0, 7); g.fill(); }
  }
  function bigSword(g) {                                          // hilt at 0, 0, pointing up, wider towards the tip
    const B = P('M-20 2L-29 -112 0 -160 29 -112 20 2Z'), H = P('M-58 -22L-40 -30Q-20 -16 0 -20Q20 -16 40 -30L58 -22Q52 8 22 8L0 20L-22 8Q-52 8 -58 -22Z'), G = P('M-10 10H10L12 58H-12Z'), K = P('M-17 56H17L22 74 0 92 -22 74Z');
    for (const q of [B, H, G, K]) edge(g, q, 16);
    inside(g, G, () => { g.fillStyle = ramp(g, -12, 0, 12, 0, '#4b8cff', '#2450cc', '#152a86'); g.fillRect(-14, 0, 28, 64); for (let y = 8; y < 64; y += 13) poly(g, '#0c1a5c', -14, y + 7, 14, y - 3, 14, y + 1.500, -14, y + 11.500); });
    inside(g, K, () => { poly(g, ramp(g, -20, 56, 0, 90, '#fff0a0', '#ffc02a'), -30, 50, 0, 50, 0, 100, -30, 100); poly(g, ramp(g, 20, 56, 0, 90, '#f59a12', '#a8480a'), 0, 50, 30, 50, 30, 100, 0, 100); poly(g, '#fffbd8', -17, 57, 17, 57, 13, 63, -14, 63); });
    inside(g, B, () => { poly(g, ramp(g, -20, -150, -20, 0, '#ffffff', '#e4f3ff', '#a9cdf2'), -40, 10, -40, -170, 0, -170, 0, 10); poly(g, ramp(g, 20, -150, 20, 0, '#a8d0f4', '#6d98d6', '#3f61ae'), 0, 10, 0, -170, 40, -170, 40, 10);
      poly(g, ramp(g, 0, -130, 0, 0, '#5f8fd0', '#33529c'), -7, 4, -8, -104, 0, -122, 8, -104, 7, 4); poly(g, '#d6ecff', 1.500, 4, 1.500, -112, 8, -104, 7, 4);
      poly(g, '#ffffffd9', 8, -78, 40, -118, 40, -94, 8, -54); poly(g, '#ffffffa6', 8, -44, 40, -84, 40, -76, 8, -36); poly(g, '#7fb0e680', -40, -30, -8, -62, -8, -44, -40, -12); poly(g, '#ffffff', -29, -112, 0, -160, 0, -146, -21, -110, -13, 2, -20, 2); });
    inside(g, H, () => { poly(g, ramp(g, 0, -30, 0, 16, '#fff3a8', '#ffcb34', '#f08c0c'), -70, -40, 0, -40, 0, 30, -70, 30); poly(g, ramp(g, 0, -30, 0, 16, '#ffd84a', '#ee8d0e', '#a8480a'), 0, -40, 70, -40, 70, 30, 0, 30); poly(g, '#8f360870', -70, 2, 70, 2, 70, 30, -70, 30); g.save(); g.translate(0, 3); edge(g, H, 4, '#fffbd8b0'); g.restore(); });
    const J = P('M0 -26L16 -7 0 14 -16 -7Z'); edge(g, J, 9); inside(g, J, () => { poly(g, '#ffb0a8', -20, -7, 0, -30, 0, -7); poly(g, '#ff4a3c', 0, -30, 20, -7, 0, -7); poly(g, '#e0202c', -20, -7, 0, -7, 0, 20); poly(g, '#8f0d22', 20, -7, 0, -7, 0, 20); });
  }
  const FIRE = [[1, '#ff6a12'], [.89, '#ffa51a'], [.78, '#fff02e'], [.5, '#ffffff']];
  // flames streaming back from 0, 0 down to y = 0 + length, in layers
  const WAKE = [[-62, 60], [-40, 96], [-24, 78], [-10, 126], [8, 92], [22, 118], [38, 74], [60, 92]];
  const wake = g => { for (const [k, c] of [[1.12, '#ff6a12'], [1, '#ffa51a'], [.86, '#fff02e'], [.5, '#ffffff']]) { g.fillStyle = c; g.beginPath(); g.moveTo(-34 * k, -26); WAKE.forEach(([x, y], i) => { g.lineTo(x * k * 1.05, y * (.3 + .7 * k)); const n = WAKE[i + 1]; if (n) g.lineTo((x + n[0]) / 2 * k, Math.min(y, n[1]) * (.3 + .7 * k) * .6); }); g.lineTo(34 * k, -26); g.closePath(); g.fill(); } };
  const EMBLEM = { croaks: {
    bash: g => { at(g, 112, 130, 0, 1, () => { for (const [a, r, R, w] of [[-2.980, 60, 110, 9], [-2.660, 70, 112, 7], [2.960, 70, 106, 7], [2.660, 66, 116, 9], [-2.360, 80, 116, 6], [2.340, 80, 118, 6]]) shard(g, a, r, R, w, '#ffffff'); }); flare(g, 172, 112, 84, FIRE); at(g, 104, 132, .13, .9, () => { g.transform(.92, -.1, .05, 1.08, 0, 0); bigShield(g); }); },
    charge: g => at(g, 104, 156, Math.PI / 4, 1, () => { for (const [x, y, Y, w] of [[-50, -112, 40, 8], [-70, -58, 62, 6], [-88, -20, 66, 5], [50, -112, 40, 8], [70, -58, 62, 6], [88, -20, 66, 5]]) poly(g, '#ffffff', x, y, x + w, y + 34, x, Y, x - w, y + 34); wake(g); g.translate(0, -2); g.scale(1.22, 1.12); bigSword(g); })
  } };
  function sideHelm(g, n) { const c = DRAWN[n]; cel(g, P('M-20 -72C-52 -104 -88 -98 -112 -70C-88 -76 -72 -66 -62 -48Z'), ...c.cloth, null); cel(g, P('M-70 22C-92 -24 -66 -74 -12 -74C18 -74 40 -62 52 -46C30 -42 14 -32 6 -18C-18 -12 -44 6 -58 30Z'), ...c.iron, { dash: [40, 14, 10, 900], off: -96 }); cel(g, P('M-66 -2C-46 -24 -20 -34 8 -36L10 -22C-14 -20 -40 -8 -58 14Z'), ...c.trim, null, { ink: 6 }); }
  // heroes still to come, as shapes only
  const NEXT = [['Baron Bullfrog', g => { front(g, { arms: 0, over: () => { cel(g, P('M-44 -66V-138H44V-66Z'), '#fff', '#fff'); cel(g, P('M-78 -60H78V-78H-78Z'), '#fff', '#fff'); } }); }], ['Swamp Witch', g => { front(g, { arms: 0, over: () => { cel(g, P('M-52 -62C-30 -104 -16 -132 34 -160C22 -124 34 -96 52 -62Z'), '#fff', '#fff'); cel(g, oval(0, -62, 104, 17), '#fff', '#fff'); } }); }], ['General Hopps', g => { front(g, { arms: 0, over: () => { cel(g, P('M-92 -58C-86 -112 86 -112 92 -58Q0 -84 -92 -58Z'), '#fff', '#fff'); cel(g, oval(0, -100, 20, 22), '#fff', '#fff'); } }); }]];
  const ART = { croaks: CROAKS }, made = {}, once2 = (k, w, h, f, jpg) => made[k] || (made[k] = jpg ? sheet(w, h, f).toDataURL('image/jpeg', .92) : sheet(w, h, f).toDataURL());
  window.HeroArt = { PIVOT, look, parts: (type, n, team) => MODELS[type](n, team),
    portrait: (type, n, team) => once2('p' + type + n + (team || ''), 260, 260, g => ART[type].portrait(g, n, team)), whole: (type, n) => once2('w' + type + n, 244, 260, g => ART[type].whole(g, n)), emblem: (type, id) => once2('e' + type + id, 260, 260, g => EMBLEM[type][id](g)), icon: (type, id) => once2('i' + type + id, 400, 300, g => ART[type][id](g), true),
    next: NEXT.map(([name, f], i) => ({ name, get pic() { return once2('n' + i, 260, 260, g => at(g, 130, 172, 0, .98, () => f(g))); } })) };
})();
