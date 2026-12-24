"""Builds f35b.blend and f35b.glb from the model's exported meshes.

usage: python make_blend.py built.json OUT_DIR      (needs bpy 4.5, numpy and manifold3d)
built.json is the 3D Builds command's `--built` export of ../out/project-gear, which
`F35_GEAR=1 python generator/export.py` writes: ../project with the seams of the landing-gear bays.
"""
import bpy, sys, os, json, base64, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "generator"))
import gear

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
    "Gear bay":         ("#8d8f86", .60, .0, {}),
    "Door inside":      ("#a9a48f", .55, .0, {}),
    "Gear white":       ("#c9cac5", .38, .0, {}),
    "Chrome":           ("#d9dcde", .10, 1., {}),
    "Hose":             ("#17181a", .55, .0, {}),
    "Brake":            ("#4a4744", .45, .8, {}),
    "Tyre":             ("#1a1b1c", .82, .0, {}),
    "Wheel hub":        ("#d5d6d2", .35, .1, {}),
    "Landing lamp body":("#8d9194", .30, .8, {}),
    "Landing light":    ("#fff4dc", .10, .0, {"emit": 5}),
    "Stand":            ("#d8d5cd", .50, .0, {}),
    "Stand text":       ("#4a5056", .60, .0, {}),
}
FEATURE = dict(body="Paint", stand_slot="Paint", lid="Paint", edge_bands="Paint edge bands", rim_band="Paint edge bands",
    panel_seams="Panel seams", intakes="Intake", cabin_tub="Cabin tub", fan_well="Fan well", glow_strips="Formation lights",
    red_lamp="Nav light red", green_lamp="Nav light green", small_windows="Small windows", vent_grilles="Vent grilles",
    glass="Canopy glass", bow_frame="Canopy frame", cabin="Cabin", blank_screen="Blank screen", suit="Flight suit",
    helmet="Helmet", visor="Visor", facets="Sensor window", skirt="Nozzle", disc="Lift fan", wire="Steel",
    **{k: k for k in ("Gear bay", "Door inside", "Gear white", "Chrome", "Hose", "Brake", "Tyre", "Wheel hub", "Landing lamp body", "Landing light")},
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

def creased(P, T, angle=34):
    """a normal for each corner: smooth over gentle curves, sharp over edges"""
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); un = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    v = T.reshape(-1); o = np.argsort(v, kind="stable"); vs = v[o]; start = np.flatnonzero(np.r_[True, vs[1:] != vs[:-1]]); cnt = np.diff(np.r_[start, len(vs)])
    c = np.repeat(cnt, cnt); a = np.repeat(np.arange(len(vs)), c); b = np.arange(len(a)) - np.repeat(np.r_[0, np.cumsum(c)[:-1]], c) + np.repeat(np.repeat(start, cnt), c)
    fa, fb = o[a] // 3, o[b] // 3; ok = (un[fa] * un[fb]).sum(1) > math.cos(math.radians(angle)); out = np.zeros((len(v), 3)); np.add.at(out, o[a[ok]], n[fb[ok]])
    return out.reshape(-1, 3, 3)

def mesh(name, P, T, CN, F):
    me = bpy.data.meshes.new(name); used = []
    for f in F:
        k = FEATURE[f]
        if k not in used: used.append(k)
    me.from_pydata((P * S).tolist(), [], T.tolist())
    for k in used: me.materials.append(material(k))
    me.polygons.foreach_set("material_index", np.array([used.index(FEATURE[f]) for f in F], np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    CN = CN / np.maximum(np.linalg.norm(CN, axis=2, keepdims=True), 1e-9)
    assert len(me.polygons) == len(F)
    me.normals_split_custom_set(CN.reshape(-1, 3).tolist()); me.update()
    print(f"{name:20s} {len(me.polygons):7d} faces  {len(used)} materials"); return me

NAMES = {"airframe": "F35B_Airframe", "canopy": "F35B_Canopy", "cockpit": "F35B_Cockpit", "sensor_window": "F35B_SensorWindow",
         "nozzle": "F35B_Nozzle", "lift_fan": "F35B_LiftFan", "fan_door": "F35B_FanDoor", "hinge_pin": "F35B_HingePin", "stand": "Stand"}
c, s = math.cos(POSED), math.sin(POSED); SHUT = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])      # turns the posed door back to shut
fixed, joints = {}, []
def gather(parts, names):
    """one mesh's arrays from a joint's solids"""
    A = []
    for k, v in parts.items():
        for m in (v if isinstance(v, list) else [v]):
            P, T, CN, F = gear.faces(m, names if k == "skin" else {}, "Door inside" if k == "skin" else k); bad = (np.linalg.norm(CN, axis=2) < .5).any(1)
            if bad.any(): CN[bad] = creased(P, T[bad])
            A.append((P, T, CN, F))
    off = np.cumsum([0] + [len(a[0]) for a in A]); return np.vstack([a[0] for a in A]), np.vstack([a[1] + o for a, o in zip(A, off)]), np.concatenate([a[2] for a in A]), np.concatenate([a[3] for a in A])
FLIP = np.diag([-1., 1, 1])
for b in d["bodies"]:
    k = b["id"].split("#")[1]; P, T, CN, F = arrays(b)
    if k in ("fan_door", "hinge_pin"): P = (P - HINGE) @ SHUT.T; CN = CN @ SHUT.T
    else: P = P - [0, 0, Z0]
    if k == "airframe":
        P, T, CN, F = close_slot(P, T, CN, F); body, names, lining, doors = gear.bays_and_doors(P, T, CN, F)
        P, T, CN, F = gather({"Gear bay": []} | {"skin": body}, names); F[F == "Door inside"] = "Gear bay"
        fixed["bays"] = mesh("F35B_GearBays", *gather({"Gear bay": lining}, {}))
        for j in gear.nose_gear() + gear.main_gear() + list(doors.values()):
            sided = "Nose" not in j.name or j.role == "door"
            for side in ((1, -1) if sided else (1,)):
                P2, T2, N2, F2 = gather(j.parts, names); R, piv = j.R, j.pivot.copy()
                if side < 0: P2, N2, T2, N2 = P2 * [-1, 1, 1], N2 * [-1, 1, 1], T2[:, ::-1], (N2 * [-1, 1, 1])[:, ::-1]; piv[0] *= -1; R = None if R is None else FLIP @ R @ FLIP
                ax, an = gear.axis_angle(R) if R is not None else (np.array([1., 0, 0]), 0); Q = gear.to_axis(ax)[:, [2, 0, 1]]; tag = ("_L" if side > 0 else "_R") if sided else ""
                joints.append(dict(name=j.name + tag, parent=j.parent and j.parent + tag, role=j.role, angle=an, Q=Q, pivot=piv, mesh=mesh(j.name + tag, (P2 - piv) @ Q, T2, N2 @ Q, F2)))
    fixed[k] = mesh(NAMES[k], P, T, CN, F)

def frame(Q, p): m = Matrix(np.asarray(Q).tolist()).to_4x4(); m.translation = Vector(p) * S; return m
def drive(o, root, expr, **props):
    dr = o.driver_add("rotation_euler", 0).driver; dr.type = "SCRIPTED"
    for n, path in props.items(): v = dr.variables.new(); v.name = n; v.targets[0].id = root; v.targets[0].data_path = f'["{path}"]'
    dr.expression = expr
DOORS, LEGS = "min(1,max(0,g/0.35))", "(1-min(1,max(0,(g-0.3)/0.7)))"           # doors open first, then the legs come down
def aircraft(coll, pre=""):
    """the whole aircraft with its sliders; both scenes share the meshes"""
    root = bpy.data.objects.new(pre + "F35B_Control", None); root.empty_display_type = "CIRCLE"; root.empty_display_size = 9; coll.objects.link(root)
    for k, v, hi, soft, tip in (("gear_down", 0.0, 1.0, 1.0, "Landing gear: 0 folded with the doors shut, 1 down"), ("fan_door_deg", 0.0, 100.0, 100.0, "Lift-fan door: 0 shut, 68 as in hover photos"), ("wheel_turn_deg", 0.0, 1e6, 3600.0, "Turns all three wheels, for taxiing")):
        root[k] = v; root.id_properties_ui(k).update(min=0.0 if k != "wheel_turn_deg" else -1e6, max=hi, soft_min=0.0, soft_max=soft, description=tip)
    def add(me, parent, m=None):
        o = bpy.data.objects.new(pre + me.name, me); o.parent = parent; coll.objects.link(o)
        if m is not None: o.matrix_local = m
        return o
    for k, me in fixed.items():
        if k not in ("stand", "fan_door", "hinge_pin"): add(me, root)
    fd = add(fixed["fan_door"], root); fd.location = Vector(HINGE - [0, 0, Z0]) * S; add(fixed["hinge_pin"], fd); drive(fd, root, "-deg*0.0174533", deg="fan_door_deg")
    made = {}
    for j in joints:
        M0 = frame(j["Q"], j["pivot"]); par = made.get(j["parent"]); e = bpy.data.objects.new(pre + j["name"] + "_Axis", None); e.empty_display_size = .12; e.parent = par[0] if par else root; coll.objects.link(e)
        e.matrix_local = par[1].inverted() @ M0 if par else M0; o = add(j["mesh"], e); made[j["name"]] = (o, M0)
        if j["role"] == "wheel": drive(o, root, "deg*0.0174533", deg="wheel_turn_deg")
        else: drive(o, root, f"{j['angle']:.6f}*{DOORS if j['role'] == 'door' else LEGS}", g="gear_down")
    return root

craft = bpy.data.collections.new("F-35B"); stand_c = bpy.data.collections.new("Stand (hidden)"); stage = bpy.data.collections.new("Stage")
for q in (craft, stand_c, stage): scene.collection.children.link(q)
root = aircraft(craft); so_ = bpy.data.objects.new("Stand", fixed["stand"]); so_.parent = root; stand_c.objects.link(so_)

# ---------------------------------------------------------------- plain copies for other programs
bpy.ops.object.select_all(action="DESELECT")
for o in craft.objects: o.select_set(True)
for g, f in ((0.0, "f35b.glb"), (1.0, "f35b_gear_down.glb")):
    root["gear_down"] = g; root.update_tag(); bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f), export_format="GLB", use_selection=True, export_animations=False, export_yup=True)
root["gear_down"] = 0.0; root.update_tag()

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
paint_wear(bpy.data.materials["Paint"], .55, .16, .12); paint_wear(bpy.data.materials["Paint edge bands"], .5, .10, .10); paint_wear(bpy.data.materials["Nozzle"], .7, .35, .15); paint_wear(bpy.data.materials["Tyre"], .3, .25, .3)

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
for k, keys in (("fan_door_deg", ((40, 0.0), (84, 68.0), (180, 68.0), (224, 0.0))), ("gear_down", ((56, 0.0), (120, 1.0), (152, 1.0), (212, 0.0)))):
    for f, a in keys: root[k] = a; root.keyframe_insert(f'["{k}"]', frame=f)

stand_c.hide_render = True; bpy.context.view_layer.layer_collection.children[stand_c.name].hide_viewport = True

# ---------------------------------------------------------------- second scene: parked on a runway
scene.name = "Flight"; run = bpy.data.scenes.new("Runway"); run.unit_settings.system = "METRIC"; gz = gear.GROUND * S
rc, gr, rs = (bpy.data.collections.new(x) for x in ("F-35B on runway", "Runway ground", "Runway stage"))
for q in (rc, gr, rs): run.collection.children.link(q)
rroot = aircraft(rc, "RW_"); rroot["gear_down"] = 1.0
def ground_mat(name, a, b, scale, rough, bump):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; bs = n["Principled BSDF"]; bs.inputs["Roughness"].default_value = rough
    co = n.new("ShaderNodeTexCoord"); x = n.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = 8; l.new(co.outputs["Object"], x.inputs["Vector"])
    big = n.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = scale * .012; big.inputs["Detail"].default_value = 5; l.new(co.outputs["Object"], big.inputs["Vector"])
    k = n.new("ShaderNodeMix"); k.data_type = "FLOAT"; k.inputs[0].default_value = .55; l.new(x.outputs[0], k.inputs[2]); l.new(big.outputs[0], k.inputs[3])
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .36; cr.color_ramp.elements[1].position = .64; cr.color_ramp.elements[0].color = lin(a); cr.color_ramp.elements[1].color = lin(b); l.new(k.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], bs.inputs["Base Color"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .01; l.new(x.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], bs.inputs["Normal"]); return m
asphalt, grass, line = ground_mat("Asphalt", "#4b4c4d", "#6a6a68", 24, .88, .5), ground_mat("Dry grass", "#5c6140", "#7d7a52", 3, .95, .3), ground_mat("Runway paint", "#bdbdb8", "#d8d8d2", 9, .7, .3)
def flat(name, rects, z, mat):
    v, f = [], []
    for x0, x1, y0, y1 in rects: f.append(tuple(range(len(v), len(v) + 4))); v += [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat); o = bpy.data.objects.new(name, me); gr.objects.link(o)
flat("Grass", [(-6000, 6000, -6000, 6000)], gz - .06, grass); flat("Runway_Asphalt", [(-23, 23, -1500, 1500)], gz, asphalt)
flat("Runway_Lines", [(-.45, .45, y, y + 30) for y in range(-1480, 1470, 50)] + [(s * 21.2 - .45, s * 21.2 + .45, -1500, 1500) for s in (1, -1)], gz + .004, line)
cw = bpy.data.worlds.new("Clear sky"); cw.use_nodes = True; run.world = cw; cn = cw.node_tree.nodes; cs_ = cn.new("ShaderNodeTexSky"); cs_.sky_type = "NISHITA"; cs_.sun_disc = False; cs_.sun_elevation, cs_.sun_rotation = math.radians(30), math.radians(215); cs_.dust_density = 1.6
cw.node_tree.links.new(cs_.outputs[0], cn["Background"].inputs[0]); cn["Background"].inputs[1].default_value = .16
rl = bpy.data.objects.new("RW_Sun", sl); az, el = math.radians(215), math.radians(30); rl.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat("Z", "Y").to_euler(); rl.location = (0, 0, 30); rs.objects.link(rl)
stage = rs                                                                 # camera() links into the current stage
ra = bpy.data.objects.new("RW_Camera_Target", None); ra.location = (0, -.4, -.35); ra.empty_display_size = .6; rs.objects.link(ra)
rg = bpy.data.objects.new("RW_Gear_Target", None); rg.location = (.4, -1.2, -1.15); rg.empty_display_size = .3; rs.objects.link(rg)
ro = bpy.data.objects.new("RW_Camera_Orbit", None); ro.empty_display_size = 1; rs.objects.link(ro)
rcam = camera("Cam_Runway", (-12.5, -19.5, .35), 45, ra, ro); camera("Cam_Gear", (-6.4, -8.6, -1.05), 38, rg)
prefs.keyframe_new_interpolation_type = "LINEAR"
for f, a in ((1, -12), (240, 14)): ro.rotation_euler.z = math.radians(a); ro.keyframe_insert("rotation_euler", index=2, frame=f)
prefs.keyframe_new_interpolation_type = "BEZIER"; run.camera = rcam

for q in (scene, run):
    r = q.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = 1920, 1080; r.film_transparent = False; r.filepath = "//render/" + q.name.lower() + "_"; r.fps = 24; q.frame_start, q.frame_end = 1, 240
    q.eevee.use_raytracing = True; q.cycles.samples = 128; q.cycles.use_denoising = True; q.view_settings.view_transform = "AgX"; q.view_settings.look = "AgX - Medium High Contrast"

tx = bpy.data.texts.new("READ ME"); tx.write("""F-35B, real size: 1 Blender unit = 1 metre, nose towards -Y.

Two scenes, picked at the top right of the window:
  Runway  parked, gear down, on a runway
  Flight  above clouds, with the fan door and the gear working

Sliders: select F35B_Control (RW_F35B_Control in Runway), then Object Properties > Custom Properties.
  gear_down       0 folded, 1 down. The bay doors open and shut by themselves.
  fan_door_deg    lift-fan door: 0 shut, 68 hover
  wheel_turn_deg  turns the wheels. One turn of the main wheels rolls 2.65 m.
In Flight the first two are animated. To set them by hand, right-click a slider and choose Clear Keyframes.

Move or fly the aircraft with the control object: everything follows it.

Shots: 240 frames at 24 fps in each scene. Flight cameras: Cam_Turntable, Cam_Closeup, Cam_Below, Cam_Rear. Runway cameras: Cam_Runway, Cam_Gear.
Flight background: World Properties, choose "Sky above clouds" or "Studio grey".
Renderer: Cycles, the one this file was checked with. For speed, switch to EEVEE in Render Properties.
Display stand: in Flight, tick the collection "Stand (hidden)".

Display model only: no weapons or markings, and the engine, fan and sensors are plain shapes.
""")
bpy.context.preferences.filepaths.save_version = 0
scene.frame_set(1); run.frame_set(1); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = root
bpy.context.window.scene = run
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "f35b.blend"), compress=True)
for f in ("f35b.blend", "f35b.glb", "f35b_gear_down.glb"): print("saved", f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
