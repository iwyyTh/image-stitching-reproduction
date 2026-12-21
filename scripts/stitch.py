"""Command-line interface for either method."""

import argparse
from pathlib import Path

import cv2 as cv

from stitching.figures import layers, stages
from stitching.pipeline import run

parser = argparse.ArgumentParser()
parser.add_argument("method", choices=["global", "mesh"])
parser.add_argument("source", type=Path)
parser.add_argument("reference", type=Path)
parser.add_argument("--width", type=int, default=500)
parser.add_argument("--out", type=Path, default=Path("results/demo"))
args = parser.parse_args()
r = run([args.source, args.reference], args.method, args.width)
out = args.out / args.method
out.mkdir(parents=True, exist_ok=False)
stages(r, out / "stages.png")
layers(r, out / "layers.png")
if not cv.imwrite(str(out / "panorama.png"), r["pano"]):
    raise OSError(out)
print(r["stats"])
