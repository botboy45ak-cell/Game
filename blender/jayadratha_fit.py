"""Jayadratha v1 limb fitting helpers (ray-cast bands around any limb axis, foot straps)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jayadratha_core import *  # noqa: F401,F403
from jayadratha_core import _bvh, _kd, _body_verts  # noqa: F401
from jayadratha_kit import *  # noqa: F401,F403


def axis_band(name, p0, p1, t0, t1, pad, mat, thick=0.005, nseg=24, rows=2, bind="deform",
              trim=True, trim_w=0.0035, trim_mat=None, e1_hint=None, max_r=0.30, flare=0.0):
    """Band wrapped around the limb segment p0->p1 (t0..t1 along it), fitted by rays from the axis."""
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    e1 = Vector(e1_hint) if e1_hint is not None else Vector((1.0, 0.0, 0.0))
    if abs(e1.dot(ax)) > 0.9:
        e1 = Vector((0.0, 1.0, 0.0))
    e1 = (e1 - ax * e1.dot(ax)).normalized()
    e2 = ax.cross(e1).normalized()
    length = (p1 - p0).length

    def pt(u, v):
        ang = 2 * math.pi * u
        t = t0 + (t1 - t0) * v
        c = p0 + ax * (length * t)
        d = e1 * math.cos(ang) + e2 * math.sin(ang)
        hit, _n, _i, dist = _bvh.ray_cast(c, d, max_r)
        r = dist if hit else 0.045
        r = min(r, max_r)
        return c + d * (r + pad + flare * (v - 0.5))

    return grid(name, pt, nseg, rows, mat, gap=0.0, thick=thick, bind=bind, trim=trim, trim_w=trim_w,
                trim_mat=trim_mat or mat, axis_fn=lambda c, p0=p0, ax=ax: p0 + ax * ((c - p0).dot(ax)))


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


def foot_strap(name, sx, y0, width, mat, pad=0.004, thick=0.004):
    """Strap arching over the instep."""
    cx, cy, ymin, ymax = foot_bounds(sx)

    def pt(u, v):
        a = -1.25 + 2.5 * u
        y = y0 + (v - 0.5) * width
        c = Vector((cx, y, 0.030))
        d = Vector((math.sin(a), 0.0, math.cos(a)))
        hit, _n, _i, dist = _bvh.ray_cast(c, d, 0.3)
        r = dist if hit else 0.045
        return c + d * (r + pad)

    return grid(name, pt, 12, 1, mat, gap=0.0, thick=thick, bind="deform", trim=False,
                axis_fn=lambda c: Vector((cx, c.y, 0.030)))


def shell_band(name, z0, z1, gap, thick, mat, keep_x=0.20, trim=True, trim_w=0.0035, trim_mat=None,
               arm_margin=0.045, bind="deform"):
    """Waist shell cut from the body copy between z0 and z1, without the arms."""
    return shell(name, lambda c, n: z0 <= c.z <= z1 and abs(c.x) < keep_x and not is_arm(c, arm_margin),
                 gap=gap, thick=thick, mat=mat, trim=trim, trim_w=trim_w, trim_mat=trim_mat, bind=bind)
