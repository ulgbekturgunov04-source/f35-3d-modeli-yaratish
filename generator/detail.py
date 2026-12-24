"""Doors, seams, edge bands, canopy, cockpit figure, nozzle and fan for the display model. Everything inside is a plain solid."""
from body import *
from shapely.geometry import Polygon,LineString,MultiPolygon,box as sbox
from shapely.ops import unary_union
from shapely import affinity
import numpy as np
from shapely.geometry.polygon import orient
# ---------------------------------------------------------------- flat helpers
def cs(g):
    if g.is_empty: return CS([])
    gs=g.geoms if hasattr(g,"geoms") else [g]; out=[]
    for p in gs:
        if p.geom_type!="Polygon" or p.area<1e-4: continue
        p=orient(p,1.0)
        out.append(np.array(p.exterior.coords)[:-1]); out+= [np.array(h.coords)[:-1] for h in p.interiors]
    return CS(out)
def band(pts,w,closed=False):
    l=LineString(pts+[pts[0]] if closed and pts[0]!=pts[-1] else pts); return l.buffer(w/2,cap_style=2,join_style=2,mitre_limit=2.5)
def ring_(pts,w): return Polygon(pts).buffer(w/2,join_style=2,mitre_limit=2.5)-Polygon(pts).buffer(-w/2,join_style=2,mitre_limit=2.5)
def sx(g): return affinity.scale(g,-1,1,origin=(0,0))
def both(g): return unary_union([g,sx(g)])
def zig(x0,x1,y,amp,n): return [(x0+(x1-x0)*i/n,y+(amp if i%2 else 0)) for i in range(n+1)]
def plan(g,z0,z1): return cs(g).extrude(z1-z0).translate((0,0,z0))
def sideways(g,x0,x1):      # g in (y,z); solid from x0 to x1
    return cs(g).extrude(x1-x0).transform(((0,0,1,x0),(1,0,0,0),(0,1,0,0)))
def finwise(g):             # g in (y,h) on the fin's own plane, both faces
    return cs(g).extrude(12).translate((0,0,-6)).transform(np.array([[0,FU[0],FN[0],FR[0]],[1,0,0,0],[0,FU[2],FN[2],FR[2]]]))
# ---------------------------------------------------------------- skins
C0=loft(True,ys); F0=loft(False,ys)
def skin(d): return loft(True,ys,-d)
S17=skin(1.7); S09=skin(.9)
# ---------------------------------------------------------------- canopy opening
GL=[(0,-124.2),(3.0,-122.6),(5.6,-119.6),(8.1,-114.6),(10.2,-106.5),(11.6,-97.5),(12.7,-84.0),(12.5,-82.2),(7.2,-76.2),(0,-74.6)]
GP=both(Polygon(GL)).buffer(.01).simplify(.02)
FRAME=GP.buffer(1.7,join_style=2,mitre_limit=2)
UPZ=(9.5,40)
glass=(C0^plan(GP.buffer(-.06),*UPZ))-S09
glass=max(glass.decompose(),key=lambda s:s.volume())
bow_plan=band([(-15,-99.6),(-9,-101.3),(0,-101.9),(9,-101.3),(15,-99.6)],1.3)
seat_cut=plan(GP,*UPZ)-skin(.95)
tub=(skin(.8)^plan(GP.buffer(-1.3),4.0,40))
# ---------------------------------------------------------------- lift-fan door, hinged at its rear edge
HY,HZ,STOP=-42.0,23.2,100
DP=[(0,-71.6),(6.6,-71.9),(12.6,-71.0),(15.0,-63.6),(15.4,-47.4),(12.6,-45.2),(9.6,-43.9),(9.6,-36),(0,-36)]
DOOR=both(Polygon(DP)).buffer(.01).simplify(.02)
def cylx(r,x0,x1,y=HY,z=HZ,n=48): return M.cylinder(x1-x0,r,r,n).rotate((0,90,0)).translate((x0,y,z))
def door(g=0.0):
    pl=DOOR.buffer(g,join_style=2) if g else DOOR
    out=loft(True,ys,g) if g else C0; inn=skin(1.7+g)
    reach=box(-30,30,-90,HY,0,60)+cylx(2.75+g,-12,12)
    shell=((out^plan(pl,10,60))-inn)^reach
    root=out^box(-9.6-g,9.6+g,HY-4.5-g,HY,HZ-1.6-g,60)
    barrel=(cylx(1.6+g,-9.6-g,9.6+g)^out)
    return shell+root+barrel
def swing(s,a): return s.translate((0,-HY,-HZ)).rotate((-a,0,0)).translate((0,HY,HZ))
