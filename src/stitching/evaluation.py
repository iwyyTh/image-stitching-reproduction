"""Geometric probes and photometric agreement before blending."""

import cv2 as cv
import numpy as np
from skimage.metrics import structural_similarity

from .geometry import project


def errors(delta: np.ndarray, prefix: str) -> dict:
    """Euclidean pixel errors for paired samples."""
    r = np.linalg.norm(delta, axis=1)
    return {
        prefix + "_mean": r.mean(),
        prefix + "_median": np.median(r),
        prefix + "_rmse": np.sqrt(np.mean(r * r)),
    }


def overlap(layers: tuple) -> float:
    """SSIM only where the complete 7x7 window is valid."""
    (a, m), (b, n) = layers
    mask = cv.erode(m & n, np.ones((7, 7), np.uint8), borderValue=0) > 0
    if not mask.any():
        return np.nan
    _, score = structural_similarity(
        cv.cvtColor(a, cv.COLOR_BGR2GRAY),
        cv.cvtColor(b, cv.COLOR_BGR2GRAY),
        data_range=255,
        full=True,
    )
    return score[mask].mean()


def probes(shape: tuple, transform) -> dict:
    """Grid-line bowing and local Jacobian condition numbers."""
    h, w = shape
    x, y = np.meshgrid(np.linspace(2, w - 3, 21), np.linspace(2, h - 3, 21))
    p = np.c_[x.ravel(), y.ravel()]
    q = transform(p)
    J = np.stack([transform(p + v) - q for v in np.eye(2)], axis=-1)
    sv = np.linalg.svd(J, compute_uv=False)
    lines = q.reshape(21, 21, 2)
    both = np.vstack([lines, lines.transpose(1, 0, 2)])
    d = np.linalg.svd(both - both.mean(1, keepdims=True), compute_uv=False)[:, 1]
    return {
        "bow_px": np.sqrt(np.mean(d * d) / 21),
        "anisotropy": np.mean(sv[:, 0] / np.maximum(sv[:, 1], 1e-10)),
        "scale_cv": sv[:, 0].std() / sv[:, 0].mean(),
    }


def controls(case: dict, width: int) -> tuple:
    """Independent grid in original fixture pixels, corrected for resizing."""
    y, x = np.mgrid[10:355:15, 5:500:15]
    p = np.c_[x.ravel(), y.ravel()].astype(float)
    q = project(np.array(case["H"]), p)
    if case["scene"] == "parallax":
        q[p[:, 1] >= 180, 0] += 32
    valid = ((q >= 0) & (q < [500, 360])).all(1)
    if case["scene"] == "moving":
        valid &= ~(
            (p[:, 0] >= 80) & (p[:, 0] < 200) & (p[:, 1] >= 90) & (p[:, 1] < 200)
        )
    return tuple(
        (r[valid] + 0.5) * [width / 500, round(360 * width / 500) / 360] - 0.5
        for r in (p, q)
    )


def evaluate(result: dict, case: dict) -> dict:
    """Keep training residuals and synthetic ground truth separate."""
    mesh = result["mesh"]

    def transform(p):
        return mesh.transform(p) if mesh else project(result["H"], p)

    shape = result["images"][0].shape[:2]
    metrics = errors(transform(result["src"]) - result["dst"], "fit") | probes(
        shape, transform
    )
    metrics.update(
        ssim=overlap(result["layers"]), structures=len(mesh.paths) if mesh else None
    )
    if case["kind"] == "synthetic":
        p, q = controls(case, shape[1])
        metrics.update(errors(transform(p) - q, "gt"))
    return metrics
