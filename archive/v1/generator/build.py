from gen import *
import os,sys
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","project")
os.makedirs(OUT,exist_ok=True)
def w(n,s): open(f"{OUT}/{n}.txt","w").write(s)
DARK="#666d73"; LIGHT="#8f979d"; EDGE="#b3bac0"; INK="#2b2e31"
ta=math.tan(math.radians(34.1)); tb=math.tan(math.radians(13.0))
wle=lambda x:-55.8+x*ta; wte=lambda x:78.75-x*tb
sle=lambda x:90.6+(x-30.2)*ta; ste=lambda x:162.5-(x-30.2)*tb
POSTY=8
STOP=105
COLORS='''
  color main_body.side(patch[1]) "%s"
  color fore_body.side(patch[1]) "%s"
  color intake "%s"
  color intake_left "%s"
'''%(LIGHT,LIGHT,INK,INK)
for f in ("wing","tailplane","fin"):
    for k in (0,10,11,4,5,6): COLORS+=f'  color {f}.side(edge[{k}]) "{EDGE}"\n  color {f}_left.{f}.side(edge[{k}]) "{EDGE}"\n'
    if f!="fin":
        for k in (7,8,9): COLORS+=f'  color {f}.side(edge[{k}]) "{LIGHT}"\n  color {f}_left.{f}.side(edge[{k}]) "{LIGHT}"\n'
o="partdown 2\n"
A=o+'''part "Samolyot korpusi" {
  material "PA12"
  color "%s"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12"

  param span: length = 222.9 in 200..240 "Qanot qulochi"
  param tail_span: length = 138.6 in 120..150 "Orqa stabilizator qulochi"
  param cant: angle = 25 deg in 15..30 "Kil qiyaligi"
  param post_l: length = 14 in 10..20 "Taglik uyasi uzunligi"

'''%DARK
A+=body("main",MAIN,even(-80,136,19))
A+=body("fore",FORE,[-162.5,-160,-156]+even(-150,24,19))
A+=lets("duct",duct(even(-82,-39,7)))
A+=lets("seat",canopy(even(-117,-54,14)))
A+='''
  // Wide centre body with a sharp chine that runs on into the wings
  main_body = sew([main_upper, main_lower])
  // Intake lips reach furthest forward at the outside
  sketch lip_plan on xy { ahead = polygon([[-42, -90], [42, -90], [42, -77], [14, -57], [-14, -57], [-42, -77]]) }
  lip_rake = cut(lip_plan)
  // Blind intake pockets, closed at the back
  intake = cut(sew: [duct_upper, duct_lower, duct_inner])
  intake_left = mirror(intake, across: yz)
  // Slim nose and the humped spine behind the cockpit
  fore_body = sew([fore_upper, fore_lower])
  // Smooth bump ahead of each intake, in place of a splitter plate
  sketch bump_plan on xy(-3.5) { half = path([16.5, -92], arc([16.5, -42], through: [23.4, -65])) }
  bump = revolve(bump_plan, axis: y, at: 16.5)
  bump_left = mirror(bump, across: yz)

  // Thin tapered wings
  sketch wing_root on yz(28) { outline = polygon(%s) }
  sketch wing_tip on yz(span / 2) { outline = polygon(%s) }
  wing = loft([wing_root, wing_tip])
  wing_left = mirror(wing, across: yz)

  // The tail booms stand either side of the nozzle
  sketch bay_plan on xy { bay = rect(30.6, 40, center: [0, 138]) }
  nozzle_bay = cut(bay_plan)
  sketch bore_plan on xz(-107.5) { bore = circle(d: 22.3, center: [0, -0.5]) }
  nozzle_bore = cut(bore_plan, depth: 12)

  // Large tailplanes
  sketch tail_root on yz(28.6) { outline = polygon(%s) }
  sketch tail_tip on yz(tail_span / 2) { outline = polygon(%s) }
  tailplane = loft([tail_root, tail_tip])
  tailplane_left = mirror(tailplane, across: yz)

  // Twin fins lean outward, in line with the lower body sides
  frame fin_low = place(origin: [22 - 7 * sin(cant), 0, 8 - 7 * cos(cant)], z: [sin(cant), 0, cos(cant)], x: [0, 1, 0])
  frame fin_high = place(origin: [22 + 42.5 * sin(cant), 0, 8 + 42.5 * cos(cant)], z: [sin(cant), 0, cos(cant)], x: [0, 1, 0])
  sketch fin_root on fin_low { outline = polygon(%s) }
  sketch fin_tip on fin_high { outline = polygon(%s) }
  fin = loft([fin_root, fin_tip])
  fin_left = mirror(fin, across: yz)

  // Seat for the canopy
  canopy_seat = cut(sew: [seat_upper, seat_lower])
  // Recess under the lift-fan door, with room for its hinge
  sketch door_plan on xy(18.9) { recess = rect(22.4, 29.2, center: [0, -35.4]) }
  door_recess = cut(door_plan, depth: 20, from: -20)
  // why: the open door leans back on this slope, 15 deg past upright, so it stays open by itself
  sketch rest_plan on yz { slope = polygon([[-21.6, 20], [-20.8, 20.3], [-20.7, 20.8], [-19.59, 23.8], [-21.6, 23.8]]) }
  door_rest = cut(rest_plan, depth: 22.4, both: true)
  sketch well_plan on xy(18.9) { well = circle(d: 21.2, center: [0, -37]) }
  fan_well = cut(well_plan, depth: 11)
'''%(foil(wle(28),wte(28),2.75,5.2,4),foil(wle(111.45),wte(111.45),.85,4.6,3.6),
     foil(sle(28.6),ste(28.6),1.7,4.6,3.6),foil(sle(69.3),ste(69.3),.75,4.2,3.2),
     foil(54.2-7*.944,119.8-7*.314,2.0,4.6,3.6),foil(54.2+42.5*.944,119.8+42.5*.314,.75,4.2,3.2))
A+='''
  // Middle knuckle that holds the door's hinge pin
  sketch knuckle_plan on yz { knuckle = circle(d: 3, center: [-22.6, 20.8]) + rect(2.6, 2.4, center: [-21.3, 20.6]) }
  knuckle = extrude(knuckle_plan, 6, both: true)
  sketch knuckle_hole_plan on yz(-3.5) { pin = circle(d: 1.1, center: [-22.6, 20.8]) }
  knuckle_hole = cut(knuckle_hole_plan, depth: 7, from: -7)
SEAMS_HERE
  // Seat for the sensor window under the nose
  sketch window_plan on xy(-10.4) { gem = polygon([[0, -137.1], [4.7, -131.1], [4.7, -123.9], [0, -118.9], [-4.7, -123.9], [-4.7, -131.1]]) }
  window_seat = cut(window_plan, depth: 12)
  // Slot for the stand, near the balance point
  sketch slot_plan on xy(-25 + post_l - 3) { slot = rect(6.3, 16.3, center: [0, POSTY], corner: 1) }
  stand_slot = cut(slot_plan, depth: 30)

  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame stand_top = place(origin: [0, POSTY, -25 + post_l - 3], z: [0, 0, -1], x: [1, 0, 0])
  frame hinge = place(origin: [0, -22.6, 20.8], z: [-1, 0, 0], x: [0, -1, 0])
  frame well_floor = place(origin: [0, -37, 7.9], z: [0, 0, 1], x: [1, 0, 0])
  frame nozzle_seat = place(origin: [0, 107.5, -0.5], z: [0, 1, 0], x: [1, 0, 0])
'''.replace("POSTY",g(POSTY))
A+=COLORS
A+="}\n"
TOP=[("Door pair behind the lift-fan hatch",[(-6.5,-17),(6.5,-17),(6.5,-4),(3.25,-1),(0,-4),(-3.25,-1),(-6.5,-4),(-6.5,-17)]),
 ("",[(0,-16.6),(0,-4.4)]),
 ("Sawtooth joint across the back",zig(-31,31,33,-4,12)),
 ("",[(17,34),(17,60),(14.5,88)]),("",[(-17,34),(-17,60),(-14.5,88)]),
 ("Sawtooth joint between the fins",zig(-15,15,92,-4,6)),
 ("Nose cone joint",zig(-9,9,-138,3,6))]
BOT=[("Closed bay doors in the belly",[(5,-34),(10.5,-38),(16,-34),(17,30),(11,34),(5,30),(5,-34)]),
 ("",[(-5,-34),(-10.5,-38),(-16,-34),(-17,30),(-11,34),(-5,30),(-5,-34)]),
 ("Closed main wheel doors",[(8,42),(14,38),(23,42),(24,60),(16,64),(8,60),(8,42)]),
 ("",[(-8,42),(-14,38),(-23,42),(-24,60),(-16,64),(-8,60),(-8,42)]),
 ("Closed nose wheel doors",[(-5,-101),(0,-105),(5,-101),(5,-74),(0,-70),(-5,-74),(-5,-101)]),("",[(0,-104.5),(0,-70.5)]),
 ("Closed doors under the lift fan",[(-9,-62),(9,-62),(9,-44),(-9,-44),(-9,-62)]),("",[(0,-61.6),(0,-44.4)]),
 ("Closed doors ahead of the nozzle",[(-8,88),(0,84),(8,88),(7,113),(-7,113),(-8,88)]),("",[(0,84.5),(0,112.6)]),
 ("Nose cone joint, underside",zig(-9,9,-138,3,6))]
S=""; L=""
names=[]
for side,items,zf,up in(("top",TOP,ztop,1),("low",BOT,zbot,-1)):
    for i,(c,p) in enumerate(items):
        n=f"seam_{side}_{i}"; L+=f"  let {n}_line = [\n    "+",\n    ".join(channel(p,zf,up))+"\n  ]\n"
        if c: S+=f"  // {c}\n"
        S+=f"  {n} = cut(sew: [{n}_line])\n"; names.append(n)
A=A.replace("SEAMS_HERE",S).replace("\n  // Wide centre body",L+"\n  // Wide centre body",1)
w("airframe.part",A)

w("canopy.part",o+'''part "Kabina qopqog\u02bbi" {
  // rough: solid smoked bubble, with no cockpit inside
  material "Clear resin" (density: 1180 kg/m3)
  color "#80592b"
  made by print(process: "SLA")
  or made by thermoform, material "PETG"

'''+lets("glass",canopy(even(-117,-54,14),grow=-0.08,drop=-0.08))+lets("bow",{k:v for k,v in canopy(even(-100.4,-97.4,3),grow=-0.02,out=0.35,drop=-0.08).items()})+'''
  bubble = sew([glass_upper, glass_lower])
  // The bow frame across the canopy
  bow = sew([bow_upper, bow_lower])
  color bow "%s"
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
'''%DARK)

w("nozzle.part",o+'''part "Soplo" {
  // rough: one solid display shape, not a working nozzle
  material "PA12"
  color "#4a4742"
  made by print(process: "SLA")
  or made by turn, material "6061-T6"

  param petals: count = 15 in 9..20 "Tishlar soni"
  param length: length = 24 in 18..30 "Uzunligi"

  // Plug that glues into the body
  sketch plug_plan on xy { plug = circle(d: 22) }
  plug = extrude(plug_plan, 12)
  // Tapered faceted skirt
  sketch skirt_low on xy(11) { ring = circle(d: 25.6) }
  sketch skirt_mid on xy(17) { ring = turn(ngon(petals, across: 26), 90 deg) }
  sketch skirt_high on xy(11 + length) { ring = turn(ngon(petals, across: 21.4), 90 deg) }
  collar = loft([skirt_low, skirt_mid])
  skirt = loft([skirt_mid, skirt_high])
  // Sawtooth rim, one tooth to a petal
  sketch tooth_plan on xz { tooth = polygon([[-2.6, 11 + length + 1], [2.6, 11 + length + 1], [0, 11 + length - 3.6]]) }
  tooth = cut(tooth_plan, depth: 30)
  teeth = spin(tooth, count: petals, about: z)
  // Shallow blind recess, closed at the bottom
  sketch recess_plan on xz { half = polygon([[0, 60], [9.4, 60], [9.4, 11 + length], [8.6, 20], [3, 18.5], [0, 23]]) }
  recess = cut(recess_plan, axis: y)
  color recess "#26231f"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}
''')

w("lift_fan.part",o+'''part "Ko\u02bbtarish ventilyatori (maket)" {
  // rough: a solid disc with raised ribs that hints at a fan and cannot turn
  material "PA12"
  color "#c9ccce"
  made by print(process: "SLA")
  or made by machine, material "6061-T6"

  param ribs: count = 18 in 8..28 "Qovurg\u02bbalar soni"
  sketch disc_plan on xy { disc = circle(d: 20.8) }
  disc = extrude(disc_plan, 11.6)
  sketch dish_plan on disc.top { dish = circle(d: 19.2) }
  dish = cut(dish_plan, depth: 3.4)
  color dish "#3a3d40"
  sketch rib_plan on xy(7.6) { ribs = spin(polygon([[2, -0.5], [9.8, 0.6], [9.8, 1.5], [2, 0.5]]), count: ribs) }
  rib_ring = extrude(rib_plan, 2.6)
  sketch hub_plan on xz { half = path([0, 7], line([3.4, 7]), line([3.4, 9.6]), arc([0, 11.9], radius: 4.4, way: ccw)) }
  hub = revolve(hub_plan, axis: y)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}
''')

w("fan_door.part",o+'''part "Ventilyator lyuki" {
  material "PA12"
  color "%s"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12"

'''%DARK+lets("lid",door(even(-49.8,-22.6,6),11.0,20.2))+'''
  // Outside follows the body, inside is flat
  lid = sew([lid_top, lid_left, lid_floor, lid_right])
  color lid.side(patch[2]) "%s"
  // Two rounded ears for the hinge pin
  sketch ear_plan on yz { ear = circle(d: 3, center: [-22.6, 20.8]) }
  ears = extrude(ear_plan, 16, both: true)
  // Corner notches keep solid plastic round the pin and let it slide in
  sketch notch_plan on xy(30) { notches = rect(4, 4, center: [10, -21.6]) + rect(4, 4, center: [-10, -21.6]) }
  corner_notches = cut(notch_plan, depth: 20)
  sketch gap_plan on xy(30) { gap = rect(6.6, 6, center: [0, -21.6]) }
  ear_gap = cut(gap_plan, depth: 20)
  sketch pin_plan on yz { pin = circle(d: 1.1, center: [-22.6, 20.8]) }
  pin_hole = cut(pin_plan)
  frame hinge = place(origin: [0, -22.6, 20.8], z: [1, 0, 0], x: [0, -1, 0])
  frame pin_seat = place(origin: [0, -22.6, 20.8], z: [1, 0, 0], x: [0, -1, 0])
}
'''%EDGE)

w("hinge_pin.part",o+'''part "Sharnir simi" {
  material "304 stainless"
  color "#c4c8cb"
  bought
  designation "Zanglamas sim, 1 mm x 15 mm"
  sketch wire_plan on xy { wire = circle(d: 1) }
  wire = extrude(wire_plan, 15, both: true)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}
''')

w("sensor_window.part",o+'''part "Sensor oynasi (maket)" {
  // rough: a solid faceted gem, with nothing inside
  material "Clear resin" (density: 1180 kg/m3)
  color "#b9772c"
  made by print(process: "SLA")
  or made by machine, material "PMMA" (density: 1190 kg/m3)
  let rim = [[0, -137], [4.6, -131], [4.6, -124], [0, -119], [-4.6, -124], [-4.6, -131]]
  sketch base_plan on xy(-10.4) { gem = polygon(rim) }
  base = extrude(base_plan, 3.6, down: true)
  sketch low_plan on base.end { gem = polygon([[0, 137], [4.6, 131], [4.6, 124], [0, 119], [-4.6, 124], [-4.6, 131]]) }
  sketch tip_plan on xy(-18.6) { gem = polygon([[0, -131.5], [1.9, -129.5], [1.9, -126.5], [0, -124.5], [-1.9, -126.5], [-1.9, -129.5]]) }
  sketch top_plan on xy(-14) { gem = polygon(rim) }
  facets = loft([top_plan, tip_plan])
  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
'''.replace("  sketch low_plan on base.end { gem = polygon([[0, 137], [4.6, 131], [4.6, 124], [0, 119], [-4.6, 124], [-4.6, 131]]) }\n",""))

w("stand.part",o+'''part "Taglik" {
  material "PA12"
  color "#d8d5cd"
  made by print(process: "SLA")
  or made by machine, material "6061-T6"

  param height: length = 95 in 80..120 "Qanot balandligi"
  param base_t: length = 6 in 4..10 "Asos qalinligi"

  // Broad base under the balance point
  sketch base_plan on xy { outline = polygon([[0, BY0], [46, BY1], [46, BY2], [28, BY3], [-28, BY3], [-46, BY2], [-46, BY1]], corner: 5) }
  base = extrude(base_plan, base_t)
  base_edge = chamfer(edges(base.top, base.sides), 1.6)
  // Slim blade that leans forward to the balance point
  sketch blade_low on xy(base_t - 1) { blade = BLADE1 }
  sketch blade_high on xy(height - 25.4) { blade = BLADE2 }
  blade = loft([blade_low, blade_high])
  // Tongue that slides up into the belly
  sketch tongue_plan on xy(height - 27) { tongue = rect(6, 16, center: [0, POSTY], corner: 1) }
  tongue = extrude(tongue_plan, 12.4)
  sketch words_plan on base.top { words = text("F-35B", height: 7, font: bold, at: [0, WY], align: center) + text("1:48", height: 4, font: sans, at: [0, WY - 7.5], align: center) }
  words = cut(words_plan, depth: 0.6)
  color words "#4a5056"
  frame top = place(origin: [0, POSTY, height - 14], z: [0, 0, 1], x: [1, 0, 0])
}
'''.replace("BY0",g(POSTY-72)).replace("BY1",g(POSTY-44)).replace("BY2",g(POSTY+38)).replace("BY3",g(POSTY+56))
 .replace("BLADE1","polygon([[0, %s], [5.5, %s], [5, %s], [0, %s], [-5, %s], [-5.5, %s]])"%tuple(g(POSTY+v) for v in(2,14,28,42,28,14)))
 .replace("BLADE2","polygon([[0, %s], [4.2, %s], [4.2, %s], [0, %s], [-4.2, %s], [-4.2, %s]])"%tuple(g(POSTY+v) for v in(-14,-6,6,14,6,-6)))
 .replace("WY - 7.5",g(POSTY-39.5)).replace("WY",g(POSTY-32)).replace("POSTY",g(POSTY)))

w("main.asm",(o+'''assembly "F-35B stol maketi, 1:48" {
  use stand = part("stand.part")
  use airframe = part("airframe.part")
  use canopy = part("canopy.part")
  use sensor_window = part("sensor_window.part")
  use nozzle = part("nozzle.part")
  use lift_fan = part("lift_fan.part")
  use fan_door = part("fan_door.part")
  use hinge_pin = part("hinge_pin.part")

  joint on_stand = fixed(stand.top, airframe.stand_top)
  joint canopy_fit = fixed(airframe.origin, canopy.origin, same_way: true)
  joint window_fit = fixed(airframe.origin, sensor_window.origin, same_way: true)
  joint nozzle_fit = fixed(airframe.nozzle_seat, nozzle.seat)
  joint fan_fit = fixed(airframe.well_floor, lift_fan.seat)
  // The one moving part, for display: the lift-fan door tips up at the front
  // why: it stops just past upright, so its own weight keeps it open
  joint door_open = revolute(airframe.hinge, fan_door.hinge, limit: 0..STOP deg, at: STOP deg)
  joint pin_fit = fixed(fan_door.pin_seat, hinge_pin.middle)

  pose yopiq = [door_open: 0 deg]
  pose ochiq = [door_open: STOP deg]
}
''').replace('STOP',g(STOP)))
