"""Krishna v1 parts: dhoti, angavastram, belt, flute, sandals, jewelry, garland, crown, feathers, hair."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from krishna_core import *  # noqa: F401,F403
from krishna_core import _bvh, _kd, _body_verts  # noqa: F401
from krishna_kit import *  # noqa: F401,F403
from krishna_fit import *  # noqa: F401,F403

GEM_G, GEM_R = M["gem_green"], M["gem_red"]
PG, PB, PGOLD, PDEEP = M["peacock_green"], M["peacock_blue"], M["peacock_gold"], M["peacock_deep"]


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
Z_LO, Z_HI, Z_STEP = 0.30, 1.10, 0.025
_CX, _CY = 0.0, 0.02
_HULL = None


def _hull_table():
    """Radial hull of the lower body (hips + legs, arms excluded): max radius per angle and height."""
    global _HULL
    if _HULL is not None:
        return _HULL
    zs = [Z_LO + i * Z_STEP for i in range(int(round((Z_HI - Z_LO) / Z_STEP)) + 1)]
    pts = [p for p in _body_verts if abs(p.x) < 0.19]
    tab = []
    for z in zs:
        sel = [p for p in pts if abs(p.z - z) <= 0.036 and (z < 0.88 or p.y > -0.165)]
        row = [None] * N_A
        for p in sel:
            ang = math.atan2(p.x - _CX, -(_CY - p.y))  # 0 at front, +pi/2 at left
            r = math.hypot(p.x - _CX, p.y - _CY)
            for j in range(N_A):
                ca = 2 * math.pi * j / N_A
                da = abs((ang - ca + math.pi) % (2 * math.pi) - math.pi)
                if da < math.pi / N_A * 1.15 and (row[j] is None or r > row[j]):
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


# ---------------------------------------------------------------- dhoti, pleats, belt, flute
DH_TOP, DH_BOT = 1.062, 0.385
BH_TOP, BH_BOT = 1.000, 0.392


def _dh_radius(ang, z):
    t = clamp01((z - DH_BOT) / (DH_TOP - DH_BOT))       # 0 hem, 1 waist
    loose = 0.016 + 0.012 * (1.0 - t)
    knee = -0.012 * math.exp(-((z - 0.565) / 0.055) ** 2) * (1.0 if z < 0.80 else 0.0)
    folds = (1.0 - t) ** 1.4 * (0.008 + 0.006 * math.cos(ang * 7.0 + 0.8) + 0.004 * math.cos(ang * 12.0 + 2.1))
    hem = 0.004 * (1.0 - t) ** 5 * math.sin(ang * 5.0 + 0.3)
    low = 0.016 * clamp01((0.52 - z) / 0.12)
    return hull_r(ang, z) + loose + knee + folds + hem + 0.020 + low


def build_dhoti():
    def dhoti_pt(u, v):
        ang = 2 * math.pi * u
        z = DH_TOP + (DH_BOT - DH_TOP) * v
        r = _dh_radius(ang, z)
        return Vector((_CX + r * math.sin(ang), _CY - r * math.cos(ang), z))

    grid("Dhoti", dhoti_pt, 64, 12, SAF, gap=0.0, thick=0.005, bind="deform", trim=True, trim_w=0.0045,
         trim_mat=GOLD, axis_fn=lambda c: Vector((_CX, _CY, c.z)))

    # wide gold border band around the hem
    def hem_band(u, v):
        z = DH_BOT + 0.052 * v
        ang = 2 * math.pi * u
        r = _dh_radius(ang, z) + 0.0080
        return Vector((_CX + r * math.sin(ang), _CY - r * math.cos(ang), z))

    grid("DhotiHem", hem_band, 64, 2, GOLD, gap=0.0, thick=0.0025, bind="deform", trim=False,
         axis_fn=lambda c: Vector((_CX, _CY, c.z)))

    # gold line just above the border
    pts = []
    for i in range(49):
        ang = 2 * math.pi * i / 48
        z = DH_BOT + 0.072
        r = _dh_radius(ang, z) + 0.009
        pts.append((_CX + r * math.sin(ang), _CY - r * math.cos(ang), z))
    curve_tube("DhotiHemLine", pts, [1.0] * len(pts), 0.0024, GOLD_B, bind="deform", res=0, ures=2)

    # pleated front panel: sharp vertical pleats, narrow at the waist, fanning to the hem
    NPLEAT = 8

    def pleat_pt(u, v):
        t = 1.0 - v                     # 1 waist, 0 hem
        z = BH_TOP + (BH_BOT - BH_TOP) * v
        hw = 0.046 + 0.046 * (1.0 - t)
        x = (u * 2 - 1) * hw
        r = hull_r(0.0, z) + 0.038 + 0.016 * (1.0 - t) ** 1.2
        y = _CY - math.sqrt(max(1e-4, r * r - x * x))
        tri = 2.0 * abs(2.0 * ((u * NPLEAT) % 1.0) - 1.0) - 1.0
        return Vector((x, y - 0.008 * tri, z))

    grid("DhotiPleats", pleat_pt, NPLEAT * 6, 10, SAF_L, gap=0.0, thick=0.0035, bind="deform", trim=True,
         trim_w=0.0042, trim_mat=GOLD, axis_fn=lambda c: Vector((_CX, _CY, c.z)))

    # gold border band at the bottom of the pleated panel
    def pleat_hem(u, v):
        p = pleat_pt(u, v * (0.050 / (BH_TOP - BH_BOT)))
        return Vector((p.x, p.y - 0.0045, p.z))

    grid("PleatHem", pleat_hem, NPLEAT * 6, 2, GOLD, gap=0.0, thick=0.0025, bind="deform", trim=False,
         axis_fn=lambda c: Vector((_CX, _CY, c.z)))


def build_belt():
    shell_band("Belt", 1.004, 1.072, 0.022, 0.008, GOLD, keep_x=0.20, trim=True, trim_w=0.0035,
               trim_mat=GOLD_B, arm_margin=0.045)
    shell_band("BeltEdge", 1.026, 1.050, 0.031, 0.004, SAF_D, keep_x=0.20, trim=True, trim_w=0.0028,
               trim_mat=GOLD_B, arm_margin=0.045)

    # embroidered beads along the belt front and sides
    beads = []
    for sx in (-1.0, 1.0):
        for k in range(1, 9):
            x = sx * 0.016 * k
            z = 1.038 if k % 2 else 1.022
            y = front_y_or(x, z) - 0.032
            beads.append(((x, y, z), 0.0034))
    attach(multi_sphere("BeltBeads", beads, GOLD_B, seg=8, rings=5), PEL)

    # centre medallion with a green gem
    zc = 1.038
    oy = front_y_or(0.0, zc) - 0.036
    attach(prim("sphere", "BeltMedal", GOLD, pos=(0, oy, zc), scale=(0.027, 0.009, 0.021), seg=18, rings=10), PEL)
    attach(prim("torus", "BeltMedalRing", GOLD_B, pos=(0, oy - 0.004, zc), rot=zquat((0, -1, 0)), R=0.028,
                r=0.0036, seg=24), PEL)
    attach(prim("sphere", "BeltMedalGem", GEM_G, pos=(0, oy - 0.008, zc), scale=(0.012, 0.008, 0.014), seg=16,
                rings=10), PEL)
    dots = []
    for i in range(8):
        a = 2 * math.pi * i / 8
        dots.append(((0.036 * math.cos(a), oy - 0.002, zc + 0.029 * math.sin(a)), 0.0032))
    attach(multi_sphere("BeltMedalDots", dots, GOLD_B, seg=8, rings=5), PEL)


def _flute_pos(t):
    x = -0.090 + 0.290 * t
    z = 1.024 - 0.100 * t
    y = front_y_or(x, z) - 0.066
    return Vector((x, y, z))


def build_flute():
    pts = [_flute_pos(i / 10) for i in range(11)]
    curve_tube("Flute", pts, [1.0] * len(pts), 0.011, M["bamboo"], bind=PEL, res=2, ures=2)
    for k, t in enumerate((0.06, 0.24, 0.42, 0.61, 0.80, 0.94)):
        p = _flute_pos(t)
        d = (_flute_pos(min(1.0, t + 0.02)) - _flute_pos(max(0.0, t - 0.02))).normalized()
        attach(prim("torus", f"FluteNode_{k}", M["bamboo_dark"], pos=p, rot=zquat(d), R=0.0112, r=0.0017, seg=14), PEL)
    # mouth hole facing the viewer
    ph = _flute_pos(0.34)
    attach(prim("cyl", "FluteHole", M["bamboo_dark"], pos=ph + Vector((0, -0.0108, 0)), rot=zquat((0, -1, 0)),
                scale=(1, 1, 0.0020), r1=0.0038, r2=0.0038, seg=12), PEL)
    # gold bands holding the flute at the sash
    for k, t in enumerate((0.15, 0.66)):
        p = _flute_pos(t)
        d = (_flute_pos(min(1.0, t + 0.02)) - _flute_pos(max(0.0, t - 0.02))).normalized()
        attach(prim("torus", f"FluteBand_{k}", GOLD_B, pos=p, rot=zquat(d), R=0.0122, r=0.0032, seg=16), PEL)
    # tassel hanging from the left end (his left, +X)
    end = _flute_pos(1.0)
    for k, dx in enumerate((-0.010, 0.0, 0.010)):
        tp = [end + Vector((0, 0.004, 0.0)), end + Vector((dx * 0.5, -0.006, -0.030)),
              end + Vector((dx, -0.009, -0.060))]
        curve_tube(f"FluteThread_{k}", tp, [0.7, 1.0, 0.9], 0.0024, GEM_R, bind=PEL, res=0, ures=2)
    beads = [(end + Vector((dx, -0.008, -0.034)), 0.0048) for dx in (-0.010, 0.0, 0.010)]
    attach(multi_sphere("FluteTasselBeads", beads, GOLD_B, seg=8, rings=5), PEL)
    attach(prim("cyl", "FluteTassel", GOLD, pos=end + Vector((0.004, -0.009, -0.090)), rot=zquat((0, 0, -1)),
                scale=(1, 1, 0.048), r1=0.012, r2=0.007, seg=12, bevel=0.002), PEL)
    attach(prim("sphere", "FluteTasselTop", GOLD, pos=end + Vector((0.002, -0.009, -0.064)),
                scale=(0.011, 0.011, 0.009), seg=12), PEL)


# ---------------------------------------------------------------- angavastram (over the left shoulder, hanging back)
AV_GAP = 0.013
_HW_CACHE = {}


def torso_halfwidth(z):
    """Half-width of the torso/hips at height z (arms excluded), for cloth that must stay on the body."""
    key = round(z, 3)
    if key in _HW_CACHE:
        return _HW_CACHE[key]
    xs = [abs(p.x) for p in _body_verts if abs(p.z - z) < 0.055 and abs(p.x) < 0.20 and p.y > -0.165]
    w = max(xs) if xs else 0.14
    _HW_CACHE[key] = w
    return w


def build_angavastram():
    NF, NS, NB = 10, 6, 13
    rows = []
    for i in range(NF + 1):                      # front, waist -> shoulder front
        t = i / NF
        z = 1.000 + (1.470 - 1.000) * t
        xmin = 0.034
        xmax = 0.058 + (0.180 - 0.058) * t
        rows.append(["front", z, 0.5 * (xmin + xmax), 0.5 * (xmax - xmin)])
    for i in range(1, NS + 1):                   # over the shoulder, front edge -> back edge
        rows.append(["shoulder", i / NS, 0.121, 0.059])
    for i in range(1, NB + 1):                   # back, shoulder -> knee level
        t = i / NB
        z = 1.470 + (0.640 - 1.470) * t
        w = torso_halfwidth(z)
        xmin = 0.030
        xmax = min(0.180, 0.94 * w)
        rows.append(["back", z, 0.5 * (xmin + xmax), 0.5 * (xmax - xmin)])

    def front_gap(z):
        t = clamp01((1.10 - z) / 0.10)
        return AV_GAP + t * (0.046 - AV_GAP)

    def av_pt(u, v):
        ri = min(len(rows) - 1, max(0, int(round(v * (len(rows) - 1)))))
        kind, par, xc, hw = rows[ri]
        x = xc + (u * 2 - 1) * hw
        if kind == "front":
            return Vector((x, front_y_or(x, par) - front_gap(par), par))
        if kind == "shoulder":
            yf = front_y_or(x, 1.470, -0.085) - AV_GAP
            yb = back_y_or(x, 1.470, 0.085) + AV_GAP
            y = yf + (yb - yf) * par
            zt = top_z(x, y)
            z = min(1.520, (zt if zt is not None else 1.470)) + AV_GAP
            return Vector((x, y, z))
        # back: hug the back, ease out over the belt and dhoti
        y_body = back_y_or(x, par) + AV_GAP
        wgt = clamp01((1.18 - par) / 0.14)
        if wgt > 0.0:
            r_c = hull_r(math.pi, par) + 0.030 + 0.014 * clamp01((1.0 - par) / 0.30)
            y_over = _CY + math.sqrt(max(1e-4, r_c * r_c - x * x))
            y = y_body * (1.0 - wgt) + max(y_body, y_over + 0.006) * wgt
        else:
            y = y_body
        return Vector((x, y, par))

    def av_axis(c):
        if c.z < 1.485 and abs(c.y - _CY) > 0.06:
            return Vector((0.0, _CY, c.z))
        return Vector((c.x, c.y, c.z - 0.30))

    grid("Angavastram", av_pt, 10, len(rows) - 1, SAF_L, gap=0.0, thick=0.005, bind="deform", trim=True,
         trim_w=0.0042, trim_mat=GOLD, trim_iters=1, axis_fn=av_axis)

    # second gold line just inside both long edges
    for nm, uf in (("AngaLineL", 0.12), ("AngaLineR", 0.88)):
        pts = []
        for j in range(len(rows)):
            p = av_pt(uf, j / (len(rows) - 1))
            loc, _n, _i, _d = _bvh.find_nearest(p)
            if loc is not None and (p - loc).length > 1e-6:
                p = p + (p - loc).normalized() * 0.0080
            pts.append(p)
        curve_tube(nm, pts, [1.0] * len(pts), 0.0024, GOLD_B, bind="deform", res=1, ures=2)


# ---------------------------------------------------------------- legs: sandals
def build_legs():
    for sx in (-1.0, 1.0):
        cx, cy, ymin, ymax = foot_bounds(sx)
        flen = ymax - ymin
        ytoe = ymin + 0.30 * flen            # front of the foot (toes) stays uncovered
        shell(f"Sandals_{int(sx)}",
              lambda c, n, sx=sx, ytoe=ytoe: c.z <= 0.080 and 0.0 < c.x * sx < 0.26 and c.y > ytoe,
              gap=0.005, thick=0.004, mat=M["leather"], trim=False, pre_smooth=1)
        rx = 0.5 * (max(v.x for v in _body_verts if v.z < 0.05 and v.x * sx > 0)
                    - min(v.x for v in _body_verts if v.z < 0.05 and v.x * sx > 0)) + 0.012
        ry = 0.5 * flen + 0.012
        sole = prim("cyl", f"Sole_{int(sx)}", M["sandal"], pos=(cx, cy, 0.005), scale=(rx, ry, 0.009),
                    r1=1.0, r2=1.0, seg=20, bevel=0.002)
        attach(sole, "foot_r" if sx < 0 else "foot_l")
        for i, (y0, w) in enumerate(((cy - 0.050, 0.022), (cy - 0.005, 0.022), (ytoe + 0.018, 0.024))):
            foot_strap(f"FootStrap_{int(sx)}_{i}", sx, y0, w * 0.85, GOLD_S, pad=0.003, thick=0.0035)
        heel_strap = shell(f"HeelCup_{int(sx)}",
                           lambda c, n, sx=sx: 0.010 <= c.z <= 0.085 and 0.0 < c.x * sx < 0.26 and c.y > ymax - 0.030,
                           gap=0.005, thick=0.004, mat=GOLD_S, trim=False, pre_smooth=1)


# ---------------------------------------------------------------- arms: armlets and bracelets
def build_arms():
    for sx in (1.0, -1.0):
        side = "l" if sx > 0 else "r"
        # armlet (keyura) on the upper arm with raised rims
        axis_band(f"Armlet_{side}", UP[sx], EL[sx], 0.24, 0.44, 0.004, GOLD, thick=0.005, nseg=22, rows=2,
                  trim=True, trim_w=0.0036, trim_mat=GOLD_B)
        axis_band(f"ArmletUpper_{side}", UP[sx], EL[sx], 0.50, 0.56, 0.004, GOLD, thick=0.004, nseg=22, rows=1,
                  trim=True, trim_w=0.0030, trim_mat=GOLD_B)
        # gem stud on the outer face of the armlet
        ax = (EL[sx] - UP[sx]).normalized()
        c = UP[sx] + ax * ((EL[sx] - UP[sx]).length * 0.34)
        out = Vector((sx * 0.90, -0.30, 0.0))
        out = (out - ax * out.dot(ax)).normalized()
        hit, _n, _i, dist = _bvh.ray_cast(c, out, 0.25)
        r = dist if hit else 0.05
        gem_p = c + out * (r + 0.004 + 0.0045)
        attach(prim("sphere", f"ArmletGem_{side}", GEM_G, pos=gem_p, scale=(0.0085, 0.0085, 0.011), seg=12, rings=8),
               f"upperarm_{side}")
        # bracelets on both wrists (stacked)
        axis_band(f"Bracelet_{side}", EL[sx], WR[sx], 0.80, 0.94, 0.004, GOLD, thick=0.005, nseg=22, rows=2,
                  trim=True, trim_w=0.0034, trim_mat=GOLD_B)
        axis_band(f"Bracelet2_{side}", EL[sx], WR[sx], 0.66, 0.75, 0.004, GOLD, thick=0.004, nseg=22, rows=1,
                  trim=True, trim_w=0.0028, trim_mat=GOLD_B)


# ---------------------------------------------------------------- jewelry: anklets, necklace, earrings
def build_jewelry():
    for sx in (-1.0, 1.0):
        cx0, cy0 = leg_axis(sx, 0.075)
        cx1, cy1 = leg_axis(sx, 0.155)
        axis_band(f"Anklet_{int(sx)}", Vector((cx0, cy0, 0.075)), Vector((cx1, cy1, 0.155)), 0.05, 0.95, 0.005, GOLD,
                  thick=0.005, nseg=22, rows=2, trim=True, trim_w=0.0036, trim_mat=GOLD_B)

    # necklace: two gold chains with beads, a green-gem pendant
    def chain(ang):
        x = 0.086 * math.sin(ang)
        z = 1.478 - 0.105 * math.cos(ang)
        return Vector((x, front_y_or(x, z) - 0.0065, z))

    for nm, r, span, n in (("Necklace", 0.0050, 1.32, 24), ("NecklaceUpper", 0.0036, 1.18, 20)):
        zoff = 0.0 if nm == "Necklace" else 0.022
        pts = []
        for i in range(n + 1):
            a = -span + 2 * span * i / n
            p = chain(a)
            pts.append((p.x, p.y, p.z + zoff))
        curve_tube(nm, pts, [1.0] * len(pts), r, GOLD, bind="deform", res=1, ures=2)
        beads = []
        for i in range(n + 1):
            p = Vector(pts[i])
            beads.append((p, r + 0.0016))
        skin_to_armature(multi_sphere(nm + "Beads", beads, GOLD_B, seg=8, rings=5))

    zc = 1.352
    py = front_y_or(0.0, zc) - 0.012
    attach(prim("sphere", "Pendant", GOLD, pos=(0, py, zc), scale=(0.021, 0.008, 0.027), seg=18, rings=10), SP3)
    attach(prim("torus", "PendantRing", GOLD_B, pos=(0, py - 0.004, zc), rot=zquat((0, -1, 0)), R=0.023,
                r=0.0030, seg=22), SP3)
    attach(prim("sphere", "PendantGem", GEM_G, pos=(0, py - 0.007, zc), scale=(0.010, 0.007, 0.013), seg=16,
                rings=10), SP3)
    # chain link from the necklace down to the pendant
    attach(prim("torus", "PendantBail", GOLD_B, pos=(0, py, zc + 0.030), rot=zquat((0, -1, 0)), R=0.006,
                r=0.0022, seg=14), SP3)

    # earrings: stud, drop and pearl on each ear lobe
    for sx in (-1.0, 1.0):
        pts = [v.co for v in body.data.vertices
               if v.co.x * sx > 0.040 and 1.655 < v.co.z < 1.740 and -0.035 < v.co.y < 0.075]
        if not pts:
            continue
        mx = max(p.x * sx for p in pts)
        outer = [p for p in pts if p.x * sx > mx - 0.016]
        zmin = min(p.z for p in outer)
        low = [p for p in outer if p.z < zmin + 0.022]
        lobe = Vector((sum(p.x for p in low) / len(low), sum(p.y for p in low) / len(low),
                       sum(p.z for p in low) / len(low)))
        lobe.z = min(p.z for p in low) + 0.004
        side = "l" if sx > 0 else "r"
        attach(prim("sphere", f"EarStud_{side}", GOLD_B, pos=lobe + Vector((sx * 0.004, -0.004, 0.0)),
                    scale=(0.0050, 0.0050, 0.0058), seg=12, rings=8), HEAD_BONE)
        attach(lean_tube(f"EarLink_{side}", lobe + Vector((sx * 0.004, -0.006, -0.002)),
                         lobe + Vector((sx * 0.008, -0.010, -0.026)), 0.0015, 0.0015, GOLD_B, seg=8), HEAD_BONE)
        attach(prim("cyl", f"EarBell_{side}", GOLD, pos=lobe + Vector((sx * 0.008, -0.010, -0.038)),
                    rot=zquat((0, 0, 1)), scale=(1, 1, 0.026), r1=0.0056, r2=0.0118, seg=14, bevel=0.0015), HEAD_BONE)
        attach(prim("sphere", f"EarPearl_{side}", GOLD_B, pos=lobe + Vector((sx * 0.008, -0.010, -0.057)),
                    scale=(0.0064, 0.0064, 0.0070), seg=12, rings=8), HEAD_BONE)
        log("earring", side, [round(v, 3) for v in lobe])


# ---------------------------------------------------------------- garland (vaijayanti)
def _garland_spec():
    back = [(0.072, 1.490), (0.042, 1.506), (0.0, 1.511), (-0.042, 1.506), (-0.072, 1.490)]
    left = [(0.086, 1.468), (0.083, 1.428), (0.074, 1.368), (0.062, 1.298), (0.050, 1.222),
            (0.040, 1.152), (0.030, 1.098), (0.018, 1.071)]
    bottom = [(0.0, 1.066)]
    right = [(-x, z) for x, z in reversed(left)]
    pts = [(x, z, "back") for x, z in back]
    pts += [(x, z, "front") for x, z in right] + [(x, z, "front") for x, z in bottom] + [(x, z, "front") for x, z in left]
    pts.append((back[0][0], back[0][1], "back"))
    return pts


def out_front(p):
    return p.y < 0.04


def build_garland():
    spec = _garland_spec()
    P = []
    for x, z, kind in spec:
        if kind == "front":
            P.append(Vector((x, front_y_or(x, z) - 0.049, z)))
        else:
            P.append(Vector((x, back_y_or(x, z) + 0.030, z)))
    # resample by arc length
    seglen = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    total = sum(seglen)
    stepd = 0.0235
    count = max(8, int(total / stepd))
    samples = []
    acc = 0.0
    nxt = 0.0
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        L = seglen[i]
        while nxt <= acc + L + 1e-9 and len(samples) < count:
            t = (nxt - acc) / L if L > 1e-9 else 0.0
            samples.append((a.lerp(b, clamp01(t)), "front" if (a.y + b.y) < 0.05 else "back"))
            nxt += stepd
        acc += L
    white, orange, leaves = [], [], []
    for i, (p, kind) in enumerate(samples):
        r = 0.0245 + 0.0018 * math.sin(i * 2.7)
        p = p + Vector((0.003 * math.sin(i * 1.9), 0.0, 0.003 * math.cos(i * 2.3)))
        cluster = (i // 3) % 2
        tgt = white if cluster == 0 else orange
        tgt.append((p, r, (r * 0.98, r * 0.98, r * 1.06)))
        for j in range(2):
            a = i * 1.9 + j * 3.14 + 0.6
            off = Vector((math.cos(a) * r * 0.55, 0.0, math.sin(a) * r * 0.55))
            off.y = (-0.22 if out_front(p) else 0.22) * r * abs(math.sin(a))
            tgt.append((p + off, r * 0.70, None, None))
        if i % 7 == 3:
            out = Vector((0, -1, 0)) if kind == "front" else Vector((0, 1, 0))
            roll = 0.65 if (i // 7) % 2 else -0.65
            q = Euler((0.0, roll, 0.0)).to_quaternion()
            lp = p + out * (r * 0.80) + Vector((0.010 * math.sin(roll), 0.0, 0.014))
            leaves.append((lp, 1.0, (0.012, 0.0045, 0.028), q))
    # bottom cluster hanging below the loop
    pb = min(samples, key=lambda s: s[0].z)[0]
    white.append((pb + Vector((0, -0.006, -0.026)), 0.024, (0.024, 0.024, 0.026)))
    orange.append((pb + Vector((0.021, -0.004, -0.012)), 0.022, (0.022, 0.022, 0.024)))
    orange.append((pb + Vector((-0.021, -0.004, -0.012)), 0.022, (0.022, 0.022, 0.024)))
    leaves.append((pb + Vector((0.0, -0.008, -0.052)), 1.0, (0.011, 0.0045, 0.030), Euler((0.25, 0.0, 0.0)).to_quaternion()))
    leaves.append((pb + Vector((0.012, -0.006, -0.050)), 1.0, (0.010, 0.0045, 0.028), Euler((0.25, 0.5, 0.0)).to_quaternion()))
    leaves.append((pb + Vector((-0.012, -0.006, -0.050)), 1.0, (0.010, 0.0045, 0.028), Euler((0.25, -0.5, 0.0)).to_quaternion()))
    for nm, items, mat in (("GarlandWhite", white, M["marigold_white"]), ("GarlandOrange", orange, M["marigold_orange"]),
                           ("GarlandLeaves", leaves, M["leaf"])):
        o = multi_sphere(nm, items, mat, seg=10, rings=6)
        skin_to_armature(o)
    log("garland flowers", len(white) + len(orange), "leaves", len(leaves))


# ---------------------------------------------------------------- crown, feathers, tilak
def _crown_frame():
    pts = [v.co for v in body.data.vertices if 1.750 < v.co.z < 1.805]
    xh = max(abs(p.x) for p in pts)
    yf = min(p.y for p in pts)
    yb = max(p.y for p in pts)
    cy = 0.5 * (yf + yb)
    rx = xh + 0.016
    ry = 0.5 * (yb - yf) + 0.010
    return rx, ry, cy


BAND_Z0, BAND_Z1 = 1.774, 1.822
TIERS = ((1.822, 1.00), (1.860, 0.90), (1.892, 0.74), (1.920, 0.52), (1.946, 0.13))


def _crown_scale(z):
    for (z0, f0), (z1, f1) in zip(TIERS, TIERS[1:]):
        if z0 <= z <= z1:
            return f0 + (f1 - f0) * (z - z0) / (z1 - z0)
    return TIERS[-1][1] if z > TIERS[-1][0] else TIERS[0][1]


def build_crown():
    rx, ry, cy = _crown_frame()
    log("crown frame rx", round(rx, 3), "ry", round(ry, 3), "cy", round(cy, 3))
    axis = lambda c: Vector((0, cy, c.z))

    # base band on the forehead / over the hair, slightly flaring upward
    def band(u, v):
        a = 2 * math.pi * u
        z = BAND_Z0 + (BAND_Z1 - BAND_Z0) * v
        f = 1.0 + 0.045 * v
        return Vector((rx * f * math.sin(a), cy - ry * f * math.cos(a), z))

    grid("CrownBand", band, 44, 3, GOLD, gap=0.0, thick=0.006, bind=HEAD_BONE, trim=True, trim_w=0.0036,
         trim_mat=GOLD_B, axis_fn=axis)
    ring_tube("CrownBandLow", 0.0, cy, BAND_Z0 + 0.004, rx + 0.004, ry + 0.004, 0.0046, GOLD_B,
              bind=HEAD_BONE, nu=44, nv=8)

    # stacked tapering tiers with rims (tall kirita crown)
    for k, ((z0, f0), (z1, f1)) in enumerate(zip(TIERS, TIERS[1:])):
        def tier(u, v, z0=z0, z1=z1, f0=f0, f1=f1):
            a = 2 * math.pi * u
            z = z0 + (z1 - z0) * v
            f = f0 + (f1 - f0) * v + 0.030 * math.sin(math.pi * v)
            return Vector((rx * f * math.sin(a), cy - ry * f * math.cos(a), z))

        grid(f"CrownTier_{k}", tier, 44, 4, GOLD, gap=0.0, thick=0.005, bind=HEAD_BONE, trim=False, axis_fn=axis)
        ring_tube(f"CrownRim_{k}", 0.0, cy, z0 + 0.003, rx * f0 + 0.004, ry * f0 + 0.004, 0.0046, GOLD_B,
                  bind=HEAD_BONE, nu=44, nv=8)

    # top dome and finial (kalasha)
    def dome(u, v):
        a = 2 * math.pi * u
        z = TIERS[-1][0] + 0.028 * v
        f = TIERS[-1][1] + 0.37 * math.sin(math.pi * 0.5 * (1.0 - v)) ** 1.2
        return Vector((rx * f * math.sin(a), cy - ry * f * math.cos(a), z))

    grid("CrownDome", dome, 44, 5, GOLD, gap=0.0, thick=0.004, bind=HEAD_BONE, trim=False, axis_fn=axis)
    ring_tube("CrownRimTop", 0.0, cy, TIERS[-1][0] + 0.003, rx * TIERS[-1][1] + 0.004, ry * TIERS[-1][1] + 0.004,
              0.0048, GOLD_B, bind=HEAD_BONE, nu=36, nv=8)
    attach(prim("sphere", "CrownFinial", GOLD_B, pos=(0, cy, 1.962), scale=(0.015, 0.015, 0.014), seg=16, rings=10),
           HEAD_BONE)
    attach(prim("cyl", "CrownSpike", GOLD_B, pos=(0, cy, 1.982), scale=(1, 1, 0.026), r1=0.009, r2=0.0012, seg=12),
           HEAD_BONE)

    # central front crest: saffron plate with gold arch border and gems
    def crest(u, v):
        b = 1.0 - 0.58 * v ** 1.4
        tip = max(0.0, (v - 0.68) / 0.32)
        hw = 0.030 * b * (1.0 - 0.78 * tip ** 1.3)
        x = hw * u
        z = 1.780 + 0.168 * v
        f = _crown_scale(z) + 0.045
        rf = ry * f
        rx_f = rx * f
        y = cy - rf * math.sqrt(max(0.06, 1.0 - (x / rx_f) ** 2)) - 0.008
        return Vector((x, y, z))

    grid("CrownCrest", crest, 10, 12, GOLD_S, gap=0.0, thick=0.005, bind=HEAD_BONE, trim=True, trim_w=0.0048,
         trim_mat=GOLD_B, axis_fn=axis)
    for nm, uu, v0, ru, rv, mat in (("CrestGemTop", 0.0, 0.55, 0.0095, 0.0140, GEM_G),
                                    ("CrestGemL", -0.50, 0.34, 0.0050, 0.0070, GEM_R),
                                    ("CrestGemR", 0.50, 0.34, 0.0050, 0.0070, GEM_R),
                                    ("CrestGemLow", 0.0, 0.22, 0.0050, 0.0072, GEM_R)):
        p = crest(uu, v0)
        disc_plate(nm, p + Vector((0, -0.0048, 0)), (1, 0, 0), (0, 0, 1), (0, -1, 0), ru, rv, mat, dome=0.004,
                   seg=18, rings=3, thick=0.0, bind=HEAD_BONE)
    # bead row along the band front
    beads = []
    for a in (-0.66, -0.50, -0.34, -0.18, 0.0, 0.18, 0.34, 0.50, 0.66):
        f = 1.040
        beads.append(((rx * f * math.sin(a), cy - ry * f * math.cos(a) - 0.002, 1.800), 0.0036))
    attach(multi_sphere("CrownBeads", beads, GOLD_B, seg=8, rings=5), HEAD_BONE)

    build_feathers(rx, ry, cy)


def build_feathers(rx, ry, cy):
    angles = (-50.0, -30.0, -10.0, 10.0, 30.0, 50.0)
    tilt = math.radians(19.0)                      # lean back
    for k, th_deg in enumerate(angles):
        th = math.radians(th_deg)
        L = 0.196 - 0.010 * abs(th_deg) / 50.0
        sdir = Vector((math.sin(th) * math.cos(tilt), math.sin(tilt), math.cos(th) * math.cos(tilt))).normalized()
        side = Vector((math.cos(th), 0.0, -math.sin(th))).normalized()
        nrm = sdir.cross(side)
        if nrm.y > 0:
            nrm = -nrm
        base = Vector((0.100 * math.sin(th), cy + ry * 0.80, 1.834 + 0.006 * math.cos(th)))
        s0 = 0.14 * L
        W = 0.0270 - 0.0050 * abs(th_deg) / 50.0
        mat = PG if k % 2 == 0 else PB

        def blade(u, v, L=L, sdir=sdir, side=side, base=base, s0=s0, W=W):
            s = s0 + (L - s0) * v
            w = W * (math.sin(math.pi * (v ** 0.85)) ** 0.65) if 0.0 < v < 1.0 else 0.0
            w = max(w, 0.0012)
            return base + sdir * s + side * (w * u)

        grid(f"Feather_{k}", blade, 6, 16, mat, gap=0.0, thick=0.0016, bind=HEAD_BONE, trim=False,
             axis_fn=lambda c, base=base, sdir=sdir: base + sdir * ((c - base).dot(sdir)))
        curve_tube(f"FeatherQuill_{k}", [base - sdir * 0.014, base + sdir * (s0 * 0.6), base + sdir * (s0 + 0.02)],
                   [0.9, 0.8, 0.6], 0.0026, M["stem"], bind=HEAD_BONE, res=1, ures=2)
        te = 0.68
        ce = base + sdir * (s0 + (L - s0) * te)
        for nm, fac, off, mat2 in (("Outer", 1.0, 0.0016, PB), ("Mid", 0.70, 0.0026, PGOLD), ("Heart", 0.46, 0.0036, PDEEP)):
            disc_plate(f"FeatherEye_{k}_{nm}", ce + nrm * off, sdir, side, nrm, 0.0245 * fac, 0.0170 * fac, mat2,
                       dome=0.0012, seg=18, rings=3, thick=0.0, bind=HEAD_BONE)
        log("feather", k, "top z", round((base + sdir * L).z, 3))


def build_tilak():
    pts = []
    for i in range(9):
        t = i / 8
        z = 1.732 + 0.045 * t
        pts.append((0.0, front_y_or(0.0, z) - 0.0022, z))
    curve_tube("Tilak", pts, [0.75, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.85, 0.5], 0.0040, M["tilak"], bind=HEAD_BONE,
               res=1, ures=2)
    attach(prim("sphere", "TilakDot", M["tilak_red"], pos=(0.0, front_y_or(0.0, 1.740) - 0.0032, 1.740),
                scale=(0.0036, 0.0026, 0.0044), seg=12, rings=8), HEAD_BONE)


# ---------------------------------------------------------------- hair: kit cap + wavy locks, brows
def _import_hair(key, name, mat, zsquash=1.0):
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
    for o in list(bpy.context.selected_objects):
        if o.type == "ARMATURE":
            bpy.data.objects.remove(o, do_unlink=True)
    mesh.name = name
    mesh.data.materials.clear()
    mesh.data.materials.append(mat)
    smooth(mesh)
    if zsquash != 1.0:
        zs = [v.co.z for v in mesh.data.vertices]
        cz = 0.5 * (min(zs) + max(zs))
        for v in mesh.data.vertices:
            v.co.z = cz + (v.co.z - cz) * zsquash
    attach(mesh, HEAD_BONE)
    return mesh


def build_head():
    cap = _import_hair("Hair_SimpleParted", "HairCap", HAIR)
    top_z_hair = max((cap.matrix_world @ v.co).z for v in cap.data.vertices) if cap else 1.84
    log("hair cap top", round(top_z_hair, 3))

    # soft arched brows lying on the brow ridge
    for sx in (-1.0, 1.0):
        pts, rad = [], []
        for i in range(7):
            t = i / 6
            x = sx * (0.009 + 0.047 * t)
            z = 1.7195 + 0.0050 * math.sin(math.pi * min(1.0, t * 1.15)) - 0.0048 * t * t
            y = front_y_or(x, z) - 0.0018
            pts.append((x, y, z))
            rad.append(0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.12 + 0.10)) ** 0.7)
        rad[-1] = 0.25
        curve_tube(f"Brow_{int(sx)}", pts, rad, 0.0044, BROW, bind=HEAD_BONE, res=1, ures=3)

    # side locks framing the face (in front of the ears), wavy, falling to the shoulders
    for sx in (-1.0, 1.0):
        pts, rad = [], []
        n = 12
        for i in range(n):
            t = i / (n - 1)
            z = 1.796 - 0.272 * t
            wob = math.sin(t * math.pi * 2.5 + (0.3 if sx > 0 else 1.5))
            x = sx * (0.079 + 0.026 * t + 0.013 * t * wob)
            y = -0.034 - 0.026 * t + 0.015 * t * math.sin(t * math.pi * 2.8 + (1.1 if sx > 0 else 2.2))
            pts.append((x, y, z))
            rad.append(0.5 + 0.5 * math.sin(math.pi * min(1.0, t * 1.25)) ** 0.65)
        rad[-1] = 0.24
        curve_tube(f"SideLock_{int(sx)}", pts, rad, 0.0160, HAIR, bind=HEAD_BONE, res=2, ures=3)
        # thin strand right by the cheek
        pts2, rad2 = [], []
        for i in range(9):
            t = i / 8
            z = 1.790 - 0.210 * t
            wob = math.sin(t * math.pi * 2.3 + (0.8 if sx > 0 else 2.0))
            x = sx * (0.075 + 0.013 * t + 0.007 * t * wob)
            y = -0.058 - 0.014 * t + 0.010 * t * math.sin(t * math.pi * 2.6 + (0.4 if sx > 0 else 1.9))
            pts2.append((x, y, z))
            rad2.append(0.5 + 0.5 * math.sin(math.pi * min(1.0, t * 1.2)) ** 0.8)
        rad2[-1] = 0.20
        curve_tube(f"FaceLock_{int(sx)}", pts2, rad2, 0.0062, M["hair_hi"], bind=HEAD_BONE, res=2, ures=3)

        # hair mass behind the ear down to the shoulder (three overlapping wavy locks)
        for j, (x0, y0, zb, bv) in enumerate(((0.083, 0.016, 1.520, 0.026), (0.076, 0.046, 1.545, 0.024),
                                              (0.062, 0.074, 1.560, 0.022))):
            pts3, rad3 = [], []
            for i in range(10):
                t = i / 9
                z = 1.792 - (1.792 - zb) * t
                wob = math.sin(t * math.pi * 2.3 + j * 1.2 + (0.5 if sx > 0 else 1.7))
                x = sx * (x0 + 0.018 * t + 0.011 * t * wob)
                y = y0 + 0.020 * t * math.sin(t * math.pi * 2.1 + j + (0.0 if sx > 0 else 0.9))
                pts3.append((x, y, z))
                rad3.append(0.5 + 0.5 * math.sin(math.pi * min(1.0, t * 1.25)) ** 0.65)
            rad3[-1] = 0.26
            curve_tube(f"SideMass_{int(sx)}_{j}", pts3, rad3, bv, HAIR if j != 0 else M["hair_hi"], bind=HEAD_BONE, res=2, ures=3)

    # wavy back locks: nine overlapping locks falling to the shoulder blades, different lengths
    for k in range(-4, 5):
        x0 = k * 0.021
        pts, rad = [], []
        n = 11
        zb = 1.455 - 0.030 * math.cos(k * 0.6)
        for i in range(n):
            t = i / (n - 1)
            z = 1.798 - (1.798 - zb) * t
            wob = math.sin(t * math.pi * 2.5 + k * 0.8)
            x = x0 * (0.55 + 1.25 * t) + 0.011 * t * wob
            y = back_y(x, min(z, 1.80)) + 0.012 + 0.008 * t * math.sin(t * math.pi * 2.3 + k * 0.9)
            pts.append((x, y, z))
            rad.append(0.5 + 0.5 * math.sin(math.pi * min(1.0, t * 1.2)) ** 0.65)
        rad[-1] = 0.26
        curve_tube(f"BackLock_{k}", pts, rad, 0.0245, HAIR if k % 2 else M["hair_hi"], bind=HEAD_BONE, res=2, ures=3)


for nm, fn in (("dhoti", build_dhoti), ("belt", build_belt), ("flute", build_flute),
               ("angavastram", build_angavastram), ("legs", build_legs), ("arms", build_arms),
               ("jewelry", build_jewelry), ("garland", build_garland), ("crown", build_crown),
               ("tilak", build_tilak), ("head", build_head)):
    step(nm, fn)
