"""Builds assets/models.js. Needs Python with numpy, pillow and bpy (Blender as a module), and KayKit's free packs:
   git clone https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 (also KayKit-Medieval-Hexagon-Pack-1.0 and KayKit-City-Builder-Bits-1.0) into one folder.
   python build.py <that folder>"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import *
import math, numpy as np
import people
K = sys.argv[1]; find = lambda n: next(iter(sorted(glob.glob(f'{K}/*/addons/*/**/{n}', recursive=True))))
pk = Pack(); C = people.cells
# ---------- people ----------
WHO = {
    'Knight': {'Arm': C(0, coat='3.0', under='4.0', belt='6.0', glove='7.0'), 'Body': C(0, coat2='2.1 7.0', coat='3.0', belt='6.0', under='7.1'), 'Head': C(0, skin='0.0', hair='1.0'), 'Leg': C(0, boots='3.0', belt='6.0', glove='7.0', pants='7.1')},
    'Barbarian': {'Arm': C(0, coat='1.1', coat2='2.1', metal='3.0', belt='6.0', glove='7.2'), 'Body': C(0, coat='0.1', coat2='2.1', metal='3.0', belt='6.0', fur='7.0', under='7.1'), 'Head': C(0, skin='0.0', beard='1.0'), 'Leg': C(0, coat2='2.1', boots='3.2', belt='6.0', pants='7.1')},
    'Mage': {'Arm': C(0, coat='0.1', coat2='4.0', skin='7.2'), 'Body': C(0, coat='0.1', metal='3.0', coat2='4.0', belt='5.0', under='7.1'), 'Head': C(0, skin='0.0', hair='1.0', coat='1.1'), 'Leg': C(0, boots='3.2', pants='7.1')},
    'Rogue': {'Arm': C(0, coat='0.1', coat2='1.1', belt='5.0', glove='5.2'), 'Body': C(0, coat='0.1', coat2='1.1', metal='3.0', belt='5.0 6.0', under='7.1'), 'Head': C(0, skin='0.0', hair='1.0', metal='3.0', hat='1.1'), 'Leg': C(0, skin='0.0', boots='3.2', pants='7.1')}}
G_ = {n: people.load(find(n + '.glb')) for n in ('Knight', 'Barbarian', 'Mage', 'Rogue', 'Rogue_Hooded')}; HB = people.BONES.index('head')
ids, par, t, q, inv = people.skeleton(G_['Knight'])
people.BONES_ALL = people.BONES + ['string', 'arrow']; par = par + [people.BONES.index('handslot.l'), people.BONES.index('chest')]; t = np.vstack([t, [[0, 0, 0], [-.1, -.02, -.4]]]); q = np.vstack([q, [[0, 0, 0, 1]] * 2]); inv = np.vstack([inv, inv[people.BONES.index('handslot.l')][None], inv[people.BONES.index('chest')][None]]); pk.skel('human', people.BONES_ALL, par, t, q, inv)
def more(Q, P): n = len(Q); return np.concatenate([Q, np.tile([[0, 0, 0, 1.], [-.64, 0, 0, .77]], (n, 1, 1))], 1), np.concatenate([P, np.tile([[0, 0, 0.], [-.1, -.02, -.4]], (n, 1, 1))], 1)      # the string rests on the bow, the next arrow in the quiver
import clips
for c in people.CLIPS: fps, Q, P = people.clip(G_['Knight'], c, ids, t[:23], q[:23]); pk.clip('human', c, fps, *more(Q, P), **({'hit': clips.HIT[c]} if c in clips.HIT else {}))
fps, Q, P = people.clip(G_['Knight'], 'Idle', ids, t[:23], q[:23]); clips.make(pk, clips.Rig(t, q, par), (fps, *more(Q, P)))
def body(n, src, name, slots, drop=()):
    m = people.part(G_[src], name, slots)
    for c in drop: pass
    return m
SH = {'ArmLeft': 'arm_l', 'ArmRight': 'arm_r', 'Body': 'body', 'LegLeft': 'leg_l', 'LegRight': 'leg_r'}; HANDS = [people.BONES.index(b) for b in ('wrist.l', 'hand.l', 'handslot.l', 'wrist.r', 'hand.r', 'handslot.r')]
for n, S in WHO.items():
    for a, b in SH.items():
        m = people.part(G_[n], f'{n}_{a}', S[a[:3] if a[:3] in ('Arm', 'Leg') else 'Body'], drop=((0, 2), (2, 2)) if n == 'Mage' and a == 'Body' else ())
        if a[:3] == 'Arm': hand_ = np.isin(m.b[np.arange(len(m.b)), m.w.argmax(1)], HANDS) & (m.s == SI['coat']); m.s[hand_] = SI['glove']
        pk.mesh(f'{n.lower()}_{b}', m, skin=True)
    m = people.part(G_[n], n + '_Head', S['Head'])
    if n == 'Knight': pk.mesh('head_short', m, skin=True); import copy; m = copy.deepcopy(m)
    # the same head with its hair pressed flat, to go under a hat
    hair = (m.s == SI['hair']) & (m.v[:, 1] > 1.74); m.v[hair, 1] = np.minimum(1.74 + (m.v[hair, 1] - 1.74) * .62, 2.14); m.v[hair, 0] *= .95; m.v[hair, 2] = m.v[hair, 2] * .93
    pk.mesh({'Knight': 'head_flat', 'Barbarian': 'head_beard', 'Mage': 'head_bun', 'Rogue': 'head_long'}[n], m, skin=True)
pk.mesh('head_hood', people.part(G_['Rogue_Hooded'], 'Rogue_Head_Hooded', WHO['Rogue']['Head']), skin=True)
CAPE = {(c, r): 'cape' for c in range(8) for r in range(4)}; m = people.part(G_['Knight'], 'Knight_Cape', CAPE); m.v[:, 1] += .24; m.rigid(); pk.mesh('cape', m)
for n, a, b in (('Knight', 'Knight_Helmet', 'knighthelm'), ('Barbarian', 'Barbarian_Hat', 'bearhat')): m = people.part(G_[n], a, C(0, metal='3.0 7.0') if n == 'Knight' else C(0, fur='7.0')); m.v[:, 1] -= .03; m.rigid(); pk.mesh(b, m)
for n, a in (('Knight', '1H_Sword'), ('Knight', '2H_Sword'), ('Knight', 'Round_Shield'), ('Barbarian', '1H_Axe'), ('Barbarian', '2H_Axe'), ('Barbarian', 'Mug'), ('Rogue', 'Knife'), ('Rogue', '2H_Crossbow')): m = people.part(G_[n], a, {}); m.rigid(); pk.mesh('k_' + a.lower(), m)
# ---------- what they wear and carry ----------
import gear
from kit import Kit
for k, f in gear.HATS.items(): e = Kit(); f(e); pk.mesh('hat_' + k, e.done(ao=.45))
for k, (b, f) in gear.GEAR.items(): e = Kit(); f(e); m = e.done(ao=.45); B = np.linalg.inv(inv[people.BONES.index(b)].reshape(4, 4).T); m.moved(np.linalg.inv(B)); pk.mesh('on_' + k, m, bone=b)
for k in ('shortbow', 'longbow', 'recurve', 'yumi'):                         # bowstrings: the ends sit on the bow, the middle follows the hand that pulls it
    e = Kit(); gear.HAND[k](e); a, b = np.array(e.ends[0]), np.array(e.ends[1]); m = Mesh(); SZ_ = -.3; mid = np.array([0, 0, SZ_]); ring_ = [np.array([math.cos(i * 2.094), 0, math.sin(i * 2.094)]) * .011 for i in range(3)]; V = [p + r for p in (a, mid, b) for r in ring_]; m.v = np.array(V); m.n = np.array([r / .011 for _ in range(3) for r in ring_]); m.c = np.full((9, 3), 235.); m.s = np.zeros(9, int); m.f = np.array([[s * 3 + i, s * 3 + 3 + i, s * 3 + (i + 1) % 3] for s in (0, 1) for i in range(3)] + [[s * 3 + (i + 1) % 3, s * 3 + 3 + i, s * 3 + 3 + (i + 1) % 3] for s in (0, 1) for i in range(3)]); SL = people.BONES.index('handslot.l'); m.b = np.zeros((9, 4), int); m.b[:, 0] = [SL] * 3 + [23] * 3 + [SL] * 3; m.w = np.zeros((9, 4)); m.w[:, 0] = 1; B = np.linalg.inv(inv[SL].reshape(4, 4).T); m.moved(B); pk.mesh('string_' + k, m, skin=True)
for k, f in gear.HAND.items(): e = Kit(); f(e); more_ = {'ends': np.round(np.array(e.ends), 3).tolist()} if hasattr(e, 'ends') else {}; pk.mesh('in_' + k, e.done(ao=.4), **more_)
# ---------- buildings, props, nature, cars ----------
import props, kit; props.make(pk, K, kit.shade)
# ---------- animals ----------
import animals; animals.make(pk)
pk.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models.js'))
