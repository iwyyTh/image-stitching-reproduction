"""Common two-view pipeline with per-stage wall clocks."""

from pathlib import Path
from time import perf_counter

import cv2 as cv
import numpy as np
import yaml

from .data import read
from .geometry import blend, perspective, project, robust


def config(name: str) -> dict:
    """Read a named YAML configuration from the project root."""
    return yaml.safe_load(Path(f"configs/{name}.yaml").read_text())


def run(paths: list, method: str = "global", width: int = 500, **override) -> dict:
    """Run a pair and retain diagnostics for figures and metrics."""
    start = perf_counter()
    cv.setNumThreads(1)
    cv.setRNGSeed(42)
    opt = config("baseline") | override
    images = []
    for path in paths:
        img = read(Path(path))
        scale = width / img.shape[1]
        images.append(
            cv.resize(
                img, (width, round(img.shape[0] * scale)), interpolation=cv.INTER_AREA
            )
        )
    a, b = images
    t = perf_counter()
    sift = cv.SIFT_create(opt["features"])
    gray = [cv.cvtColor(i, cv.COLOR_BGR2GRAY) for i in images]
    (ka, da), (kb, db) = (sift.detectAndCompute(g, None) for g in gray)
    u = perf_counter()
    if min(len(ka), len(kb)) < 4:
        raise ValueError("few features")
    knn = cv.BFMatcher().knnMatch(da, db, k=2)
    matches = [m for m, n in knn if m.distance < opt["ratio"] * n.distance]
    p = np.array([ka[m.queryIdx].pt for m in matches])
    q = np.array([kb[m.trainIdx].pt for m in matches])
    v = perf_counter()
    H, keep, opencv = robust(p, q, opt["threshold"])
    src, dst = p[keep], q[keep]
    r = perf_counter()
    mesh = None
    if method == "mesh":
        from .mesh import fit

        mesh = fit(
            gray[0],
            src,
            dst,
            H,
            gray[1].shape,
            **(
                config("proposed")
                | {k: v for k, v in override.items() if k in config("proposed")}
            ),
        )
    elif method != "global":
        raise ValueError(method)
    s = perf_counter()
    layers = perspective(a, b, H) if mesh is None else mesh.warp(a, b)
    w = perf_counter()
    pano = blend(*layers)
    end = perf_counter()
    stats = {
        "key_a": len(ka),
        "key_b": len(kb),
        "initial": len(knn),
        "filtered": len(matches),
        "inliers": len(src),
        "inlier_ratio": keep.mean(),
        "opencv_mean": np.linalg.norm(project(opencv, src) - dst, axis=1).mean(),
        "load_s": t - start,
        "feature_s": u - t,
        "match_s": v - u,
        "estimate_s": r - v,
        "opt_s": s - r,
        "warp_s": w - s,
        "blend_s": end - w,
        "total_s": end - start,
    }
    return {
        "images": images,
        "keys": (ka, kb),
        "initial": [pair[0] for pair in knn],
        "matches": matches,
        "keep": keep,
        "src": src,
        "dst": dst,
        "H": H,
        "mesh": mesh,
        "layers": layers,
        "pano": pano,
        "stats": stats,
    }
