"""Shaded views of the bushing and a dimensioned cross-section."""
from build123d import Align, Box, Cylinder, Pos, Rot

import design as d
from cad_assembly import Assembly, Component
from cad_dimension_drawing import LinearDimension, SectionDrawing, render_section_drawing
from cad_render_shaded import render_assembly

PALETTE = {'bushing': '#e08a3c', 'post': '#9aa2ab', 'seat': '#5b8fc7'}
UP = (Align.CENTER, Align.CENTER, Align.MIN)


def view(name, title, camera, **shapes):
    items = tuple(Component(n, n, s) for n, s in shapes.items())
    render_assembly(Assembly(items), d.VIEWS / f'{name}.png', camera=camera,
                    look_at=(0, 0, d.HEIGHT / 2), title=title, palette=PALETTE,
                    width=1200, height=1000)


def main():
    d.VIEWS.mkdir(exist_ok=True)
    part = d.bushing()
    view('top', 'Installed way up', (200, -300, 230), bushing=part)
    view('open-end', 'Open end and clamp slots', (200, -300, -230), bushing=part)

    post = Pos(0, 0, -35) * (Cylinder(d.POST_D / 2, 35 + d.HEIGHT - d.LIP_T, align=UP)
                             - Cylinder(d.POST_D / 2 - 3, 200, align=UP))
    seat = Cylinder(d.SEAT_D / 2 + 3, d.HEIGHT + 25, align=UP) \
        - Cylinder(d.SEAT_D / 2, d.HEIGHT + 25, align=UP)
    cut = Rot(Z=22.5) * Box(200, 200, 400, align=(Align.CENTER, Align.MAX, Align.CENTER))
    view('fitted-section', 'Cut away on the post (post and seat wall thickness are guesses)',
         (150, -330, 150), bushing=part - cut, post=post - cut, seat=seat - cut)

    # Turned half a slot pitch so the section passes through solid wall.
    drawing = SectionDrawing(Rot(Z=180 / d.SLOTS) * part, 'xz', 0)
    h, body, top, bore, hole = d.HEIGHT, d.outside_d(0)/2, d.outside_d(d.HEIGHT)/2, d.BORE_D/2, d.OPENING_D/2
    render_section_drawing(
        drawing, d.VIEWS / 'section.svg', title='Boat seat bushing: section',
        dimensions=[
            LinearDimension((-body, 0), (body, 0), -16, prefix='body '),
            LinearDimension((-bore, 14), (bore, 14), 0, prefix='bore '),
            LinearDimension((-hole, h), (hole, h), 10, prefix='opening '),
            LinearDimension((body, h - d.TAPER_L), (body, h), -12, prefix='taper '),
            LinearDimension((-body, 0), (-body, h), 12, prefix='height '),
        ],
        notes=['Outside: ' + ', '.join(f'{d.outside_d(z):.1f} mm at {z:.0f}' for z in (0, 20, 40, h))
               + ' mm up. The bore stays straight.'])


if __name__ == '__main__':
    main()
