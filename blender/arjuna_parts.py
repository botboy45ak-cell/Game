"""Arjuna v7 build module. Entry point: blender/build_arjuna.py."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arjuna_core import *  # noqa: F401,F403
from arjuna_core import _bvh, _kd  # noqa: F401
from arjuna_kit import *  # noqa: F401,F403

def limb_band(name, z0, z1, pad, mat, thick=0.006, sides=(-1.0, 1.0), nseg=28, rows=3, y_c=0.065,
              x_c=0.113, trim=True, trim_w=0.004, trim_mat=None):
    """Leather band/strap that wraps a leg cleanly, fitted by casting rays out from the leg axis."""
    for sx in sides:
        def pt(u, v, sx=sx):
            ang = 2 * math.pi * u
            z = z0 + (z1 - z0) * v
            d = Vector((math.sin(ang), -math.cos(ang), 0))
            hit, _n, _i, dist = _bvh.ray_cast(Vector((x_c * sx, y_c, z)), d, 0.25)
            r = dist if hit else 0.06
            return Vector((x_c * sx + d.x * (r + pad), y_c + d.y * (r + pad), z))

        grid(f"{name}_{int(sx)}", pt, nseg, rows, mat, gap=0.0, thick=thick, bind=PEL, trim=trim,
             trim_w=trim_w, trim_mat=trim_mat or mat,
             axis_fn=lambda c, sx=sx: Vector((x_c * sx, y_c, c.z)))


# ---------------------------------------------------------------- torso armor
def build_torso():
    # Gorget: tall red collar around the neck with a gold rim.
    shell("Gorget",
          lambda c, n: 1.475 <= c.z <= 1.585 and abs(c.x) < 0.125 and -0.10 < c.y < 0.115,
          gap=0.016, thick=0.010, mat=R, trim=True, trim_w=0.005)
    shell("GorgetBase",
          lambda c, n: 1.44 <= c.z <= 1.50 and abs(c.x) < 0.155 and c.y < 0.055,
          gap=0.022, thick=0.008, mat=RD, trim=True, trim_w=0.0045)

    def torso(c, n):
        if is_arm(c, 0.070):
            return False
        if c.z > 1.50:
            return False
        if c.z > 1.44 and abs(c.x) < 0.085 and c.y < 0.05:
            return False
        return True

    # Layered breastplate bands, lapped like the approved concept (lower gap = under layer).
    shell("CuirassLower", lambda c, n: torso(c, n) and 1.075 <= c.z <= 1.24,
          gap=0.010, thick=0.009, mat=R, trim=True, trim_w=0.0045)
    shell("CuirassMid", lambda c, n: torso(c, n) and 1.215 <= c.z <= 1.36,
          gap=0.018, thick=0.010, mat=R, trim=True, trim_w=0.0045)
    shell("CuirassUpper", lambda c, n: torso(c, n) and 1.335 <= c.z <= 1.505,
          gap=0.026, thick=0.011, mat=R, trim=True, trim_w=0.0045,
          trim_filter=lambda mid, nn: mid.z < 1.37 or mid.z > 1.47)

    # Raised centre ridge from collar to waist (gold piping over the breastplate).
    pts = []
    for i in range(11):
        z = 1.12 + (1.46 - 1.12) * i / 10
        pts.append((0.0, front_y(0.0, z) - 0.043, z))
    curve_tube("ChestRidge", pts, [1.0] * len(pts), 0.0075, G, bind="deform")

    # Two gold chest lines sweeping from the collar out to the shoulders (V neckline).
    for sx in (-1.0, 1.0):
        pts = []
        for i in range(9):
            t = i / 8
            x = sx * (0.012 + 0.135 * t)
            z = 1.475 - 0.055 * t * t
            pts.append((x, front_y(x, z) - 0.041, z))
        curve_tube(f"Neckline_{sx}", pts, [1.0] * len(pts), 0.006, G, bind="deform")



# ---------------------------------------------------------------- belt and kilt
def kilt_radii(z):
    v = max(0.0, min(1.0, (1.075 - z) / (1.075 - 0.56)))
    k = v ** 0.9
    return 0.185 + 0.095 * k, 0.120 + 0.090 * k


def build_belt_and_kilt():
    def keep_belt(c, n):
        return 0.985 <= c.z <= 1.085 and not is_arm(c, 0.07)

    shell("Belt", keep_belt, gap=0.020, thick=0.011, mat=LEATHER, trim=True, trim_w=0.0045)
    shell("Sash", lambda c, n: 1.012 <= c.z <= 1.058 and not is_arm(c, 0.07),
          gap=0.040, thick=0.007, mat=LEATHER_D, trim=True, trim_w=0.004, trim_mat=RD)

    by = front_y(0.0, 1.035) - 0.062
    prim("cube", "Buckle", G, pos=(0, by, 1.035), scale=(0.060, 0.018, 0.062), bevel=0.007)
    prim("sphere", "BuckleGem", R, pos=(0, by - 0.012, 1.035), scale=(0.017, 0.010, 0.019))
    for sx in (-1.0, 1.0):
        prim("cube", f"BuckleWing_{sx}", G, pos=(sx * 0.055, by + 0.004, 1.035),
             scale=(0.045, 0.014, 0.032), bevel=0.006)
    for o in [bpy.data.objects["Buckle"], bpy.data.objects["BuckleGem"],
              bpy.data.objects["BuckleWing_1.0"], bpy.data.objects["BuckleWing_-1.0"]]:
        attach(o, PEL)

    # Dark kilt skirt, flared to just above the knee.
    def kilt_pt(u, v):
        ang = 2 * math.pi * u
        z = 1.085 - v * (1.085 - 0.56)
        rx, ry = kilt_radii(z)
        wob = 1.0 + 0.03 * math.sin(ang * 9.0) * v
        fold = 0.018 * math.cos(ang * 9.0) * v
        return Vector(((rx * wob + fold) * math.sin(ang), 0.02 - (ry * wob + fold) * math.cos(ang),
                       z - 0.03 * v * abs(math.sin(ang * 4.5))))

    # closed wrap: build with an overlap column
    def kilt_closed(u, v):
        ang = 2 * math.pi * (u * 1.03)
        z = 1.085 - v * (1.085 - 0.56)
        rx, ry = kilt_radii(z)
        wob = 1.0 + 0.03 * math.sin(ang * 9.0) * v
        fold = 0.018 * math.cos(ang * 9.0) * v
        return Vector(((rx * wob + fold) * math.sin(ang), 0.02 - (ry * wob + fold) * math.cos(ang),
                       z - 0.03 * v * abs(math.sin(ang * 4.5))))

    grid("Kilt", kilt_closed, 72, 10, CLOTH, gap=0.0, thick=0.007, bind=PEL, trim=True, trim_w=0.004,
         trim_mat=CLOTH, axis_fn=lambda c: Vector((0, 0.02, c.z)))

    # Red front tabard with a pointed hem and gold trim.
    def flap_pt(u, v):
        half = 0.078 * (1.0 - 0.30 * v)
        x = (u * 2 - 1) * half
        zb = 0.60 - 0.085 * (1.0 - abs(u * 2 - 1))
        z = 1.075 + v * (zb - 1.075)
        rx, ry = kilt_radii(z)
        bulge = 1.0 - (x / max(rx, 1e-3)) ** 2
        y = 0.02 - ry * math.sqrt(max(0.05, bulge)) - 0.020 - 0.012 * v
        return Vector((x, y, z))

    grid("Tabard", flap_pt, 16, 14, R, gap=0.0, thick=0.009, bind=PEL, trim=True, trim_w=0.0045,
         axis_fn=lambda c: Vector((0, 0.02, c.z)))
    # gold sun disc on the tabard
    ty = 0.02 - kilt_radii(0.86)[1] - 0.036
    prim("cyl", "TabardSun", G, pos=(0, ty, 0.86), rot=(math.radians(90), 0, 0), scale=(1, 1, 0.014),
         r1=0.022, r2=0.022, seg=20)
    bpy.data.objects["TabardSun"].scale = (1, 1, 1)
    attach(bpy.data.objects["TabardSun"], PEL)

    # Red tassets, two lapped plates per side.
    for sx in (-1.0, 1.0):
        for k, (ztop, zbot, a0, a1, extra, flare) in enumerate((
                (1.045, 0.845, 0.54, 1.38, 0.030, 0.006),
                (0.925, 0.705, 0.50, 1.33, 0.042, 0.016))):
            def tass_pt(u, v, sx=sx, ztop=ztop, zbot=zbot, a0=a0, a1=a1, extra=extra, flare=flare):
                a = (a0 + (a1 - a0) * u) * sx
                zb = zbot - 0.045 * abs(u * 2 - 1) ** 1.5
                z = ztop + v * (zb - ztop)
                rx, ry = kilt_radii(z)
                rx += extra + flare * v
                ry += extra + flare * v
                return Vector((rx * math.sin(a), 0.02 - ry * math.cos(a), z))

            grid(f"Tasset_{int(sx)}_{k}", tass_pt, 12, 8, R if k == 0 else RD, gap=0.0, thick=0.009,
                 bind=PEL, trim=True, trim_w=0.0045,
                 axis_fn=lambda c: Vector((0, 0.02, c.z)))
        # small hanging counter plate on the side seam
        def side_pt(u, v, sx=sx):
            a = (1.45 + 0.32 * u) * sx
            z = 0.97 + v * (0.72 - 0.97)
            rx, ry = kilt_radii(z)
            return Vector(((rx + 0.050) * math.sin(a), 0.02 - (ry + 0.050) * math.cos(a), z))
        grid(f"TassetSide_{int(sx)}", side_pt, 6, 8, RD, gap=0.0, thick=0.008, bind=PEL, trim=True,
             trim_w=0.005, axis_fn=lambda c: Vector((0, 0.02, c.z)))


# ---------------------------------------------------------------- legs
def build_legs():
    # Dark shorts under the kilt down to the knee.
    shell("Shorts", lambda c, n: 0.455 <= c.z <= 0.80 and abs(c.x) < 0.26,
          gap=0.008, thick=0.005, mat=CLOTH, trim=True, trim_w=0.004, trim_mat=CLOTH)

    # Red thigh plates on the front of each thigh, red knee guards.
    for sx in (-1.0, 1.0):
        shell(f"ThighPlate_{int(sx)}",
              lambda c, n, sx=sx: 0.615 <= c.z <= 0.885 and c.x * sx > 0.025 and c.y < 0.05
              and abs(c.x) < 0.25,
              gap=0.024, thick=0.010, mat=R, trim=True, trim_w=0.0045)
        shell(f"KneeGuard_{int(sx)}",
              lambda c, n, sx=sx: 0.475 <= c.z <= 0.60 and c.x * sx > 0.025 and c.y < 0.055,
              gap=0.028, thick=0.010, mat=R, trim=True, trim_w=0.0045)

    # Red shin greaves (front half) with a gold rim, and leather straps over them.
    shell("Greaves", lambda c, n: 0.135 <= c.z <= 0.50 and c.y < 0.075 and abs(c.x) < 0.26,
          gap=0.010, thick=0.009, mat=R, trim=True, trim_w=0.0045,
          trim_filter=lambda mid, nn: True)
    for i, (z0, z1) in enumerate(((0.222, 0.256), (0.312, 0.346), (0.402, 0.436))):
        yc = 0.085 - (0.5 * (z0 + z1) - 0.086) / (0.542 - 0.086) * (0.088 - 0.036)
        limb_band(f"GreaveStrap_{i}", z0, z1, 0.025, LEATHER, thick=0.007, y_c=yc, trim=True,
                  trim_w=0.0035, trim_mat=LEATHER_D)
    # Leather boots: shell over the feet, cuffed ankle, dark sole.
    shell("Boots", lambda c, n: c.z <= 0.215 and abs(c.x) < 0.26, gap=0.020, thick=0.012,
          mat=LEATHER, trim=False, pre_smooth=6)
    limb_band("BootCuffs", 0.160, 0.250, 0.024, LEATHER_D, thick=0.009, y_c=0.082, trim=True,
              trim_w=0.005)
    for sx in (-1.0, 1.0):
        toe = prim("sphere", f"BootToe_{int(sx)}", LEATHER, pos=(sx * 0.112, -0.082, 0.046),
                   scale=(0.062, 0.088, 0.048))
        attach(toe, "foot_r" if sx < 0 else "foot_l")
        sole = prim("cube", f"Sole_{int(sx)}", M["sole"], pos=(sx * 0.112, -0.040, -0.004),
                    scale=(0.104, 0.265, 0.026), bevel=0.012)
        attach(sole, "foot_r" if sx < 0 else "foot_l")


# ---------------------------------------------------------------- arms
def build_arms():
    for sx in (1.0, -1.0):
        # Pauldrons: three lapped lames cut from the shoulder and upper arm surface.
        specs = (
            (1.415, 1.58, 0.150, 0.30),   # cap over the deltoid
            (1.325, 1.44, 0.172, 0.33),   # middle lame
            (1.245, 1.355, 0.180, 0.33),  # lower lame
        )
        for k, (z0, z1, xlo, xhi) in enumerate(specs):
            def keep(c, n, sx=sx, z0=z0, z1=z1, xlo=xlo, xhi=xhi):
                if not (z0 <= c.z <= z1):
                    return False
                if not (xlo <= abs(c.x) <= xhi):
                    return False
                if c.x * sx < 0:
                    return False
                t, radial = seg_info(c, UP[sx], EL[sx])
                if k == 0:
                    return radial < 0.135 or c.z > 1.47
                return t > -0.10 and radial < 0.105
            shell(f"Pauldron_{int(sx)}_{k}", keep, gap=0.019 + 0.005 * (k > 0),
                  thick=0.009, mat=R if k != 1 else RD, trim=True, trim_w=0.0045)
        # gold boss on the top pauldron
        tp = UP[sx] + Vector((sx * 0.020, 0.0, 0.085))
        boss = prim("sphere", f"PauldronBoss_{int(sx)}", G, pos=tp, scale=(0.022, 0.022, 0.016))
        attach(boss, f"upperarm_{'l' if sx > 0 else 'r'}")

        # Forearm: left arm gets the red bracer with the sun emblem, right arm gets leather wraps.
        p0, p1 = EL[sx], WR[sx]

        def fore(c, n, sx=sx, t0=0.10, t1=0.94):
            if c.x * sx < 0:
                return False
            t, radial = seg_info(c, EL[sx], WR[sx])
            return t0 <= t <= t1 and radial < 0.085

        bone_lo = f"lowerarm_{'l' if sx > 0 else 'r'}"
        if sx > 0:
            shell("Bracer", fore, gap=0.010, thick=0.009, mat=R, trim=True, trim_w=0.0045)
            # sun emblem on the outer face of the bracer
            mid = p0 + (p1 - p0) * 0.52
            ax = (p1 - p0).normalized()
            out = Vector((1, 0, 0))
            out = (out - ax * out.dot(ax)).normalized()
            hit, _n, _i, _d = _bvh.ray_cast(mid + out * 0.2, -out)
            surf = (mid + out * 0.2) - out * (_d if hit else 0.05)
            pos = surf + out * 0.024
            q = zquat(out)
            prim("cyl", "SunDisc", G, pos=pos, rot=q, r1=0.023, r2=0.023, scale=(1, 1, 0.008),
                 seg=24)
            prim("torus", "SunRing", G, pos=pos + out * 0.002, rot=q, R=0.027, r=0.0045, seg=28)
            for i in range(8):
                a = 2 * math.pi * i / 8
                side = ax.cross(out).normalized()
                rad = (out.cross(side)).normalized() * math.cos(a) + side * math.sin(a)
                cpos = pos + rad * 0.036 + out * 0.001
                ray = prim("cube", f"SunRay_{i}", R, pos=cpos, rot=zquat(out), scale=(0.016, 0.007, 0.010),
                           bevel=0.002)
                # rotate the tiny ray around the outward axis so it points radially
                m_rot = Matrix.Rotation(a, 4, out)
                ray.matrix_world = Matrix.Translation(cpos) @ m_rot @ zquat(out).to_matrix().to_4x4() @ \
                    Matrix.Diagonal(Vector((0.016, 0.007, 0.010))).to_4x4()
                attach(ray, bone_lo)
            for nm in ("SunDisc", "SunRing"):
                attach(bpy.data.objects[nm], bone_lo)
        else:
            for i, (a, b) in enumerate(((0.24, 0.42), (0.43, 0.61), (0.62, 0.82))):
                shell(f"ArmWrap_{i}", lambda c, n, sx=sx, a=a, b=b: c.x * sx > 0 and
                      a <= seg_info(c, EL[sx], WR[sx])[0] <= b and seg_info(c, EL[sx], WR[sx])[1] < 0.085,
                      gap=0.008, thick=0.007, mat=LEATHER, trim=True, trim_w=0.0035, trim_mat=LEATHER_D)
            # small red guard plate on the outer forearm
            shell("ForearmGuard", lambda c, n: c.x * -1.0 > 0 and 0.30 <= seg_info(c, EL[-1.0], WR[-1.0])[0] <= 0.68
                  and c.x < -0.255 and seg_info(c, EL[-1.0], WR[-1.0])[1] < 0.085,
                  gap=0.014, thick=0.008, mat=R, trim=True, trim_w=0.0045)


# ---------------------------------------------------------------- back gear: quiver, bow
def build_back():
    # Quiver: diagonal across the back, mouth over the right shoulder blade.
    qb = Vector((0.015, back_y(0.015, 0.99) + 0.058, 0.99))
    qt = Vector((-0.165, back_y(-0.165, 1.56) + 0.058, 1.56))
    qd = (qt - qb).normalized()
    qlen = (qt - qb).length
    prim("cyl", "Quiver", LEATHER, pos=(qb + qt) / 2, rot=zquat(qd), scale=(1, 1, qlen),
         r1=0.040, r2=0.050, seg=28, bevel=0.0)
    attach(bpy.data.objects["Quiver"], SP3)
    qrow = prim("torus", "QuiverRim", G, pos=qt, rot=zquat(qd), R=0.051, r=0.007, seg=32)
    attach(qrow, SP3)
    qrt = prim("torus", "QuiverRimLow", LEATHER_D, pos=qb + qd * 0.05, rot=zquat(qd), R=0.042, r=0.006, seg=32)
    attach(qrt, SP3)
    qin = prim("cyl", "QuiverMouth", M["sole"], pos=qt - qd * 0.012, rot=zquat(qd), scale=(1, 1, 0.02),
               r1=0.044, r2=0.044, seg=24)
    attach(qin, SP3)
    qmid = prim("torus", "QuiverBand", G, pos=qb + qd * (qlen * 0.45), rot=zquat(qd), R=0.044, r=0.005, seg=32)
    attach(qband := qmid, SP3)

    # Arrows with fletching.
    side1 = qd.cross(Vector((0, 1, 0))).normalized()
    side2 = qd.cross(side1).normalized()
    for k in range(5):
        off = side1 * (0.022 * math.cos(k * 1.26)) + side2 * (0.022 * math.sin(k * 1.26))
        base = qt - qd * 0.05 + off
        tip = qt + qd * (0.20 + 0.025 * (k % 3)) + off * 0.55
        seg_between(f"Arrow_{k}", base, tip, 0.0038, WOOD, seg=10)
        attach(bpy.data.objects[f"Arrow_{k}"], SP3)
        for j in range(3):
            ang = 2 * math.pi * j / 3 + k
            sdir = side1 * math.cos(ang) + side2 * math.sin(ang)
            fp = tip - qd * 0.075 + sdir * 0.013
            fin = prim("cube", f"Fletch_{k}_{j}", M["fletch_cream"] if (j + k) % 2 else M["fletch_red"],
                       pos=fp, rot=zquat(qd), scale=(0.016, 0.0025, 0.085), bevel=0.0)
            # orient: thin along sdir, long along qd, wide along the tangent
            tdir = qd.cross(sdir).normalized()
            fwd = qd
            rotm = Matrix((tdir, sdir, fwd)).transposed().to_4x4()
            fin.matrix_world = Matrix.Translation(fp) @ rotm @ Matrix.Diagonal(Vector((0.022, 0.003, 0.098))).to_4x4()
            attach(fin, SP3)
        # nock cap
        nock = prim("cyl", f"Nock_{k}", G, pos=tip, rot=zquat(qd), scale=(1, 1, 0.016), r1=0.005, r2=0.005, seg=10)
        attach(nock, SP3)

    # Leather strap across the chest, lying on the breastplate.
    pts = []
    for i in range(13):
        t = i / 12
        x = -0.150 + (0.185 - (-0.150)) * t
        z = 1.470 + (1.090 - 1.470) * t
        pts.append((x, front_y(x, z) - 0.050, z))
    curve_tube("QuiverStrap", pts, [1.0] * len(pts), 0.011, LEATHER, bind="deform")

    # Gandiva: dark recurve bow carried diagonally on the back.
    tilt = 0.28
    e_s = Vector((math.sin(tilt), 0, math.cos(tilt)))
    e_u = Vector((0, 1, 0))
    center = Vector((0.085, back_y(0.085, 1.15) + 0.110, 1.15))

    def bow_u(s):
        a = abs(s) / 0.76
        return 0.175 * (a ** 1.6) - 0.300 * max(0.0, (abs(s) - 0.44) / 0.32) ** 2.0

    pts, radii = [], []
    N = 49
    for i in range(N):
        s = -0.76 + 1.52 * i / (N - 1)
        p = center + e_s * s + e_u * bow_u(s)
        pts.append(p)
        radii.append(0.75 + 0.45 * math.exp(-((abs(s) / 0.76 - 0.55) / 0.25) ** 2) + 0.25 * math.exp(-(s / 0.09) ** 2))
    bow = curve_tube("Gandiva", pts, radii, 0.0125, BOW, bind=SP3, res=3)
    tip_top = center + e_s * 0.76 + e_u * bow_u(0.76)
    tip_bot = center + e_s * (-0.76) + e_u * bow_u(-0.76)
    string = seg_between("BowString", tip_top, tip_bot, 0.0016, M["string"], seg=8)
    attach(string, SP3)
    # gold grip + limb wraps + tip caps
    grip = prim("cyl", "BowGrip", G, pos=center, rot=zquat(e_s), scale=(1, 1, 0.15), r1=0.016, r2=0.016, seg=20)
    bpy.data.objects["BowGrip"].scale = (1, 1, 1)
    attach(bpy.data.objects["BowGrip"], SP3)
    for sgn in (-1, 1):
        for k, s in enumerate((0.25, 0.34)):
            p = center + e_s * (sgn * s) + e_u * bow_u(sgn * s)
            d = (center + e_s * (sgn * (s + 0.02)) + e_u * bow_u(sgn * (s + 0.02))) - p
            ring = prim("torus", f"BowWrap_{sgn}_{k}", G, pos=p, rot=zquat(d), R=0.015, r=0.004, seg=20)
            attach(ring, SP3)
        tp_ = tip_top if sgn > 0 else tip_bot
        cap = prim("sphere", f"BowTip_{sgn}", G, pos=tp_, scale=(0.013, 0.013, 0.018))
        attach(cap, SP3)


# ---------------------------------------------------------------- head: hair, topknot, beard, brows
def build_head():
    base_hairstyles = os.path.join(BASE_DIR, "**", "Hair_SimpleParted.gltf")
    files = {k: sorted(glob.glob(os.path.join(BASE_DIR, "**", f"{k}.gltf"), recursive=True)) for k in
             ("Hair_SimpleParted", "Hair_Long", "Hair_Beard", "Eyebrows_Regular")}
    # prefer the versions rigged to the head bone; they land on the head in rest pose
    chosen = {}
    for k, lst in files.items():
        rig = [p for p in lst if "Rigged to Head Bone" in p]
        chosen[k] = (rig or lst or [None])[0]
    log("hair sources", {k: os.path.basename(os.path.dirname(os.path.dirname(v))) if v else None
                         for k, v in chosen.items()})

    def add_hair(key, name, mat, extra_scale=None, extra_off=None):
        p = chosen.get(key)
        if not p:
            log("missing hairstyle", key)
            return None
        bpy.ops.import_scene.gltf(filepath=p)
        new = list(bpy.context.selected_objects)
        mesh = next((o for o in new if o.type == "MESH" and key.split("_")[0].lower() in o.name.lower()), None)
        mesh = mesh or next((o for o in new if o.type == "MESH"), None)
        hairs_arm = next((o for o in new if o.type == "ARMATURE"), None)
        # keep the mesh in world space, drop its helper armature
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
        if extra_scale is not None or extra_off is not None:
            sc_ = Vector(extra_scale or (1, 1, 1))
            off = Vector(extra_off or (0, 0, 0))
            for v in mesh.data.vertices:
                v.co = Vector((v.co.x * sc_.x, v.co.y * sc_.y, v.co.z * sc_.z)) + off
        attach(mesh, HEAD_BONE)
        return mesh

    cap = add_hair("Hair_SimpleParted", "HairCap", HAIR)
    add_hair("Hair_Beard", "Beard", HAIR)
    add_hair("Eyebrows_Regular", "Brows", HAIR)

    # Topknot: gathered hair cone, bun, gold tie.
    crown = body_top = max(v.co.z for v in body.data.vertices)
    log("head top", round(body_top, 3), "hair cap top", round(max((cap.matrix_world @ v.co).z for v in cap.data.vertices), 3) if cap else None)
    hb = bh(HEAD_BONE)
    log("head bone", [round(v, 3) for v in hb])
    top_z = max((cap.matrix_world @ v.co).z for v in cap.data.vertices) if cap else 1.80
    # the hair cap sits ~1.84; put the knot just behind it on the crown
    kx, ky = 0.0, 0.045
    kz = top_z - 0.012
    tie = prim("torus", "TopknotTie", G, pos=(kx, ky, kz + 0.016), R=0.033, r=0.0075, seg=28)
    attach(tie, HEAD_BONE)
    gath = prim("cyl", "TopknotGather", HAIR, pos=(kx, ky, kz - 0.004), scale=(1, 1, 0.07), r1=0.062, r2=0.034,
                seg=24, bevel=0.0)
    attach(gath, HEAD_BONE)
    bun = prim("sphere", "TopknotBun", HAIR, pos=(kx, ky + 0.004, kz + 0.060), scale=(0.046, 0.046, 0.054))
    attach(bun, HEAD_BONE)
    # a wrap of hair around the bun base
    wrap = prim("torus", "TopknotWrap", HAIR, pos=(kx, ky + 0.002, kz + 0.040), R=0.040, r=0.014, seg=28)
    attach(wrap, HEAD_BONE)

    # Side locks falling in front of the ears (swept back along the temples).
    for sx in (-1.0, 1.0):
        pts = [(sx * 0.064, -0.036, top_z - 0.075), (sx * 0.083, -0.050, 1.740), (sx * 0.088, -0.052, 1.680),
               (sx * 0.082, -0.044, 1.630), (sx * 0.072, -0.034, 1.600)]
        curve_tube(f"SideLock_{int(sx)}", pts, [0.55, 1.0, 0.9, 0.6, 0.22], 0.0095, HAIR, bind=HEAD_BONE)
        pts2 = [(sx * 0.072, 0.010, top_z - 0.075), (sx * 0.088, 0.018, 1.715), (sx * 0.090, 0.022, 1.650),
                (sx * 0.082, 0.020, 1.600), (sx * 0.070, 0.012, 1.565)]
        curve_tube(f"BackLock_{int(sx)}", pts2, [0.5, 0.95, 0.9, 0.6, 0.25], 0.0095, HAIR, bind=HEAD_BONE)


for nm, fn in (("torso", build_torso), ("belt and kilt", build_belt_and_kilt), ("legs", build_legs),
               ("arms", build_arms), ("back gear", build_back)):
    step(nm, fn)
step("head", build_head)
