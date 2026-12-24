"""Builds f35b.blend and f35b.glb from the model's exported meshes.

usage: python make_blend.py built.json OUT_DIR      (needs bpy 4.5 and numpy)
built.json is the 3D Builds command's `--built` export of ../project.
"""
import bpy, sys, os, json, base64, math
import numpy as np
from mathutils import Vector

SRC, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
S = 0.048                              # 1:48 model in mm -> real aircraft in metres
Z0 = 95.0                              # height of the aircraft's datum above the stand's foot
HINGE = np.array([0, -42, 112.3]); POSED = math.radians(68)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"

# ---------------------------------------------------------------- materials
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

#        name                colour     rough metal  extra
MATS = {
    "Paint":            ("#565c60", .62, .10, {}),
    "Paint edge bands": ("#676e72", .64, .08, {}),
    "Panel seams":      ("#2b2f32", .70, .0, {}),
    "Intake":           ("#24272a", .60, .0, {}),
    "Cabin tub":        ("#2b2f32", .70, .0, {}),
    "Fan well":         ("#43484b", .55, .4, {}),
    "Formation lights": ("#cdd4a4", .40, .0, {"emit": .35}),
    "Nav light red":    ("#c0281e", .20, .0, {"emit": 6}),
    "Nav light green":  ("#1f9a48", .20, .0, {"emit": 6}),
    "Small windows":    ("#1b2d40", .08, .0, {}),
    "Vent grilles":     ("#1f2225", .65, .2, {}),
    "Canopy glass":     ("#f2e9d8", .02, .0, {"glass": True}),
    "Canopy frame":     ("#2c3033", .45, .1, {}),
    "Cabin":            ("#2c3033", .65, .0, {}),
    "Blank screen":     ("#0d1115", .12, .0, {}),
    "Flight suit":      ("#47524a", .90, .0, {}),
    "Helmet":           ("#8c9091", .35, .0, {}),
    "Visor":            ("#0b0d0f", .06, .2, {}),
    "Sensor window":    ("#8a5f22", .06, .5, {}),
    "Nozzle":           ("#3f3a35", .42, .85, {}),
    "Lift fan":         ("#9a9fa2", .30, .9, {}),
    "Steel":            ("#c4c8cb", .25, 1., {}),
    "Stand":            ("#d8d5cd", .50, .0, {}),
    "Stand text":       ("#4a5056", .60, .0, {}),
}
FEATURE = dict(body="Paint", stand_slot="Paint", lid="Paint", edge_bands="Paint edge bands", rim_band="Paint edge bands",
    panel_seams="Panel seams", intakes="Intake", cabin_tub="Cabin tub", fan_well="Fan well", glow_strips="Formation lights",
    red_lamp="Nav light red", green_lamp="Nav light green", small_windows="Small windows", vent_grilles="Vent grilles",
    glass="Canopy glass", bow_frame="Canopy frame", cabin="Cabin", blank_screen="Blank screen", suit="Flight suit",
    helmet="Helmet", visor="Visor", facets="Sensor window", skirt="Nozzle", disc="Lift fan", wire="Steel",
    base="Stand", base_edge="Stand", blade="Stand", tongue="Stand", words="Stand text")

def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    hexa, rough, metal, extra = MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = lin(hexa)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexa); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if "emit" in extra:
        b.inputs["Emission Color"].default_value = lin(hexa); b.inputs["Emission Strength"].default_value = extra["emit"]
    if extra.get("glass"):
        b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.12
    return m

# ---------------------------------------------------------------- meshes
d = json.load(open(SRC))
def arrays(b):
    """welded vertices, triangles, a normal for each corner and a material for each triangle"""
    s = d["shapes"][b["shape"]]
    P = np.frombuffer(base64.b64decode(s["positions"]), np.float32).reshape(-1, 3).astype(float)
    N = np.frombuffer(base64.b64decode(s["normals"]), np.float32).reshape(-1, 3).astype(float)
    n = sum(f["count"] for f in s["faces"]) * 3; raw = base64.b64decode(s["indices"])
    I = np.frombuffer(raw, np.uint32 if len(raw) // n == 4 else np.uint16).astype(np.int64)
    M = np.array(b["matrix"], float).reshape(4, 4).T; P = P @ M[:3, :3].T + M[:3, 3]; N = N @ M[:3, :3].T
    tris, names = [], []
    for f, g in zip(s["faces"], b["faces"]):
        tris.append(I[f["first"] * 3:(f["first"] + f["count"]) * 3].reshape(-1, 3)); names += [g["features"][0]] * f["count"]
    T = np.concatenate(tris); names = np.array(names)
    _, first, inv = np.unique(np.round(P, 4), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
    W = inv[T]; ok = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2])
    W, CN, names = W[ok], N[T][ok], names[ok]
    k = np.sort(W, 1); _, once, times = np.unique(k, axis=0, return_index=True, return_counts=True)      # two faces on the same three points: a fold of no thickness
    once = np.sort(once[times == 1]); print(b["id"], "dropped", len(W) - len(once), "folded faces")
    return P[first], W[once], CN[once], names[once]

def close_slot(P, T, CN, F):
    """the slot for the stand would show from below in flight: close it with the skin's own normals"""
    keep = F != "stand_slot"; T, CN, F = T[keep], CN[keep], F[keep]
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); have = {tuple(x) for x in e}
    nxt = {b: a for a, b in have if (b, a) not in have}        # reversed, so the cap winds the right way
    acc = np.zeros_like(P); np.add.at(acc, T.reshape(-1), CN.reshape(-1, 3))
    loops = 0
    while nxt:
        a0, _ = next(iter(nxt.items())); loop = [a0]
        while True:
            b = nxt.pop(loop[-1], None)
            if b is None or b == a0: break
            loop.append(b)
        if len(loop) < 3: continue
        loops += 1; c = len(P); P = np.vstack([P, P[loop].mean(0)]); acc = np.vstack([acc, acc[loop].sum(0)])
        # the slot's walls bend the edge normals, so take the cap's direction from its flat area
        q = np.array([[loop[i], loop[(i + 1) % len(loop)], c] for i in range(len(loop))])
        nn = np.cross(P[q[:, 1]] - P[q[:, 0]], P[q[:, 2]] - P[q[:, 0]]).sum(0); nn /= np.linalg.norm(nn)
        T = np.vstack([T, q]); CN = np.concatenate([CN, np.tile(nn, (len(q), 3, 1))]); F = np.concatenate([F, ["body"] * len(q)])
        print("closed a loop of", len(loop), "edges, facing", nn.round(2))
    return P, T, CN, F

def build(name, P, T, CN, F, coll, origin=(0, 0, 0)):
    me = bpy.data.meshes.new(name); used = []
    for f in F:
        k = FEATURE[f]
        if k not in used: used.append(k)
    me.from_pydata((P * S).tolist(), [], T.tolist()); 
    for k in used: me.materials.append(material(k))
    me.polygons.foreach_set("material_index", np.array([used.index(FEATURE[f]) for f in F], np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    CN = CN / np.maximum(np.linalg.norm(CN, axis=2, keepdims=True), 1e-9)
    assert len(me.polygons) == len(F)
    me.normals_split_custom_set(CN.reshape(-1, 3).tolist()); me.update()
    o = bpy.data.objects.new(name, me); o.location = Vector(origin) * S; coll.objects.link(o)
    print(f"{name:20s} {len(me.polygons):7d} faces  {len(used)} materials  size", [round(x, 2) for x in o.dimensions])
    return o

craft = bpy.data.collections.new("F-35B"); stand_c = bpy.data.collections.new("Stand (hidden)"); stage = bpy.data.collections.new("Stage")
for c in (craft, stand_c, stage): scene.collection.children.link(c)
root = bpy.data.objects.new("F35B_Control", None); root.empty_display_type = "CIRCLE"; root.empty_display_size = 9; root.rotation_euler.x = 0
craft.objects.link(root)

NAMES = {"airframe": "F35B_Airframe", "canopy": "F35B_Canopy", "cockpit": "F35B_Cockpit", "sensor_window": "F35B_SensorWindow",
         "nozzle": "F35B_Nozzle", "lift_fan": "F35B_LiftFan", "fan_door": "F35B_FanDoor", "hinge_pin": "F35B_HingePin", "stand": "Stand"}
obj = {}
c, s = math.cos(POSED), math.sin(POSED); SHUT = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])      # turns the posed door back to shut
for b in d["bodies"]:
    k = b["id"].split("#")[1]; P, T, CN, F = arrays(b); org = np.zeros(3)
    if k == "airframe": P, T, CN, F = close_slot(P, T, CN, F)
    if k in ("fan_door", "hinge_pin"):
        P = (P - HINGE) @ SHUT.T; CN = CN @ SHUT.T; org = HINGE - [0, 0, Z0]
    else: P = P - [0, 0, Z0]
    o = obj[k] = build(NAMES[k], P, T, CN, F, stand_c if k == "stand" else craft, org); o.parent = root
pin = obj["hinge_pin"]; pin.parent = obj["fan_door"]; pin.location = (0, 0, 0)

# one slider on the control object turns the door
root["fan_door_deg"] = 0.0
root.id_properties_ui("fan_door_deg").update(min=0.0, max=100.0, soft_min=0.0, soft_max=100.0, description="Lift-fan door: 0 shut, 68 as in hover photos")
dr = obj["fan_door"].driver_add("rotation_euler", 0).driver; dr.type = "SCRIPTED"
v = dr.variables.new(); v.name = "deg"; v.targets[0].id = root; v.targets[0].data_path = '["fan_door_deg"]'; dr.expression = "-deg*0.0174533"

# ---------------------------------------------------------------- plain copy for other programs
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
for o in craft.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "f35b.glb"), export_format="GLB", use_selection=True, export_animations=False, export_yup=True)

# ---------------------------------------------------------------- finer shaders, Blender only
def paint_wear(m, streak, spread, bump):
    """slight mottling, airflow streaks and a soft bump, so the skin does not look like plastic"""
    t = m.node_tree; n, l = t.nodes, t.links; b = n["Principled BSDF"]; col = tuple(b.inputs["Base Color"].default_value); r = b.inputs["Roughness"].default_value
    co = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.2, .35, 3.2); l.new(co.outputs["Object"], mp.inputs[0])
    a = n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 1.3; a.inputs["Detail"].default_value = 6; l.new(co.outputs["Object"], a.inputs["Vector"])
    k = n.new("ShaderNodeTexNoise"); k.inputs["Scale"].default_value = 2.2; k.inputs["Detail"].default_value = 5; l.new(mp.outputs[0], k.inputs["Vector"])
    ad = n.new("ShaderNodeMix"); ad.data_type = "FLOAT"; ad.inputs[0].default_value = streak; l.new(a.outputs[0], ad.inputs[2]); l.new(k.outputs[0], ad.inputs[3])
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .32; cr.color_ramp.elements[1].position = .68
    cr.color_ramp.elements[0].color = tuple(x * (1 - spread) for x in col[:3]) + (1,); cr.color_ramp.elements[1].color = tuple(min(1, x * (1 + spread)) for x in col[:3]) + (1,)
    l.new(ad.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], b.inputs["Base Color"])
    mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = r + .09; mr.inputs["To Max"].default_value = r - .07
    l.new(ad.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    f = n.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 60; f.inputs["Detail"].default_value = 3; l.new(co.outputs["Object"], f.inputs["Vector"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .004; l.new(f.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
paint_wear(bpy.data.materials["Paint"], .55, .16, .12); paint_wear(bpy.data.materials["Paint edge bands"], .5, .10, .10); paint_wear(bpy.data.materials["Nozzle"], .7, .35, .15)

g = bpy.data.materials["Canopy glass"]; t = g.node_tree; b = t.nodes["Principled BSDF"]; out = t.nodes["Material Output"]     # let light into the cabin
lp = t.nodes.new("ShaderNodeLightPath"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = lin("#f5eedf"); mx = t.nodes.new("ShaderNodeMixShader")
t.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs[0])
g.use_raytrace_refraction = True

# ---------------------------------------------------------------- sky: real sun and sky above, cloud deck below
SUN = (math.radians(38), math.radians(215))
w = bpy.data.worlds.new("Sky above clouds"); scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]; bg.inputs[1].default_value = .16
sky = n.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_disc = False; sky.sun_elevation, sky.sun_rotation = SUN; sky.altitude = 3000; sky.air_density = 1.0; sky.dust_density = .6
geo = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Generated"], sep.inputs[0])
def math_node(op, a, b=None, clamp=False):
    m = n.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: l.new(x, m.inputs[i])
    return m.outputs[0]
down = math_node("MAXIMUM", math_node("MULTIPLY", sep.outputs[2], -1), .02)
cx = n.new("ShaderNodeCombineXYZ"); l.new(math_node("DIVIDE", sep.outputs[0], down), cx.inputs[0]); l.new(math_node("DIVIDE", sep.outputs[1], down), cx.inputs[1])
cl = n.new("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 2.1; cl.inputs["Detail"].default_value = 12; cl.inputs["Roughness"].default_value = .62; cl.inputs["Distortion"].default_value = 0; l.new(cx.outputs[0], cl.inputs["Vector"])
cr = n.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = .43; e[0].color = (.55, 1.05, 1.9, 1); e[1].position = .60; e[1].color = (4.6, 4.75, 5.0, 1); l.new(cl.outputs[0], cr.inputs[0])
hz = n.new("ShaderNodeMix"); hz.data_type = "RGBA"; l.new(math_node("MULTIPLY", down, 3.2, True), hz.inputs[0]); hz.inputs[6].default_value = (3.6, 4.2, 5.0, 1); l.new(cr.outputs[0], hz.inputs[7])     # haze towards the horizon
mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; l.new(math_node("ADD", math_node("MULTIPLY", sep.outputs[2], 14), .5, True), mix.inputs[0]); l.new(hz.outputs[2], mix.inputs[6]); l.new(sky.outputs[0], mix.inputs[7]); l.new(mix.outputs[2], bg.inputs[0])

st = bpy.data.worlds.new("Studio grey"); st.use_nodes = True; st.use_fake_user = True; st.node_tree.nodes["Background"].inputs[0].default_value = (.52, .56, .60, 1); st.node_tree.nodes["Background"].inputs[1].default_value = .9

sl = bpy.data.lights.new("Sun", "SUN"); sl.energy = 4.6; sl.angle = math.radians(.6); sl.color = (1, .95, .87); so = bpy.data.objects.new("Sun", sl); stage.objects.link(so)
az = SUN[1]; toward = Vector((math.sin(az) * math.cos(SUN[0]), math.cos(az) * math.cos(SUN[0]), math.sin(SUN[0]))); so.rotation_euler = toward.to_track_quat("Z", "Y").to_euler(); so.location = toward * 30

# ---------------------------------------------------------------- cameras
aim = bpy.data.objects.new("Camera_Target", None); aim.location = (0, -.2, .1); aim.empty_display_size = .6; stage.objects.link(aim)
def camera(name, at, lens, target=aim, parent=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 2000; o = bpy.data.objects.new(name, cd); o.location = at; o.parent = parent; stage.objects.link(o)
    q = o.constraints.new("TRACK_TO"); q.target = target; q.track_axis = "TRACK_NEGATIVE_Z"; q.up_axis = "UP_Y"; return o
orbit = bpy.data.objects.new("Camera_Orbit", None); orbit.empty_display_size = 1; stage.objects.link(orbit)
cam = camera("Cam_Turntable", (-13.5, -20.5, 6.2), 50, parent=orbit)
close_t = bpy.data.objects.new("Closeup_Target", None); close_t.location = (0, -3.7, .75); close_t.empty_display_size = .3; stage.objects.link(close_t)
camera("Cam_Closeup", (-6.2, -9.6, 3.6), 60, close_t); camera("Cam_Below", (-12, -15, -9.5), 45); camera("Cam_Rear", (12.5, 18.5, 7), 50)
scene.camera = cam

# ---------------------------------------------------------------- 10 second shot
scene.render.fps = 24; scene.frame_start = 1; scene.frame_end = 240
prefs = bpy.context.preferences.edit; prefs.keyframe_new_interpolation_type = "LINEAR"
for f, a in ((1, 0), (241, 360)): orbit.rotation_euler.z = math.radians(a); orbit.keyframe_insert("rotation_euler", index=2, frame=f)
prefs.keyframe_new_interpolation_type = "BEZIER"
for f, a in ((48, 0.0), (96, 68.0), (180, 68.0), (222, 0.0)): root["fan_door_deg"] = a; root.keyframe_insert('["fan_door_deg"]', frame=f)

stand_c.hide_render = True; bpy.context.view_layer.layer_collection.children[stand_c.name].hide_viewport = True
r = scene.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = 1920, 1080; r.film_transparent = False; r.filepath = "//render/f35b_"
scene.eevee.use_raytracing = True; scene.cycles.samples = 128; scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"

tx = bpy.data.texts.new("READ ME"); tx.write("""F-35B, real size: 1 Blender unit = 1 metre, nose towards -Y.

Lift-fan door: select F35B_Control, open Object Properties > Custom Properties, and set fan_door_deg (0 shut, 68 hover).
It is animated. To set it by hand, right-click the slider and choose Clear Keyframes.

Move or fly the aircraft with F35B_Control: everything follows it.

Shot: 240 frames at 24 fps. The turntable is Camera_Orbit. Other cameras: Cam_Closeup, Cam_Below, Cam_Rear.
Background: World Properties, choose "Sky above clouds" or "Studio grey".
Renderer: Cycles, the one this file was checked with. For speed, switch to EEVEE in Render Properties.
Display stand: tick the collection "Stand (hidden)".

Display model only: no weapons or markings, and the engine, fan and sensors are plain shapes.
""")
bpy.context.preferences.filepaths.save_version = 0
scene.frame_set(1); bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = root
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "f35b.blend"), compress=True)
print("saved", os.path.getsize(os.path.join(OUT, "f35b.blend")) // 1024, "KB blend,", os.path.getsize(os.path.join(OUT, "f35b.glb")) // 1024, "KB glb")
