"""Actual paired octagonal-bag wall STL sections on a 255 mm print bed."""

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "scad-designs-mpl"))
os.environ.setdefault("XDG_CACHE_HOME", str(Path(tempfile.gettempdir()) / "scad-designs-cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from build123d import Plane, section
from hex_net import wall_pair
from build123d import Align, Box


def render():
    pair = wall_pair()
    bodies = pair.solids()
    gap = bodies[0].distance_to(bodies[1])
    excluded = Box(18, 28, 2, align=(Align.MIN, Align.MIN, Align.MIN))
    exclusion_gap = min(body.distance_to(excluded) for body in bodies)
    fig, ax = plt.subplots(figsize=(9, 9))
    fig.patch.set_facecolor("#f5f6f8")
    ax.add_patch(Rectangle((0, 0), 255, 255, facecolor="#27313a",
                           edgecolor="#161f27", linewidth=2))
    ax.add_patch(Rectangle((0, 0), 18, 28, facecolor="#d6695d",
                           edgecolor="#ef9b90", alpha=0.65, linewidth=1.5))
    for body, color in zip(bodies, ("#65c4d2", "#edb57b")):
        cut = section(body, section_by=Plane(origin=(0, 0, 0.5)))
        for edge in cut.edges():
            points = [edge.position_at(i / 12) for i in range(13)]
            ax.plot([p.X for p in points], [p.Y for p in points],
                    color=color, linewidth=0.9)
    box = pair.bounding_box()
    ax.set(xlim=(-5, 260), ylim=(-5, 260), aspect="equal",
           xlabel="X on build plate (mm)", ylabel="Y on build plate (mm)")
    ax.set_xticks(range(0, 256, 25))
    ax.set_yticks(range(0, 256, 25))
    ax.grid(color="white", alpha=0.10, linewidth=0.7)
    ax.set_title("Two pear-net TPU wall panels per X1C plate\n"
                 f"{box.size.X:.1f} × {box.size.Y:.1f} mm footprint · "
                 f"{gap:.2f} mm part gap · {exclusion_gap:.1f} mm from excluded corner", fontsize=14)
    output = Path(__file__).with_suffix(".png")
    fig.savefig(output, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(render())
