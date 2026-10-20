"""Cross-section of the flat-print pear rim away from its insertion joints."""

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "scad-designs-mpl"))
os.environ.setdefault("XDG_CACHE_HOME", str(Path(tempfile.gettempdir()) / "scad-designs-cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))

from pear_frame import BOTTOM_BEVEL, RIM_HEIGHT, RIM_WIDTH, TOP_BEVEL


def render():
    bottom_half = RIM_WIDTH / 2 - BOTTOM_BEVEL
    top_half = RIM_WIDTH / 2 - TOP_BEVEL
    outside = RIM_WIDTH / 2
    profile = [(-bottom_half, 0), (-outside, BOTTOM_BEVEL),
               (-outside, RIM_HEIGHT - TOP_BEVEL),
               (-top_half, RIM_HEIGHT), (top_half, RIM_HEIGHT),
               (outside, RIM_HEIGHT - TOP_BEVEL),
               (outside, BOTTOM_BEVEL), (bottom_half, 0)]
    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor("#f5f6f8")
    ax.set_facecolor("#f5f6f8")
    ax.add_patch(Polygon(profile, closed=True, facecolor="#25344a",
                         edgecolor="#132033", linewidth=2))
    ax.plot([-7, 7], [0, 0], color="#b8c1cc", linewidth=2)
    ax.annotate(f"{RIM_WIDTH - 2 * BOTTOM_BEVEL:.1f} mm bed contact",
                (0, 0), (0, -2.4), ha="center", va="center",
                arrowprops={"arrowstyle": "-", "color": "#728397"},
                color="#25344a", fontsize=12)
    ax.text(7, 8, f"{TOP_BEVEL:g} mm top chamfer", color="#25344a", fontsize=11)
    ax.text(7, 2, f"{BOTTOM_BEVEL:g} mm bottom chamfer", color="#25344a", fontsize=11)
    ax.set(xlim=(-9, 18), ylim=(-3.5, 12), aspect="equal",
           xlabel="Rim width (mm)", ylabel="Height above bed (mm)")
    ax.grid(color="#c9d1db", alpha=0.45)
    ax.set_title("Pear rim cross-section · 10.5 × 10 mm", fontsize=16)
    fig.tight_layout()
    output = Path(__file__).with_suffix(".png")
    fig.savefig(output, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(render())
