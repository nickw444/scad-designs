"""Measure the exported STL against the post, the seat tube and the taper."""
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import design as d
from cad_printability import analyse


def main():
    mesh = trimesh.load_mesh(d.STL, process=True)
    results = []

    def check(name, ok, detail):
        results.append(ok)
        print(f"{'ok  ' if ok else 'FAIL'} {name}: {detail}")

    def ring(z):
        """Outer and inner diameters, and closed outlines at installed height z."""
        segments = trimesh.intersections.mesh_plane(mesh, (0, 0, -1), (0, 0, d.HEIGHT - z))
        r = np.linalg.norm(segments.reshape(-1, 3)[:, :2], axis=1)
        _, ids = np.unique(segments.reshape(-1, 3).round(4), axis=0, return_inverse=True)
        a, b = ids.reshape(-1, 2).T
        links = coo_matrix((np.ones(len(a)), (a, b)), shape=(ids.max() + 1,) * 2)
        return 2 * r.max(), 2 * r.min(), connected_components(links, directed=False)[0]

    check('mesh', mesh.is_watertight and mesh.body_count == 1, 'watertight, one body')
    check('height', abs(mesh.extents[2] - d.HEIGHT) < 0.02, f'{mesh.extents[2]:.2f} mm')

    heights, diameters = zip(*d.OLD_OUTSIDE)
    for z in (5, 19, 30, 39, 50, 60, d.HEIGHT - d.LIP_T - 0.5):
        outer, inner, _ = ring(z)
        old = np.interp(z, heights, diameters)
        want = old - d.TAPER_D * max(0, z - d.HEIGHT + d.TAPER_L) / d.TAPER_L
        check(f'z = {z:4.1f}', abs(outer - want) < 0.05 and (outer - inner) / 2 > 1.2 and abs(inner - d.BORE_D) < 0.05,
              f'outside {outer:.2f} (old {old:.2f}), bore {inner:.2f}, wall {(outer - inner)/2:.2f}; '
              f'gap in seat {d.SEAT_D - outer:.2f}, on post {inner - d.POST_D:.2f}')
    outer, inner, _ = ring(d.HEIGHT - 0.01 - d.TOP_CHAMFER)
    check('lip', abs(inner - d.OPENING_D) < 0.05,
          f'opening {inner:.2f}, bears on {(d.POST_D - inner)/2:.2f} mm of post radius')
    check('slots', ring(d.SLOT_L - 3)[2] == d.SLOTS and ring(d.SLOT_L + 0.5)[2] == 2,
          f'{ring(d.SLOT_L - 3)[2]} separate fingers below, closed ring above')

    report = analyse(d.STL, layer=0.2)
    check('support-free', not report.islands and report.max_cantilever_mm < 0.6,
          f'{len(report.islands)} islands, bridge {report.max_bridge_mm:.1f} mm, '
          f'cantilever {report.max_cantilever_mm:.1f} mm')
    if not all(results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
