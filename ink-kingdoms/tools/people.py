"""The people: KayKit's characters taken apart into heads, bodies, arms and legs that can be mixed and dressed in any colours, with their skeleton and animations."""
import numpy as np
from glb import G
from pack import Mesh, SI, ONE
BONES = ['root', 'hips', 'spine', 'chest', 'upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l', 'handslot.l', 'upperarm.r', 'lowerarm.r', 'wrist.r', 'hand.r', 'handslot.r', 'head', 'upperleg.l', 'lowerleg.l', 'foot.l', 'toes.l', 'upperleg.r', 'lowerleg.r', 'foot.r', 'toes.r']
CLIPS = 'Idle Unarmed_Idle 2H_Melee_Idle Walking_A Walking_B Walking_C Running_A Running_B Death_A Death_B Hit_A Cheer Interact PickUp Use_Item Throw Blocking 1H_Melee_Attack_Chop 1H_Melee_Attack_Slice_Diagonal 1H_Melee_Attack_Slice_Horizontal 1H_Melee_Attack_Stab 2H_Melee_Attack_Chop 2H_Melee_Attack_Slice 2H_Melee_Attack_Stab 2H_Melee_Attack_Spin 1H_Ranged_Aiming 1H_Ranged_Shoot 2H_Ranged_Aiming 2H_Ranged_Shoot 2H_Ranged_Reload Jump_Start Jump_Idle Jump_Land Sit_Chair_Idle Sit_Floor_Idle Spellcast_Raise Spellcasting Dodge_Forward Dualwield_Melee_Attack_Slice'.split()
# which colour field of a character's texture (8 across, 4 down) is what. Anything not named keeps its own colour
def cells(n, **k): return {tuple(map(int, c.split('.'))): slot for slot, cs in k.items() for c in cs.split()}
def load(path): return G(path)
def part(g, node, slots, drop=()):
    """one piece of a character, with its colour fields named. drop: fields to leave out"""
    j = g.j; nd = next(x for x in j['nodes'] if x.get('name') == node); out = Mesh(); names = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    for pr in j['meshes'][nd['mesh']]['primitives']:
        a = pr['attributes']; m = Mesh(); m.v = g.acc(a['POSITION']).astype(float); m.n = g.acc(a['NORMAL']).astype(float); uv = g.acc(a['TEXCOORD_0']); m.c = g.sample(uv).astype(float); m.f = g.acc(pr['indices']).reshape(-1, 3).astype(int); m.s = np.zeros(len(m.v), int)
        cell = np.floor(uv * [8, 4]).astype(int)
        for c in {tuple(x) for x in cell}:
            on = (cell == c).all(1)
            if c in drop: m.f = m.f[~on[m.f].all(1)]; continue
            s = slots.get(c)
            if s: y = ((uv[on, 1] * 4) % 1); m.s[on] = SI[s]; m.c[on] = (ONE * (1.22 - .5 * y))[:, None]                   # the field's own shading: light at the top, dark at the bottom
        if 'JOINTS_0' in a:
            ji = g.acc(a['JOINTS_0']).astype(int); w = g.acc(a['WEIGHTS_0']).astype(float); w /= w.sum(1, keepdims=True); mp = np.array([BONES.index(b) if b in BONES else 0 for b in names]); m.b = mp[ji]; m.w = w
        else: m.rigid(0)
        out.join(m)
    return out
def qmul(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def skeleton(g):
    j = g.j; idx = {n['name']: i for i, n in enumerate(j['nodes'])}; par = {}
    for i, n in enumerate(j['nodes']):
        for c in n.get('children', []): par[c] = i
    ids = [idx[b] for b in BONES]; parents = [BONES.index(j['nodes'][par[i]]['name']) if par.get(i) is not None and j['nodes'][par[i]].get('name') in BONES else -1 for i in ids]
    t = np.array([j['nodes'][i].get('translation', [0, 0, 0]) for i in ids]); q = np.array([j['nodes'][i].get('rotation', [0, 0, 0, 1]) for i in ids]); jn = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]; inv = g.acc(j['skins'][0]['inverseBindMatrices']).reshape(-1, 16)
    return ids, parents, t, q, np.array([inv[jn.index(b)] for b in BONES])
def sample(times, vals, at, rot):
    k = np.clip(np.searchsorted(times, at, 'right') - 1, 0, len(times) - 1); n = np.minimum(k + 1, len(times) - 1); d = np.maximum(times[n] - times[k], 1e-9); u = np.clip((at - times[k]) / d, 0, 1)[:, None]; a, b = vals[k], vals[n].copy()
    if rot: b[(a * b).sum(1) < 0] *= -1
    r = a + (b - a) * u; return r / np.linalg.norm(r, axis=1, keepdims=True) if rot else r
def clip(g, name, ids, t0, q0, fps=24):
    an = next(a for a in g.j['animations'] if a['name'] == name); T = [g.acc(s['input'])[:, 0] for s in an['samplers']]; L = max(x[-1] for x in T); n = max(2, int(round(L * fps)) + 1); at = np.linspace(0, L, n); Q = np.repeat(q0[None], n, 0).astype(float); P = np.repeat(t0[None], n, 0).astype(float)
    for ch in an['channels']:
        nd = ch['target']['node']
        if nd not in ids: continue
        i = ids.index(nd); s = an['samplers'][ch['sampler']]; v = g.acc(s['output']).astype(float); p = ch['target']['path']
        if s.get('interpolation') == 'STEP' and len(v) > 1: pass
        if p == 'rotation': Q[:, i] = sample(T[ch['sampler']], v, at, True)
        elif p == 'translation': P[:, i] = sample(T[ch['sampler']], v, at, False)
        elif p == 'scale': assert np.abs(v - 1).max() < .02, (name, BONES[i], np.abs(v - 1).max())
    return float((n - 1) / L), Q, P
