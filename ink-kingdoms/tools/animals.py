"""Animals: each one is modelled from soft shapes melted together, gets a skeleton, and learns to stand, walk, run, strike and fall.
   Feet follow the ground: a clip's `go` is how far the animal travels in one round, and the game plays it just that fast."""
from kit import *
from clips import q2m, m2q, between, unit, rx, ry, rz, key
from people import qmul
def mixb(V, seg, power=5, side=None, allow=None):
    """weights: every corner follows the bones it is closest to"""
    D = np.zeros((len(V), len(seg)))
    for j, (a, b) in enumerate(seg): a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((V - a) @ d) / max(1e-9, d @ d), 0, 1); D[:, j] = np.linalg.norm(V - (a + t[:, None] * d), axis=1) + .02
    if allow is not None: D = np.where(allow, D, 99)
    W = D ** -power; o = np.argsort(-W, axis=1)[:, :3]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); return np.hstack([o, np.zeros((len(V), 1), int)]), np.hstack([w, np.zeros((len(V), 1))])
class Beast:
    """bones: [(name, parent, place, end)] in the animal's own directions"""
    def __init__(s, name, bones): s.name = name; s.names = [b[0] for b in bones]; s.i = {n: k for k, n in enumerate(s.names)}; s.par = [-1 if b[1] is None else s.i[b[1]] for b in bones]; s.at = np.array([b[2] for b in bones], float); s.end = np.array([b[3] for b in bones], float); s.t = np.array([s.at[k] - (s.at[p] if p >= 0 else 0) for k, p in enumerate(s.par)])
    def skel(s, pk):
        n = len(s.names); inv = np.zeros((n, 16))
        for k in range(n): M = np.eye(4); M[:3, 3] = -s.at[k]; inv[k] = M.T.reshape(16)
        pk.skel(s.name, s.names, s.par, s.t, np.tile([0, 0, 0, 1.], (n, 1)), inv)
    def skin(s, kit, V, F, c, paint=None, tight=None, **k):
        """the soft body"""
        kit.put(V, F, c, smooth=75, grad=.2, **k); m = kit.out[-1]; seg = list(zip(s.at, s.end)); allow = np.ones((len(m.v), len(seg)), bool)
        for j, n in enumerate(s.names):
            if n == 'root': allow[:, j] = False
            if n[:2] in ('f_', 'h_'): allow[:, j] = (m.v[:, 0] * s.at[j][0] > 0) & (m.v[:, 1] < s.at[s.i[n[:3] + '_up']][1] + .12) & (np.sign(m.v[:, 2] - .0) == np.sign(s.at[j][2]))
        m.b, m.w = mixb(m.v, seg, tight or 5, allow=allow)
        if paint: paint(m)
    def frames(s, n): return np.tile([0, 0, 0, 1.], (n, len(s.names), 1)), np.repeat(s.t[None], n, 0)
    def world(s, Q, P):
        R = []; T = []
        for i, p in enumerate(s.par): r = q2m(Q[i]); a = (r, P[i]) if p < 0 else (R[p] @ r, R[p] @ P[i] + T[p]); R.append(a[0]); T.append(a[1])
        return R, T
    def turn(s, Q, n, x=0, y=0, z=0):
        if n in s.i: i = s.i[n]; Q[i] = qmul(Q[i], qmul(ry(y), qmul(rx(x), rz(z))))
    def foot(s, Q, P, leg, at, tilt=0):
        """puts a hoof somewhere. Front knees bend forwards, hind ones back"""
        u, l, f = (s.i[f'{leg}_{b}'] for b in ('up', 'lo', 'ft')); R, T = s.world(Q, P); B = R[s.par[u]]; a, b = np.linalg.norm(s.t[l]), np.linalg.norm(s.t[f]); S = T[u]; d = np.array(at, float) - S; L = np.linalg.norm(d); k = min(L, (a + b) * .9995); k = max(k, abs(a - b) + .02); d /= L; pole = np.array([0, 0, 1. if leg[0] == 'f' else -1.]); n = unit(pole - d * (pole @ d)); x = (a * a + k * k - b * b) / (2 * k); E = S + d * x + n * math.sqrt(max(0, a * a - x * x)); W = S + d * k; Ru = between(s.t[l], E - S); Rl = between(s.t[f], W - E); Q[u] = m2q(B.T @ Ru); Q[l] = m2q(Ru.T @ Rl); Q[f] = m2q(Rl.T @ q2m(rx(tilt)))
def four(b, pk, n=25, rig=None, go=None, duty=.6, lift=.22, phase=None, body=None, name='Walk', fps=24, h0=.0):
    """a gait. go: how far one round carries it, duty: how long each foot stays down, phase: when each foot lands, body(Q, P, u): the rest of it"""
    Q, P = b.frames(n); legs = ['f_l', 'f_r', 'h_l', 'h_r']
    for i in range(n):
        u = i / (n - 1); body(Q[i], P[i], u)
        for L in legs:
            f = b.at[b.i[L + '_ft']]; v = (u - phase[L]) % 1; reach = go * duty
            if v < duty: z = reach * (.5 - v / duty); y = 0; tilt = .0 if v < duty * .8 else (v / duty - .8) * 2.2
            else: w = (v - duty) / (1 - duty); e = w * w * (3 - 2 * w); z = reach * (e - .5); y = lift * math.sin(w * PI) ** .9; tilt = .9 * math.sin(w * PI) ** .8 * (1 - w * .4) + .44 * (1 - w) ** 3
            b.foot(Q[i], P[i], L, f + np.array([0, y, z]), tilt)
    pk.clip(b.name, name, fps, Q, P, go=round(go, 3))
def plant(b, Q, P, move=None):
    for L in ('f_l', 'f_r', 'h_l', 'h_r'): b.foot(Q, P, L, b.at[b.i[L + '_ft']] + (move.get(L, 0) if move else 0))
def quad(name, H, Z, X, hip, neck, head, nose, tail, chest=None):
    """H: how high the back is, Z: front and back legs, X: how far apart"""
    zf, zb = Z; kf = H * .47; fy = H * .11; B = [('root', None, (0, 0, 0), (0, .1, 0)), ('body', 'root', (0, H * .86, zb * .55), (0, H * .86, .05)), ('chest', 'body', (0, H * .86, .05), (0, H * .84, zf)), ('neck', 'chest', neck[0], neck[1]), ('head', 'neck', head, nose), ('tail1', 'body', tail[0], tail[1]), ('tail2', 'tail1', tail[1], tail[2])]
    for s, x in (('l', X), ('r', -X)): B += [(f'f_{s}_up', 'chest', (x, H * .72, zf), (x, kf, zf + .05)), (f'f_{s}_lo', f'f_{s}_up', (x, kf, zf + .05), (x, fy, zf)), (f'f_{s}_ft', f'f_{s}_lo', (x, fy, zf), (x, 0, zf + .1))]; B += [(f'h_{s}_up', 'body', (x, H * .74, zb + .06), (x, kf * 1.04, zb - .02)), (f'h_{s}_lo', f'h_{s}_up', (x, kf * 1.04, zb - .06), (x, fy, zb)), (f'h_{s}_ft', f'h_{s}_lo', (x, fy, zb), (x, 0, zb + .1))]
    return Beast(name, B)
def soft(k): return Kit() if k is None else k
def tubev(k, pts, r): k.tube('body', pts, r, seg=10)
S = math.sin; T2 = 2 * PI
# ---------- horse ----------
def horse(pk):
    b = quad('horse', 1.5, (.56, -.62), .25, .3, [(0, 1.42, .66), (0, 1.95, 1.02)], (0, 1.98, 1.04), (0, 1.66, 1.56), [(0, 1.4, -.86), (0, 1.1, -1.12), (0, .6, -1.2)]); b.skel(pk); e = Kit(); I = b.i
    e.ball('body', (0, 1.17, -.5), (.76, .8, .82)); e.ball('body', (0, 1.14, -.05), (.74, .74, 1.0)); e.ball('body', (0, 1.18, .46), (.72, .84, .72)); e.tube('body', [(0, 1.3, .52), (0, 1.6, .8), (0, 1.94, 1.0)], [.34, .25, .2], seg=10); e.ball('body', (0, 1.97, 1.1), (.42, .46, .5)); e.tube('body', [(0, 1.93, 1.14), (0, 1.76, 1.42), (0, 1.67, 1.58)], [.19, .145, .15], seg=10); e.ball('body', (0, 1.67, 1.56), (.33, .29, .3))
    for s in (1, -1):
        e.tube('body', [(s * .2, 1.15, .54), (s * .25, .72, .6), (s * .25, .45, .57), (s * .25, .2, .56)], [.2, .13, .105, .1], seg=8); e.ball('body', (s * .2, 1.0, .5), (.34, .56, .46)); e.tube('body', [(s * .19, 1.15, -.56), (s * .25, .78, -.68), (s * .25, .46, -.67), (s * .25, .2, -.62)], [.25, .16, .105, .1], seg=8); e.ball('body', (s * .2, 1.02, -.56), (.4, .64, .58))
    V, F = blob(e, .045, 5, .2); k = Kit()
    def paint(m):                                      # darker socks, lighter nose
        y = m.v[:, 1]; z = m.v[:, 2]; m.s[y < .36] = SI['body2']; m.s[(z > 1.5) & (y < 1.85)] = SI['body2']
    b.skin(k, V, F, 'body', paint)
    for L in ('f_l', 'f_r', 'h_l', 'h_r'): x, _, z = b.at[I[L + '_ft']]; k.cyl('hoof', (x, .085, z + .02), .15, .17, top=.115, seg=10, bone=I[L + '_ft'])
    nk, hd = I['neck'], I['head']
    for s in (1, -1): k.ball('#1c1a1e', (s * .185, 2.0, 1.16), (.07, .12, .11), sub=1, bone=hd); k.ball('#ffffff', (s * .215, 2.03, 1.175), .032, sub=1, bone=hd); k.ext('body', [(-.075, 0), (.075, 0), (0, .24)], .07, at=(s * .12, 2.14, .98), rot=(-.1, s * .3, -s * .12), bone=hd); k.ball('#3a2a26', (s * .08, 1.69, 1.69), (.05, .06, .03), sub=1, bone=hd)
    for i in range(7): u = i / 6; p = np.array([0, 1.5 + .66 * u, .5 + .44 * u - .1 * S(u * PI)]); k.ball('mane', p, (.17, .3, .34), sub=1, rot=(-.7, 0, .06 * (-1) ** i), noise=.012, bone=nk if u < .85 else hd)
    k.ball('mane', (0, 2.19, 1.1), (.16, .16, .36), sub=1, rot=(.5, 0, 0), noise=.012, bone=hd); k.tube('mane', [(0, 1.42, -.84), (0, 1.34, -1.06), (0, 1.08, -1.15)], [.07, .11, .13], seg=8, bone=I['tail1']); k.tube('mane', [(0, 1.12, -1.14), (0, .8, -1.2), (0, .48, -1.16), (0, .36, -1.1)], [.13, .15, .11, .02], seg=8, bone=I['tail2']); pk.mesh('horse', k.done(ao=.4), skin=True)
    # what a horse can wear. Each is glued to the bones it lies on
    bd, ch = I['body'], I['chest']
    def wear(n, f): k = Kit(); f(k); pk.mesh('horse_' + n, k.done(ao=.4), skin=True)
    def half(r, y0, z0, z1, w, lo=-.1, n=5, c='team', f=None): return [[(math.sin(a) * (w + .0), y0 + math.cos(a) * r, z0 + (z1 - z0) * j / n) for a in np.linspace(-PI / 2 - lo, PI / 2 + lo, 11)] for j in range(n + 1)]
    def saddle(k):
        k.grid('team', half(.46, 1.14, -.5, .32, .435, .25), .035, bone=bd); k.tube('team2', [(math.sin(a) * .455, 1.14 + math.cos(a) * .48, -.5) for a in np.linspace(-1.8, 1.8, 13)], .028, seg=5, bone=bd); k.grid('belt', [[(math.sin(a) * .3, 1.35 + math.cos(a) * .27 + .1 * (abs(j - 2) / 2) ** 2 * math.cos(a), -.34 + j * .15) for a in np.linspace(-1.5, 1.5, 7)] for j in range(5)], .06, bone=bd); k.tube('belt', [(math.sin(a) * .4, 1.13 + math.cos(a) * .42, .02) for a in np.linspace(0, T2, 19)], .035, seg=5, flat=.5, bone=bd)
        k.both(lambda k: (k.tube('belt', [(.4, 1.24, .05), (.47, .92, .07)], .02, seg=5, bone=bd), k.tube('metal', [(.47, .92, .0), (.5, .78, -.02), (.5, .76, .14), (.47, .92, .12)], .018, seg=5, bone=bd)))
    wear('saddle', saddle)
    def bridle(k): k.tube('belt', [(math.sin(a) * .185, 1.74 + math.cos(a) * .17, 1.44 + math.cos(a) * .12) for a in np.linspace(0, T2, 15)], .022, seg=5, bone=hd); k.tube('belt', [(math.sin(a) * .22, 1.98 + math.cos(a) * .22, 1.02 + math.cos(a) * .04) for a in np.linspace(0, T2, 15)], .022, seg=5, bone=hd); k.both(lambda k: (k.tube('belt', [(.2, 1.72, 1.44), (.215, 1.86, 1.22), (.21, 1.98, 1.03)], .018, seg=5, bone=hd), k.ball('gold', (.19, 1.72, 1.45), .07, sub=1, bone=hd), k.tube('belt', [(.19, 1.7, 1.42), (.3, 1.5, .9), (.17, 1.62, .32)], .016, seg=5, bone=nk)))
    wear('bridle', bridle)
    def trapper(k):                                    # a knight's long horse coat
        fold = lambda a, z: .03 * S(z * 11) * max(0, abs(a) - 1)
        for z0, z1, bone, n in ((-.98, -.02, bd, 7), (-.04, .8, ch, 6)): k.grid('team', [[((S(a) * (.46 + fold(a, z)) if abs(a) < 1.57 else math.copysign(.46 + fold(a, z) + (abs(a) - 1.57) * .08, a)), 1.14 + (math.cos(a) * .48 if abs(a) < 1.57 else -(abs(a) - 1.57) * .72), z) for a in np.linspace(-2.5, 2.5, 15)] for z in np.linspace(z0, z1, n)], .035, bone=bone); k.both(lambda k: k.tube('team2', [(.54 + fold(2.5, z), .48, z) for z in np.linspace(z0, z1, n)], .04, seg=5, bone=bone))
        k.grid('team', [[(S(a) * .5, 1.34 + math.cos(a) * .3 - .55 * j / 3, .82 + .02 * j) for a in np.linspace(-1.9, 1.9, 9)] for j in range(4)], .035, bone=ch); k.grid('team', [[(S(a) * r, y + math.cos(a) * r * .9, z + math.cos(a) * -.1) for a in np.linspace(-2.2, 2.2, 9)] for r, y, z in ((.4, 1.38, .62), (.31, 1.6, .8), (.26, 1.84, .96))], .035, bone=nk); k.grid('team', [[(S(a) * .47, 1.14 + math.cos(a) * .48, -.96 - .04 * j) for a in (-1.5, -.7, 0, .7, 1.5)] if j == 0 else [(S(a) * .44, 1.14 + math.cos(a) * .3 - .6 * j / 3, -1.0) for a in (-1.5, -.7, 0, .7, 1.5)] for j in range(4)], .035, bone=bd)
    wear('trapper', trapper)
    def chanfron(k): k.grid('metal', [[(S(a) * r, y + math.cos(a) * r * .6, z + math.cos(a) * r * .6) for a in np.linspace(-1.5, 1.5, 7)] for r, y, z in ((.19, 1.68, 1.58), (.175, 1.78, 1.4), (.25, 1.99, 1.13), (.24, 2.12, .99))], .035, bone=hd); k.lathe('gold', [(.05, 0), (.03, .16), (0, .3)], at=(0, 2.1, 1.3), rot=(.8, 0, 0), seg=6, bone=hd)
    wear('chanfron', chanfron)
    def plates(k):                                     # lamellar horse armour
        side = lambda a, r: (S(a) * r if a < 1.57 else r + (a - 1.57) * .1, 1.14 + (math.cos(a) * r * 1.03 if a < 1.57 else -(a - 1.57) * .5))
        for j in range(4):
            a = .5 + j * .46
            for z0, z1, bone in ((-.95, -.02, bd), (-.0, .7, ch)): k.both(lambda k: k.grid('coat2' if j % 2 else 'coat2*.82', [[(*side(a + v * .55, .49 + .03 * v + .006 * j), z) for v in (0, .5, 1)][::-1] for z in np.linspace(z0, z1, 5)], .035, bone=bone))
            k.grid('coat2' if j % 2 else 'coat2*.82', [[(S(b) * (.48 + .02 * v), 1.46 - j * .2 - v * .23, .6 + math.cos(b) * (.24 + .03 * v)) for b in np.linspace(-1.5, 1.5, 9)] for v in (0, 1)], .035, bone=ch)
        for j in range(3): r, y, z = ((.36, 1.5, .7), (.3, 1.68, .84), (.26, 1.86, .95))[j]; k.grid('coat2*.82' if j % 2 else 'coat2', [[(S(a) * (r + .05 * v), y + math.cos(a) * r * .85 - .1 * v, z - .1 * math.cos(a) - .1 * v) for a in np.linspace(-2, 2, 9)] for v in (1, 0)], .04, bone=nk)
        k.grid('team', half(.5, 1.14, -.52, .34, .46, .0), .04, bone=bd)
    wear('plates', plates)
    def bags(k): k.both(lambda k: (k.box('belt', (.5, 1.1, -.56), (.16, .34, .36), r=.05, seg=2, bone=bd), k.box('belt*1.2', (.585, 1.2, -.56), (.03, .16, .3), r=.02, bone=bd), k.ball('gold', (.605, 1.13, -.56), .05, sub=1, bone=bd))); k.cyl('cloth', (0, 1.63, -.55), .14, .74, rot=(0, 0, PI / 2), seg=10, bone=bd); [k.cyl('belt', (x, 1.63, -.55), .15, .05, rot=(0, 0, PI / 2), seg=10, bone=bd) for x in (-.2, .2)]
    wear('bags', bags)
    def fringe(k): [k.ball(['team', 'gold'][i % 2], (S(a) * .47, 1.5 + math.cos(a) * .42 - .28, .62 + .16 * math.cos(a)), .1, sub=1, bone=ch) for i, a in enumerate(np.linspace(-2.2, 2.2, 9))]; [k.ball(['gold', 'team'][i % 2], (S(a) * .22, 1.98 + math.cos(a) * .2, 1.07), .075, sub=1, bone=hd) for i, a in enumerate(np.linspace(-1.6, 1.6, 7))]
    wear('beads', fringe)
    moves(b, pk, go=(1.75, 3.5), head=.22)
def moves(b, pk, go, head=.2, lift=(.24, .34), gallop=True, graze=True, attack=True, n=(25, 15)):
    tail = lambda Q, u, a=1.: (b.turn(Q, 'tail1', x=-.06 * a + .05 * a * S(u * T2), z=.12 * a * S(u * T2)), b.turn(Q, 'tail2', x=.07 * a * S(u * T2 - 1), z=.16 * a * S(u * T2 - 1)))
    # standing: breathing, the tail flicks, the head looks about
    N = 97; Q, P = b.frames(N)
    for i in range(N): u = i / (N - 1); P[i, 1, 1] += .006 * S(u * T2 * 2); b.turn(Q[i], 'neck', x=.03 * S(u * T2), y=.1 * S(u * T2)); b.turn(Q[i], 'head', x=.04 * S(u * T2 * 2), y=.1 * S(u * T2 + .6)); tail(Q[i], u * 3, .9 if .3 < u < .9 else .5); plant(b, Q[i], P[i])
    for i in range(N): Q[i] = Q[i] / np.linalg.norm(Q[i], axis=1, keepdims=True)
    Q[-1] = Q[0]; pk.clip(b.name, 'Idle', 24, Q, P)
    def walk(Q, P, u): P[1, 1] += .025 * S(u * 2 * T2) - .015; b.turn(Q, 'body', z=.02 * S(u * T2), y=.025 * S(u * T2)); b.turn(Q, 'chest', y=-.05 * S(u * T2)); b.turn(Q, 'neck', x=head * .5 * S(u * 2 * T2 + 1)); b.turn(Q, 'head', x=-head * .35 * S(u * 2 * T2 + 1)); tail(Q, u)
    four(b, pk, n[0], go=go[0], duty=.62, lift=lift[0], phase={'h_l': 0, 'f_l': .25, 'h_r': .5, 'f_r': .75}, body=walk, name='Walk')
    if gallop:
        def run(Q, P, u): P[1, 1] += .1 * S(u * T2 - .6) + .02; b.turn(Q, 'body', x=.14 * S(u * T2 + .9)); b.turn(Q, 'chest', x=-.13 * S(u * T2 + .5)); b.turn(Q, 'neck', x=.2 - head * .9 * S(u * T2 + .4)); b.turn(Q, 'head', x=-.12 + head * .7 * S(u * T2 + .4)); b.turn(Q, 'tail1', x=.75 + .15 * S(u * T2)); b.turn(Q, 'tail2', x=.35 * S(u * T2 - 1.2), z=.1 * S(u * T2))
        four(b, pk, n[1], go=go[1], duty=.36, lift=lift[1], phase={'h_l': .0, 'h_r': .12, 'f_l': .42, 'f_r': .55}, body=run, name='Gallop')
    if graze:
        N = 121; Q, P = b.frames(N)
        for i in range(N): u = i / (N - 1); d = float(key(u, [(0, 0), (.18, 1), (.75, 1), (.95, 0), (1, 0)])); nib = S(u * 60) * .05 * d; b.turn(Q[i], 'neck', x=1.25 * d + nib * .4); b.turn(Q[i], 'head', x=-.25 * d + nib); b.turn(Q[i], 'chest', x=.1 * d); tail(Q[i], u * 4, .7); plant(b, Q[i], P[i], {'f_l': np.array([0, 0, .12 * d])})
        pk.clip(b.name, 'Graze', 24, Q, P)
    if attack:                                         # crouch, spring, bite
        N = 22; Q, P = b.frames(N)
        for i in range(N):
            t = i / 24; d = float(key(t, [(0, 0), (.2, -1), (.36, 1), (.52, .8), (.88, 0)])); j = float(key(t, [(0, 0), (.24, 0), (.36, 1), (.5, .2), (.6, 0), (.9, 0)])); P[i, 1, 2] += .34 * d; P[i, 1, 1] += -.1 * (d < 0) * -d * -1 if False else (-.12 * abs(min(0, d)) + .12 * j); b.turn(Q[i], 'body', x=-.3 * j + .08 * min(0, d)); b.turn(Q[i], 'neck', x=.5 * max(0, d) - .3 * max(0, -d)); b.turn(Q[i], 'head', x=-.3 * max(0, d) - .2 * max(0, -d)); b.turn(Q[i], 'jaw', x=.75 * float(key(t, [(0, 0), (.16, .6), (.3, 1), (.4, 0), (.9, 0)]))); b.turn(Q[i], 'tail1', x=.4 * max(0, d))
            plant(b, Q[i], P[i], {L: np.array([0, (.34 if L[0] == 'f' else 0) * j, .4 * max(0, d) * (L[0] == 'f')]) for L in ('f_l', 'f_r', 'h_l', 'h_r')})
        pk.clip(b.name, 'Attack', 24, Q, P, hit=.36)
    # falling over, legs going stiff
    N = 30; Q, P = b.frames(N); H = b.at[1][1]; wide = .36
    for i in range(N):
        t = i / 24; d = float(key(t, [(0, 0), (.3, .25), (.72, 1), (1.3, 1)])); bump = .05 * S(max(0, t - .72) * 18) * math.exp(-max(0, t - .72) * 7) * (t > .72); plant(b, Q[i], P[i], {'f_l': np.array([0, .2 * d, .1 * d]), 'h_l': np.array([0, .2 * d, -.1 * d])}); P[i, 0] = [-.35 * d * H, wide * d + bump, 0]; Q[i, 0] = rz(1.5 * d); b.turn(Q[i], 'neck', x=.35 * d, y=.0); b.turn(Q[i], 'head', x=.1 * d, z=-.1 * d)
    pk.clip(b.name, 'Fall', 24, Q, P)
# ---------- wolf, lion ----------
def hunter(pk, name, lion):
    h = 1.25; b = quad(name, h, (.6, -.66), .24, .3, [(0, 1.15, .64), (0, 1.36, .96)], (0, 1.38, .98), (0, 1.26, 1.5), [(0, 1.1, -.84), (0, 1.12 if not lion else .9, -1.3), (0, .95 if not lion else .62, -1.72)]); jaw = (0, 1.24, 1.1); b = Beast(name, [(n, None if b.par[i] < 0 else b.names[b.par[i]], b.at[i], b.end[i]) for i, n in enumerate(b.names)] + [('jaw', 'head', jaw, (0, 1.14, 1.5))]); b.skel(pk); I = b.i; e = Kit()
    e.ball('body', (0, .96, -.52), (.62, .62, .76)); e.ball('body', (0, .96, -.05), (.58 if not lion else .66, .58, .94)); e.ball('body', (0, 1.0, .46), (.68, .76, .72)); e.tube('body', [(0, 1.06, .5), (0, 1.22, .78), (0, 1.36, .98)], [.33, .29, .26], seg=10); e.ball('body', (0, 1.42, 1.04), (.62, .56, .58)); m = .17 if not lion else .2; e.tube('body', [(0, 1.36, 1.16), (0, 1.3, 1.42), (0, 1.29, 1.54)], [.2, m, m * .84], seg=10)
    if lion: e.ball('body', (0, 1.3, 1.42), (.42, .32, .36))
    for s in (1, -1): e.tube('body', [(s * .2, 1.0, .58), (s * .24, .6, .63), (s * .24, .34, .6), (s * .24, .14, .6)], [.19, .135, .115, .115], seg=8); e.ball('body', (s * .24, .1, .68), (.27, .2, .4)); e.tube('body', [(s * .18, .98, -.58), (s * .24, .66, -.68), (s * .24, .36, -.74), (s * .24, .14, -.66)], [.24, .17, .11, .115], seg=8); e.ball('body', (s * .24, .1, -.58), (.27, .2, .4))
    V, F = blob(e, .045, 4, .2); k = Kit()
    def paint(m): y, z = m.v[:, 1], m.v[:, 2]; m.s[(m.n[:, 1] < -.35) | (y < .2) | ((z > 1.3) & (y < 1.3))] = SI['body2']
    b.skin(k, V, F, 'body', paint); hd = I['head']; jw = I['jaw']
    k.ball('#1c1a1e', (0, 1.35, 1.57 if not lion else 1.56), (.14, .1, .1), sub=1, bone=hd); k.box('body2', (0, 1.16, 1.36), (.25, .07, .38), r=.03, seg=2, bone=jw); k.box('#8a2a2a', (0, 1.2, 1.36), (.18, .03, .34), r=.01, bone=jw)
    for s in (1, -1):
        k.ball('#1c1a1e', (s * .2, 1.5, 1.27), (.1, .12, .07), sub=1, bone=hd); k.ball('glow', (s * .205, 1.505, 1.295), (.055, .075, .05), sub=1, bone=hd); k.box('body*.6', (s * .2, 1.585, 1.28), (.2, .05, .08), rot=(0, 0, s * .3), r=.02, bone=hd); k.lathe('#f6f0e0', [(.032, 0), (0, -.13)][::-1], at=(s * .1, 1.2, 1.5), seg=6, bone=hd); k.lathe('#f6f0e0', [(.028, 0), (0, .1)], at=(s * .085, 1.18, 1.5), seg=6, bone=jw)
        if lion: k.ball('body', (s * .3, 1.74, 1.02), (.22, .22, .12), sub=1, bone=hd)
        else: k.ext('body', [(-.12, 0), (.12, 0), (.02, .34)], .09, at=(s * .2, 1.62, .98), rot=(-.1, s * .35, -s * .12), bone=hd); k.ext('#5a3a3a', [(-.07, .03), (.07, .03), (.015, .24)], .02, at=(s * .205, 1.63, 1.035), rot=(-.1, s * .35, -s * .12), bone=hd)
        for z in (.68, -.58):
            for x in (-.08, 0, .08): k.lathe('#2a2628', [(.026, 0), (0, .1)], at=(s * .24 + x, .06, z + .17), rot=(1.9, 0, 0), seg=5, bone=I[('f_' if z > 0 else 'h_') + ('l' if s > 0 else 'r') + '_ft'])
    if lion:
        for r, y, z, n, c, bn in ((.52, 1.34, .74, 13, 'mane*.8', 'neck'), (.46, 1.4, .92, 12, 'mane', 'neck'), (.36, 1.5, 1.04, 10, 'mane*1.12', 'head')):
            for i in range(n): a = i / n * T2; k.ball(c, (S(a) * r, y + math.cos(a) * r * .95 - .05, z), (.32, .36, .3), sub=1, noise=.02, rot=(0, 0, -a), bone=I[bn])
        k.tube('body', [(0, 1.1, -.84), (0, 1.02, -1.1), (0, .9, -1.3)], [.09, .07, .06], seg=7, bone=I['tail1']); k.tube('body', [(0, .9, -1.3), (0, .7, -1.5), (0, .66, -1.7)], [.06, .05, .045], seg=7, bone=I['tail2']); k.ball('mane', (0, .66, -1.78), (.22, .22, .32), sub=1, noise=.015, bone=I['tail2'])
    else:
        for i in range(8): u = i / 7; k.ball('mane', (0, 1.3 + .22 * S(u * PI * .9) - .03 * u, .86 - u * 1.35), (.34 - .1 * u, .28, .4), sub=1, rot=(-.5, 0, 0), noise=.02, bone=I['neck'] if u < .2 else I['chest'] if u < .65 else I['body'])
        for s in (1, -1): k.ball('mane', (s * .28, 1.28, .98), (.2, .36, .3), sub=1, noise=.015, bone=hd); k.ball('body2', (s * .18, .98, .72), (.3, .44, .3), sub=1, noise=.015, bone=I['chest'])
        k.tube('mane', [(0, 1.08, -.82), (0, 1.14, -1.06), (0, 1.12, -1.3)], [.1, .17, .2], seg=8, bone=I['tail1']); k.tube('mane', [(0, 1.13, -1.26), (0, 1.06, -1.5), (0, .96, -1.72)], [.2, .17, .03], seg=8, bone=I['tail2'])
    k.tube('team', [(S(a) * .36, 1.16 + math.cos(a) * .33, .74 - .1 * math.cos(a)) for a in np.linspace(0, T2, 21)], .075, seg=7, bone=I['neck']) if not lion else k.grid('team', [[(S(a) * .37, .95 + math.cos(a) * .42, z) for a in np.linspace(-1.6, 1.6, 9)] for z in (-.4, -.1, .2)], .04, bone=I['body'])
    if not lion: [k.lathe('gold', [(.05, 0), (0, .16)], at=(S(a) * .42, 1.16 + math.cos(a) * .4, .72), rot=(0, 0, -a), seg=6, bone=I['neck']) for a in np.linspace(0, T2, 10)[:-1]]
    else: [k.tube('gold', [(S(a) * .39, .95 + math.cos(a) * .44, z) for a in np.linspace(-1.6, 1.6, 9)], .025, seg=5, bone=I['body']) for z in (-.4, .2)]
    pk.mesh(name, k.done(ao=.4), skin=True); moves(b, pk, go=(1.5, 3.3), head=.16, lift=(.17, .26), graze=False)
# ---------- cow, sheep ----------
def cow(pk):
    b = quad('cow', 1.25, (.5, -.56), .24, .3, [(0, 1.1, .62), (0, 1.2, .92)], (0, 1.24, .9), (0, 1.02, 1.42), [(0, 1.16, -.82), (0, .85, -.94), (0, .45, -.94)]); b.skel(pk); e = Kit(); I = b.i
    e.ball('body', (0, .93, -.46), (.78, .74, .78)); e.ball('body', (0, .9, 0), (.82, .76, 1.0)); e.ball('body', (0, .95, .42), (.74, .78, .7)); e.tube('body', [(0, 1.02, .5), (0, 1.16, .8), (0, 1.24, .95)], [.3, .24, .22], seg=10); e.ball('body', (0, 1.24, 1.02), (.46, .44, .5)); e.tube('body', [(0, 1.2, 1.1), (0, 1.06, 1.38)], [.2, .19], seg=10)
    for s in (1, -1): e.tube('body', [(s * .22, .8, .5), (s * .24, .2, .5)], [.17, .11], seg=8); e.tube('body', [(s * .22, .8, -.56), (s * .24, .2, -.56)], [.2, .11], seg=8)
    V, F = blob(e, .05, 5, .2); k = Kit()
    def paint(m): v = m.v; m.s[(np.sin(v[:, 2] * 4.1 + 1) + np.sin(v[:, 1] * 5.3 + v[:, 0] * 3.7 + 2) > .55) & (v[:, 1] > .5)] = SI['body2']; q = (v[:, 2] > 1.3) & (v[:, 1] < 1.25); m.s[q] = SI['skin']
    b.skin(k, V, F, 'body', paint); hd = I['head']
    for s in (1, -1): k.ball('#1c1a1e', (s * .2, 1.3, 1.14), (.07, .1, .09), sub=1, bone=hd); k.ball('body2', (s * .32, 1.32, .94), (.26, .12, .1), sub=1, rot=(0, 0, s * -.2), bone=hd); k.tube('#efe6d2', [(s * .14, 1.42, .96), (s * .27, 1.5, .98), (s * .3, 1.62, 1.02)], [.045, .04, .01], seg=6, bone=hd); k.ball('#6a4a46', (s * .08, 1.1, 1.475), (.05, .05, .03), sub=1, bone=hd)
    for L in ('f_l', 'f_r', 'h_l', 'h_r'): x, _, z = b.at[I[L + '_ft']]; k.cyl('hoof', (x, .08, z), .135, .16, top=.115, seg=9, bone=I[L + '_ft'])
    k.ball('#f2b8b0', (0, .6, -.42), (.3, .2, .3), sub=1, bone=I['body']); k.tube('body', [(0, 1.14, -.82), (0, 1.0, -.92), (0, .82, -.95)], .035, seg=6, bone=I['tail1']); k.tube('body', [(0, .84, -.95), (0, .55, -.95)], .03, seg=6, bone=I['tail2']); k.ball('body2', (0, .47, -.95), (.12, .22, .12), sub=1, bone=I['tail2']); k.cyl('gold', (0, .88, .84), .07, .12, top=.045, seg=8, bone=I['neck']); k.tube('belt', [(S(a) * .25, 1.08 + math.cos(a) * .24, .76 - .08 * math.cos(a)) for a in np.linspace(0, T2, 15)], .028, seg=5, bone=I['neck']); pk.mesh('cow', k.done(ao=.4), skin=True)
    k = Kit()                                          # a sheep on the same skeleton: a ball of wool
    for i, (x, y, z, r) in enumerate([(0, .95, -.42, .8), (0, .98, 0, .84), (0, .97, .38, .78), (.24, .82, -.25, .6), (-.24, .82, -.25, .6), (.24, .82, .2, .6), (-.24, .82, .2, .6), (0, 1.14, .56, .5), (.16, 1.2, -.2, .5), (-.16, 1.2, .1, .5), (0, .9, -.7, .5)]): k.ball('fur', (x, y, z), (r, r * .9, r), sub=2, noise=.03, bone=I['chest'] if z > .3 else I['body'])
    k.ball('mane', (0, 1.22, 1.0), (.36, .4, .4), sub=2, bone=hd); k.ball('mane', (0, 1.1, 1.2), (.27, .27, .34), sub=2, bone=hd); k.ball('fur', (0, 1.42, .94), (.36, .26, .34), sub=1, noise=.03, bone=hd)
    for s in (1, -1): k.ball('#ffffff', (s * .15, 1.27, 1.14), (.09, .1, .08), sub=1, bone=hd); k.ball('#1c1a1e', (s * .16, 1.27, 1.18), (.05, .065, .05), sub=1, bone=hd); k.ball('mane', (s * .28, 1.26, .94), (.28, .11, .12), sub=1, rot=(0, 0, s * -.35), bone=hd)
    for L in ('f_l', 'f_r', 'h_l', 'h_r'): x, _, z = b.at[I[L + '_ft']]; k.cyl('mane', (x, .32, z), .085, .62, top=.1, seg=8, bone=I[L + '_lo']); k.cyl('hoof', (x, .06, z), .1, .12, seg=8, bone=I[L + '_ft'])
    k.ball('fur', (0, .98, -.96), (.18, .22, .2), sub=1, noise=.02, bone=I['tail1']); pk.mesh('sheep', k.done(ao=.35), skin=True); moves(b, pk, go=(1.2, 2.5), head=.14, lift=(.14, .2), gallop=False, attack=False)
# ---------- eagle, dragon ----------
def flyer(pk, name, dragon):
    Y = 1.3; W = [(.32, 1.56, .2), (1.15, 1.72, .22), (2.1, 1.66, -.02), (3.0, 1.5, -.5)] if not dragon else [(.3, 1.6, .25), (1.1, 2.0, .3), (2.2, 1.86, .1), (3.1, 1.5, -.5)]
    nk = [(0, 1.5, .55), (0, 1.75, .85), (0, 1.8, 1.45)] if not dragon else [(0, 1.45, .6), (0, 1.9, 1.05), (0, 2.1, 1.3)]; B = [('root', None, (0, 0, 0), (0, .1, 0)), ('body', 'root', (0, Y, -.1), (0, Y + .1, .4)), ('neck', 'body', nk[0], nk[1]), ('head', 'neck', nk[1], nk[2]), ('jaw', 'head', (0, nk[1][1] - .03, nk[1][2] + .2), (0, nk[1][1] - .1, nk[1][2] + .6)), ('tail1', 'body', (0, 1.25, -.65), (0, 1.2, -1.3)), ('tail2', 'tail1', (0, 1.2, -1.3), (0, 1.15, -2.0)), ('tail3', 'tail2', (0, 1.15, -2.0), (0, 1.1, -2.7))]
    for s, q in (('l', 1), ('r', -1)):
        m = lambda p: (p[0] * q, p[1], p[2])
        for i in range(3): B.append((f'w{i}_{s}', 'body' if i == 0 else f'w{i - 1}_{s}', m(W[i]), m(W[i + 1])))
        B += [(f'leg_{s}', 'body', (q * .25, 1.0, -.15), (q * .27, .6, -.1)), (f'claw_{s}', f'leg_{s}', (q * .27, .6, -.1), (q * .28, .2, .05))]
    b = Beast(name, B); b.skel(pk); I = b.i; k = Kit(); e = Kit()
    def one(nm, **o): return dict(bone=I[nm], **o)
    if not dragon:
        e.ball('body', (0, 1.3, -.1), (.84, .86, 1.5)); e.ball('body', (0, 1.42, .36), (.72, .76, .7)); e.tube('body', [(0, 1.46, .5), (0, 1.72, .84)], [.32, .27], seg=10); V, F = blob(e, .06, 4, .28)
        def paint(m): m.s[(m.v[:, 2] > .56) & (m.v[:, 1] > 1.5)] = SI['hat']; q = (m.n[:, 1] < -.1) & (m.s == SI['body']); m.s[q] = SI['body2']
        k.put(V, F, 'body', smooth=75, grad=.2); m = k.out[-1]; allow = np.zeros((len(m.v), len(B)), bool); allow[:, [I['body'], I['neck'], I['tail1']]] = True; m.b, m.w = mixb(m.v, list(zip(b.at, b.end)), 5, allow=allow); paint(m)
        k.ball('hat', (0, 1.84, .98), (.62, .6, .66), **one('head')); [k.ball('hat', (S(a) * .22, 1.72 + math.cos(a) * .2, .68 - i * .0), (.24, .2, .46), sub=1, rot=(.5, 0, 0), noise=.015, **one('head')) for i, a in enumerate(np.linspace(-2, 2, 7))]
        k.tube('gold', [(0, 1.84, 1.24), (0, 1.84, 1.5), (0, 1.74, 1.66), (0, 1.58, 1.68)], [.17, .14, .09, .01], seg=8, **one('head')); k.box('gold*.85', (0, 1.7, 1.38), (.17, .07, .3), r=.03, taper=(1.1, 1), **one('jaw'))
        for s in (1, -1): k.ball('#1c1a1e', (s * .24, 1.9, 1.2), (.09, .13, .12), sub=1, **one('head')); k.ball('#ffd54a', (s * .265, 1.9, 1.215), (.05, .1, .09), sub=1, **one('head')); k.ball('#1c1a1e', (s * .285, 1.9, 1.225), (.03, .055, .05), sub=1, **one('head')); k.box('hat*.9', (s * .23, 1.99, 1.2), (.13, .05, .26), rot=(.25, s * -.15, s * .3), r=.02, **one('head'))
        k.grid('team', [[(S(a) * r, y + math.cos(a) * r * .95, z - .12 * math.cos(a)) for a in np.linspace(-PI, PI, 15)] for r, y, z in ((.38, 1.5, .48), (.34, 1.58, .62))], .05, **one('neck')); k.ext('gold', [(0, .16), (.05, .05), (.15, .05), (.07, -.03), (.1, -.14), (0, -.07), (-.1, -.14), (-.07, -.03), (-.15, .05), (-.05, .05)], .05, at=(0, 1.2, .78), rot=(.35, 0, 0), **one('neck'))
        for i in range(7): a = (i - 3) * .2; k.ext('hat', [(-.1, 0), (.1, 0), (.14, .8), (0, .98), (-.14, .8)], .045, at=(S(a) * .1, 1.22 - abs(a) * .1, -.66), rot=(-PI / 2 - .08, a, 0), **one('tail1'))
        for s, q in (('l', 1), ('r', -1)):
            k.tube('body', [(q * .25, 1.05, -.15), (q * .28, .66, -.08)], [.2, .12], seg=8, **one('leg_' + s)); k.tube('gold', [(q * .28, .68, -.08), (q * .28, .36, .0)], .055, seg=6, **one('claw_' + s))
            for a in (-.5, 0, .5, PI): k.tube('gold', [(q * .28, .38, 0), (q * .28 + S(a) * .17, .36, math.cos(a) * .2), (q * .28 + S(a) * .25, .24, math.cos(a) * .28)], [.045, .045, .03], seg=5, **one('claw_' + s)); k.lathe('#2a2628', [(.03, 0), (0, .13)], at=(q * .28 + S(a) * .25, .25, math.cos(a) * .28), rot=(PI - .5 * math.cos(a), 0, 0), seg=5, **one('claw_' + s))
            def feather(x, z, L, w, c, bone, tilt=0., y=1.6, droop=0): k.ext(c, [(-w / 2, 0), (w / 2, 0), (w * .56, L * .75), (w * .1, L), (-w * .5, L * .8)], .035, at=(q * x, y, z), rot=(-PI / 2, q * tilt, 0), r=.008, bone=bone)
            for i in range(3): a, c_ = W[i], W[i + 1]; k.tube('body', [(q * a[0], a[1], a[2]), (q * (a[0] + c_[0]) / 2, (a[1] + c_[1]) / 2 + .02, (a[2] + c_[2]) / 2 + .03), (q * c_[0], c_[1], c_[2])], [.15 - i * .035, .14 - i * .035, .11 - i * .04], seg=7, flat=.6, **one(f'w{i}_{s}'))
            for i in range(5): u = i / 5; feather(.3 + u * .9, .14, .95, .25, 'body*.85' if i % 2 else 'body', I['w0_' + s], .0, 1.57 + u * .14); feather(.3 + u * .9, .2, .5, .25, 'body*1.15', I['w0_' + s], 0, 1.63 + u * .13)
            for i in range(5): u = i / 5; feather(1.18 + u * .95, .14 - u * .12, 1.0, .26, 'body*.85' if i % 2 else 'body', I['w1_' + s], -.08 - u * .12, 1.7 - u * .04); feather(1.18 + u * .95, .2 - u * .15, .5, .26, 'body*1.15', I['w1_' + s], -.08, 1.76 - u * .06)
            for i in range(7): u = i / 6; feather(2.1 + u * .78, .0 - u * .42, 1.15 - .2 * u, .22, 'mane' if i > 1 else 'body*.85', I['w2_' + s], -.25 - u * .75, 1.66 - u * .14)
        flap = dict(up=.75, dn=-.6)
    else:
        e.ball('body', (0, 1.25, -.1), (.84, .8, 1.5)); e.ball('body', (0, 1.32, .38), (.78, .8, .7)); e.tube('body', [(0, 1.4, .5), (0, 1.66, .85), (0, 1.95, 1.05), (0, 2.1, 1.2)], [.32, .26, .22, .22], seg=10); e.tube('body', [(0, 1.25, -.6), (0, 1.2, -1.3), (0, 1.15, -2), (0, 1.1, -2.7)], [.33, .22, .14, .05], seg=10); e.ball('body', (0, 2.14, 1.26), (.52, .48, .56)); e.tube('body', [(0, 2.12, 1.4), (0, 2.08, 1.72)], [.2, .16], seg=10)
        for s in (1, -1): e.tube('body', [(s * .24, 1.1, -.15), (s * .34, .72, .0), (s * .3, .46, -.14), (s * .3, .28, -.05)], [.24, .17, .1, .1], seg=8); e.ball('body', (s * .3, .24, .06), (.25, .17, .38))
        V, F = blob(e, .055, 4, .28); k.put(V, F, 'body', smooth=75, grad=.2); m = k.out[-1]; allow = np.zeros((len(m.v), len(B)), bool); allow[:, [I[n] for n in ('body', 'neck', 'head', 'tail1', 'tail2', 'tail3', 'leg_l', 'leg_r', 'claw_l', 'claw_r')]] = True
        for n in ('leg_l', 'claw_l'): allow[:, I[n]] = (m.v[:, 0] > 0) & (m.v[:, 1] < 1.05) & (m.v[:, 2] > -.6)
        for n in ('leg_r', 'claw_r'): allow[:, I[n]] = (m.v[:, 0] < 0) & (m.v[:, 1] < 1.05) & (m.v[:, 2] > -.6)
        m.b, m.w = mixb(m.v, list(zip(b.at, b.end)), 5, allow=allow); m.s[(m.n[:, 1] < -.3) & (m.v[:, 1] > .7) | ((m.n[:, 2] > .55) & (m.v[:, 2] < 1.1) & (m.v[:, 2] > .3))] = SI['body2']
        k.box('body', (0, 1.98, 1.58), (.28, .09, .42), r=.035, seg=2, **one('jaw')); k.box('#c0402a', (0, 2.03, 1.58), (.2, .03, .36), r=.01, **one('jaw'))
        for s in (1, -1):
            k.ball('#1c1a1e', (s * .2, 2.22, 1.44), (.1, .13, .1), sub=1, **one('head')); k.ball('glow', (s * .215, 2.225, 1.465), (.06, .09, .07), sub=1, **one('head')); k.box('body*.7', (s * .2, 2.31, 1.44), (.16, .06, .2), rot=(.2, 0, s * .35), r=.02, **one('head')); k.tube('gold', [(s * .15, 2.3, 1.14), (s * .22, 2.5, .95), (s * .2, 2.6, .68), (s * .26, 2.72, .5)], [.07, .06, .045, .01], seg=6, **one('head')); k.tube('team', [(s * .13, 2.08, 1.84), (s * .3, 2.0, 1.96), (s * .42, 1.82, 1.84), (s * .5, 1.7, 1.6)], [.03, .028, .024, .01], seg=5, **one('head')); k.ball('#1c1a1e', (s * .07, 2.15, 1.88), (.05, .04, .03), sub=1, **one('head'))
            for j in range(3): k.lathe('#f6f0e0', [(.025, 0), (0, .09)], at=(s * .12, 2.02, 1.5 + j * .11), seg=5, **one('jaw'))
        for i in range(6): a = i / 5 * PI - PI / 2; k.ball('mane', (S(a) * .22, 2.06 + math.cos(a) * .16, .98), (.16, .18, .4), sub=1, rot=(.35, a * .3, 0), noise=.012, **one('head'))
        spine = [(1.62, .5, 'neck'), (1.84, .76, 'neck'), (1.72, .24, 'body'), (1.68, -.02, 'body'), (1.66, -.28, 'body'), (1.6, -.54, 'body'), (1.5, -.84, 'tail1'), (1.42, -1.14, 'tail1'), (1.36, -1.44, 'tail2'), (1.3, -1.74, 'tail2'), (1.24, -2.04, 'tail3')]
        for i, (y, z, n) in enumerate(spine): k.ext('team', [(-.16, 0), (.14, 0), (-.16, .32 - i * .014)], .06, at=(0, y - .06, z), rot=(0, -PI / 2, 0), **one(n))
        k.ext('team', [(-.05, 0), (.05, 0), (.28, .3), (.05, .24), (0, .6), (-.05, .24), (-.28, .3)], .05, at=(0, 1.12, -2.55), rot=(-PI / 2, 0, 0), **one('tail3'))
        for s, q in (('l', 1), ('r', -1)):
            for a in (-.35, 0, .35): k.lathe('gold', [(.04, 0), (0, .16)], at=(q * .3 + S(a) * .14, .2, .2), rot=(1.9, a, 0), seg=5, **one('claw_' + s))
            for i in range(3): a, c_ = W[i], W[i + 1]; k.tube('body', [(q * a[0], a[1], a[2]), (q * c_[0], c_[1], c_[2])], [.12 - i * .03, .09 - i * .03], seg=7, **one(f'w{i}_{s}'))
            E_ = [(.3, 1.4, -.55), (1.05, 1.62, -.9), (2.0, 1.5, -1.15), (3.1, 1.5, -.5)]
            for i in range(3):
                a, c_, d_, f_ = (np.array(x) for x in (W[i], W[i + 1], E_[i], E_[i + 1])); rows = []
                for v in np.linspace(0, 1, 5): p, r = a + (c_ - a) * v, d_ + (f_ - d_) * v; sag = .2 * S(v * PI) * (1 if i < 2 else .5); rows.append([((p + (r - p) * u)[0] * q, (p + (r - p) * u)[1] - .05 * S(u * PI), (p + (r - p) * u)[2] + sag * u * u) for u in (0, .33, .67, 1)][::int(q)])
                k.grid('team2' if i % 2 else 'team2*.9', rows, .03, **one(f'w{i}_{s}'))
                if i < 2: k.tube('body', [(q * c_[0], c_[1], c_[2]), (q * f_[0], f_[1], f_[2])], [.045, .015], seg=5, **one(f'w{i}_{s}'))
            k.lathe('gold', [(.04, 0), (0, .2)], at=(q * W[1][0], W[1][1] + .03, W[1][2] + .05), rot=(.6, 0, 0), seg=5, **one('w1_' + s))
        flap = dict(up=.7, dn=-.55)
    pk.mesh(name, k.done(ao=.35), skin=True)
    def wings(Q, a, fold=0.):
        """a: where in the beat"""
        up = flap['dn'] + (flap['up'] - flap['dn']) * (.5 + .5 * math.cos(a)); lag = .5 + .5 * math.cos(a - .9); lag2 = .5 + .5 * math.cos(a - 1.7)
        for s, q in (('l', 1), ('r', -1)): b.turn(Q, 'w0_' + s, z=q * up * (1 - fold), x=.14 * S(a) * (1 - fold), y=q * .9 * fold); b.turn(Q, 'w1_' + s, z=q * (.35 - .75 * lag) * (1 - fold) if True else 0, y=q * .5 * fold); b.turn(Q, 'w2_' + s, z=q * (.35 - .8 * lag2) * (1 - fold), y=q * .4 * fold)
    def beat(nm, n, lean, rounds=1, glide=0., tuck=.3, **mo):
        Q, P = b.frames(n)
        for i in range(n):
            u = i / (n - 1); a = u * T2 * rounds; wings(Q[i], a); P[i, 1, 1] += .14 * S(a + .4); b.turn(Q[i], 'body', x=lean + .05 * S(a)); b.turn(Q[i], 'neck', x=-lean * .5 - .07 * S(a)); b.turn(Q[i], 'head', x=-lean * .4 - .03 * S(a - .6))
            for j, t in enumerate(('tail1', 'tail2', 'tail3')): b.turn(Q[i], t, x=.1 * S(a - 1 - j * .9) * (1.6 if dragon else .6) - lean * .3 * (j == 0), y=.12 * S(u * T2 - j) * dragon)
            for s in 'lr': b.turn(Q[i], 'leg_' + s, x=tuck + .1 * S(a)); b.turn(Q[i], 'claw_' + s, x=tuck * .8)
        pk.clip(name, nm, 24, Q, P, **mo)
    beat('Idle', 25, -.05, tuck=.1); beat('Walk', 21, .14, tuck=.8, go=3.2)
    n = 26; Q, P = b.frames(n)
    for i in range(n):
        t = i / 24; d = float(key(t, [(0, 0), (.24, -1), (.42, 1), (.6, .7), (1.05, 0)])); wings(Q[i], t / 1.04 * T2)
        b.turn(Q[i], 'body', x=-.5 * max(0, d) * (not dragon) + .25 * min(0, d)); P[i, 1, 2] += .5 * d * (not dragon); P[i, 1, 1] += .3 * max(0, -d) - .25 * max(0, d) * (not dragon); b.turn(Q[i], 'neck', x=-.45 * max(0, -d) + .5 * max(0, d)); b.turn(Q[i], 'head', x=.25 * max(0, -d) - .2 * max(0, d)); b.turn(Q[i], 'jaw', x=.7 * float(key(t, [(0, 0), (.3, .2), (.4, 1), (.75, .8), (.95, 0), (1.1, 0)])))
        for s in 'lr': b.turn(Q[i], 'leg_' + s, x=.3 - (1.5 * max(0, d)) * (not dragon)); b.turn(Q[i], 'claw_' + s, x=.3 * max(0, -d) - .2 * max(0, d))
        for j, tt in enumerate(('tail1', 'tail2', 'tail3')): b.turn(Q[i], tt, x=.2 * d)
    pk.clip(name, 'Attack', 24, Q, P, hit=.42); n = 34; Q, P = b.frames(n)
    for i in range(n): t = i / 24; d = float(key(t, [(0, 0), (.7, 1), (1.45, 1)])); wings(Q[i], t * 3 + 1, min(1, d * 1.05)); P[i, 1, 1] += -.75 * d; b.turn(Q[i], 'body', x=.35 * d - .3 * d * d, z=.55 * d); b.turn(Q[i], 'neck', x=.55 * d); b.turn(Q[i], 'head', x=.2 * d, z=.3 * d); [b.turn(Q[i], tt, x=.12 * d, y=.25 * d) for tt in ('tail1', 'tail2', 'tail3')]; [b.turn(Q[i], 'leg_' + s, x=1.0 * d) for s in 'lr']
    pk.clip(name, 'Fall', 24, Q, P)
def make(pk): horse(pk); hunter(pk, 'wolf', False); hunter(pk, 'lion', True); cow(pk); flyer(pk, 'eagle', False); flyer(pk, 'dragon', True)
