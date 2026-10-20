"""Exact CAD radial sections of the nested and extended taper stages."""

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "scad-designs-mpl"))
os.environ.setdefault("XDG_CACHE_HOME", str(Path(tempfile.gettempdir()) / "scad-designs-cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from build123d import Plane, Pos, section
from telescopic import TAPER_END, TAPER_LENGTH, TAPER_START, TRAVEL, tube


def _trace(ax, shape, color, label):
    cut = section(shape, section_by=Plane.XZ)
    first = True
    for edge in cut.edges():
        points = [edge.position_at(i / 24) for i in range(25)]
        if max(point.X for point in points) <= 0:
            continue
        ax.plot([point.X for point in points],
                [point.Z for point in points], color=color, linewidth=2,
                label=label if first else None)
        first = False


def render():
    outer, inner = tube(0), tube(1)
    fig, (nested, seated) = plt.subplots(1, 2, figsize=(13, 8))
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.11,
                        top=0.86, wspace=0.20)
    _trace(nested, outer, "#654125", "parent shell")
    _trace(nested, inner, "#d08043", "moving shell")
    nested.set(xlim=(16.2, 20.2), ylim=(0, 85),
               title="Print position: separate shells",
               xlabel="Radius from handle axis (mm)",
               ylabel="Height above build plate (mm)")
    nested.annotate("0.55 mm gap at lower flare", xy=(17.98, 8),
                    xytext=(18.25, 24), color="#654125", fontsize=10,
                    arrowprops={"arrowstyle": "->", "color": "#654125"})

    _trace(seated, outer, "#654125", "parent shell")
    _trace(seated, Pos(0, 0, TRAVEL) * inner,
           "#d08043", "moving shell")
    seated.axhspan(TAPER_START, TAPER_END, color="#e7bd8b", alpha=0.18)
    seated.set(xlim=(16.2, 20.2), ylim=(170, 252),
               title="Extended: 60 mm matched contact",
               xlabel="Radius from handle axis (mm)")
    seated.annotate("continuous shallow taper", xy=(17.43, 212),
                    xytext=(18.3, 222), color="#8b432c", fontsize=11,
                    arrowprops={"arrowstyle": "->", "color": "#8b432c"})
    for ax in (nested, seated):
        ax.grid(alpha=0.15)
        ax.legend(loc="upper right", frameon=False)
    fig.suptitle("Actual CAD sections · 60 mm friction-fit telescopic joint",
                 fontsize=16, weight="bold")
    output = Path(__file__).with_suffix(".png")
    fig.savefig(output, dpi=160, facecolor="white")
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(render())
