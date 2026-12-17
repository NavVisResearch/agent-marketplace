# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""Propose site-space corrections from isolated IVION top slices."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree


def read_scan(sidecar):
    meta = json.loads(sidecar.read_text())
    affine = np.asarray(meta["pixelToSite"], dtype=float)
    with Image.open(sidecar.with_suffix(".png")) as im:
        if im.format != "PNG" or im.size != (
            meta["imagePx"]["w"],
            meta["imagePx"]["h"],
        ):
            raise ValueError(f"{sidecar}: expected original PNG at sidecar dimensions")
        rgb = np.asarray(im.convert("RGB"))
    if meta["view"] != "top" or affine.shape != (3, 3) or not np.isfinite(affine).all():
        raise ValueError(f"{sidecar}: expected top view with a finite 3x3 pixelToSite")
    bg = np.median(rgb[::4, ::4], axis=(0, 1))
    strength = np.linalg.norm(rgb.astype(np.float32) - bg, axis=2)
    v, u = np.nonzero(strength)
    if len(u) < 3:
        raise ValueError(f"{sidecar}: empty wall slice")
    xy = np.column_stack((u, v)) @ affine[:2, :2].T + affine[:2, 2]
    return xy, strength[v, u], affine[:, 2]


def rotation(degrees):
    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    return np.array([[c, -s], [s, c]])


def raster(xy, weights, cell):
    ij = np.rint(xy / cell).astype(int)
    origin = ij.min(axis=0)
    x, y = (ij - origin).T
    grid = np.zeros((y.max() + 1, x.max() + 1), np.float32)
    np.maximum.at(grid, (y, x), weights)
    return grid, origin


def bearing(xy, weights, cell):
    # Concentration in orthogonal projection histograms peaks along long walls.
    grid, _ = raster(xy - xy.mean(axis=0), weights, cell)
    y, x = np.nonzero(grid)
    points = np.column_stack((x, y))
    weights = grid[y, x]

    def score(angle):
        axes = points @ rotation(angle)
        bins = np.rint(axes - axes.min(axis=0)).astype(int)
        return sum(np.square(np.bincount(b, weights=weights)).sum() for b in bins.T)

    coarse = max(range(0, 90, 2), key=score)
    return max(np.arange(coarse - 2, coarse + 2.01, 0.25), key=score) % 90


def patch_votes(moving, ref, width, stride):
    # Pad the reference for edge overlaps; linear FFT correlation never wraps.
    pad = width // 2
    target = np.pad(ref, pad)
    ones = np.ones((width, width), np.float32)
    sums = fftconvolve(target, ones, mode="valid")
    sq = fftconvolve(target * target, ones, mode="valid")
    energy = np.maximum(0, sq - sums * sums / ones.size)
    offsets, centers, scores = [], [], []

    def starts(n):
        return sorted(set(range(0, n - width + 1, stride)) | {n - width})

    for y in starts(moving.shape[0]):
        for x in starts(moving.shape[1]):
            patch = moving[y : y + width, x : x + width]
            if np.count_nonzero(patch) < width:
                continue
            centered = patch - patch.mean()
            denom = np.sqrt(energy * np.sum(centered**2))
            corr = fftconvolve(target, centered[::-1, ::-1], mode="valid")
            corr = np.divide(
                corr, denom, out=np.zeros_like(corr), where=denom > denom.max() * 1e-5
            )
            peaks = np.argwhere((corr == maximum_filter(corr, size=7)) & (corr > 0))
            for j, i in sorted(peaks, key=lambda p: corr[tuple(p)], reverse=True)[:8]:
                offsets.append((i - pad - x, j - pad - y))
                centers.append((x + (width - 1) / 2, y + (width - 1) / 2))
                scores.append(float(corr[j, i]))
    return np.array(offsets), centers, scores


def interleave(first, second):
    for a, b in zip(first, second):
        yield a
        yield b


def proposals(mov, ref, yaw, args):
    rot = rotation(yaw)
    moving, mo = raster(mov[0] @ rot.T, mov[1], args.grid)
    target, ro = raster(ref[0], ref[1], args.grid)
    width = min(round(args.patch / args.grid), *moving.shape, *target.shape)
    if width < 3:
        return []
    offsets, centers, scores = patch_votes(
        moving, target, width, max(1, round(args.spacing / args.grid))
    )
    if not len(offsets):
        return []
    tree = cKDTree(offsets)
    ranked = []
    for shift in np.unique(offsets, axis=0):
        near = sorted(
            tree.query_ball_point(shift, 2), key=lambda k: scores[k], reverse=True
        )
        support = []
        for k in near:
            if all(
                np.linalg.norm(np.subtract(centers[k], centers[j])) >= width / 2
                for j in support
            ):
                support.append(k)
        ranked.append((sum(scores[k] ** 2 for k in support), shift, support))
    results, used = [], []
    by_consensus = sorted(ranked, key=lambda r: -r[0])
    by_local_fit = sorted(ranked, key=lambda r: (-scores[r[2][0]], -r[0]))
    for score, shift, support in interleave(by_consensus, by_local_fit):
        if any(np.linalg.norm(shift - other) < width / 3 for other in used):
            continue
        used.append(shift)
        delta = (ro - mo + shift) * args.grid
        patch_centers = np.array([centers[k] for k in support])
        moving_xy = ((patch_centers + mo) * args.grid) @ rot
        reference_xy = (patch_centers + offsets[support] + ro) * args.grid
        results.append(
            {
                "yawDeg": round(float(yaw), 3),
                "translationXY": delta.tolist(),
                "score": round(score, 3),
                "supportCount": len(support),
                "patches": [
                    {
                        "movingXY": a.round(3).tolist(),
                        "referenceXY": b.round(3).tolist(),
                        "ncc": round(scores[k], 3),
                    }
                    for a, b, k in zip(moving_xy, reference_xy, support)
                ],
            }
        )
        if len(results) >= args.keep:
            break
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "moving", type=Path, help="slice JSON sidecar beside same-stem PNG"
    )
    parser.add_argument("reference", type=Path)
    for name, default in (("grid", 0.25), ("patch", 9.0), ("spacing", 6.0)):
        parser.add_argument("--" + name, type=float, default=default, metavar="METRES")
    parser.add_argument("--keep", type=int, default=12)
    parser.add_argument(
        "--yaw", type=float, action="append", help="explicit candidate yaw, repeatable"
    )
    args = parser.parse_args()
    if min(args.grid, args.patch, args.spacing, args.keep) <= 0:
        parser.error("grid, patch, spacing and keep must be positive")
    m, r = (read_scan(path) for path in (args.moving, args.reference))
    mb, rb = (bearing(scan[0], scan[1], args.grid) for scan in (m, r))
    yaws = args.yaw or [((rb - mb + 90 * k + 180) % 360) - 180 for k in range(4)]
    results = [p for yaw in yaws for p in proposals(m, r, yaw, args)]
    ordered = []
    for item in interleave(
        sorted(results, key=lambda p: -p["score"]),
        sorted(results, key=lambda p: -p["patches"][0]["ncc"]),
    ):
        if item not in ordered:
            ordered.append(item)
    print(
        json.dumps(
            {
                "moving": str(args.moving),
                "reference": str(args.reference),
                "direction": "referenceXY = R(yawDeg) * movingXY + translationXY",
                "siteXYZAtPixel00": [m[2].tolist(), r[2].tolist()],
                "bearingsDeg": [mb, rb],
                "candidates": ordered[: args.keep],
            }
        )
    )


if __name__ == "__main__":
    main()
