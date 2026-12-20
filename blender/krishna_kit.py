"""Krishna v1 mesh toolkit. Entry point: blender/build_krishna.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from krishna_core import *  # noqa: F401,F403
from krishna_core import _bvh, _kd, _body_verts  # noqa: F401

# ---------------------------------------------------------------- mesh toolkit
def apply_xf(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)


def apply_mod(o, mod):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    o.select_set(False)


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True


def attach(obj, bone_name):
    """Parent obj to a bone, keeping its world placement."""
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


def skin_to_armature(obj):
    """Give obj the body's weights (nearest body vertex) and bind it to the armature."""
    if _kd is None:
        attach(obj, SP2)
        return
    for vg in body.vertex_groups:
        if vg.name not in obj.vertex_groups:
            obj.vertex_groups.new(name=vg.name)
    bverts = body.data.vertices
    for v in obj.data.vertices:
        _co, idx, _dist = _kd.find(v.co)
        for g in bverts[idx].groups:
            obj.vertex_groups[g.group].add([v.index], g.weight, "REPLACE")
    obj.parent = arm
    obj.parent_type = "OBJECT"
    obj.matrix_parent_inverse = Matrix.Identity(4)
    for m in list(obj.modifiers):
        if m.type == "ARMATURE":
            obj.modifiers.remove(m)
    md = obj.modifiers.new("Armature", "ARMATURE")
    md.object = arm


def link(o):
    coll.objects.link(o)
    return o


def mesh_obj(name, verts, faces, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    o = link(bpy.data.objects.new(name, me))
    if mat is not None:
        o.data.materials.append(mat)
    return o


def orient_out(o, axis_fn):
    """Flip faces whose normal points toward the axis (for open grids)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    flip = []
    for f in bm.faces:
        c = f.calc_center_median()
        a = axis_fn(c)
        if f.normal.dot(c - a) < 0:
            flip.append(f)
    if flip:
        bmesh.ops.reverse_faces(bm, faces=flip)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def build_trim(name, bnd, mat, width, target, snap=False, d=0.0, iters=3):
    """bnd: list of ((p0,n0),(p1,n1)). Chain the edges, smooth them, and pipe them."""
    key = lambda q: (round(q.x, 5), round(q.y, 5), round(q.z, 5))
    adj = {}
    pts = {}
    for (p0, n0), (p1, n1) in bnd:
        k0, k1 = key(p0), key(p1)
        if k0 == k1:
            continue
        pts[k0] = (p0, n0)
        pts[k1] = (p1, n1)
        adj.setdefault(k0, []).append(k1)
        adj.setdefault(k1, []).append(k0)
    visited = set()
    chains = []
    starts = [k for k, v in adj.items() if len(v) == 1] + list(adj.keys())
    for st in starts:
        if st in visited:
            continue
        chain = [st]
        visited.add(st)
        cur, prev = st, None
        while True:
            nxt = [n for n in adj[cur] if n != prev and n not in visited]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            chain.append(cur)
            visited.add(cur)
        if len(chain) >= 2:
            chains.append([pts[k] for k in chain])
    if not chains:
        return None
    cdata = bpy.data.curves.new(name, "CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = width
    cdata.bevel_resolution = 1
    cdata.use_fill_caps = True
    for ch in chains:
        ps = [p.copy() for p, _n in ch]
        m = len(ps)
        closed = (ps[0] - ps[-1]).length < 1e-5 or (len(adj[key(ps[0])]) > 1 and len(adj[key(ps[-1])]) > 1)
        for _ in range(iters):
            new = []
            for i in range(m):
                if closed:
                    a = ps[(i - 1) % m]
                    c = ps[(i + 1) % m]
                else:
                    a = ps[max(0, i - 1)]
                    c = ps[min(m - 1, i + 1)]
                new.append(a * 0.25 + ps[i] * 0.5 + c * 0.25)
            ps = new
        ns = [n.copy() for _p, n in ch]
        if snap:
            for i, q in enumerate(ps):
                loc, nrm, _idx, _dist = _bvh.find_nearest(q)
                if loc is not None:
                    ps[i] = loc + nrm * d
        elif d != 0.0:
            ps = [q + ns[i] * d for i, q in enumerate(ps)]
        sp = cdata.splines.new("POLY")
        sp.points.add(len(ps) - 1)
        for pt, q in zip(sp.points, ps):
            pt.co = (q.x, q.y, q.z, 1.0)
    ob = link(bpy.data.objects.new(name, cdata))
    ob.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.select_set(False)
    smooth(ob)
    if target == "deform":
        skin_to_armature(ob)
    else:
        attach(ob, target)
    return ob


def dress(o, mat, gap, thick, trim=True, trim_w=0.0045, trim_mat=None, trim_filter=None,
          bind="deform", trim_offset=0.0, trim_snap=False, trim_iters=2, boundary_smooth=3):
    """Push the open surface off the skin by gap, solidify it, and add a trim on its border."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    key = lambda q: (round(q.x, 5), round(q.y, 5), round(q.z, 5))
    bverts = {}
    adj = {}
    for e in bm.edges:
        if len(e.link_faces) == 1:
            k0, k1 = key(e.verts[0].co), key(e.verts[1].co)
            if k0 == k1:
                continue
            bverts[k0] = e.verts[0]
            bverts[k1] = e.verts[1]
            adj.setdefault(k0, []).append(k1)
            adj.setdefault(k1, []).append(k0)
    # relax the cut edge so plates get a clean outline instead of a stair-step
    for _ in range(boundary_smooth):
        new = {}
        for k, v in bverts.items():
            nb = adj.get(k, [])
            if not nb:
                new[k] = v.co.copy()
                continue
            avg = Vector((0, 0, 0))
            for nk in nb:
                avg += bverts[nk].co
            avg /= len(nb)
            new[k] = v.co * 0.45 + avg * 0.55
        for k, v in bverts.items():
            v.co = new[k]
    bm.normal_update()
    bnd = []
    for e in bm.edges:
        if len(e.link_faces) == 1 and (e.verts[0] in bverts.values()):
            bnd.append(((e.verts[0].co.copy(), e.verts[0].normal.copy()),
                        (e.verts[1].co.copy(), e.verts[1].normal.copy())))
    for v in bm.verts:
        v.co = v.co + v.normal * gap
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    o.data.materials.clear()
    o.data.materials.append(mat)
    smooth(o)
    if thick > 0:
        mod = o.modifiers.new("sol", "SOLIDIFY")
        mod.thickness = thick
        mod.offset = 1.0
        mod.use_rim = True
        apply_mod(o, mod)
    if bind == "deform":
        skin_to_armature(o)
    elif bind:
        attach(o, bind)
    if trim and bnd:
        segs = []
        for (p0, n0), (p1, n1) in bnd:
            mid = (p0 + p1) / 2
            if trim_filter is not None and not trim_filter(mid, (n0 + n1).normalized()):
                continue
            segs.append(((p0, n0), (p1, n1)))
        if segs:
            build_trim(o.name + "_trim", segs, trim_mat or G, trim_w, bind, snap=trim_snap,
                       d=gap + thick + trim_offset, iters=trim_iters)
    return o


def shell(name, keep, gap, thick, mat, bind="deform", trim=True, pre_smooth=0, **kw):
    """Cut a plate out of a copy of the body mesh where keep(center, normal) is true."""
    o = body.copy()
    o.data = body.data.copy()
    o.name = name
    o.data.name = name
    link(o)
    for m in list(o.modifiers):
        if m.type == "ARMATURE":
            o.modifiers.remove(m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    kill = [f for f in bm.faces if not keep(f.calc_center_median(), f.normal)]
    if len(kill) == len(bm.faces):
        bm.free()
        bpy.data.objects.remove(o, do_unlink=True)
        log("WARNING: empty shell", name)
        return None
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    for _ in range(pre_smooth):
        bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=0.5, use_axis_x=True, use_axis_y=True,
                              use_axis_z=True)
    bm.to_mesh(o.data)
    bm.free()
    bb = [v.co for v in o.data.vertices]
    log("shell", name, "verts", len(bb), "z", round(min(q.z for q in bb), 3), round(max(q.z for q in bb), 3),
        "y", round(min(q.y for q in bb), 3), round(max(q.y for q in bb), 3))
    return dress(o, mat, gap, thick, trim=trim, bind=bind, **kw)


def grid(name, pt_fn, nu, nv, mat, gap, thick, axis_fn=None, bind=SP2, trim=True, **kw):
    verts = []
    faces = []
    for i in range(nu + 1):
        for j in range(nv + 1):
            verts.append(pt_fn(i / nu, j / nv))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            b = (i + 1) * (nv + 1) + j
            faces.append((a, b, b + 1, a + 1))
    o = mesh_obj(name, verts, faces, mat)
    if axis_fn is not None:
        orient_out(o, axis_fn)
    kw.setdefault("trim_snap", False)
    kw.setdefault("trim_iters", 1)
    kw.setdefault("boundary_smooth", 0)
    return dress(o, mat, gap, thick, trim=trim, bind=bind, **kw)


def prim(kind, name, mat, pos=(0, 0, 0), rot=None, scale=(1, 1, 1), bevel=0.0, **kw):
    bm = bmesh.new()
    if kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=kw.get("seg", 18), v_segments=kw.get("rings", 10), radius=1.0)
    elif kind == "cyl":
        r1 = kw.get("r1", 1.0)
        r2 = kw.get("r2", r1)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=kw.get("seg", 16),
                              radius1=r1, radius2=r2, depth=1.0)
    elif kind == "cube":
        bmesh.ops.create_cube(bm, size=1.0)
    elif kind == "torus":
        R_, r_ = kw.get("R", 1.0), kw.get("r", 0.1)
        su, sv = kw.get("seg", 24), kw.get("mseg", 6)
        vs, fs = [], []
        for i in range(su):
            a = 2 * math.pi * i / su
            for j in range(sv):
                b = 2 * math.pi * j / sv
                vs.append(((R_ + r_ * math.cos(b)) * math.cos(a), (R_ + r_ * math.cos(b)) * math.sin(a),
                           r_ * math.sin(b)))
        for i in range(su):
            for j in range(sv):
                a0 = i * sv + j
                a1 = ((i + 1) % su) * sv + j
                b0 = i * sv + (j + 1) % sv
                b1 = ((i + 1) % su) * sv + (j + 1) % sv
                fs.append((a0, a1, b1, b0))
        me = bpy.data.meshes.new(name)
        me.from_pydata(vs, [], fs)
        me.update()
        bm.free()
        o = link(bpy.data.objects.new(name, me))
        o.data.materials.append(mat)
        o.rotation_mode = "QUATERNION"
        if rot is not None:
            o.rotation_quaternion = (rot if isinstance(rot, Quaternion) else
                                     rot.to_quaternion() if isinstance(rot, Matrix) else Euler(rot).to_quaternion())
        o.location = pos
        o.scale = scale
        apply_xf(o)
        smooth(o)
        return o
    else:
        raise ValueError(kind)
    rq = None if rot is None else (rot if isinstance(rot, Quaternion) else
                                   rot.to_quaternion() if isinstance(rot, Matrix) else Euler(rot).to_quaternion())
    mx = Matrix.LocRotScale(Vector(pos), rq, Vector(scale))
    bmesh.ops.transform(bm, matrix=mx, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.data.materials.append(mat)
    smooth(o)
    if bevel > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
        apply_mod(o, b)
        smooth(o)
    return o


def zquat(direction):
    return Vector((0, 0, 1)).rotation_difference(Vector(direction).normalized())


def seg_between(name, p0, p1, r, mat, kind="cyl", r2=None, bevel=0.0, seg=16):
    d = p1 - p0
    q = zquat(d)
    if kind == "torus":
        return prim("torus", name, mat, pos=(p0 + p1) / 2, rot=q, scale=(1, 1, 1),
                    R=r, r=r2 or 0.01, seg=seg)
    return prim("cyl", name, mat, pos=(p0 + p1) / 2, rot=q, scale=(1, 1, d.length), r1=r, r2=r2 or r,
                seg=seg, bevel=bevel)


def curve_tube(name, pts, radii, bevel, mat, bind=None, res=2, ures=3):
    cdata = bpy.data.curves.new(name, "CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = bevel
    cdata.bevel_resolution = res
    cdata.resolution_u = ures
    cdata.use_fill_caps = True
    sp = cdata.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, c, r in zip(sp.points, pts, radii):
        p.co = (c[0], c[1], c[2], 1.0)
        p.radius = r
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    sp.resolution_u = ures
    ob = link(bpy.data.objects.new(name, cdata))
    ob.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.select_set(False)
    smooth(ob)
    if bind == "deform":
        skin_to_armature(ob)
    elif bind:
        attach(ob, bind)
    return ob


# ---------------------------------------------------------------- Krishna helpers
def multi_sphere(name, items, mat, seg=10, rings=6):
    """One mesh made of many ellipsoids. items: (center, radius) or (center, radius, scale, quat)."""
    bm = bmesh.new()
    for it in items:
        c, r = it[0], it[1]
        sc = it[2] if len(it) > 2 and it[2] is not None else None
        q = it[3] if len(it) > 3 else None
        m4 = Matrix.LocRotScale(Vector(c), q, Vector(sc) if sc is not None else Vector((r, r, r)))
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0, matrix=m4)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.data.materials.append(mat)
    smooth(o)
    return o


def disc_plate(name, center, u, v, n, ru, rv, mat, dome=0.0015, seg=18, rings=3, thick=0.0, bind=HEAD_BONE):
    """Lens/ellipse plate centered at center, axes u*ru and v*rv, domed along n."""
    u = Vector(u).normalized()
    v = Vector(v).normalized()
    n = Vector(n).normalized()
    verts = [Vector(center) + n * dome]
    for r_i in range(1, rings + 1):
        rr = r_i / rings
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append(Vector(center) + u * (ru * rr * math.cos(a)) + v * (rv * rr * math.sin(a))
                         + n * (dome * (1.0 - rr * rr)))
    faces = []
    for i in range(seg):
        faces.append((0, 1 + i, 1 + (i + 1) % seg))
    for r_i in range(1, rings):
        base0 = 1 + (r_i - 1) * seg
        base1 = 1 + r_i * seg
        for i in range(seg):
            a0 = base0 + i
            a1 = base0 + (i + 1) % seg
            b0 = base1 + i
            b1 = base1 + (i + 1) % seg
            faces.append((a0, b0, b1, a1))
    # fix winding so the face normal points along n
    o = mesh_obj(name, verts, faces, mat)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    if len(bm.faces) > 0 and bm.faces[0].normal.dot(n) < 0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()
    smooth(o)
    if thick > 0:
        mod = o.modifiers.new("sol", "SOLIDIFY")
        mod.thickness = thick
        mod.offset = 0.0
        apply_mod(o, mod)
    if bind == "deform":
        skin_to_armature(o)
    elif bind:
        attach(o, bind)
    return o


def lean_tube(name, p0, p1, r0, r1, mat, seg=10, bind=None):
    """Tapered cylinder between two points."""
    d = p1 - p0
    o = prim("cyl", name, mat, pos=(p0 + p1) / 2, rot=zquat(d), scale=(1, 1, max(1e-5, d.length)),
             r1=r0, r2=r1, seg=seg)
    if bind == "deform":
        skin_to_armature(o)
    elif bind:
        attach(o, bind)
    return o
