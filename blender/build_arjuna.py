"""
Procedural design model of Arjuna (stylized), built with Blender's Python API (bpy).
Runs headless in the cloud build. Writes:
  - assets/characters/arjuna_v4.glb  (model, with face shape keys)
  - design/renders/arjuna_v4_*.png    (review renders: 3 full views + 5 expression close-ups)
Coordinates: meters, Z up, feet at z=0, character faces -Y.
"""
import bpy
import math
import os
from mathutils import Vector

QUICK = os.environ.get("QUICK") == "1"
OUT = "design/renders"
GLB = "assets/characters/arjuna_v4.glb"
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(GLB), exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        b.inputs["Emission Color"].default_value = (color[0], color[1], color[2], 1.0)
        b.inputs["Emission Strength"].default_value = emit
    return m


M = {
    "skin": mat("skin", (0.80, 0.55, 0.40), 0.55),
    "hair": mat("hair", (0.03, 0.025, 0.02), 0.45),
    "red": mat("red_lacquer", (0.58, 0.03, 0.04), 0.28),
    "gold": mat("gold", (1.0, 0.74, 0.28), 0.22, 1.0),
    "cloth": mat("cloth_dark", (0.09, 0.07, 0.08), 0.85),
    "crimson": mat("cloth_crimson", (0.45, 0.04, 0.05), 0.8),
    "leather": mat("leather", (0.22, 0.12, 0.06), 0.6),
    "wood": mat("bow_wood", (0.28, 0.14, 0.06), 0.55),
    "string": mat("string", (0.85, 0.82, 0.75), 0.6),
    "white": mat("eye_white", (0.9, 0.88, 0.84), 0.3),
    "iris": mat("iris", (0.05, 0.03, 0.02), 0.2),
    "lips": mat("lips", (0.45, 0.16, 0.12), 0.5),
    "tilak": mat("tilak", (0.75, 0.02, 0.02), 0.4),
    "ground": mat("ground", (0.36, 0.31, 0.25), 0.95),
}


def smooth(o):
    if o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = True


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
    smooth(o)
    if bevel > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
    return o


def limb(p0, p1, r, name, m):
    """A cylinder from point p0 to point p1 with radius r."""
    a = Vector(p0)
    b = Vector(p1)
    d = b - a
    length = d.length
    mid = (a + b) / 2
    o = shape("cyl", name, tuple(mid), scale=(r, r, length), m=m)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


# ---------------- Body (stylized, proportions for ~1.85 m) ----------------
S = M["skin"]
shape("sphere", "Pelvis", (0, 0, 0.93), (0.165, 0.115, 0.12), m=S)
shape("sphere", "Abdomen", (0, 0, 1.10), (0.170, 0.11, 0.14), m=S)
shape("sphere", "Chest", (0, 0, 1.30), (0.215, 0.13, 0.17), m=S)
shape("cyl", "Neck", (0, 0, 1.64), (0.055, 0.055, 0.12), m=S)

for side, sx in (("L", -1), ("R", 1)):
    shoulder = (0.24 * sx, 0.0, 1.50)
    shape("sphere", f"Shoulder_{side}", shoulder, (0.07, 0.07, 0.07), m=S)
    hip = (0.10 * sx, 0.0, 0.90)
    knee = (0.11 * sx, 0.0, 0.50)
    ankle = (0.10 * sx, 0.0, 0.10)
    shape("sphere", f"Hip_{side}", hip, (0.075, 0.075, 0.075), m=S)
    limb(hip, knee, 0.075, f"Thigh_{side}", S)
    shape("sphere", f"Knee_{side}", knee, (0.06, 0.06, 0.06), m=S)
    limb(knee, ankle, 0.055, f"Shin_{side}", S)
    shape("sphere", f"Ankle_{side}", ankle, (0.045, 0.045, 0.045), m=S)
    # sandal sole and straps
    shape("cube", f"Sole_{side}", (0.10 * sx, -0.06, 0.035), (0.05, 0.12, 0.035), m=M["leather"], bevel=0.008)
    for z in (0.07, 0.11):
        shape("cube", f"Strap_{side}_{z}", (0.10 * sx, -0.02, z), (0.058, 0.012, 0.008), m=M["leather"], bevel=0.003)

# Left arm: relaxed at the side.
left_shoulder = (-0.24, 0.0, 1.50)
left_elbow = (-0.28, -0.02, 1.20)
left_wrist = (-0.30, 0.0, 0.97)
limb(left_shoulder, left_elbow, 0.05, "UpperArm_L", S)
shape("sphere", "Elbow_L", left_elbow, (0.05, 0.05, 0.05), m=S)
limb(left_elbow, left_wrist, 0.047, "Forearm_L", S)
shape("sphere", "Hand_L", (-0.31, 0.0, 0.92), (0.05, 0.035, 0.08), m=S)

# Right arm: bow-holding pose (bow in right hand).
right_shoulder = (0.24, 0.0, 1.50)
right_elbow = (0.33, 0.0, 1.25)
grip = (0.60, 0.0, 1.00)
limb(right_shoulder, right_elbow, 0.05, "UpperArm_R", S)
shape("sphere", "Elbow_R", right_elbow, (0.05, 0.05, 0.05), m=S)
limb(right_elbow, grip, 0.047, "Forearm_R", S)
shape("sphere", "Hand_R", grip, (0.05, 0.04, 0.07), m=S)

# ---------------- Head and face ----------------
shape("sphere", "Head", (0, 0, 1.75), (0.105, 0.12, 0.135), m=S)
shape("sphere", "HairCap", (0, 0.01, 1.80), (0.112, 0.122, 0.11), m=M["hair"])
shape("sphere", "TopknotBun", (0, 0.06, 1.93), (0.055, 0.055, 0.06), m=M["hair"])
shape("torus", "TopknotBand", (0, 0.06, 1.90), (0.058, 0.058, 0.058), m=M["gold"])
shape("torus", "Circlet", (0, 0.0, 1.835), (0.112, 0.118, 0.10), m=M["gold"])
shape("sphere", "Beard", (0, -0.045, 1.675), (0.075, 0.055, 0.065), m=M["hair"])
shape("sphere", "Nose", (0, -0.125, 1.735), (0.018, 0.02, 0.028), m=S)
shape("cyl", "Tilak", (0, -0.126, 1.82), (0.012, 0.012, 0.004),
      rot=(math.radians(90), 0, 0), m=M["tilak"])
for sx in (-1, 1):
    shape("sphere", f"EyeWhite_{sx}", (0.04 * sx, -0.112, 1.765), (0.022, 0.01, 0.014), m=M["white"])
    shape("sphere", f"Iris_{sx}", (0.04 * sx, -0.12, 1.765), (0.011, 0.006, 0.011), m=M["iris"])

# Expressive parts are joined into single meshes so they can carry shape keys.
brow_parts = []
for sx in (-1, 1):
    brow_parts.append(shape("cube", f"Brow_{sx}", (0.045 * sx, -0.118, 1.805), (0.04, 0.008, 0.009), m=M["hair"]))
brows = join(brow_parts, "Brows")

mouth = shape("cube", "Mouth", (0, -0.118, 1.70), (0.028, 0.006, 0.005), m=M["lips"])
mouth.name = "Mouth"

# ---------------- Armor and cloth (red lacquer, gold trim) ----------------
R = M["red"]
G = M["gold"]
for row in range(5):
    z = 1.19 + row * 0.07
    shape("cube", f"Plate_{row}", (0, -0.135, z), (0.19 - row * 0.005, 0.03, 0.034),
          rot=(math.radians(-14), 0, 0), m=R, bevel=0.006)
    shape("cube", f"PlateTrim_{row}", (0, -0.150, z + 0.034), (0.19 - row * 0.005, 0.006, 0.004),
          rot=(math.radians(-14), 0, 0), m=G)
for sx in (-1, 1):
    shape("sphere", f"Pauldron_{sx}", (0.25 * sx, 0.0, 1.56), (0.10, 0.095, 0.075), m=R)
    shape("torus", f"PauldronTrim_{sx}", (0.25 * sx, 0.0, 1.56), (0.11, 0.11, 0.075), m=G)
limb((-0.27, -0.02, 1.16), (-0.31, 0.0, 1.01), 0.06, "ArmGuard_L", R)
limb((0.36, 0.0, 1.22), (0.50, 0.0, 1.09), 0.062, "ArmGuard_R", R)
shape("cyl", "SunDisc", (0.44, -0.058, 1.155), (0.03, 0.03, 0.006),
      rot=(math.radians(90), 0, math.radians(-30)), m=G)
shape("cyl", "Sash", (0, 0, 0.92), (0.20, 0.14, 0.05), m=M["cloth"], bevel=0.004)
shape("cube", "Apron", (0, -0.14, 0.80), (0.07, 0.02, 0.17), m=M["crimson"], bevel=0.005)
shape("cube", "ApronTrim", (0, -0.152, 0.80), (0.075, 0.004, 0.176), m=G)
for sx in (-1, 1):
    shape("cube", f"Tasset_{sx}", (0.10 * sx, -0.085, 0.70), (0.07, 0.02, 0.12), m=R, bevel=0.006)

# Cape: a flat cloth panel down the back.
shape("plane", "Cape", (0, 0.17, 1.02), (0.70, 1.0, 1.0), rot=(math.radians(90), 0, 0), m=M["crimson"])

# Quiver with five arrows on the back.
limb((0.14, 0.16, 1.18), (0.04, 0.18, 1.60), 0.05, "Quiver", M["leather"])
for k in range(5):
    x = 0.07 + 0.012 * k
    limb((x, 0.17, 1.22), (x - 0.02, 0.19, 1.70), 0.006, f"Arrow_{k}", M["wood"])

# Gandiva bow in the right hand: a curved limb with a straight string.
def make_curve(name, points, bevel_depth, material, poly=True):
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
    return bpy.context.active_object


bow_pts = []
for i in range(41):
    t = -1 + 2 * i / 40
    bow_pts.append((0.50 + 0.14 * (1 - t * t), 0.0, 1.00 + 0.78 * t))
make_curve("Gandiva", bow_pts, 0.010, M["wood"])
make_curve("BowString", [(0.50, 0.0, 1.78), (0.50, 0.0, 0.22)], 0.0025, M["string"])

# Ground
shape("plane", "Ground", (0, 0, 0), (8, 8, 1), m=M["ground"])

# ---------------- Expression shape keys (morph targets) ----------------
def add_key(obj, name, fn):
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    kb = obj.shape_key_add(name=name, from_mix=False)
    for i, p in enumerate(kb.data):
        dz = fn(p.co)
        p.co.z += dz
    return kb


add_key(brows, "Doubt", lambda co: 0.008 if abs(co.x) < 0.03 else 0.0)
add_key(brows, "Determined", lambda co: -0.006 - (0.004 if abs(co.x) < 0.03 else 0.0))
add_key(brows, "Awe", lambda co: 0.010)
add_key(brows, "Anger", lambda co: -0.008 if abs(co.x) < 0.03 else 0.0)

add_key(mouth, "Smile", lambda co: 0.006 if abs(co.x) > 0.02 else 0.0)
add_key(mouth, "Grief", lambda co: -0.006 if abs(co.x) > 0.02 else 0.0)
add_key(mouth, "Open", lambda co: -0.012 if co.z < 1.70 else 0.0)

# ---------------- Lighting, world, camera ----------------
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
    print("RENDERED", name, flush=True)


def set_keys(mouth_vals, brow_vals):
    for k, v in brows.data.shape_keys.key_blocks.items():
        if k.name != "Basis":
            k.value = brow_vals.get(k.name, 0.0)
    for k, v in mouth.data.shape_keys.key_blocks.items():
        if k.name != "Basis":
            k.value = mouth_vals.get(k.name, 0.0)


set_keys({}, {})
W, H = (360, 500) if QUICK else (720, 1000)
look((0, -3.4, 1.05), (0, 0, 1.0), 50)
render("arjuna_v4_front.png", W, H)
look((2.5, -2.6, 1.35), (0, 0, 1.0), 50)
render("arjuna_v4_threequarter.png", W, H)
look((0, 3.2, 1.2), (0, 0, 1.0), 50)
render("arjuna_v4_back.png", W, H)

# Expression close-ups (face only).
FW = 360 if QUICK else 800
exprs = {
    "neutral": ({}, {}),
    "doubt": ({"Grief": 0.5}, {"Doubt": 1.0}),
    "determination": ({}, {"Determined": 1.0}),
    "serenity": ({"Smile": 0.5}, {}),
    "awe": ({"Open": 1.0}, {"Awe": 1.0}),
}
look((0, -0.85, 1.72), (0, -0.1, 1.72), 85)
for name, (mv, bv) in exprs.items():
    set_keys(mv, bv)
    render(f"arjuna_v4_face_{name}.png", FW, FW)

# ---------------- Export GLB (model + morph targets) ----------------
set_keys({}, {})
bpy.ops.export_scene.gltf(filepath=os.path.abspath(GLB), export_format="GLB", export_morph=True)
print("EXPORTED", GLB, flush=True)
