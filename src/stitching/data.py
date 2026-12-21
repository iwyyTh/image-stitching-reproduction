"""Deterministic fixtures and local GES graph import."""

import hashlib
import re
from pathlib import Path

import cv2 as cv
import numpy as np


def read(path: Path) -> np.ndarray:
    """Decode a color image, rejecting unreadable inputs."""
    image = cv.imread(str(path), cv.IMREAD_COLOR | cv.IMREAD_IGNORE_ORIENTATION)
    if image is None or min(image.shape[:2]) < 2:
        raise ValueError(f"Invalid image {path}")
    return image


def synthetic(root: Path) -> list[dict]:
    """Create paired crops with known source-to-reference displacements."""
    rng = np.random.default_rng(42)
    canvas = np.full((360, 1000, 3), 215, np.uint8)
    for x in range(0, 1000, 60):
        cv.line(canvas, (x, 0), (x, 359), (65, 80, 110), 3)
    for y in range(20, 360, 60):
        cv.line(canvas, (0, y), (999, y), (95, 95, 100), 2)
    for x, y in rng.integers([0, 0], [1000, 360], (650, 2)):
        cv.circle(
            canvas,
            (x, y),
            int(rng.integers(2, 12)),
            rng.integers(0, 200, 3).tolist(),
            -1,
        )
    cases = []
    for name in [
        "translation",
        "parallax",
        "moving",
        "exposure",
        "low_overlap",
        "periodic",
        "blank",
        "perspective",
    ]:
        shift = 490 if name == "low_overlap" else 140
        world = canvas.copy()
        if name == "periodic":
            world = np.tile(world[:, :50], (1, 20, 1))
        if name == "blank":
            world.fill(180)
        a = world[:, shift : shift + 500].copy()
        b = world[:, :500].copy()
        H = np.array([[1.0, 0, shift], [0, 1, 0], [0, 0, 1]])
        if name == "perspective":
            H = np.array([[1.0, 0.06, 100], [0.04, 1.0, 5], [0.00048, 0.00012, 1]])
            a = cv.warpPerspective(
                world, H, (500, 360), flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP
            )
        if name == "exposure":
            a = (a * 0.55).astype("uint8")
        if name == "parallax":
            a[180:] = world[180:, shift + 32 : shift + 532]
        if name == "moving":
            a[90:200, 80:200] = world[90:200, 300:420]
        folder = root / name
        folder.mkdir(parents=True, exist_ok=True)
        for i, img in enumerate([a, b]):
            if not cv.imwrite(str(folder / f"{i}.png"), img):
                raise OSError(name)
        cases.append(
            {
                "scene": name,
                "kind": "synthetic",
                "H": H.tolist(),
                "pairs": [[0, 1]],
                "paths": [str(folder / f"{i}.png") for i in range(2)],
            }
        )
    return cases


def inspect(folder: Path) -> dict:
    """Parse one graph without changing its original text or edge order."""
    graph = next(folder.glob("*GRAPH*.txt")).read_text(encoding="utf-8-sig")
    files = sorted(
        [
            p
            for p in folder.iterdir()
            if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp", ".tif")
        ],
        key=lambda p: [
            int(n) if n.isdigit() else n for n in re.split("(\\d+)", p.name)
        ],
    )
    pairs = [
        [int(i), int(j)]
        for i, targets in re.findall(r"edges-(\d+)\s*\|([^|]+)\|", graph)
        for j in re.findall(r"\d+", targets)
    ]
    count = int(re.search(r"images_count\s*\|\s*(\d+)", graph)[1])
    invalid = [
        [i, j] for i, j in pairs if i == j or min(i, j) < 0 or max(i, j) >= count
    ]
    pairs = [p for p in pairs if p not in invalid]
    if len(files) != count or not pairs:
        raise ValueError(f"Invalid graph {folder}, {len(files)} / {count}")
    return {
        "scene": folder.name,
        "kind": "real",
        "paths": list(map(str, files)),
        "pairs": pairs,
        "invalid": invalid,
        "graph": graph,
    }


def validate(case: dict) -> dict:
    """Record decoded sizes and hashes for future integrity checks."""
    files = list(map(Path, case["paths"]))
    return dict(
        case,
        count=len(files),
        sizes=[read(p).shape[1::-1] for p in files],
        sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files],
    )
