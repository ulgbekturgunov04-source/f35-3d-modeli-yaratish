"""Writes f35b.json for the zoom page: a light copy of ../blender/f35b.glb without the folded landing gear.
usage: python make_mesh.py        (needs bpy 4.5 and numpy)
Each part is a colour, int16 positions (metres * 4000, y up, nose towards +z), int8 normals and uint32 triangles, in base64."""
import bpy, bmesh, os, json, base64, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(H, "..", "blender", "f35b.glb")); bpy.context.view_layer.update()
SKIP = ("NoseGear", "MainGear", "MainAxle", "Wheel", "GearBays", "HingePin"); RATIO = {"F35B_Airframe": .5, "F35B_Canopy": .4, "F35B_NoseDoor": .3, "F35B_MainDoor": .3, "F35B_FanDoor": .5, "F35B_LiftFan": .3}
b64 = lambda a: base64.b64encode(a.tobytes()).decode(); groups = {}; hexa = lambda c: "#" + "".join("%02x" % round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)) for x in c[:3])
for o in [o for o in bpy.data.objects if o.type == "MESH" and not any(s in o.name for s in SKIP)]:
    r = next((v for k, v in RATIO.items() if o.name.startswith(k)), 1)
    inside = {k for k, s in enumerate(o.material_slots) if s.material.name in ("Gear bay", "Door inside")}      # hidden while the doors are shut, and it would poke through a lighter skin
    if inside:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in inside], context="FACES"); bm.to_mesh(o.data); bm.free()
    if r < 1:
        w = o.modifiers.new("w", "WELD"); w.merge_threshold = 1e-5; m = o.modifiers.new("d", "DECIMATE"); m.ratio = r
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles); M = np.array(o.matrix_world)
    P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; T = np.empty(n * 3, int); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); mi = np.empty(n, int); me.loop_triangles.foreach_get("material_index", mi)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); un = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); inc = [[] for _ in P]
    for f, t in enumerate(T):
        for v in t: inc[v].append(f)
    CN = np.empty((n, 3, 3))
    for f, t in enumerate(T):
        for c, v in enumerate(t): i = inc[v]; g = (un[i] @ un[f]) > .8; CN[f, c] = fn[i][g].sum(0)
    CN /= np.maximum(np.linalg.norm(CN, axis=2, keepdims=True), 1e-12)
    for k, s in enumerate(o.material_slots):
        q = mi == k
        if q.any():
            bs = s.material.node_tree.nodes["Principled BSDF"]; key = (hexa(bs.inputs["Base Color"].default_value), "glass" in s.material.name); groups.setdefault(key, []).append((P[T[q]].reshape(-1, 3), CN[q].reshape(-1, 3)))
out = []; total = 0
for (col, glass), L in groups.items():
    p = np.concatenate([a for a, _ in L])[:, [0, 2, 1]] * [1, 1, -1]; nn = np.concatenate([b for _, b in L])[:, [0, 2, 1]] * [1, 1, -1]
    A = np.concatenate([np.round(p * 4000), np.round(nn * 40)], 1).astype(np.int32); U, inv = np.unique(A, axis=0, return_inverse=True); I = inv.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; total += len(I)
    out.append(dict(color=col, glass=glass, p=b64(U[:, :3].astype(np.int16)), n=b64((U[:, 3:] * 3).astype(np.int8)), i=b64(I.astype(np.uint32))))
json.dump(out, open(os.path.join(H, "f35b.json"), "w"), separators=(",", ":")); print("DONE", total, "triangles", len(out), "parts", os.path.getsize(os.path.join(H, "f35b.json")) // 1024, "KB")
