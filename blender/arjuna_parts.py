"""Arjuna v9 build module. Entry point: blender/build_arjuna.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arjuna_core import *  # noqa: F401,F403
from arjuna_core import _bvh, _kd, _body_verts  # noqa: F401
from arjuna_kit import *  # noqa: F401,F403


from arjuna_fit import *  # noqa: F401,F403


# ---------------------------------------------------------------- engraved ornament
def _chest_y(x, z):
    """Front y of the outer breastplate surface at (x, z)."""
    off = 0.017 if z < 1.20 else 0.025 if z < 1.39 else 0.033
    return front_y(x, z) - off


def _petal_front(name, base, tip, hw, mat=RD, bevel=0.0022, bind="deform"):
    """Closed lotus-petal outline on the breastplate front between base and tip (x, z)."""
    dx, dz = tip[0] - base[0], tip[1] - base[1]
    length = math.hypot(dx, dz)
    ux, uz = dx / length, dz / length
    nx, nz = -uz, ux
    pts = []
    for t, w in ((0.0, 0.0), (0.30, 0.70), (0.58, 1.0), (0.82, 0.60), (1.0, 0.0),
                 (0.82, -0.60), (0.58, -1.0), (0.30, -0.70)):
        x = base[0] + ux * length * t + nx * hw * w
        z = base[1] + uz * length * t + nz * hw * w
        pts.append((x, _chest_y(x, z) - 0.003, z))
    pts.append(pts[0])
    return curve_tube(name, pts, [1.0] * len(pts), bevel, mat, bind=bind, res=0, ures=2)


# ---------------------------------------------------------------- torso armor
def build_torso():
    # Gorget: standing red collar around the neck with a steel rim.
    shell("Gorget",
          lambda c, n: 1.478 <= c.z <= 1.578 and abs(c.x) < 0.115 and -0.10 < c.y < 0.115,
          gap=0.014, thick=0.008, mat=R, trim=True, trim_w=0.0045)
    shell("GorgetBase",
          lambda c, n: 1.452 <= c.z <= 1.505 and abs(c.x) < 0.140 and c.y < 0.05,
          gap=0.020, thick=0.007, mat=RD, trim=True, trim_w=0.004)

    def torso(c, n):
        if is_arm(c, 0.070):
            return False
        if c.z > 1.50:
            return False
        if c.z > 1.445 and abs(c.x) < 0.082 and c.y < 0.05:
            return False
        return True

    def scallop(x, period=0.085, amp=0.05):
        # downward points at x = 0, +-period, ... (feathered plate edges)
        return amp * (1.0 - abs(math.sin(x / period * math.pi)))

    # Layered breastplate rows, lapped like the concept; lower edges are scalloped.
    shell("CuirassLower", lambda c, n: torso(c, n) and 1.07 + scallop(c.x) <= c.z <= 1.25,
          gap=0.009, thick=0.008, mat=R, trim=True, trim_w=0.0042)
    shell("CuirassMid", lambda c, n: torso(c, n) and 1.205 + scallop(c.x + 0.042) <= c.z <= 1.375,
          gap=0.016, thick=0.009, mat=R, trim=True, trim_w=0.0042)
    shell("CuirassUpper", lambda c, n: torso(c, n) and 1.345 + scallop(c.x) <= c.z <= 1.505,
          gap=0.023, thick=0.010, mat=R, trim=True, trim_w=0.0042,
          trim_filter=lambda mid, nn: mid.z < 1.39 or mid.z > 1.47)

    # Steel centre ridge from collar to waist.
    pts = []
    for i in range(11):
        z = 1.12 + (1.46 - 1.12) * i / 10
        pts.append((0.0, front_y(0.0, z) - 0.040, z))
    curve_tube("ChestRidge", pts, [1.0] * len(pts), 0.0052, G, bind="deform", res=1, ures=2)

    # Two steel lines sweeping from the collar out to the shoulders (V neckline).
    for sx in (-1.0, 1.0):
        pts = []
        for i in range(9):
            t = i / 8
            x = sx * (0.012 + 0.125 * t)
            z = 1.470 - 0.050 * t * t
            pts.append((x, front_y(x, z) - 0.038, z))
        curve_tube(f"Neckline_{sx}", pts, [1.0] * len(pts), 0.0045, G, bind="deform", res=1, ures=2)

    # Engraved sun disc on the mid breastplate with flame petals around it,
    # plus upright lotus petals on the upper and lower plates.
    sz = 1.300
    sc = Vector((0.0, _chest_y(0.0, sz) - 0.004, sz))
    out = Vector((0.0, -1.0, 0.0))
    q = zquat(out)
    attach(prim("cyl", "ChestSun", G, pos=sc, rot=q, r1=0.017, r2=0.017, scale=(1, 1, 0.005), seg=16), SP3)
    attach(prim("torus", "ChestSunRing", G, pos=sc + out * 0.002, rot=q, R=0.020, r=0.0034, seg=18), SP3)
    for sx in (-1.0, 1.0):
        for ang, r0, r1, hw in ((0.30, 0.022, 0.046, 0.008), (0.88, 0.022, 0.044, 0.008)):
            dx, dz = sx * math.sin(ang), math.cos(ang)
            _petal_front(f"ChestPetal_{int(sx)}_{int(ang * 100)}",
                         (sx * 0.006 + dx * r0, sz + dz * r0), (dx * r1, sz + dz * r1), hw)
        for cx, z0, z1, hw in ((0.034, 1.408, 1.462, 0.013), (0.084, 1.402, 1.452, 0.013)):
            _petal_front(f"ChestPetalUp_{int(sx)}_{int(cx * 1000)}", (sx * cx, z0), (sx * cx, z1), hw)
        for cx, z0, z1, hw in ((0.042, 1.118, 1.192, 0.014), (0.090, 1.128, 1.198, 0.014)):
            _petal_front(f"ChestPetalLow_{int(sx)}_{int(cx * 1000)}", (sx * cx, z0), (sx * cx, z1), hw)


# ---------------------------------------------------------------- belt and kilt
KILT_TOP = 1.075
KILT_BOT = 0.715


def kilt_radii(z):
    v = clamp01((KILT_TOP - z) / (KILT_TOP - KILT_BOT))
    k = v ** 0.85
    return 0.166 + 0.064 * k, 0.110 + 0.062 * k


def build_belt_and_kilt():
    shell("Belt", lambda c, n: 0.995 <= c.z <= 1.075 and not is_arm(c, 0.07),
          gap=0.018, thick=0.009, mat=LEATHER_D, trim=True, trim_w=0.004)
    shell("Sash", lambda c, n: 1.008 <= c.z <= 1.062 and not is_arm(c, 0.07),
          gap=0.034, thick=0.006, mat=CLOTH, trim=False)
    by = front_y(0.0, 1.035) - 0.058
    attach(prim("cube", "Buckle", G, pos=(0, by, 1.035), scale=(0.040, 0.014, 0.044), bevel=0.006), PEL)

    # Dark cloth kilt ending mid-thigh; skinned to the body so it follows the legs.
    def kilt_closed(u, v):
        ang = 2 * math.pi * (u * 1.03)
        z = KILT_TOP - v * (KILT_TOP - KILT_BOT)
        rx, ry = kilt_radii(z)
        wob = 1.0 + 0.025 * math.sin(ang * 8.0 + 0.7) * v
        fold = 0.012 * math.cos(ang * 8.0 + 0.7) * v
        hem = 0.014 * v * (0.5 + 0.5 * math.sin(ang * 5.0 + 0.4))
        return Vector(((rx * wob + fold) * math.sin(ang), 0.02 - (ry * wob + fold) * math.cos(ang),
                       z - hem))

    grid("Kilt", kilt_closed, 48, 8, CLOTH, gap=0.0, thick=0.006, bind="deform", trim=False,
         axis_fn=lambda c: Vector((0, 0.02, c.z)))

    # Layered red tassets: three lapped rows of flat hanging plates with straight seams,
    # front and sides only. Lower corners are chamfered and each plate hangs a little
    # different, so the lower edge is slightly uneven.
    rows = ((1.060, 0.985, 0.042, R, 0.000), (0.985, 0.907, 0.032, R, 0.020),
            (0.907, 0.828, 0.024, RD, 0.000))
    cols = ((0.13, 0.50), (0.47, 0.83), (0.80, 1.14), (1.11, 1.39))
    for r, (ztop, zbot, extra, mat, shift) in enumerate(rows):
        for sx in (-1.0, 1.0):
            for k, (c0, c1) in enumerate(cols):
                a0 = (c0 + shift) * sx
                a1 = (c1 + shift) * sx

                def plate(u, v, sx=sx, ztop=ztop, zbot=zbot, extra=extra, a0=a0, a1=a1, r=r, k=k):
                    jit = 0.007 * math.sin(r * 2.3 + k * 1.7 + (1.0 if sx > 0 else 2.0))
                    zb = zbot + jit - 0.012 * max(0.0, (abs(u - 0.5) - 0.36) / 0.14)
                    z = ztop + v * (zb - ztop)
                    e = extra + 0.004 * v
                    rx, ry = kilt_radii(z)
                    p0 = Vector(((rx + e) * math.sin(a0), 0.02 - (ry + e) * math.cos(a0), z))
                    p1 = Vector(((rx + e) * math.sin(a1), 0.02 - (ry + e) * math.cos(a1), z))
                    return p0 + (p1 - p0) * u       # flat panel: straight seams, no bulge

                grid(f"Tasset_{r}_{int(sx)}_{k}", plate, 6, 2, mat, gap=0.0, thick=0.006,
                     bind=PEL, trim=True, trim_w=0.0026,
                     axis_fn=lambda c: Vector((0, 0.02, c.z)))
                # Engraved lotus-petal outline on the plate face.
                nrm = Vector((math.sin(0.5 * (a0 + a1)), -math.cos(0.5 * (a0 + a1)), 0.0))
                lv = ((0.50, 0.22), (0.36, 0.42), (0.38, 0.62), (0.50, 0.84),
                      (0.62, 0.62), (0.64, 0.42), (0.50, 0.22))
                lpts = []
                for uu, vv in lv:
                    q = plate(uu, vv)
                    lpts.append(q + nrm * 0.0035)
                curve_tube(f"TassetLeaf_{r}_{int(sx)}_{k}", lpts, [1.0] * len(lpts), 0.0020, RD,
                           bind=PEL, res=0, ures=2)

    # Pointed red front tabard over the tassets, hanging close to the plates.
    def tabard(u, v):
        half = 0.070 * (1.0 - 0.26 * v)
        x = (u * 2 - 1) * half
        zb = KILT_BOT - 0.005 - 0.070 * (1.0 - abs(u * 2 - 1)) ** 1.3
        z = KILT_TOP + v * (zb - KILT_TOP)
        rx, ry = kilt_radii(z)
        bulge = math.sqrt(max(0.05, 1.0 - (x / max(rx + 0.04, 1e-3)) ** 2))
        y = 0.02 - (ry + 0.040 + 0.015 * (1.0 - v)) * bulge
        return Vector((x, y, z))

    grid("Tabard", tabard, 10, 10, R, gap=0.0, thick=0.008, bind=PEL, trim=True, trim_w=0.0040,
         axis_fn=lambda c: Vector((0, 0.02, c.z)))


# ---------------------------------------------------------------- legs
def build_legs():
    # Dark cloth shorts under the kilt down to just above the knee.
    shell("Shorts", lambda c, n: 0.50 <= c.z <= 0.84 and abs(c.x) < 0.26,
          gap=0.007, thick=0.004, mat=CLOTH, trim=False)

    # Red pointed thigh plates on the front of each thigh (stay under the kilt and tassets).
    for sx in (-1.0, 1.0):
        shell(f"ThighPlate_{int(sx)}",
              lambda c, n, sx=sx: 0.585 <= c.z <= 0.890 and c.x * sx > 0.02 and c.y < -0.025
              and abs(c.x - sx * 0.114) < 0.080 - 0.60 * max(0.0, 0.675 - c.z),
              gap=0.020, thick=0.009, mat=R, trim=True, trim_w=0.0042)

    # Leather knee band under the thigh plate.
    limb_band("KneeBand", 0.495, 0.535, 0.012, LEATHER, thick=0.006, trim=False, bind="deform")

    # Bare shins with criss-cross leather straps from the ankle to below the knee.
    for sx in (-1.0, 1.0):
        limb_spiral(f"ShinStrapA_{int(sx)}", sx, 0.105, 0.480, 1.25, 0.0, 0.028, LEATHER, pad=0.003, thick=0.004)
        limb_spiral(f"ShinStrapB_{int(sx)}", sx, 0.105, 0.480, 1.25, math.pi, 0.028, LEATHER, pad=0.003, thick=0.004)

    # Open-toed leather sandals: heel and mid-foot shell, thin sole, ankle wrap, two
    # instep straps and one strap over the toes; the toes themselves stay bare skin.
    for sx in (-1.0, 1.0):
        cx, cy, ymin, ymax = foot_bounds(sx)
        flen = ymax - ymin
        ytoe = ymin + 0.30 * flen            # front of the foot (toes) stays uncovered
        shell(f"Sandals_{int(sx)}",
              lambda c, n, sx=sx, ytoe=ytoe: c.z <= 0.080 and 0.0 < c.x * sx < 0.26 and c.y > ytoe,
              gap=0.007, thick=0.005, mat=LEATHER, trim=False, pre_smooth=1)
        rx = 0.5 * (max(v.x for v in _body_verts if v.z < 0.05 and v.x * sx > 0)
                    - min(v.x for v in _body_verts if v.z < 0.05 and v.x * sx > 0)) + 0.012
        ry = 0.5 * flen + 0.012
        sole = prim("cyl", f"Sole_{int(sx)}", M["sole"], pos=(cx, cy, 0.006), scale=(rx, ry, 0.011),
                    r1=1.0, r2=1.0, seg=20, bevel=0.002)
        attach(sole, "foot_r" if sx < 0 else "foot_l")
        limb_band(f"AnkleWrap_{int(sx)}", 0.082, 0.160, 0.010, LEATHER_D, thick=0.005,
                  sides=(sx,), bind="deform", trim=False)
        for i, (y0, w) in enumerate(((cy - 0.050, 0.022), (cy - 0.005, 0.022),
                                      (ytoe + 0.018, 0.024))):
            foot_strap(f"FootStrap_{int(sx)}_{i}", sx, y0, w, LEATHER)


# ---------------------------------------------------------------- arms
def pauldron_frame(sx):
    top_z = max((v.z for v in _body_verts if v.x * sx > 0.17 and 1.38 < v.z < 1.56), default=1.50)
    S = Vector((sx * 0.212, 0.062, top_z - 0.046))
    e3 = Vector((sx * 0.56, 0.0, 0.83)).normalized()
    e1 = Vector((sx * 0.91, 0.0, -0.42)).normalized()
    e2 = Vector((0.0, 1.0, 0.0))
    return S, e1, e2, e3


def pauldron_cap(name, sx, theta0, theta1, radius, mat):
    """Spherical shoulder cap centered on the shoulder joint (narrow, lapped lames)."""
    S, e1, e2, e3 = pauldron_frame(sx)

    def pt(u, v):
        phi = 2 * math.pi * u * 1.02
        th = theta0 + (theta1 - theta0) * v
        rr = radius * (1.0 + 0.10 * (th / 1.6) ** 2)
        return S + (e3 * math.cos(th) + (e1 * math.cos(phi) + e2 * math.sin(phi)) * math.sin(th)) * rr

    return grid(name, pt, 20, 4, mat, gap=0.0, thick=0.008, bind="deform", trim=True, trim_w=0.004,
                trim_iters=1, axis_fn=lambda c, S=S: S)


def build_arms():
    for sx in (1.0, -1.0):
        # Pauldrons: two short lapped lames over the shoulder cap only.
        pauldron_cap(f"Pauldron_{int(sx)}_0", sx, 0.10, 1.12, 0.088, R)
        pauldron_cap(f"Pauldron_{int(sx)}_1", sx, 0.80, 1.62, 0.098, RD)

        # Engraved lotus-petal ribs across the front of the upper lame.
        S, e1, e2, e3 = pauldron_frame(sx)
        for j, th0 in enumerate((0.22, 0.42, 0.62)):
            pts = []
            for i in range(5):
                t = i / 4
                phi = -0.5 * math.pi + (-1.0 + 2.0 * t)
                th = th0 + 0.09 * math.sin(math.pi * t)
                rr = 0.088 * (1.0 + 0.10 * (th / 1.6) ** 2) + 0.0035
                pts.append(S + (e3 * math.cos(th) + (e1 * math.cos(phi) + e2 * math.sin(phi)) * math.sin(th)) * rr)
            curve_tube(f"PauldronRib_{int(sx)}_{j}", pts, [0.5, 0.9, 1.0, 0.9, 0.5], 0.0022, RD,
                       bind="deform", res=0, ures=2)

        # Forearm: left arm gets the red bracer with the sun emblem, right arm gets leather wraps.
        p0, p1 = EL[sx], WR[sx]

        def fore(c, n, sx=sx, t0=0.14, t1=0.92):
            if c.x * sx < 0:
                return False
            t, radial = seg_info(c, EL[sx], WR[sx])
            return t0 <= t <= t1 and radial < 0.080

        bone_lo = f"lowerarm_{'l' if sx > 0 else 'r'}"
        if sx > 0:
            shell("Bracer", fore, gap=0.009, thick=0.008, mat=R, trim=True, trim_w=0.004)
            # steel sun emblem on the outer face of the bracer
            mid = p0 + (p1 - p0) * 0.52
            ax = (p1 - p0).normalized()
            out = Vector((1, 0, 0))
            out = (out - ax * out.dot(ax)).normalized()
            hit, _n, _i, _d = _bvh.ray_cast(mid + out * 0.2, -out)
            surf = (mid + out * 0.2) - out * (_d if hit else 0.05)
            pos = surf + out * 0.022
            q = zquat(out)
            prim("cyl", "SunDisc", G, pos=pos, rot=q, r1=0.022, r2=0.022, scale=(1, 1, 0.007),
                 seg=16)
            prim("torus", "SunRing", G, pos=pos + out * 0.002, rot=q, R=0.026, r=0.0042, seg=20)
            for i in range(8):
                a = 2 * math.pi * i / 8
                side = ax.cross(out).normalized()
                rad = (out.cross(side)).normalized() * math.cos(a) + side * math.sin(a)
                cpos = pos + rad * 0.034 + out * 0.001
                ray = prim("cube", f"SunRay_{i}", R, pos=cpos, rot=zquat(out), scale=(1, 1, 1),
                           bevel=0.0015)
                m_rot = Matrix.Rotation(a, 4, out)
                ray.matrix_world = Matrix.Translation(cpos) @ m_rot @ zquat(out).to_matrix().to_4x4() @ \
                    Matrix.Diagonal(Vector((0.015, 0.006, 0.009))).to_4x4()
                attach(ray, bone_lo)
            for nm in ("SunDisc", "SunRing"):
                attach(bpy.data.objects[nm], bone_lo)
        else:
            forearm_strap(f"ArmStrapA_{int(sx)}", sx, 0.14, 0.92, 1.25, 0.0, 0.024, LEATHER)
            forearm_strap(f"ArmStrapB_{int(sx)}", sx, 0.14, 0.92, 1.25, math.pi, 0.024, LEATHER)


# ---------------------------------------------------------------- back gear: quiver, bow
def build_back():
    # Quiver: diagonal across the back, mouth over the left shoulder blade.
    qb = Vector((-0.080, back_y(-0.080, 0.985) + 0.050, 0.985))
    qt = Vector((0.225, back_y(0.225, 1.555) + 0.054, 1.555))
    qd = (qt - qb).normalized()
    qlen = (qt - qb).length
    attach(prim("cyl", "Quiver", LEATHER, pos=(qb + qt) / 2, rot=zquat(qd), scale=(1, 1, qlen),
                r1=0.036, r2=0.046, seg=16), SP3)
    for nm, pos, R_, r_, mat in (("QuiverRim", qt, 0.047, 0.007, G),
                                 ("QuiverRimLow", qb + qd * 0.05, 0.038, 0.006, LEATHER_D),
                                 ("QuiverBand", qb + qd * (qlen * 0.45), 0.041, 0.005, G),
                                 ("QuiverBand2", qb + qd * (qlen * 0.72), 0.043, 0.004, G)):
        attach(prim("torus", nm, mat, pos=pos, rot=zquat(qd), R=R_, r=r_, seg=20), SP3)
    attach(prim("cyl", "QuiverMouth", M["sole"], pos=qt - qd * 0.012, rot=zquat(qd),
                scale=(1, 1, 0.02), r1=0.040, r2=0.040, seg=16), SP3)

    # Arrows with dark fletching.
    side1 = qd.cross(Vector((0, 1, 0))).normalized()
    side2 = qd.cross(side1).normalized()
    for k in range(4):
        off = side1 * (0.020 * math.cos(k * 1.57 + 0.4)) + side2 * (0.020 * math.sin(k * 1.57 + 0.4))
        base = qt - qd * 0.05 + off
        tip = qt + qd * (0.21 + 0.02 * (k % 2)) + off * 0.5
        attach(seg_between(f"Arrow_{k}", base, tip, 0.0036, WOOD, seg=8), SP3)
        for j in range(2):
            ang = math.pi * j + k * 0.7
            sdir = side1 * math.cos(ang) + side2 * math.sin(ang)
            fp = tip - qd * 0.070 + sdir * 0.010
            fin = prim("cube", f"Fletch_{k}_{j}", M["fletch_red"] if (j + k) % 2 else M["fletch_cream"],
                       pos=fp, rot=zquat(qd), scale=(1, 1, 1), bevel=0.0)
            tdir = qd.cross(sdir).normalized()
            rotm = Matrix((tdir, sdir, qd)).transposed().to_4x4()
            fin.matrix_world = Matrix.Translation(fp) @ rotm @ Matrix.Diagonal(Vector((0.020, 0.003, 0.095))).to_4x4()
            attach(fin, SP3)
        attach(prim("cyl", f"Nock_{k}", G, pos=tip, rot=zquat(qd), scale=(1, 1, 0.014),
                    r1=0.0048, r2=0.0048, seg=8), SP3)

    # Dark leather strap across the chest, lying on the breastplate.
    pts = []
    for i in range(11):
        t = i / 10
        x = 0.135 + (-0.150 - 0.135) * t
        z = 1.470 + (1.100 - 1.470) * t
        pts.append((x, front_y(x, z) - 0.046, z))
    curve_tube("QuiverStrap", pts, [1.0] * len(pts), 0.009, LEATHER_D, bind="deform", res=1, ures=2)

    # Gandiva: dark carved recurve bow on the back. The plane is turned so the curve and the
    # recurved tips read from the front view as well as from the back.
    tilt = 0.20
    e_s = Vector((math.sin(tilt), 0, math.cos(tilt)))
    e_u = Vector((0.98, 0.22, 0.0)).normalized()
    center = Vector((0.275, back_y(0.275, 1.15) + 0.140, 1.13))
    L = 0.78

    def bow_u(s):
        a = abs(s) / L
        return 0.235 * (a ** 1.5) - 0.30 * max(0.0, (a - 0.68) / 0.32) ** 1.8

    pts, radii = [], []
    N = 25
    for i in range(N):
        s = -L + 2 * L * i / (N - 1)
        a = abs(s) / L
        pts.append(center + e_s * s + e_u * bow_u(s))
        radii.append(0.62 + 0.55 * math.exp(-((a - 0.62) / 0.28) ** 2) + 0.30 * math.exp(-(s / 0.10) ** 2)
                     - 0.25 * max(0.0, (a - 0.82) / 0.18))
    curve_tube("Gandiva", pts, radii, 0.0135, BOW, bind=SP3, res=2, ures=2)
    tip_top = center + e_s * L + e_u * bow_u(L)
    tip_bot = center - e_s * L + e_u * bow_u(-L)
    attach(seg_between("BowString", tip_top, tip_bot, 0.0032, M["string"], seg=8), SP3)
    # steel grip, limb rings and tip caps
    attach(prim("cyl", "BowGrip", G, pos=center, rot=zquat(e_s), scale=(1, 1, 0.15), r1=0.017,
                r2=0.017, seg=12), SP3)
    for sgn in (-1, 1):
        for k, s in enumerate((0.24, 0.36, 0.50)):
            p = center + e_s * (sgn * s) + e_u * bow_u(sgn * s)
            d = (center + e_s * (sgn * (s + 0.02)) + e_u * bow_u(sgn * (s + 0.02))) - p
            attach(prim("torus", f"BowRing_{sgn}_{k}", G, pos=p, rot=zquat(d), R=0.016, r=0.0038,
                        seg=16), SP3)
        tp_ = tip_top if sgn > 0 else tip_bot
        dvec = (center + e_s * (sgn * (L - 0.02)) + e_u * bow_u(sgn * (L - 0.02))) - tp_
        attach(prim("sphere", f"BowTip_{sgn}", G, pos=tp_, rot=zquat(dvec), scale=(0.012, 0.012, 0.022),
                    seg=12), SP3)


# ---------------------------------------------------------------- head: hair, topknot, beard, brows
def build_head():
    files = {k: sorted(glob.glob(os.path.join(BASE_DIR, "**", f"{k}.gltf"), recursive=True)) for k in
             ("Hair_SimpleParted", "Hair_Beard", "Eyebrows_Regular")}
    # prefer the versions rigged to the head bone; they land on the head in rest pose
    chosen = {}
    for k, lst in files.items():
        rig = [p for p in lst if "Rigged to Head Bone" in p]
        chosen[k] = (rig or lst or [None])[0]
    log("hair sources", {k: os.path.basename(os.path.dirname(os.path.dirname(v))) if v else None
                         for k, v in chosen.items()})

    def add_hair(key, name, mat, zsquash=1.0):
        p = chosen.get(key)
        if not p:
            log("missing hairstyle", key)
            return None
        bpy.ops.import_scene.gltf(filepath=p)
        new = list(bpy.context.selected_objects)
        mesh = next((o for o in new if o.type == "MESH" and key.split("_")[0].lower() in o.name.lower()), None)
        mesh = mesh or next((o for o in new if o.type == "MESH"), None)
        hairs_arm = next((o for o in new if o.type == "ARMATURE"), None)
        mw = mesh.matrix_world.copy()
        for m in list(mesh.modifiers):
            if m.type == "ARMATURE":
                mesh.modifiers.remove(m)
        mesh.parent = None
        mesh.matrix_world = mw
        if hairs_arm is not None:
            bpy.data.objects.remove(hairs_arm, do_unlink=True)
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

    cap = add_hair("Hair_SimpleParted", "HairCap", HAIR)
    add_hair("Hair_Beard", "Beard", HAIR)
    add_hair("Eyebrows_Regular", "Brows", M["brow"], zsquash=0.78)

    # Topknot: gathered hair cone, bun, steel tie.
    top_z = max((cap.matrix_world @ v.co).z for v in cap.data.vertices) if cap else 1.80
    kx, ky = 0.0, 0.045
    kz = top_z - 0.012
    attach(prim("torus", "TopknotTie", G, pos=(kx, ky, kz + 0.014), R=0.029, r=0.0065, seg=20), HEAD_BONE)
    attach(prim("cyl", "TopknotGather", HAIR, pos=(kx, ky, kz - 0.006), scale=(1, 1, 0.060),
                r1=0.056, r2=0.030, seg=16, bevel=0.0), HEAD_BONE)
    attach(prim("sphere", "TopknotBun", HAIR, pos=(kx, ky + 0.004, kz + 0.052), scale=(0.042, 0.042, 0.050),
                seg=16, rings=10), HEAD_BONE)
    attach(prim("torus", "TopknotWrap", HAIR, pos=(kx, ky + 0.002, kz + 0.034), R=0.035, r=0.012, seg=18),
           HEAD_BONE)

    # Long hair falling down the back to the shoulder blades: three wide locks that
    # start together at the topknot root and spread out lower down.
    for k in (-1, 0, 1):
        x0 = k * 0.040
        pts = [(x0 * 0.30, 0.070, 1.815),
               (x0 * 0.80 + 0.004, 0.098, 1.772),
               (x0 * 1.00 - 0.004, 0.122, 1.705),
               (x0 * 1.08 + 0.004, 0.136, 1.630),
               (x0 * 1.04 - 0.003, 0.134, 1.555),
               (x0 * 0.98, 0.128, 1.478 + 0.034 * abs(k))]
        curve_tube(f"BackLock_{k}", pts, [0.85, 1.05, 1.12, 1.05, 0.85, 0.30], 0.036, HAIR,
                   bind=HEAD_BONE, res=2, ures=3)

    # Side locks (thicker clump) and two loose thin strands falling by the ears.
    for sx in (-1.0, 1.0):
        pts = [(sx * 0.060, -0.020, top_z - 0.070), (sx * 0.078, -0.030, 1.730), (sx * 0.084, -0.032, 1.670),
               (sx * 0.082, -0.028, 1.620), (sx * 0.074, -0.020, 1.585)]
        curve_tube(f"SideLock_{int(sx)}", pts, [0.55, 1.0, 0.9, 0.6, 0.22], 0.0075, HAIR, bind=HEAD_BONE,
                   res=1, ures=3)
        pts2 = [(sx * 0.070, -0.038, top_z - 0.055), (sx * 0.086, -0.048, 1.745), (sx * 0.092, -0.052, 1.695),
                (sx * 0.089, -0.050, 1.645), (sx * 0.083, -0.044, 1.610)]
        curve_tube(f"LooseStrand_{int(sx)}", pts2, [0.5, 0.85, 0.8, 0.55, 0.18], 0.0052, HAIR, bind=HEAD_BONE,
                   res=1, ures=3)


for nm, fn in (("torso", build_torso), ("belt and kilt", build_belt_and_kilt), ("legs", build_legs),
               ("arms", build_arms), ("back gear", build_back)):
    step(nm, fn)
step("head", build_head)
