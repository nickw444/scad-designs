"""The four rotated pear-rim parts on separate X1C plates."""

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
from design import make_part, print_oriented
from pear_frame import SEGMENTS


def render():
    fig, axes = plt.subplots(2, 2, figsize=(10, 10))
    fig.patch.set_facecolor("#f5f6f8")
    for index, ax in enumerate(axes.flat):
        if index >= SEGMENTS:
            ax.axis("off")
            continue
        name = f"frame-pear-{index:02d}"
        part = print_oriented(name, make_part(name))
        box = part.bounding_box()
        ax.add_patch(Rectangle((0, 0), 255, 255, facecolor="#27313a",
                               edgecolor="#161f27", linewidth=1.5))
        ax.add_patch(Rectangle((0, 0), 18, 28, facecolor="#d6695d",
                               edgecolor="#ef9b90", alpha=0.65))
        cut = section(part, section_by=Plane(origin=(0, 0, 5)))
        for edge in cut.edges():
            points = [edge.position_at(i / 8) for i in range(9)]
            ax.plot([p.X for p in points], [p.Y for p in points],
                    color="#8cc7db", linewidth=1.15)
        ax.set(xlim=(-3, 258), ylim=(-3, 258), aspect="equal")
        ax.set_xticks(range(0, 256, 50))
        ax.set_yticks(range(0, 256, 50))
        ax.grid(color="white", alpha=0.10, linewidth=0.7)
        ax.set_title(f"{name} · {box.size.X:.1f} × {box.size.Y:.1f} mm",
                     fontsize=12)
    fig.suptitle("Four pear-rim prints · 255 mm X1C plates", fontsize=17)
    fig.tight_layout()
    output = Path(__file__).with_suffix(".png")
    fig.savefig(output, dpi=170, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(render())
