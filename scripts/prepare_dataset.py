"""Create the local manifest and a contact sheet."""

import argparse
import json
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np

from stitching.data import inspect, read, synthetic, validate

parser = argparse.ArgumentParser()
parser.add_argument("--ges", type=Path)
parser.add_argument("--fetch", action="store_true")
args = parser.parse_args()
if args.fetch:
    dest = Path("data/raw/official")
    if not dest.exists():
        subprocess.run(
            [
                "git",
                "clone",
                "--depth=1",
                "https://github.com/flowerDuo/GES-GSP-Stitching",
                str(dest),
            ],
            check=True,
        )
    args.ges = dest / "Dataset"
cases = synthetic(Path("data/samples"))
if args.ges:
    graphs = sorted(args.ges.glob("*/*GRAPH*.txt"))
    if not graphs:
        raise ValueError("No graphs")
    cases.extend(inspect(p.parent) for p in graphs)
cases = list(map(validate, cases))
out = Path("data/processed")
out.mkdir(exist_ok=True)
(out / "manifest.json").write_text(json.dumps(cases, indent=2))
for kind in ["synthetic", "real"]:
    group = [c for c in cases if c["kind"] == kind]
    if not group:
        continue
    sizes = np.vstack([c["sizes"] for c in group])
    print(
        kind,
        len(group),
        len(sizes),
        sum(len(c["pairs"]) for c in group),
        sizes.min(0),
        sizes.mean(0),
        sizes.max(0),
    )
    tiles = []
    for c in group[:8]:
        img = read(Path(c["paths"][0]))
        scale = min(320 / img.shape[1], 210 / img.shape[0])
        tile = np.zeros((240, 320, 3), np.uint8)
        thumb = cv.resize(img, None, fx=scale, fy=scale)
        tile[: len(thumb), : thumb.shape[1]] = thumb
        cv.putText(
            tile, c["scene"], (4, 232), cv.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255)
        )
        tiles.append(tile)
    cv.imwrite(
        str(out / f"{kind}.png"),
        np.vstack([np.hstack(tiles[i : i + 2]) for i in range(0, len(tiles), 2)])
        if len(tiles) % 2 == 0
        else np.vstack(tiles),
    )
