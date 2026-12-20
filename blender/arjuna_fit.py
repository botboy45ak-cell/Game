"""Arjuna v8 build module: limb fitting helpers (ray-cast straps, bands, pauldron caps)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arjuna_core import *  # noqa: F401,F403
from arjuna_core import _bvh, _kd, _body_verts  # noqa: F401
from arjuna_kit import *  # noqa: F401,F403


def interp(v, pts):
    """Piecewise-linear lookup: pts is a list of (x, y)."""
    if v <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if v <= x1:
            t = (v - x0) / (x1 - x0)
            return y0 + (y1 - y0) * t
    return pts[-1][1]


# ---------------------------------------------------------------- limb helpers
def leg_axis(sx, z):
    """Centre of the lower leg (ankle to knee) for ray casts."""
    y = 0.088 - (z - 0.086) * (0.052 / 0.456)
    return 0.114 * sx, y


def foot_bounds(sx):
    pts = [v for v in _body_verts if v.z < 0.05 and v.x * sx > 0]
    if not pts:
        return 0.114 * sx, -0.03, -0.20, 0.12
    return (0.5 * (min(p.x for p in pts) + max(p.x for p in pts)),
            0.5 * (min(p.y for p in pts) + max(p.y for p in pts)),
            min(p.y for p in pts), max(p.y for p in pts))


def limb_band(name, z0, z1, pad, mat, thick=0.006, sides=(-1.0, 1.0), nseg=20, rows=1,
              center_fn=None, trim=True, trim_w=0.004, trim_mat=None, bind="deform"):
    """Leather band that wraps a limb, fitted by casting rays out from the limb axis."""
    center_fn = center_fn or leg_axis
    for sx in sides:
        def pt(u, v, sx=sx):
            ang = 2 * math.pi * u
            z = z0 + (z1 - z0) * v
            cx, cy = center_fn(sx, z)
            d = Vector((math.sin(ang), -math.cos(ang), 0))
            hit, _n, _i, dist = _bvh.ray_cast(Vector((cx, cy, z)), d, 0.25)
            r = dist if hit else 0.05
            return Vector((cx + d.x * (r + pad), cy + d.y * (r + pad), z))

        grid(f"{name}_{int(sx)}", pt, nseg, rows, mat, gap=0.0, thick=thick, bind=bind, trim=trim,
             trim_w=trim_w, trim_mat=trim_mat or mat,
             axis_fn=lambda c, sx=sx: Vector((center_fn(sx, c.z)[0], center_fn(sx, c.z)[1], c.z)))


def limb_spiral(name, sx, z0, z1, turns, phase, width, mat, pad=0.004, thick=0.0045, center_fn=None,
                nseg=22, bind="deform", trim=False):
    """Helical leather strap around a limb."""
    center_fn = center_fn or leg_axis

    def pt(u, v):
        ang = phase + 2 * math.pi * turns * u
        z = z0 + (z1 - z0) * u + (v - 0.5) * width
        cx, cy = center_fn(sx, z)
        d = Vector((math.sin(ang), -math.cos(ang), 0.0))
        hit, _n, _i, dist = _bvh.ray_cast(Vector((cx, cy, z)), d, 0.30)
        r = dist if hit else 0.05
        return Vector((cx, cy, z)) + d * (r + pad)

    grid(name, pt, nseg, 1, mat, gap=0.0, thick=thick, bind=bind, trim=trim,
         axis_fn=lambda c: Vector((center_fn(sx, c.z)[0], center_fn(sx, c.z)[1], c.z)))


def foot_strap(name, sx, y0, width, mat):
    """Leather strap arching over the instep."""
    cx, cy, ymin, ymax = foot_bounds(sx)

    def pt(u, v):
        a = -1.25 + 2.5 * u
        y = y0 + (v - 0.5) * width
        c = Vector((cx, y, 0.030))
        d = Vector((math.sin(a), 0.0, math.cos(a)))
        hit, _n, _i, dist = _bvh.ray_cast(c, d, 0.3)
        r = dist if hit else 0.045
        return c + d * (r + 0.004)

    grid(name, pt, 12, 1, mat, gap=0.0, thick=0.004, bind="deform", trim=False,
         axis_fn=lambda c: Vector((cx, c.y, 0.030)))


def forearm_frame(sx):
    ax = (WR[sx] - EL[sx]).normalized()
    e1 = Vector((1.0, 0.0, 0.0))
    e1 = (e1 - ax * e1.dot(ax)).normalized()
    e2 = ax.cross(e1).normalized()
    return ax, e1, e2


def forearm_strap(name, sx, t0, t1, turns, phase, width, mat, pad=0.004, thick=0.0045, nseg=18):
    """Helical leather strap around the forearm."""
    ax, e1, e2 = forearm_frame(sx)
    L = (WR[sx] - EL[sx]).length

    def pt(u, v):
        t = t0 + (t1 - t0) * u + (v - 0.5) * width / L
        ang = phase + 2 * math.pi * turns * u
        c = EL[sx] + ax * (t * L)
        d = e1 * math.cos(ang) + e2 * math.sin(ang)
        hit, _n, _i, dist = _bvh.ray_cast(c, d, 0.25)
        r = dist if hit else 0.04
        return c + d * (r + pad)

    grid(name, pt, nseg, 1, mat, gap=0.0, thick=thick, bind="deform", trim=False,
         axis_fn=lambda c, ax=ax: EL[sx] + ax * (c - EL[sx]).dot(ax))
