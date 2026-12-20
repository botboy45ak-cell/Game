"""
Arjuna v5: archer prince built on a CC0 rigged base body (Quaternius Universal Base
Characters, Standard, fetched and checksum-verified by the CI workflow).

Pipeline (headless Blender via bpy, in CI):
  1. Import the base glTF (mesh + humanoid armature).
  2. Pose both arms for the bow stance and bake the pose into the rest pose.
  3. Bind rigid armor, cloth, quiver, and the Gandiva bow to bones (they follow the rig).
  4. Add expression shape keys to the brow, eye and mouth parts (blend-shape morph targets).
  5. Render review images and export assets/characters/arjuna_v5.glb.

Each optional section runs in its own step() so a failure is logged and the model still exports.
Coordinates: meters, Z up, feet at z=0, character faces -Y (camera side).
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
GLB = "assets/characters/arjuna_v5.glb"
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(GLB), exist_ok=True)


def log(*a):
    print("[arjuna]", *a, flush=True)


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
    cands = sorted(glob.glob(os.path.join(BASE_DIR, "**", "*.gltf"), recursive=True))
    log("gltf files found:", len(cands))
    for c in cands[:60]:
        log("   ", c)
    for key in ("Regular_Male_FullBody", "Superhero_Male_FullBody"):
        for c in cands:
            if key in os.path.basename(c):
                return c
    if cands:
        return cands[0]
    raise SystemExit("no base model found under " + BASE_DIR)


base_path = find_gltf()
log("importing", base_path)
bpy.ops.import_scene.gltf(filepath=base_path)
scene_objs = list(bpy.context.scene.objects)
arm = next(o for o in scene_objs if o.type == "ARMATURE")
bodies = [o for o in scene_objs if o.type == "MESH"]
for o in list(bodies):
    n = o.name.lower()
    if "brow" in n or "icosphere" in n:  # we model our own brows; drop importer helper spheres
        bpy.data.objects.remove(o, do_unlink=True)
bodies = [o for o in bpy.context.scene.objects if o.type == "MESH"]
scene_objs = list(bpy.context.scene.objects)
log("armature:", arm.name, "bones:", len(arm.data.bones))
log("bones:", [b.name for b in arm.data.bones])
log("meshes:", [(o.name, len(o.data.vertices)) for o in bodies])

bpy.ops.object.select_all(action="DESELECT")
for o in scene_objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
body_top = max((o.matrix_world @ v.co).z for o in bodies for v in o.data.vertices)
log("body height:", round(body_top, 3))


def bn(name):
    """Bone lookup: exact (case-insensitive) name first, then substring."""
    for b in arm.data.bones:
        if b.name.lower() == name:
            return b
    for b in arm.data.bones:
        if name in b.name.lower():
            return b
    return None


# ---------------------------------------------------------------- materials
def new_mat(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


M = {
    "skin": new_mat("skin", (0.80, 0.55, 0.40), 0.55),
    "hair": new_mat("hair", (0.03, 0.025, 0.02), 0.45),
    "red": new_mat("red_lacquer", (0.58, 0.03, 0.04), 0.28),
    "gold": new_mat("gold", (1.0, 0.74, 0.28), 0.22, 1.0),
    "cloth": new_mat("cloth_dark", (0.09, 0.07, 0.08), 0.85),
    "crimson": new_mat("cloth_crimson", (0.45, 0.04, 0.05), 0.8),
    "leather": new_mat("leather", (0.22, 0.12, 0.06), 0.6),
    "wood": new_mat("bow_wood", (0.28, 0.14, 0.06), 0.55),
    "string": new_mat("string", (0.85, 0.82, 0.75), 0.6),
    "white": new_mat("eye_white", (0.9, 0.88, 0.84), 0.3),
    "iris": new_mat("iris", (0.05, 0.03, 0.02), 0.2),
    "lips": new_mat("lips", (0.45, 0.16, 0.12), 0.5),
    "tilak": new_mat("tilak", (0.75, 0.02, 0.02), 0.4),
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
        o.data.materials.append(M["iris"])
    elif "hair" in n:
        o.data.materials.append(M["hair"])
    else:
        o.data.materials.append(M["skin"])
    smooth(o)


# ---------------------------------------------------------------- pose the bow stance
def aim(b, target_dir, parent_o=None):
    """Rotate bone b so its axis points along target_dir (armature space).
    Returns the bone's posed armature-space orientation."""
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


def pose_bow_stance():
    uppers = [b for b in arm.data.bones if "upper" in b.name.lower() and "arm" in b.name.lower()]
    if len(uppers) < 2:
        raise RuntimeError("upper arm bones not found")
    bow_up = max(uppers, key=lambda b: b.head_local.x)  # character's left (+X) holds the bow
    draw_up = min(uppers, key=lambda b: b.head_local.x)  # character's right draws the string
    bow_lo, bow_hd = bow_up.children[0], bow_up.children[0].children[0]
    draw_lo, draw_hd = draw_up.children[0], draw_up.children[0].children[0]
    log("bow arm:", bow_up.name, bow_lo.name, bow_hd.name, "| draw arm:", draw_up.name, draw_lo.name, draw_hd.name)
    names = (bow_hd.name, draw_hd.name)  # names survive armature_apply; Bone references do not

    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")

    S = bow_up.head_local.copy()
    E = S + Vector((0.22, -0.10, -0.08))
    H = E + Vector((0.16, -0.20, -0.10))
    o1 = aim(bow_up, E - S)
    aim(bow_lo, H - E, parent_o=o1)

    S = draw_up.head_local.copy()
    E = S + Vector((-0.22, 0.06, -0.10))
    H = E + Vector((0.28, -0.16, 0.30))
    o1 = aim(draw_up, E - S)
    aim(draw_lo, H - E, parent_o=o1)

    bpy.context.view_layer.update()
    for nm in names:
        log("posed hand", nm, "armature-space:", tuple(round(v, 3) for v in arm.pose.bones[nm].matrix.translation))
    bpy.ops.pose.armature_apply()
    bpy.ops.object.mode_set(mode="OBJECT")
    for nm in names:
        log("baked hand", nm, "rest head:", tuple(round(v, 3) for v in arm.data.bones[nm].head_local))
    log("pose baked into rest pose")
    return names


def attach(obj, bone_name):
    """Parent obj to a bone, keeping its current world placement."""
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
    elif kind == "plane":
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    if m is not None:
        o.data.materials.append(m)
    apply_xf(o)  # bake transforms: mesh coordinates are now world coordinates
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
    mid = (a + b) / 2
    o = shape("cyl", name, tuple(mid), scale=(r, r, d.length), m=m)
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
    """Nearest surface hit from origin along direction (world space) on the body."""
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


# ---------------------------------------------------------------- build everything
bow_hand, draw_hand = None, None
try:
    bow_hand, draw_hand = pose_bow_stance()
except Exception:
    log("STEP FAILED: pose")
    traceback.print_exc()
    bpy.ops.object.mode_set(mode="OBJECT")

head_b = bn("head")
hc_world = arm.matrix_world @ ((head_b.head_local + head_b.tail_local) / 2)
HL = max(0.14, min(0.32, (head_b.tail_local - head_b.head_local).length))
log("head centre:", tuple(round(v, 3) for v in hc_world), "head length:", round(HL, 3))
spine_b = bn("spine_01") or bn("pelvis") or arm.data.bones[0]
spine2_b = bn("spine_02") or spine_b
pelvis_b = bn("pelvis") or spine_b
neck_b = bn("neck_01") or bn("neck")
neck_z = (arm.matrix_world @ neck_b.head_local).z if neck_b else 1.5
sp_z = (arm.matrix_world @ spine_b.head_local).z
pelvis_z = (arm.matrix_world @ pelvis_b.head_local).z
log("spine z:", round(sp_z, 3), "neck z:", round(neck_z, 3), "pelvis z:", round(pelvis_z, 3))

R, G = M["red"], M["gold"]


def build_armor():
    # Chest plates (lamellar), placed on the body's front surface, bound to the spine.
    for i in range(6):
        z = sp_z + 0.02 + i * 0.07
        if z > neck_z - 0.06:
            break
        yf = front_y(0.0, z)
        p = shape("cube", f"Plate_{i}", (0, yf - 0.010, z), (0.10, 0.010, 0.030),
                  rot=(math.radians(-12), 0, 0), m=R, bevel=0.003)
        attach(p, spine2_b.name)
        t = shape("cube", f"PlateTrim_{i}", (0, yf - 0.019, z + 0.031), (0.10, 0.004, 0.003),
                  rot=(math.radians(-12), 0, 0), m=G)
        attach(t, spine2_b.name)
    # Belt, sash and apron on the pelvis.
    belt = shape("torus", "Belt", (0, 0, pelvis_z + 0.02), (0.20, 0.20, 0.035), m=M["cloth"])
    attach(belt, pelvis_b.name)
    yf = front_y(0.0, pelvis_z - 0.09)
    apron = shape("cube", "Apron", (0, yf - 0.012, pelvis_z - 0.12), (0.075, 0.012, 0.17),
                  m=M["crimson"], bevel=0.004)
    attach(apron, pelvis_b.name)
    ap_trim = shape("cube", "ApronTrim", (0, yf - 0.024, pelvis_z - 0.12), (0.082, 0.004, 0.178), m=G)
    attach(ap_trim, pelvis_b.name)
    # Shoulder guards bound to each upper arm.
    for b in arm.data.bones:
        if "upper" in b.name.lower() and "arm" in b.name.lower():
            c = arm.matrix_world @ b.head_local
            pd = shape("sphere", f"Pauldron_{b.name}", tuple(c), (0.085, 0.080, 0.065), m=R)
            attach(pd, b.name)
            pt = shape("torus", f"PauldronTrim_{b.name}", tuple(c), (0.095, 0.095, 0.065), m=G)
            attach(pt, b.name)
            lo = b.children[0]
            # Forearm guard along the lower arm.
            p0 = arm.matrix_world @ (lo.head_local + (lo.tail_local - lo.head_local) * 0.25)
            p1 = arm.matrix_world @ (lo.head_local + (lo.tail_local - lo.head_local) * 0.85)
            g = limb(p0, p1, 0.058, f"ArmGuard_{b.name}", R)
            attach(g, lo.name)
    # Cape down the back, bound to the spine.
    zc = (sp_z + neck_z) / 2 - 0.1
    yb = back_y(0.0, zc)
    cape = shape("plane", "Cape", (0, yb + 0.01, zc - 0.05), (0.30, 0.50, 1.0),
                 rot=(math.radians(90), 0, 0), m=M["crimson"])
    attach(cape, spine_b.name)
    # Quiver with arrows on the back, bound to the spine.
    qz = limb((0.10, yb + 0.05, sp_z + 0.02), (0.03, yb + 0.07, sp_z + 0.40), 0.05, "Quiver", M["leather"])
    attach(qz, spine2_b.name)
    for k in range(5):
        x = 0.06 + 0.012 * k
        ar = limb((x, yb + 0.06, sp_z + 0.05), (x - 0.02, yb + 0.08, sp_z + 0.44), 0.006,
                  f"Arrow_{k}", M["wood"])
        attach(ar, spine2_b.name)


def build_bow(hand_name):
    # Gandiva: a recurve bow in the plane facing the target, held by the bow hand.
    hand_b = arm.data.bones[hand_name]
    grip = arm.matrix_world @ ((hand_b.head_local + hand_b.tail_local) / 2)
    pts = []
    for i in range(41):
        t = -1 + 2 * i / 40
        pts.append((grip.x + 0.10 * (1 - t * t), grip.y, grip.z + 0.80 * t))
    bow = make_curve("Gandiva", pts, 0.012, M["wood"])
    string = make_curve("BowString", [(grip.x, grip.y, grip.z + 0.80), (grip.x, grip.y, grip.z - 0.80)],
                        0.0028, M["string"])
    attach(bow, hand_b.name)
    attach(string, hand_b.name)


def build_face():
    """Brows, mouth, beard, tilak, hair cap, topknot, circlet. Anchored to the measured eyes and head top."""
    eyes = [o for o in bodies if "eye" in o.name.lower()]
    ev = [o.matrix_world @ v.co for o in eyes for v in o.data.vertices]
    ez = sum(p.z for p in ev) / len(ev)
    ey = min(p.y for p in ev)
    ex = max(abs(p.x) for p in ev)
    log("eye line z:", round(ez, 3), "eye front y:", round(ey, 3), "eye half-width:", round(ex, 3), "head top:", round(body_top, 3))
    head_name = head_b.name

    def fy(z):
        return front_y(0.0, z)

    brow_objs = []
    for sx in (-1, 1):
        b = shape("cube", f"Brow_{sx}", (0.034 * sx, ey - 0.004, ez + 0.036),
                  (0.026, 0.006, 0.0075), m=M["hair"])
        brow_objs.append(b)
    for b in brow_objs:
        attach(b, head_name)
    mz = ez - 0.072
    mouth = shape("cube", "Mouth", (0, fy(mz) - 0.003, mz), (0.020, 0.005, 0.0045), m=M["lips"])
    attach(mouth, head_name)
    bz = ez - 0.120
    beard = shape("sphere", "Beard", (0, fy(bz) + 0.004, bz), (0.040, 0.026, 0.045), m=M["hair"])
    attach(beard, head_name)
    tilak = shape("sphere", "Tilak", (0, fy(ez + 0.058) - 0.002, ez + 0.058), (0.0075, 0.004, 0.0075), m=M["tilak"])
    attach(tilak, head_name)
    cap = shape("sphere", "HairCap", (0, ey + 0.055, body_top - 0.075), (0.112, 0.120, 0.095), m=M["hair"])
    attach(cap, head_name)
    knot = shape("sphere", "TopknotBun", (0, ey + 0.120, body_top - 0.005), (0.040, 0.040, 0.046), m=M["hair"])
    attach(knot, head_name)
    band = shape("torus", "Circlet", (0, ey + 0.075, body_top - 0.060), (0.093, 0.098, 0.050), m=G)
    attach(band, head_name)
    return brow_objs, mouth, mz


def add_key(obj, name, fn):
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    kb = obj.shape_key_add(name=name, from_mix=False)
    for p in kb.data:
        p.co.z += fn(p.co)
    return kb


def build_expression_keys(brows, mouth, mz):
    for b in brows:
        add_key(b, "Doubt", lambda co: 0.008 if co.x < 0 else 0.0)
        add_key(b, "Determined", lambda co: -0.007)
        add_key(b, "Awe", lambda co: 0.010)
        add_key(b, "Anger", lambda co: -0.008)
    add_key(mouth, "Smile", lambda co: 0.006 if abs(co.x) > 0.01 else 0.0)
    add_key(mouth, "Grief", lambda co: -0.006 if abs(co.x) > 0.01 else 0.0)
    add_key(mouth, "Open", lambda co: -0.012 if co.z < mz else 0.0)


step("armor", build_armor)
bow_obj_hand = bow_hand or bn("hand_l").name
step("bow", build_bow, bow_obj_hand)
face = step("face", build_face)
brows, mouth_obj, mouth_z = face if face else ([], None, 0.0)
if brows and mouth_obj:
    step("expression keys", build_expression_keys, brows, mouth_obj, mouth_z)

# ---------------------------------------------------------------- lighting, world, camera
scene = bpy.context.scene
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.42, 0.33, 0.28, 1.0)
bg.inputs["Strength"].default_value = 0.9
scene.world = world

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 3.0
sun_data.angle = math.radians(6)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
bpy.context.collection.objects.link(sun)

rim_data = bpy.data.lights.new("Rim", "POINT")
rim_data.energy = 900
rim = bpy.data.objects.new("Rim", rim_data)
rim.location = (0.9, 1.6, 1.8)
bpy.context.collection.objects.link(rim)

fill_data = bpy.data.lights.new("Fill", "AREA")
fill_data.energy = 120
fill_data.size = 2.0
fill = bpy.data.objects.new("Fill", fill_data)
fill.location = (-1.6, -1.8, 1.6)
bpy.context.collection.objects.link(fill)

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8 if QUICK else 48
scene.cycles.use_denoising = False
try:
    scene.view_settings.view_transform = "AgX"
except Exception:
    pass
scene.render.image_settings.file_format = "PNG"


def look(loc, target, lens):
    cam.location = loc
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens


def render(name, w, h):
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.filepath = os.path.abspath(os.path.join(OUT, name))
    bpy.ops.render.render(write_still=True)
    log("RENDERED", name)


def set_keys(mouth_vals, brow_vals):
    for b in brows:
        for k in b.data.shape_keys.key_blocks:
            if k.name != "Basis":
                k.value = brow_vals.get(k.name, 0.0)
    if mouth_obj is not None and mouth_obj.data.shape_keys:
        for k in mouth_obj.data.shape_keys.key_blocks:
            if k.name != "Basis":
                k.value = mouth_vals.get(k.name, 0.0)


set_keys({}, {})
W, H = (360, 500) if QUICK else (720, 1000)
cz = 1.0
look((0, -3.4, cz + 0.05), (0, 0, cz), 50)
render("arjuna_v5_front.png", W, H)
look((2.5, -2.6, cz + 0.35), (0, 0, cz), 50)
render("arjuna_v5_threequarter.png", W, H)
look((0, 3.2, cz + 0.2), (0, 0, cz), 50)
render("arjuna_v5_back.png", W, H)

FW = 360 if QUICK else 800
exprs = {
    "neutral": ({}, {}),
    "doubt": ({"Grief": 0.5}, {"Doubt": 1.0}),
    "determination": ({}, {"Determined": 1.0}),
    "serenity": ({"Smile": 0.5}, {}),
    "awe": ({"Open": 1.0}, {"Awe": 1.0}),
}
fy0 = min((o.matrix_world @ v.co).y for o in bodies if "eye" in o.name.lower() for v in o.data.vertices)
ez0 = sum((o.matrix_world @ v.co).z for o in bodies if "eye" in o.name.lower() for v in o.data.vertices) / max(1, sum(len(o.data.vertices) for o in bodies if "eye" in o.name.lower()))
look((0, fy0 - 0.9, ez0 - 0.02), (0, fy0, ez0 - 0.02), 85)
for name, (mv, bv) in exprs.items():
    set_keys(mv, bv)
    render(f"arjuna_v5_face_{name}.png", FW, FW)

# ---------------------------------------------------------------- export
set_keys({}, {})
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB",
                          export_morph=True, export_skins=True)
log("EXPORTED", GLB)
