"""Multi-part section sheets: exact build123d cuts, coloured per part.

Dimension values passed to ``Panel.dim`` are taken from the endpoints the
caller measured from CAD (see ``measure``); the SVG outlines are sampled from
the section wires only for display.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from build123d import Plane, section

import paths  # noqa: F401
from cad_geometry import rectangular_prism

PLANES = {'yz': Plane.YZ, 'xy': Plane.XY, 'xz': Plane.XZ}


def uv(point, plane):
    return {'yz': (point.Z, point.Y), 'xy': (point.X, point.Y),
            'xz': (point.X, point.Z)}[plane]


def measure(shape, x0, x1, y0, y1, z0, z1):
    """Exact bounding box of a part within a probe window."""
    probe = rectangular_prism(x1 - x0, y1 - y0, z0, z1, (x0 + x1) / 2, (y0 + y1) / 2)
    common = shape & probe
    if common is None or common.volume < 1e-6:
        raise ValueError('measurement window misses the part')
    return common.bounding_box()


@dataclass
class Panel:
    """A window of a section plane, drawn in a pixel rectangle.

    For 'yz' sections the horizontal axis is Z (through the door, room on
    the left) and the vertical axis is Y (up).
    """
    plane: str
    level: float
    window: tuple[float, float, float, float]   # umin, umax, vmin, vmax
    rect: tuple[float, float, float, float]     # x, y, w, h in px
    title: str = ''
    items: list[str] = field(default_factory=list)

    @property
    def scale(self):
        u0, u1, v0, v1 = self.window
        return min(self.rect[2] / (u1 - u0), self.rect[3] / (v1 - v0))

    def px(self, u, v):
        u0, u1, v0, v1 = self.window
        x, y, w, h = self.rect
        s = self.scale
        ox = x + (w - (u1 - u0) * s) / 2
        oy = y + (h - (v1 - v0) * s) / 2
        return ox + (u - u0) * s, oy + (v1 - v) * s

    def part(self, shape, fill, stroke='#23384d'):
        u0, u1, v0, v1 = self.window
        cut = section(shape, section_by=PLANES[self.plane].offset(self.level))
        commands = []
        for face in cut.faces():
            for wire in [face.outer_wire(), *face.inner_wires()]:
                pts = [uv(p, self.plane) for p in wire.positions(deflection=0.03)]
                if len(pts) >= 3:
                    commands.append('M ' + ' L '.join(
                        '{:.2f},{:.2f}'.format(*self.px(u, v)) for u, v in pts) + ' Z')
        if commands:
            x, y, w, h = self.rect
            self.items.append(
                f'<path d="{" ".join(commands)}" fill="{fill}" stroke="{stroke}" '
                f'stroke-width="1.2" fill-rule="evenodd" clip-path="url(#clip{id(self)})"/>')

    def dim(self, a, b, offset, label, *, decimals=2, suffix=' mm'):
        """Linear dimension between model points a, b offset in px (normal side)."""
        (x1, y1), (x2, y2) = self.px(*a), self.px(*b)
        dx, dy = x2 - x1, y2 - y1
        length = (dx * dx + dy * dy) ** 0.5
        nx, ny = -dy / length, dx / length
        q1 = (x1 + nx * offset, y1 + ny * offset)
        q2 = (x2 + nx * offset, y2 + ny * offset)
        value = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
        text = f'{label}{value:.{decimals}f}{suffix}'
        self.items += [
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{q1[0]:.1f}" y2="{q1[1]:.1f}" class="ext"/>',
            f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{q2[0]:.1f}" y2="{q2[1]:.1f}" class="ext"/>',
            f'<line x1="{q1[0]:.1f}" y1="{q1[1]:.1f}" x2="{q2[0]:.1f}" y2="{q2[1]:.1f}" '
            f'class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>']
        mx, my = (q1[0] + q2[0]) / 2, (q1[1] + q2[1]) / 2
        if abs(dy) > abs(dx):
            side = 1 if offset > 0 else -1
            self.items.append(f'<text class="dimtext" x="{mx + side * 8:.1f}" y="{my + 6:.1f}" '
                              f'text-anchor="{"start" if side > 0 else "end"}">{escape(text)}</text>')
        else:
            self.items.append(f'<text class="dimtext" x="{mx:.1f}" y="{my - 8:.1f}" '
                              f'text-anchor="middle">{escape(text)}</text>')
        return value

    def label(self, at, text, *, dx=0, dy=0, cls='note', anchor='start'):
        x, y = self.px(*at)
        self.items.append(f'<text class="{cls}" x="{x + dx:.1f}" y="{y + dy:.1f}" '
                          f'text-anchor="{anchor}">{escape(text)}</text>')

    def svg(self):
        x, y, w, h = self.rect
        clip = (f'<clipPath id="clip{id(self)}"><rect x="{x}" y="{y}" width="{w}" '
                f'height="{h}"/></clipPath>')
        frame = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" '
                 f'stroke="#d5dde5"/>')
        title = (f'<text class="panel" x="{x}" y="{y - 10}">{escape(self.title)}</text>'
                 if self.title else '')
        return '\n'.join([clip, frame, title, *self.items])


def write_sheet(script, *, title, panels, notes=(), legend=(), width=1600, height=1000):
    style = ('<style>.title{font:700 28px Arial;fill:#17324d}.panel{font:700 18px Arial;'
             'fill:#2c4a66}.note{font:16px Arial;fill:#334b63}.dim{stroke:#087b83;'
             'stroke-width:1.6}.ext{stroke:#7fb7bb;stroke-width:1}.dimtext{font:700 16px Arial;'
             'fill:#087b83}</style>')
    marker = ('<defs><marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" '
              'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
              'fill="#087b83"/></marker></defs>')
    body = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">', style, marker,
            f'<rect width="{width}" height="{height}" fill="#f8fafc"/>',
            f'<text class="title" x="40" y="48">{escape(title)}</text>']
    body += [p.svg() for p in panels]
    y = height - 30 * len(notes) - 10
    for note in notes:
        body.append(f'<text class="note" x="40" y="{y}">{escape(note)}</text>')
        y += 30
    lx = width - 40 - 150 * len(legend)
    for name, colour in legend:
        body.append(f'<rect x="{lx}" y="30" width="18" height="18" fill="{colour}" stroke="#23384d"/>'
                    f'<text class="note" x="{lx + 26}" y="45">{escape(name)}</text>')
        lx += 150
    body.append('</svg>')
    out = Path(script).with_suffix('.svg')
    out.write_text('\n'.join(body) + '\n')
    print(out)
    return out
