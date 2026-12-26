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
part "Shassi simi" {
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
  joint shassi = revolute(airframe.nose_gear_hinge, nose_gear.pivot, same_way: true, limit: 0..90 deg, at: 0 deg)
  joint left_leg = revolute(airframe.left_gear_hinge, main_gear_left.pivot, same_way: true, follows: shassi, ratio: {km}, at: 0 deg)
  joint right_leg = revolute(airframe.right_gear_hinge, main_gear_right.pivot, same_way: true, follows: shassi, ratio: -{km}, at: 0 deg)
  // Its doors: 0 is shut and {DO} open. All four move together
  joint shassi_eshiklari = revolute(airframe.left_nose_door_hinge, nose_door_left.hinge, same_way: true, limit: 0..{DO} deg, at: {DO} deg)
  joint right_nose_door = revolute(airframe.right_nose_door_hinge, nose_door_right.hinge, same_way: true, follows: shassi_eshiklari, ratio: -1, at: -{DO} deg)
  joint left_main_door = revolute(airframe.left_main_door_hinge, main_door_left.hinge, same_way: true, follows: shassi_eshiklari, ratio: {kd}, at: {ang(-md["swing"])} deg)
  joint right_main_door = revolute(airframe.right_main_door_hinge, main_door_right.hinge, same_way: true, follows: shassi_eshiklari, ratio: -{kd}, at: -{ang(-md["swing"])} deg)
  // Hinge wires, pushed in from the side until they are flush
  joint nose_wire_fit = fixed(airframe.nose_wire_seat, nose_wire.inner_end, same_way: true)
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
{bay_steps}
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame stand_top = place(origin: [0, 17 mm, -14.0 mm], z: [0, 0, -1], x: [1, 0, 0])
  frame hinge = place(origin: [0, {HY} mm, {hz} mm], z: [-1, 0, 0], x: [0, -1, 0])
{bay_frames}}}
''')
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
{gear_uses}
  joint on_stand = fixed(stand.top, airframe.stand_top)
  joint canopy_fit = fixed(airframe.origin, canopy.origin, same_way: true)
  joint cockpit_fit = fixed(airframe.origin, cockpit.origin, same_way: true)
  joint window_fit = fixed(airframe.origin, sensor_window.origin, same_way: true)
  // why: the user moved the nozzle here by hand
  joint nozzle_fit = fixed(airframe.origin, nozzle.origin, same_way: true, offset_a: place(origin: [3.900002 mm, -2 mm, -4.900002 mm], z: [1, 0, 0], x: [0, 0, -1]))
  joint fan_fit = fixed(airframe.origin, lift_fan.origin, same_way: true)
  // The lift-fan door tips up at the front
  // why: it shows 68 deg, as in the photos, and stops past upright, where its own weight holds it
  joint door_open = revolute(airframe.hinge, fan_door.hinge, limit: 0..{STOP} deg, at: 68 deg)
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
json.dump({"title":"Add landing gear","reason":""},open(f"{OUT}/change.json","w"))
