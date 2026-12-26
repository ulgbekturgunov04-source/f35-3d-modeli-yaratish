"""Writes the part files, the assembly and change.json. export.py runs this after it has written the shapes."""
def w(n,s): open(f"{OUT}/{n}.txt","w").write(s)
hz=round(HZ+DZ,3); g=lambda v,d=4:(f"{v:.{d}f}".rstrip("0").rstrip(".") or "0").replace("-0","0") if abs(v)<5e-5 else f"{v:.{d}f}".rstrip("0").rstrip(".")
pt=lambda p:"["+", ".join("0" if abs(v)<5e-4 else g(v,3)+" mm" for v in p)+"]"; vec=lambda p:"["+", ".join("0" if abs(v)<5e-6 else g(v,6) for v in p)+"]"
def place(o,z,right=False):      # a frame at o that turns about z; right: the mirror image of the left one
    z=np.array(z,float)/np.linalg.norm(z); x=np.cross(z,[0,0,1] if abs(z[2])<.9 else [0,1,0])
    if right: o,z,x=np.array(o)*S,z*S,x*S
    return f"place(origin: {pt(o)}, z: {vec(z)}, x: {vec(x/np.linalg.norm(x))})"
S=np.array([-1.,1,1]); bay_steps=bay_frames=gear_uses=gear_joints=""
poses="""
  pose yopiq = [door_open: 0 deg]
  pose qalqish = [door_open: 68 deg]
  pose tayanchda = [door_open: %d deg]
"""%STOP
RES='material "Tough resin" (density: 0.00115 g/mm3)'
if not GEAR:
    N_,G_,nd,md=dk["nose"],dk["main"],dk["nose_door"],dk["main_door"]; ang=lambda v:g(float(np.degrees(v)),3); hinge=lambda q:-q["axis"]      # doors swing by a negative angle about their axis
    bay_steps="""  // Bays for the landing gear, with ribbed walls, and lugs and channels for its hinge wires
  gear_bays = cut(import: "gear_bays.stl")
  color gear_bays "#8d8f86"
"""
    pairs=lambda n,o,z:f"  frame left_{n} = {place(o,z)}\n  frame right_{n} = {place(o,z,True)}\n"; run=lambda v:np.array(v[1])-np.array(v[0])
    bay_frames=(f"  frame nose_gear_hinge = {place(N_.pivot,N_.axis)}\n"+pairs("gear_hinge",G_.pivot,G_.axis)+pairs("nose_door_hinge",nd["pivot"],hinge(nd))+pairs("main_door_hinge",md["pivot"],hinge(md))
        +f"  frame nose_wire_seat = {place(dk['nwire'][0],run(dk['nwire']))}\n"+pairs("wire_seat",dk["mwire"][0],run(dk["mwire"])))
    MADE=f"""  {RES}
  color "%s"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12", warning "Ingichka joylari SLS chopda moʻrt chiqishi mumkin"
"""
    legs=lambda n,L:"".join(f"  {f} = import(\"{n}_{k}.stl\")\n  color {f} \"{c}\"\n" for k,f,c in (("white","leg","#c9cac5"),("chrome","piston","#d9dcde"),("lamp","lamp_body","#8d9194"),("lens","lamp_glass","#fff4dc"),("brake","brake","#4a4744"),("tyre","tyre","#1a1b1c"),("hub","wheel_hub","#d5d6d2")) if k in L.parts)
    for n,title,L in (("nose","Old shassi",N_),("main","Asosiy shassi",G_)):
        w(f"{n}_gear.part",f"""partdown 3
part "{title}" {{
  // rough: plain shapes sized from photos; the wheel does not turn
{MADE%"#c9cac5"}
  // Leg, wheel and fittings, printed in one piece and painted
{legs(n,L)}  frame pivot = {place(L.pivot,L.axis)}
}}
""")
    for n,title,q in (("nose","Old shassi eshigi",nd),("main","Asosiy shassi eshigi",md)):
        w(f"{n}_gear_door.part",f"""partdown 3
part "{title}" {{
{MADE%BASE}
  // why: a hinge this small cannot be printed, so on a print the door is glued shut or open
  door = import("{n}_door_skin.stl")
  // Stiffer lining on the inside
  lining = import("{n}_door_inner.stl")
  color lining "#a9a48f"
  rim_band = cut(import: "{n}_door_band.stl")
  color rim_band "{TAPE}"
  frame hinge = {place(q["pivot"],hinge(q))}
}}
""")
    w("gear_wire.part","""partdown 3
part "1 mm sim" {
  material "304 stainless"
  color "#c4c8cb"
  bought
  param length: length = 16 mm in 10..30 mm "Uzunligi"
  designation "Zanglamas sim, 1 mm x {length:mm}"
  sketch wire_plan on xy(0.1 mm) { wire = circle(d: 1 mm) }
  wire = extrude(wire_plan, length)
  frame inner_end = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
""")
    gear_uses="""  use nose_gear = part("nose_gear.part")
  use main_gear_left = part("main_gear.part")
  use main_gear_right = part("main_gear.part", mirror: yz)
  use nose_door_left = part("nose_gear_door.part")
  use nose_door_right = part("nose_gear_door.part", mirror: yz)
  use main_door_left = part("main_gear_door.part")
  use main_door_right = part("main_gear_door.part", mirror: yz)
  use nose_wire = part("gear_wire.part", length: 22 mm)
  use left_wire = part("gear_wire.part", length: 16 mm)
  use right_wire = part("gear_wire.part", length: 16 mm)
"""
    km=g(float(G_.angle/N_.angle),5); kd=g(md["swing"]/nd["swing"],5); DO=ang(-nd["swing"])
    gear_joints=f"""
  // Landing gear: 0 is down and 90 folded away. All three legs move together
  // why: fold the legs only while the doors are open, then shut the doors, or they meet
  joint shassi = revolute(front_body.nose_gear_hinge, nose_gear.pivot, same_way: true, limit: 0..90 deg, at: 0 deg)
  joint left_leg = revolute(airframe.left_gear_hinge, main_gear_left.pivot, same_way: true, follows: shassi, ratio: {km}, at: 0 deg)
  joint right_leg = revolute(airframe.right_gear_hinge, main_gear_right.pivot, same_way: true, follows: shassi, ratio: -{km}, at: 0 deg)
  // Its doors: 0 is shut and {DO} open. All four move together
  joint shassi_eshiklari = revolute(front_body.left_nose_door_hinge, nose_door_left.hinge, same_way: true, limit: 0..{DO} deg, at: {DO} deg)
  joint right_nose_door = revolute(front_body.right_nose_door_hinge, nose_door_right.hinge, same_way: true, follows: shassi_eshiklari, ratio: -1, at: -{DO} deg)
  joint left_main_door = revolute(airframe.left_main_door_hinge, main_door_left.hinge, same_way: true, follows: shassi_eshiklari, ratio: {kd}, at: {ang(-md["swing"])} deg)
  joint right_main_door = revolute(airframe.right_main_door_hinge, main_door_right.hinge, same_way: true, follows: shassi_eshiklari, ratio: -{kd}, at: -{ang(-md["swing"])} deg)
  // Hinge wires, pushed in from the side until they are flush
  joint nose_wire_fit = fixed(front_body.nose_wire_seat, nose_wire.inner_end, same_way: true)
  joint left_wire_fit = fixed(airframe.left_wire_seat, left_wire.inner_end, same_way: true)
  joint right_wire_fit = fixed(airframe.right_wire_seat, right_wire.inner_end, same_way: true)
"""
    poses=f"""
  // Flying, hovering, resting with the fan door at its stop, and parked
  pose yopiq = [door_open: 0 deg, shassi: 90 deg, shassi_eshiklari: 0 deg]
  pose qalqish = [door_open: 68 deg, shassi: 0 deg, shassi_eshiklari: {DO} deg]
  pose tayanchda = [door_open: {STOP} deg, shassi: 0 deg, shassi_eshiklari: {DO} deg]
  pose yerda = [door_open: 0 deg, shassi: 0 deg, shassi_eshiklari: {DO} deg]
"""
if GEAR:       # the whole airframe in one piece, for the Blender file
    w("airframe.part",f'''partdown 3
part "Samolyot korpusi" {{
  // rough: cross-sections are estimated from photos between the measured outlines
  material "PA12"
  color "{BASE}"
  made by print(process: "SLS")
  or made by print(process: "SLA"), material "Tough resin" (density: 0.00115 g/mm3)

  // Smooth body, wings and tails in one skin
  body = import("body.stl")
  // Slot for the stand, at the balance point
  sketch slot_plan on xy(-14.0 mm) {{ slot = rect(6.3 mm, 16.3 mm, center: [0, 17 mm], corner: 1 mm) }}
  stand_slot = cut(slot_plan, depth: 30 mm)
  // Blind intakes behind the swept lips
  intakes = cut(import: "intake.stl")
  color intakes "#2a2d30"
  // Room for the cabin under the canopy
  cabin_tub = cut(import: "tub.stl")
  color cabin_tub "#33373a"
  // Blind well for the fan disc
  fan_well = cut(import: "well.stl")
  color fan_well "#4a4f53"
  // Formation strips on the wings, fins and intakes
  glow_strips = cut(import: "strips.stl")
  color glow_strips "#cdd4a4"
  red_lamp = cut(import: "lamp_red.stl")
  color red_lamp "#b8322a"
  green_lamp = cut(import: "lamp_green.stl")
  color green_lamp "#2f8f4c"
  // Small dark windows, shallow and with nothing behind them
  small_windows = cut(import: "windows.stl")
  color small_windows "#22384f"
  vent_grilles = cut(import: "vents.stl")
  color vent_grilles "#1f2225"
  // Paler bands along the panel edges, 0.07 mm deep
  edge_bands = cut(import: "bands.stl")
  color edge_bands "{TAPE}"
  // Fine panel seams, 0.24 mm deep
  panel_seams = cut(import: "seams.stl")
  color panel_seams "{INK}"
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame stand_top = place(origin: [0, 17 mm, -14.0 mm], z: [0, 0, -1], x: [1, 0, 0])
  frame hinge = place(origin: [0, {HY} mm, {hz} mm], z: [-1, 0, 0], x: [0, -1, 0])
}}
''')
else:
    from split import PINS,WIRE,SLACK,KEY,Y_CUT,X_WING,X_TAIL,H_FIN,FR,FU
    CUTS=[("intake","intakes","#2a2d30","Blind intakes behind the swept lips"),("tub","cabin_tub","#33373a","Room for the cabin under the canopy"),("well","fan_well","#4a4f53","Blind well for the fan disc"),
        ("strips","glow_strips","#cdd4a4","Formation strips"),("lamp_red","red_lamp","#b8322a","Wing lamp"),("lamp_green","green_lamp","#2f8f4c","Wing lamp"),("windows","small_windows","#22384f","Small dark windows, shallow and with nothing behind them"),
        ("vents","vent_grilles","#1f2225","Shallow vent grilles"),("bands","edge_bands",TAPE,"Paler bands along the panel edges, 0.07 mm deep"),("seams","panel_seams",INK,"Fine panel seams, 0.24 mm deep"),
        ("gear_bays","gear_bays","#8d8f86","Bays for the landing gear, with ribbed walls, and lugs and channels for its hinge wires")]
    AX=lambda o,z,x:f"place(origin: {pt(o)}, z: {vec(z)}, x: {vec(x)})"; ORIGIN="  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n"
    PIN_D='  param pin_d: length = 1.3 mm in 1.1..1.6 mm "Sim teshigi"\n'; GAP_P='  param key_gap: length = 0.2 mm in 0.1..0.4 mm "Birlashtirgich atrofidagi oraliq"\n'
    def holes(n,on,at,depth,flip=1): return f"  {n} = hole({on}, at: ["+", ".join(f"[{g(a)} mm, {g(b*flip)+' mm' if b else 0}]" for a,b in at)+f"], d: pin_d, depth: {g(depth+SLACK)} mm)\n"
    def pockets(flip): return f"""  sketch key_plan on joint_face {{ pockets = rect({g(KEY['w'])} mm + 2 * key_gap, {g(KEY['h'])} mm + 2 * key_gap, center: [-{g(KEY['x'])} mm, {g(KEY['z']*flip)} mm]) + rect({g(KEY['w'])} mm + 2 * key_gap, {g(KEY['h'])} mm + 2 * key_gap, center: [{g(KEY['x'])} mm, {g(KEY['z']*flip)} mm]) }}
  key_pockets = cut(key_plan, depth: {g(KEY['length']/2+SLACK)} mm)
"""
    def piece(name,title,note,params,steps,frames,body,sup=""):
        cuts="".join(f'  // {c}\n  {f} = cut(import: "{name}_{n}.stl")\n  color {f} "{q}"\n' for n,f,q,c in CUTS if n in NEED[name])
        w(f"{name}.part",f"""partdown 3
part "{title}" {{
  // rough: cross-sections are estimated from photos between the measured outlines
  material "PLA"
  color "{BASE}"
  made by print(walls: 3, infill: 15, layer: 0.16 mm{sup})
  or made by print(process: "SLS"), material "PA12"
{params}
  // {body}
  body = import("{name}_body.stl")
{cuts}{steps}
  // why: {note}
{frames}}}
""")
    kz=KEY["z"]; fin0=FR+FU*H_FIN; both_=lambda f:f(1,"left")+f(-1,"right")
    pin_steps="  // Holes for the wires that line up the wings and tails\n"+both_(lambda s,n:holes(f"{n}_wing_pins",f"{n}_wing_root",PINS["wing"]["at"],PINS["wing"]["body"],s)+holes(f"{n}_tail_pins",f"{n}_tail_pin_face",PINS["tail"]["at"],PINS["tail"]["body"])+holes(f"{n}_fin_pins",f"{n}_fin_root",PINS["fin"]["at"],PINS["fin"]["body"]))
    roots=both_(lambda s,n:f"  frame {n}_wing_root = {AX([s*X_WING,0,0],[s,0,0],[0,1,0])}\n  frame {n}_tail_root = {AX([s*X_TAIL,0,0],[s,0,0],[0,1,0])}\n  frame {n}_fin_root = {AX([s*fin0[0],0,fin0[2]],[s*FU[0],0,FU[2]],[0,1,0])}\n")
    th=np.arctan(PINS["tail"]["slope"]); tail_face=lambda s,out:AX([s*X_TAIL,0,PINS["tail"]["z"]],[out*s*np.cos(th),0,out*np.sin(th)],[0,1,0])      # tilted so that the wires stay in the middle of the thin tail
    roots+=both_(lambda s,n:f"  frame {n}_tail_pin_face = {tail_face(s,1)}\n")
    seats=both_(lambda s,n:"".join(f"  frame {n}_{q}_seats = axis({n}_{q}_pins, at: {n}_{q}_pins.floor)\n" for q in ("wing","tail","fin")))
    keys="  // Pockets for the two keys that line up the halves of the body\n"
    front_f=[l for l in bay_frames.splitlines(True) if "nose_" in l]; rear_f=[l for l in bay_frames.splitlines(True) if "nose_" not in l]
    piece("airframe","Korpus orqa qismi","it stands on the cut face to print, tail up, so the long sides are upright walls",GAP_P+PIN_D,
        f"""  // Slot for the stand, at the balance point
  sketch slot_plan on xy(-14.0 mm) {{ slot = rect(6.3 mm, 16.3 mm, center: [0, 17 mm], corner: 1 mm) }}
  stand_slot = cut(slot_plan, depth: 30 mm)
  frame joint_face = {AX([0,Y_CUT,0],[0,-1,0],[1,0,0])}
{keys}{pockets(1)}{roots}{pin_steps}""",
        f"  frame print_bed = {AX([0,Y_CUT,0],[0,-1,0],[1,0,0])}\n"+ORIGIN+f"  frame stand_top = place(origin: [0, 17 mm, -14.0 mm], z: [0, 0, -1], x: [1, 0, 0])\n"
        +both_(lambda s,n:f"  frame {n}_key_seat = {AX([s*KEY['x'],Y_CUT,kz],[0,-1,0],[1,0,0])}\n")+seats+"".join(rear_f),"Body from the wing roots back, with the wings and tails cut off")
    piece("front_body","Korpus old qismi","it stands on the cut face to print, nose up, so the long sides are upright walls",GAP_P,
        f"  frame joint_face = {AX([0,Y_CUT,0],[0,1,0],[1,0,0])}\n{keys}{pockets(-1)}",
        f"  frame print_bed = {AX([0,Y_CUT,0],[0,1,0],[1,0,0])}\n"+ORIGIN+f"  frame hinge = place(origin: [0, {HY} mm, {hz} mm], z: [-1, 0, 0], x: [0, -1, 0])\n"+"".join(front_f),"Nose, cabin and intakes")
    root_note="it stands on its root to print, so both sides come out smooth"
    for s,n,title in ((1,"left","Chap qanot"),(-1,"right","Oʻng qanot")):
        piece(f"{n}_wing",title,root_note,PIN_D,f"  frame root = {AX([s*X_WING,0,0],[-s,0,0],[0,1,0])}\n  // Holes for the wires that line it up\n"+holes("pin_holes","root",PINS["wing"]["at"],WIRE-PINS["wing"]["body"],-s),
            f"  frame print_bed = {AX([s*X_WING,50,0],[-s,0,0],[0,1,0])}\n","Wing outside the leading-edge flap's inner end",", supports: false")
    piece("tailplane","Gorizontal dum",root_note,PIN_D,f"  frame root = {AX([X_TAIL,0,0],[-1,0,0],[0,1,0])}\n  frame pin_face = {tail_face(1,-1)}\n  // Holes for the wires that line it up, sloped like the tail\n"+holes("pin_holes","pin_face",PINS["tail"]["at"],WIRE-PINS["tail"]["body"]),
        f"  frame print_bed = {AX([X_TAIL,130,0],[-1,0,0],[0,1,0])}\n","Tailplane, cut just outside its seam. The right one is its mirror image")
    piece("fin","Vertikal dum",root_note,PIN_D,f"  frame root = {AX([fin0[0],0,fin0[2]],-FU,[0,1,0])}\n  // Holes for the wires that line it up\n"+holes("pin_holes","root",PINS["fin"]["at"],WIRE-PINS["fin"]["body"]),
        f"  frame print_bed = {AX([fin0[0],104,fin0[2]],-FU,[0,1,0])}\n","Fin, cut just above the body. The right one is its mirror image")
    w("joint_key.part",f"""partdown 3
part "Korpus birlashtirgichi" {{
  material "PLA"
  color "#d8d5cd"
  made by print(walls: 4, infill: 40)
  or made by print(process: "SLS"), material "PA12"
  param width: length = {g(KEY['w'])} mm in 8..12 mm "Eni"
  param height: length = {g(KEY['h'])} mm in 6..10 mm "Balandligi"
  param length: length = {g(KEY['length'])} mm in 20..26 mm "Uzunligi"

  // Plain bar, half in each half of the body
  sketch key_plan on xy(-length / 2) {{ key = rect(width, height) }}
  key = extrude(key_plan, length)
  // Lead-in at both ends
  ends = chamfer(edges(key.top, key.sides) + edges(key.bottom, key.sides), 1 mm)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(origin: [0, -height / 2, 0], z: [0, -1, 0], x: [1, 0, 0])
}}
""")
w("fan_door.part",f'''partdown 3
part "Ventilyator lyuki" {{
  material "PA12"
  color "{BASE}"
  made by print(process: "SLS")
  or made by print(process: "SLA"), material "Tough resin" (density: 0.00115 g/mm3)

  // Outside follows the body, with a round barrel for the hinge pin
  lid = import("door_skin.stl")
  rim_band = cut(import: "door_band.stl")
  color rim_band "{TAPE}"
  frame hinge = place(origin: [0, {HY} mm, {hz} mm], z: [1, 0, 0], x: [0, -1, 0])
  frame pin_seat = place(origin: [0.6 mm, {HY} mm, {hz} mm], z: [1, 0, 0], x: [0, -1, 0])
}}
''')
FRONT="airframe" if GEAR else "front_body"; split_uses=split_joints=""
if not GEAR:
    wires=[(f"{n}_{q}",len(PINS[q]["at"])) for n in ("left","right") for q in ("wing","tail","fin")]
    split_uses="""  use front_body = part("front_body.part")
  use left_wing = part("left_wing.part")
  use right_wing = part("right_wing.part")
  use left_tail = part("tailplane.part")
  use right_tail = part("tailplane.part", mirror: yz)
  use left_fin = part("fin.part")
  use right_fin = part("fin.part", mirror: yz)
  use left_key = part("joint_key.part")
  use right_key = part("joint_key.part")
"""+"".join(f'  use {n}_wires = part("gear_wire.part", copies: {k}, length: {g(WIRE)} mm)\n' for n,k in wires)
    split_joints="""  // The airframe in eight pieces, glued on flat faces
  // why: each fits a 180 mm printer and stands on its cut face
"""+"  joint front_body_fit = fixed(airframe.origin, front_body.origin, same_way: true)\n"+"".join(f"  joint {n}_fit = fixed(airframe.{n}_root, {n}.root)\n" for n in ("left_wing","right_wing","left_tail","right_tail","left_fin","right_fin"))+"""  joint left_key_fit = fixed(airframe.left_key_seat, left_key.middle, same_way: true)
  joint right_key_fit = fixed(airframe.right_key_seat, right_key.middle, same_way: true)
  // Pieces of wire that line up the wings and tails while the glue sets
"""+"".join(f"  joint {n}_wires_fit = fixed(airframe.{n}_seats, {n}_wires.inner_end, same_way: true)\n" for n,k in wires)+"\n"
w("main.asm",f'''partdown 3
assembly "F-35B stol maketi, 1:48" {{
  use stand = part("stand.part")
  use airframe = part("airframe.part")
  use canopy = part("canopy.part")
  use cockpit = part("cockpit.part")
  use sensor_window = part("sensor_window.part")
  use nozzle = part("nozzle.part")
  use lift_fan = part("lift_fan.part")
  use fan_door = part("fan_door.part")
  use hinge_pin = part("hinge_pin.part")
{split_uses}{gear_uses}
  joint on_stand = fixed(stand.top, airframe.stand_top)
{split_joints}  joint canopy_fit = fixed({FRONT}.origin, canopy.origin, same_way: true)
  joint cockpit_fit = fixed({FRONT}.origin, cockpit.origin, same_way: true)
  joint window_fit = fixed({FRONT}.origin, sensor_window.origin, same_way: true)
  joint nozzle_fit = fixed(airframe.origin, nozzle.origin, same_way: true)
  joint fan_fit = fixed({FRONT}.origin, lift_fan.origin, same_way: true)
  // The lift-fan door tips up at the front
  // why: it shows 68 deg, as in the photos, and stops past upright, where its own weight holds it
  joint door_open = revolute({FRONT}.hinge, fan_door.hinge, limit: 0..{STOP} deg, at: 68 deg)
  joint pin_fit = fixed(fan_door.pin_seat, hinge_pin.middle)
{gear_joints}
{poses}}}
''')
w("canopy.part",'''partdown 3
part "Kabina oynasi" {
  material "Smoked clear resin" (density: 0.00118 g/mm3)
  color "#7d5f38"
  made by print(process: "SLA")
  or made by thermoform, material "PETG"

  // Thin clear shell that sits flush in the body
  glass = import("glass.stl")
  // The bow frame across it
  bow_frame = import("bow.stl")
  color bow_frame "#2c3033"
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w("cockpit.part",'''partdown 3
part "Kabina ichi (maket)" {
  // rough: plain shapes for the look only
  material "Tough resin" (density: 0.00115 g/mm3)
  color "#34383b"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12"

  // Seat, side shelves and dashboard
  cabin = import("cabin.stl")
  blank_screen = import("screen.stl")
  color blank_screen "#14191e"
  // Seated figure
  suit = import("suit.stl")
  color suit "#5a6047"
  helmet = import("helmet.stl")
  color helmet "#8c9091"
  visor = import("visor.stl")
  color visor "#15181b"
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w("nozzle.part",'''partdown 3
part "Soplo (maket)" {
  // rough: one solid display shape, closed inside, not a working nozzle
  material "Tough resin" (density: 0.00115 g/mm3)
  color "#47433f"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12"

  skirt = import("skirt.stl")
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w("lift_fan.part",'''partdown 3
part "Koʻtarish ventilyatori (maket)" {
  // rough: a solid disc with raised ribs that hints at a fan and cannot turn
  material "Tough resin" (density: 0.00115 g/mm3)
  color "#9a9fa2"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12"

  disc = import("fan.stl")
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w("hinge_pin.part",'''partdown 3
part "Sharnir simi" {
  material "304 stainless"
  color "#c4c8cb"
  bought
  designation "Zanglamas sim, 1 mm x 26 mm"
  sketch wire_plan on xy { wire = circle(d: 1 mm) }
  wire = extrude(wire_plan, 26 mm, both: true)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}
''')
w("sensor_window.part",'''partdown 3
part "Sensor oynasi (maket)" {
  // rough: a solid faceted block, with nothing inside
  material "Smoked clear resin" (density: 0.00118 g/mm3)
  color "#8a6a35"
  made by print(process: "SLA")
  or made by machine, material "PMMA" (density: 0.00119 g/mm3)
  facets = import("gem.stl")
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w("stand.part",'''partdown 3
part "Taglik" {
  material "PA12"
  color "#d8d5cd"
  made by print(process: "SLS")
  or made by print(process: "SLA"), material "Tough resin" (density: 0.00115 g/mm3)

  param height: length = 95 mm in 80..120 mm "Qanot balandligi"
  param base_t: length = 6 mm in 4..10 mm "Asos qalinligi"

  // Broad base under the balance point
  sketch base_plan on xy { outline = polygon([[0, -55 mm], [46 mm, -27 mm], [46 mm, 55 mm], [28 mm, 73 mm], [-28 mm, 73 mm], [-46 mm, 55 mm], [-46 mm, -27 mm]], corner: 5 mm) }
  base = extrude(base_plan, base_t)
  base_edge = chamfer(edges(base.top, base.sides), 1.6 mm)
  // Slim blade that leans forward to the balance point
  sketch blade_low on xy(base_t - 1 mm) { blade = polygon([[0, 19 mm], [5.5 mm, 31 mm], [5 mm, 45 mm], [0, 59 mm], [-5 mm, 45 mm], [-5.5 mm, 31 mm]]) }
  sketch blade_high on xy(height - 23.85 mm) { blade = polygon([[0, 3 mm], [4.2 mm, 11 mm], [4.2 mm, 23 mm], [0, 31 mm], [-4.2 mm, 23 mm], [-4.2 mm, 11 mm]]) }
  blade = loft([blade_low, blade_high])
  // Tongue that slides up into the belly
  sketch tongue_plan on xy(height - 27 mm) { tongue = rect(6 mm, 16 mm, center: [0, 17 mm], corner: 1 mm) }
  tongue = extrude(tongue_plan, 12.4 mm)
  sketch words_plan on base.top { words = text("F-35B", height: 7 mm, font: bold, at: [0, -15 mm], align: center) + text("1:48", height: 4 mm, font: sans, at: [0, -22.5 mm], align: center) }
  words = cut(words_plan, depth: 0.6 mm)
  color words "#4a5056"
  frame top = place(origin: [0, 17 mm, height - 14 mm], z: [0, 0, 1], x: [1, 0, 0])
}
''')
json.dump({"title":"Split the body for printing","reason":"One 325 mm piece is too big for a 180 mm printer bed."},open(f"{OUT}/change.json","w"))
