from detail import *
import os
GEAR=bool(os.environ.get("F35_GEAR"))
def P_(g): return unary_union(g)
LW,TW=.34,1.7           # seam width, edge-band width
# ================================================================= seams and bands, right half unless noted
lt,tt=[],[]             # top view: fuselage
lb,tb=[],[]             # underside
lw,tw=[],[]             # wings and tailplanes, both faces
lf,tf=[],[]             # fins
ls,ts=[],[]             # sides (y,z)
def seam(L,T,pts,closed=True,w=TW):
    L.append(ring_(pts,LW) if closed else band(pts,LW)); T.append(ring_(pts,w) if closed else band(pts,w))
# --- top of the fuselage
seam(lt,tt,[(0,-23.4),(2.1,-25.0),(4.2,-23.2),(6.9,-24.9),(10.5,-21.6),(10.5,.8),(7.0,3.6),(4.3,1.9),(2.1,3.7),(0,2.1),(-2.1,3.7),(-4.3,1.9),(-7,3.6),(-10.5,.8),(-10.5,-21.6),(-6.9,-24.9),(-4.2,-23.2),(-2.1,-25)])
lt.append(band([(0,-23.4),(0,2.1)],LW)); tt.append(band([(0,-23.4),(0,2.1)],1.2))
seam(lt,tt,[(12.6,50.8),(14.3,46.0),(18.4,46.0),(20.1,50.8),(18.4,55.6),(14.3,55.6)])
seam(lt,tt,[(20.5,6),(23,2),(29,2),(31.5,6),(31.5,12),(29,15.4),(23,15.4),(20.5,12)])
seam(lt,tt,[(21,-34),(24,-38),(30.5,-36),(32,-31),(30.5,-22),(26,-19),(21,-22)])
seam(lt,tt,[(5.5,20),(9,16.5),(13,20),(13,34),(9,37.5),(5.5,34)])
for y,x,n in((62,34,12),(99,31,10)):
    seam(lt,tt,zig(-x,x,y,3.6,n),False,1.5)
for bx,by in((24.6,60),(27.4,66.4),(22.6,72),(27.8,77.6)): tt.append(sbox(bx-2.3,by-1.9,bx+2.3,by+1.9)|sbox(bx-.4,by-3.6,bx+3.9,by-.4))
seam(lt,tt,[(36.2,-18),(36.6,-6),(39.4,2),(37.4,10),(39.8,18),(37.4,27),(39.8,36),(37.4,45),(39.8,54),(37.4,63),(39.6,72),(37.2,82),(37.4,100)],False,2.1)
# --- both ways round the nose
nose_l=[band(zig(-13,13,-139.4,1.5,9),LW)]; nose_t=[band(zig(-13,13,-139.4,1.5,9),1.5)]
# --- underside
if GEAR:      # the real, longer bays, for the version whose landing gear comes down
    from bays import NOSE,MAIN
    seam(lb,tb,NOSE); lb.append(band([NOSE[0],NOSE[-1]],LW)); seam(lb,tb,MAIN)
else: seam(lb,tb,[(0,-105),(2.4,-107),(4.6,-104),(4.6,-80),(2.4,-77),(0,-79)]); lb.append(band([(0,-105),(0,-79)],LW))
seam(lb,tb,[(0,-71.5),(4.8,-69.5),(9.6,-71),(9.6,-47),(5,-44.8),(0,-46.6)]); lb.append(band([(0,-71.5),(0,-46.6)],LW))
seam(lb,tb,[(2.4,-34),(5.4,-37),(9,-34.4),(12.6,-37),(12.6,38),(9,41),(5.4,38.4),(2.4,41)])
seam(lb,tb,[(13.8,-37),(17.4,-34.4),(21,-37),(24.6,-33),(24.8,34),(21,38.4),(17.4,41),(13.8,38)])
if not GEAR: seam(lb,tb,[(30,14),(35,10),(40,12.6),(43.4,18),(43.4,46),(39,51),(33,49),(29.4,53),(28,48),(28,19)])
seam(lb,tb,[(0,82),(3.4,79.6),(6.8,82),(10.4,79.6),(11.2,84),(10.4,109),(7,111.6),(3.4,109),(0,111.6)]); lb.append(band([(0,82),(0,111.6)],LW))
seam(lb,tb,[(13.8,58),(17,54.6),(21.6,58),(21.6,68),(17,71.4),(13.8,68)])
seam(lb,tb,zig(-29,29,-41.8,3.2,10),False,1.5); seam(lb,tb,zig(-26,26,46.6,3.2,8),False,1.5)
for x,y in((7,-118),(7.4,-92),(30,2),(31,62)): seam(lb,tb,[(x-1.7,y),(x-.8,y-2.4),(x+.8,y-2.4),(x+1.7,y),(x+.8,y+2.4),(x-.8,y+2.4)],True,1.1)
# --- wings
tw.append(band([(48.3,9.6+1.1),(110.9,51.4+1.1)],2.6)); tw.append(band([(38,-14.6),(48.3,9.6+.8)],2.0))
tw.append(band([(37.7,101.4-.7),(110.9,83.9-.7)],1.8)); tw.append(band([(110.2,48),(110.2,86)],1.7))
seam(lw,tw,[(48.8,8.6),(48.8,18.2),(108.6,58.0),(110.9,56.6)],False,2.0)
seam(lw,tw,[(38.4,103),(38.0,86.9),(97.4,71.9),(97.4,88)],False,2.0)
seam(lw,tw,[(52,30),(55.5,26.5),(60,30),(60,40),(55.5,43.5),(52,40)]); 
seam(lw,tw,[(47,56),(50.4,52.6),(55,56),(55,72),(50.4,75.4),(47,72)])
seam(lw,tw,[(80,56),(84,52.4),(90,56),(90,64),(84,67.6),(80,64)])
# --- tailplanes
tw.append(band([(36,103.4),(75.5,129.7+.9)],2.2)); tw.append(band([(20.9,162.5-.8),(75.5,148.3-.8)],1.9)); tw.append(band([(74.8,126),(74.8,152)],1.6))
seam(lw,tw,[(14,134.0),(34.6,128.8),(37.4,101)],False,1.8)
# --- fins: (y,h)
tip=FH
tf.append(band([(FLE(1.5)+.9,1.5),(FLE(tip)+.9,tip)],2.2)); tf.append(band([(FTE(1.5)-.7,1.5),(FTE(tip)-.7,tip)],1.8)); tf.append(band([(110,tip-.8),(150,tip-.8)],1.7))
seam(lf,tf,[(FTE(2.2)+1,2.2),(FTE(2.2)-9,2.2),(FTE(tip)-8.6,tip+1)],False,1.9)
# --- sides
seam(ls,ts,[(-97,-1.6),(-94.6,2.6),(-86,2.6),(-83.6,-1.6),(-86,-6.4),(-94.6,-6.4)])
seam(ls,ts,[(-112,-.4),(-109.6,3.2),(-104,3.2),(-101.6,-.4),(-104,-4),(-109.6,-4)],True,1.3)
seam(ls,ts,[(-46.5,-5),(-43.8,-1.2),(-37.4,-1.2),(-34.7,-5),(-37.4,-9),(-43.8,-9)])
seam(ls,ts,[(-28,-4),(-25.4,-.6),(-5,-.6),(-2.4,-4.2),(-6,-9),(-25.4,-9)])
seam(ls,ts,[(-51,-3.8),(-61.4,-9.4)],False,1.6)
allring=lambda L:both(P_(L))
top_l,top_t=allring(lt),allring(tt); bot_l,bot_t=allring(lb),allring(tb); win_l,win_t=allring(lw),allring(tw)
door_gap=DOOR.buffer(.12)
top_t=P_([top_t,(FRAME-GP),DOOR.buffer(1.3,join_style=2,mitre_limit=2)])-FRAME.buffer(-.01)|(FRAME-GP)
clearfuse=sbox(-37.2,-170,37.2,140)
# ================================================================= bodies
def shrunk(d): return raw(-d).simplify(.012)
def cutters(L,d,kind):
    sk=shrunk(d); a=0 if kind=="l" else 1
    T=plan((top_l,top_t)[a]&sbox(-41,-66,41,113.6),6.4,34)+plan(((FRAME-GP)|(DOOR.buffer(1.3,join_style=2,mitre_limit=2)-GP)|ring_(list(FRAME.exterior.coords)[:-1],LW)*0 if False else (FRAME-GP)|(DOOR.buffer(1.3,join_style=2,mitre_limit=2)-GP)) if a else (FRAME.buffer(.1,join_style=2)-FRAME.buffer(-.1,join_style=2)),9.8,40).trim_by_plane((0,-1,0),(66.0 if a else -200)); nose=plan(P_([nose_l,nose_t][a]),-20,20)
    B=plan((bot_l,bot_t)[a],-30,-1.0)-box(-60,60,112,140,-40,10); W=plan((win_l,win_t)[a]-sbox(-36,-60,36,100.5),-2.2,14)
    f=finwise(P_((lf,tf)[a])); s=sideways(P_((ls,ts)[a]),7,40)
    if a: s=s
    F2=fin(.3)+pod((28.9,86,9.6),(30.6,135,9.2),2.0,2.2,off=.3); T=T-F2-mir(F2)
    tot=T+nose+B+W+f+mir(f)+s+mir(s)-sk
    return tot
# lamps, windows, vents: small colored recesses, simple shapes
def small():
    sk=shrunk(.12)
    strip=lambda a,b,w:band([a,b],w)
    pale=plan(both(strip((61.6,38.2),(76.6,48.8),1.25)),0,14)+(lambda q:q+mir(q))(finwise(strip((112.6,17),(121.6,30),1.3)))+(lambda q:q+mir(q))(sideways(strip((-62.6,.9),(-46.6,.9),.95),29,40))
    red=box(109.6,113,55.2,60.0,-2,14); grn=box(-113,-109.6,55.2,60.0,-2,14)
    hexa=lambda y,z,r:Polygon([(y+r*np.cos(t),z+r*np.sin(t)) for t in np.arange(0,2*np.pi,np.pi/3)])
    win=(lambda q:q+mir(q))(sideways(hexa(-122.6,-2.6,1.25),6,20))+plan(Polygon([(-.9,-134.4),(.9,-134.4),(1.25,-132.9),(-1.25,-132.9)]),8,20)+plan(Polygon([(-.8,-33.6),(.8,-33.6),(1.1,-32.2),(-1.1,-32.2)]),20,34)+plan(both(Polygon([(1.4,-56),(2.6,-56),(2.6,-54.4),(1.4,-54.4)])),-30,-10)
    hx=Polygon([(21+3.7*np.cos(t),90+3.7*np.sin(t)) for t in np.arange(0,2*np.pi,np.pi/3)]); g=[]
    for i in range(-5,6): 
        for s in(1,-1): g.append(LineString([(21+i*1.25-s*6,80),(21+i*1.25+s*6,100)]).buffer(.2,cap_style=2))
    vent=plan(hx-P_(g),6,20)-0*M() if False else plan(hx-P_(g),6,20)
    di=Polygon([(0,-29.4),(1.7,-27.2),(0,-25.6),(-1.7,-27.2)]); g=[]
    for i in range(-3,4):
        for s in(1,-1): g.append(LineString([(i*.95-s*3,-31.6),(i*.95+s*3,-23.4)]).buffer(.14,cap_style=2))
    vent=vent+plan(di-P_(g),20,34)
    return [q-sk for q in(pale,red,grn,win)]+[vent-shrunk(.45)]
def nozzle():
    """solid display nozzle: ribbed skirt, toothed rim, closed shallow dish. y runs aft from its seat."""
    n=15; N=n*12; a=np.linspace(0,2*np.pi,N,endpoint=False); saw=np.abs(((a/(2*np.pi)*n)%1)*2-1)      # 1 at rib, 0 mid-petal
    rows=[]
    def row(y,r): rows.append(np.c_[r*np.cos(a),np.broadcast_to(y,a.shape),r*np.sin(a)])
    row(-9,np.full(N,11.0)); row(.06,np.full(N,11.0)); row(.08,np.full(N,12.7)); row(.5,np.full(N,13.0)); row(2.4-1.3*saw,13.0-.0*saw); row(2.6-1.3*saw,12.45-.25*saw)
    for t in np.linspace(0,1,6): 
        y0,y1=3.0,11.4-2.1*(1-saw); y=y0+(y1-y0)*t; row(y,(12.3-2.9*(y-3)/8.4)+.38*saw-.1)
    y=11.4-2.1*(1-saw); row(y-.25,(12.3-2.9*(y-3)/8.4)-1.0+.2*saw); row(np.full(N,6.0),np.full(N,8.9)); row(np.full(N,1.4),np.full(N,7.6)); row(np.full(N,.9),np.full(N,2.6)); row(np.full(N,2.6),np.full(N,.8))
    V=np.array(rows); ns=len(V); vid=np.arange(ns*N).reshape(ns,N); A=vid[:-1];B=vid[1:];A2=np.roll(A,-1,1);B2=np.roll(B,-1,1)
    c0,c1=ns*N,ns*N+1; VV=np.vstack([V.reshape(-1,3),[0,-9,0],[0,3.4,0]])
    T=np.vstack([np.c_[A.ravel(),A2.ravel(),B2.ravel()],np.c_[A.ravel(),B2.ravel(),B.ravel()],np.c_[np.full(N,c0),np.roll(vid[0],-1),vid[0]],np.c_[np.full(N,c1),vid[-1],np.roll(vid[-1],-1)]])
    s=solid(VV,T); ribs=M()
    for i in range(12): ribs=ribs+(M.cube((6.4,.9,.5),True).translate((5.2,1.7,0)).rotate((0,i*30,0)))
    return s+ribs
def fan():
    """a solid disc with raised ribs: only the look of a fan; it cannot turn or move air"""
    disc=M.cylinder(6.4,12.3,12.3,96); rim=M.cylinder(9.6,12.3,12.3,96)-M.cylinder(12,11.2,11.2,96)
    ribs=M()
    for i in range(24):
        q=M.cube((8.4,.62,2.6)).translate((3.2,-.31,6.2)).rotate((0,0,i*15)); ribs=ribs+q
    hub=M.sphere(3.7,64).scale((1,1,.72)).translate((0,0,7.2))
    return disc+rim+ribs+hub.trim_by_plane((0,0,1),3)
def cap(p,q,r0,r1,n=28): return M.hull(M.sphere(r0,n).translate(p)+M.sphere(r1,n).translate(q))
def pair(s): return s+mir(s)
def cockpit():
    lim=skin(1.75)^plan(GP.buffer(-1.75),4.02,40)
    tilt=lambda s:s.translate((0,80.5,-9)).rotate((-18,0,0)).translate((0,-80.5,9))
    dash=box(-9.6,9.6,-121,-105.5,4,14.2)+M.hull(box(-5.2,5.2,-120,-106.5,14,15.6)+box(-8.8,8.8,-119,-106,13,14.2))
    sides=pair(box(7.4,13,-107,-79,4,12.6)); 
    seat=tilt(box(-4.6,4.6,-83.6,-79.6,6,22.4)+box(-3.4,3.4,-84.4,-80,22.2,25.6))+box(-4.8,4.8,-93.5,-81,4,9.4)+pair(box(4.4,5.6,-93,-82,4,11))
    grey=(dash+sides+seat+pair(box(8.4,10.2,-101,-98.6,12,14.4)))^lim
    screen=(box(-6.9,6.9,-105.9,-105.1,8.6,13.6))^lim
    body_=M.hull(M.sphere(3.0,28).scale((1.15,.8,1)).translate((0,-88.4,11))+M.sphere(3.0,28).scale((1.5,.85,1)).translate((0,-85.6,17.4)))
    arms=pair(cap((4.0,-85.8,18.0),(5.7,-90.0,13.2),1.35,1.1)+cap((5.7,-90.0,13.2),(7.2,-96.4,13.6),1.1,.95)+cap((2.0,-89.6,10.0),(3.0,-98.5,11.4),1.8,1.5)+cap((3.0,-98.5,11.4),(3.2,-104,7),1.5,1.2))
    pilot=(body_+arms+cap((0,-86.2,20),(0,-86.4,21),1.4,1.4))^lim
    helmet=(M.sphere(2.75,40).scale((.95,1.1,1.05)).translate((0,-87.0,23.0)))^lim
    visor=(M.sphere(2.62,40).scale((.93,1.05,.8)).translate((0,-87.75,23.2))-box(-9,9,-87.4,-70,0,40)+M.sphere(1.0,24).translate((0,-89.6,21.5)))^lim
    return grey,screen,pilot-seat,helmet,visor

def gem(g=0.0):
    r=[(0,-137,0),(4.4,-131,0),(4.4,-124.6,0),(0,-120.4,0),(-4.4,-124.6,0),(-4.4,-131,0)]; c=np.array([0,-128.6,-11.0])
    P=[(x,y,-9.2) for x,y,_ in r]+[(x,y,-10.9) for x,y,_ in r]+[(x*s,y,-13.3) for x,y in((0,-132),(2,-129.8),(2,-126.6),(0,-124.8)) for s in(1,-1)]
    P=np.array(P); 
    if g: P=c+(P-c)*(1+g/4)
    return M.hull_points(P.tolist())
def bow():
    return ((loft(True,ys,.14)^plan(bow_plan&GP.buffer(-.1),*UPZ))-skin(.9))+((skin(.8)^plan(bow_plan&GP.buffer(-1.5),*UPZ))-skin(1.35))
