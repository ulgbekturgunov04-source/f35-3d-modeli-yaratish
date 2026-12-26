from parts import *
import trimesh,base64,os,sys,json
from paths import PROJECT,OUT_DIR,HERE
import shutil
OUT=PROJECT
if GEAR:       # the skin before its gear bays are cut, kept out of ../project: only the Blender file uses it
    OUT=os.path.join(OUT_DIR,"project-gear"); shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(PROJECT,OUT,ignore=shutil.ignore_patterns("*.mesh.txt"))
DZ=-5.9
SKIN=("body","intake","tub","well","bands","seams","strips","lamp_red","lamp_green","windows","vents","gear_bays"); SH={}      # the airframe and its cuts
def stl(name,s,tol=0.0):
    if tol: s=s.simplify(tol)
    s=s.translate((0,0,DZ))
    if name in SKIN: SH[name]=s
    return save(name,s)
def save(name,s):                  # s is in the part files' own coordinates
    me=s.to_mesh(); t=trimesh.Trimesh(np.asarray(me.vert_properties[:,:3],np.float32),me.tri_verts,process=True)
    ok=t.is_watertight and t.is_winding_consistent
    b=t.export(file_type="stl"); open(f"{OUT}/{name}.stl.txt","w").write(base64.b64encode(b).decode()); print(f"{name:10s} tri {len(t.faces):7d}  watertight {ok}  bodies {len(s.decompose())}  vol {s.volume():.1f}")
    return s
BASE,TAPE,INK="#62686c","#7d8386","#2b2f32"
d=door(); du=duct(); du=du+mir(du); D=door(.2); sw=M()
for a in np.arange(0,STOP+.1,2.5): sw=sw+swing(D,a)
d=d-cylx(.56,-14,14)
well=M.cylinder(40,12.6,12.6,72).translate((0,-57.6,11.5))^skin(1.0)
bore=M.cylinder(12,11.15,11.15,72).rotate((90,0,0)).translate((0,114.0,2.0))
B0=raw(); com_src=B0
belly=B0.ray_cast((0,0,-60),(0,0,60)) if False else None
[os.remove(os.path.join(OUT,f)) for f in os.listdir(OUT) if f.endswith(".stl.txt")]
seat_g=gem(.12)
B=B0-sw-seat_cut-cylx(.56,-12.9,24)-bore-seat_g
B=max(B.decompose(),key=lambda s:s.volume())
stl("body",B,.016); 
stl("intake",du); stl("tub",tub); stl("well",well)
stl("bands",cutters(0,.07,"t"),.01); stl("seams",cutters(0,.24,"l"),.01)
for n,q in zip(("strips","lamp_red","lamp_green","windows","vents"),small()): stl(n,q)
stl("door_skin",d,.004); 
# door: pale rim and nothing else
rim=(plan(DOOR.buffer(1,join_style=2)-DOOR.buffer(-1.5,join_style=2,mitre_limit=2),10,60)-skin(.07)); stl("door_band",rim.trim_by_plane((0,-1,0),-(HY-.6)))
gl=glass; stl("glass",gl,.003); stl("bow",bow())
g_,sc,pi_,he,vi=cockpit(); floor=(box(-9,9,-107,-80,4.02,5.2))^(skin(1.75)^plan(GP.buffer(-1.75),4.02,40)); g_=g_+floor
stl("cabin",g_); stl("screen",sc+box(-6,6,-106.6,-105.3,9,13)); stl("suit",pi_,.004); stl("helmet",he,.004); stl("visor",vi,.004)
stl("skirt",nozzle().translate((0,113.9,2.0))); stl("fan",fan().translate((0,-57.6,11.5)))
stl("gem",gem())
if not GEAR:   # landing gear, its bays and doors
    import desk
    sh=lambda m:m.translate((0,0,DZ)); back=lambda m:m.translate((0,0,-DZ)); dk=desk.bays(sh(B0.simplify(.012)),sh(raw(-1.3).simplify(.05)))
    stl("gear_bays",back((dk["cutter"]-dk["lining"]-dk["lugs"])+dk["channel"]))
    for n,L in (("nose",dk["nose"]),("main",dk["main"])):
        for k,v in L.parts.items(): stl(f"{n}_{k}",back(desk.ADD(v)))
        q=dk[n+"_door"]; stl(f"{n}_door_skin",back(q["outer"])); stl(f"{n}_door_inner",back(q["inner"])); stl(f"{n}_door_band",back(q["band"]))
if not GEAR:   # the printable model's airframe comes in eight pieces
    import split
    NEED=split.pieces(SH,save); [os.remove(f"{OUT}/{n}.stl.txt") for n in SKIN]
exec(open(os.path.join(HERE,"files.py")).read())

gap=min((B.min_gap(swing(d,a),3),a) for a in range(0,101,5)); hit=max(((B^swing(d,a)).volume(),a) for a in range(0,101,2))
print("door to body: least gap %.2f mm at %d deg; deepest overlap volume %.4f mm3 at %d deg"%(gap+hit))
lug=(B^M.cylinder(2.4,1.6,1.6,48).rotate((0,90,0)).translate((9.95,HY,HZ))); print("lug volume share",round(lug.volume()/(3.1416*(1.6**2-.56**2)*2.4),2))
