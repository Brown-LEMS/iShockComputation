#!/usr/bin/env python3
"""
Code description: Overlay the computed shock graph and contours on the source image

Example usage:
    python3 vis/shock_vis_main.py --image XX.JPEG --cemv xx.cemv --esf xx.esf --save XX.png
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import matplotlib

if not os.environ.get("DISPLAY"):
    matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shock_vis_util import draw_contours, plot_shock_graph, read_cemv_file, read_shock_file

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_DIR = SCRIPT_DIR.parent / "test_toy_example"
DEFAULT_STEM = "101085"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--image",
        type=Path,
        default=DEFAULT_DIR / f"{DEFAULT_STEM}.jpg",
        help="Input image path",
    )
    parser.add_argument(
        "--cemv",
        type=Path,
        default=DEFAULT_DIR / f"{DEFAULT_STEM}_se_tcg.cemv",
        help="Contour .cemv path",
    )
    parser.add_argument(
        "--esf",
        type=Path,
        default=DEFAULT_DIR / f"{DEFAULT_STEM}_se_tcg.esf",
        help="Shock .esf path",
    )
    parser.add_argument(
        "--save",
        type=Path,
        default=None,
        help="Optional output PNG path. Defaults to vis/shocks_python.png when no display is available.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Show an interactive window even if --save is set.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    image = np.asarray(Image.open(args.image))
    shock_samples, shock_edges = read_shock_file(str(args.esf))
    contours = read_cemv_file(str(args.cemv))

    height, width = image.shape[:2]
    fig, ax = plt.subplots(figsize=(max(8.0, width / 20.0), max(6.0, height / 20.0)))
    ax.imshow(image, interpolation="nearest")
    plot_shock_graph(shock_samples, shock_edges, "b", ax=ax)
    draw_contours(contours, 0, 0, "r", ax=ax)
    #> Comment set_xlim and set_ylim to view the entire shock graph that goes beyond the image boundaries
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()

    save_path = args.save
    if save_path is None and not os.environ.get("DISPLAY") and not args.show:
        save_path = SCRIPT_DIR / "shocks_overlay.png"

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=150)
        print(f"Wrote {save_path}")

    if args.show or (save_path is None and os.environ.get("DISPLAY")):
        plt.show()
    else:
        plt.close(fig)

if __name__ == "__main__":
    main()
