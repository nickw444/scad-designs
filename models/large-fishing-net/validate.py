"""Check frame and both TPU net options."""

from math import hypot, pi, sin, sqrt
from pathlib import Path

import trimesh
from build123d import Align, Box, Plane, Pos, section

from design import (BUILD_LIMIT, HANDLE_KEY_FIT, HANDLE_KEY_LENGTH,
                    all_part_names, handle_end_extension, handle_extension,
                    handle_socket, make_part, print_oriented)
from pear_frame import (BOTTOM_BEVEL, LAP_FIT, LAP_HEIGHT, LAP_LENGTH,
                        LAP_WIDTH, RIM_HEIGHT, RIM_WIDTH, SEGMENTS, TOP_BEVEL,
                        TOP_FLAT_HALF_WIDTH,
                        centreline, perimeter, point_at, segment, segment_breaks)
from hex_net import (BOTTOM_DIAMETER, BOTTOM_SIDE, EDGE_RIB, EYE_BORE,
                     EYE_OFFSET,
                     EYE_RADIUS, FRAME_EYES, HEX_RADIUS, PAIR_GAP,
                     PANEL_COUNT, STRAND, THICKNESS, TOP_EYE_POSITIONS,
                     WALL_BOTTOM_WIDTH, WALL_TOP_WIDTH, WALL_TOP_Y, bottom_outline,
                     eye_positions, mesh_paths, wall_outline)
from validate_slit import check as check_slit_net
from telescopic import (COUPON_HEIGHT, COUPON_SOURCE_START,
                        HEIGHT as TELESCOPE_HEIGHT, PRINT_GAP, RADII,
                        SOCKET_PLUG_RADIUS, STAGE_COUNT, TAPER_DROP,
                        TAPER_END, TAPER_LENGTH, TAPER_SLOPE, TAPER_START, TRAVEL,
                        handle as telescopic_handle, socket as telescopic_socket,
                        taper_coupon, tube)
from telescopic_assembly import make_assembly as make_telescopic_assembly
from fasteners import (M3_BOLT_LENGTH, M3_CLEARANCE_RADIUS,
                       M3_COUNTERBORE_RADIUS, M3_INSERT_PILOT_DEPTH,
                       M3_INSERT_PILOT_RADIUS)
from socket_clamp import (CHANNEL_FLOOR_Z, CLAMP_HEIGHT, HEAD_HALF_WIDTH,
                          HEAD_HEIGHT, M3_HEAD_SEAT_Z)


def check_parts():
    parts = {name: make_part(name) for name in all_part_names()}
    for name, part in parts.items():
        expected = (STAGE_COUNT if name == "telescopic-handle" else
                    2 if name in ("telescopic-taper-coupon",
                                  "net-hex-wall-pair") else 1)
        assert part.is_valid and len(part.solids()) == expected, name
        printable = print_oriented(name, part)
        box = printable.bounding_box()
        size = box.size
        assert max(size.X, size.Y, size.Z) < BUILD_LIMIT, name
        if name.startswith("handle-"):
            assert min(box.min.X, box.min.Y) > 7, name
            assert max(box.max.X, box.max.Y) < BUILD_LIMIT - 7, name
    wall_size = parts["net-hex-wall"].bounding_box().size
    bottom_size = parts["net-hex-bottom"].bounding_box().size
    assert 106 < wall_size.X < 108 and 234 < wall_size.Y < 236
    assert abs(bottom_size.X - 200) < 0.01 and abs(bottom_size.Y - 200) < 0.01
    wall_print_box = print_oriented("net-hex-wall", parts["net-hex-wall"]).bounding_box()
    assert wall_print_box.min.X > 9 and wall_print_box.max.X < 246
    assert wall_print_box.min.Y > 62 and wall_print_box.max.Y < 193
    pair_box = parts["net-hex-wall-pair"].bounding_box()
    assert 6 < pair_box.min.X < 8 and 247 < pair_box.max.X < 249
    assert pair_box.min.Y > 29 and pair_box.max.Y < 226
    paired_walls = parts["net-hex-wall-pair"].solids()
    assert paired_walls[0].distance_to(paired_walls[1]) > 4.8
    x1c_exclusion = Box(18, 28, 2, align=(Align.MIN, Align.MIN, Align.MIN))
    assert all(wall.distance_to(x1c_exclusion) > 9 for wall in paired_walls)
    assert abs(wall_size.Z - THICKNESS) < 0.01
    assert abs(bottom_size.Z - THICKNESS) < 0.01
    assert len(parts["net-hex-wall"].faces()) < 20000
    assert len(parts["net-hex-bottom"].faces()) < 7000
    socket_box = parts["handle-socket"].bounding_box()
    extension_box = parts["handle-extension"].bounding_box()
    end_box = parts["handle-end-extension"].bounding_box()
    assert abs(socket_box.min.Z) < 1e-6
    assert abs(extension_box.min.Z) < 1e-6
    assert abs(socket_box.size.Y - 300) < 0.01
    assert abs(extension_box.size.Y - 320) < 0.01
    assert abs(extension_box.size.X - 25) < 0.01
    assert abs(extension_box.size.Z - 25) < 0.01
    assert abs(end_box.size.Y - 320) < 0.01
    assert abs(end_box.size.X - 25) < 0.01
    assert abs(end_box.size.Z - 25) < 0.01
    assert parts["handle-end-extension"].volume > parts["handle-extension"].volume + 1000
    shaft_slice = Pos(-50, 80, -1) * Box(
        100, 1, 40, align=(Align.MIN, Align.MIN, Align.MIN))
    for name in ("handle-socket", "handle-extension", "handle-end-extension"):
        section = parts[name].intersect(shaft_slice)
        assert len(section) == 1, name
        section_size = section[0].bounding_box().size
        assert abs(section_size.X - 25) < 0.01, name
        assert abs(section_size.Z - 25) < 0.01, name
    assert socket_box.size.Y > 4.9 * socket_box.size.Z
    assert extension_box.size.Y > 9 * extension_box.size.Z
    for index in range(SEGMENTS):
        name=f"frame-pear-{index:02d}"
        size=parts[name].bounding_box().size
        assert abs(size.Z-10)<0.01
        printed = print_oriented(name, parts[name]).bounding_box()
        assert max(printed.size.X, printed.size.Y) < 236, name
        assert min(printed.min.X, printed.min.Y) > 9.5, name
        assert max(printed.max.X, printed.max.Y) < 245.5, name
        exclusion = Box(18, 28, 12, align=(Align.MIN, Align.MIN, Align.MIN))
        assert print_oriented(name, parts[name]).distance_to(exclusion) > 5, name

    build = Path(__file__).parent / "build"
    assert {path.stem for path in build.glob("*.stl")} == set(all_part_names())
    for name in all_part_names():
        mesh = trimesh.load(build / f"{name}.stl", force="mesh")
        expected = (STAGE_COUNT if name == "telescopic-handle" else
                    2 if name in ("telescopic-taper-coupon",
                                  "net-hex-wall-pair") else 1)
        assert mesh.is_watertight and mesh.body_count == expected, name
    return parts


def check_hex_net():
    assert PANEL_COUNT == 12 and BOTTOM_DIAMETER == 200
    assert abs(WALL_BOTTOM_WIDTH - 2 * BOTTOM_SIDE * sin(pi / 12)) < 1e-7
    assert abs(WALL_TOP_WIDTH - (perimeter()-70)/PANEL_COUNT) < 1e-7
    assert EDGE_RIB == STRAND == THICKNESS == 1.2
    assert PAIR_GAP == 5.0
    assert FRAME_EYES == 4
    wall_eyes, bottom_eyes = eye_positions()
    assert len(wall_eyes) == FRAME_EYES and len(bottom_eyes) == 0
    assert EYE_RADIUS - EYE_BORE >= 2.4
    assert EYE_RADIUS - EYE_OFFSET >= 2 * EDGE_RIB
    assert all(abs(y - (WALL_TOP_Y + EYE_OFFSET)) < 1e-8
               for x, y in wall_eyes)
    assert all(abs(b - a - WALL_TOP_WIDTH / FRAME_EYES) < 1e-9
               for a, b in zip(TOP_EYE_POSITIONS[:-1], TOP_EYE_POSITIONS[1:]))
    for outline in (wall_outline(), bottom_outline()):
        boundary, holes = mesh_paths(outline)
        assert len(holes) >= 50
        for hole in holes:
            for point in hole:
                for a, b in zip(boundary, boundary[1:] + boundary[:1]):
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    distance = (dx * (point[1] - a[1]) -
                                dy * (point[0] - a[0])) / hypot(dx, dy)
                    assert distance >= EDGE_RIB - 1e-5
    for a, b in zip(bottom_outline(), bottom_outline()[1:] + bottom_outline()[:1]):
        assert abs(hypot(a[0] - b[0], a[1] - b[1]) - WALL_BOTTOM_WIDTH) < 1e-7
    clear_hex = 2 * (HEX_RADIUS - STRAND / sqrt(3)) * sqrt(3) / 2
    assert 20.4 < clear_hex < 20.9


def check_frame_assembly():
    assert SEGMENTS == 4 and LAP_LENGTH >= 30 and LAP_FIT <= 0.12
    assert RIM_WIDTH == 10.5 and RIM_HEIGHT == 10
    assert TOP_BEVEL == 2.0 and BOTTOM_BEVEL == 1.2
    assert LAP_WIDTH == 6.6 and LAP_HEIGHT == 8.0
    assert RIM_WIDTH - 2 * BOTTOM_BEVEL > LAP_WIDTH + 2 * LAP_FIT + 1.2
    assert 395 < max(x for x,y in centreline())-min(x for x,y in centreline()) < 405
    assert 1345 < perimeter() < 1360
    crown = [x for x, y in centreline() if abs(y - 255) < 1e-8]
    assert abs(max(crown) - min(crown) - 2 * TOP_FLAT_HALF_WIDTH) < 1e-8
    assert HANDLE_KEY_LENGTH >= 65 and HANDLE_KEY_FIT <= 0.15
    rim = [segment(index) for index in range(SEGMENTS)]
    # The female joint is open at the build plate but retains a 2 mm roof,
    # so the bed-contacting tongue remains supported in the assembled frame.
    joint_x, joint_y = point_at(segment_breaks()[1] + LAP_LENGTH / 2)
    assert not rim[1].is_inside((joint_x, joint_y, 4))
    assert rim[1].is_inside((joint_x, joint_y, 9))
    socket = Pos(0, -360, -8) * handle_socket()
    extension = Pos(0, -725, -8) * handle_extension()
    next_extension = Pos(0, -980, -8) * handle_end_extension()
    assert socket.intersect(extension) is None
    assert extension.intersect(next_extension) is None
    for index, piece in enumerate(rim):
        assert piece.intersect(socket) is None
        for other in rim[index+1:]:
            assert piece.intersect(other) is None
    # Both fork channels keep a close-fitting side wall around the 14 mm stem.
    raw_socket = handle_socket()
    assert not raw_socket.is_inside((17.1, 165, 12))
    assert raw_socket.is_inside((17.4, 165, 12))
    assert not raw_socket.is_inside((10, 165, 15))
    assert raw_socket.is_inside((10, 165, 20))
    assert abs(CLAMP_HEIGHT - 25) < 1e-6
    assert HEAD_HALF_WIDTH == 20.5 and HEAD_HEIGHT == 22
    assert HEAD_HALF_WIDTH - (10 + 8.2) >= 2.3
    assert abs(M3_HEAD_SEAT_Z - 4) < 1e-6
    # In the assembled frame, the stem bottom is local Z=8.  The underside
    # head seat is Z=4, so the 10 mm bolt reaches 6 mm into the bottom pilot.
    engagement = M3_BOLT_LENGTH - (8 - M3_HEAD_SEAT_Z)
    assert abs(engagement - 6) < 1e-6
    assert M3_INSERT_PILOT_DEPTH - engagement >= 3
    assert CHANNEL_FLOOR_Z - M3_HEAD_SEAT_Z >= 3.5
    # The regular handle's 3 mm deep side counterbore seats its cap head
    # flush.  The 10 mm bolt passes 2 mm of socket before entering the key.
    side_engagement = M3_BOLT_LENGTH - (9.5 - 7.5)
    assert abs(side_engagement - 8) < 1e-6
    assert M3_INSERT_PILOT_DEPTH - side_engagement >= 1
    assert abs(M3_INSERT_PILOT_RADIUS - 2.0) < 1e-6
    assert abs(M3_CLEARANCE_RADIUS - 1.65) < 1e-6
    assert abs(M3_COUNTERBORE_RADIUS - 2.9) < 1e-6
    assert raw_socket.is_inside((10, 168, 21.5))
    assert raw_socket.is_inside((0, 168, 21.5))
    assert not raw_socket.is_inside((0, 168, 24.5))
    assert not raw_socket.is_inside((10, 168, 0.5))
    assert not raw_socket.is_inside((10, 168, 4.5))
    assert raw_socket.is_inside((10, 168, 20))
    assert raw_socket.is_inside((12.7, 168, 20))
    # Inserts now open from each lower rim stem's underside.
    for side,index in ((1,0),(-1,SEGMENTS-1)):
        stem = rim[index]
        assert not stem.is_inside((side * 10, -192, 0.5))
        assert not stem.is_inside((side * 10, -192, 8.5))
        assert stem.is_inside((side * 10, -192, 9.5))


def check_telescopic_option():
    stages = [tube(i) for i in range(STAGE_COUNT)]
    nested = telescopic_handle()
    assert len(nested.solids()) == STAGE_COUNT == 3
    assert abs(nested.bounding_box().size.Z - TELESCOPE_HEIGHT) < 1e-6
    assert TELESCOPE_HEIGHT == 250 and nested.bounding_box().size.X < 50
    assert TAPER_LENGTH == 60 and TAPER_END == 234 and TRAVEL == 166
    assert PRINT_GAP == 0.55 and TAPER_DROP == 0.46
    for index in range(STAGE_COUNT - 1):
        bore = RADII[index] - 1.8
        mouth = bore - PRINT_GAP - TAPER_SLOPE * (TELESCOPE_HEIGHT - TAPER_START)
        assert mouth - RADII[index + 1] > 0.5

    # The parent taper continues sixteen millimetres past nominal contact,
    # allowing a gradual friction fit without an abrupt upper lip.
    cut = section(stages[0], section_by=Plane.XZ)
    taper_edges = []
    for edge in cut.edges():
        vertices = edge.vertices()
        if len(vertices) != 2:
            continue
        a, b = vertices
        if (a.X > 0 and b.X > 0 and
                abs(a.Z - b.Z) > 75.9 and abs(a.Z - b.Z) < 76.1 and
                abs(a.X - b.X) > 0.57 and abs(a.X - b.X) < 0.60):
            taper_edges.append(edge)
    assert taper_edges
    # Print-in-place clearance is preserved; extraction increases contact
    # continuously along the matching taper. The lower lip and tapered mouth
    # retain the stage.
    for outer, inner in zip(stages[:-1], stages[1:]):
        assert outer.intersect(inner) is None
        assert outer.intersect(Pos(0, 0, TRAVEL - 0.5) * inner) is None
        assert outer.intersect(Pos(0, 0, TRAVEL) * inner) is None
        early = outer.intersect(Pos(0, 0, TRAVEL + 0.2) * inner)
        deeper = outer.intersect(Pos(0, 0, TRAVEL + 0.5) * inner)
        assert early is not None and deeper is not None
        assert sum(s.volume for s in deeper) > 2 * sum(s.volume for s in early)
        assert outer.intersect(Pos(0, 0, -8) * inner) is not None

    coupon_outer, coupon_inner = taper_coupon().solids()
    assert coupon_outer.intersect(coupon_inner) is None
    assert COUPON_HEIGHT == 146
    assert coupon_outer.intersect(
        Pos(0, 0, TRAVEL - COUPON_SOURCE_START) * coupon_inner) is None
    assert coupon_outer.intersect(
        Pos(0, 0, TRAVEL - COUPON_SOURCE_START + 0.2) * coupon_inner) is not None

    # Check the exported STL, since a mesh can preserve separate bodies yet
    # leave a gap too small for the slicer to keep open.
    coupon_mesh = trimesh.load(
        Path(__file__).parent / "build/telescopic-taper-coupon.stl",
        force="mesh")
    parent_mesh, child_mesh = sorted(
        coupon_mesh.split(), key=lambda body: body.extents[0], reverse=True)
    for half_mm_layer in range(1, 292):
        z = half_mm_layer / 2
        parent_cut = parent_mesh.section(
            plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
        child_cut = child_mesh.section(
            plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
        parent_bore = min(hypot(x, y) for x, y, _ in parent_cut.vertices)
        child_outside = max(hypot(x, y) for x, y, _ in child_cut.vertices)
        assert parent_bore - child_outside >= 0.45, (z, parent_bore, child_outside)

    # The shared socket and its octagonal receiver retain their fit.
    assert stages[-1].is_inside((0, 10.5, 220))
    assert not stages[-1].is_inside((0, 10.5, 100))
    flat_socket = telescopic_socket()
    socket_box = flat_socket.bounding_box()
    assert abs((RADII[-1] - 1.8) - SOCKET_PLUG_RADIUS - 0.15) < 1e-6
    assert abs(socket_box.min.Z) < 1e-6
    assert abs(socket_box.size.Y - 112) < 1e-6
    assert abs(socket_box.size.Z - CLAMP_HEIGHT) < 1e-6
    assert all(flat_socket.is_inside((0, y, 0.2))
               for y in (10, 55, 70, 80, 90, 110))
    assert flat_socket.is_inside((0, 80, 21.5))
    assert not flat_socket.is_inside((0, 80, 24.5))
    assert not flat_socket.is_inside((10, 80, 18))
    assert flat_socket.is_inside((10, 80, 20))
    assert not flat_socket.is_inside((10, 90, 0.5))
    assert flat_socket.is_inside((10, 90, 21.5))

    assembled = make_telescopic_assembly()
    pieces = {item.name: item.shape for item in assembled.components}
    socket = pieces["telescopic-socket"]
    for name in ("frame-pear-00", f"frame-pear-{SEGMENTS-1:02d}"):
        assert pieces[name].intersect(socket) is None, name
    for index in range(STAGE_COUNT - 1):
        outer = pieces[f"telescopic-stage-{index}"]
        inner = pieces[f"telescopic-stage-{index + 1}"]
        assert outer.intersect(inner) is None, index
    assert pieces[f"telescopic-stage-{STAGE_COUNT - 1}"].intersect(socket) is None
    reach = -pieces["telescopic-stage-0"].bounding_box().min.Y - 150
    assert 655 < reach < 670, reach


if __name__ == "__main__":
    parts = check_parts()
    check_hex_net()
    check_slit_net(parts)
    check_frame_assembly()
    check_telescopic_option()
    print(f"Validated {len(all_part_names())} printable parts and coupons, STL bodies, "
          "reinforced eyes, rigid assembly, and telescopic option.")
