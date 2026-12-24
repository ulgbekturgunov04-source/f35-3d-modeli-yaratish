def w(n,s): open(f"{OUT}/{n}.txt","w").write(s)
o="partdown 2\n"; ORI="  frame origin = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n"
RES='material "Tough resin" (density: 0.00115 g/mm3)'
POSTY,TOP=17,-14.0
hz=round(HZ+DZ,3); BEL=-17.6+DZ
w("airframe.part",o+f'''part "Samolyot korpusi" {{
  // rough: cross-sections are estimated from photos between the measured outlines
  material "PA12"
  color "{BASE}"
  made by print(process: "SLS")
  or made by print(process: "SLA"), {RES}

  // Smooth body, wings and tails in one skin
  body = import("body.stl")
  // Slot for the stand, at the balance point
  sketch slot_plan on xy({TOP}) {{ slot = rect(6.3, 16.3, center: [0, {POSTY}], corner: 1) }}
  stand_slot = cut(slot_plan, depth: 30)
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

{ORI}  frame stand_top = place(origin: [0, {POSTY}, {TOP}], z: [0, 0, -1], x: [1, 0, 0])
  frame hinge = place(origin: [0, {HY}, {hz}], z: [-1, 0, 0], x: [0, -1, 0])
}}
''')
w("canopy.part",o+f'''part "Kabina oynasi" {{
  material "Smoked clear resin" (density: 0.00118 g/mm3)
  color "#7d5f38"
  made by print(process: "SLA")
  or made by thermoform, material "PETG"

  // Thin clear shell that sits flush in the body
  glass = import("glass.stl")
  // The bow frame across it
  bow_frame = import("bow.stl")
  color bow_frame "#2c3033"
{ORI}}}
''')
w("cockpit.part",o+f'''part "Kabina ichi (maket)" {{
  // rough: plain shapes for the look only
  {RES}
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
{ORI}}}
''')
w("nozzle.part",o+f'''part "Soplo (maket)" {{
  // rough: one solid display shape, closed inside, not a working nozzle
  {RES}
  color "#47433f"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12"

  skirt = import("skirt.stl")
{ORI}}}
''')
w("lift_fan.part",o+f'''part "Ko\u02bbtarish ventilyatori (maket)" {{
  // rough: a solid disc with raised ribs that hints at a fan and cannot turn
  {RES}
  color "#9a9fa2"
  made by print(process: "SLA")
  or made by print(process: "SLS"), material "PA12"

  disc = import("fan.stl")
{ORI}}}
''')
w("fan_door.part",o+f'''part "Ventilyator lyuki" {{
  material "PA12"
  color "{BASE}"
  made by print(process: "SLS")
  or made by print(process: "SLA"), {RES}

  // Outside follows the body, with a round barrel for the hinge pin
  lid = import("door_skin.stl")
  rim_band = cut(import: "door_band.stl")
  color rim_band "{TAPE}"
  frame hinge = place(origin: [0, {HY}, {hz}], z: [1, 0, 0], x: [0, -1, 0])
  frame pin_seat = place(origin: [0.6, {HY}, {hz}], z: [1, 0, 0], x: [0, -1, 0])
}}
''')
w("hinge_pin.part",o+'''part "Sharnir simi" {
  material "304 stainless"
  color "#c4c8cb"
  bought
  designation "Zanglamas sim, 1 mm x 26 mm"
  sketch wire_plan on xy { wire = circle(d: 1) }
  wire = extrude(wire_plan, 26, both: true)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])
}
''')
w("sensor_window.part",o+f'''part "Sensor oynasi (maket)" {{
  // rough: a solid faceted block, with nothing inside
  material "Smoked clear resin" (density: 0.00118 g/mm3)
  color "#8a6a35"
  made by print(process: "SLA")
  or made by machine, material "PMMA" (density: 0.00119 g/mm3)
  facets = import("gem.stl")
{ORI}}}
''')
g=lambda v:f"{v:.3f}".rstrip("0").rstrip(".")
poly=lambda P:"polygon(["+", ".join(f"[{g(x)}, {g(POSTY+y)}]" for x,y in P)+"])"
w("stand.part",o+f'''part "Taglik" {{
  material "PA12"
  color "#d8d5cd"
  made by print(process: "SLS")
  or made by print(process: "SLA"), {RES}

  param height: length = 95 in 80..120 "Qanot balandligi"
  param base_t: length = 6 in 4..10 "Asos qalinligi"

  // Broad base under the balance point
  sketch base_plan on xy {{ outline = polygon([[0, {POSTY-72}], [46, {POSTY-44}], [46, {POSTY+38}], [28, {POSTY+56}], [-28, {POSTY+56}], [-46, {POSTY+38}], [-46, {POSTY-44}]], corner: 5) }}
  base = extrude(base_plan, base_t)
  base_edge = chamfer(edges(base.top, base.sides), 1.6)
  // Slim blade that leans forward to the balance point
  sketch blade_low on xy(base_t - 1) {{ blade = {poly([(0,2),(5.5,14),(5,28),(0,42),(-5,28),(-5.5,14)])} }}
  sketch blade_high on xy(height - {g(-BEL+.35)}) {{ blade = {poly([(0,-14),(4.2,-6),(4.2,6),(0,14),(-4.2,6),(-4.2,-6)])} }}
  blade = loft([blade_low, blade_high])
  // Tongue that slides up into the belly
  sketch tongue_plan on xy(height - 27) {{ tongue = rect(6, 16, center: [0, {POSTY}], corner: 1) }}
  tongue = extrude(tongue_plan, 12.4)
  sketch words_plan on base.top {{ words = text("F-35B", height: 7, font: bold, at: [0, {POSTY-32}], align: center) + text("1:48", height: 4, font: sans, at: [0, {g(POSTY-39.5)}], align: center) }}
  words = cut(words_plan, depth: 0.6)
  color words "#4a5056"
  frame top = place(origin: [0, {POSTY}, height {g(TOP).replace("-","- ")}], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
w("main.asm",o+f'''assembly "F-35B stol maketi, 1:48" {{
  use stand = part("stand.part")
  use airframe = part("airframe.part")
  use canopy = part("canopy.part")
  use cockpit = part("cockpit.part")
  use sensor_window = part("sensor_window.part")
  use nozzle = part("nozzle.part")
  use lift_fan = part("lift_fan.part")
  use fan_door = part("fan_door.part")
  use hinge_pin = part("hinge_pin.part")

  joint on_stand = fixed(stand.top, airframe.stand_top)
  joint canopy_fit = fixed(airframe.origin, canopy.origin, same_way: true)
  joint cockpit_fit = fixed(airframe.origin, cockpit.origin, same_way: true)
  joint window_fit = fixed(airframe.origin, sensor_window.origin, same_way: true)
  joint nozzle_fit = fixed(airframe.origin, nozzle.origin, same_way: true)
  joint fan_fit = fixed(airframe.origin, lift_fan.origin, same_way: true)
  // The one moving part, for display: the lift-fan door tips up at the front
  // why: it shows 68 deg, as in the photos, and stops past upright, where its own weight holds it
  joint door_open = revolute(airframe.hinge, fan_door.hinge, limit: 0..{STOP} deg, at: 68 deg)
  joint pin_fit = fixed(fan_door.pin_seat, hinge_pin.middle)

  pose yopiq = [door_open: 0 deg]
  pose qalqish = [door_open: 68 deg]
  pose tayanchda = [door_open: {STOP} deg]
}}
''')
json.dump({"title":"Match the real aircraft","reason":"The shape and surface did not look like the real aircraft."},open(f"{OUT}/change.json","w"))
