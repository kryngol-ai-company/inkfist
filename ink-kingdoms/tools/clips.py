"""Animations KayKit's pack has no version of: carrying guns, spears, bows and shields, shooting a bow, riding and charging with a lance.
   Hands are put where they should be and the arms follow. Places are measured from the chest (x left, y up, z forwards)."""
import bpy, numpy as np, math
from mathutils import Matrix
from people import BONES, qmul
I = {b: i for i, b in enumerate(BONES)}; I['string'] = 23; I['arrow'] = 24
def m2q(M): q = Matrix(M.tolist()).to_quaternion(); return np.array([q.x, q.y, q.z, q.w])
def q2m(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def unit(v): v = np.array(v, float); return v / max(1e-9, np.linalg.norm(v))
def between(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return -np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def frame(y=None, x=None, z=None):
    """a hand's directions: the first one given is kept exactly"""
    if x is not None: x = unit(x); y = unit(np.array(y) - x * (np.array(y) @ x)); z = np.cross(x, y)
    else: y = unit(y); z = unit(np.array(z) - y * (np.array(z) @ y)); x = np.cross(y, z)
    return np.stack([x, y, z], 1)
class Rig:
    def __init__(s, t, q, par): s.t = np.array(t, float); s.q = np.array(q, float); s.par = par
    def world(s, Q, P, upto=None):
        R = [None] * len(s.par); T = [None] * len(s.par)
        for i, p in enumerate(s.par): r = q2m(Q[i]); R[i], T[i] = (r, P[i]) if p < 0 else (R[p] @ r, R[p] @ P[i] + T[p])
        return R, T
    def arm(s, Q, P, side, at, R, pole=None):
        """side: 'l' or 'r'. at: where the hand's grip goes, R: its directions, both as seen from the chest"""
        c = I['chest']; W, T = s.world(Q, P); C, ct = W[c], T[c]; u, l, w, h, g = (I[f'{b}.{side}'] for b in ('upperarm', 'lowerarm', 'wrist', 'hand', 'handslot')); G = C @ R; pg = C @ np.array(at) + ct; Rh = G @ q2m(s.q[g]).T; ph = pg - Rh @ s.t[g]; Rw = Rh @ q2m(s.q[h]).T; pw = ph - Rw @ s.t[h]
        a, b = np.linalg.norm(s.t[l]), np.linalg.norm(s.t[w]); S = T[u]; d = pw - S; L = np.linalg.norm(d); k = min(L, (a + b) * .999); d = d / L; pole = C @ unit(pole if pole is not None else ((.75 if side == 'l' else -.75), -.9, -.35)); n = unit(pole - d * (pole @ d)); x = (a * a + k * k - b * b) / (2 * k); E = S + d * x + n * math.sqrt(max(0, a * a - x * x)); pw = S + d * k
        r0, t0 = s.world(s.q, s.t); Ru = between(C @ (t0[l] - t0[u]), E - S) @ C @ r0[u]; Rl = between(Ru @ (r0[u].T @ (t0[w] - t0[l])), pw - E) @ Ru @ (r0[u].T @ r0[l])
        # share the hand's twist along the lower arm
        ax = unit(pw - E); X = Rw @ (r0[w].T @ r0[l]); v1 = Rl[:, 0] - ax * (Rl[:, 0] @ ax); v2 = X[:, 0] - ax * (X[:, 0] @ ax); ang = math.atan2(np.cross(v1, v2) @ ax, v1 @ v2) * .5; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Rl = (np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K) @ Rl
        Q[u] = m2q(W[s.par[u]].T @ Ru); Q[l] = m2q(Ru.T @ Rl); Q[w] = m2q(Rl.T @ Rw); Q[h] = s.q[h]; Q[g] = s.q[g]; P[[u, l, w, h, g]] = s.t[[u, l, w, h, g]]
    def leg(s, Q, P, side, at, R=None, pole=(0, 0, 1)):
        """puts the ankle somewhere, as seen from the hips"""
        W, T = s.world(Q, P); H = W[I['hips']]; u, l, f = (I[f'{b}.{side}'] for b in ('upperleg', 'lowerleg', 'foot')); a, b = np.linalg.norm(s.t[l]), np.linalg.norm(s.t[f]); S = T[u]; d = H @ np.array(at) + T[I['hips']] - S; L = np.linalg.norm(d); k = min(L, (a + b) * .999); d /= L; n = H @ unit(pole); n = unit(n - d * (n @ d)); x = (a * a + k * k - b * b) / (2 * k); E = S + d * x + n * math.sqrt(max(0, a * a - x * x)); pw = S + d * k; r0, t0 = s.world(s.q, s.t); Ru = between(H @ (t0[l] - t0[u]), E - S) @ H @ r0[u]; Rl = between(Ru @ (r0[u].T @ (t0[f] - t0[l])), pw - E) @ Ru @ (r0[u].T @ r0[l]); Rf = H @ (R if R is not None else np.eye(3)) @ r0[f]
        Q[u] = m2q(W[s.par[u]].T @ Ru); Q[l] = m2q(Ru.T @ Rl); Q[f] = m2q(Rl.T @ Rf); P[[u, l, f]] = s.t[[u, l, f]]
def rx(a): return np.array([math.sin(a / 2), 0, 0, math.cos(a / 2)])
def ry(a): return np.array([0, math.sin(a / 2), 0, math.cos(a / 2)])
def rz(a): return np.array([0, 0, math.sin(a / 2), math.cos(a / 2)])
def key(t, ks):
    """a smooth path through (time, value) pairs"""
    T = [k[0] for k in ks]; i = max(0, min(len(T) - 2, int(np.searchsorted(T, t, 'right')) - 1)); u = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1); u = u * u * (3 - 2 * u); return np.array(ks[i][1], float) * (1 - u) + np.array(ks[i + 1][1], float) * u
LEGS = ['hips'] + [f'{b}.{s}' for b in ('upperleg', 'lowerleg', 'foot', 'toes') for s in 'lr']; ARM = lambda s: [f'{b}.{s}' for b in ('upperarm', 'lowerarm', 'wrist', 'hand', 'handslot')]
def make(pk, rig, idle):
    """idle: (fps, Q, P) of the standing animation, which gives everything its breathing"""
    fps, Q0, P0 = idle; N = len(Q0); mask = lambda *bs: [I[b] for b in bs]
    def hold(name, f, only, n=N, **more):
        Q, P = Q0[:n].copy(), P0[:n].copy()
        for i in range(n): f(Q[i], P[i], i / (n - 1))
        pk.clip('human', name, fps, Q, P, mask=mask(*only), **more)
    breath = lambda u: math.sin(u * 2 * math.pi) * .008
    d = unit((.74, .62, .16)); up = (-.5, .6, .5)
    def gun(Q, P, u): g = np.array([-.24, -.30 + breath(u), .36]); rig.arm(Q, P, 'r', g, frame(x=d, y=up)); rig.arm(Q, P, 'l', g + d * .44 + np.array([0, -.06, .02]), frame(y=(-.3, .2, 1), z=(-.6, -.5, .2)))
    hold('Gun_Carry', gun, ARM('l') + ARM('r'))
    hold('Pole_Carry', lambda Q, P, u: rig.arm(Q, P, 'r', (-.43, -.2 + breath(u), .28), frame(y=(-.04, 1, .05), z=(-.3, 0, 1))), ARM('r'))
    hold('Sword_Carry', lambda Q, P, u: rig.arm(Q, P, 'r', (-.42, -.3 + breath(u), .26), frame(y=(-.18, .8, .6), z=(.1, -.6, .8))), ARM('r'))
    hold('Shield_Carry', lambda Q, P, u: (rig.arm(Q, P, 'r', (-.42, -.3 + breath(u), .26), frame(y=(-.18, .8, .6), z=(.1, -.6, .8))), rig.arm(Q, P, 'l', (.27, -.12 + breath(u), .34), frame(y=(.0, 1, .08), z=(.3, 0, 1)))), ARM('l') + ARM('r'))
    hold('PoleShield_Carry', lambda Q, P, u: (rig.arm(Q, P, 'r', (-.43, -.2 + breath(u), .28), frame(y=(-.04, 1, .05), z=(-.3, 0, 1))), rig.arm(Q, P, 'l', (.27, -.12 + breath(u), .34), frame(y=(.0, 1, .08), z=(.3, 0, 1)))), ARM('l') + ARM('r'))
    hold('Bow_Carry', lambda Q, P, u: rig.arm(Q, P, 'l', (.4, -.26 + breath(u), .3), frame(y=(.35, .9, .25), z=(-.1, -.2, 1))), ARM('l'))
    # shooting a bow: reach back for an arrow, put it on the string, pull, let go
    n = 34; L = (n - 1) / fps; rel = .92; UP = ['spine', 'chest', 'head'] + ARM('l') + ARM('r') + ['string', 'arrow']; Q, P = np.repeat(Q0[:1], n, 0), np.repeat(P0[:1], n, 0); bowR = frame(y=(.12, 1, 0), z=(.0, 0, 1)); sz = -.3
    for i in range(n):
        t = i / fps; tw = key(t, [(0, .15), (.4, -.15), (.75, -.55), (1.05, -.5), (L, .0)]); Q[i, I['spine']] = qmul(ry(float(tw) * .6), Q[i, I['spine']]); Q[i, I['chest']] = qmul(ry(float(tw) * .4), Q[i, I['chest']]); Q[i, I['head']] = qmul(ry(-float(tw)), Q[i, I['head']])
        a = -float(tw); back = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])           # the bow keeps pointing straight ahead while the body turns
        bp = key(t, [(0, (.3, -.2, .34)), (.42, (.24, -.1, .42)), (.7, (.16, .02, .5)), (1.1, (.16, .02, .5)), (L, (.3, -.2, .34))]); rig.arm(Q[i], P[i], 'l', back @ bp, back @ bowR, pole=(.9, -.6, .1))
        nock = bp + np.array([0, 0, sz]); draw = np.array([-.1, .03, .1]); hp = key(t, [(0, (-.3, -.1, .3)), (.2, (-.3, .16, -.14)), (.28, (-.3, .16, -.16)), (.5, nock), (.56, nock), (.84, draw), (rel, draw), (rel + .09, draw + (-.14, .02, -.1)), (1.15, (-.34, -.05, .1)), (L, (-.3, -.1, .3))]); rig.arm(Q[i], P[i], 'r', back @ hp, back @ frame(y=(.25, .2, 1), z=(-.2, 1, 0)), pole=(-1, .1 if .5 < t < 1.1 else -.5, -.3))
        W, T = rig.world(Q[i], P[i]); g = I['handslot.l']; hand = W[g].T @ (T[I['handslot.r']] - T[g]); pull = .5 <= t <= rel; P[i, I['string']] = (hand - np.array([0, 0, sz])) if pull and t > .56 else 0
        ch = I['chest']; C = W[ch].T; rest = np.array([-.1, -.02, -.4]); far = float(key(t, [(.2, 1.0), (.3, .8), (.5, 0), (L, 0)])); aim = m2q(C @ W[g])
        if .2 < t <= rel: P[i, I['arrow']] = C @ (T[I['handslot.r']] - T[ch] - W[g] @ np.array([0, 0, sz])); Q[i, I['arrow']] = qmul(aim, rx(-1.3 * far))
        else: P[i, I['arrow']] = rest; Q[i, I['arrow']] = [-.64, 0, 0, .77]
    pk.clip('human', 'Bow_Shoot', fps, Q, P, mask=mask(*UP), hit=rel)
    # riding
    def seat(Q, P, lean=0., bob=0.):
        P[I['root']] = 0; P[I['hips']] = rig.t[I['hips']] + np.array([0, bob, 0]); Q[I['hips']] = qmul(rx(lean * .3), rig.q[I['hips']]); Q[I['spine']] = qmul(rx(lean * .5), rig.q[I['spine']]); Q[I['chest']] = qmul(rx(lean * .3), rig.q[I['chest']]); Q[I['head']] = qmul(rx(-lean), rig.q[I['head']])
        for s, k in (('l', 1), ('r', -1)): rig.leg(Q, P, s, (k * .37, -.17 - bob, .1), R=q2m(ry(k * .35)) @ q2m(rx(.0)), pole=(k * .7, .2, 1))
        rig.arm(Q, P, 'l', (.1, -.3, .42), frame(y=(-.3, .5, 1), z=(-1, 0, 0))); rig.arm(Q, P, 'r', (-.2, -.3, .4), frame(y=(.2, .5, 1), z=(-1, 0, 0)))
    for name, n, f in (('Ride', 49, lambda u: dict(lean=.04 + .02 * math.sin(u * 2 * math.pi), bob=.004 * math.sin(u * 2 * math.pi))), ('Ride_Walk', 25, lambda u: dict(lean=.05 + .05 * math.sin(u * 4 * math.pi), bob=.012 * math.sin(u * 4 * math.pi + 1))), ('Ride_Gallop', 15, lambda u: dict(lean=.3 + .13 * math.sin(u * 2 * math.pi), bob=.03 + .05 * math.sin(u * 2 * math.pi + 1.2)))):
        Q, P = np.repeat(rig.q[None], n, 0), np.repeat(rig.t[None], n, 0)
        for i in range(n): seat(Q[i], P[i], **f(i / (n - 1)))
        pk.clip('human', name, 24, Q, P)
    hold('Lance_Carry', lambda Q, P, u: rig.arm(Q, P, 'r', (-.43, -.3 + breath(u), .24), frame(y=(-.06, 1, .22), z=(-.3, 0, 1))), ARM('r'))
    hold('Lance_Charge', lambda Q, P, u: rig.arm(Q, P, 'r', (-.4, -.1 + breath(u) * 2, .2), frame(y=(.06, .3, 1), z=(-.2, 1, 0)), pole=(-.8, -.2, -.8)), ARM('r'))
    n = 26; Q, P = np.repeat(rig.q[None], n, 0), np.repeat(rig.t[None], n, 0)
    for i in range(n):
        t = i / 24; push = float(key(t, [(0, 0), (.22, -1), (.4, 1), (.6, .9), (1.04, 0)])); Q[i, I['spine']] = qmul(ry(push * .32), qmul(rx(.08 + push * .1), rig.q[I['spine']])); Q[i, I['head']] = qmul(ry(-push * .3), rig.q[I['head']]); rig.arm(Q[i], P[i], 'r', (-.38, -.1, .18 + push * .2), frame(y=(.06, .16, 1), z=(-.2, 1, 0)), pole=(-.8, -.2, -.8)); rig.arm(Q[i], P[i], 'l', (.1, -.3, .4), frame(y=(-.3, .5, 1), z=(-1, 0, 0)))
    pk.clip('human', 'Lance_Thrust', 24, Q, P, mask=mask('spine', 'chest', 'head', *ARM('l'), *ARM('r')), hit=.4)
HIT = {'2H_Ranged_Shoot': .34, '1H_Ranged_Shoot': .34, '2H_Melee_Attack_Stab': .42, '2H_Melee_Attack_Chop': .86, '2H_Melee_Attack_Slice': .38, '2H_Melee_Attack_Spin': .9, '1H_Melee_Attack_Slice_Diagonal': .42, '1H_Melee_Attack_Slice_Horizontal': .42, '1H_Melee_Attack_Chop': .64, '1H_Melee_Attack_Stab': .5, 'Dualwield_Melee_Attack_Slice': .45, 'Throw': .6}
