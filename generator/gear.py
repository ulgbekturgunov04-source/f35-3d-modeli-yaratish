"""Landing gear for the Blender file: bays and doors cut from the finished skin, and plain wheels, legs and braces.

Display shapes only, sized from photos and the published wheel spacing. Coordinates are model mm: x to the aircraft's
left, nose towards -y, z up from the aircraft's datum. The gear is drawn DOWN; each Joint says how it folds away.
"""
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS, Mesh
from bays import NOSE, MAIN

GROUND = -41.97                          # the published 4.36 m height, measured down from the fin tips
R_MAIN, W_MAIN, R_NOSE, W_NOSE = 8.8, 5.0, 5.7, 4.0
u = lambda v: np.asarray(v, float) / np.linalg.norm(v)

# ------------------------------------------------------------------ small helpers
def to_axis(a):
    """rotation taking +z onto a"""
    a = u(a); r = np.array([1, 0, 0]) if abs(a[0]) < .9 else np.array([0, 1, 0]); x = u(np.cross(r, a)); return np.column_stack([x, np.cross(a, x), a])
def place(m, Q, p): return m.transform(np.column_stack([Q, p]))
def rod(p, q, r, r2=None, n=40):
    p, q = np.array(p, float), np.array(q, float); return place(M.cylinder(np.linalg.norm(q - p), r, r if r2 is None else r2, n), to_axis(q - p), p)
def ball(p, r, n=32): return M.sphere(r, n).translate(tuple(p))
def pipe(pts, r, n=12):
    return M.batch_boolean([rod(a, b, r, n=n) for a, b in zip(pts, pts[1:])] + [ball(p, r, n) for p in pts[1:-1]], OP.Add)
def box(x0, x1, y0, y1, z0, z1): return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def prism(pts, z0, z1, grow=0.0):
    c = CS([pts]); c = c if c.area() > 0 else CS([pts[::-1]])
    if grow: c = c.offset(grow, JT.Miter, 2.0)
    return c.extrude(z1 - z0).translate((0, 0, z0))
from manifold3d import OpType as OP, JoinType as JT
def plate(pts, t):
    """thin flat link through 3D points"""
    return M.batch_hull([ball(p, t, 12) for p in pts])
def lathe(profile, n=96): return CS([profile]).revolve(n)
def turned(m, c, axis=(1, 0, 0)): return place(m, to_axis(axis), c)

def rot(axis, ang):
    x, y, z = u(axis); c, s = np.cos(ang), np.sin(ang); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])
def axis_angle(R):
    ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)); return u([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]), ang
def between(a, b):
    a, b = u(a), u(b); return rot(np.cross(a, b), np.arccos(np.clip(a @ b, -1, 1)))

# ------------------------------------------------------------------ wheels
def wheel(c, R, w, rim, out=1):
    """tyre and hub on the x axis; `out` is the side its hub cap faces"""
    h, s = w / 2, .22 * w
    prof = [(rim, -h * .80), (rim + .5, -h * .92), (R * .80, -h), (R * .92, -h * .93), (R * .975, -h * .74), (R, -h * .42), (R, h * .42), (R * .975, h * .74), (R * .92, h * .93), (R * .80, h), (rim + .5, h * .92), (rim, h * .80)]
    tyre = lathe(prof)
    for z in (-.30, -.10, .10, .30): tyre = tyre - lathe([(R - .16, z * w - .10), (R + 1, z * w - .10), (R + 1, z * w + .10), (R - .16, z * w + .10)])
    hub = lathe([(0, -h * .5), (rim * .9, -h * .5), (rim * .9, -h * .82), (rim + .12, -h * .86), (rim + .12, h * .86), (rim * .90, h * .84), (rim * .80, h * .42), (rim * .42, h * .30), (rim * .36, h * .62), (0, h * .66)])
    holes = [M.cylinder(3, rim * .105, rim * .105, 20).translate((rim * .60 * np.cos(a), rim * .60 * np.sin(a), h * .2)) for a in np.arange(10) * 2 * np.pi / 10]
    bolts = [M.cylinder(.25, rim * .045, rim * .045, 6).translate((rim * .27 * np.cos(a), rim * .27 * np.sin(a), h * .6)) for a in np.arange(8) * 2 * np.pi / 8]
    hub = M.batch_boolean([hub] + holes, OP.Subtract) + M.batch_boolean(bolts, OP.Add)
    return turned(tyre, c, (out, 0, 0)), turned(hub, c, (out, 0, 0))

class Joint:
    """a part (or group) turning about `pivot`; R is the turn from down/open to stowed/shut"""
    def __init__(s, name, pivot, R, parts, parent=None, role="leg"): s.name, s.pivot, s.R, s.parts, s.parent, s.role = name, np.array(pivot, float), R, parts, parent, role

# ------------------------------------------------------------------ nose gear: folds straight forward
def nose_gear():
    T, A = np.array([0, -82, -9.6]), np.array([0, -82.6, GROUND + R_NOSE]); d = A - T; at = lambda k: T + d * k
    yoke = A + [0, 0, R_NOSE + 1.1]; k0 = (T[2] - yoke[2]) / -d[2]
    white = [rod(at(0), at(.50), 1.30), rod(at(.44), at(.52), 1.65), rod(at(.02), at(.09), 1.75), rod(T - [4.1, 0, 0], T + [4.1, 0, 0], .85),
             rod(at(.40) + [0, -1.2, 0], T + [3.2, -.3, .1], .42), rod(at(.40) + [0, -1.2, 0], T + [-3.2, -.3, .1], .42), rod(yoke + [0, 0, 1.7], yoke + [0, 0, -.2], 1.35, 1.55),
             plate([yoke + [-2.75, 0, -.2], yoke + [2.75, 0, -.2], yoke + [0, 0, .9]], .55)]
    for s in (1, -1): white += [plate([yoke + [s * 2.75, 0, -.2], A + [s * 2.75, 0, 0]], .50), rod(A + [s * 2.2, 0, 0], A + [s * 3.35, 0, 0], .85)]
    link = [plate([at(.50) + [x, 1.5, 0] for x in (-.75, .75)] + [at((.50 + k0) / 2) + [0, 3.0, 0]], .22), plate([yoke + [x, 1.3, 1.2] for x in (-.75, .75)] + [at((.50 + k0) / 2) + [0, 3.0, 0]], .22)]
    chrome = [rod(at(.48), yoke + [0, 0, 1], .86)]
    lamp = rod(at(.30) + [0, -1.0, 0], at(.30) + [0, -2.7, 0], .75, 1.15); glass = rod(at(.30) + [0, -2.7, 0], at(.30) + [0, -2.95, 0], 1.0)
    hose = pipe([at(.08) + [1.2, .9, 0], at(.3) + [1.45, .8, 0], at(.5) + [1.75, 1.2, 0], at(.68) + [1.3, 1.9, 0], yoke + [1.6, .7, .8]], .16)
    tyre, hub = wheel(A, R_NOSE, W_NOSE, 2.75)
    J = Joint("F35B_NoseGear", T, rot((1, 0, 0), -np.pi / 2), {"Gear white": white + link, "Chrome": chrome, "Landing lamp body": [lamp], "Landing light": [glass], "Hose": [hose]})
    return [J, Joint("F35B_NoseWheel", A, None, {"Tyre": [tyre], "Wheel hub": [hub]}, parent=J.name, role="wheel")]

# ------------------------------------------------------------------ left main gear: swings forward while the wheel turns to lie against the skin
SKIN_IN = u([-(-3.3 + 15.0), 0, 43.4 - 28.0])           # inward normal of the slanted skin over the bay
def main_gear():
    T, A = np.array([34.5, 45.0, -10.5]), np.array([41.0, 42.6, GROUND + R_MAIN]); C = A + [4.2, 0, 0]; d = A - T; L = np.linalg.norm(d); at = lambda k: T + d * k; ax = u(d)
    a1 = -SKIN_IN; C1 = np.array([35.7, 0, -15.1]) + np.array([SKIN_IN[2], 0, -SKIN_IN[0]]) * 2.0 + SKIN_IN * 5.6; A1 = C1 - a1 * 4.2; A1[1] = T[1] - np.sqrt(L**2 - (A1[0] - T[0])**2 - (A1[2] - T[2])**2)
    R1 = between(d, A1 - T); Rtot = between((1, 0, 0), a1); R2 = R1.T @ Rtot; pin = axis_angle(R1)[0]; side = u(np.cross(ax, [0, 1, 0])); aft = u(np.cross(side, ax)); aft = aft if aft[1] > 0 else -aft
    white = [rod(at(0), at(.55), 1.75), rod(at(.49), at(.57), 2.15), rod(at(.24), at(.30), 2.05), rod(T - pin * 4.0, T + pin * 4.0, 1.05), rod(at(.46) - aft * 1.2, T - aft * 1.0 + pin * 3.4, .55), rod(at(.46) - aft * 1.2, T - aft * 1.0 - pin * 3.4, .55),
             rod(at(.93), at(1.02), 1.55, 1.9)]
    mid = at(.75) + aft * 3.6
    white += [plate([at(.55) + aft * 1.9 + pin * x for x in (-.9, .9)] + [mid], .26), plate([at(.95) + aft * 1.5 + pin * x for x in (-.9, .9)] + [mid], .26)]
    chrome = [rod(at(.52), at(.96), 1.12)]; hose = [pipe([at(.06) + aft * 1.7, at(.3) + aft * 2.2, at(.52) + aft * 2.5 + pin * .8, at(.74) + aft * 4.1 + pin * .6, at(.95) + aft * 1.9 + pin * .4], .19),
                                                   pipe([at(.06) - side * 1.8, at(.5) - side * 2.3, at(.78) - side * 1.9, at(.96) - side * 1.9], .16)]
    tyre, hub = wheel(C, R_MAIN, W_MAIN, 4.35)
    axle = [ball(A, 1.95), rod(A, A + [2.4, 0, 0], 1.3)]; brake = [rod(A + [1.0, 0, 0], A + [3.0, 0, 0], 3.5, 3.75, 64)] + [rod(A + [.75, 2.5 * np.cos(q), 2.5 * np.sin(q)], A + [1.4, 2.5 * np.cos(q), 2.5 * np.sin(q)], .62, n=20) for q in np.arange(6) * np.pi / 3]
    leg = Joint("F35B_MainGear", T, R1, {"Gear white": white, "Chrome": chrome, "Hose": hose}); low = Joint("F35B_MainAxle", A, R2, {"Gear white": axle, "Brake": brake}, parent=leg.name)
    return [leg, low, Joint("F35B_MainWheel", C, None, {"Tyre": [tyre], "Wheel hub": [hub]}, parent=low.name, role="wheel")]

# ------------------------------------------------------------------ bays and doors, cut from the skin so that they shut flush
def solid(P, T, CN, F):
    """the finished skin as one solid that remembers each face's feature and normals"""
    feats = sorted(set(F)); order = np.concatenate([np.where(F == f)[0] for f in feats]); T, CN = T[order], CN[order]; cnt = np.cumsum([0] + [int((F == f).sum()) for f in feats]) * 3
    key = np.concatenate([T.reshape(-1, 1).astype(float), np.round(CN.reshape(-1, 3), 3)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
    pos = T.reshape(-1)[first]; V = np.concatenate([P[pos], CN.reshape(-1, 3)[first]], 1).astype(np.float32)
    rep = {}; a, b = [], []
    for i, p in enumerate(pos):
        if p in rep: a.append(i); b.append(rep[p])
        else: rep[p] = i
    id0 = M.reserve_ids(len(feats)); ids = np.arange(id0, id0 + len(feats), dtype=np.uint32)
    m = M(Mesh(V, inv.reshape(-1, 3).astype(np.uint32), np.array(a, np.uint32), np.array(b, np.uint32), cnt.astype(np.uint32), ids))
    print("skin as a solid:", m.status(), "volume", round(m.volume())); return m, dict(zip(ids.tolist(), feats))
def faces(m, names, other):
    """back to positions, triangles, corner normals and features; new cut faces get `other` and no normals"""
    me = m.to_mesh(); V = np.asarray(me.vert_properties); T = np.asarray(me.tri_verts).astype(int); ri = np.asarray(me.run_index).astype(int) // 3; F = np.empty(len(T), object); old = np.zeros(len(T), bool)
    for i, k in enumerate(np.asarray(me.run_original_id).tolist()): F[ri[i]:ri[i + 1]] = names.get(k, other); old[ri[i]:ri[i + 1]] = k in names
    P, inv = np.unique(np.round(V[:, :3], 5), axis=0, return_inverse=True); inv = inv.reshape(-1); W = inv[T]; ok = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2])
    N = V[:, 3:6][T] if V.shape[1] >= 6 else np.zeros((len(T), 3, 3)); N[~old] = 0; W, N, F = W[ok], N[ok], F[ok].astype(str)
    _, once, times = np.unique(np.sort(W, 1), axis=0, return_index=True, return_counts=True); once = np.sort(once[times == 1]); return P, W[once], N[once], F[once]      # folds of no thickness go

def bays_and_doors(P, T, CN, F):
    B, names = solid(P, T, CN, F); plain = lambda m: m.as_original()
    left = lambda g, x: [(max(px, x), py) for px, py in g]
    nose_full = NOSE + [(-x, y) for x, y in NOSE[::-1] if x > 0]; n_in = {"nose": np.array([0, 0, 1.]), "main": SKIN_IN}
    out = {}; cut = []; lining = []
    B0 = plain(B)
    nb = (B0 ^ prism(nose_full, -40, -3.0)); mb = (B0 ^ prism(MAIN, -40, 12)) - B0.translate(tuple(SKIN_IN * 11.0)); js = {j.name: j for j in main_gear()}; at = lambda k, s: solids(js[k]).transform(pose(js[k], js, s, 0)[:3]); w = js["F35B_MainWheel"].pivot
    room = M.batch_boolean([rod(w - [3.2, 0, 0], w + [2.9, 0, 0], R_MAIN + .35, n=64).transform(pose(js["F35B_MainWheel"], js, s, 0)[:3]) for s in np.linspace(.86, 1, 8)], OP.Add)      # the wheel's own hollow, behind the skin
    mb = (mb + (room ^ B0.translate(tuple(SKIN_IN * 1.3)))) ^ B0.translate((0, 0, -1.6));      # stay 1.6 mm under the top skin
    cut += [nb, mb, mb.mirror((1, 0, 0))]; folded = M.batch_boolean([at(k, s) for k in js for s in (1, .97)], OP.Add)
    # shallow ribs on the walls and roof of the bays, and a few pipes, kept clear of the folded gear
    js2 = {j.name: j for j in nose_gear()}; nfold = M.batch_boolean([solids(j).transform(pose(j, js2, s, 0)[:3]) for j in js2.values() for s in (1, .97, .94)], OP.Add); swept = M.batch_boolean([folded, room], OP.Add)
    ribs = M.batch_boolean([box(-60, 60, y - .22, y + .22, -40, 20) for y in np.arange(-116, -78, 4.6)], OP.Add); skin_n = B0.translate((0, 0, 1.9))
    lining.append((((nb - nb.translate((0, 0, -1.3))) + (nb - prism(nose_full, -40, 20, -.7))) ^ ribs ^ skin_n) - nfold)
    lining += [(rod((s * 3.3, -115, -3.5), (s * 3.3, -84, -3.5), .3, n=14) ^ nb) - nfold for s in (1, -1)]
    ribs = M.batch_boolean([box(20, 50, y - .25, y + .25, -40, 20) for y in np.arange(15, 50, 5.2)], OP.Add); deep = mb ^ B0.translate(tuple(SKIN_IN * 2.2))
    r = (((deep ^ B0.translate(tuple(SKIN_IN * 9.4))) + (deep - prism(MAIN, -40, 20, -1.0))) ^ ribs) - swept
    pp = [(rod((31.5 + i * 1.3, 15, -5.6 + i * .9), (31.5 + i * 1.3, 47, -5.6 + i * .9), .32, n=14) ^ mb) - swept for i in range(3)]
    for m in [r] + pp: lining += [m, m.mirror((1, 0, 0))]
    body = B - M.batch_boolean(cut, OP.Add); bits = body.decompose(); big = [m for m in bits if m.volume() > 1]
    print("dropped", len(bits) - len(big), "loose slivers, the largest", round(max([m.volume() for m in bits if m.volume() <= 1] or [0]), 4), "mm3"); body = M.batch_boolean(big, OP.Add) if len(big) > 1 else big[0]
    def door(name, outline, nin, a, b, swing, t=1.0):
        pr = prism(outline, -40, 12, -.10); shell = (B ^ pr) - B0.translate(tuple(nin * t)); edge = pr - prism(outline, -40, 12, -1.1); bars = edge + (pr ^ M.batch_boolean([box(-60, 60, y - .5, y + .5, -40, 20) for y in np.arange(-112, 52, 7.6)], OP.Add))
        frame = ((B0 ^ bars) - B0.translate(tuple(nin * (t + .55)))) - (B0 - B0.translate(tuple(nin * t * .98))) - folded
        a, b = np.array(a, float), np.array(b, float); out[name] = Joint(name, a, rot(b - a, swing), {"skin": shell, "Door inside": [frame]}, role="door")
    zb = lambda x, y: B0.ray_cast((x, y, -60), (x, y, 60))[0].position[2]
    a, b = (4.75, -115, zb(4.7, -115) + .25), (4.75, -80, zb(4.7, -80) + .25); door("F35B_NoseDoor", left(NOSE, 0.0), n_in["nose"], a, b, np.radians(-92))
    a, b = (43.3, 15, zb(43.2, 15) + .3), (43.3, 45, zb(43.2, 45) + .3); door("F35B_MainDoor", MAIN, n_in["main"], a, b, np.radians(-88), 1.0)
    return body, names, lining, out

# ------------------------------------------------------------------ poses, for checks
def pose(j, joints, stow, opened):
    """4x4 placement of a joint; stow 0 is gear down, 1 folded; opened 0 is doors shut"""
    k = opened if j.role == "door" else stow if j.role == "leg" else 0; X = np.eye(4)
    if j.R is not None and k: ax, an = axis_angle(j.R); X[:3, :3] = rot(ax, an * k)
    X[:3, 3] = j.pivot - X[:3, :3] @ j.pivot
    return (pose(joints[j.parent], joints, stow, opened) if j.parent else np.eye(4)) @ X
def solids(j): return M.batch_boolean([m for v in j.parts.values() for m in (v if isinstance(v, list) else [v.as_original()])], OP.Add)
