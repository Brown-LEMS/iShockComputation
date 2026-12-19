"""Python ports of the MATLAB shock / contour visualization helpers in vis/."""

from __future__ import annotations

import re
from typing import Iterable, List, Sequence, Tuple, Union

import numpy as np

Color = Union[str, Sequence[float]]

_BRACKET_RE = re.compile(r"\[([^\]]*)\]")
_PAREN_RE = re.compile(r"\(([^)]*)\)")
_NUM_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def _parse_numbers(text: str) -> List[float]:
    return [float(tok) for tok in _NUM_RE.findall(text)]


def read_shock_file(path: str) -> Tuple[np.ndarray, List[np.ndarray]]:
    """Read an extrinsic shock (.esf) file.

    Returns
    -------
    shock_samples : ndarray, shape (N, 7)
        Columns: sample_id, x, y, bp1x, bp1y, bp2x, bp2y
    shock_edges : list of 1-d ndarrays
        Sample-id paths, one per shock edge.
    """
    with open(path, "r") as fid:
        lines = [line.rstrip("\n") for line in fid]

    samples: List[List[float]] = []
    edges: List[np.ndarray] = []
    in_edge_description = False

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if line == "Begin SAMPLE":
            sample_id = _parse_numbers(lines[i + 1])[0]
            xy = _parse_numbers(_PAREN_RE.findall(lines[i + 2])[-1])
            x, y = xy[0], xy[1]

            boundary_line = lines[i + 8]
            bpts = _PAREN_RE.findall(boundary_line)
            bp1 = _parse_numbers(bpts[0])
            bp2 = _parse_numbers(bpts[-1])
            samples.append([sample_id, x, y, bp1[0], bp1[1], bp2[0], bp2[1]])
            i += 1
            continue

        if line == "Begin [EDGE DESCRIPTION]":
            in_edge_description = True
            i += 1
            continue
        if line == "End [EDGE DESCRIPTION]":
            in_edge_description = False
            i += 1
            continue
        if in_edge_description:
            brackets = _BRACKET_RE.findall(line)
            if brackets:
                path_ids = np.asarray(_parse_numbers(brackets[-1]), dtype=float)
                if path_ids.size:
                    edges.append(path_ids)
        i += 1

    shock_samples = np.asarray(samples, dtype=float) if samples else np.zeros((0, 7))
    return shock_samples, edges


def read_cemv_file(path: str) -> List[np.ndarray]:
    """Read sub-pixel contour polylines from a .cemv file."""
    with open(path, "r") as fid:
        lines = [line.rstrip("\n") for line in fid]

    contours: List[np.ndarray] = []
    i = 0
    n = len(lines)
    while i < n:
        if lines[i] == "[BEGIN CONTOUR]":
            edge_count = int(_parse_numbers(lines[i + 1])[0])
            start = i + 2
            stop = start + edge_count
            pts = np.zeros((edge_count, 2), dtype=float)
            for k, line in enumerate(lines[start:stop]):
                brackets = _BRACKET_RE.findall(line)
                xy = _parse_numbers(brackets[-1])
                pts[k, 0] = xy[0]
                pts[k, 1] = xy[1]
            contours.append(pts)
            i = stop
            continue
        i += 1
    return contours


def plot_shock_graph(
    shock_samples: np.ndarray,
    shock_paths: Iterable[np.ndarray],
    color: Color = "b",
    ax=None,
    linewidth: float = 2.0,
    markersize: float = 10.0,
) -> None:
    """Overlay shock edges on the current (or given) axes.

    File coordinates are 0-based, matching matplotlib image pixels.
    MATLAB adds +1 because ``imshow`` is 1-based.
    """
    import matplotlib.pyplot as plt

    if ax is None:
        ax = plt.gca()

    if shock_samples.size == 0:
        return

    sample_ids = shock_samples[:, 0]
    id_to_index = {int(sid): idx for idx, sid in enumerate(sample_ids)}

    for path in shock_paths:
        path = np.asarray(path).ravel()
        if path.size == 0:
            continue
        coords = np.vstack(
            [shock_samples[id_to_index[int(sample_id)], 1:3] for sample_id in path]
        )
        ax.plot(coords[:, 0], coords[:, 1], color=color, linewidth=linewidth)
        ax.plot(
            coords[0, 0],
            coords[0, 1],
            marker=".",
            color=color,
            markersize=markersize,
            linestyle="None",
        )
        ax.plot(
            coords[-1, 0],
            coords[-1, 1],
            marker=".",
            color=color,
            markersize=markersize,
            linestyle="None",
        )


def draw_contours(
    contours: Sequence[np.ndarray],
    thresh: float = 0,
    rand: int = 1,
    col: Color = (0.0, 0.0, 0.0),
    ax=None,
    linewidth: float = 2.0,
) -> None:
    """Overlay contour polylines, matching vis/draw_contours.m."""
    import matplotlib.pyplot as plt

    if ax is None:
        ax = plt.gca()

    con_cnt = len(contours)
    colourmp = None
    if rand == 1 and con_cnt:
        rng = np.random.default_rng()
        colourmp = plt.cm.hsv(np.linspace(0, 1, con_cnt, endpoint=False))
        colourmp = colourmp[rng.permutation(con_cnt)]

    for i, contour in enumerate(contours):
        contour = np.asarray(contour)
        if contour.shape[0] < thresh:
            continue
        color = colourmp[i] if rand == 1 else col
        ax.plot(contour[:, 0], contour[:, 1], color=color, linewidth=linewidth)
        ax.plot(
            contour[0, 0],
            contour[0, 1],
            marker=".",
            color="y",
            markersize=3,
            linestyle="None",
        )
        ax.plot(
            contour[-1, 0],
            contour[-1, 1],
            marker=".",
            color="y",
            markersize=3,
            linestyle="None",
        )
