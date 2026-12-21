"""Drona v1 parts: white dhoti, bronze heart guard, cream shawl, sandals, staff, short bow,
grey hair and beard.

Entry point: blender/build_drona.py.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drona_core import *  # noqa: F401,F403
from drona_core import _bvh, _kd, _body_verts  # noqa: F401
from drona_kit import *  # noqa: F401,F403
from drona_fit import *  # noqa: F401,F403


BRONZE = pr_mat("bronze_chest", (0.60, 0.45, 0.26), rough=0.42, metal=0.6, bump=0.03, bump_scale=50)
CREAM = pr_mat("shawl_cream", (0.84, 0.79, 0.68), rough=0.78, bump=0.18, bump_scale=160)
SANDAL = pr_mat("sandal_brown", (0.22, 0.15, 0.10), rough=0.70, bump=0.20, bump_scale=45)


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
def build_sandals():
    """Dark sandals: a thin sole under each foot and two straps over the instep."""
    for sx in (1.0, -1.0):
        shell(f"Sandal_{int(sx)}", lambda c, n, sx=sx: c.z <= 0.035 and 0.0 < c.x * sx < 0.26,
              gap=0.008, thick=0.008, mat=SANDAL, trim=False, pre_smooth=1)
        cx, cy, ymin, ymax = foot_bounds(sx)
        for k, f in enumerate((0.30, 0.62)):
            yy = ymin + f * (ymax - ymin)
            pts, rad = [], []
            for i in range(7):
                x = sx * (0.02 + 0.010 * i)
                z = (top_z(x, yy) or 0.07) + 0.004
                pts.append((x, yy, z))
                rad.append(1.0)
            curve_tube(f"Strap_{int(sx)}_{k}", pts, rad, 0.0042, SANDAL, bind="deform", res=2, ures=2)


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




# ---------------------------------------------------------------- torso
def build_torso():
    """Bronze heart guard on the chest (character's left), fitted to the front surface."""
    # smaller, rounded boss on the chest: a soft-edged plate with no gold frame
    shell("HeartGuard", lambda c, n: 1.165 <= c.z <= 1.300 and 0.025 <= c.x <= 0.135
          and n.y < -0.35 and not is_arm(c, 0.05),
          gap=0.009, thick=0.008, mat=BRONZE, trim=False, boundary_smooth=16)


def build_shawl():
    """Cream shawl over both shoulders, across the top of the chest above the heart guard,
    and draped down the back. Shaped by the body surface, so it fits the shoulders."""
    def shawl(c, n):
        if is_arm(c, 0.050):
            return False
        front = n.y < -0.35
        if front and c.z < 1.46 and abs(c.x) < 0.16:      # keep the chest and guard clear
            return False
        top = 1.34 <= c.z <= 1.52 and 0.04 <= abs(c.x) <= 0.22
        back_drape = n.y > 0.35 and 0.98 <= c.z <= 1.50 and abs(c.x) < 0.20
        return top or back_drape

    # a thin flat cloth over the shoulders and down the back: no gold frame, soft edges
    shell("Shawl", shawl, gap=0.008, thick=0.005, mat=CREAM, trim=False, boundary_smooth=10)


# ---------------------------------------------------------------- staff and short bow
def build_bow():
    """Plain staff in the left hand, planted by the left foot; short unstrung bow on the back."""
    grip = (WR[1.0] + HEND[1.0]) * 0.5
    sx_, sy_ = grip.x + 0.01, grip.y - 0.06
    curve_tube("Staff", [(sx_, sy_, 0.0), (sx_, sy_, 0.60), (sx_, sy_, 1.20), (sx_, sy_, 1.70)],
               [1.0, 1.0, 1.0, 1.0], 0.0170, M["wood"], bind="hand_l", res=2, ures=2)

    pts, rad = [], []
    for i in range(13):
        t = -1 + 2 * i / 12
        z = 1.12 + 0.26 * t
        x = -0.10 + 0.04 * t
        y = back_y_or(x, z) + 0.060 + 0.070 * (1 - t * t)   # bulges out from the back
        pts.append((x, y, z))
        rad.append(1.0)
    curve_tube("ShortBow", pts, rad, 0.0160, M["wood"], bind="deform", res=2, ures=2)


# ---------------------------------------------------------------- head: grey hair, short beard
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


def _head_frame(z0, z1, pad=0.010):
    pts = [v.co for v in body.data.vertices if z0 < v.co.z < z1]
    xh = max(abs(p.x) for p in pts)
    yf = min(p.y for p in pts)
    yb = max(p.y for p in pts)
    return xh + pad, 0.5 * (yb - yf) + pad, 0.5 * (yf + yb)


def build_head():
    cap = _import_hair("Hair_SimpleParted", "HairCap", HAIR)
    if cap is not None:
        # lift the front of the cap off the brow so the forehead and the circlet show
        mw = cap.matrix_world.copy()
        inv = mw.inverted()
        for v in cap.data.vertices:
            w = mw @ v.co
            if w.y < 0.030 and w.z < 1.800:
                t = clamp01((1.800 - w.z) / 0.075)
                w.y += 0.005 * t
                w.z += 0.004 * t
                # a soft widow's peak in the middle of the hairline
                w.z -= 0.012 * t * math.exp(-((w.x / 0.026) ** 2))
            if w.y > 0.010 and w.z < 1.735:      # narrow the nape so the hair is not a hood
                k = clamp01((1.735 - w.z) / 0.090)
                w.x *= 1.0 - 0.16 * k
            v.co = inv @ w
        cap.data.update()
    top = max((cap.matrix_world @ v.co).z for v in cap.data.vertices) if cap else 1.84
    log("hair cap top", round(top, 3))
    # short, tidy beard (the kit beard shortened) lifted clear of the skin so it does not z-fight
    beard = _import_hair("Hair_Beard", "Beard", HAIR, zsquash=0.99, zanchor="top")
    if beard is not None:
        mwb = beard.matrix_world.copy()
        invb = mwb.inverted()
        cen = Vector((0.0, 0.0, 1.665))
        for v in beard.data.vertices:
            w = mwb @ v.co
            w.x *= 1.00                       # trimmed closer to the jaw
            anchor = Vector((0.0, 0.0, 1.634))
            w = anchor + (w - anchor) * 0.968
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
            d = w - cen
            if d.length > 1e-6:
                w += d.normalized() * 0.0022
            v.co = invb @ w
        brows.data.update()

    # white hair falling to the shoulders, kept tidy: two forward locks and three behind
    # tidying locks are only added when the kit hair needs help (see ADD_LOCKS)
    for sx in ((-1.0, 1.0) if ADD_LOCKS else ()):
        pts, rad = [], []
        n = 12
        for i in range(n):
            t = i / (n - 1)
            z = 1.778 - 0.186 * t
            x = sx * (0.082 + 0.012 * t + 0.004 * math.sin(t * math.pi * 2.2))
            y = 0.030 + 0.040 * t * t
            pts.append((x, y, z))
            rad.append(0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7)
        rad[-1] = 0.16
        curve_tube(f"SideLock_{int(sx)}", pts, rad, 0.0092, HAIR, bind=HEAD_BONE, res=2, ures=3)
        # a second, shorter lock behind the ear
        pts2, rad2 = [], []
        for i in range(9):
            t = i / 8
            z = 1.786 - 0.286 * t
            x = sx * (0.084 + 0.010 * t)
            y = 0.042 + 0.008 * t + 0.005 * math.sin(t * math.pi * 1.8)
            pts2.append((x, y, z))
            rad2.append(0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7)
        rad2[-1] = 0.18
        curve_tube(f"SideMass_{int(sx)}", pts2, rad2, 0.0125, M["hair_hi"], bind=HEAD_BONE, res=2, ures=3)

    # back of the head: five narrower locks, layered and staggered, down to the shoulders
    for k in ((-2, -1, 0, 1, 2) if ADD_LOCKS else ()):
        x0 = k * 0.026
        pts, rad = [], []
        n = 10
        zb = 1.462 + 0.040 * abs(k) + (0.014 if k % 2 else 0.0)
        yb = 0.014 + 0.006 * (2 - abs(k))
        for i in range(n):
            t = i / (n - 1)
            z = 1.792 - (1.792 - zb) * t
            x = x0 * (0.70 + 1.25 * t) + 0.005 * math.sin(t * math.pi * 2.4 + k)
            y = back_y(x, min(z, 1.78)) + yb + 0.008 * t
            pts.append((x, y, z))
            rad.append(0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.12)) ** 0.7)
        rad[-1] = 0.15
        curve_tube(f"BackLock_{k}", pts, rad, 0.0170, HAIR if k % 2 else M["hair_hi"], bind=HEAD_BONE,
                   res=2, ures=3)





for nm, fn in (("dhoti", build_dhoti), ("torso", build_torso), ("shawl", build_shawl),
               ("sandals", build_sandals), ("staff and bow", build_bow), ("head", build_head)):
    step(nm, fn)
