"""Cuts the desk model's airframe into eight pieces for a 180 mm filament printer.

Every joint is one flat face, and each piece stands on it to print, so the long surfaces come out as upright walls.
Two printed keys line up the two halves of the body, and 14 mm pieces of the 1 mm hinge wire line up wings and tails.
Coordinates are the part files' own: mm, x to the aircraft's left, nose towards -y, z from the aircraft's datum.
"""
import numpy as np
from manifold3d import Manifold as M, OpType as OP
import shape as S
from gear import box

DZ = -5.9
Y_CUT = -1.2                # between the last side panel and the first belly hatch, just ahead of the spine panel's sawtooth edge
X_WING = 48.8               # the inner end of the leading-edge flap's drawn seam, clear of the gear bay (43.4) and its wire (47)
X_TAIL, Y_TAIL = 38.6, 103  # just outside the drawn tailplane seam; Y_TAIL lies in the gap behind the wing
H_FIN = 3.5                 # just above the body's fairing and the rudder's lower seam
FR, FU, FN = S.FR + np.array([0, 0, DZ]), S.FU, S.FN
BIG = 300

# pins: each 14 mm piece of wire sits in a hole in the body and one in the wing or tail, both SLACK deeper than it needs
WIRE, SLACK = 14.0, .3
PINS = dict(wing=dict(body=4.0, at=[(25, -.42), (58, -.62), (78, -.74)]),      # how much of the wire is in the body, and where: (y, z). The tail's follow its slope
            tail=dict(body=9.0, z=-.48, slope=.055, at=[(120, 0), (133, 0)]), fin=dict(body=9.0, at=[(93, 0), (108, 0)]))      # on the fin: (y, across it)
KEY = dict(x=16.0, z=-5.0, w=10.0, h=8.0, length=26.0)

def fin_place(m):
    """from the fin's own axes (y, across, up the fin) to the aircraft's"""
    return m.transform(np.column_stack([np.array([[0, 1, 0], FN, FU]).T, FR]))
def regions(g=0.0):
    """where each piece lies; g grows it past the joints"""
    mir = lambda m: m.mirror((1, 0, 0))
    wing = box(X_WING - g, BIG, Y_CUT - g, Y_TAIL + g, -BIG, BIG); tail = box(X_TAIL - g, BIG, Y_TAIL - g, BIG, -40, 9)
    fin = fin_place(box(70 - g, 170 + g, -2.6 - g, 2.6 + g, H_FIN - g, 80))
    return dict(left_wing=wing, right_wing=mir(wing), tailplane=tail, right_tail=mir(tail), fin=fin, right_fin=mir(fin), front_body=box(-BIG, BIG, -BIG, Y_CUT + g, -BIG, BIG))
def pieces(shapes, stl):
    """shapes: the whole airframe's `body` and the coloured cuts, by name. Writes each piece's own and returns which cuts it needs"""
    R, RG = regions(), regions(.4); body = shapes["body"]; whole = M(); need = {}; vol = 0
    for r in R.values(): whole = whole + r
    parts = {k: body ^ r for k, r in R.items()}; parts["airframe"] = body - whole
    grown = box(-BIG, BIG, Y_CUT - .4, BIG, -BIG, BIG)
    for k, p in parts.items():
        bits = [b for b in p.decompose() if b.volume() > .5]; vol += p.volume(); assert len(bits) == 1, (k, [round(b.volume(), 1) for b in p.decompose()]); p = bits[0]
        if k in ("right_tail", "right_fin"): continue                 # the left one, mirrored
        stl(f"{k}_body", p); need[k] = []
        for n, c in shapes.items():
            if n == "body": continue
            q = c ^ (RG[k] if k in RG else grown)
            if (q ^ p).volume() > 2e-3:
                keep = [b for b in q.decompose() if (b ^ p).volume() > 1e-5]; q = M.batch_boolean(keep, OP.Add)
                stl(f"{k}_{n}", q); need[k].append(n)
        b = p.bounding_box(); print(f"  {k}: {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f} mm, cuts {need[k]}")
    print("pieces together %.1f mm3, whole body %.1f mm3" % (vol, body.volume())); return need
