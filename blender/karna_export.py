"""Karna v1 export: exact height, feet on the ground, phone-sized mesh, GLB with clips."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json
import struct
from karna_core import *  # noqa: F401,F403
from arjuna_export import make_all_skinned, shrink_images  # noqa: F401

TRI_BUDGET = int(os.environ.get("TRI_BUDGET", "19500"))
KEEP_UV = ("SuperHero_Male", "Eyes")


def mesh_objects():
    return [o for o in scene.objects if o.type == "MESH" and o.name != "GroundPlane"]


def normalize_height(target=TARGET_HEIGHT):
    """Scale the whole figure so the feet stand on z=0 and the top reaches `target`."""
    objs = mesh_objects()
    zs = [v.co.z for o in objs for v in o.data.vertices]
    lo, hi = min(zs), max(zs)
    low = sorted((min(v.co.z for v in o.data.vertices), o.name) for o in objs)[:4]
    high = sorted((max(v.co.z for v in o.data.vertices), o.name) for o in objs)[-4:]
    log("lowest verts", [(round(a, 3), b) for a, b in low], "highest", [(round(a, 3), b) for a, b in high])
    s = target / (hi - lo)
    for o in objs:
        for v in o.data.vertices:
            v.co = (v.co.x * s, v.co.y * s, (v.co.z - lo) * s)
        o.data.update()
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm.data.edit_bones:
        eb.head = (eb.head.x * s, eb.head.y * s, (eb.head.z - lo) * s)
        eb.tail = (eb.tail.x * s, eb.tail.y * s, (eb.tail.z - lo) * s)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    top = max(v.co.z for o in mesh_objects() for v in o.data.vertices)
    bot = min(v.co.z for o in mesh_objects() for v in o.data.vertices)
    log("height normalized: bottom", round(bot, 4), "top", round(top, 4), "scale", round(s, 4))


def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def merge_by_material():
    """Merge meshes that share one material, so the GLB has few draw calls."""
    meshes = mesh_objects()
    for o in meshes:
        if o.name in KEEP_UV:
            while len(o.data.uv_layers) > 1:
                o.data.uv_layers.remove(o.data.uv_layers[-1])
            while len(o.data.color_attributes) > 1:
                o.data.color_attributes.remove(o.data.color_attributes[-1])
            continue
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        while o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[0])
    groups = {}
    for o in meshes:
        mats = [m for m in o.data.materials if m is not None]
        if o.name in KEEP_UV or len(mats) != 1:
            groups[("keep", o.name)] = [o]
        else:
            groups.setdefault(("mat", mats[0].name), []).append(o)
    out = []
    for key, objs in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        out.append(objs[0])
    log("merged", len(meshes), "meshes into", len(out))
    return out


def decimate(o, ratio):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = ratio
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    o.data.validate(verbose=False)


def lighten():
    """Take the pipe-built trims down before the merge, so the budget pass keeps their shape."""
    saved = 0
    for o in list(scene.objects):
        if o.type != "MESH" or not o.name.endswith("_trim"):
            continue
        before = tri_count(o)
        if before > 240:
            decimate(o, 0.34)
            saved += before - tri_count(o)
    log("trim lightening saved", saved, "tris")


def pack_for_phone():
    """Keep the body and the fine props, cut the rest of the meshes to the tri budget."""
    objs = mesh_objects()
    total = sum(tri_count(o) for o in objs)
    log("triangles before packing", total, "budget", TRI_BUDGET)
    protected = {}
    for o in objs:
        if o.name.startswith("SuperHero_Male"):
            protected[o.name] = 0.78
        elif o.name.startswith("Eyes"):
            protected[o.name] = 1.0
    for name, r in protected.items():
        o = bpy.data.objects.get(name)
        if o is not None and r < 1.0:
            decimate(o, r)
            log("decimate", name, "to", tri_count(o))
    fixed = sum(tri_count(bpy.data.objects[n]) for n in protected if bpy.data.objects.get(n))
    rest_objs = [o for o in mesh_objects() if o.name not in protected]
    rest = sum(tri_count(o) for o in rest_objs)
    f = (TRI_BUDGET - fixed) / max(1, rest)
    f = max(0.07, min(0.80, f))
    log("protected tris", fixed, "rest", rest, "ratio", round(f, 3))
    for o in rest_objs:
        if tri_count(o) > 380:
            before = tri_count(o)
            decimate(o, f)
            log("decimate", o.name, before, "->", tri_count(o))
    total = sum(tri_count(o) for o in mesh_objects())
    for _ in range(4):
        if total <= TRI_BUDGET:
            break
        big = max((o for o in mesh_objects() if o.name not in protected), key=tri_count, default=None)
        if big is None or tri_count(big) < 400:
            break
        decimate(big, max(0.5, (TRI_BUDGET - fixed) / max(1, total - fixed)))
        total = sum(tri_count(o) for o in mesh_objects())
    log("triangles after packing", total)
    return total


def glb_report(path):
    with open(path, "rb") as f:
        f.read(12)
        clen, _ct = struct.unpack("<II", f.read(8))
        j = json.loads(f.read(clen))
        blen, _bt = struct.unpack("<II", f.read(8))
    tris = 0
    for m in j.get("meshes", []):
        for pr in m.get("primitives", []):
            if "indices" in pr:
                tris += j["accessors"][pr["indices"]]["count"] // 3
    anims = []
    for a in j.get("animations", []):
        dur = 0.0
        for s in a.get("samplers", []):
            acc = j["accessors"][s["input"]]
            if "max" in acc:
                dur = max(dur, float(acc["max"][0]))
        anims.append((a.get("name"), round(dur, 2)))
    total_mb = (clen + blen + 28) / 1e6
    log("GLB", path, "| MB", round(total_mb, 2), "| tris", tris, "| meshes", len(j.get("meshes", [])),
        "| materials", len(j.get("materials", [])))
    log("GLB animations", anims)
    return tris, anims


def export_model(path):
    bpy.ops.object.select_all(action="DESELECT")
    log("scene objects", sorted((o.name, o.type) for o in scene.objects))
    for o in scene.objects:
        if o.type in ("MESH", "ARMATURE"):
            o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(path),
        export_format="GLB",
        use_selection=True,
        export_morph=False,
        export_skins=True,
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_frame_range=False,
        export_anim_slide_to_zero=True,
        export_bake_animation=False,
        export_anim_single_armature=True,
        export_force_sampling=True,
        export_optimize_animation_size=True,
        export_image_format="AUTO",
        export_normals=True,
        export_tangents=False,
    )
    log("EXPORTED", path)
    return glb_report(path)
