"""Landing gear for the printable 1:48 desk model in ../project.

Same look as gear.py, which is for the Blender file, but thick enough to print and with real hinges: each leg turns on
one 1 mm wire. The doors have no hinge of their own: the page poses them, and on a print they are glued shut or open.
Coordinates are the part files' own: mm, x to the aircraft's left, nose towards -y, z from the aircraft's datum.
"""
import numpy as np
from manifold3d import Manifold as M, OpType as OP
from gear import rod, ball, box, prism, plate, wheel, rot, axis_angle, u, GROUND, R_MAIN, W_MAIN, R_NOSE, W_NOSE
from bays import NOSE, MAIN_DESK as MAIN

ADD = lambda L: M.batch_boolean([m for m in L if m is not None], OP.Add)
PIN = .56                                   # hole for a 1 mm wire
GAP = .17                                   # door to body: half the drawn seam
FLIP = lambda m: m.mirror((1, 0, 0))
NOSE_FULL = NOSE + [(-x, y) for x, y in NOSE[::-1] if x > 0]

class Leg:
    def __init__(s, name, pivot, R, parts, fat): s.name, s.pivot, s.R, s.parts, s.fat = name, np.array(pivot, float), R, parts, fat; s.axis, s.angle = axis_angle(R)
    def at(s, m, k): X = rot(s.axis, s.angle * k); return m.transform(np.column_stack([X, s.pivot - X @ s.pivot]))
    def solid(s): return ADD([m for v in s.parts.values() for m in v])

# ------------------------------------------------------------------ nose leg: folds straight forward
def nose_leg():
    T, A = np.array([0, -82, -9.6]), np.array([0, -82.6, GROUND + R_NOSE]); d = A - T; at = lambda k: T + d * k
    yoke = A + [0, 0, R_NOSE + 1.35]; k0 = (T[2] - yoke[2]) / -d[2]; half = 3.5; bore = rod(T - [9, 0, 0], T + [9, 0, 0], PIN, n=24)
    white = [rod(at(0), at(.50), 1.40), rod(at(.44), at(.52), 1.75), rod(T - [half, 0, 0], T + [half, 0, 0], 1.45),
             rod(at(.40) + [0, -1.1, 0], T + [2.6, -.2, 0], .6), rod(at(.40) + [0, -1.1, 0], T + [-2.6, -.2, 0], .6), rod(yoke + [0, 0, 1.7], yoke + [0, 0, -.2], 1.45, 1.65),
             plate([yoke + [-2.8, 0, -.15], yoke + [2.8, 0, -.15], yoke + [0, 0, .9]], .6), rod(A - [3.2, 0, 0], A + [3.2, 0, 0], .8)]
    for s in (1, -1): white += [plate([yoke + [s * 2.8, 0, -.15], A + [s * 2.8, 0, 0]], .55), rod(A + [s * 2.35, 0, 0], A + [s * 3.4, 0, 0], .95)]
    mid = at((.50 + k0) / 2) + [0, 2.9, 0]
    white += [plate([at(.49) + [x, 1.4, 0] for x in (-.7, .7)] + [mid], .45), plate([yoke + [x, 1.2, 1.2] for x in (-.7, .7)] + [mid], .45)]
    lamp = [rod(at(.30) + [0, -1.0, 0], at(.30) + [0, -2.7, 0], .8, 1.2)]; lens = [rod(at(.30) + [0, -2.6, 0], at(.30) + [0, -2.95, 0], 1.0)]
    tyre, hub = wheel(A, R_NOSE, W_NOSE, 2.75)
    fat = ADD([rod(T, A, 2.2), rod(T - [half + .35, 0, 0], T + [half + .35, 0, 0], 1.85), rod(at(.40) + [0, -1.1, 0], T + [2.6, -.2, 0], 1.0), rod(at(.40) + [0, -1.1, 0], T + [-2.6, -.2, 0], 1.0),
               rod(A - [3.7, 0, 0], A + [3.7, 0, 0], 1.3), rod(A - [2.4, 0, 0], A + [2.4, 0, 0], R_NOSE + .4), plate([yoke - [2.8, 0, 0], yoke + [2.8, 0, 0], A + [2.8, 0, 0], A - [2.8, 0, 0]], .9), plate([at(.49) + [0, 1.4, 0], mid, yoke + [0, 1.2, 1.2]], 1.2),
               rod(at(.30), at(.30) + [0, -3.3, 0], 1.6)])
    return Leg("nose", T, rot((1, 0, 0), -np.pi / 2), {"white": [ADD(white) - bore], "chrome": [rod(at(.48), yoke + [0, 0, 1], 1.0)], "lamp": lamp, "lens": lens, "tyre": [tyre], "hub": [hub]}, fat)

# ------------------------------------------------------------------ left main leg: one skewed hinge swings it forward and lays the wheel against the skin
N_IN = u([-(-3.3 + 15.0), 0, 43.4 - 28.0]); SLOPE = np.array([N_IN[2], 0, -N_IN[0]]); MIDSKIN = np.array([35.7, 0, -15.1])
MT, MA, OFF = np.array([36.5, 48.0, -1.5]), np.array([41.0, 42.6, GROUND + R_MAIN]), 4.2
def main_turn(slide=4.0, depth=6.5):
    """the one turn about MT that takes the wheel from standing to lying `depth` inside the skin"""
    C = MA + [OFF, 0, 0]; w = C - MT; C1 = MIDSKIN + SLOPE * slide + N_IN * depth; C1[1] = MT[1] - np.sqrt(w @ w - (C1[0] - MT[0])**2 - (C1[2] - MT[2])**2); w1 = C1 - MT
    k = w[0] / np.linalg.norm(w); e = u(w1); p = u(-N_IN - (-N_IN @ e) * e); a1 = k * e + np.sqrt(1 - k * k) * p
    fr = lambda w, a: (lambda e1: (lambda e2: np.column_stack([e1, e2, np.cross(e1, e2)]))(u(a - (a @ e1) * e1)))(u(w)); return fr(w1, a1) @ fr(w, np.array([1., 0, 0])).T
def main_leg():
    T, A, C = MT, MA, MA + [OFF, 0, 0]; d = A - T; at = lambda k: T + d * k; ax = u(d); R = main_turn(); pin = axis_angle(R)[0]; aft = u(np.array([0, 1., 0]) - ax[1] * ax); side = np.cross(ax, aft); half = 2.7; bore = rod(T - pin * 9, T + pin * 9, PIN, n=24)
    mid = at(.76) + aft * 3.5
    white = [rod(at(0), at(.55), 1.75), rod(at(.49), at(.57), 2.15), rod(at(.24), at(.30), 2.05), rod(T - pin * half, T + pin * half, 1.6), rod(at(.40), T + pin * 1.9, .75), rod(at(.40), T - pin * 1.9, .75), rod(at(.93), at(1.02), 1.55, 1.9),
             ball(A, 1.95), rod(A, C, 1.3), plate([at(.55) + aft * 1.7 + side * x for x in (-.8, .8)] + [mid], .48), plate([at(.95) + aft * 1.3 + side * x for x in (-.8, .8)] + [mid], .48)]
    brake = [rod(A + [1.0, 0, 0], A + [3.1, 0, 0], 3.5, 3.75, 64)] + [rod(A + [.75, 2.5 * np.cos(q), 2.5 * np.sin(q)], A + [1.4, 2.5 * np.cos(q), 2.5 * np.sin(q)], .62, n=20) for q in np.arange(6) * np.pi / 3]
    tyre, hub = wheel(C, R_MAIN, W_MAIN, 4.35)
    fat = ADD([rod(T, at(.6), 2.6), rod(at(.5), A, 1.95), ball(A, 2.4), rod(T - pin * (half + .35), T + pin * (half + .35), 2.0), rod(at(.40), T + pin * 1.9, 1.15), rod(at(.40), T - pin * 1.9, 1.15), plate([at(.55) + aft * 1.7, mid, at(.95) + aft * 1.3], 1.4), rod(C - [2.9, 0, 0], C + [2.9, 0, 0], R_MAIN + .4, n=64), rod(A + [.3, 0, 0], C, 4.2)])
    return Leg("main", T, R, {"white": [ADD(white) - bore], "chrome": [rod(at(.52), at(.96), 1.15)], "brake": brake, "tyre": [tyre], "hub": [hub]}, fat)

# ------------------------------------------------------------------ bays, lugs and doors
def bays(B0, inset):
    """B0: the smooth outer body; inset: the same, 1.3 mm inside. Returns the cutter, what is added back, the wires' channels and the doors"""
    N, G = nose_leg(), main_leg(); steps = np.linspace(0, 1, 25); sweep = {L.name: ADD([L.at(L.fat.simplify(.05), k) for k in steps]).simplify(.05) for L in (N, G)}
    nb = prism(NOSE_FULL, -40, -3.0) + (sweep["nose"] ^ inset); mb = ((prism(MAIN, -40, 5.0) - B0.translate(tuple(N_IN * 11.0))) ^ B0.translate((0, 0, -1.8))) + (sweep["main"] ^ inset)      # at least 1.8 mm of roof
    # lugs that carry the wires, trimmed clear of the moving leg
    p = G.axis; T = G.pivot; lug = ADD([M.batch_hull([rod(T + p * s * 3.05, T + p * s * 4.9, 1.75), rod(T + p * s * 3.05 + N_IN * 5, T + p * s * 4.9 + N_IN * 5, 1.75)]) for s in (1, -1)])
    lug = (lug ^ inset) - sweep["main"]
    x = lambda v, r: rod(v[0], v[1], r, n=24)
    mwire = (T + p * 4.7, T - p * 13.5); nwire = (N.pivot - [6.6, 0, 0], N.pivot + [20, 0, 0]); channel = [x(mwire, PIN), FLIP(x(mwire, PIN)), x(nwire, PIN)]
    # shallow ribs and pipes on the walls
    fold = lambda L: ADD([sweep[L.name]]); ribs = ADD([box(-60, 60, y - .5, y + .5, -40, 20) for y in np.arange(-116, -78, 4.6)])
    lin = [((((nb - nb.translate((0, 0, -1.3))) + (nb - prism(NOSE_FULL, -40, 20, -1.0))) ^ ribs ^ B0.translate((0, 0, 1.9))) ^ prism(NOSE_FULL, -40, 20)) - sweep["nose"]]
    ribs = ADD([box(20, 50, y - .5, y + .5, -40, 20) for y in np.arange(15, 50, 5.2)]); deep = mb ^ B0.translate(tuple(N_IN * 2.3)) ^ prism(MAIN, -40, 20)
    r = (((deep ^ B0.translate(tuple(N_IN * 9.6))) + (deep - prism(MAIN, -40, 20, -1.0))) ^ ribs) - sweep["main"]
    lin += [r, FLIP(r)]
    chips = lambda m: ADD([q for q in m.decompose() if q.volume() > 1.0])
    lining = chips(ADD(lin)); cutter = ADD([nb, mb, FLIP(mb)]); lugs = ADD([lug, FLIP(lug)])
    body = ((B0 - cutter) + lining + lugs) - ADD(channel)
    def door(outline, nin, a, b, swing, moving):
        pr = prism(outline, -40, 12, -GAP); t = lambda k: B0.translate(tuple(nin * k)); full = (B0 ^ pr) - t(1.0)
        bars = (pr - prism(outline, -40, 12, -1.3)) + (pr ^ ADD([box(-60, 60, y - .5, y + .5, -40, 20) for y in np.arange(-112, 52, 7.6)])); frame = ((B0 ^ bars) - t(1.6)) - (B0 - t(.9))
        a, b = np.array(a, float), np.array(b, float); ax = u(b - a); turn = lambda m, k: (lambda X: m.transform(np.column_stack([X, a - X @ a])))(rot(ax, swing * k))
        swept = turn(moving, -1).simplify(.05); frame = frame - moving - swept; full = full - swept
        near = ((B0 ^ (prism(outline, -40, 12, 2.0) - prism(outline, -40, 12))) - t(3.4)).simplify(.03); room = []      # just the rim of the opening
        for q in np.r_[np.linspace(0, .3, 13), np.linspace(.36, 1, 9)]:                       # room for the whole swing, and about 0.12 mm more
            back = turn(near, -q); room += [back.translate(v) for v in ((.09, .09, 0), (.09, -.09, 0), (-.09, .09, 0), (-.09, -.09, 0), (0, 0, .12))]
        room = ADD(room).simplify(.02); full = full - room; frame = frame - room
        big = lambda m: max(m.decompose(), key=lambda s: s.volume()); full, frame = big(full), chips(frame)
        return dict(outer=full - t(.55), inner=ADD([full ^ t(.45), frame]), pivot=a, axis=ax, swing=swing, solid=full + frame, band=(prism(outline, -40, 12) - prism(outline, -40, 12, -.85)) - t(.07))
    zb = lambda x, y: B0.ray_cast((x, y, -60), (x, y, 60))[0].position[2]
    half = [(max(x, 0.0), y) for x, y in NOSE]
    # the wheels need room beside the folded legs' covers, so the frames give way to them
    nd = door(half, np.array([0, 0, 1.]), (4.75, -115, zb(4.6, -115) + .25), (4.75, -80, zb(4.6, -80) + .25), np.radians(-92), sweep["nose"])
    md = door(MAIN, N_IN, (43.3, 16, zb(43.1, 16) + .3), (43.3, 45, zb(43.1, 45) + .3), np.radians(-88), sweep["main"])
    return dict(body=body, cutter=cutter, lining=lining, lugs=lugs, channel=ADD(channel), nose=N, main=G, nose_door=nd, main_door=md, nwire=nwire, mwire=mwire, sweep=sweep)
