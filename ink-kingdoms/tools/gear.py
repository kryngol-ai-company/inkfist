"""Everything people wear and carry. Hats are made round the head bone (eyes at .36, brow .5, top of the head 1.0), weapons round the hand.
   Blades point up (y). Guns point forwards (z) and are held at 0."""
from kit import *
STEEL = '#aab6c0'; DARK = '#3c444d'; IRON = '#59636e'; GOLD = '#e8b83a'; WOOD = '#8a5a34'; WOOD2 = '#6b4226'; ROPE = '#c9ab74'; WHITE = '#f2f1ec'; BLACK = '#2a2c33'; RED = '#d23b32'; BRASS = '#c9973f'; LEATHER = '#7d4f31'
SZ = .93
def skull(p=0, y0=.5, top=0): return [(.565 + p, y0), (.575 + p, .6), (.555 + p, .76), (.47 + p, .91 + top * .5), (.27 + p, 1.02 + top + p * .5), (0, 1.06 + top + p)]
def ring(r, y, n=28, sz=SZ, f=None): return [(math.sin(i / n * 2 * PI) * r, y + (f(i / n * 2 * PI) if f else 0), math.cos(i / n * 2 * PI) * r * sz) for i in range(n + 1)]
HATS = {}; GEAR = {}; HAND = {}
def hat(f): HATS[f.__name__] = f; return f
def gear(f): GEAR[f.__name__] = f; return f
def hand(f): HAND[f.__name__] = f; return f
def brim(k, c, r0, y0, shape, n=42, th=.035, rings=4, sz=SZ):
    """a hat's brim. shape(angle) -> (how wide, how far the edge bends up)"""
    rows = []
    for i in range(rings + 1):
        u = i / rings; row = []
        for j in range(n + 1): a = j / n * 2 * PI; R, up = shape(a); r = r0 + (R - r0) * u; row.append((math.sin(a) * r, y0 + up * u ** 1.8, math.cos(a) * r * sz))
        rows.append(row)
    k.grid(c, rows[::-1], th)
    return rows[-1]
# ---------- hats ----------
@hat
def tricorn(k):
    k.lathe('hat', skull(.01, .56, -.02), sz=SZ); c = lambda a: (1 + math.cos(3 * a)) / 2
    e = brim(k, 'hat', .56, .6, lambda a: (.66 + .3 * c(a) ** 1.5, .36 - .3 * c(a) ** 1.3)); k.tube('#efe3c2', e, .024, seg=6); k.cyl('team', (-.42, .86, .42), .11, .05, rot=(PI / 2, -.75, 0), seg=10); k.cyl(WHITE, (-.44, .86, .445), .05, .05, rot=(PI / 2, -.75, 0), seg=8)
@hat
def kepi(k):
    k.lathe('hat', [(.57, .5), (.575, .62), (.52, .86), (.5, 1.0)], sz=SZ, hollow=True, f=lambda a, r, y: (r, y + (.5 - .5 * math.cos(a)) * .16 * max(0, (y - .5) * 2) - .04 * math.cos(a) * (y > .8))); k.lathe('hat*.8', [(.525, -.05), (.53, 0), (.49, .03), (0, .01)], at=(0, 1.055, 0), rot=(.155, 0, 0), sz=SZ); k.lathe('hat2', [(.585, .5), (.59, .6)], sz=SZ); visor(k); k.tube(GOLD, [(math.sin(a) * .595, .625, math.cos(a) * .595 * SZ) for a in np.linspace(-1.5, 1.5, 15)], .018, seg=5); k.cyl('badge', (0, .82, .5), .1, .04, rot=(PI / 2 - .25, 0, 0), seg=8)
def visor(k, c=BLACK, y=.52, r=.3):
    rows = []
    for u in (1, .5, 0): rows.append([(math.sin(a) * (.57 + u * r * .55 * math.cos(a) ** .6), y - .1 * u * math.cos(a), math.cos(a) * (.57 + u * r) * SZ) for a in np.linspace(-1.05, 1.05, 13)])
    k.grid(c, rows, .03)
@hat
def m1(k):
    k.lathe('hat', [(.655, .44), (.64, .5), (.6, .62), (.585, .78), (.5, .95), (.3, 1.07), (0, 1.12)], sz=.98, f=lambda a, r, y: (r + (.05 * max(0, math.cos(a)) if y < .46 else 0), y + (.03 * math.cos(a) if y < .5 else 0))); k.tube('hat*.72', ring(.615, .6, sz=.98), .02, seg=5); k.box('team', (0, .76, .565), (.24, .17, .03), rot=(-.14, 0, 0)); k.tube(LEATHER, [(.55, .46, .1), (.53, .12, .16), (.3, -.03, .34), (0, -.06, .42), (-.3, -.03, .34), (-.53, .12, .16), (-.55, .46, .1)], .02, seg=5)
@hat
def medic(k): m1(k); k.cyl(WHITE, (0, .78, .575), .17, .04, rot=(PI / 2 - .16, 0, 0), seg=16); k.box(RED, (0, .785, .6), (.22, .07, .03), rot=(-.16, 0, 0), r=.005); k.box(RED, (0, .785, .6), (.07, .22, .03), rot=(-.16, 0, 0), r=.005)
@hat
def seal(k):
    k.lathe('hat', [(.61, .42), (.6, .6), (.575, .8), (.48, .97), (.28, 1.07), (0, 1.1)], sz=.97); k.both(lambda k: k.box('hat*.8', (.6, .42, -.02), (.08, .34, .3), r=.03)); k.box(DARK, (0, .82, .56), (.2, .2, .08), rot=(-.2, 0, 0)); k.box(DARK, (0, .78, .68), (.34, .08, .16))
    for x in (-.11, .11): k.cyl(BLACK, (x, .78, .8), .085, .2, rot=(PI / 2, 0, 0), seg=10); k.cyl('#7dffb0', (x, .78, .9), .06, .02, rot=(PI / 2, 0, 0), seg=10)
    k.box('team', (0, .98, -.2), (.3, .05, .3), rot=(-.35, 0, 0))
@hat
def coonskin(k):
    k.lathe('fur', [(.6, .46), (.63, .55), (.62, .74), (.58, .9), (.4, 1.03), (0, 1.06)], sz=SZ, seg=20, noise=.014, smooth=25); k.lathe('fur*.75', [(.62, .44), (.655, .52), (.63, .62)], sz=SZ, seg=20, noise=.014, smooth=25)
    for i in range(6): a = i / 6; k.ball('fur' if i % 2 else 'fur*.45', (.18, .5 - a * .72, -.62 - .1 * math.sin(a * 3)), (.2 - .04 * (i == 5), .17, .18), sub=1, noise=.01)
@hat
def cowboy(k):
    k.lathe('hat', [(.57, .56), (.56, .7), (.53, .95), (.5, 1.16), (.36, 1.24), (0, 1.16)], sz=SZ, f=lambda a, r, y: (r * (1 - .18 * max(0, math.cos(a)) ** 3 * max(0, (y - .7) * 2)), y)); k.lathe('hat2', [(.585, .6), (.58, .72)], sz=SZ); k.box(GOLD, (0, .66, .55), (.14, .12, .04)); e = brim(k, 'hat', .56, .58, lambda a: (.98, .3 * abs(math.sin(a)) ** 3 - .06 * abs(math.cos(a)))); k.tube('hat*.8', e, .022, seg=5)
@hat
def beret(k): k.lathe('hat', [(.57, .52), (.62, .6), (.7, .7), (.66, .8), (.4, .88), (0, .9)], sz=SZ, rot=(0, 0, .16), at=(.06, .03, 0)); k.lathe('hat*.7', [(.57, .46), (.59, .5), (.6, .7)], sz=SZ); k.ext(GOLD, [(-.08, .09), (.08, .09), (.07, -.02), (0, -.1), (-.07, -.02)], .03, at=(-.24, .7, .5), rot=(-.15, -.35, 0)); k.box('team', (.3, .66, .53), (.2, .1, .03), rot=(0, .45, 0))
@hat
def cap(k): k.lathe('hat', [(.57, .5), (.575, .6), (.57, .76), (.5, .86), (0, .9)], sz=SZ); k.lathe('hat2', [(.585, .5), (.585, .6)], sz=SZ); visor(k); k.cyl('badge', (0, .7, .535), .09, .04, rot=(PI / 2, 0, 0), seg=5)
@hat
def peaked(k): k.lathe('hat', [(.565, .5), (.57, .64), (.68, .78), (.66, .84), (0, .9)], sz=SZ, f=lambda a, r, y: (r, y + .06 * math.cos(a) * (y > .7))); k.lathe('hat2', [(.58, .5), (.58, .63)], sz=SZ); visor(k); k.cyl('badge', (0, .72, .57), .09, .04, rot=(PI / 2 + .3, 0, 0), seg=5)
@hat
def brodie(k): k.lathe('hat', [(.58, .56), (.575, .68), (.52, .86), (.34, .98), (0, 1.02)], sz=SZ); brim(k, 'hat', .55, .6, lambda a: (.86, -.07)); k.box('team', (0, .76, .52), (.2, .15, .03), rot=(-.25, 0, 0))
@hat
def kettle(k): k.lathe('metal', [(.58, .58), (.575, .7), (.52, .88), (.32, 1.0), (0, 1.04)], sz=SZ); e = brim(k, 'metal', .55, .62, lambda a: (.84, -.13)); k.tube('metal*.8', e, .024, seg=6); k.tube('metal*1.15', [(0, .7, .56), (0, .92, .46), (0, 1.05, .2), (0, 1.07, 0), (0, 1.05, -.2), (0, .92, -.46), (0, .7, -.56)], .035, seg=6); k.lathe('team', [(.585, .64), (.58, .71)], sz=SZ)
@hat
def greathelm(k):
    k.lathe('metal', [(.55, -.16), (.6, 0), (.62, .4), (.6, .8), (.48, .98), (0, 1.05)], sz=.99, seg=18, f=lambda a, r, y: (r + .05 * max(0, math.cos(a)) ** 4, y)); k.box(GOLD, (0, .45, .67), (.1, 1.0, .05), r=.015); k.box(GOLD, (0, .4, .63), (.86, .1, .07), r=.015); k.box(BLACK, (.22, .4, .655), (.28, .05, .06), r=.01, rot=(0, .3, 0)); k.box(BLACK, (-.22, .4, .655), (.28, .05, .06), r=.01, rot=(0, -.3, 0))
    for i in range(6): k.cyl(BLACK, (.16 + .1 * (i % 3), .02 + .12 * (i // 3), .63 - .03 * (i % 3)), .024, .05, rot=(PI / 2, .3, 0), seg=6)
    k.lathe('metal*.8', [(.615, .78), (.63, .84), (.6, .9)], sz=.99, seg=18)
def plume(k, c='team', at=(0, 1.0, -.05), h=.5, n=5, back=.5):
    for i in range(n): u = i / (n - 1); a = .5 - u * 1.9; k.tube(c if i % 2 == 0 else c + '*.85' if c[0] != '#' else c, [(at[0], at[1], at[2]), (at[0], at[1] + h * .6 * math.cos(a * .5), at[2] + h * .5 * math.sin(a)), (at[0], at[1] + h * math.cos(a) * .8, at[2] + h * (math.sin(a)) * 1.2 - .1)], [.05, .1, .03], seg=6)
@hat
def crest(k): plume(k, at=(0, 1.14, -.1), h=.55)
@hat
def bearskin(k):
    k.lathe('hat', [(.56, .46), (.63, .55), (.65, .8), (.62, 1.1), (.51, 1.34), (.28, 1.46), (0, 1.48)], sz=.95, seg=22, noise=.016, smooth=25); k.tube(GOLD, [(.5, .46, .32), (.42, .12, .44), (.25, -.03, .5), (0, -.07, .54), (-.25, -.03, .5), (-.42, .12, .44), (-.5, .46, .32)], .026, seg=6); k.tube('team', [(.6, .62, .1), (.68, .85, .1), (.67, 1.08, .08)], [.05, .08, .03], seg=7)
@hat
def shako(k):
    k.lathe('hat', [(.565, .5), (.55, .7), (.56, 1.0), (.6, 1.16), (.57, 1.2), (0, 1.2)], sz=SZ); k.lathe('hat2', [(.6, 1.06), (.62, 1.16)], sz=SZ); k.lathe('hat2', [(.58, .5), (.575, .58)], sz=SZ); visor(k); k.ext(GOLD, [(0, .17), (.05, .06), (.16, .05), (.07, -.02), (.1, -.14), (0, -.07), (-.1, -.14), (-.07, -.02), (-.16, .05), (-.05, .06)], .04, at=(0, .86, .535)); k.tube('team', [(0, 1.1, .55), (0, 1.35, .6), (0, 1.52, .56)], [.05, .09, .03], seg=7); k.tube(WHITE, [(math.sin(a) * .6, .95 - .14 * math.cos(a), math.cos(a) * .58) for a in np.linspace(-1.4, 1.4, 12)], .02, seg=5)
@hat
def jingasa(k): k.lathe('hat', [(.9, .5), (.93, .53), (.6, .74), (.3, .96), (.05, 1.06), (0, 1.06)], sz=.96, seg=18); k.tube(GOLD, ring(.92, .515, sz=.96), .02, seg=5); k.cyl('team', (0, .76, .6), .14, .03, rot=(PI / 2 - .72, 0, 0), seg=14); k.cyl(WHITE, (0, .767, .607), .07, .035, rot=(PI / 2 - .72, 0, 0), seg=10); k.tube('hat*.6', [(.5, .55, .1), (.46, .08, .2), (.2, -.06, .42), (0, -.07, .46), (-.2, -.06, .42), (-.46, .08, .2), (-.5, .55, .1)], .02, seg=5)
@hat
def kabuto(k):
    k.lathe('hat', skull(.035, .5), sz=.97, seg=16, smooth=15); k.tube(GOLD, [(0, .74, .56), (0, .95, .44), (0, 1.1, .1), (0, 1.1, -.1)], .03, seg=6)
    for i in range(4): k.lathe('hat' if i % 2 else 'team', [(.67 + i * .075, .36 - i * .12), (.6 + i * .06, .5 - i * .12)], sz=1, arc=(1.05, 2 * PI - 1.05), seg=16, open=True, hollow=True); k.lathe('hat*.5', [(.59 + i * .06, .5 - i * .12), (.66 + i * .075, .36 - i * .12)], sz=1, arc=(1.05, 2 * PI - 1.05), seg=16, open=True, hollow=True)
    rows = [[(math.sin(a) * (.58 + u * .26), .56 - u * .1 * math.cos(a), math.cos(a) * (.58 + u * .26)) for a in np.linspace(-1, 1, 11)] for u in (1, 0)]; k.grid('hat*.8', rows, .035)
    for s in (-1, 1): k.ext(GOLD, [(0, 0), (s * .1, .02), (s * .34, .3), (s * .42, .72), (s * .26, .42), (s * .05, .18), (0, .16)], .035, at=(0, .62, .62), rot=(-.12, 0, 0))
    k.cyl(GOLD, (0, .7, .645), .1, .05, rot=(PI / 2, 0, 0), seg=14)
    k.both(lambda k: k.ext('team', [(0, 0), (.24, .06), (.26, .3), (.06, .24)], .05, at=(.56, .42, .2), rot=(0, 1.1, 0)))
@hat
def mempo(k): k.lathe('hat2', [(.36, -.16), (.5, .02), (.56, .16), (.53, .27)], sz=1.02, arc=(-1.15, 1.15), seg=12, open=True, hollow=True); k.lathe('hat2*.5', [(.52, .27), (.55, .16), (.49, .02), (.35, -.16)], sz=1.02, arc=(-1.15, 1.15), seg=12, open=True, hollow=True); k.ext('hat2', [(-.09, -.1), (.09, -.1), (0, .14)], .14, at=(0, .25, .57)); k.both(lambda k: k.tube(WHITE, [(.04, .17, .6), (.2, .13, .57), (.36, .2, .48)], [.035, .035, .01], seg=5)); k.box('#5a1c18', (0, .06, .55), (.26, .05, .04), rot=(.3, 0, 0))
@hat
def straw(k):
    k.lathe('hat', [(.98, .42), (1.0, .46), (.7, .68), (.35, .92), (.06, 1.08), (0, 1.08)], sz=.97, seg=20)
    for r, y in ((.86, .565), (.66, .712), (.46, .85), (.26, .985)): k.tube('hat*.8', ring(r, y, sz=.97), .018, seg=5)
    k.tube('team', [(.5, .55, .1), (.46, .08, .2), (.2, -.06, .42), (0, -.07, .46), (-.2, -.06, .42), (-.46, .08, .2), (-.5, .55, .1)], .022, seg=5)
@hat
def ninja(k):
    k.lathe('hat', skull(.02, .52), sz=.95, seg=18); k.lathe('hat', [(.44, -.16), (.55, 0), (.575, .2), (.565, .27)], sz=.98, seg=18, f=lambda a, r, y: (r, y - (.02 * max(0, math.cos(a)) if y > .2 else 0))); k.lathe('hat', [(.57, .2), (.58, .4), (.585, .6)], sz=.95, arc=(.95, 2 * PI - .95), seg=14, open=True, hollow=True); k.lathe('hat*.9', [(.6, .54), (.615, .6), (.6, .66)], sz=.95, seg=18, open=True, hollow=True); k.box(IRON, (0, .6, .56), (.34, .14, .04)); k.ball('hat', (0, .6, -.58), (.16, .14, .12), sub=1); k.both(lambda k: k.tube('team', [(.02, .6, -.6), (.1, .45, -.74), (.07, .22, -.8), (.14, 0, -.9)], [.05, .06, .06, .02], seg=6, flat=.35))
@hat
def headband(k): k.lathe('team', [(.56, .5), (.58, .54), (.575, .62), (.55, .65)], sz=SZ, seg=18, open=True, hollow=True); k.cyl(RED, (0, .58, .535), .06, .03, rot=(PI / 2, 0, 0), seg=12); k.ball('team', (0, .57, -.56), (.13, .11, .1), sub=1); k.both(lambda k: k.tube('team', [(.02, .57, -.58), (.1, .42, -.68), (.08, .22, -.7)], [.04, .05, .02], seg=6, flat=.35))
@hat
def furhat(k):
    k.lathe('hat', [(.55, .6), (.5, .8), (.34, 1.02), (.12, 1.2), (.06, 1.24), (0, 1.24)], sz=SZ, seg=12, smooth=20); k.ball('team', (0, 1.29, 0), .15, sub=1); k.lathe('fur', [(.57, .48), (.68, .52), (.71, .64), (.66, .76), (.54, .76)], sz=.96, seg=22, noise=.018, smooth=25); k.both(lambda k: k.ball('fur', (.57, .3, -.06), (.16, .5, .34), sub=2, noise=.014, smooth=25))
    for i in range(4): a = i * PI / 2 + PI / 4; k.tube('team', [(math.sin(a) * .5, .8, math.cos(a) * .47), (math.sin(a) * .33, 1.04, math.cos(a) * .31), (0, 1.24, 0)], .022, seg=5)
@hat
def spikehelm(k):
    k.lathe('metal', [(.585, .5), (.59, .62), (.54, .82), (.36, 1.02), (.14, 1.18), (.06, 1.36), (.02, 1.56), (0, 1.56)], sz=.95, seg=14, smooth=22); k.lathe('fur', [(.57, .46), (.66, .5), (.68, .58), (.62, .66), (.56, .66)], sz=.96, seg=22, noise=.014, smooth=25); k.ball('badge', (0, 1.2, 0), .15, sub=1)
    for i in range(5): a = i / 5 * 2 * PI; k.tube('team', [(0, 1.44, 0), (math.sin(a) * .1, 1.5, math.cos(a) * .1 - .05), (math.sin(a) * .17, 1.3, math.cos(a) * .17 - .2)], [.03, .05, .015], seg=5)
    for i in range(3): k.lathe('metal*.75' if i % 2 else 'metal', [(.63 + i * .03, .32 - i * .15), (.6 + i * .025, .5 - i * .15)], sz=.97, arc=(1.1, 2 * PI - 1.1), seg=14, open=True, hollow=True); k.lathe('under', [(.59 + i * .025, .5 - i * .15), (.62 + i * .03, .32 - i * .15)], sz=.97, arc=(1.1, 2 * PI - 1.1), seg=14, open=True, hollow=True)
    k.ext('badge', [(-.09, .12), (.09, .12), (.1, -.06), (0, -.16), (-.1, -.06)], .05, at=(0, .8, .52), rot=(-.3, 0, 0))
@hat
def crown(k):
    k.lathe(GOLD, [(.56, .56), (.6, .58), (.6, .7), (.57, .72)], sz=SZ, seg=24, open=True, hollow=True); k.lathe('#a8781c', [(.55, .74), (.55, .56)], sz=SZ, seg=24, open=True, hollow=True)
    for i in range(8): a = i / 8 * 2 * PI; k.ext(GOLD, [(-.15, 0), (.15, 0), (.05, .12), (0, .3), (-.05, .12)], .05, at=(math.sin(a) * .575, .68, math.cos(a) * .575 * SZ), rot=(.1, a, 0)); k.ball(['#d8343a', '#3a78d8'][i % 2], (math.sin(a) * .6, .66, math.cos(a) * .6 * SZ), .09, sub=1); k.ball(WHITE, (math.sin(a) * .6, .99, math.cos(a) * .6 * SZ), .075, sub=1)
    k.lathe('team', [(.55, .66), (.53, .8), (.36, .94), (0, .98)], sz=SZ, seg=16)
@hat
def antlers(k):
    k.lathe('fur', [(.57, .42), (.63, .5), (.62, .72), (.54, .9), (.32, 1.03), (0, 1.06)], sz=.95, seg=20, noise=.02, smooth=25)
    def horn(k): k.tube('#e6d9bd', [(.3, .9, 0), (.5, 1.12, .02), (.62, 1.4, -.04), (.56, 1.68, 0)], [.06, .055, .045, .015], seg=6); k.tube('#e6d9bd', [(.5, 1.12, .02), (.72, 1.2, .1), (.84, 1.36, .1)], [.045, .04, .012], seg=6); k.tube('#e6d9bd', [(.61, 1.36, -.03), (.78, 1.5, -.05), (.84, 1.66, -.02)], [.04, .03, .01], seg=6); k.ball('fur', (.58, .28, -.04), (.14, .5, .3), sub=2, noise=.014)
    k.both(horn); k.box('team', (0, .58, .58), (.5, .1, .05)); [k.ball(['#3aa8a0', '#e0703a', '#3aa8a0'][i], (-.15 + i * .15, .58, .62), .09, sub=1) for i in range(3)]
@hat
def bonnet(k):
    k.lathe('hat', [(.57, .52), (.66, .62), (.68, .74), (.58, .84), (0, .88)], sz=SZ, seg=16, smooth=22); e = brim(k, 'hat', .55, .56, lambda a: (.8, .05)); k.tube('hat*.7', e, .02, seg=5); k.lathe('team', [(.59, .56), (.62, .64)], sz=SZ); k.tube(WHITE, [(.45, .66, .3), (.7, .95, .1), (.66, 1.12, -.25), (.5, 1.05, -.5)], [.04, .09, .1, .02], seg=7, flat=.4)
    for i in range(8): a = i / 8 * 2 * PI; k.ball(['team', GOLD][i % 2], (math.sin(a) * .62, .62, math.cos(a) * .58), .1, sub=1)
@hat
def tophat(k): k.lathe('hat', [(.55, .56), (.54, .8), (.56, 1.3), (.58, 1.44), (.54, 1.46), (0, 1.46)], sz=SZ, seg=18); e = brim(k, 'hat', .54, .58, lambda a: (.84, .09 * abs(math.sin(a)) ** 2)); k.tube('hat*.8', e, .022, seg=5); k.lathe('team', [(.56, .62), (.555, .8)], sz=SZ, seg=18)
@hat
def miner(k): k.lathe('hat', [(.62, .54), (.6, .66), (.55, .84), (.34, 1.0), (0, 1.04)], sz=.97); brim(k, 'hat', .58, .56, lambda a: (.68 + .12 * max(0, math.cos(a)), -.02)); k.cyl(DARK, (0, .78, .57), .1, .1, rot=(PI / 2, 0, 0), seg=10); k.cyl('#fff3a8', (0, .78, .63), .075, .03, rot=(PI / 2, 0, 0), seg=10); [k.tube('hat*1.15', [(x, .72, .52), (x, .95, .36), (x, 1.06, 0), (x, .95, -.36), (x, .72, -.52)], .025, seg=5) for x in (-.14, .14)]
@hat
def moustache(k): k.both(lambda k: k.tube('beard', [(0, .22, .5), (.1, .2, .53), (.22, .2, .5), (.32, .27, .44)], [.05, .06, .045, .01], seg=6))
@hat
def goatee(k): k.both(lambda k: k.tube('beard', [(.02, .24, .51), (.14, .18, .52), (.2, .06, .47)], [.03, .03, .01], seg=5)); k.tube('beard', [(0, .02, .47), (0, -.1, .5), (0, -.24, .48)], [.06, .06, .01], seg=6)
@hat
def shades(k): k.box(BLACK, (0, .38, .5), (.9, .05, .04)); k.both(lambda k: k.box(BLACK, (.22, .35, .5), (.3, .2, .06), r=.05)); k.both(lambda k: k.box('#5a7c9a', (.18, .39, .535), (.1, .04, .01), r=.005, rot=(0, 0, .5))); k.both(lambda k: k.box(BLACK, (.5, .38, .26), (.04, .05, .5)))
@hat
def scarf(k): k.lathe('team', [(.34, -.2), (.46, -.16), (.5, -.04), (.44, .06), (.34, .06)], sz=.95, seg=16, open=True, hollow=True); k.tube('team', [(.2, -.1, -.4), (.3, -.28, -.55), (.24, -.5, -.66), (.34, -.74, -.78)], [.08, .1, .1, .03], seg=6, flat=.35)
# ---------- worn on the body: each has the bone it sits on, and is made where the body stands (y .4 to 1.3) ----------
def on(bone): return lambda f: GEAR.__setitem__(f.__name__, (bone, f)) or f
def body(p, a=.5, b=1.2, n=6):
    """the body's outline, p wider"""
    R = [(.3, .395), (.5, .41), (.7, .385), (.9, .345), (1.05, .315), (1.15, .27), (1.25, .2)]; return [(np.interp(y, [r[0] for r in R], [r[1] for r in R]) + p, y) for y in np.linspace(a, b, n)]
@on('chest')
def cuirass(k): k.lathe('metal', [(.43, .66)] + body(.055, .7, 1.2, 6) + [(.2, 1.27)], sz=.94, seg=18, f=lambda a, r, y: (r + .035 * max(0, math.cos(a)) ** 3, y)); k.box('team', (0, .96, .385), (.26, .34, .02), rot=(-.12, 0, 0)); k.box(GOLD, (0, .96, .395), (.06, .28, .02), rot=(-.12, 0, 0), r=.005); k.box(GOLD, (0, .99, .395), (.2, .06, .02), rot=(-.12, 0, 0), r=.005); k.tube('metal*.8', [(math.sin(a) * .445, .69, math.cos(a) * .42) for a in np.linspace(0, 2 * PI, 20)], .025, seg=5)
@on('hips')
def tassets(k):
    for i in range(3): k.lathe('metal' if i % 2 else 'metal*.88', [(.44 + i * .03, .5 - i * .08), (.43 + i * .02, .62 - i * .08)], sz=.95, seg=16, open=True, hollow=True)
@on('chest')
def lamellar(k):
    for i in range(4): y = .66 + i * .13; r = .44 - i * .02; k.lathe('coat2' if i % 2 else 'coat2*.82', [(r + .035, y), (r + .03, y + .03), (r - .005, y + .15)], sz=.95, seg=20, smooth=14, open=True, hollow=True)
    k.tube('team', ring(.462, .8, sz=.95), .02, seg=5); k.tube('team', ring(.44, 1.05, sz=.95), .02, seg=5); k.lathe('coat2', [(.36, 1.14), (.3, 1.24), (.2, 1.27)], sz=.95, seg=16, open=True)
@on('hips')
def skirt(k):
    for i in range(5): a = (i - 2) * 1.256; c, s = math.cos(a), math.sin(a); [k.box('coat2' if (i + j) % 2 else 'coat2*.82', (s * (.43 + j * .03), .53 - j * .1, c * (.41 + j * .03)), (.4, .12, .05), rot=(-.25, a, 0), r=.012) for j in range(3)]; k.box('team', (s * .47, .6, c * .45), (.36, .03, .05), rot=(-.25, a, 0), r=.008)
@on('upperarm.r')
def sode_r(k): [k.box('coat2' if j % 2 else 'coat2*.82', (-.33 - j * .1, 1.19 - j * .035, 0), (.13, .05, .36), rot=(0, 0, .25), r=.012) for j in range(4)]; k.box('team', (-.28, 1.215, 0), (.04, .06, .37), rot=(0, 0, .25))
@on('upperarm.l')
def sode_l(k): [k.box('coat2' if j % 2 else 'coat2*.82', (.33 + j * .1, 1.19 - j * .035, 0), (.13, .05, .36), rot=(0, 0, -.25), r=.012) for j in range(4)]; k.box('team', (.28, 1.215, 0), (.04, .06, .37), rot=(0, 0, -.25))
def pauldron(k, s):
    for j in range(3): k.lathe('metal' if j % 2 == 0 else 'metal*.88', [(.2 - j * .012, 0), (.2 - j * .012, .05), (.15, .13), (0, .17)], at=(s * (.3 + j * .085), 1.13 - j * .02, 0), rot=(0, 0, -s * (.5 + j * .35)), seg=12)
@on('upperarm.r')
def pauldron_r(k): pauldron(k, -1)
@on('upperarm.l')
def pauldron_l(k): pauldron(k, 1)
@on('upperarm.r')
def epaulet_r(k): k.cyl(GOLD, (-.3, 1.24, 0), .13, .05, seg=12); [k.cyl(GOLD, (-.3 + math.cos(a) * .12 * -1, 1.19, math.sin(a) * .12), .022, .1, seg=5) for a in np.linspace(-1.5, 1.5, 7)]
@on('upperarm.l')
def epaulet_l(k): k.cyl(GOLD, (.3, 1.24, 0), .13, .05, seg=12); [k.cyl(GOLD, (.3 + math.cos(a) * .12, 1.19, math.sin(a) * .12), .022, .1, seg=5) for a in np.linspace(-1.5, 1.5, 7)]
@on('upperarm.r')
def patch_r(k): k.cyl('team', (-.36, 1.11, 0), .15, .1, rot=(0, 0, PI / 2), seg=12)
@on('upperarm.l')
def patch_l(k): k.cyl('team', (.36, 1.11, 0), .15, .1, rot=(0, 0, PI / 2), seg=12)
@on('chest')
def straps(k):
    for s in (-1, 1): k.tube(WHITE, [(s * .2, 1.24, -.1), (s * .2, 1.25, .12), (s * .1, 1.08, .315), (-s * .12, .86, .375), (-s * .3, .7, .31), (-s * .41, .66, .05), (-s * .3, .7, -.28), (-s * .05, .92, -.36), (s * .14, 1.12, -.28), (s * .2, 1.24, -.1)], .05, seg=6, flat=.35)
    k.box(GOLD, (0, .97, .37), (.12, .12, .03), rot=(-.15, 0, PI / 4))
@on('chest')
def sash(k): k.tube('team', [(.2, 1.25, -.08), (.2, 1.26, .12), (.1, 1.08, .32), (-.12, .86, .38), (-.3, .7, .31), (-.42, .64, .05), (-.3, .72, -.28), (-.05, .94, -.36), (.14, 1.12, -.28), (.2, 1.25, -.08)], .075, seg=7, flat=.3)
@on('chest')
def vest(k):
    k.lathe('under', body(.045, .66, 1.16, 5), sz=.95, seg=14, open=True, hollow=True); [k.box('under*1.15', (x, .74, .42), (.17, .2, .1), r=.025) for x in (-.2, 0, .2)]; [k.box('under*.8', (x, .8, .475), (.17, .05, .02), r=.01) for x in (-.2, 0, .2)]; k.both(lambda k: k.box('under', (.2, 1.17, .0), (.11, .08, .56), r=.03)); k.box('team', (.2, 1.0, .37), (.15, .1, .03), rot=(-.15, .2, 0)); k.box(DARK, (-.22, 1.02, .37), (.09, .18, .08), rot=(-.15, 0, 0)); k.tube(DARK, [(-.22, 1.1, .38), (-.24, 1.3, .36)], .012, seg=5)
@on('chest')
def pack(k): k.box('cloth', (0, .93, -.46), (.5, .48, .24), r=.06, seg=2); k.box('cloth*.85', (0, .84, -.6), (.34, .22, .1), r=.03); k.cyl('cloth2', (0, 1.24, -.44), .11, .6, rot=(0, 0, PI / 2), seg=10); k.both(lambda k: k.tube(LEATHER, [(.17, 1.25, -.3), (.2, 1.27, .05), (.2, 1.06, .3), (.24, .84, .33)], .032, seg=5, flat=.5)); [k.box(LEATHER, (x, 1.24, -.44), (.04, .24, .24), r=.02) for x in (-.18, .18)]
@on('chest')
def medkit(k): k.box(WHITE, (0, .95, -.48), (.58, .5, .26), r=.05, seg=2); k.box(RED, (0, .95, -.62), (.32, .1, .02), r=.005); k.box(RED, (0, .95, -.62), (.1, .32, .02), r=.005); k.both(lambda k: k.tube(LEATHER, [(.17, 1.25, -.3), (.2, 1.27, .05), (.2, 1.06, .3), (.24, .84, .33)], .032, seg=5, flat=.5))
@on('chest')
def quiver(k):
    k.cyl(LEATHER, (-.05, 1.0, -.42), .12, .6, rot=(0, 0, .45), seg=10, top=.14); k.cyl('team', (-.16, 1.24, -.42), .15, .07, rot=(0, 0, .45), seg=10)
    for i in range(5): a = i * 1.256; x, z = -.2 + math.cos(a) * .07, -.42 + math.sin(a) * .07; k.tube(WOOD, [(x, 1.2, z), (x - .1, 1.42, z)], .014, seg=5); k.box(WHITE, (x - .11, 1.44, z), (.09, .15, .015), rot=(0, 0, .45), r=.003); k.box('team', (x - .11, 1.44, z), (.015, .15, .09), rot=(0, 0, .45), r=.003)
    k.tube(LEATHER, [(-.16, 1.2, -.3), (-.2, 1.27, .0), (-.08, 1.08, .32), (.16, .84, .37), (.34, .7, .2)], .035, seg=5, flat=.5)
@on('chest')
def backbanner(k): k.tube(WOOD2, [(0, .7, -.4), (0, 2.75, -.46)], .03, seg=6); k.tube(WOOD2, [(0, 2.68, -.46), (.52, 2.68, -.46)], .022, seg=6); k.grid('team', [[(x, y, -.46 + .03 * math.sin(y * 5 + x * 3)) for x in (.03, .18, .34, .5)] for y in np.linspace(1.5, 2.66, 7)], .025); k.cyl(WHITE, (.265, 2.25, -.46), .15, .07, rot=(PI / 2, 0, 0), seg=14); k.cyl('team', (.265, 2.25, -.46), .08, .09, rot=(PI / 2, 0, 0), seg=10)
@on('chest')
def ruff(k): k.lathe(WHITE, [(.26, 1.2), (.5, 1.24), (.52, 1.27), (.5, 1.3), (.26, 1.3)], seg=28, f=lambda a, r, y: (r, y + (.035 * math.sin(a * 14) if r > .4 else 0)), smooth=20)
@on('hips')
def tails(k): k.both(lambda k: k.grid('coat', [[(x, y, -.38 - .1 * (.6 - y) * 2 + .02 * math.cos(x * 9)) for x in (.02, .14, .28, .38)] for y in (.14, .3, .46, .6)], .035)); k.both(lambda k: k.ext('team', [(.2, .16), (.38, .16), (.38, .34)], .05, at=(0, 0, -.45), rot=(0, 0, 0)))
@on('hips')
def robe(k): k.lathe('coat', [(.52, .06), (.5, .1), (.44, .36), (.41, .6)], sz=.95, seg=18, smooth=24, f=lambda a, r, y: (r + .018 * math.cos(a * 9) * (y < .5), y)); k.lathe('coat2', [(.535, .05), (.53, .13)], sz=.95, seg=18, open=True, hollow=True, f=lambda a, r, y: (r + .018 * math.cos(a * 9), y))
@on('hips')
def tabard(k): [k.grid('team', [[(x, y, z * (.42 + (.6 - y) * .1)) for x in (-.2, 0, .2)][::int(z)] for y in (.2, .35, .5, .62)], .03) for z in (1, -1)]
@on('chest')
def tabard2(k): k.lathe('team', body(.03, .58, 1.22, 7), sz=.95, seg=18, open=True, hollow=True); k.ext(GOLD, [(0, .14), (.05, .05), (.14, .05), (.07, -.02), (.1, -.13), (0, -.06), (-.1, -.13), (-.07, -.02), (-.14, .05), (-.05, .05)], .04, at=(0, .97, .375), rot=(-.14, 0, 0))
@on('hips')
def belt2(k): k.lathe('team', [(.425, .56), (.445, .58), (.44, .68), (.415, .7)], sz=.95, seg=18, open=True, hollow=True); k.tube('team', [(.2, .6, .42), (.24, .42, .48), (.2, .24, .47)], [.05, .06, .03], seg=6, flat=.4)
@on('hips')
def scabbard(k): k.tube('#2a2530', [(.4, .66, .16), (.46, .5, -.2), (.5, .4, -.62), (.5, .38, -.86)], [.05, .05, .045, .03], seg=7); k.cyl(GOLD, (.395, .67, .2), .07, .04, rot=(PI / 2 - .3, 0, 0), seg=8)
@on('hips')
def pistols(k): k.both(lambda k: (k.box(LEATHER, (.43, .46, .02), (.09, .26, .16), r=.03), k.box(WOOD2, (.45, .62, -.03), (.06, .14, .07), r=.02, rot=(.4, 0, 0))))
@on('chest')
def furcollar(k): k.lathe('fur', [(.3, 1.12), (.44, 1.12), (.48, 1.2), (.42, 1.28), (.26, 1.3)], seg=20, noise=.016, smooth=25)
@on('chest')
def drum(k): k.cyl('team', (0, .66, .58), .26, .32, seg=16); [k.cyl(GOLD, (0, y, .58), .275, .05, seg=16) for y in (.51, .81)]; k.cyl(WHITE, (0, .83, .58), .24, .02, seg=16); k.tube(WHITE, [(.2, 1.25, -.1), (.2, 1.24, .15), (0, .9, .4), (-.2, .75, .42)], .035, seg=5, flat=.4)
# ---------- carried ----------
def grip(k, c=LEATHER, a=-.3, b=.14, r=.05): k.tube(c, [(0, a, 0), (0, b, 0)], r, seg=8)
def pole(k, c=WOOD, a=-1.1, b=1.3, r=.042): k.tube(c, [(0, a, 0), (0, b, 0)], r, seg=8)
@hand
def sabre(k): k.ext('metal', [(-.05, .15), (.05, .15), (.06, .6), (.01, 1.05), (-.09, 1.34), (-.03, 1.0), (-.03, .6)], .035); grip(k, BLACK); k.tube(GOLD, [(0, -.28, 0), (.16, -.2, 0), (.17, .05, 0), (.03, .15, 0)], .025, seg=6); k.box(GOLD, (0, .15, 0), (.22, .05, .14))
@hand
def katana(k): k.ext('#e4ebf0', [(-.035, .16), (.045, .16), (.05, .6), (.0, 1.1), (-.1, 1.5), (-.13, 1.5), (-.075, 1.1), (-.03, .6)], .03); k.cyl(GOLD, (0, .15, 0), .12, .035, seg=14); grip(k, '#262a38', -.4, .14, .045); [k.cyl('team', (0, -.33 + i * .1, 0), .052, .03, seg=8, b=.005) for i in range(5)]
@hand
def spear(k): pole(k, WOOD, -1.1, 1.35); k.ext('metal', [(0, .52), (.1, .14), (.05, 0), (-.05, 0), (-.1, .14)], .05, at=(0, 1.38, 0)); k.cyl(IRON, (0, 1.36, 0), .06, .12, seg=8); k.tube('team', [(0, 1.28, 0), (.08, 1.18, .02), (.06, 1.0, .03)], [.05, .07, .02], seg=6)
@hand
def yari(k): pole(k, '#4a2020', -1.2, 1.5, .036); k.ext('#e4ebf0', [(0, .46), (.045, .32), (.04, 0), (-.04, 0), (-.045, .32)], .035, at=(0, 1.52, 0)); k.cyl(GOLD, (0, 1.5, 0), .055, .1, seg=8); k.grid('team', [[(x, y, 0) for x in (.03, .16, .28)] for y in (1.12, 1.26, 1.4)], .02)
@hand
def halberd(k): pole(k, WOOD, -1.1, 1.3); k.ext('metal', [(.04, -.18), (.36, -.3), (.44, 0), (.36, .3), (.04, .16)], .045, at=(0, 1.2, 0)); k.ext('metal', [(-.04, .1), (-.3, .0), (-.04, -.1)], .045, at=(0, 1.2, 0)); k.ext('metal', [(0, .5), (.06, .1), (.04, 0), (-.04, 0), (-.06, .1)], .045, at=(0, 1.34, 0)); k.cyl(GOLD, (0, 1.0, 0), .06, .07, seg=8); k.tube('team', [(0, .96, 0), (.06, .86, .03), (.04, .72, .03)], [.05, .06, .02], seg=6)
@hand
def naginata(k): pole(k, '#6a2620', -1.1, 1.05); k.ext('#e4ebf0', [(-.05, 0), (.05, 0), (.07, .35), (.0, .7), (-.16, .9), (-.07, .55), (-.04, .3)], .035, at=(0, 1.1, 0)); k.cyl(GOLD, (0, 1.08, 0), .08, .05, seg=10); k.tube('team', [(0, 1.0, 0), (.08, .9, .02), (.06, .74, .03)], [.05, .06, .02], seg=6)
@hand
def glaive(k): pole(k, WOOD2, -1.1, 1.0); k.ext('metal', [(-.05, 0), (.06, 0), (.2, .3), (.16, .62), (-.02, .86), (-.03, .4)], .045, at=(0, 1.04, 0)); k.cyl('badge', (0, 1.02, 0), .075, .08, seg=8); [k.tube('team', [(0, .96, 0), (.05 * s, .84, .05), (.07 * s, .64, .05)], [.04, .06, .02], seg=6) for s in (-1, 1)]
@hand
def lance(k): k.tube('team', [(0, -.5, 0), (0, .1, 0)], .05, seg=8); k.lathe(WHITE, [(.06, .14), (.085, .2), (.07, 1.1), (.035, 2.1)], seg=10); k.lathe('metal', [(.17, .1), (.13, .2), (.06, .34)], seg=12); k.lathe('metal', [(.05, 2.06), (.06, 2.16), (0, 2.45)], seg=8); [k.tube('team', [(math.cos(i * .8) * (.085 - i * .003), .3 + i * .11, math.sin(i * .8) * (.085 - i * .003)) for i in range(16)], .022, seg=5)]; k.grid('team', [[(x, y - x * .1, 0) for x in (.03, .2, .38)] for y in (1.62, 1.75, 1.9)], .02)
@hand
def staff(k): pole(k, WOOD, -.95, 1.0, .045); k.tube(WOOD, [(0, .95, 0), (.14, 1.1, 0), (.14, 1.3, 0), (0, 1.4, 0), (-.1, 1.34, 0)], [.05, .05, .045, .04, .02], seg=7); k.ball('#7ff0a0', (.0, 1.2, 0), .2, sub=2); k.tube('team', [(0, .84, 0), (.08, .7, .03), (.05, .5, .04)], [.05, .06, .02], seg=6)
@hand
def hammer(k): pole(k, WOOD, -.22, .5, .035); k.box(IRON, (0, .52, 0), (.36, .17, .17), r=.025)
@hand
def pickaxe(k): pole(k, WOOD, -.4, .74, .04); k.tube(IRON, [(-.46, .58, 0), (-.24, .74, 0), (0, .78, 0), (.24, .74, 0), (.46, .58, 0)], [.012, .05, .065, .05, .012], seg=6); k.box(DARK, (0, .77, 0), (.14, .15, .14))
@hand
def wrench(k): pole(k, STEEL, -.16, .42, .035); k.ext(STEEL, [(-.05, 0), (.05, 0), (.13, .12), (.1, .26), (.04, .2), (.04, .12), (-.04, .12), (-.04, .2), (-.1, .26), (-.13, .12)], .06, at=(0, .4, 0))
@hand
def torch(k): pole(k, WOOD, -.3, .4, .035); k.cyl(DARK, (0, .46, 0), .075, .16, seg=8, top=.1); k.ball('#ffb030', (0, .66, 0), (.2, .34, .2), sub=2); k.ball('#fff0a0', (0, .6, 0), (.11, .2, .11), sub=1)
@hand
def rammer(k): pole(k, WOOD, -.9, 1.1, .03); k.cyl('#d8cdb8', (0, 1.16, 0), .08, .24, seg=9)
# guns: z is forwards
def barrel(k, a, b, r, c=DARK, y=.05): k.tube(c, [(0, y, a), (0, y, b)], r, seg=8)
@hand
def musket(k): k.ext(WOOD, [(-.62, -.17), (-.6, .03), (-.3, .05), (-.1, .02), (1.0, .03), (1.0, -.05), (.1, -.07), (-.1, -.09), (-.32, -.12)], .085, rot=(0, -PI / 2, 0), r=.02); barrel(k, 0, 1.42, .032, '#6a7580'); [k.cyl(BRASS, (0, .03, z), .05, .05, rot=(PI / 2, 0, 0), seg=8) for z in (.35, .7, .98)]; k.box(IRON, (-.055, .03, 0), (.03, .09, .16)); k.ext(IRON, [(0, 0), (.05, .1), (.11, .12), (.07, .02)], .03, at=(-.055, .05, -.02), rot=(0, -PI / 2, 0)); k.tube(BRASS, [(0, -.08, .08), (0, -.15, .03), (0, -.15, -.05), (0, -.08, -.08)], .014, seg=5); k.ext(STEEL, [(-.012, 0), (.03, 0), (.01, .42), (-.01, .42)], .03, at=(0.0, .02, 1.36), rot=(PI / 2, 0, 0), r=.004)
@hand
def rifle(k): k.ext(WOOD2, [(-.6, -.19), (-.6, .0), (-.28, .05), (-.06, .03), (.62, .03), (.62, -.06), (.08, -.08), (-.1, -.1), (-.3, -.13)], .09, rot=(0, -PI / 2, 0), r=.02); barrel(k, 0, 1.12, .034); k.box(IRON, (0, .065, -.02), (.07, .07, .26)); k.tube(STEEL, [(.03, .06, -.06), (.11, .04, -.06)], .018, seg=6); k.ball(STEEL, (.125, .03, -.06), .05, sub=1); k.box(DARK, (0, -.13, .07), (.06, .12, .12)); [k.cyl(BRASS, (0, .03, z), .052, .04, rot=(PI / 2, 0, 0), seg=8) for z in (.34, .58)]; k.box(DARK, (0, .1, 1.08), (.02, .05, .03))
@hand
def carbine(k): k.ext('#50545a', [(-.5, -.2), (-.5, -.02), (-.2, .05), (.28, .05), (.28, -.07), (-.06, -.09), (-.22, -.1)], .09, rot=(0, -PI / 2, 0), r=.02); k.box(DARK, (0, -.01, .44), (.1, .12, .34)); barrel(k, .5, .92, .026, y=.01); k.cyl(DARK, (0, .01, .9), .04, .1, rot=(PI / 2, 0, 0), seg=8); k.box(BLACK, (0, -.2, .1), (.065, .26, .12), rot=(-.22, 0, 0)); k.box(BLACK, (0, -.16, -.08), (.06, .16, .08), rot=(.3, 0, 0)); k.cyl(BLACK, (0, .12, .08), .045, .18, rot=(PI / 2, 0, 0), seg=8); k.cyl('#ff5040', (0, .12, .175), .03, .01, rot=(PI / 2, 0, 0), seg=8); k.box(DARK, (0, -.1, .5), (.05, .12, .05))
@hand
def smg(k): k.ext(WOOD2, [(-.5, -.18), (-.5, -.02), (-.2, .04), (-.16, -.07)], .085, rot=(0, -PI / 2, 0), r=.02); k.box(DARK, (0, .0, .1), (.085, .12, .56)); barrel(k, .36, .88, .034, y=.01); [k.cyl(DARK, (0, .01, .48 + i * .07), .05, .025, rot=(PI / 2, 0, 0), seg=8) for i in range(5)]; k.cyl(BLACK, (0, -.16, .16), .13, .09, rot=(0, 0, PI / 2), seg=14); k.box(WOOD2, (0, -.14, -.1), (.06, .17, .08), rot=(.3, 0, 0)); k.box(WOOD2, (0, -.11, .42), (.06, .14, .07))
@hand
def sniper(k): k.ext('#5d6a4a', [(-.62, -.17), (-.62, .03), (-.3, .05), (.3, .04), (.3, -.06), (-.06, -.08), (-.3, -.1)], .09, rot=(0, -PI / 2, 0), r=.02); barrel(k, .2, 1.5, .03, y=.02); k.cyl(DARK, (0, .02, 1.5), .05, .14, rot=(PI / 2, 0, 0), seg=8); k.cyl(BLACK, (0, .15, .06), .05, .42, rot=(PI / 2, 0, 0), seg=10); k.cyl('#8fd0ff', (0, .15, .275), .042, .01, rot=(PI / 2, 0, 0), seg=10); [k.tube(DARK, [(0, -.02, .7), (s * .14, -.3, .74)], .016, seg=5) for s in (-1, 1)]
@hand
def longrifle(k): k.ext(WOOD, [(-.66, -.2), (-.64, .0), (-.3, .05), (-.08, .02), (1.3, .03), (1.3, -.04), (.1, -.06), (-.1, -.08), (-.34, -.12)], .075, rot=(0, -PI / 2, 0), r=.018); barrel(k, 0, 1.62, .03, '#6a7580'); k.box(BRASS, (-.045, -.06, -.42), (.012, .09, .17)); [k.cyl(BRASS, (0, .03, z), .046, .04, rot=(PI / 2, 0, 0), seg=8) for z in (.4, .85, 1.25)]; k.box(IRON, (-.05, .03, 0), (.03, .09, .16)); k.ext(IRON, [(0, 0), (.05, .1), (.11, .12), (.07, .02)], .03, at=(-.05, .05, -.02), rot=(0, -PI / 2, 0)); k.tube('team', [(0, -.06, .5), (.03, -.2, .5), (.02, -.32, .47)], [.03, .04, .01], seg=5)
@hand
def pistol(k): k.ext(WOOD2, [(-.06, -.24), (.06, -.24), (.06, -.02), (.16, .04), (-.04, .05)], .07, rot=(0, -PI / 2, 0), r=.015); barrel(k, .0, .48, .035, y=.04); k.cyl(IRON, (0, .03, .1), .065, .13, rot=(PI / 2, 0, 0), seg=8); k.box(DARK, (0, .1, -.05), (.03, .06, .04))
@hand
def rocketgun(k): k.tube('#5d6a4a', [(0, .12, -.7), (0, .12, .8)], .085, seg=10); k.cyl(DARK, (0, .12, -.72), .12, .1, rot=(PI / 2, 0, 0), seg=10); k.lathe(RED, [(.07, 0), (.12, .1), (.09, .24), (0, .4)], at=(0, .12, .78), rot=(PI / 2, 0, 0), seg=10); k.box(BLACK, (0, -.06, .02), (.06, .2, .08)); k.box(DARK, (.12, .16, .1), (.08, .12, .16))
def bow(k, h, c, tip, back=0):
    """held in the left hand; z is forwards (where the arrow goes)"""
    p = [(0, h * math.sin(a) * 1.0, -.34 * h * (1 - math.cos(a * 1.0)) * 1.6 + (tip * max(0, abs(a) - .95))) for a in np.linspace(-1.25, 1.25, 15)]; k.tube(c, p, [.014 + .03 * math.cos(a * 1.1) for a in np.linspace(-1.25, 1.25, 15)], seg=7); k.tube(LEATHER, [(0, -.12, .0), (0, .12, .0)], .048, seg=8); return p
for nm, h, c, tip in (('shortbow', .66, '#8a5230', .0), ('longbow', 1.05, '#a8763e', .0), ('recurve', .62, '#5a2c20', .75), ('yumi', 1.15, '#2c2a30', .25)):
    def mk(k, h=h, c=c, tip=tip, nm=nm):
        p = bow(k, h, c, tip); [k.cyl('team' if nm != 'longbow' else GOLD, (0, s * .2, -.005), .05, .05, seg=8) for s in (-1, 1)]; k.ends = (p[0], p[-1])
    HAND[nm] = mk
@hand
def arrow(k): k.tube(WOOD, [(0, 0, 0), (0, 0, .95)], .016, seg=5); k.lathe(IRON, [(.03, 0), (.045, .03), (0, .15)], at=(0, 0, .94), rot=(PI / 2, 0, 0), seg=6); [k.box('team', (0, 0, .1), (.1, .012, .17), rot=(0, 0, a), r=.003) for a in (0, 2.09, 4.19)]
@hand
def heater(k):
    o = [(-.42, .44), (.42, .44), (.42, .05), (.28, -.3), (0, -.56), (-.28, -.3), (-.42, .05)]; k.ext('metal', o, .07, r=.02); k.ext('team', [(x * .87, y * .87) for x, y in o], .1, r=.015); k.box(GOLD, (0, .0, .05), (.09, .76, .03), r=.008); k.box(GOLD, (0, .1, .05), (.66, .09, .03), r=.008)
@hand
def roundshield(k): k.cyl(WOOD2, (0, 0, 0), .46, .07, rot=(PI / 2, 0, 0), seg=20); k.cyl('team', (0, 0, .03), .4, .06, rot=(PI / 2, 0, 0), seg=20); k.tube('metal', [(math.cos(a) * .45, math.sin(a) * .45, .03) for a in np.linspace(0, 2 * PI, 25)], .03, seg=6); k.ball('badge', (0, 0, .07), (.24, .24, .16), sub=2); [k.ball('badge', (math.cos(a) * .3, math.sin(a) * .3, .06), .07, sub=1) for a in np.linspace(0, 2 * PI, 7)[:-1]]
@hand
def book(k): k.box('#8a2c2c', (0, 0, 0), (.34, .42, .1), r=.015); k.box(WHITE, (.01, 0, 0), (.33, .39, .07), r=.005); k.box(GOLD, (0, 0, .052), (.05, .24, .01), r=.003); k.box(GOLD, (0, .04, .052), (.16, .05, .01), r=.003)
@hand
def bag(k): k.box(WHITE, (0, -.26, 0), (.4, .3, .18), r=.04, seg=2); k.tube(LEATHER, [(-.1, -.12, 0), (-.08, .02, 0), (.08, .02, 0), (.1, -.12, 0)], .025, seg=6); [k.box(RED, (0, -.26, s * .095), (.2, .06, .01), r=.003) for s in (-1, 1)]; [k.box(RED, (0, -.26, s * .095), (.06, .2, .01), r=.003) for s in (-1, 1)]
@hand
def horn(k): k.tube('#efe3c8', [(0, 0, -.1), (0, .02, .1), (0, .12, .3), (0, .3, .42)], [.02, .04, .07, .12], seg=9); k.cyl(GOLD, (0, .07, .22), .07, .05, rot=(1.1, 0, 0), seg=9)
@hand
def bucket(k): k.cyl(WOOD, (0, -.34, 0), .15, .28, seg=10, top=.19); k.cyl('#7ec4e8', (0, -.21, 0), .16, .01, seg=10); k.tube(IRON, [(-.18, -.22, 0), (-.1, -.03, 0), (.1, -.03, 0), (.18, -.22, 0)], .014, seg=5); [k.cyl(IRON, (0, y, 0), .175 + y * .0, .03, seg=10) for y in (-.28,)]
@hand
def shovel(k): pole(k, WOOD, -.5, .8, .035); k.ext(STEEL, [(-.14, 0), (.14, 0), (.14, .26), (0, .4), (-.14, .26)], .04, at=(0, .8, 0)); k.tube(WOOD, [(-.1, -.5, 0), (.1, -.5, 0)], .035, seg=6)
@hand
def scythe(k): pole(k, WOOD, -.7, .9, .035); k.tube(STEEL, [(0, .9, 0), (-.25, 1.0, 0), (-.5, .96, 0), (-.7, .8, 0)], [.05, .06, .05, .01], seg=6, flat=.25)
