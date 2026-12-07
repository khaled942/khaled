"""Generate STL files for the round vent cap (same design as vent_cap.scad).

Usage:
    pip install manifold3d trimesh numpy
    python make_stl.py --inner 70 --outer 85 --depth 6
Writes vent_cap_<inner>mm.stl and fit_test_<inner>mm.stl (quick 10-minute fit check).
"""
import argparse
import numpy as np
import trimesh
from manifold3d import Manifold

SEG = 160


def cyl(h, r1, r2=None, z=0.0):
    r2 = r1 if r2 is None else r2
    return Manifold.cylinder(h, r1, r2, SEG).translate((0, 0, z))


def build(inner, outer, depth, clearance=0.3, bump=0.6, fingers=8, wall=1.6,
          cap_t=2.4, overlap=1.5, tab=True, fit_test=False):
    Ri = inner / 2
    Rc = outer / 2 + overlap
    Rp = Ri - clearance
    ch = 0.8
    slot_w = 2.5

    # cap (visible face on the bed)
    cap = cyl(ch, Rc - ch, Rc) + cyl(cap_t - ch, Rc, z=ch)
    if tab:
        tab_m = Manifold.batch_hull([cyl(cap_t, 6).translate((Rc - 2, 0, 0)),
                                     cyl(cap_t, 6).translate((Rc + 5, 0, 0))])
        cap = cap + tab_m
    if fit_test:  # only a thin ring of the cap, to save time/material
        cap = cap - cyl(cap_t + 1, Rp - wall - 3, z=-0.5)

    z0 = cap_t
    bz = z0 + depth - 1.5
    clips = (cyl(depth - 3, Rp, z=z0)
             + cyl(1.5, Rp, Ri + bump, z=z0 + depth - 3)
             + cyl(1.5, Ri + bump, Rp - 0.4, z=bz))
    clips = clips - cyl(depth + 1, Rp - wall, z=z0 - 0.01)
    for i in range(fingers):
        ang = i * 360 / fingers + 180 / fingers
        slot = (Manifold.cube((Ri + 5, slot_w, depth))
                .translate((0, -slot_w / 2, z0 + 1.5))
                .rotate((0, 0, ang)))
        clips = clips - slot
    return cap + clips


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                           faces=np.asarray(mesh.tri_verts), process=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--inner", type=float, default=70, help="inner diameter of red ring (mm)")
    ap.add_argument("--outer", type=float, default=85, help="outer diameter of red ring (mm)")
    ap.add_argument("--depth", type=float, default=6, help="free depth before the vanes (mm)")
    ap.add_argument("--no-tab", action="store_true")
    a = ap.parse_args()
    tag = f"{a.inner:g}mm"
    for name, ft in ((f"vent_cap_{tag}.stl", False), (f"fit_test_{tag}.stl", True)):
        tm = to_trimesh(build(a.inner, a.outer, a.depth, tab=not a.no_tab, fit_test=ft))
        assert tm.is_watertight
        tm.export(name)
        print(name, "volume %.1f cm3" % (tm.volume / 1000), "size", np.round(tm.extents, 1))
