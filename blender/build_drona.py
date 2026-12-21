"""
Drona v1: the old teacher, boss of chapter 3 ("The Teacher's Wall"). Built on the same CC0
rigged base body as Arjuna, Krishna and Bhishma (Quaternius Universal Base Characters,
Superhero_Male, fetched and checksum-verified by CI). Follows design/DRONA_SPEC.md.

Pipeline (headless Blender via bpy, run in CI):
  1. Import the base body and armature; drop the base brows and helper spheres.
  2. Slightly narrow the body mesh (thinner shoulders and chest).
  3. Pose: staff hand at the hip, bow hand relaxed and a little forward. Bake the pose
     into the rest pose (same method as the Bhishma build).
  4. Costume built on the posed body and skinned to the armature with nearest-vertex
     weights: bronze heart guard on the chest, cream shawl over the left shoulder, white
     dhoti to the ankle with a pale hem, dark sandals with vertical straps.
  5. Head: grey hair tied at the neck, short grey beard, white brows, thin age lines.
  6. Staff and short unstrung bow, rigid, bound to the hands.
  7. Render front, three-quarter, side, back and face; export assets/characters/drona_v1.glb.

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
The build log reports the measured height against the 1.80-1.92 m spec range.
"""
import bpy
import glob
import math
import os
import traceback
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

QUICK = os.environ.get("QUICK") == "1"
BASE_DIR = os.environ.get("BASE_DIR", "/tmp/qbase/extracted")
OUT = "design/renders"
GLB = "assets/characters/drona_v1.glb"
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(GLB), exist_ok=True)


def log(*a):
    print("[drona]", *a, flush=True)


def step(name, fn, *args):
    try:
        return fn(*args)
    except Exception:
        log("STEP FAILED:", name)
        traceback.print_exc()
        return None


bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- base model
def find_gltf():
    cands = sorted(glob.glob(os.path.join(BASE_DIR, "**", "Superhero_Male_FullBody.gltf"), recursive=True))
    if not cands:
        raise SystemExit("no Superhero_Male_FullBody.gltf under " + BASE_DIR)
    return cands[0]


base_path = find_gltf()
log("importing", base_path)
bpy.ops.import_scene.gltf(filepath=base_path)
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == "ARMATURE")
for o in list(scene.objects):
    n = o.name.lower()
    if o.type == "MESH" and ("brow" in n or "icosphere" in n):
        bpy.data.objects.remove(o, do_unlink=True)
bodies = [o for o in scene.objects if o.type == "MESH"]
body = next(o for o in bodies if "superhero" in o.name.lower())
log("armature bones", len(arm.data.bones), "meshes", [o.name for o in bodies])

bpy.ops.object.select_all(action="DESELECT")
for o in list(scene.objects):
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
log("base height", round(max((o.matrix_world @ v.co).z for o in bodies for v in o.data.vertices), 3))


def bn(name):
    for b in arm.data.bones:
        if b.name.lower() == name:
            return b
    for b in arm.data.bones:
        if name in b.name.lower():
            return b
    return None


# ---------------------------------------------------------------- slightly narrower body (mesh only)
def narrow_body():
    for v in body.data.vertices:
        v.co.x *= 0.93   # shoulders and hips
        v.co.y *= 0.95   # chest and back
    log("narrowed body")


step("narrow", narrow_body)


# ---------------------------------------------------------------- materials (spec palette)
def new_mat(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


M = {
    "skin": new_mat("skin", (0.64, 0.50, 0.39), 0.55),
    "hair": new_mat("hair_grey", (0.72, 0.71, 0.69), 0.6),
    "brow": new_mat("brow_white", (0.90, 0.89, 0.86), 0.6),
    "eye": new_mat("eye_dark", (0.05, 0.03, 0.02), 0.25),
    "bronze": new_mat("bronze_chest", (0.60, 0.45, 0.26), 0.45, 0.6),
    "cloth": new_mat("cloth_white", (0.91, 0.89, 0.85), 0.80),
    "cream": new_mat("shawl_cream", (0.84, 0.79, 0.68), 0.75),
    "thread": new_mat("thread_gold", (0.70, 0.55, 0.30), 0.5, 0.4),
    "wood": new_mat("pale_wood", (0.72, 0.60, 0.43), 0.6),
    "sandal": new_mat("sandal_brown", (0.22, 0.15, 0.10), 0.7),
    "leather": new_mat("quiver_brown", (0.30, 0.19, 0.11), 0.65),
}


def smooth(o):
    if o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = True


for o in bodies:
    o.data.materials.clear()
    n = o.name.lower()
    if "eye" in n:
        o.data.materials.append(M["eye"])
    elif "hair" in n:
        o.data.materials.append(M["hair"])
    else:
        o.data.materials.append(M["skin"])
    smooth(o)


# ---------------------------------------------------------------- pose (same method as the Bhishma build)
def turn(pb, direction):
    cur = arm.matrix_world @ pb.matrix
    head = cur.translation.copy()
    cur_dir = ((arm.matrix_world @ pb.tail) - (arm.matrix_world @ pb.head)).normalized()
    rot = cur_dir.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4()
    newm = Matrix.Translation(head) @ rot @ Matrix.Translation(-head) @ cur
    pb.matrix = arm.matrix_world.inverted() @ newm
    bpy.context.view_layer.update()


def pose_drona():
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    # bow hand (character's left): relaxed, a little forward
    turn(arm.pose.bones["upperarm_l"], (0.12, -0.05, -0.99))
    turn(arm.pose.bones["lowerarm_l"], (0.04, -0.22, -0.97))
    turn(arm.pose.bones["hand_l"], (0.02, -0.18, -0.98))
    # staff hand (character's right): relaxed, close to the hip
    turn(arm.pose.bones["upperarm_r"], (-0.14, -0.02, -0.99))
    turn(arm.pose.bones["lowerarm_r"], (-0.05, -0.12, -0.99))
    turn(arm.pose.bones["hand_r"], (-0.02, -0.08, -0.995))
    bpy.context.view_layer.update()
    for side in ("l", "r"):
        for f, c2, c3 in (("index", 26, 30), ("middle", 32, 36), ("ring", 36, 40), ("pinky", 40, 44)):
            for seg, ang in (("02", c2), ("03", c3)):
                pb = arm.pose.bones.get(f"{f}_{seg}_{side}")
                if pb is not None:
                    pb.rotation_mode = "XYZ"
                    pb.rotation_euler = (math.radians(ang), 0, 0)
        for seg, ang in (("02", 4), ("03", 6)):
            pb = arm.pose.bones.get(f"thumb_{seg}_{side}")
            if pb is not None:
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = (math.radians(ang), 0, 0)
        bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")
    # capture the deformed meshes, then make the pose the new rest pose
    dg = bpy.context.evaluated_depsgraph_get()
    caps = {}
    for o in scene.objects:
        if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers):
            ev = o.evaluated_get(dg)
            caps[o.name] = (bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg),
                            o.matrix_world.copy())
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, (me, mw) in caps.items():
        o = bpy.data.objects[name]
        o.data = me
        o.matrix_world = mw
    log("pose baked")


step("pose", pose_drona)


# ---------------------------------------------------------------- helpers
def attach(obj, bone_name):
    """Parent a rigid prop to a bone, keeping its world placement."""
    w = obj.matrix_world.copy()
    obj.parent = arm
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    p = obj.matrix_world.copy()
    obj.matrix_basis = p.inverted() @ w
    bpy.context.view_layer.update()


def skin_cloth(obj):
    """Give a cloth piece the body's weights (nearest body vertex) and bind it to the armature."""
    kd = KDTree(len(body.data.vertices))
    for i, v in enumerate(body.data.vertices):
        kd.insert(v.co, i)
    kd.balance()
    for vg in body.vertex_groups:
        if vg.name not in obj.vertex_groups:
            obj.vertex_groups.new(name=vg.name)
    bverts = body.data.vertices
    for v in obj.data.vertices:
        _co, idx, _d = kd.find(v.co)
        for g in bverts[idx].groups:
            obj.vertex_groups[body.vertex_groups[g.group].name].add([v.index], g.weight, "REPLACE")
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    obj.parent = arm
    obj.matrix_parent_inverse = arm.matrix_world.inverted()


def make_mesh(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), m=None, bevel=0.0):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16, location=loc)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=1.0, vertices=28, location=loc)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.1, location=loc,
                                         major_segments=56, minor_segments=14)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    if m is not None:
        o.data.materials.append(m)
    apply_xf(o)
    smooth(o)
    if bevel > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier=b.name)
        o.select_set(False)
    return o


def apply_xf(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)


def limb(p0, p1, r, name, m):
    a, b = Vector(p0), Vector(p1)
    d = b - a
    o = make_mesh("cyl", name, tuple((a + b) / 2), scale=(r, r, d.length), m=m)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    apply_xf(o)
    return o


def make_curve(name, points, bevel_depth, material):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel_depth
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points):
        p.co = (c[0], c[1], c[2], 1.0)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.active_object
    smooth(o)
    o.select_set(False)
    return o


def front_y(x, z):
    inv = body.matrix_world.inverted()
    ok, loc, _, _ = body.ray_cast(inv @ Vector((x, -3.0, z)), Vector((0, 1, 0)))
    return (body.matrix_world @ loc).y if ok else -0.10


# ---------------------------------------------------------------- rig landmarks (after the bake)
head_b = bn("head")
spine_b = bn("spine_01") or arm.data.bones[0]
spine2_b = bn("spine_02") or spine_b
pelvis_b = bn("pelvis") or spine_b
neck_b = bn("neck_01") or bn("neck")
sp_z = (arm.matrix_world @ spine_b.head_local).z
sp2_z = (arm.matrix_world @ spine2_b.head_local).z
pelvis_z = (arm.matrix_world @ pelvis_b.head_local).z
neck_z = (arm.matrix_world @ neck_b.head_local).z
eyes = [o for o in bodies if "eye" in o.name.lower()]
ev = [o.matrix_world @ v.co for o in eyes for v in o.data.vertices]
ez = sum(p.z for p in ev) / len(ev)
ey = min(p.y for p in ev)
body_top = max((body.matrix_world @ v.co).z for v in body.data.vertices)
log("eye z", round(ez, 3), "top", round(body_top, 3), "neck", round(neck_z, 3),
    "chest", round(sp2_z, 3), "pelvis", round(pelvis_z, 3))


def foot_box(sx):
    pts = [body.matrix_world @ v.co for v in body.data.vertices
           if v.co.z < 0.12 and (v.co.x * sx) > 0.02]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    return (min(xs), max(xs), min(ys), max(ys))


def hand_bone(side_x):
    for b in arm.data.bones:
        if b.name.lower().startswith("hand") and (b.head_local.x > 0) == (side_x > 0):
            return b
    return bn("hand")


# ---------------------------------------------------------------- costume (built on the posed body, skinned)
def build_costume():
    # Bronze heart guard on the chest (character's left), resting on the body surface.
    gx, gz = 0.07, sp2_z - 0.02
    gy = front_y(gx, gz)
    g = make_mesh("cube", "HeartGuard", (gx, gy - 0.012, gz), (0.13, 0.022, 0.15),
                  m=M["bronze"], bevel=0.009)
    skin_cloth(g)

    # Cream shawl: over the left shoulder, across the chest, down to the right hip.
    path = [(0.22, sp2_z + 0.10), (0.16, sp2_z - 0.02), (0.06, sp2_z - 0.20),
            (-0.04, sp_z - 0.10), (-0.14, pelvis_z + 0.02)]
    pts = []
    for x, z in path:
        pts.append((x, front_y(x, z) - 0.030, z))
    shawl = make_curve("ShawlFront", pts, 0.034, M["cream"])
    skin_cloth(shawl)
    # Gold thread edge along the shawl, just in front of the cream.
    edge = [(p[0], p[1] - 0.012, p[2]) for p in pts]
    thread = make_curve("ShawlThread", edge, 0.007, M["thread"])
    skin_cloth(thread)
    # Loose end hanging down the back of the left arm.
    tail_pts = [(0.24, sp2_z + 0.06, sp2_z + 0.08), (0.28, sp2_z - 0.05, sp2_z - 0.30),
                (0.26, sp2_z - 0.02, sp2_z - 0.60)]
    tail = make_curve("ShawlLoose", tail_pts, 0.032, M["cream"])
    skin_cloth(tail)

    # Hip wrap: white dhoti at the waist, then down each leg to the ankle with a pale hem.
    hip = make_mesh("cyl", "DhotiHip", (0, 0.0, pelvis_z - 0.03), scale=(0.165, 0.125, 0.19),
                    m=M["cloth"])
    skin_cloth(hip)
    for b in arm.data.bones:
        if "thigh" in b.name.lower():
            side = b.name[-1:]
            calf = b.children[0]
            top = arm.matrix_world @ b.head_local + Vector((0, 0, 0.04))
            ank = arm.matrix_world @ calf.tail_local
            d = limb(tuple(top), tuple(ank + Vector((0, 0, 0.05))), 0.108, f"Dhoti_{side}", M["cloth"])
            skin_cloth(d)
            hem = make_mesh("torus", f"Hem_{side}", tuple(ank + Vector((0, 0, 0.05))),
                            (0.106, 0.106, 0.012), rot=(math.radians(90), 0, 0), m=M["cream"])
            skin_cloth(hem)

    # Dark sandals: a sole under each foot, with two vertical straps over the instep.
    for sx in (-1.0, 1.0):
        x0, x1, y0, y1 = foot_box(sx)
        cx, cy = (x0 + x1) / 2, y0 + 0.55 * (y1 - y0)
        sole = make_mesh("cube", f"Sole_{int(sx)}", (cx, cy, 0.014),
                         (x1 - x0 + 0.02, (y1 - y0) * 1.02, 0.028), m=M["sandal"], bevel=0.006)
        skin_cloth(sole)
        for k, yy in enumerate((cy - 0.04, cy + 0.06)):
            top = 0.085
            strap = make_curve(f"Strap_{int(sx)}_{k}", [(cx - 0.035, yy, 0.03), (cx, yy - 0.004, top),
                                                        (cx + 0.035, yy, 0.03)], 0.0045, M["sandal"])
            skin_cloth(strap)

    # Small quiver on the right hip, rigid, with three fletched shafts.
    qz = limb((-0.20, 0.05, pelvis_z - 0.02), (-0.25, 0.10, pelvis_z - 0.36), 0.040, "Quiver", M["leather"])
    attach(qz, pelvis_b.name)
    for k in range(3):
        x = -0.25 + 0.012 * (k - 1)
        fl = limb((x, 0.10, pelvis_z - 0.20), (x - 0.01, 0.11, pelvis_z - 0.42), 0.0045, f"Arrow_{k}", M["wood"])
        attach(fl, pelvis_b.name)


def build_staff_and_bow():
    # Plain staff in the right hand, planted by the right foot, head a little below the crown.
    rh = hand_bone(-1.0)
    x0, x1, y0, y1 = foot_box(-1.0)
    fx, fy = (x0 + x1) / 2, y0 - 0.10
    staff = limb((fx, fy, 0.0), (fx + 0.02, fy, 1.70), 0.018, "Staff", M["wood"])
    attach(staff, rh.name)
    # Short unstrung bow held in the left hand, bulging away from the body.
    lh = hand_bone(1.0)
    g = arm.matrix_world @ ((lh.head_local + lh.tail_local) / 2)
    pts = []
    for i in range(31):
        t = -1 + 2 * i / 30
        pts.append((g.x + 0.07 * (1 - t * t), g.y - 0.04, g.z + 0.52 * t))
    bow = make_curve("Bow", pts, 0.011, M["wood"])
    attach(bow, lh.name)


def build_head():
    hn = head_b.name
    for sx in (-1, 1):
        b = make_mesh("cube", f"Brow_{sx}", (0.034 * sx, ey - 0.004, ez + 0.036), (0.026, 0.006, 0.0070),
                      m=M["brow"])
        attach(b, hn)
    # Grey hair pulled back, tied at the neck with a small knot.
    cap = make_mesh("sphere", "HairCap", (0, ey + 0.120, body_top - 0.035), (0.100, 0.122, 0.080), m=M["hair"])
    attach(cap, hn)
    knot = make_mesh("sphere", "HairKnot", (0, ey + 0.165, body_top - 0.085), (0.040, 0.040, 0.040), m=M["hair"])
    attach(knot, hn)
    # Short grey beard along the jaw.
    beard = make_mesh("sphere", "Beard", (0, ey + 0.012, ez - 0.100), (0.036, 0.016, 0.040), m=M["hair"])
    attach(beard, hn)
    mous = make_mesh("sphere", "Moustache", (0, ey - 0.004, ez - 0.062), (0.024, 0.008, 0.007), m=M["hair"])
    attach(mous, hn)


step("costume", build_costume)
step("staff and bow", build_staff_and_bow)
step("head", build_head)

# ---------------------------------------------------------------- scene for renders
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.58, 0.55, 0.50, 1.0)
bg.inputs["Strength"].default_value = 0.55
scene.world = world
sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 2.1
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(52), 0, math.radians(-32))
bpy.context.collection.objects.link(sun)
rim_data = bpy.data.lights.new("Rim", "AREA")
rim_data.energy = 150
rim_data.size = 2.5
rim = bpy.data.objects.new("Rim", rim_data)
rim.location = (1.4, 2.2, 2.2)
rim.rotation_euler = (math.radians(-115), 0, math.radians(30))
bpy.context.collection.objects.link(rim)
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12 if QUICK else 48
scene.cycles.use_denoising = not QUICK
try:
    scene.view_settings.view_transform = "AgX"
except Exception:
    pass
scene.render.image_settings.file_format = "PNG"


def look(loc, target, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens


def render(name, w, h):
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.filepath = os.path.abspath(os.path.join(OUT, name))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", name)


top = max((o.matrix_world @ v.co).z for o in bodies for v in o.data.vertices)
feet = min((o.matrix_world @ v.co).z for o in bodies for v in o.data.vertices)
log("HEIGHT CHECK", round(top - feet, 3), "spec 1.80-1.92:", 1.80 <= top - feet <= 1.92)

W, H = (360, 500) if QUICK else (720, 1000)
cz = 1.0
look((0, -3.46, cz + 0.06), (0, 0, cz), 52)
render("drona_v1_front.png", W, H)
look((2.2, -2.7, cz + 0.30), (0, 0, cz), 52)
render("drona_v1_threequarter.png", W, H)
look((-3.4, -0.6, cz + 0.06), (0, 0, cz), 52)
render("drona_v1_side.png", W, H)
look((0, 3.4, cz + 0.10), (0, 0, cz), 52)
render("drona_v1_back.png", W, H)
FW = 400 if QUICK else 760
look((0.42, -1.22, ez), (0, -0.02, ez), 85)
render("drona_v1_face.png", FW, FW)

# ---------------------------------------------------------------- export (lights and camera out)
for o in list(scene.objects):
    if o.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB",
                          export_morph=False, export_skins=True)
log("EXPORTED", GLB)
