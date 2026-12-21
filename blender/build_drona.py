"""
Drona v1: the old teacher, boss of chapter 3 ("The Teacher's Wall"). Built on the same CC0
rigged base body as Arjuna, Krishna and Bhishma (Quaternius Universal Base Characters,
Superhero_Male, fetched and checksum-verified by CI). Follows design/DRONA_SPEC.md.

Pipeline (headless Blender via bpy, run in CI):
  1. Import the base body and armature, drop the base brows and helper spheres.
  2. Narrow the build: thinner shoulders and chest, straight back, bare forearms.
  3. Pose: right hand holds a tall staff, left hand holds a short unstrung bow, arms relaxed.
  4. Bake the pose into the rest pose (no T-pose).
  5. Costume bound to bones: dull bronze heart guard, cream shawl and a white thread,
     white dhoti to the ankle with a pale hem, dark sandals, small quiver on the right hip.
  6. Head: grey hair tied at the neck, short grey beard, white brows, thin age lines.
  7. Render front, three-quarter, side, back and face; export assets/characters/drona_v1.glb.

Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
Godot scales the model to the height it is placed at (Characters.stand), so the 1.86 m
target is checked in the build log against the measured height.
"""
import bpy
import glob
import math
import os
import traceback
from mathutils import Matrix, Quaternion, Vector

QUICK = os.environ.get("QUICK") == "1"
BASE_DIR = os.environ.get("BASE_DIR", "/tmp/qbase/extracted")
OUT = "design/renders"
GLB = "assets/characters/drona_v1.glb"
TARGET_HEIGHT = 1.86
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
arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
for o in list(bpy.context.scene.objects):
    n = o.name.lower()
    if o.type == "MESH" and ("brow" in n or "icosphere" in n):
        bpy.data.objects.remove(o, do_unlink=True)
bodies = [o for o in bpy.context.scene.objects if o.type == "MESH"]
scene_objs = list(bpy.context.scene.objects)
log("armature bones", len(arm.data.bones), "meshes", [o.name for o in bodies])

bpy.ops.object.select_all(action="DESELECT")
for o in scene_objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
body_top = max((o.matrix_world @ v.co).z for o in bodies for v in o.data.vertices)
log("base height", round(body_top, 3))


def bn(name):
    for b in arm.data.bones:
        if b.name.lower() == name:
            return b
    for b in arm.data.bones:
        if name in b.name.lower():
            return b
    return None


# ---------------------------------------------------------------- narrow the build (mesh only)
def narrow_body():
    for o in bodies:
        if "superhero" not in o.name.lower():
            continue
        for v in o.data.vertices:
            v.co.x *= 0.86   # narrower shoulders and hips
            v.co.y *= 0.92   # thinner chest and back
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
    "bronze": new_mat("bronze_chest", (0.60, 0.45, 0.26), 0.50, 0.6),
    "cloth": new_mat("cloth_white", (0.91, 0.89, 0.85), 0.80),
    "cream": new_mat("shawl_cream", (0.84, 0.79, 0.68), 0.75),
    "thread": new_mat("thread_white", (0.95, 0.95, 0.92), 0.6),
    "wood": new_mat("pale_wood", (0.72, 0.60, 0.43), 0.6),
    "sandal": new_mat("sandal_brown", (0.22, 0.15, 0.10), 0.7),
    "leather": new_mat("quiver_brown", (0.30, 0.19, 0.11), 0.65),
    "fletch": new_mat("fletching_brown", (0.45, 0.30, 0.16), 0.8),
    "ground": new_mat("ground", (0.36, 0.31, 0.25), 0.95),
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


# ---------------------------------------------------------------- pose: staff right, bow left, arms relaxed
def aim(b, target_dir, parent_o=None):
    rest_arm = b.matrix_local.to_quaternion()
    p_rest = b.parent.matrix_local.to_quaternion() if b.parent else Quaternion()
    if parent_o is None:
        parent_o = p_rest
    rest_dir = (b.tail_local - b.head_local).normalized()
    o_new = rest_dir.rotation_difference(target_dir.normalized()) @ rest_arm
    q = rest_arm.inverted() @ p_rest @ parent_o.inverted() @ o_new
    pb = arm.pose.bones[b.name]
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = q
    bpy.context.view_layer.update()
    return o_new


def pose_drona():
    uppers = [b for b in arm.data.bones if "upper" in b.name.lower() and "arm" in b.name.lower()]
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    for up in uppers:
        sx = 1.0 if up.head_local.x > 0 else -1.0
        lo = up.children[0]
        if sx > 0:   # character's left: the bow arm, held forward at the waist
            o1 = aim(up, Vector((0.10, -0.40, -0.90)))
            aim(lo, Vector((0.05, -0.75, -0.40)), parent_o=o1)
        else:        # character's right: the staff hand, close to the hip
            o1 = aim(up, Vector((-0.08, -0.06, -1.0)))
            aim(lo, Vector((-0.03, -0.10, -1.0)), parent_o=o1)
    bpy.ops.pose.armature_apply()
    bpy.ops.object.mode_set(mode="OBJECT")
    log("pose baked")


step("pose", pose_drona)


# ---------------------------------------------------------------- helpers (bound to bones)
def attach(obj, bone_name):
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


def apply_xf(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)


def shape(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), m=None, bevel=0.0):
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


def limb(p0, p1, r, name, m):
    a, b = Vector(p0), Vector(p1)
    d = b - a
    o = shape("cyl", name, tuple((a + b) / 2), scale=(r, r, d.length), m=m)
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
    smooth(bpy.context.active_object)
    o = bpy.context.active_object
    o.select_set(False)
    return o


def cast(origin, direction):
    best = None
    for o in bodies:
        if o.type != "MESH":
            continue
        inv = o.matrix_world.inverted()
        d = (inv.to_3x3() @ direction).normalized()
        ok, loc, _, _ = o.ray_cast(inv @ origin, d)
        if ok:
            p = o.matrix_world @ loc
            if best is None or (p - origin).length < (best - origin).length:
                best = p
    return best


def front_y(x, z):
    p = cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
    return p.y if p else -0.10


def back_y(x, z):
    p = cast(Vector((x, 3.0, z)), Vector((0, -1, 0)))
    return p.y if p else 0.10


# ---------------------------------------------------------------- rig landmarks (after the bake)
head_b = bn("head")
hc = arm.matrix_world @ ((head_b.head_local + head_b.tail_local) / 2)
spine_b = bn("spine_01") or arm.data.bones[0]
spine2_b = bn("spine_02") or spine_b
pelvis_b = bn("pelvis") or spine_b
neck_b = bn("neck_01") or bn("neck")
neck_z = (arm.matrix_world @ neck_b.head_local).z
sp_z = (arm.matrix_world @ spine_b.head_local).z
pelvis_z = (arm.matrix_world @ pelvis_b.head_local).z
eyes = [o for o in bodies if "eye" in o.name.lower()]
ev = [o.matrix_world @ v.co for o in eyes for v in o.data.vertices]
ez = sum(p.z for p in ev) / len(ev)
ey = min(p.y for p in ev)
log("eye z", round(ez, 3), "top", round(body_top, 3), "neck", round(neck_z, 3), "pelvis", round(pelvis_z, 3))


def hand_of(side_x):
    for b in arm.data.bones:
        if b.name.lower().startswith("hand") and (b.head_local.x > 0) == (side_x > 0):
            return b
    return bn("hand")


# ---------------------------------------------------------------- costume (bound to the rig)
def build_costume():
    chest = spine2_b.name
    # Dull bronze heart guard: over the heart (character's left), no gold trim.
    y = front_y(0.07, sp_z + 0.16)
    g = shape("cube", "HeartGuard", (0.07, y - 0.012, sp_z + 0.16), (0.15, 0.024, 0.17),
              m=M["bronze"], bevel=0.008)
    attach(g, chest)
    # Cream shawl over the left shoulder, down across the chest to the right hip, one end loose.
    s_top = arm.matrix_world @ bn("upperarm_l").head_local if bn("upperarm_l") else Vector((0.2, 0, 1.45))
    front_end = Vector((-0.14, front_y(-0.14, pelvis_z + 0.08) - 0.03, pelvis_z + 0.08))
    sh = limb((s_top.x * 0.85, s_top.y - 0.05, s_top.z + 0.02), tuple(front_end), 0.042, "ShawlFront", M["cream"])
    attach(sh, chest)
    loose = limb((s_top.x * 0.9, s_top.y + 0.07, s_top.z), (s_top.x * 1.05, s_top.y + 0.10, s_top.z - 0.62),
                 0.035, "ShawlLoose", M["cream"])
    attach(loose, spine_b.name)
    thread = limb((s_top.x * 0.85, s_top.y - 0.06, s_top.z + 0.01), tuple(front_end + Vector((0.0, -0.01, 0.0))),
                  0.006, "TeacherThread", M["thread"])
    attach(thread, chest)
    # White dhoti to the ankle with a pale hem on each leg.
    for b in arm.data.bones:
        if "thigh" in b.name.lower():
            side = b.name[-1:]
            lo = b.children[0]
            calf = lo
            p0 = arm.matrix_world @ (b.head_local + Vector((0, 0, 0.03)))
            p1 = arm.matrix_world @ calf.tail_local
            d = limb(tuple(p0), tuple(p1), 0.108, f"Dhoti_{side}", M["cloth"])
            attach(d, b.name)
            hem = shape("torus", f"Hem_{side}", tuple(arm.matrix_world @ calf.tail_local + Vector((0, 0, 0.02))),
                        (0.095, 0.095, 0.014), m=M["cream"])
            attach(hem, calf.name)
    # Dark sandals with two straps per foot.
    for b in arm.data.bones:
        if b.name.lower().startswith("foot"):
            f = arm.matrix_world @ b.head_local
            sole = shape("cube", f"Sole_{b.name}", (f.x, f.y - 0.05, 0.012), (0.09, 0.22, 0.024),
                         m=M["sandal"], bevel=0.005)
            attach(sole, b.name)
            for k, dz in enumerate((0.06, 0.10)):
                st = shape("torus", f"Strap_{b.name}_{k}", (f.x, f.y - 0.01, dz), (0.052, 0.052, 0.010),
                           m=M["sandal"])
                attach(st, b.name)
    # Small quiver low on the right hip, brown with white fletching.
    qz = limb((-0.20, 0.05, pelvis_z - 0.02), (-0.25, 0.10, pelvis_z - 0.36), 0.040, "Quiver", M["leather"])
    attach(qz, pelvis_b.name)
    for k in range(3):
        x = -0.25 + 0.012 * (k - 1)
        fl = limb((x, 0.10, pelvis_z - 0.20), (x - 0.01, 0.11, pelvis_z - 0.42), 0.0045, f"Arrow_{k}", M["wood"])
        attach(fl, pelvis_b.name)


def build_staff_and_bow():
    # Tall plain staff in the right hand, head height, planted on the ground.
    rh = hand_of(-1.0)
    hp = arm.matrix_world @ ((rh.head_local + rh.tail_local) / 2)
    staff = limb((hp.x, hp.y - 0.03, 0.0), (hp.x, hp.y - 0.03, 1.86), 0.018, "Staff", M["wood"])
    attach(staff, rh.name)
    # Short unstrung bow held in the left hand, bulging away from the body.
    lh = hand_of(1.0)
    g = arm.matrix_world @ ((lh.head_local + lh.tail_local) / 2)
    pts = []
    for i in range(31):
        t = -1 + 2 * i / 30
        pts.append((g.x + 0.07 * (1 - t * t), g.y - 0.04, g.z + 0.52 * t))
    bow = make_curve("Bow", pts, 0.011, M["wood"])
    attach(bow, lh.name)


def build_head():
    hn = head_b.name
    brows = []
    for sx in (-1, 1):
        b = shape("cube", f"Brow_{sx}", (0.034 * sx, ey - 0.004, ez + 0.036), (0.026, 0.006, 0.0070), m=M["brow"])
        brows.append(b)
    for b in brows:
        attach(b, hn)
    # Grey hair pulled back, tied at the neck with a small knot.
    cap = shape("sphere", "HairCap", (0, ey + 0.120, body_top - 0.035), (0.100, 0.122, 0.080), m=M["hair"])
    attach(cap, hn)
    knot = shape("sphere", "HairKnot", (0, ey + 0.165, body_top - 0.085), (0.040, 0.040, 0.040), m=M["hair"])
    attach(knot, hn)
    # Short grey beard along the jaw.
    bz = ez - 0.100
    beard = shape("sphere", "Beard", (0, ey + 0.012, bz), (0.036, 0.016, 0.040), m=M["hair"])
    attach(beard, hn)
    mous = shape("sphere", "Moustache", (0, ey - 0.004, ez - 0.062), (0.024, 0.008, 0.007), m=M["hair"])
    attach(mous, hn)


step("costume", build_costume)
step("staff and bow", build_staff_and_bow)
step("head", build_head)

# ---------------------------------------------------------------- scene for renders
scene = bpy.context.scene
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


# measured height (the Godot side scales to 1.86 on placement)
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
look((0.42, -1.22, ez), (0, ey * 0 - 0.02, ez), 85)
render("drona_v1_face.png", FW, FW)

# ---------------------------------------------------------------- export (lights and camera out)
for o in list(scene.objects):
    if o.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB",
                          export_morph=False, export_skins=True)
log("EXPORTED", GLB)
