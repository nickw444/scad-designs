"""Regenerate the shaded assembly views."""
import paths
from assembly import make_assembly
from cad_render_shaded import render_assembly

PALETTE = {'inverter': '#b9c0c7', "seewesty's mount (simplified)": '#3b6ea5', '120 mm fan': '#4a4f57',
           'hood': '#e3c36a', 'front-cover': '#c98f2b'}
VIEWS = {
    'installed': ((-420, -700, 300), 'Installed on the KH10', {}),
    'inside': ((-300, 520, -420), 'From below and behind', {'with_inverter': False}),
    'fans-slide-in': ((-420, -700, 260), 'Fans, then front cover, go in from the front', {'explode': 25, 'height': 80, 'slide': 90}),
}
if __name__ == '__main__':
    for name, (camera, title, kw) in VIEWS.items():
        a = make_assembly(**kw)
        c = a.compound().bounding_box().center()
        render_assembly(a, paths.ROOT / 'views' / f'{name}.png', title=title, palette=PALETTE,
                        camera=(camera[0] + c.X, camera[1] + c.Y, camera[2] + c.Z), look_at=tuple(c))
        print(name, flush=True)
