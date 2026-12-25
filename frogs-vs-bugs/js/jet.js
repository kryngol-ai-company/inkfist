/* The Fighter Jet Frog. First his pictures: his card, his portrait and fifteen upgrades. Then JetArt: his aircraft in 3D.
   He starts in a stubby little blue jet. Then each path is another machine: a four engine bomber that ends as a black flying wing; a needle
   sharp interceptor with missiles, golden at the end; a star fighter with four wings and light coming out of its engines. */
(function () {
  'use strict';
  const U = window.UpgradeArt, { P, at, oval, sheet } = U.tools, { ramp, poly, edge, darker, form, blob, finish } = window.HeroArt.brush, { HIDE, CLOTH, LEATHER, GOLD, WHITE, IRON, go, line, head, plan, keep, rim } = U.brush, { RED, OLIVE, COAL, ORANGE, SEA, VIOLET, SNOW, GLASS, CYAN, PINK, GREEN, gun, rocket, bolt, star, flash, gust, bullet } = U.air;
  const BLUE = ['#b8e2ff', '#4f9cf8', '#2362d4', '#0d2a78'], SAND = ['#fff0c0', '#e8b95c', '#b87a26', '#5a340a'], NIGHT = ['#6a7294', '#343a58', '#1b1f38', '#090a18'], SILVER = ['#ffffff', '#dfe6f4', '#a3b0cc', '#3c4668'], TEAL = ['#c8fff4', '#3fe0cc', '#12a094', '#04504c'];
  // the paint of each aircraft at levels 3, 4 and 5: hull, trim, light
  const PAINT = [[[OLIVE, ORANGE, GOLD], [SAND, RED, GOLD], [NIGHT, RED, RED]], [[SILVER, RED, ORANGE], [BLUE, GOLD, GOLD], [SNOW, GOLD, SEA]], [[SNOW, TEAL, CYAN], [VIOLET, COAL, CYAN], [NIGHT, PINK, PINK]]];

  // ---------- pieces ----------
  // fire out of an engine, to the right of x, y
  const fire = (g, x, y, k, c) => at(g, x, y, 0, k, () => { for (const [C, w, l, i] of c || [['#ff5a1a', 34, 130, 12], ['#ffc22e', 23, 94, 1], ['#fffbd0', 11, 56, 1]]) form(g, P(`M0 ${-w * .8}Q${l * .4} ${-w * 1.15} ${l} 0Q${l * .4} ${w * 1.15} 0 ${w * .8}Z`), C, { dark: 0, ink: i }); });
  const glowFire = c => [[c[2], 34, 130, 12], [c[1], 23, 94, 1], ['#ffffff', 11, 56, 1]];
  const nozzle = (g, x, y, k) => at(g, x, y, 0, k, () => { form(g, P('M-34 -40H10L22 -30V30L10 40H-34Z'), go(g, IRON, 0, -40, 0, 40), { dark: 8 }); line(g, 'M-12 -38V38', 7, IRON[3] + 'a0'); line(g, 'M6 -36V36', 7, IRON[3] + 'a0'); });
  // a bomb hanging nose down
  const bomb = (g, x, y, a, k, c, band) => at(g, x, y, a, k, () => { for (const e of [-1, 1]) form(g, P(`M${e * 10} -84L${e * 50} -112V-66L${e * 24} -40Z`), go(g, c, -40, -110, 40, -40), { dark: 5 }); form(g, P('M-12 -108H12V-50H-12Z'), go(g, c, -12, 0, 12, 0), { dark: 0 }); form(g, P('M-22 -62H22C46 -36 52 10 40 46C32 76 14 94 0 98C-14 94 -32 76 -40 46C-52 10 -46 -36 -22 -62Z'), go(g, c, -44, 0, 44, 0), { dark: 11, shade: c[3] + 'a0', on: () => { poly(g, band || '#ffd23e', -60, -34, 60, -34, 60, -14, -60, -14); poly(g, '#ffffff70', -34, -60, -20, -60, -24, 70, -36, 60); } }); });
  const missile = (g, x, y, a, k, c, trim) => at(g, x, y, a, k, () => { for (const e of [-1, 1]) form(g, P(`M96 ${e * 14}L128 ${e * 40}H146L140 ${e * 12}Z`), go(g, trim, 100, -40, 140, 40), { dark: 0 }); form(g, P('M34 -17H142V17H34Z'), go(g, c, 0, -17, 0, 17), { dark: 5, shade: c[3] + '90', on: () => poly(g, '#ffffff80', 34, -12, 144, -12, 144, -6, 34, -6) }); form(g, P('M38 -17Q10 -14 -8 0Q10 14 38 17Z'), go(g, trim, 0, -17, 0, 17), { dark: 0 }); });
  const propeller = (g, x, y, r, c) => { g.save(); g.globalAlpha = .5; form(g, oval(x, y, r * .2, r), '#ffffff', { dark: 0, ink: 7 }); g.restore(); for (const e of [-1, 1]) form(g, P(`M${x - 7} ${y}Q${x - 13} ${y + e * r * .5} ${x - 3} ${y + e * r}Q${x + 11} ${y + e * r * .5} ${x + 7} ${y}Z`), '#3a4468', { dark: 0, ink: 9 }); form(g, oval(x - 4, y, 13, 15), go(g, c, x - 14, y - 14, x + 10, y + 14), { dark: 0 }); };
  const cloud = (g, x, y, k, c) => at(g, x, y, 0, k, () => form(g, P('M-70 30C-104 30 -104 -14 -66 -14C-62 -52 -10 -58 4 -28C30 -50 70 -28 60 0C92 4 86 34 58 30Z'), c || go(g, SNOW, 0, -50, 0, 30), { dark: 9, shade: '#8a86c060' }));

  /* What he wears, 0, 0 being the middle of his face. A pilot's helmet with one big visor pushed up; for the bomber a fur-lined flying hat; for
     the star fighter a round glass over his whole head, drawn after it. */
  function gear(g, o) {
    const { top, main } = o, big = top > 2 ? main : -1, c = big < 0 ? [WHITE, BLUE, GLASS] : PAINT[big][top - 3];
    if (big === 0 && top < 5) {
      for (const e of [-1, 1]) form(g, P(`M${e * 96} -92C${e * 142} -86 ${e * 150} -20 ${e * 138} 30Q${e * 122} 60 ${e * 104} 30Q${e * 112} -30 ${e * 96} -92Z`), go(g, LEATHER, e * 90, -90, e * 150, 30), { dark: 8, shade: LEATHER[3] + 'a0' });
      form(g, P('M-122 -64C-134 -150 -76 -190 0 -190C76 -190 136 -150 122 -64Q62 -112 0 -104Q-62 -112 -122 -64Z'), go(g, LEATHER, -90, -190, 90, -60), { dark: 14, shade: LEATHER[3] + 'a0', on: () => { line(g, 'M0 -196V-100', 6, LEATHER[3] + 'c0'); poly(g, '#ffffff50', -110, -92, -100, -140, -66, -168, -86, -128, -94, -90); } });
      form(g, P('M-126 -58Q-140 -84 -114 -92Q-104 -118 -76 -108Q-58 -130 -34 -114Q-14 -132 8 -116Q32 -130 50 -112Q78 -122 92 -98Q120 -100 122 -74Q132 -56 116 -52Q60 -92 0 -88Q-60 -92 -112 -50Q-122 -48 -126 -58Z'), go(g, WHITE, 0, -128, 0, -50), { dark: 7, shade: '#b89a6a90' });
      for (const e of [-1, 1]) { form(g, oval(e * 42, -146, 38, 27), go(g, GOLD, 0, -172, 0, -118), { dark: 0 }); form(g, oval(e * 42, -146, 26, 17), go(g, top === 4 ? RED : GLASS, e * 42 - 18, -160, e * 42 + 18, -130), { dark: 0, ink: 7, on: () => poly(g, '#ffffffc0', e * 42 - 20, -140, e * 42 - 2, -168, e * 42 + 8, -168, e * 42 - 10, -130) }); }
    } else if (big === 2) {
      form(g, P('M-112 86Q0 128 112 86L120 118Q0 164 -120 118Z'), go(g, c[1], -110, 90, 110, 130), { dark: 7, shade: c[1][3] + '80' });
      g.save(); g.globalAlpha = .26; g.fillStyle = c[2][0]; g.fill(oval(0, -26, 152, 150)); g.restore(); edge(g, oval(0, -26, 152, 150), 15, '#1d1038'); edge(g, oval(0, -26, 150, 148), 7, c[2][0]); line(g, 'M-122 -56Q-104 -126 -46 -150', 17, '#ffffffd8'); line(g, 'M-20 -160L-6 -162', 15, '#ffffffd8'); line(g, 'M124 10Q116 48 94 70', 9, '#ffffff90');
      line(g, 'M96 -138L122 -186', 11, '#1d1038'); line(g, 'M96 -138L122 -186', 5, IRON[1]); form(g, oval(124, -190, 14, 14), c[2][1], { dark: 0, ink: 9 });
    } else {
      const down = big === 0;                                        // the stealth pilot has his visor down
      form(g, P('M-126 -46C-142 -150 -78 -202 0 -202C80 -202 144 -150 124 -46Q112 -66 98 -70Q50 -106 0 -104Q-52 -106 -100 -70Q-114 -66 -126 -46Z'), go(g, c[0], -90, -200, 90, -50), { dark: 15, shade: c[0][3] + '90', on: () => { poly(g, c[1][1], -24, -210, 24, -210, 16, -96, -16, -96); poly(g, '#ffffff80', -114, -90, -104, -146, -68, -178, -90, -132, -98, -88); } });
      if (down) form(g, P('M-120 -66Q-60 -96 0 -88Q60 -96 118 -66L108 -4Q60 -22 14 -14L0 2L-14 -14Q-60 -22 -110 -4Z'), go(g, c[2], 0, -90, 0, 0), { dark: 6, shade: c[2][3] + '80', on: () => { poly(g, '#ffffffb0', -102, -62, -50, -78, -68, -26, -102, -18); poly(g, '#ffffff70', 32, -80, 52, -82, 36, -22, 18, -20); } });
      else form(g, P('M-112 -104Q-60 -168 0 -166Q60 -168 112 -104Q104 -78 88 -84Q46 -116 0 -114Q-46 -116 -88 -84Q-104 -78 -112 -104Z'), go(g, big === 1 ? c[2] : ORANGE, 0, -166, 0, -84), { dark: 6, on: () => { poly(g, '#ffffffd0', -86, -96, -54, -150, -32, -156, -62, -92); poly(g, '#ffffff80', 34, -110, 48, -156, 58, -152, 46, -106); } });
      for (const e of [-1, 1]) { form(g, oval(e * 122, -30, 19, 36), go(g, c[1], 0, -66, 0, 6), { dark: 7, shade: c[1][3] + '90' }); blob(g, e * 122 - 5, -44, 5, 11, '#ffffffb0'); }
      if (big === 1 && top === 5) star(g, 0, -184, 26, GOLD[1], 5);
    }
  }
  const face = (g, x, y, k, o, hide) => at(g, x, y, -.03, k, () => { head(g, { top: 0, main: -1, open: 0 }, hide); gear(g, o); });

  // ---------- the four aircraft, nose to the left, on a 500 x 500 sheet ----------
  function stubby(g, o, hide) {
    const [a, b, c] = o.t;
    if (b) gust(g, [['M424 420H494', 9], ['M392 452H470', 9]]);
    form(g, P('M250 268L330 196L392 198L352 280Z'), go(g, BLUE, 250, 196, 390, 280), { dark: 7, shade: BLUE[3] + '90' });
    form(g, P('M348 282L404 126Q440 112 476 122L456 290Z'), go(g, RED, 360, 120, 470, 290), { dark: 11, shade: RED[3] + '90', on: () => poly(g, '#fffdf2', 380, 178, 480, 168, 480, 196, 370, 206) });
    fire(g, 454, 318, b ? 1.12 : .8); nozzle(g, 440, 318, 1.08);
    face(g, 208, 232, 1, o, hide);
    form(g, P('M24 344C28 292 82 274 128 290Q210 336 322 280Q420 252 436 288C450 330 430 372 380 388C280 416 150 414 84 398C44 388 22 376 24 344Z'), go(g, BLUE, 40, 280, 330, 410), { dark: 16, shade: BLUE[3] + '90', on: () => { poly(g, '#fffdf2', 0, 366, 460, 340, 460, 368, 0, 398); poly(g, '#ffffff80', 96, 306, 150, 322, 220, 330, 220, 340, 140, 336, 92, 320); } });
    form(g, P('M24 344C28 306 56 286 92 284Q80 336 96 401C46 392 22 376 24 344Z'), go(g, RED, 24, 290, 96, 400), { dark: 8, shade: RED[3] + '90', on: () => poly(g, '#ffffff80', 40, 340, 60, 304, 72, 302, 54, 346) });
   
    form(g, P('M236 352L346 332L478 442Q440 466 390 458Z'), go(g, BLUE, 240, 330, 440, 460), { dark: 11, shade: BLUE[3] + '90', on: () => poly(g, RED[1], 420, 380, 500, 440, 440, 480, 372, 460) }); star(g, 330, 384, 24, '#fffdf2', 5);
    gun(g, 176, 414, -.05, a ? 1.02 : .8, a ? GOLD : IRON); if (c) gun(g, 218, 438, -.05, c > 1 ? 1 : .84, c > 1 ? RED : CLOTH[2]);
    if (a > 1) bomb(g, 318, 460, .2, .42, IRON, '#f0362c');
  }
  function bomber(g, o, hide) {
    const [H, R] = PAINT[0][o.top - 3], lv = o.top;
    if (lv === 5) return stealth(g, o, hide);
    form(g, P('M262 236L322 124H384L356 246Z'), go(g, H, 262, 124, 380, 246), { dark: 8, shade: H[3] + 'a0' }); form(g, P('M270 168H344Q356 184 344 200H270Q258 184 270 168Z'), go(g, H, 0, 168, 0, 200), { dark: 5 }); propeller(g, 260, 184, 42, R);
    form(g, P('M396 268L434 122Q466 108 492 122L488 290Z'), go(g, R, 396, 120, 490, 290), { dark: 11, shade: R[3] + '90', on: () => poly(g, '#ffffff60', 430, 150, 446, 136, 430, 270, 414, 270) });
    face(g, 208, 220, .96, o, hide);
    form(g, P('M14 334C16 276 78 262 132 282Q210 318 324 272Q440 244 486 262C500 300 486 344 440 364C330 404 170 412 92 398C36 388 12 372 14 334Z'), go(g, H, 40, 270, 330, 410), { dark: 17, shade: H[3] + 'a0', on: () => { if (lv === 3) for (const [x, y, a, b] of [[190, 372, 46, 16], [390, 300, 44, 18], [300, 330, 30, 14]]) blob(g, x, y, a, b, H[3] + '60'); else { poly(g, R[1], 0, 352, 500, 318, 500, 340, 0, 378); } poly(g, '#ffffff60', 120, 296, 160, 312, 230, 314, 230, 324, 150, 324, 112, 306); } });
    // the bomb aimer's round glass nose
    form(g, P('M14 334C16 296 44 274 84 274Q66 336 92 398C36 388 12 372 14 334Z'), go(g, GLASS, 14, 276, 92, 396), { dark: 7, shade: GLASS[3] + '80', on: () => { line(g, 'M10 338H100', 8, H[3]); line(g, 'M46 270Q34 340 58 400', 8, H[3]); poly(g, '#ffffffc0', 28, 324, 40, 292, 52, 290, 40, 326); } });
    form(g, P('M160 390H330L316 418H176Z'), '#1d1526', { dark: 0, ink: 11 }); for (const [x, y] of lv > 3 ? [[196, 440], [248, 462], [300, 442]] : [[214, 440], [280, 440]]) bomb(g, x, y, 0, .42, lv > 3 ? RED : IRON, lv > 3 ? '#fffdf2' : '#ffd23e');
    // near wing and its two engines
    form(g, P('M270 322L372 304L474 402Q440 430 396 424Z'), go(g, H, 270, 304, 440, 424), { dark: 12, shade: H[3] + 'a0', on: () => poly(g, R[1], 424, 350, 500, 400, 440, 450, 390, 426) });
    for (const [x, y, k] of [[296, 330, 1], [364, 386, 1.1]]) at(g, x, y, 0, k, () => { form(g, P('M-34 -24H44Q62 0 44 24H-34Q-48 0 -34 -24Z'), go(g, H, 0, -24, 0, 24), { dark: 7, shade: H[3] + 'a0' }); line(g, 'M-14 -22V22', 8, R[1]); propeller(g, -44, 0, 52, R); });
  }
  function stealth(g, o, hide) {
    const [H, R] = PAINT[0][2]; for (const e of [-1, 1]) at(g, 250 + e * 66, 154, -Math.PI / 2, .56, () => fire(g, 0, 0, 1, glowFire(RED)));
    form(g, P('M250 130L306 158L492 292L444 330L392 304L340 338L250 308L160 338L108 304L56 330L8 292L194 158Z'), go(g, H, 60, 150, 430, 340), { dark: 14, shade: H[3] + 'a0', on: () => { for (const e of [-1, 1]) poly(g, '#ffffff28', 250 + e * 60, 160, 250 + e * 236, 290, 250 + e * 200, 296, 250 + e * 60, 196); } });
    face(g, 250, 226, .98, o, hide);
    form(g, P('M28 300L150 292Q250 336 350 292L472 300L400 352L352 344L310 392L250 372L190 392L148 344L100 352Z'), go(g, H, 100, 290, 380, 390), { dark: 15, shade: '#000000a0', on: () => { for (const e of [-1, 1]) poly(g, '#ffffff38', 250 + e * 100, 306, 250 + e * 206, 306, 250 + e * 150, 326, 250 + e * 104, 326); } });
    line(g, 'M32 302L150 294Q250 338 350 294L468 302', 17, '#140812'); line(g, 'M32 302L150 294Q250 338 350 294L468 302', 7, RED[1]); for (const e of [-1, 1]) form(g, P(`M${250 + e * 44} 352L${250 + e * 92} 336L${250 + e * 76} 364Z`), go(g, RED, 0, 330, 0, 370), { dark: 0, ink: 8 });
    bomb(g, 250, 426, 0, .8, COAL, '#ffd23e'); at(g, 250, 432, 0, 1, () => { blob(g, 0, 0, 19, 19, '#ffd23e'); for (let i = 0; i < 3; i++) at(g, 0, 0, i * 2.094, 1, () => poly(g, '#1d1526', -5, -5, -10, -17, 10, -17, 5, -5)); blob(g, 0, 0, 5, 5, '#1d1526'); });
  }
  function dagger(g, o, hide) {
    const [H, R, L] = PAINT[1][o.top - 3], lv = o.top, best = lv === 5;
    if (lv === 4) for (const [y, c] of [[262, RED[1]], [318, '#fffdf2'], [374, GOLD[1]]]) { line(g, `M430 ${y}Q470 ${y - 8} 520 ${y + 4}`, 40, '#1d1038'); line(g, `M430 ${y}Q470 ${y - 8} 520 ${y + 4}`, 26, c); }
    if (best) { star(g, 340, 250, 186, go(g, GOLD, 200, 80, 460, 420), 12); }
    form(g, P('M240 262L360 158H416L372 280Z'), go(g, H, 240, 158, 400, 280), { dark: 8, shade: H[3] + '90' });
    for (const [x, y] of best ? [[0, 0], [-60, 18]] : [[-14, 6]]) form(g, P(`M${372 + x} ${282 + y}L${440 + x} ${112 + y}L${488 + x} ${108 + y}L${474 + x} ${290 + y}Z`), go(g, R, 370, 110, 480, 290), { dark: 10, shade: R[3] + '90', on: () => poly(g, '#ffffff80', 400 + x, 220 + y, 480 + x, 212 + y, 480 + x, 234 + y, 392 + x, 242 + y) });
    fire(g, 462, 316, best ? .84 : .82, best ? glowFire(SEA) : null); nozzle(g, 446, 316, 1.02);
    face(g, 236, 228, .94, o, hide);
    form(g, P('M-2 344Q74 292 156 288Q240 326 336 278Q430 256 442 292C452 330 434 366 384 380C280 404 170 400 110 384Q50 372 -2 344Z'), go(g, H, 40, 280, 330, 400), { dark: 14, shade: H[3] + '90', on: () => { poly(g, R[1], 60, 344, 460, 306, 460, 330, 60, 366); poly(g, '#ffffff90', 100, 312, 158, 300, 220, 320, 220, 330, 156, 312, 104, 322); } });
    form(g, P('M-14 345Q34 316 70 304Q62 336 74 374Q26 362 -14 345Z'), go(g, R, 0, 304, 70, 372), { dark: 6, shade: R[3] + '90' });
    form(g, P('M150 368L232 356L226 400H168Z'), go(g, IRON, 150, 356, 230, 400), { dark: 7 });
    form(g, P('M236 350L348 326L482 436L398 446Z'), go(g, H, 240, 326, 440, 446), { dark: 11, shade: H[3] + '90', on: () => poly(g, R[1], 420, 366, 500, 430, 440, 460, 376, 444) });
    for (const [x, y] of lv > 3 ? [[196, 418], [246, 446], [300, 472]] : [[204, 424], [270, 456]]) missile(g, x, y, .03, .98, WHITE, best ? GOLD : RED);
  }
  function starship(g, o, hide) {
    const [H, R, L] = PAINT[2][o.top - 3], lv = o.top, best = lv === 5;
    if (best) { for (const [r, c, w] of [[214, '#1d1038', 40], [214, PINK[2], 26], [214, PINK[0], 8]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.ellipse(334, 262, r * .56, r, .12, 0, 7); g.stroke(); } }
    if (lv === 4) gust(g, [['M452 168H512', 9], ['M452 452H512', 9]], [0, CYAN[1], 0, CYAN[3]]);
    const wing = (d, x, y, near) => { form(g, P(d), go(g, near ? H : R, 250, y - 60, 440, y + 60), { dark: 9, shade: H[3] + '90' }); form(g, P(`M${x - 96} ${y - 15}H${x + 30}V${y + 15}H${x - 96}Z`), go(g, IRON, 0, y - 15, 0, y + 15), { dark: 5 }); form(g, P(`M${x - 130} ${y - 7}H${x - 92}V${y + 7}H${x - 130}Z`), go(g, R, 0, y - 7, 0, y + 7), { dark: 0 }); blob(g, x - 132, y, 9, 11, L[1]); };
    wing('M270 270L392 136H440L396 290Z', 420, 138); wing('M280 370L372 470H424L396 360Z', 402, 474);
    for (const [y, k] of [[276, .74], [352, .84]]) { fire(g, 452, y, k, glowFire(L)); nozzle(g, 440, y, k * .98); }
    face(g, 236, 226, .84, o, hide);
    form(g, P('M-6 350Q70 304 140 306Q236 336 330 288Q424 262 442 300C452 336 440 366 392 384C290 410 170 404 100 384Q40 368 -6 350Z'), go(g, H, 40, 290, 330, 404), { dark: 14, shade: H[3] + '90', on: () => { poly(g, R[1], 160, 372, 460, 326, 460, 356, 200, 400); poly(g, '#ffffff90', 90, 326, 146, 316, 220, 330, 220, 340, 150, 328, 94, 336); } });
    line(g, 'M30 350Q200 388 430 340', 15, darker(H[3])); line(g, 'M30 350Q200 388 430 340', 7, L[1]); form(g, oval(4, 350, 13, 12), go(g, L, -8, 340, 16, 362), { dark: 0, ink: 9 });
    form(g, oval(356, 330, 25, 25), go(g, R, 334, 306, 380, 354), { dark: 5 }); form(g, oval(356, 330, 13, 13), L[1], { dark: 0, ink: 7 });
    wing('M262 352L352 338L432 424H376Z', 392, 424, 1);
  }
  const ship = (g, t, hide) => { const o = plan(t); o.t = t; [stubby, bomber, dagger, starship][o.top > 2 ? o.main + 1 : 0](g, o, hide); };
  const small = (g, t, x, y, k) => at(g, x, y, 0, k, () => { g.translate(-250, -280); ship(g, t, HIDE.you); });

  // ---------- fifteen upgrades, 300 x 300 each ----------
  const best = g => star(g, 150, 150, 148, go(g, GOLD, 40, 30, 260, 280), 14);
  // a tiny jet seen from above, nose up
  const dart = (g, x, y, a, k, c, trim, hot) => at(g, x, y, a, k, () => { for (const e of [-1, 1]) at(g, e * 12, 62, Math.PI / 2, .42, () => fire(g, 0, 0, 1, hot)); form(g, P('M0 -86C16 -60 20 -30 22 -8L82 42V62L24 50L38 74H-38L-24 50L-82 62V42L-22 -8C-20 -30 -16 -60 0 -86Z'), go(g, c, -60, -80, 60, 70), { dark: 8, shade: c[3] + '80', on: () => { for (const e of [-1, 1]) poly(g, trim[1], e * 56, 10, e * 90, 40, e * 90, 70, e * 56, 60); } }); form(g, P('M0 -50Q15 -30 11 -4H-11Q-15 -30 0 -50Z'), go(g, GLASS, 0, -50, 0, -4), { dark: 0, ink: 7 }); });
  const boom = (g, x, y, r) => { star(g, x, y, r, '#c92a0c', 11); star(g, x, y, r * .78, '#ff8a1f', 9); star(g, x, y, r * .5, '#ffe45c', 8); blob(g, x, y, r * .22, r * .22, '#fff'); };
  U.SETS.jet = [
    [[g => { bullet(g, 92, 186, -.2, 1.16, IRON); bullet(g, 200, 164, .14, 1.44, RED); }], [g => { form(g, P('M20 40H280V84H20Z'), go(g, IRON, 0, 40, 0, 84), { dark: 9 }); for (const x of [84, 150, 216]) form(g, P(`M${x - 16} 78H${x + 16}V108H${x - 16}Z`), go(g, IRON, x - 16, 0, x + 16, 0), { dark: 0 }); bomb(g, 76, 190, 0, .92, IRON); bomb(g, 224, 190, 0, .92, IRON); bomb(g, 150, 204, 0, 1.02, RED, '#fffdf2'); }],
      [g => small(g, [3, 0, 0], 150, 150, .58)], [g => { for (const [x, y, r] of [[52, 246, 56], [150, 250, 66], [250, 246, 56]]) boom(g, x, y, r); bomb(g, 60, 82, .3, .74, IRON); bomb(g, 156, 104, .3, .9, RED, '#fffdf2'); bomb(g, 248, 78, .3, .74, IRON); }],
      [g => { best(g); form(g, P('M108 262Q134 214 126 150H174Q166 214 192 262Q214 262 226 282H74Q86 262 108 262Z'), go(g, ORANGE, 110, 150, 190, 280), { dark: 12, shade: '#a02a0890' }); form(g, oval(150, 176, 66, 17), go(g, WHITE, 0, 160, 0, 192), { dark: 4 }); form(g, P('M52 138C16 132 16 84 54 78C54 34 112 14 144 34C176 6 238 26 240 72C284 76 286 130 246 138C206 166 92 166 52 138Z'), go(g, ORANGE, 60, 30, 220, 150), { dark: 15, shade: '#a02a0890', on: () => { blob(g, 104, 74, 34, 19, '#fff0b0'); blob(g, 172, 62, 28, 15, '#fff0b0'); } }); for (const e of [-1, 1]) { blob(g, 150 + e * 34, 106, 17, 20, '#3c0a08'); blob(g, 150 + e * 32, 102, 6, 7, '#ffe45c'); } form(g, P('M138 136L150 120L162 136Z'), '#3c0a08', { dark: 0, ink: 1 }); }, 1]],
    [[g => { fire(g, 116, 150, 1.36); at(g, 86, 150, 0, 2.3, () => { form(g, P('M-34 -44H10L24 -34V34L10 44H-34Z'), go(g, IRON, 0, -44, 0, 44), { dark: 8, shade: IRON[3] + 'a0' }); for (const x of [-20, -4, 10]) line(g, `M${x} -42V42`, 4, IRON[3] + 'b0'); form(g, oval(22, 0, 9, 34), '#ffe45c', { dark: 0, ink: 6 }); }); }],
      [g => { form(g, oval(150, 150, 130, 130), go(g, IRON, 40, 30, 260, 270), { dark: 14 }); form(g, oval(150, 150, 104, 104), ramp(g, 0, 50, 0, 250, '#1c6a3a', '#0b3a26'), { dark: 0 }); g.save(); g.clip(oval(150, 150, 102, 102)); for (const r of [34, 68]) edge(g, oval(150, 150, r, r), 6, '#5cf08a90'); line(g, 'M48 150H252M150 48V252', 5, '#5cf08a90'); g.fillStyle = '#8cff9a90'; g.beginPath(); g.moveTo(150, 150); g.arc(150, 150, 110, -1.5, -.5); g.fill(); line(g, 'M150 150L246 98', 9, '#e4ffb0'); g.restore(); for (const [x, y, r] of [[196, 94, 15], [98, 186, 13], [116, 104, 10]]) { blob(g, x, y, r + 5, r + 5, '#4a0a10'); blob(g, x, y, r, r, '#ff4a3a'); } }],
      [g => small(g, [0, 3, 0], 140, 150, .56)], [g => { dart(g, 62, 214, .1, .86, BLUE, GOLD); dart(g, 238, 214, .1, .86, BLUE, GOLD); dart(g, 150, 118, .1, 1.24, BLUE, GOLD); }],
      [g => { best(g); for (const e of [-1, 1]) at(g, 150, 158, 0, 1, () => { g.scale(e, 1); for (const [y, l] of [[34, 78], [14, 104], [-8, 130], [-34, 142]]) form(g, P(`M26 ${y - 14}Q${l * .6} ${y - 34} ${l} ${y - 38}Q${l * .92} ${y + 6} 26 ${y + 18}Z`), go(g, WHITE, 26, y - 30, l, y + 10), { dark: 6, shade: '#9a90d080' }); }); form(g, oval(150, 158, 66, 66), go(g, BLUE, 90, 100, 210, 220), { dark: 10, shade: BLUE[3] + '90' }); star(g, 150, 160, 50, GOLD[1], 5); dart(g, 150, 62, 0, .62, SNOW, RED); }, 1]],
    [[g => { flash(g, 56, 98, 56); flash(g, 56, 206, 56); gun(g, 246, 98, 0, 1.42, CLOTH[2]); gun(g, 246, 206, 0, 1.42, CLOTH[2]); }], [g => { for (const [x, y, k] of [[176, 78, .86], [140, 204, 1.02]]) at(g, x, y, -1.35, k, () => { form(g, P('M-34 74C-48 130 -20 168 0 196C20 168 48 130 34 74Z'), '#ff5a1a', { dark: 0 }); form(g, P('M-20 74C-26 110 -10 130 0 150C10 130 26 110 20 74Z'), '#ffd23a', { dark: 0, ink: 1 }); bullet(g, 0, 0, 0, 1, ORANGE); }); }],
      [g => small(g, [0, 0, 3], 146, 154, .56)], [g => { for (const [r, c, w] of [[1, '#1d1038', 38], [1, CYAN[2], 25], [1, CYAN[0], 8]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.ellipse(196, 152, 56 * r, 122 * r, .1, 0, 7); g.stroke(); } for (const y of [104, 150, 200]) { line(g, `M196 ${y}H284`, 17, '#1d1038'); line(g, `M196 ${y}H284`, 8, CYAN[1]); } dart(g, 108, 152, -Math.PI / 2, 1.24, VIOLET, CYAN, glowFire(CYAN)); }],
      [g => { best(g); at(g, 150, 150, -.36, 1, () => { form(g, oval(0, 0, 132, 62), go(g, PINK, -130, -40, 130, 50), { dark: 9, shade: PINK[3] + '80' }); form(g, oval(0, 0, 102, 44), go(g, ORANGE, -100, -30, 100, 40), { dark: 0, ink: 7 }); line(g, 'M-86 -8Q-50 -40 10 -38', 8, '#fff6c0'); line(g, 'M84 10Q54 40 -6 38', 8, '#fff6c0'); }); form(g, oval(150, 150, 54, 54), '#0c0620', { dark: 0 }); edge(g, oval(150, 150, 45, 45), 7, PINK[1]); at(g, 150, 150, -.36, 1, () => { g.beginPath(); g.ellipse(0, 6, 92, 36, 0, .35, 2.8); g.strokeStyle = '#1d1038'; g.lineWidth = 25; g.stroke(); g.strokeStyle = '#ffb04a'; g.lineWidth = 13; g.stroke(); }); for (const [x, y, a] of [[52, 58, .7], [250, 246, 3.8]]) dart(g, x, y, a + 1.6, .4, BLUE, RED); }, 1]]
  ];
  const id = (t, team) => t.join('') + (team || ''), hide = team => HIDE[team ? 'bot' : 'you'];
  U.LOOKS.jet = {
    whole: (t, team) => keep('jw' + id(t, team), () => sheet(700, 700, g => finish(g, 700, rim(hide(team)), q => { q.scale(1.14, 1.14); q.translate(plan(t).top === 5 && !plan(t).main ? 56 : 28, plan(t).top === 5 && !plan(t).main ? 46 : 38); ship(q, t, hide(team)); }))),
    portrait: (t, team) => { const o = plan(t), k = hide(team), c = o.top > 2 ? PAINT[o.main][o.top - 3][0] : BLUE; return keep('jp' + id(t, team), () => sheet(260, 260, g => finish(g, 260, rim(k), q => at(q, 130, 172, 0, .72, () => { form(q, P('M-112 190C-118 96 -80 66 0 66C80 66 120 96 114 190Z'), go(q, c, -60, 66, 60, 180), { dark: 10 }); head(q, { top: 0, main: -1, open: 0 }, k); gear(q, o); })))); }
  };

  // ---------- in 3D: +z is the nose ----------
  const T = window.THREE, { put } = window.FrogArt.tools, ball = new T.SphereGeometry(1, 16, 12), rod = new T.CylinderGeometry(1, 1, 1, 16), cone = new T.ConeGeometry(1, 1, 14), cube = new T.BoxGeometry(1, 1, 1), hoop = new T.TorusGeometry(1, .13, 8, 30), lead = window.FrogArt.lead, kept = {};
  const C = { steel: 0xa9b8cc, dark: 0x2c3350, gold: 0xffc12e, red: 0xf0362c, glass: 0x8fdcff, white: 0xffffff, leather: 0xa55f2c };
  const look = t => { const m = lead(t), top = t[m]; return top > 2 ? (m + 1) * 10 + top : 0; };
  // flat pieces cut out of a plate: a wing seen from above [x, z], and a fin seen from the side [z, y]
  const plate = (pts, deep) => new T.ExtrudeGeometry(new T.Shape(pts.map(q => new T.Vector2(...q))), { depth: deep, bevelEnabled: true, bevelThickness: .02, bevelSize: .02, bevelSegments: 1 });
  const wing = (g, c, pts, y, deep, roll) => { for (const e of [-1, 1]) { const k = JSON.stringify([pts, deep, e]), m = put(g, kept[k] || (kept[k] = plate(pts.map(([x, z]) => [x * e, z]), deep || .05).rotateX(Math.PI / 2)), c, { p: [0, y, 0] }); m.rotation.z = e * (roll || 0); } };
  const fin = (g, c, pts, x, lean) => { const k = 'f' + JSON.stringify(pts), m = put(g, kept[k] || (kept[k] = plate(pts, .05).rotateY(-Math.PI / 2).translate(.025, 0, 0)), c, { p: [x || 0, 0, 0] }); m.rotation.z = lean || 0; return m; };
  const pipe = (g, c, x, y, z, r, l) => { const m = put(g, rod, c, { s: [r, l, r], p: [x, y, z] }); m.rotation.x = Math.PI / 2; return m; };
  const nose = (g, c, x, y, z, r, l) => { const m = put(g, cone, c, { s: [r, l, r], p: [x, y, z] }); m.rotation.x = Math.PI / 2; return m; };
  const HULL = { 13: [0x7f9e36, 0xff9430, 0x4d6a20], 14: [0xe6b558, C.red, 0x9a6420], 15: [0x30354f, 0xff3a3a, 0x181b2e], 23: [0xe4eaf6, C.red, 0x8a98b8], 24: [0x2f74ee, C.gold, 0x173f98], 25: [0xffffff, C.gold, 0xb4c0e0], 33: [0xf4f4ff, 0x22c4b4, 0x8a90b8], 34: [0x6a45d8, 0x39425f, 0x3c2496], 35: [0x2a2e4c, 0xff6ad8, 0x14162a] }, GLOW = { 33: 0x6ff2ff, 34: 0x6ff2ff, 35: 0xff8ae6, 15: 0xff5a3a, 25: 0x7ad0ff };
  function hull(t) {
    const g = new T.Group(), L = look(t), [a, b, c] = t;
    if (!L) {
      const B = 0x3f8cf4; put(g, ball, B, { s: [.42, .38, 1.02], p: [0, .1, 0] }); put(g, ball, C.white, { s: [.43, .12, 1.03], p: [0, -.02, 0] }); put(g, ball, C.red, { s: [.3, .28, .42], p: [0, .08, .74] }); put(g, ball, 0x1f58c8, { s: [.3, .3, .55], p: [0, .3, -.4] });
      wing(g, B, [[.25, .42], [1.22, -.22], [1.22, -.52], [.25, -.42]], .06); wing(g, C.red, [[.98, -.08], [1.25, -.25], [1.25, -.54], [.98, -.5]], .075, .08); wing(g, B, [[.12, -.68], [.62, -.98], [.62, -1.18], [.12, -1.08]], .16); fin(g, C.red, [[-.5, .4], [-.98, 1.02], [-1.26, 1.02], [-1.08, .3]]);
      pipe(g, C.steel, 0, .1, -1, .24, .34); put(g, ball, C.glass, { s: [.3, .2, .24], p: [0, .4, .56] });
      for (const e of [-1, 1]) { pipe(g, C.steel, e * .34, -.06, .62, .045 * (a ? 1.4 : 1), .7); pipe(g, a ? C.gold : C.dark, e * .34, -.06, .4, .09, .26); if (c) { pipe(g, C.steel, e * .56, -.02, .42, .045 * (c > 1 ? 1.4 : 1), .6); pipe(g, c > 1 ? C.red : 0x22c4bc, e * .56, -.02, .2, .09, .24); } if (a > 1) { put(g, ball, C.dark, { s: [.11, .11, .27], p: [e * .8, -.14, -.2] }); pipe(g, C.gold, e * .8, -.14, -.14, .114, .05); } }
      if (b > 1) { put(g, ball, 0x8cf03c, { s: [.11, .11, .11], p: [0, .56, -.42] }); }
    } else {
      const [H, R, D] = HULL[L], lv = L % 10, top = lv === 5;
      if (L < 15) {
        put(g, ball, H, { s: [.46, .42, 1.24], p: [0, .1, 0] }); put(g, ball, D, { s: [.4, .2, 1.1], p: [0, -.16, -.02] }); put(g, ball, C.glass, { s: [.34, .32, .36], p: [0, .1, .96] }); for (const q of [0, 1.571]) { const m = put(g, hoop, H, { s: [.35, .35, .3], p: [0, .1, .98] }); m.rotation.y = q; }
        wing(g, H, [[.3, .4], [1.62, .02], [1.62, -.3], [.3, -.34]], .16, .07); wing(g, R, [[1.36, .12], [1.65, .03], [1.65, -.32], [1.36, -.3]], .18, .11); wing(g, H, [[.1, -.8], [.72, -.98], [.72, -1.22], [.1, -1.2]], .22); for (const e of [-1, 1]) fin(g, R, [[-.86, .16], [-1, .74], [-1.28, .74], [-1.28, .16]], e * .7);
        for (const x of [.68, 1.16]) for (const e of [-1, 1]) { put(g, ball, D, { s: [.15, .15, .4], p: [e * x, .1, .3] }); pipe(g, R, e * x, .1, .5, .156, .07); }
        for (let i = 0; i < 3; i++) put(g, ball, lv > 3 ? C.red : C.dark, { s: [.13, .15, .28], p: [(i - 1) * .27, -.36, -.05 - (i % 2) * .12] }); if (lv > 3) { put(g, ball, R, { s: [.47, .1, 1.25], p: [0, .12, 0] }); put(g, ball, C.white, { s: [.475, .05, 1.255], p: [0, .12, 0] }); }
      } else if (L === 15) {
        wing(g, H, [[0, 1.08], [1.72, -.42], [1.5, -.72], [1.1, -.46], [.62, -.86], [0, -.5]], .12, .1); wing(g, R, [[0, 1.13], [1.77, -.41], [1.7, -.46], [0, 1.02]], .1, .03); put(g, ball, H, { s: [.44, .3, .78], p: [0, .16, .14] });
        for (const e of [-1, 1]) { put(g, ball, D, { s: [.2, .16, .5], p: [e * .56, .18, -.12] }); put(g, ball, R, { s: [.13, .07, .08], p: [e * .56, .2, .34], flat: true }); } put(g, ball, C.dark, { s: [.24, .24, .5], p: [0, -.2, 0] }); pipe(g, C.gold, 0, -.2, .1, .248, .12); fin(g, C.dark, [[-.36, -.1], [-.6, .02], [-.6, -.42], [-.36, -.3]]);
      } else if (L < 30) {
        put(g, ball, H, { s: [.38, .34, 1.12], p: [0, .1, -.12] }); nose(g, H, 0, .08, 1.1, .3, .9); nose(g, R, 0, .08, 1.4, .13, .42); put(g, ball, R, { s: [.39, .08, 1.1], p: [0, .1, -.1] }); put(g, ball, D, { s: [.3, .28, .56], p: [0, .3, -.52] });
        wing(g, H, [[.2, .52], [1.18, -.66], [1.18, -.9], [.2, -.76]], .04); wing(g, R, [[.92, -.32], [1.21, -.66], [1.21, -.92], [.92, -.86]], .055, .08); wing(g, R, [[.2, .96], [.62, .66], [.62, .54], [.2, .66]], .12);
        if (top) for (const e of [-1, 1]) fin(g, R, [[-.5, .2], [-.98, 1], [-1.28, 1], [-1.14, .2]], e * .3, -e * .28); else fin(g, R, [[-.42, .36], [-1, 1.12], [-1.3, 1.12], [-1.12, .3]]);
        for (const e of [-1, 1]) { put(g, cube, D, { s: [.18, .26, .6], p: [e * .4, .06, .1] }); pipe(g, C.steel, e * (top ? .2 : .16), .1, -1.12, .17, .34); for (const x of lv > 3 ? [.6, .92] : [.72]) { pipe(g, C.white, e * x, -.12, -.16, .06, .64); nose(g, C.red, e * x, -.12, .24, .06, .18); wing(g, C.red, [[x - .1, -.36], [x + .1, -.36], [x + .1, -.5], [x - .1, -.5]], -.1, .03); } }
        if (top) { put(g, ball, 0x7ad0ff, { s: [.1, .1, .1], p: [0, .16, 1.0], flat: true }); }
      } else {
        const G = GLOW[L]; put(g, ball, H, { s: [.38, .34, .82], p: [0, .1, -.3] }); nose(g, H, 0, .08, .92, .3, 1.24); pipe(g, R, 0, .08, .86, .2, .1); put(g, ball, G, { s: [.08, .08, .12], p: [0, .08, 1.54], flat: true }); put(g, ball, R, { s: [.32, .24, .5], p: [0, .32, -.5] });
        for (const w of [.36, -.36]) { wing(g, w > 0 ? H : R, [[.2, .1], [1.2, -.36], [1.2, -.66], [.2, -.72]], .1, .05, w); }
        for (const e of [-1, 1]) for (const w of [.36, -.36]) { const x = e * 1.2 * Math.cos(w), y = .1 + 1.2 * Math.sin(w); pipe(g, C.steel, x, y, -.12, .065, 1.2); pipe(g, G, x, y, .5, .045, .12).userData.flat = true; pipe(g, R, x, y, -.4, .1, .34); }
        for (const e of [-1, 1]) { pipe(g, D, e * .34, .12, -.72, .2, .74); pipe(g, G, e * .34, .12, -1.1, .15, .04).userData.flat = true; put(g, cube, G, { s: [.03, .03, 1], p: [e * .33, .2, .1], flat: true }).rotation.y = -e * .1; }
        if (top) { const o = put(g, hoop, R, { s: [.98, .98, .5], p: [0, .1, -.5] }); put(g, hoop, C.white, { s: [1.0, 1.0, .16], p: [0, .1, -.5], flat: true }); }
      }
    }
    return g;
  }
  // his head, already in his helmet
  function pilot(t, team) {
    const h = window.FrogArt.parts([0, 0, 0], team), g = new T.Group(), L = look(t), kind = L / 10 | 0; g.add(h.head); h.head.position.set(0, 0, 0); h.lids.forEach((l, i) => { h.head.add(l); l.position.set(...window.FrogArt.PIVOT.lid[i]); });
    const cap = new T.Group(); cap.position.set(0, .56, -.2); cap.rotation.x = -.28; h.head.add(cap); const [H, R] = HULL[L] || [C.white, 0x3f8cf4];
    if (kind === 1 && L < 15) { put(cap, ball, C.leather, { s: [.57, .35, .5], p: [0, .05, 0] }); put(cap, ball, 0xfff3dc, { s: [.61, .14, .55], p: [0, -.04, .02] }); for (const e of [-1, 1]) { put(cap, rod, C.gold, { s: [.17, .1, .17], p: [e * .19, .24, .36] }).rotation.x = 1; put(cap, rod, L === 14 ? C.red : C.glass, { s: [.115, .112, .115], p: [e * .19, .25, .366], flat: true }).rotation.x = 1; put(cap, ball, C.leather, { s: [.12, .3, .2], p: [e * .58, -.24, .12] }); } }
    else if (kind === 3) { const G = GLOW[L]; put(h.head, hoop, G, { s: [.7, .66, .4], p: [0, .5, -.06], flat: true }); put(cap, ball, H, { s: [.5, .3, .42], p: [0, .06, -.08] }); put(cap, ball, R, { s: [.1, .32, .43], p: [0, .07, -.08] }); put(cap, rod, C.steel, { s: [.025, .3, .025], p: [.3, .42, -.1] }); put(cap, ball, G, { s: [.07, .07, .07], p: [.3, .6, -.1], flat: true }); }
    else { put(cap, ball, H, { s: [.61, .41, .55], p: [0, .05, 0] }); put(cap, ball, R, { s: [.12, .42, .56], p: [0, .07, 0] }); if (L === 15) put(h.head, ball, 0xff4a3a, { s: [.6, .23, .36], p: [0, .66, .26] }); else put(cap, ball, L === 25 ? 0x4fb0ff : L === 24 ? C.gold : 0xff9430, { s: [.47, .16, .3], p: [0, .2, .34] }); put(cap, ball, C.white, { s: [.1, .04, .05], p: [-.2, .33, .56], flat: true }); for (const e of [-1, 1]) put(cap, rod, R, { s: [.15, .12, .15], p: [e * .59, -.12, .1] }).rotation.z = Math.PI / 2; }
    return g;
  }
  const seat = t => { const L = look(t), k = L / 10 | 0; return L === 15 ? [0, .24, .18, .66] : k === 1 ? [0, .36, .28, .66] : k === 2 ? [0, .28, .12, .62] : k === 3 ? [0, .3, -.02, .62] : [0, .28, .1, .66]; };
  const size = t => { const L = look(t), m = Math.max(...t); return .86 * (L ? [1, 1.05, 1.1][m - 3] * (L < 15 ? .92 : L === 15 ? .86 : 1) : 1); };
  // where fire comes out: [x, y, z, width, colour]; and where propellers turn
  const jets = t => { const L = look(t), c = GLOW[L] || 0xff7a1c; if (L === 13 || L === 14) return []; if (L === 15) return [[-.56, .16, -.6, .13, c], [.56, .16, -.6, .13, c]]; if (L > 30) return [[-.34, .12, -1.12, .17, c], [.34, .12, -1.12, .17, c]]; if (L) return [[-.17, .1, -1.28, .15, c], [.17, .1, -1.28, .15, c]]; return [[0, .1, -1.16, .2, c]]; };
  const props = t => { const L = look(t); return L === 13 || L === 14 ? [-1.16, -.68, .68, 1.16].map(x => [x, .1, .7, .3]) : []; };
  function shell(k) { const g = new T.Group(), c = [C.dark, C.red, 0x3a4058][k]; put(g, ball, c, { s: [.17, .17, .36], p: [0, 0, 0] }); pipe(g, C.gold, 0, 0, .08, .175, .07); for (const r of [0, 1.571]) { const m = put(g, cube, c, { s: [.42, .03, .16], p: [0, 0, -.36] }); m.rotation.z = r; } if (k === 2) pipe(g, C.gold, 0, 0, -.08, .172, .06); return g; }
  // his place on the ground: a short runway, its lights in the colour of his path
  function runway(kind) { const g = new T.Group(), c = [0x4f9cf8, 0xff9430, 0xf0362c, 0x6ff2ff][kind]; put(g, cube, 0x59647e, { s: [1.06, .1, 1.62], p: [0, .05, 0] }); put(g, cube, 0x465068, { s: [.86, .02, 1.46], p: [0, .105, 0], flat: true }); for (const z of [-.5, 0, .5]) put(g, cube, C.white, { s: [.1, .02, .28], p: [0, .118, z], flat: true }); for (const e of [-1, 1]) for (const z of [-.62, -.2, .2, .62]) put(g, ball, c, { s: [.06, .07, .06], p: [e * .46, .12, z] }); return g; }
  window.JetArt = { hull, pilot, seat, size, look, jets, props, shell, runway, GLOW };
})();
