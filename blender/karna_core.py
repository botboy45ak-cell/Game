"""Karna v1 build module. Entry point: blender/build_karna.py.

Starts from the same CC0 rigged base body Arjuna uses (Quaternius "Universal Base
Characters" Standard kit, fetched and checksum-verified by CI), then rebuilds the
body into Karna: taller, broader in the shoulder, darker skin, and dressed in the
gold-and-red kavacha with the sun disc on the chest.

Pipeline here:
  import base body via arjuna_core (slims and bakes the relaxed pose) ->
  reshape toward Karna -> refit the surface lookups -> dark skin ->
  gold/red material set -> prop bones.

Coordinates: meters, Z up, feet near z=0, character faces -Y (camera side), which
the glTF exporter turns into +Z forward and +Y up for the engine.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from arjuna_core import *  # noqa: F401,F403
from arjuna_core import (bpy, bmesh, math, Vector, Matrix, Euler, Quaternion,  # noqa: F401
                         _bvh, _kd, _body_verts, front_y, back_y, is_arm, seg_info,
                         clamp01, bh, bt, UP, EL, WR, HEND, PELVIS_Z, NECK_Z,
                         HEAD_BONE, SP3, SP2, PEL)
from arjuna_kit import *  # noqa: F401,F403
from arjuna_fit import *  # noqa: F401,F403

VERSION = "v1"
TARGET_HEIGHT = 1.90
GLB_FILE = os.environ.get("GLB_OUT", "assets/characters/karna_v1.glb")
OUT_DIR = os.environ.get("RENDER_OUT", "design/characters")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(GLB_FILE), exist_ok=True)


def log(*a):
    print("[karna]", *a, flush=True)


# ---------------------------------------------------------------- body reshape
def reshape_body():
    """Tall Karna: wider chest and shoulders, thicker arms, long legs.

    The hip-to-shoulder span grows and the deltoids are pushed out, so the frame
    reads broad even before the pauldrons go on.
    """
    for v in body.data.vertices:
        x, y, z = v.co
        ax = abs(x)
        sx = 1.0 if x >= 0 else -1.0
        # chest and shoulder breadth: push the upper torso outward with a soft falloff
        if 1.18 <= z <= 1.52 and ax < 0.34:
            t = clamp01(1.0 - abs(z - 1.40) / 0.22)
            f = 1.0 + 0.11 * t
            if ax > 0.16:                      # deltoids and hanging upper arms
                f *= 1.0 + 0.05 * clamp01((ax - 0.16) / 0.08) * t
            x = sx * ax * f
        # thicker arms and forearms
        if z < 1.34 and ax > 0.17:
            k = clamp01((ax - 0.17) / 0.06) * clamp01((1.34 - z) / 0.30)
            y = 0.02 + (y - 0.02) * (1.0 + 0.10 * k)
        # small waist, so the chest looks broader by contrast
        if 1.00 <= z <= 1.16 and ax < 0.20:
            x = sx * ax * 0.97
        v.co = (x, y, z)
    body.data.update()

    # taller: stretch about the feet and lean the whole figure up a little
    S = 1.035
    for o in (body, eyes):
        for v in o.data.vertices:
            v.co = (v.co.x * S, v.co.y * S, v.co.z * S)
        o.data.update()
    bpy.context.view_layer.update()

    # the rig has to follow the mesh
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm.data.edit_bones:
        eb.head = eb.head * S
        eb.tail = eb.tail * S
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()

    top = max(v.co.z for v in body.data.vertices)
    log("body reshaped: top of head", round(top, 3), "m")
    refresh_surfaces()


def refresh_surfaces():
    """Rebuild the body ray-cast tree and the nearest-vertex tree after the reshape.

    The armour and cloth are fitted by casting rays at the body and by copying the
    weights of the nearest body vertex. Both lookups are built at import time, so
    they must be rebuilt here, or every piece is fitted to the old body.
    """
    import arjuna_core as ac
    import arjuna_kit as ak
    import arjuna_fit as af
    from mathutils.bvhtree import BVHTree
    from mathutils import kdtree
    verts = [v.co.copy() for v in body.data.vertices]
    bvh = BVHTree.FromPolygons(verts, [tuple(p.vertices) for p in body.data.polygons])
    kd = kdtree.KDTree(len(verts))
    for i, co in enumerate(verts):
        kd.insert(co, i)
    kd.balance()
    for mod in (ac, ak, af, sys.modules[__name__]):
        for nm, val in (("_bvh", bvh), ("_kd", kd), ("_body_verts", verts)):
            if hasattr(mod, nm):
                setattr(mod, nm, val)
    log("body surfaces rebuilt:", len(verts), "verts")


def add_prop_bones():
    """Extra bones that carry the bow and the nocked arrow in the left hand."""
    hl = arm.data.bones["hand_l"]
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    bow = eb.new("prop_bow")
    bow.head = hl.head_local.copy()
    bow.tail = hl.tail_local.copy()
    bow.parent = eb["hand_l"]
    bow.use_connect = False
    arrow = eb.new("prop_arrow")
    arrow.head = hl.tail_local.copy()
    arrow.tail = hl.tail_local + (hl.tail_local - hl.head_local).normalized() * 0.05
    arrow.parent = bow
    arrow.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    log("prop bones added")


def dark_skin():
    """Deep brown skin, keeping the base body's texture detail (face, hands)."""
    for m in body.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None or not bsdf.inputs["Base Color"].is_linked:
            continue
        src = bsdf.inputs["Base Color"].links[0].from_socket
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.name = "SkinTone"
        hs.label = "Karna skin"
        hs.location = (bsdf.location.x - 240, bsdf.location.y)
        hs.inputs["Hue"].default_value = 0.502      # a touch warmer
        hs.inputs["Saturation"].default_value = 1.10
        hs.inputs["Value"].default_value = 0.54
        nt.links.new(src, hs.inputs["Color"])
        nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
        log("skin darkened on", m.name)
    for m in eyes.data.materials:
        if m.use_nodes:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b and not b.inputs["Base Color"].is_linked:
                b.inputs["Base Color"].default_value = (0.30, 0.22, 0.15, 1.0)


# ---------------------------------------------------------------- materials
def pr_mat(name, color, rough=0.5, metal=0.0, coat=0.0, bump=0.0, bump_scale=40.0, emis=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    try:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.25
    except Exception:
        pass
    if emis > 0:
        try:
            b.inputs["Emission Color"].default_value = (color[0] * 1.6, color[1] * 1.2, color[2] * 0.6, 1.0)
            b.inputs["Emission Strength"].default_value = emis
        except Exception:
            pass
    if bump > 0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.6
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = max(0.05, rough - 0.07)
        ramp.inputs["To Max"].default_value = min(1.0, rough + 0.09)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], b.inputs["Roughness"])
    return m


KM = {
    "gold": pr_mat("karna_gold", (0.80, 0.53, 0.16), rough=0.34, metal=1.0, bump=0.035, bump_scale=60),
    "gold_bright": pr_mat("karna_gold_bright", (0.95, 0.68, 0.20), rough=0.40, metal=0.65, bump=0.02),
    "gold_dark": pr_mat("karna_gold_dark", (0.52, 0.31, 0.08), rough=0.42, metal=1.0, bump=0.14, bump_scale=45),
    "red": pr_mat("karna_red_lacquer", (0.34, 0.016, 0.020), rough=0.46, coat=0.22, bump=0.14, bump_scale=42),
    "red_cloth": pr_mat("karna_red_cloth", (0.40, 0.028, 0.032), rough=0.88, bump=0.45, bump_scale=170),
    "red_dark": pr_mat("karna_red_dark", (0.19, 0.010, 0.012), rough=0.55, bump=0.14, bump_scale=42),
    "white_cloth": pr_mat("karna_white_dhoti", (0.80, 0.76, 0.68), rough=0.92, bump=0.50, bump_scale=190),
    "leather": pr_mat("karna_leather", (0.10, 0.048, 0.028), rough=0.62, bump=0.30, bump_scale=38),
    "leather_dark": pr_mat("karna_leather_dark", (0.052, 0.030, 0.019), rough=0.66, bump=0.30, bump_scale=38),
    "hair": pr_mat("karna_hair", (0.016, 0.012, 0.011), rough=0.48, bump=0.22, bump_scale=95),
    "brow": pr_mat("karna_brow", (0.026, 0.019, 0.015), rough=0.62, bump=0.22, bump_scale=95),
    "bow": pr_mat("karna_bow", (0.075, 0.040, 0.022), rough=0.38, coat=0.30, bump=0.10, bump_scale=55),
    "string": pr_mat("karna_bowstring", (0.74, 0.70, 0.58), rough=0.62),
    "wood": pr_mat("karna_arrow_shaft", (0.33, 0.21, 0.10), rough=0.55),
    "fletch": pr_mat("karna_fletch", (0.62, 0.58, 0.52), rough=0.80),
    "sole": pr_mat("karna_sole", (0.032, 0.026, 0.021), rough=0.86),
    "ground": pr_mat("karna_ground", (0.40, 0.34, 0.27), rough=0.95),
}
GOLD = KM["gold"]
GOLD_B = KM["gold_bright"]
GOLD_D = KM["gold_dark"]
RED = KM["red"]
RED_C = KM["red_cloth"]
RED_D = KM["red_dark"]
WHITE = KM["white_cloth"]
LEATHER = KM["leather"]
LEATHER_D = KM["leather_dark"]
HAIR = KM["hair"]
BOWM = KM["bow"]

step("reshape", reshape_body)
step("dark skin", dark_skin)
step("prop bones", add_prop_bones)
