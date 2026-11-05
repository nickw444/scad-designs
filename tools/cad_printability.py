"""Layer-by-layer FDM support analysis of an STL in its print orientation.

The mesh is sliced at mid-layer heights (as a slicer does) and each layer is
rasterised. Material not resting on the layer below, within the allowed
overhang step, is grouped into regions and classified:

- island:     touches nothing below; needs support material.
- bridge:     anchored to the layer below on two or more sides; the span is
              about twice the furthest distance to an anchor.
- cantilever: anchored on one side only; its reach is the furthest distance
              from that anchor.

Each layer is first opened by one extrusion ``line_width`` (0.4 mm), since a
slicer cannot print narrower features: a knife edge does not count as support
until it is a printable line wide. Unsupported regions narrower than
``noise_mm`` (tessellation and rounding fringes) are then ignored. Uses trimesh, NumPy, SciPy and Pillow only.

Example: python tools/cad_printability.py part.stl --png part-print.png
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from math import radians, tan
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage


@dataclass
class Region:
    kind: str
    z_mm: float
    area_mm2: float
    reach_mm: float          # bridge: span; cantilever: reach; island: size
    centre_mm: tuple[float, float]


@dataclass
class Report:
    file: str
    layer_height_mm: float
    layers: int
    islands: list[Region] = field(default_factory=list)
    bridges: list[Region] = field(default_factory=list)
    cantilevers: list[Region] = field(default_factory=list)

    @property
    def max_bridge_mm(self) -> float:
        return max((r.reach_mm for r in self.bridges), default=0.0)

    @property
    def max_cantilever_mm(self) -> float:
        return max((r.reach_mm for r in self.cantilevers), default=0.0)

    def summary(self) -> dict:
        return {'file': self.file, 'layers': self.layers,
                'islands': len(self.islands),
                'bridge_regions': len(self.bridges),
                'max_bridge_span_mm': round(self.max_bridge_mm, 2),
                'bridge_area_mm2': round(sum(r.area_mm2 for r in self.bridges), 1),
                'cantilever_regions': len(self.cantilevers),
                'max_cantilever_mm': round(self.max_cantilever_mm, 2),
                'island_detail': [asdict(r) for r in self.islands[:10]],
                'worst_cantilevers': [asdict(r) for r in sorted(
                    self.cantilevers, key=lambda r: -r.reach_mm)[:5]],
                'worst_bridges': [asdict(r) for r in sorted(
                    self.bridges, key=lambda r: -r.reach_mm)[:5]]}


def _rasterise(segments: np.ndarray, origin, pixel, shape) -> np.ndarray:
    """Even-odd scanline fill of closed-contour line segments (N, 2, 2) in XY.

    Works straight from slice segments, so no loop assembly is needed.
    """
    mask_rows, width = shape
    if len(segments) == 0:
        return np.zeros(shape, dtype=bool)
    p0, p1 = segments[:, 0], segments[:, 1]
    y0, y1 = (p0[:, 1] - origin[1]) / pixel - 0.5, (p1[:, 1] - origin[1]) / pixel - 0.5
    x0, x1 = (p0[:, 0] - origin[0]) / pixel - 0.5, (p1[:, 0] - origin[0]) / pixel - 0.5
    lo, hi = np.minimum(y0, y1), np.maximum(y0, y1)
    r0 = np.clip(np.ceil(lo), 0, mask_rows).astype(int)
    r1 = np.clip(np.ceil(hi), 0, mask_rows).astype(int)   # rows r0 .. r1-1 cross
    counts = np.maximum(r1 - r0, 0)
    total = int(counts.sum())
    if total == 0:
        return np.zeros(shape, dtype=bool)
    seg = np.repeat(np.arange(len(segments)), counts)
    starts = np.repeat(np.cumsum(counts) - counts, counts)
    rows = r0[seg] + (np.arange(total) - starts)
    t = (rows - y0[seg]) / (y1[seg] - y0[seg])
    xs = x0[seg] + t * (x1[seg] - x0[seg])
    order = np.lexsort((xs, rows))
    rows, xs = rows[order], xs[order]
    per_row = np.bincount(rows, minlength=mask_rows)
    keep = np.repeat(per_row % 2 == 0, per_row)        # skip degenerate rows
    rows, xs = rows[keep], xs[keep]
    ra, xa, xb = rows[0::2], xs[0::2], xs[1::2]
    c0 = np.clip(np.ceil(xa), 0, width).astype(int)
    c1 = np.clip(np.ceil(xb), 0, width).astype(int)
    diff = np.zeros((mask_rows, width + 1), dtype=np.int32)
    np.add.at(diff, (ra, c0), 1)
    np.add.at(diff, (ra, c1), -1)
    return np.cumsum(diff, axis=1)[:, :width] > 0


def analyse(stl: 'Path | trimesh.Trimesh', *, layer=0.2, pixel=0.1, overhang_deg=45.0,
            noise_mm=0.35, line_width=0.4, png: Path | None = None) -> Report:
    mesh = (stl.copy() if isinstance(stl, trimesh.Trimesh)
            else trimesh.load_mesh(stl, process=True))
    lo, hi = mesh.bounds
    mesh.apply_translation((0, 0, -lo[2]))
    height = hi[2] - lo[2]
    heights = np.arange(layer / 2, height, layer)
    margin = 1.0
    origin = (lo[0] - margin, lo[1] - margin)
    shape = (int((hi[1] - lo[1] + 2 * margin) / pixel) + 1,
             int((hi[0] - lo[0] + 2 * margin) / pixel) + 1)
    lines, to_3d, _ = trimesh.intersections.mesh_multiplane(
        mesh, plane_origin=(0, 0, 0), plane_normal=(0, 0, 1), heights=list(heights))
    step_px = max(1, int(round(layer * tan(radians(overhang_deg)) / pixel + 0.25)))
    grow = ndimage.generate_binary_structure(2, 1)
    noise_px = noise_mm / pixel
    r = max(1, int(round(line_width / 2 / pixel)))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = xx * xx + yy * yy <= r * r
    report = Report(str(stl) if not isinstance(stl, trimesh.Trimesh) else 'mesh',
                    layer, len(heights))
    marks = np.zeros(shape, dtype=np.uint8)   # 1 bridge, 2 cantilever, 3 island
    previous = None
    for z, segs, transform in zip(heights, lines, to_3d):
        if len(segs):
            flat = segs.reshape(-1, 2)
            xyz = trimesh.transformations.transform_points(
                np.column_stack((flat, np.zeros(len(flat)))), transform)
            segs = xyz[:, :2].reshape(-1, 2, 2)
        current = _rasterise(np.asarray(segs).reshape(-1, 2, 2), origin, pixel, shape)
        # A slicer cannot lay down anything narrower than one extrusion line,
        # so knife edges and slivers are not printed and cannot support.
        current = ndimage.binary_opening(current, disk, iterations=1)
        if previous is None:          # first layer sits on the bed
            previous = current
            continue
        support = ndimage.binary_dilation(previous, grow, iterations=step_px)
        unsupported = current & ~support
        # Drop sub-extrusion fringes: open away anything thinner than noise.
        unsupported = ndimage.binary_opening(
            unsupported, grow, iterations=max(1, int(noise_px / 2)))
        labels, count = ndimage.label(unsupported)
        if count:
            parts, _ = ndimage.label(current)
            dist = ndimage.distance_transform_edt(~previous) * pixel
            for index, sl in enumerate(ndimage.find_objects(labels), start=1):
                region = labels[sl] == index
                area = float(region.sum()) * pixel * pixel
                ys, xs = np.nonzero(region)
                centre = (float(origin[0] + (xs.mean() + sl[1].start) * pixel),
                          float(origin[1] + (ys.mean() + sl[0].start) * pixel))
                # The connected part of this layer the region belongs to.
                owner = np.unique(parts[sl][region])
                body = np.isin(parts, owner)
                anchored = body & previous
                reach = float(dist[sl][region].max())
                if not anchored.any():
                    kind = 'island'
                    reach = float(max(region.shape) * pixel)
                    marks[sl][region] = 3
                else:
                    pad = 4
                    y0, y1 = max(sl[0].start - pad, 0), min(sl[0].stop + pad, shape[0])
                    x0, x1 = max(sl[1].start - pad, 0), min(sl[1].stop + pad, shape[1])
                    window = np.zeros((y1 - y0, x1 - x0), dtype=bool)
                    window[sl[0].start - y0:sl[0].stop - y0,
                           sl[1].start - x0:sl[1].stop - x0] = region
                    window = ndimage.binary_dilation(window, grow, iterations=3)
                    touch = window & support[y0:y1, x0:x1]
                    _, contacts = ndimage.label(touch)
                    if contacts >= 2:
                        kind, reach = 'bridge', 2 * reach
                        marks[sl][region & (marks[sl] < 1)] = 1
                    else:
                        kind = 'cantilever'
                        marks[sl][region & (marks[sl] < 2)] = 2
                item = Region(kind, round(float(z), 2), round(area, 2), round(reach, 2),
                              (round(centre[0], 1), round(centre[1], 1)))
                getattr(report, {'island': 'islands', 'bridge': 'bridges',
                                 'cantilever': 'cantilevers'}[kind]).append(item)
        previous = current
    if png:
        _render(mesh, marks, origin, pixel, png, report)
    return report


def _render(mesh, marks, origin, pixel, png: Path, report: Report):
    """Plan view: part footprint in grey, problem regions coloured."""
    colours = {1: (42, 120, 214), 2: (235, 104, 52), 3: (227, 73, 72)}
    h, w = marks.shape
    img = np.full((h, w, 3), (252, 252, 251), dtype=np.uint8)
    xy = mesh.vertices[:, :2]
    footprint = Image.new('1', (w, h), 0)
    draw = ImageDraw.Draw(footprint)
    for tri in mesh.faces:
        pts = [((xy[i, 0] - origin[0]) / pixel, (xy[i, 1] - origin[1]) / pixel) for i in tri]
        draw.polygon(pts, fill=1)
    img[np.asarray(footprint, dtype=bool)] = (215, 218, 222)
    for value, colour in colours.items():
        img[marks == value] = colour
    out = Image.fromarray(img[::-1])
    scale = 1600 / max(out.size)
    out = out.resize((int(out.size[0] * scale), int(out.size[1] * scale)), Image.NEAREST)
    canvas = Image.new('RGB', (out.size[0] + 80, out.size[1] + 170), (252, 252, 251))
    canvas.paste(out, (40, 110))
    text = ImageDraw.Draw(canvas)
    title_font = ImageFont.load_default(size=30)
    body_font = ImageFont.load_default(size=21)
    text.text((40, 22), f'Print support map · {Path(report.file).name} (face down)', fill=(11, 11, 11), font=title_font)
    s = report.summary()
    text.text((40, 64), f"{s['layers']} layers · islands {s['islands']} · max bridge "
              f"{s['max_bridge_span_mm']} mm · max cantilever {s['max_cantilever_mm']} mm",
              fill=(82, 81, 78), font=body_font)
    y = out.size[1] + 125
    x = 40
    for (label, colour) in (('bridge', colours[1]), ('cantilever beyond 45°', colours[2]),
                            ('island (needs support)', colours[3])):
        text.rectangle((x, y, x + 18, y + 18), fill=colour)
        text.text((x + 26, y - 2), label, fill=(11, 11, 11), font=body_font)
        x += 330
    canvas.save(png)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stl', type=Path, nargs='+')
    parser.add_argument('--layer', type=float, default=0.2)
    parser.add_argument('--pixel', type=float, default=0.1)
    parser.add_argument('--png', type=Path, help='support map (single STL only)')
    args = parser.parse_args()
    for stl in args.stl:
        report = analyse(stl, layer=args.layer, pixel=args.pixel,
                         png=args.png if len(args.stl) == 1 else None)
        print(json.dumps(report.summary(), indent=2))


if __name__ == '__main__':
    main()
