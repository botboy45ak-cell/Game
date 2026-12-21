"""Jayadratha v1 parts: gold armour plates over a red dhoti, gold pauldrons and bracers, gold greaves,
boots, red sash, a red-lacquer longbow in the left hand, a sword at the belt, a gold helmet with a sun
crest on the front, a short black beard and black brows.

Entry point: blender/build_jayadratha.py.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jayadratha_core import *  # noqa: F401,F403
from jayadratha_core import _bvh, _kd, _body_verts  # noqa: F401
from jayadratha_kit import *  # noqa: F401,F403
from jayadratha_fit import *  # noqa: F401,F403


def ring_tube(name, cx, cy, cz, rx, ry, r, mat, bind=HEAD_BONE, nu=40, nv=8, squash_z=1.0):
    """Elliptical torus (in the XY plane at height cz) with a round tube section."""
    verts, faces = [], []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        ex, ey = rx * math.sin(a), cy - ry * math.cos(a)
        nx, ny = ry * math.sin(a), -rx * math.cos(a)
        ln = math.hypot(nx, ny) or 1.0
        nx, ny = nx / ln, ny / ln
        for j in range(nv):
            b = 2 * math.pi * j / nv
            rr = r * math.cos(b)
            verts.append((ex + nx * rr, ey + ny * rr, cz + r * squash_z * math.sin(b)))
    for i in range(nu):
        for j in range(nv):
            a0 = i * nv + j
            a1 = ((i + 1) % nu) * nv + j
            b0 = i * nv + (j + 1) % nv
            b1 = ((i + 1) % nu) * nv + (j + 1) % nv
            faces.append((a0, a1, b1, b0))
    o = mesh_obj(name, verts, faces, mat)
    smooth(o)
    if bind == "deform":
        skin_to_armature(o)
    elif bind:
        attach(o, bind)
    return o


# ---------------------------------------------------------------- cloth hull around the legs/hips
N_A = 32
Z_LO, Z_HI, Z_STEP = 0.24, 1.12, 0.03
_CX, _CY = 0.0, 0.02
_HULL = None


def _hull_table():
    """Radial hull of the lower body (hips + legs, arms excluded): max radius per angle and height."""
    global _HULL
    if _HULL is not None:
        return _HULL
    zs = [Z_LO + i * Z_STEP for i in range(int(round((Z_HI - Z_LO) / Z_STEP)) + 1)]
    pts = [p for p in _body_verts if abs(p.x) < 0.20]
    tab = []
    for z in zs:
        sel = [p for p in pts if abs(p.z - z) <= 0.040 and (z < 0.88 or p.y > -0.175)]
        row = [None] * N_A
        for p in sel:
            ang = math.atan2(p.x - _CX, -(_CY - p.y))
            r = math.hypot(p.x - _CX, p.y - _CY)
            for j in range(N_A):
                ca = 2 * math.pi * j / N_A
                da = abs((ang - ca + math.pi) % (2 * math.pi) - math.pi)
                if da < math.pi / N_A * 1.2 and (row[j] is None or r > row[j]):
                    row[j] = r
        for _ in range(N_A):
            for i in range(N_A):
                if row[i] is None:
                    nb = [row[(i - 1) % N_A], row[(i + 1) % N_A]]
                    nb = [v for v in nb if v is not None]
                    if nb:
                        row[i] = max(nb)
        if all(v is None for v in row):
            row = [0.10] * N_A
        tab.append([v if v is not None else 0.10 for v in row])
    for _ in range(2):
        for j in range(len(tab)):
            r = tab[j]
            tab[j] = [0.25 * r[(i - 1) % N_A] + 0.5 * r[i] + 0.25 * r[(i + 1) % N_A] for i in range(N_A)]
        for i in range(N_A):
            col = [tab[j][i] for j in range(len(tab))]
            for j in range(len(tab)):
                a = col[max(0, j - 1)]
                c = col[min(len(tab) - 1, j + 1)]
                tab[j][i] = 0.25 * a + 0.5 * col[j] + 0.25 * c
    _HULL = (zs, tab)
    return _HULL


def hull_r(ang, z):
    zs, tab = _hull_table()
    t = (z - Z_LO) / Z_STEP
    j0 = max(0, min(len(zs) - 2, int(math.floor(t))))
    fz = clamp01(t - j0)
    a = (ang / (2 * math.pi)) % 1.0 * N_A
    i0 = int(math.floor(a)) % N_A
    ia = (i0 + 1) % N_A
    fa = a - math.floor(a)

    def at(j):
        return tab[j][i0] * (1 - fa) + tab[j][ia] * fa

    return at(j0) * (1 - fz) + at(j0 + 1) * fz


# ---------------------------------------------------------------- boots and greaves
def build_legs():
    for sx in (-1.0, 1.0):
        cx, cy, ymin, ymax = foot_bounds(sx)
        # knee-high leather boot: full foot cover, sole, then a shaft up under the dhoti
        ytoe = ymin + 0.34 * (ymax - ymin)      # the toe box covers the toes
        shell(f"Boot_{int(sx)}",
              lambda c, n, sx=sx, ytoe=ytoe: c.z <= 0.100 and 0.0 < c.x * sx < 0.26,
              gap=0.013, thick=0.007, mat=M["boot"], trim=False, pre_smooth=1)
        # rounded toe box in front of the ankle (the kit foot has bare toes; a boot must not)
        tlen = max(0.02, 0.5 * (ymax - ymin))
        attach(prim("sphere", f"BootToe_{int(sx)}", M["boot"],
                    pos=(cx, ytoe - 0.020, 0.040), scale=(0.050, tlen * 0.80, 0.042), seg=18, rings=10),
               "foot_r" if sx < 0 else "foot_l")
        cx0, cy0 = leg_axis(sx, 0.05)
        cx1, cy1 = leg_axis(sx, 0.48)
        axis_band(f"BootShaft_{int(sx)}", Vector((cx0, cy0, 0.02)), Vector((cx1, cy1, 0.48)),
                  0.0, 1.0, 0.009, M["boot"], thick=0.006, nseg=26, rows=5, trim=False, max_r=0.14)
        rx = 0.5 * (max(v.x for v in _body_verts if v.z < 0.05 and v.x * sx > 0)
                    - min(v.x for v in _body_verts if v.z < 0.05 and v.x * sx > 0)) + 0.014
        ry = 0.5 * (ymax - ymin) + 0.014
        sole = prim("cyl", f"BootSole_{int(sx)}", M["sole"], pos=(cx, cy, 0.006), scale=(rx, ry, 0.012),
                    r1=1.0, r2=1.0, seg=20, bevel=0.002)
        attach(sole, "foot_r" if sx < 0 else "foot_l")
        axis_band(f"BootCuff_{int(sx)}", Vector((cx0, cy0, 0.02)), Vector((cx1, cy1, 0.48)),
                  0.94, 1.0, 0.015, LEATH_D, thick=0.004, nseg=24, rows=1, trim=False, max_r=0.15)

        # silver greave over the shin of the boot, below the dhoti hem
        shell(f"Greave_{int(sx)}",
              lambda c, n, sx=sx: GREAVE_LO <= c.z <= GREAVE_HI and c.x * sx > 0.02 and c.y < 0.105
              and abs(c.x) < 0.235 and not is_arm(c, 0.06),
              gap=0.024, thick=0.006, mat=SIL, trim=True, trim_w=0.0045, trim_mat=G,
              boundary_smooth=6)
        axis_band(f"GreaveStrap_{int(sx)}", Vector((cx0, cy0, 0.02)), Vector((cx1, cy1, 0.48)),
                  0.42, 0.52, 0.023, LEATH_D, thick=0.004, nseg=24, rows=1, trim=False, max_r=0.15)


# ---------------------------------------------------------------- dhoti, hem, belt
DH_TOP, DH_BOT = 1.215, 0.375
GREAVE_LO, GREAVE_HI = 0.165, 0.390
ADD_LOCKS = True


def hull_r_max(ang, z):
    """Widest hull radius in a small window, so the cloth keeps clear of the legs."""
    best = 0.0
    for da in (-0.10, -0.05, 0.0, 0.05, 0.10):
        for dz in (-0.030, 0.0, 0.030, 0.060):
            best = max(best, hull_r(ang + da, z + dz))
    return best


def _dh_radius(ang, z):
    t = clamp01((z - DH_BOT) / (DH_TOP - DH_BOT))       # 0 hem, 1 waist
    loose = 0.010 + 0.008 * (1.0 - t) ** 1.15
    folds = (1.0 - t) ** 1.2 * (0.008 + 0.010 * math.cos(ang * 8.0 + 0.5)
                                + 0.006 * math.cos(ang * 13.0 + 2.3))
    knee = 0.007 * math.exp(-((z - 0.50) / 0.06) ** 2)
    low = 0.008 * clamp01((0.45 - z) / 0.10)
    return hull_r_max(ang, z) + loose + folds + knee + low


def build_dhoti():
    def hem_dip(ang):
        return 0.009 * math.cos(ang * 5.0 + 0.9) + 0.005 * math.cos(ang * 11.0)

    def dhoti_pt(u, v):
        ang = 2 * math.pi * u
        z = DH_TOP + (DH_BOT + hem_dip(ang) - DH_TOP) * v
        r = _dh_radius(ang, z)
        return Vector((_CX + r * math.sin(ang), _CY - r * math.cos(ang), z))

    grid("Dhoti", dhoti_pt, 64, 14, CLOTH, gap=0.0, thick=0.006, bind="deform", trim=True, trim_w=0.0040,
         trim_mat=PALE, axis_fn=lambda c: Vector((_CX, _CY, c.z)))

    # pale gold hem band around the bottom edge
    def hem_band(u, v):
        ang = 2 * math.pi * u
        z = DH_BOT + hem_dip(ang) + 0.026 * v
        r = _dh_radius(ang, z) + 0.0055
        return Vector((_CX + r * math.sin(ang), _CY - r * math.cos(ang), z))

    grid("DhotiHem", hem_band, 64, 2, PALE, gap=0.0, thick=0.0030, bind="deform", trim=False,
         axis_fn=lambda c: Vector((_CX, _CY, c.z)))

    # leather belt over the waist of the dhoti, thin gold edges
    shell_band("Belt", 1.080, 1.158, 0.030, 0.010, LEATH, keep_x=0.30, trim=True, trim_w=0.0030,
               trim_mat=G, arm_margin=0.045)


# ---------------------------------------------------------------- torso plate, gorget, pauldrons
def build_torso():
    def torso(c, n):
        if is_arm(c, 0.050):
            return False
        if c.z > 1.475:
            return False
        if c.z > 1.440 and abs(c.x) < 0.082 and c.y < 0.05:
            return False
        return True

    shell("Cuirass", lambda c, n: torso(c, n) and 1.205 <= c.z <= 1.475,
          gap=0.013, thick=0.008, mat=SIL, trim=True, trim_w=0.0050, trim_mat=G, boundary_smooth=10)
    # lapped lower band of the same plate over the waist
    shell("CuirassLap", lambda c, n: torso(c, n) and 1.150 <= c.z <= 1.240,
          gap=0.024, thick=0.008, mat=SIL_D, trim=True, trim_w=0.0044, trim_mat=G, boundary_smooth=8)
    # plain gorget around the base of the neck
    shell("Gorget",
          lambda c, n: 1.430 <= c.z <= 1.535 and abs(c.x) < 0.118,
          gap=0.016, thick=0.007, mat=SIL, trim=True, trim_w=0.0045, trim_mat=G, boundary_smooth=8)


def pauldron_frame(sx):
    top_z = max((v.z for v in _body_verts if v.x * sx > 0.17 and 1.38 < v.z < 1.58), default=1.50)
    S = Vector((sx * 0.224, 0.062, top_z - 0.044))
    e3 = Vector((sx * 0.56, 0.0, 0.83)).normalized()
    e1 = Vector((sx * 0.91, 0.0, -0.42)).normalized()
    e2 = Vector((0.0, 1.0, 0.0))
    return S, e1, e2, e3


def pauldron_cap(name, sx, theta0, theta1, radius, mat):
    """Spherical shoulder cap centered on the shoulder joint (two lapped lames)."""
    S, e1, e2, e3 = pauldron_frame(sx)

    def pt(u, v):
        phi = 2 * math.pi * u * 1.02
        th = theta0 + (theta1 - theta0) * v
        rr = radius * (1.0 + 0.08 * (th / 1.6) ** 2)
        return S + (e3 * math.cos(th) + (e1 * math.cos(phi) + e2 * math.sin(phi)) * math.sin(th)) * rr

    return grid(name, pt, 24, 4, mat, gap=0.0, thick=0.008, bind="deform", trim=True, trim_w=0.0045,
                trim_iters=1, boundary_smooth=8, axis_fn=lambda c, S=S: S)


def build_arms():
    for sx in (1.0, -1.0):
        pauldron_cap(f"Pauldron_{int(sx)}_0", sx, 0.12, 1.05, 0.088, SIL)
        pauldron_cap(f"Pauldron_{int(sx)}_1", sx, 0.75, 1.55, 0.099, SIL)

        # silver arm guard on the forearm
        side = "l" if sx > 0 else "r"

        def fore(c, n, sx=sx):
            if c.x * sx < 0:
                return False
            t, radial = seg_info(c, EL[sx], WR[sx])
            return 0.14 <= t <= 0.92 and radial < 0.085

        shell(f"Bracer_{side}", fore, gap=0.010, thick=0.007, mat=SIL, trim=True, trim_w=0.0042,
              trim_mat=G, boundary_smooth=6)


# ---------------------------------------------------------------- sash and quiver strap
def front_strap(name, p0, p1, halfwidth, gap, mat, mat_trim=None, trim_w=0.0028, nu=4, nv=12):
    """Cloth strip lying on the front of the torso from p0 to p1 (x, z pairs)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    perp = Vector((-d.y, d.x)).normalized()

    def pt(u, v):
        c = p0 + d * v
        w = halfwidth * (1.0 - 0.18 * v)
        x = c.x + perp.x * w * (u * 2 - 1)
        z = c.y + perp.y * w * (u * 2 - 1)
        return Vector((x, front_y_or(x, z) - gap, z))

    return grid(name, pt, nu, nv, mat, gap=0.0, thick=0.004, bind="deform", trim=True, trim_w=trim_w,
                trim_mat=mat_trim or G, trim_iters=1, axis_fn=lambda c: Vector((0.0, 0.0, c.z)),
                boundary_smooth=1)


def build_straps():
    # red sash across the chest, from the right shoulder down to the left waist, gold edged
    front_strap("Sash", (-0.120, 1.430), (0.160, 1.020), 0.026, 0.030, PALE, mat_trim=G, trim_w=0.0024)


# ---------------------------------------------------------------- long unstrung bow in the left hand
def build_bow():
    grip = (WR[1.0] + HEND[1.0]) * 0.5
    center = Vector((grip.x + 0.018, grip.y - 0.030, grip.z + 0.010))
    e_s = Vector((0.12, 0.0, 0.993)).normalized()      # mostly vertical, slight lean
    e_u = Vector((0.950, 0.300, -0.10)).normalized()   # curve away from the body, a little toward camera
    L = 0.800

    def bow_u(s):
        a = abs(s) / L
        return 0.125 * a ** 1.9 - 0.060 * max(0.0, (a - 0.82) / 0.18) ** 1.4

    N = 41
    pts, radii = [], []
    for i in range(N):
        s = -L + 2 * L * i / (N - 1)
        a = abs(s) / L
        pts.append(center + e_s * s + e_u * bow_u(s))
        radii.append(0.80 + 0.55 * math.exp(-((a - 0.08) / 0.14) ** 2)
                     - 0.42 * max(0.0, (a - 0.62) / 0.38))
    curve_tube("Longbow", pts, radii, 0.0190, M["wood"], bind="hand_l", res=2, ures=2)

    for sgn in (-1, 1):
        tp = center + e_s * (sgn * L) + e_u * bow_u(sgn * L)
        d = e_s * sgn
        attach(prim("sphere", f"BowTip_{sgn}", SIL, pos=tp, rot=zquat(d), scale=(0.0115, 0.0115, 0.024),
                    seg=12), "hand_l")
        # silver ferrule just inside the tip
        pf = center + e_s * (sgn * (L - 0.075)) + e_u * bow_u(sgn * (L - 0.075))
        attach(prim("torus", f"BowFerrule_{sgn}", SIL, pos=pf, rot=zquat(d), R=0.0135, r=0.0030, seg=14),
               "hand_l")
    # leather grip wrap where the hand closes
    attach(prim("cyl", "BowGrip", LEATH_D, pos=center, rot=zquat(e_s), scale=(1, 1, 0.120),
                r1=0.0215, r2=0.0215, seg=14), "hand_l")


# ---------------------------------------------------------------- head: gold helmet, sun crest, black beard
def _import_hair(key, name, mat, zsquash=1.0, zanchor="top"):
    cands = sorted(glob.glob(os.path.join(BASE_DIR, "**", f"{key}.gltf"), recursive=True))
    rig = [p for p in cands if "Rigged to Head Bone" in p]
    path = (rig or cands or [None])[0]
    if path is None:
        log("WARNING: missing hairstyle", key)
        return None
    bpy.ops.import_scene.gltf(filepath=path)
    new = list(bpy.context.selected_objects)
    mesh = next((o for o in new if o.type == "MESH" and key.split("_")[0].lower() in o.name.lower()), None)
    mesh = mesh or next((o for o in new if o.type == "MESH"), None)
    h_arm = next((o for o in new if o.type == "ARMATURE"), None)
    mw = mesh.matrix_world.copy()
    for m in list(mesh.modifiers):
        if m.type == "ARMATURE":
            mesh.modifiers.remove(m)
    mesh.parent = None
    mesh.matrix_world = mw
    if h_arm is not None:
        bpy.data.objects.remove(h_arm, do_unlink=True)
    # the kit files ship stray helper meshes (icospheres, a ground plane); drop them
    for o in list(bpy.context.selected_objects):
        if o.type in ("ARMATURE", "MESH") and o != mesh:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.lower().startswith("icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
    mesh.name = name
    mesh.data.materials.clear()
    mesh.data.materials.append(mat)
    smooth(mesh)
    if zsquash != 1.0:
        zs = [v.co.z for v in mesh.data.vertices]
        anchor = max(zs) if zanchor == "top" else min(zs)
        for v in mesh.data.vertices:
            v.co.z = anchor + (v.co.z - anchor) * zsquash
    attach(mesh, HEAD_BONE)
    return mesh


def _beard_and_brows():
    beard = _import_hair("Hair_Beard", "Beard", HAIR, zsquash=0.99, zanchor="top")
    if beard is not None:
        mwb = beard.matrix_world.copy()
        invb = mwb.inverted()
        cen = Vector((0.0, 0.0, 1.665))
        for v in beard.data.vertices:
            w = mwb @ v.co
            anchor = Vector((0.0, 0.0, 1.634))
            w = anchor + (w - anchor) * 0.950        # short beard, trimmed close to the jaw
            d = w - cen
            if d.length > 1e-6:
                w += d.normalized() * 0.0060
            v.co = invb @ w
        beard.data.update()
    brows = _import_hair("Eyebrows_Regular", "Brows", BROW, zsquash=0.86, zanchor="bottom")
    if brows is not None:
        mwb = brows.matrix_world.copy()
        invb = mwb.inverted()
        cen = Vector((0.0, 0.0, 1.716))
        for v in brows.data.vertices:
            w = mwb @ v.co
            # furrowed: inner ends pulled down and in, so the brows scowl
            w.z -= 0.0050 * clamp01(1.0 - abs(w.x) / 0.040)
            d = w - cen
            if d.length > 1e-6:
                w += d.normalized() * 0.0022
            v.co = invb @ w
        brows.data.update()


def build_helmet():
    """Gold helmet: a dome on the skull from the brow line up, a gold rim, and a sun crest on the front."""
    zt = max(p.z for p in _body_verts if p.z < 2.0)                  # top of the skull
    zb = zt - 0.105                                                   # brow line, helmet rim
    band = [p for p in _body_verts if zb - 0.03 < p.z < zb + 0.05]
    xw = max(abs(p.x) for p in band)
    yf, yb = min(p.y for p in band), max(p.y for p in band)
    cy = 0.5 * (yf + yb)
    rx = xw + 0.026
    ry = 0.5 * (yb - yf) + 0.030
    rz = zt - zb + 0.014
    log("helmet frame zt", round(zt, 3), "zb", round(zb, 3), "rx", round(rx, 3), "ry", round(ry, 3))

    TH = math.pi / 2 + 0.10                                           # a little below the rim

    def dome(u, v):
        phi = 2 * math.pi * u
        th = TH * v
        return Vector((rx * math.sin(th) * math.sin(phi),
                       cy - ry * math.sin(th) * math.cos(phi),
                       zb + rz * math.cos(th)))

    grid("Helmet", dome, 56, 14, SIL, gap=0.0, thick=0.007, bind=HEAD_BONE, trim=True, trim_w=0.0032,
         trim_mat=G, trim_iters=1, boundary_smooth=0, axis_fn=lambda c: Vector((0.0, cy, zb)))
    ring_tube("HelmetRim", 0.0, cy, zb - 0.004, rx + 0.002, ry + 0.002, 0.0038, G, bind=HEAD_BONE,
              nu=56, nv=6, squash_z=0.8)

    # sun crest on the front of the dome: gold disc with a red core and twelve rays
    th = 0.98
    n = Vector((0.0, -math.sin(th), math.cos(th))).normalized()
    c = Vector((0.0, cy - ry * math.sin(th), zb + rz * math.cos(th))) + n * 0.011
    t1 = Vector((1.0, 0.0, 0.0))
    t2 = n.cross(t1).normalized()
    attach(prim("cyl", "SunDisc", G, pos=c, rot=zquat(n), scale=(1, 1, 0.006), r1=0.036, r2=0.036, seg=24),
           HEAD_BONE)
    attach(prim("sphere", "SunCore", RED, pos=c + n * 0.002, rot=zquat(n), scale=(0.016, 0.016, 0.006), seg=16),
           HEAD_BONE)
    for k in range(12):
        a = 2 * math.pi * k / 12
        d = t1 * math.cos(a) + t2 * math.sin(a)
        p0 = c + d * 0.040 + n * 0.002
        p1 = c + d * 0.066 + n * 0.002
        attach(seg_between(f"SunRay_{k}", p0, p1, 0.0045, G, seg=8), HEAD_BONE)


def build_head():
    _beard_and_brows()
    build_helmet()


def build_sword():
    """Sword at the belt on the left hip: scabbard hanging down, gold guard and grip, steel bit at the scabbard mouth."""
    b = Vector((0.236, 0.020, 1.100))
    tip = Vector((0.270, -0.035, 0.560))
    attach(seg_between("Scabbard", b, tip, 0.0135, M["leather_dark"], seg=14), PEL)
    attach(prim("cube", "SwordGuard", G, pos=b + Vector((0.0, 0.0, 0.012)),
                scale=(0.052, 0.013, 0.0080)), PEL)
    attach(seg_between("SwordGrip", b + Vector((0.0, 0.0, 0.018)), b + Vector((0.004, 0.0, 0.080)), 0.0120,
                       M["leather_dark"], seg=12), PEL)
    attach(prim("sphere", "SwordPommel", G, pos=b + Vector((0.004, 0.0, 0.086)),
                scale=(0.014, 0.014, 0.014), seg=12), PEL)


for nm, fn in (("legs", build_legs), ("dhoti", build_dhoti), ("torso", build_torso),
               ("arms", build_arms), ("straps", build_straps), ("bow", build_bow),
               ("sword", build_sword), ("head", build_head)):
    step(nm, fn)
