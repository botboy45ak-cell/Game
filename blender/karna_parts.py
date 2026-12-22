"""Karna v1 build module: the armour, the crown, the dhoti, and the bow.

Everything is fitted to the real body surface: plates are cut from a copy of the
body mesh, pushed off the skin, solidified and edged with gold trim. Weights are
copied, so every piece follows the rig and the animation clips.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from karna_core import *  # noqa: F401,F403
from karna_core import _bvh, _kd  # noqa: F401

# ---------------------------------------------------------------- body landmarks (scaled body)
HIP = bh("pelvis").z
NECK = bh("neck_01").z
SHOULDER = bh("upperarm_l").z
KNEE = bh("calf_l").z
ANKLE = bh("foot_l").z
HEADZ = bh("Head").z
HEAD_TOP = max(v.co.z for v in body.data.vertices)
log("landmarks hip", round(HIP, 3), "shoulder", round(SHOULDER, 3), "neck", round(NECK, 3),
    "knee", round(KNEE, 3), "head", round(HEADZ, 3), "top", round(HEAD_TOP, 3))

CUIRASS_LO = HIP + 0.075
CUIRASS_HI = NECK - 0.085
WAIST = HIP + 0.055


def plate(name, keep, mat, gap, thick, trim=GOLD_B, trim_w=0.0042, **kw):
    """A plate cut from the body. `trim` is the edge material, or None for a plain edge."""
    want = kw.pop("trim", True)
    tmat = kw.pop("trim_mat", trim)
    tw = kw.pop("trim_w", trim_w)
    use = bool(want) and tmat is not None
    return shell(name, keep, gap=gap, thick=thick, mat=mat, trim=use,
                 trim_mat=tmat if use else GOLD_B, trim_w=tw, **kw)


def disc(name, pos, out, r, h, mat, bone=SP3, seg=20):
    """Flat gold disc facing `out`."""
    o = prim("cyl", name, mat, pos=pos, rot=zquat(out), r1=r, r2=r, scale=(1, 1, h), seg=seg)
    attach(o, bone)
    return o


def ring(name, pos, out, R, r, mat, bone=SP3, seg=22):
    o = prim("torus", name, mat, pos=pos, rot=zquat(out), R=R, r=r, seg=seg)
    attach(o, bone)
    return o


def sun(name, center, out, bone, r_disc=0.050, rays=12, ray_len=0.030, mat=GOLD, rim=GOLD_B):
    """The sun disc: bright boss, red inner ring, gold rim and flame rays."""
    disc(name + "_boss", center + out * 0.004, out, r_disc * 0.62, 0.008, GOLD_B, bone, seg=18)
    disc(name + "_inner", center + out * 0.001, out, r_disc * 0.80, 0.006, RED_D, bone, seg=20)
    ring(name + "_rim", center + out * 0.005, out, r_disc, 0.006, rim, bone)
    side = out.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = out.cross(Vector((1, 0, 0)))
    side.normalize()
    up = out.cross(side).normalized()
    for i in range(rays):
        a = 2 * math.pi * i / rays
        rad = side * math.cos(a) + up * math.sin(a)
        if i % 2 == 0:
            ln, wd = ray_len, 0.008
        else:
            ln, wd = ray_len * 0.68, 0.006
        cpos = center + rad * (r_disc + ln * 0.5) + out * 0.001
        ray = prim("cube", f"{name}_ray_{i}", mat, pos=cpos, rot=zquat(out), scale=(1, 1, 1), bevel=0.0012)
        rotm = Matrix((rad, out.cross(rad).normalized(), out)).transposed().to_4x4()
        ray.matrix_world = Matrix.Translation(cpos) @ rotm @ \
            Matrix.Diagonal(Vector((ln, wd, 0.008))).to_4x4()
        attach(ray, bone)


# ---------------------------------------------------------------- torso: kavacha
def build_torso():
    # Red cloth at the throat and the waist, where the gold plates leave a gap.
    plate("ThroatCloth", lambda c, n: NECK - 0.10 <= c.z <= NECK + 0.005 and abs(c.x) < 0.10
          and c.y < 0.03, RED_C, gap=0.008, thick=0.004, trim=None, trim_w=0.0)
    plate("WaistCloth", lambda c, n: CUIRASS_LO - 0.05 <= c.z <= CUIRASS_LO + 0.02
          and not is_arm(c, 0.075), RED_C, gap=0.008, thick=0.004, trim=None, trim_w=0.0)

    def torso(c, n):
        if is_arm(c, 0.078):
            return False
        if c.z > CUIRASS_HI + 0.005 or c.z < CUIRASS_LO:
            return False
        # keep the throat open
        if c.z > NECK - 0.055 and abs(c.x) < 0.075 and c.y < 0.04:
            return False
        return True

    # Gold breastplate and backplate, split so red cloth shows at the sides.
    plate("Breastplate", lambda c, n: torso(c, n) and c.y < 0.025, GOLD, gap=0.017, thick=0.011,
          trim=RED_C, trim_w=0.0050)
    plate("Backplate", lambda c, n: torso(c, n) and c.y > 0.045, GOLD, gap=0.017, thick=0.011,
          trim=False)
    # Red side panels under the gold plates.
    plate("SideGuard_L", lambda c, n: torso(c, n) and 0.02 <= c.y <= 0.06 and c.x > 0, RED,
          gap=0.012, thick=0.007, trim=False)
    plate("SideGuard_R", lambda c, n: torso(c, n) and 0.02 <= c.y <= 0.06 and c.x < 0, RED,
          gap=0.012, thick=0.007, trim=False)

    # Gold collar around the base of the neck.
    plate("Gorget", lambda c, n: NECK - 0.075 <= c.z <= NECK + 0.005 and abs(c.x) < 0.13
          and -0.11 < c.y < 0.12, GOLD, gap=0.018, thick=0.009, trim=False)
    plate("GorgetRim", lambda c, n: NECK - 0.090 <= c.z <= NECK - 0.070 and abs(c.x) < 0.14,
          RED, gap=0.028, thick=0.006, trim=False)

    # Two gold ribs sweeping from the collar down to the sides of the chest.
    for sx in (-1.0, 1.0):
        pts = []
        for i in range(9):
            t = i / 8
            x = sx * (0.020 + 0.150 * t)
            z = (NECK - 0.075) - 0.070 * t * t
            pts.append((x, front_y(x, z) - 0.032, z))
        curve_tube(f"ChestRib_{int(sx)}", pts, [1.0] * len(pts), 0.0055, GOLD_B, bind="deform", res=1, ures=2)

    # The sun disc on the chest: Karna's own emblem.
    sz = HIP + 0.34
    sc = Vector((0.0, front_y(0.0, sz) - 0.036, sz))
    sun("ChestSun", sc, Vector((0.0, -1.0, 0.0)), SP3, r_disc=0.058, rays=12, ray_len=0.034)

    # Three red lames laced with gold across the belly.
    for i, (z0, z1) in enumerate(((WAIST + 0.005, WAIST + 0.045),
                                  (WAIST - 0.038, WAIST + 0.012),
                                  (WAIST - 0.080, WAIST - 0.030))):
        plate(f"BellyLame_{i}",
              lambda c, n, z0=z0, z1=z1: z0 <= c.z <= z1 and not is_arm(c, 0.075) and c.y < 0.09,
              RED, gap=0.020 + 0.002 * i, thick=0.006, trim=False)


# ---------------------------------------------------------------- pauldrons and arms
def shoulder_frame(sx):
    S = UP[sx] + Vector((sx * 0.020, 0.012, 0.010))
    e3 = Vector((sx * 0.52, 0.0, 0.86)).normalized()
    e1 = Vector((sx * 0.86, 0.0, -0.52)).normalized()
    e2 = Vector((0.0, 1.0, 0.0))
    return S, e1, e2, e3


def pauldron(name, sx, theta0, theta1, radius, mat, trim=GOLD_B):
    S, e1, e2, e3 = shoulder_frame(sx)

    def pt(u, v):
        phi = 2 * math.pi * u * 1.01
        th = theta0 + (theta1 - theta0) * v
        rr = radius * (1.0 + 0.11 * (th / 1.6) ** 2)
        return S + (e3 * math.cos(th) + (e1 * math.cos(phi) + e2 * math.sin(phi)) * math.sin(th)) * rr

    return grid(name, pt, 22, 4, mat, gap=0.0, thick=0.009, bind="deform", trim=True,
                trim_mat=trim, trim_w=0.0040, trim_iters=1, axis_fn=lambda c, S=S: S)


def build_arms():
    for sx in (1.0, -1.0):
        # Broad pauldron: gold top lame, red lower lame, gold rim.
        pauldron(f"Pauldron_{int(sx)}_0", sx, 0.12, 1.00, 0.105, GOLD)
        pauldron(f"Pauldron_{int(sx)}_1", sx, 0.76, 1.52, 0.118, RED, trim=False)
        pauldron(f"PauldronRim_{int(sx)}", sx, 1.46, 1.74, 0.122, GOLD_D, trim=False)

        # Gold ribs across the top lame.
        S, e1, e2, e3 = shoulder_frame(sx)
        for j, th0 in enumerate((0.24, 0.46, 0.68)):
            pts = []
            for i in range(5):
                t = i / 4
                phi = -0.5 * math.pi + (-1.0 + 2.0 * t)
                th = th0 + 0.08 * math.sin(math.pi * t)
                rr = 0.105 * (1.0 + 0.11 * (th / 1.6) ** 2) + 0.0055
                pts.append(S + (e3 * math.cos(th) + (e1 * math.cos(phi) + e2 * math.sin(phi)) * math.sin(th)) * rr)
            curve_tube(f"PauldronRib_{int(sx)}_{j}", pts, [0.5, 0.9, 1.0, 0.9, 0.5], 0.0024, GOLD_B,
                       bind="deform", res=0, ures=2)

        # Gold arm band on the upper arm.
        limb_band(f"ArmBand_{int(sx)}", bh("upperarm_" + ("l" if sx > 0 else "r")).z - 0.14,
                  bh("upperarm_" + ("l" if sx > 0 else "r")).z - 0.10, 0.010, GOLD,
                  thick=0.006, sides=(sx,), bind="deform", trim=True, trim_mat=GOLD_B, trim_w=0.003)
        limb_band(f"ArmBandRed_{int(sx)}", bh("upperarm_" + ("l" if sx > 0 else "r")).z - 0.20,
                  bh("upperarm_" + ("l" if sx > 0 else "r")).z - 0.17, 0.008, RED,
                  thick=0.005, sides=(sx,), bind="deform", trim=False)

        # Gold forearm bracer over red cloth, with a small sun on the outer face.
        p0, p1 = EL[sx], WR[sx]

        def fore(c, n, sx=sx, t0=0.16, t1=0.90):
            t, radial = seg_info(c, EL[sx], WR[sx])
            return t0 <= t <= t1 and radial < 0.085

        plate(f"BracerRed_{int(sx)}", fore, RED_C, gap=0.006, thick=0.005, trim=None, trim_w=0.0)
        plate(f"Bracer_{int(sx)}", fore, GOLD, gap=0.011, thick=0.008, trim=False)
        # bracer edges
        for t, R in ((0.17, 0.060), (0.89, 0.052)):
            c = p0 + (p1 - p0) * t
            ax = (p1 - p0).normalized()
            ring(f"BracerRing_{int(sx)}_{int(t * 100)}", c, ax, R, 0.0055, GOLD_B,
                 bone="lowerarm_" + ("l" if sx > 0 else "r"))
        # sun on the outside of the left bracer
        if sx > 0:
            mid = p0 + (p1 - p0) * 0.52
            ax = (p1 - p0).normalized()
            out = Vector((1, 0, 0))
            out = (out - ax * out.dot(ax)).normalized()
            loc, _n, _i, dist = _bvh.ray_cast(mid + out * 0.25, -out)
            surf = (mid + out * 0.25) - out * (dist if loc else 0.05)
            sun("BracerSun", surf + out * 0.020, out, "lowerarm_l", r_disc=0.026, rays=8, ray_len=0.018)


# ---------------------------------------------------------------- dhoti and belt
DHOTI_TOP = WAIST + 0.025
DHOTI_BOT = KNEE + 0.055


def dhoti_radii(z):
    v = clamp01((DHOTI_TOP - z) / (DHOTI_TOP - DHOTI_BOT))
    k = v ** 0.75
    return 0.170 + 0.052 * k, 0.118 + 0.046 * k


def build_dhoti():
    # Gold waist belt with a sun buckle.
    plate("Belt", lambda c, n: WAIST - 0.012 <= c.z <= WAIST + 0.030 and not is_arm(c, 0.075),
          GOLD, gap=0.017, thick=0.010, trim=GOLD_B, trim_w=0.0035)
    plate("Sash", lambda c, n: WAIST - 0.045 <= c.z <= WAIST - 0.008 and not is_arm(c, 0.075),
          RED_C, gap=0.015, thick=0.007, trim=GOLD_D, trim_w=0.003)
    by = front_y(0.0, WAIST + 0.008) - 0.052
    sun("BuckleSun", Vector((0.0, by, WAIST + 0.008)), Vector((0, -1, 0)), PEL,
        r_disc=0.030, rays=10, ray_len=0.020)

    # White dhoti: pleated skirt from the belt to below the knee.
    def cloth(u, v):
        ang = 2 * math.pi * u
        z = DHOTI_TOP - v * (DHOTI_TOP - DHOTI_BOT)
        rx, ry = dhoti_radii(z)
        fold = 0.007 * v * math.cos(ang * 11.0 + 0.5)
        wob = 1.0 + 0.018 * math.sin(ang * 7.0 + 0.9) * v
        hem = 0.016 * v * (0.5 + 0.5 * math.sin(ang * 4.0 + 0.3))
        return Vector(((rx * wob + fold) * math.sin(ang), 0.018 - (ry * wob + fold) * math.cos(ang),
                       z - hem))

    grid("Dhoti", cloth, 44, 9, WHITE, gap=0.0, thick=0.006, bind="deform", trim=False,
         axis_fn=lambda c: Vector((0, 0.018, c.z)))

    # Red hem band and red waist band on the cloth.
    def band(u, v, z0, z1, pad):
        ang = 2 * math.pi * u
        z = z0 + (z1 - z0) * v
        rx, ry = dhoti_radii(z)
        return Vector(((rx + pad) * math.sin(ang), 0.018 - (ry + pad) * math.cos(ang), z))

    grid("DhotiHem", lambda u, v: band(u, v, DHOTI_BOT + 0.075, DHOTI_BOT, 0.008), 44, 2, RED_C,
         gap=0.0, thick=0.006, bind="deform", trim=True, trim_mat=GOLD_D, trim_w=0.0028, trim_iters=1,
         axis_fn=lambda c: Vector((0, 0.018, c.z)))
    grid("DhotiWaist", lambda u, v: band(u, v, DHOTI_TOP - 0.010, DHOTI_TOP - 0.070, 0.006), 44, 2,
         RED_C, gap=0.0, thick=0.006, bind="deform", trim=True, trim_mat=GOLD_D, trim_w=0.0028,
         trim_iters=1, axis_fn=lambda c: Vector((0, 0.018, c.z)))

    # Front pleat panel: a folded white strip with a red border, hanging from the belt.
    def pleat(u, v):
        half = 0.052 * (1.0 - 0.12 * v)
        x = (u * 2 - 1) * half
        zb = DHOTI_BOT + 0.075
        z = DHOTI_TOP - v * (DHOTI_TOP - zb)
        rx, ry = dhoti_radii(z)
        bulge = math.sqrt(max(0.08, 1.0 - (x / max(rx + 0.05, 1e-3)) ** 2))
        y = 0.018 - (ry + 0.026 + 0.005 * math.cos(x * 60.0)) * bulge
        return Vector((x, y, z))

    grid("Pleat", pleat, 10, 8, WHITE, gap=0.0, thick=0.005, bind="deform", trim=True,
         trim_mat=RED_C, trim_w=0.0038, trim_iters=1, axis_fn=lambda c: Vector((0, 0.018, c.z)))


# ---------------------------------------------------------------- legs
def build_legs():
    for sx in (-1.0, 1.0):
        # Gold greaves over the shins, dark leather sandals.
        def shin(c, n, sx=sx):
            t, radial = seg_info(c, bh("calf_" + ("l" if sx > 0 else "r")),
                                 bh("foot_" + ("l" if sx > 0 else "r")))
            return 0.06 <= t <= 0.78 and radial < 0.10 and c.x * sx > 0
        plate(f"Greave_{int(sx)}", shin, GOLD, gap=0.011, thick=0.008, trim=False)
        plate(f"GreaveCloth_{int(sx)}", shin, RED_C, gap=0.005, thick=0.004, trim=None, trim_w=0.0)
        limb_band(f"KneeBand_{int(sx)}", KNEE - 0.030, KNEE + 0.030, 0.012, RED,
                  thick=0.006, sides=(sx,), bind="deform", trim=True, trim_mat=GOLD_B, trim_w=0.0035)
        cx, cy, ymin, ymax = foot_bounds(sx)
        flen = ymax - ymin
        ytoe = ymin + 0.30 * flen
        plate(f"Sandal_{int(sx)}",
              lambda c, n, sx=sx, ytoe=ytoe: c.z <= 0.082 and 0.0 < c.x * sx < 0.26 and c.y > ytoe,
              LEATHER, gap=0.007, thick=0.005, trim=None, trim_w=0.0, pre_smooth=1)
        limb_band(f"AnkleWrap_{int(sx)}", ANKLE + 0.015, ANKLE + 0.095, 0.010, LEATHER_D,
                  thick=0.005, sides=(sx,), bind="deform", trim=False)
        for i, (y0, w) in enumerate(((cy - 0.045, 0.022), (cy + 0.005, 0.022))):
            foot_strap(f"FootStrap_{int(sx)}_{i}", sx, y0, w, LEATHER)


# ---------------------------------------------------------------- head: hair, crown, earrings
def _import_kit_piece(key, name, mat):
    pats = sorted(glob.glob(os.path.join(BASE_DIR, "**", f"{key}.gltf"), recursive=True))
    rigged = [p for p in pats if "Rigged to Head Bone" in p]
    path = (rigged or pats or [None])[0]
    if not path:
        log("missing kit piece", key)
        return None
    bpy.ops.import_scene.gltf(filepath=path)
    new = list(bpy.context.selected_objects)
    mesh = next((o for o in new if o.type == "MESH"), None)
    mw = mesh.matrix_world.copy()
    for m in list(mesh.modifiers):
        if m.type == "ARMATURE":
            mesh.modifiers.remove(m)
    mesh.parent = None
    mesh.matrix_world = mw
    for o in list(bpy.context.selected_objects):
        if o.type == "ARMATURE":
            bpy.data.objects.remove(o, do_unlink=True)
    mesh.name = name
    mesh.data.materials.clear()
    mesh.data.materials.append(mat)
    smooth(mesh)
    attach(mesh, HEAD_BONE)
    # the kit carries placeholder spheres; drop them so they cannot spoil the model box
    for o in list(scene.objects):
        if o.type == "MESH" and o.name.lower().startswith("icosphere"):
            bpy.data.objects.remove(o, do_unlink=True)
    return mesh


EYE_TOP = max(v.co.z for v in eyes.data.vertices)
log("eye line", round(EYE_TOP, 3))


def build_head():
    # Black hair: a scalp shell that starts above the brow, so the face stays open.
    def hair_ok(c, n):
        if is_arm(c, 0.06):
            return False
        if c.y < 0.012:
            return c.z > EYE_TOP + 0.030
        return c.z > EYE_TOP - 0.030

    plate("HairCap", hair_ok, HAIR, gap=0.006, thick=0.004, trim=None, trim_w=0.0)

    # Long hair down the back: three locks from the nape to the shoulder blades.
    crown_z = HEADZ + 0.115
    for k in (-1, 0, 1):
        x0 = k * 0.042
        pts = [(x0 * 0.25, 0.070, crown_z + 0.020),
               (x0 * 0.70 + 0.004, 0.100, crown_z - 0.035),
               (x0 * 0.95 - 0.004, 0.120, crown_z - 0.105),
               (x0 * 1.05 + 0.004, 0.132, crown_z - 0.175),
               (x0 * 1.00 - 0.003, 0.130, crown_z - 0.245),
               (x0 * 0.94, 0.122, crown_z - 0.305 + 0.028 * abs(k))]
        curve_tube(f"BackLock_{k}", pts, [0.85, 1.05, 1.12, 1.05, 0.85, 0.30], 0.036, HAIR,
                   bind=HEAD_BONE, res=2, ures=3)

    # crown: a narrow band with upright points, sitting on the top of the skull
    z0 = EYE_TOP + 0.052
    band_h = 0.020
    rx, ry = 0.081, 0.095

    def crown_pt(u, v):
        ang = 2 * math.pi * u              # 0 = front (-Y)
        z = z0 + band_h * v
        r = 1.0 - 0.05 * v
        return Vector((rx * r * math.sin(ang), -ry * r * math.cos(ang) + 0.012, z))

    grid("Crown", crown_pt, 36, 2, GOLD, gap=0.0, thick=0.006, bind=HEAD_BONE, trim=True,
         trim_mat=GOLD_B, trim_w=0.0028, trim_iters=1, axis_fn=lambda c: Vector((0, 0.012, c.z)))
    # red band under the gold, so the crown reads red and gold
    def rim_pt(u, v):
        ang = 2 * math.pi * u
        z = z0 - 0.016 + v * 0.018
        return Vector(((rx + 0.006) * math.sin(ang), -(ry + 0.006) * math.cos(ang) + 0.012, z))

    grid("CrownRim", rim_pt, 36, 1, RED, gap=0.0, thick=0.006, bind=HEAD_BONE, trim=False,
         axis_fn=lambda c: Vector((0, 0.012, c.z)))

    # four upright gold points on the front half of the band
    for ang in (-0.62, -0.32, 0.32, 0.62):
        px = (rx + 0.002) * math.sin(ang)
        py = -(ry + 0.002) * math.cos(ang) + 0.012
        h = 0.048 + 0.016 * math.cos(ang)
        o = prim("cyl", f"CrownPoint_{int(ang * 100)}", GOLD_B, pos=(px, py, z0 + band_h + h * 0.5),
                 scale=(1, 1, h), r1=0.016, r2=0.002, seg=8)
        attach(o, HEAD_BONE)

    # small sun crest on the front of the band, between the points
    crest = Vector((0.0, -ry - 0.008, z0 + band_h * 0.55))
    sun("CrownSun", crest, Vector((0, -1, 0)), HEAD_BONE, r_disc=0.022, rays=8, ray_len=0.018)

    # Karna's gold earrings (kundala).
    for sx in (-1.0, 1.0):
        c = Vector((sx * 0.084, 0.012, EYE_TOP - 0.004))
        disc(f"Earring_{int(sx)}", c, Vector((sx, 0, 0)), 0.020, 0.008, GOLD_B, HEAD_BONE, seg=14)
        o = disc(f"EarringGem_{int(sx)}", c + Vector((sx * 0.006, 0, 0)), Vector((sx, 0, 0)), 0.009, 0.006,
                 GOLD_D, HEAD_BONE, seg=12)


# ---------------------------------------------------------------- Vijaya, his bow, and an arrow
def build_bow():
    HL, HT = bh("hand_l"), bt("hand_l")
    HC = (HL + HT) / 2 + Vector((0.075, -0.020, 0.0))
    L = 0.63

    def belly(s):
        a = abs(s) / L
        return -0.175 * (a ** 1.6) + 0.190 * max(0.0, (a - 0.74) / 0.26) ** 1.9

    pts, radii = [], []
    N = 27
    for i in range(N):
        s = -L + 2 * L * i / (N - 1)
        a = abs(s) / L
        pts.append(HC + Vector((0.0, belly(s), s)))
        radii.append(0.60 + 0.55 * math.exp(-((a - 0.58) / 0.26) ** 2)
                     + 0.35 * math.exp(-(s / 0.11) ** 2)
                     - 0.28 * max(0.0, (a - 0.86) / 0.14))
    bow = curve_tube("Vijaya", pts, radii, 0.0215, BOWM, bind="prop_bow", res=2, ures=2)

    tip_u = HC + Vector((0.0, belly(L), L))
    tip_d = HC + Vector((0.0, belly(-L), -L))
    # gold limb caps and grip
    for sgn, tip in ((1, tip_u), (-1, tip_d)):
        d = tip - (HC + Vector((0.0, belly(sgn * (L - 0.04)), sgn * (L - 0.04))))
        o = prim("sphere", f"BowTip_{sgn}", GOLD_B, pos=tip, rot=zquat(d), scale=(0.011, 0.011, 0.020),
                 seg=10)
        attach(o, "prop_bow")
    grip = prim("cyl", "BowGrip", GOLD, pos=HC, rot=zquat(Vector((0, 0, 1))), scale=(1, 1, 0.16),
                r1=0.016, r2=0.016, seg=12)
    attach(grip, "prop_bow")
    for k, s in enumerate((0.28, 0.40, 0.52)):
        p = HC + Vector((0.0, belly(s), s))
        d = (HC + Vector((0.0, belly(s + 0.02), s + 0.02))) - p
        for sgn in (1, -1):
            q = Vector((p.x, p.y, HC.z + sgn * s))
            dq = (Vector((p.x, belly(sgn * (s + 0.02)) + HC.y, HC.z + sgn * (s + 0.02))) - q)
            o = prim("torus", f"BowRing_{k}_{sgn}", GOLD_D, pos=q, rot=zquat(dq), R=0.015, r=0.0034, seg=14)
            attach(o, "prop_bow")
    # string between the tips
    o = seg_between("BowString", tip_u, tip_d, 0.0028, KM["string"], seg=8)
    attach(o, "prop_bow")

    # The arrow, nocked on the string. Hidden (scaled to nothing) except while aiming.
    ay = HC.y + belly(0.0)
    base = Vector((HC.x, ay + 0.02, HC.z + 0.025))
    tip = Vector((HC.x, ay - 0.78, HC.z + 0.025))
    attach(seg_between("ArrowShaft", base, tip, 0.0055, KM["wood"], seg=8), "prop_arrow")
    d = (tip - base).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = d.cross(side).normalized()
    for j in range(2):
        sdir = side if j == 0 else up
        fp = base + d * 0.055 + sdir * 0.010
        fin = prim("cube", f"ArrowFletch_{j}", KM["fletch"], pos=fp, rot=zquat(d), scale=(1, 1, 1))
        rotm = Matrix((d.cross(sdir).normalized(), sdir, d)).transposed().to_4x4()
        fin.matrix_world = Matrix.Translation(fp) @ rotm @ Matrix.Diagonal(Vector((0.020, 0.003, 0.070))).to_4x4()
        attach(fin, "prop_arrow")
    head = prim("cyl", "ArrowHead", GOLD_B, pos=tip - d * 0.020, rot=zquat(d), scale=(1, 1, 0.045),
                r1=0.010, r2=0.001, seg=8)
    attach(head, "prop_arrow")
    attach(prim("cyl", "ArrowNock", RED_D, pos=base, rot=zquat(d), scale=(1, 1, 0.012), r1=0.0052,
                r2=0.0052, seg=8), "prop_arrow")


for nm, fn in (("torso", build_torso), ("dhoti", build_dhoti), ("legs", build_legs),
               ("arms", build_arms), ("head", build_head), ("bow", build_bow)):
    step(nm, fn)

# ---------------------------------------------------------------- triangle diet
def report_tris():
    objs = [o for o in scene.objects if o.type == "MESH"]
    rows = sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), o.name) for o in objs), reverse=True)
    log("tris total", sum(r[0] for r in rows))
    for n, nm in rows[:14]:
        log("  heavy", nm, n)
    trims = [o for o in objs if o.name.endswith("_trim")]
    log("trim objects", len(trims), "their tris", sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in trims))


step("tri report", report_tris)
