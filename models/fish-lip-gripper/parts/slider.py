"""Thumb slider with the cam pin, in its own frame (pin centre at X = 0).

Layer 1 is a guided bar along the top of the handle with a round nose around
the pin. The Ø10 cam pin rises into layer 2 through the jaw's slot. Behind the
jaw's sweep the bar is full height (layers 1 + 2) and carries the thumb pad
and a flexure detent.

Printed flat on its layer-1 face; the pin, rear section and pad stand up from
the plate, and the detent beam bends in the plane of the layers.
"""
from __future__ import annotations

from functools import lru_cache

from build123d import Pos

from params import GripperParams
from shapes import circle, polygon, prism, rounded_polygon, rounded_prism, soften


def nose_radius(p: GripperParams) -> float:
    return (p.slider_top - p.slider_bottom) / 2


def band_y(p: GripperParams) -> float:
    """Pin height sits mid-band."""
    centre = (p.slider_top + p.slider_bottom) / 2
    if abs(centre - p.cam_pin_height) > 1e-6:
        raise ValueError('slider band must be centred on the cam pin height')
    return p.cam_pin_height


def thumb_pad(p: GripperParams):
    x1 = -p.thumb_pad_front
    x0 = x1 - p.thumb_pad_length
    top = p.handle_top + p.thumb_pad_height
    y0 = p.slider_top - 1.0
    pad = rounded_polygon([(x0, y0), (x1, y0), (x1, top), (x0, top)], [0, 0, 3.5, 4.5])
    # Shallow thumb saddle with three broad grip grooves across it.
    pad = pad - circle((x0 + x1) / 2, top + 40 - 1.0, 40)
    for x in (x0 + 3, x0 + 9, x0 + 15):
        pad = pad - circle(x, top - 1.0 + 3 - 0.8, 3)
    return soften(pad, 2.0, keep=[(x1, y0), (x0, y0)])


def detent_cuts(p: GripperParams):
    """Slit that frees a cantilever beam along the bottom face; its free (rear)
    end carries the detent bump."""
    xc = -p.detent_from_pin
    L, w = p.detent_beam_length, p.detent_beam_width
    y0 = p.slider_bottom
    slit = rounded_polygon([(xc - L / 2 - 1.0, y0 + w), (xc + L / 2, y0 + w),
                            (xc + L / 2, y0 + w + 1.0), (xc - L / 2 - 1.0, y0 + w + 1.0)],
                           [0, 0.45, 0.45, 0])
    gap = polygon([(xc - L / 2 - 1.0, y0 - 0.1), (xc - L / 2, y0 - 0.1),
                   (xc - L / 2, y0 + w + 0.5), (xc - L / 2 - 1.0, y0 + w + 0.5)])
    return slit + gap


def detent_bump_centre(p: GripperParams) -> tuple[float, float]:
    r = 1.5
    return (-p.detent_from_pin - p.detent_beam_length / 2 + 2.5,
            p.slider_bottom - p.detent_bump + r)


def detent_bump(p: GripperParams):
    x, y = detent_bump_centre(p)
    return circle(x, y, 1.5)


def l1_body(p: GripperParams):
    """Layer-1 plate without the detent bump (the bump is not swept)."""
    y0, y1 = p.slider_bottom, p.slider_top
    rear = -p.slider_length
    bar = rounded_polygon([(rear, y0), (0, y0), (0, y1), (rear, y1)], [2.0, 0, 0, 2.0])
    return bar + circle(0, band_y(p), nose_radius(p)) + thumb_pad(p)


@lru_cache(maxsize=4)
def slider_l1_face(p: GripperParams):
    """Swept envelope face used for carving (no bump, no slit)."""
    return l1_body(p)


@lru_cache(maxsize=4)
def slider_l2_face(p: GripperParams):
    """Cam pin plus the full-height rear section clear of the jaw's sweep."""
    from sweeps import jaw_l2_in_slider
    pin = circle(0, band_y(p), p.cam_pin_radius)
    y0, y1 = p.slider_bottom, p.slider_top
    rear = -p.slider_length
    blank = rounded_polygon([(rear, y0), (-20, y0), (-20, y1), (rear, y1)], [2.0, 0, 0, 2.0])
    blank = blank + thumb_pad(p)
    rear_part = blank - jaw_l2_in_slider(p)
    # Keep the largest piece (anything carved loose near the jaw is dropped).
    faces = sorted(rear_part.faces(), key=lambda f: f.area, reverse=True)
    return pin + faces[0]


@lru_cache(maxsize=4)
def slider(p: GripperParams):
    """Solid in its own frame; place with ``Pos(s, 0, 0)``."""
    l1 = l1_body(p) + detent_bump(p) - detent_cuts(p)
    l2 = slider_l2_face(p) - detent_cuts(p)
    solid = prism(l1, p.l1_bottom, p.l1_top + 0.01) + prism(l2, p.l1_top, p.l2_top)
    solid = solid + rounded_prism(thumb_pad(p), p.l1_bottom, p.l2_top,
                                  bottom=p.pad_edge_fillet, top=p.pad_edge_fillet)
    solid = solid.clean()
    return solid


def placed(p: GripperParams, s: float):
    return Pos(s, 0, 0) * slider(p)
