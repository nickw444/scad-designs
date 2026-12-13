"""Pull-out of a fish's chin from the locked jaws (2D, quasi-static).

The fish's lower jaw (chin) is modelled as a rigid disc of diameter ``d`` in
the plane of the jaws, lying in the loop. The fish pulls it straight out
toward the tips (+X). Contacts are frictionless, which is the conservative
case: wet slime makes friction small, and friction on the beak's hook face
only ever helps hold it.

For each beak angle from the throat stop to the hard limit, the disc settles
at the furthest-forward point it can reach. The contact force on the beak
there gives the pull needed to wind the TPU strut open by one more step. The
chin escapes once the loop's free space reaches past the tips. The pull to
escape is the largest pull needed on the way there. If the contact force
closes the beak, or the beak reaches its hard limit first, the chin is held
whatever the pull.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from params import GripperParams

STEP = 0.1     # grid pitch for disc centres (mm)


def _boundary_points(face, step: float = 0.1) -> np.ndarray:
    pts = []
    for e in face.edges():
        n = max(2, int(np.ceil(e.length / step)) + 1)
        for t in np.linspace(0, 1, n):
            v = e.position_at(t)
            pts.append((v.X, v.Y))
    return np.array(pts)


@lru_cache(maxsize=4)
def _frame_points(p: GripperParams) -> np.ndarray:
    from parts.frame import outline
    return _boundary_points(outline(p))


@lru_cache(maxsize=4)
def _beak_points(p: GripperParams) -> np.ndarray:
    """Beak silhouette in its own (closed, on-the-catch) frame."""
    from parts.jaw import beak_outer
    return _boundary_points(beak_outer(p))


def _rotate(pts: np.ndarray, deg: float) -> np.ndarray:
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return pts @ np.array([[c, s], [-s, c]])


def _grid(p: GripperParams):
    xs = np.arange(p.throat_x, p.jaw_tip_x + 25.0, STEP)
    ys = np.arange(p.lower_jaw_bottom + 4.0, p.aperture_top + 6.0, STEP)
    return xs, ys


@dataclass
class State:
    escaped: bool
    fits: bool
    centre: tuple[float, float] | None = None
    opening_torque_per_n: float = 0.0     # N.mm of beak torque per N of pull


PULL_ANGLES = (-20.0, 0.0, 20.0)   # deg from straight out; + is up, toward the beak


def settle(p: GripperParams, d: float, beak_deg: float,
           angles=PULL_ANGLES) -> list[State]:
    """Where a disc of diameter ``d`` pulled out toward the tips at each of
    ``angles`` comes to rest, with the beak at world angle ``beak_deg`` (hub
    locked at 0)."""
    r = d / 2
    xs, ys = _grid(p)
    gx, gy = np.meshgrid(xs, ys, indexing='ij')
    centres = np.stack([gx.ravel(), gy.ravel()], 1)
    frame_pts = _frame_points(p)
    beak_pts = _rotate(_beak_points(p), beak_deg)
    df, _ = cKDTree(frame_pts).query(centres)
    db, _ = cKDTree(beak_pts).query(centres)
    free = (np.minimum(df, db) >= r).reshape(gx.shape)

    # Start: the free centre nearest the middle of the loop.
    mid = np.array([(p.throat_x + p.jaw_tip_x) / 2 - 8.0, (p.aperture_top + p.aperture_bottom) / 2])
    in_loop = free & (gx < p.jaw_tip_x - 12.0)
    if not in_loop.any():
        return [State(escaped=False, fits=False) for _ in angles]
    cand = np.argwhere(in_loop)
    k = np.linalg.norm(np.stack([xs[cand[:, 0]], ys[cand[:, 1]]], 1) - mid, axis=1).argmin()
    i0, j0 = cand[k]
    labels, _ = ndimage.label(free)
    comp = labels == labels[i0, j0]
    if comp[-1, :].any():
        return [State(escaped=True, fits=True) for _ in angles]
    return [_rest(p, comp, gx, gy, r, frame_pts, beak_pts, a) for a in angles]


def _rest(p, comp, gx, gy, r, frame_pts, beak_pts, angle) -> State:
    """Furthest reachable centre along the pull, and the beak torque there."""
    pull = np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle))])
    score = np.where(comp, gx * pull[0] + gy * pull[1], -np.inf)
    i, j = np.unravel_index(int(np.argmax(score)), score.shape)
    c = np.array([gx[i, j], gy[i, j]])

    # Every surface the disc touches, one contact per distinct normal (a disc
    # wedged in a corner touches two faces of the same part), then the
    # non-negative contact forces that balance the pull.
    from scipy.optimize import nnls
    found = []
    for pts, on_beak in ((frame_pts, False), (beak_pts, True)):
        dist = np.linalg.norm(pts - c, axis=1)
        for k in np.argsort(dist):
            if dist[k] >= r + 2.5 * STEP:
                break
            u = (c - pts[k]) / dist[k]                      # force on the disc, unit
            if all(ob != on_beak or float(u @ uu) < np.cos(np.radians(12)) for uu, _, ob in found):
                found.append((u, pts[k], on_beak))
    if not any(ob for _, _, ob in found):
        return State(escaped=False, fits=True, centre=tuple(c))
    a = np.stack([u for u, _, _ in found], 1)
    n, _ = nnls(a, -pull)
    torque = 0.0
    for (u, q, ob), nk in zip(found, n):
        if ob and nk > 0:
            force = -u * nk                              # on the beak, per N of pull
            torque += q[0] * force[1] - q[1] * force[0]  # + opens (counter-clockwise)
    return State(escaped=False, fits=True, centre=tuple(c),
                 opening_torque_per_n=float(torque))


@dataclass
class PullOut:
    diameter_mm: float
    result: str                 # 'slips through', 'held', 'escapes', 'too big'
    pull_to_escape_n: float | None
    escape_beak_deg: float | None
    pull_angle_deg: float | None = None


def pull_out(p: GripperParams, d: float, step_deg: float = 0.25) -> PullOut:
    """Worst case over the pull angles: the smallest pull that gets the chin
    out at any of them."""
    from parts.jaw import spring_torque
    from validate import beak_limit_beta
    stop = p.beak_stop_angle
    limit = beak_limit_beta(p)
    n = len(PULL_ANGLES)
    worst = [0.0] * n          # largest pull needed so far, per angle
    blocked = [False] * n      # that angle can never open the beak
    for beta in np.arange(stop, limit + 1e-9, step_deg):
        states = settle(p, d, float(beta))
        if not states[0].fits:
            return PullOut(d, 'too big', None, None)
        if states[0].escaped:
            open_ = [k for k in range(n) if not blocked[k]]
            if not open_:
                break
            if beta == stop:
                return PullOut(d, 'slips through', 0.0, float(beta))
            k = min(open_, key=lambda k: worst[k])
            return PullOut(d, 'escapes', round(worst[k], 1), float(beta), PULL_ANGLES[k])
        for k, st in enumerate(states):
            if blocked[k]:
                continue
            if st.opening_torque_per_n <= 1e-3:
                blocked[k] = True
            else:
                worst[k] = max(worst[k], spring_torque(p, float(beta)) / st.opening_torque_per_n)
        if all(blocked):
            break
    return PullOut(d, 'held', None, None)


def pull_out_table(p: GripperParams, diameters=(3, 4, 5, 6, 7, 8, 9, 10, 11, 12)):
    return [pull_out(p, float(d)) for d in diameters]


if __name__ == '__main__':
    import sys
    params = GripperParams.from_overrides(sys.argv[1:])
    print(params.changed())
    for row in pull_out_table(params):
        print(f'  d={row.diameter_mm:4.1f}  {row.result:13s}  pull {row.pull_to_escape_n}  at {row.escape_beak_deg} deg, pull angle {row.pull_angle_deg}')
