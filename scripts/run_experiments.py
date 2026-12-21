"""Run comparisons, single-factor ablations and repeated timings."""

import argparse
import json
import logging
import resource
from collections.abc import Iterator
from pathlib import Path
from time import perf_counter

import cv2 as cv
import numpy as np
import pandas as pd

from stitching.evaluation import evaluate
from stitching.pipeline import config, run


def jobs(case: dict, cfg: dict, full: bool) -> Iterator[tuple]:
    """Full mode covers every valid edge without additional sweeps."""
    for edge in case["pairs"] if full else case["pairs"][:1]:
        for method in ["global", "mesh"]:
            yield edge, method, "main", cfg["width"], 0, {}
            if not full and case["scene"] in ["perspective", cfg["scenes"][0]]:
                for width in cfg["timing_widths"]:
                    for repeat in range(cfg["repeats"]):
                        yield edge, method, "timing", width, repeat, {}
        if not full and case["scene"] not in ["blank", "periodic", "low_overlap"]:
            for name, opt in cfg["ablations"].items():
                yield edge, "mesh", name, cfg["width"], 0, opt


def main() -> None:
    """Persist every attempt even if geometric estimation fails."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("results/run"))
    args = parser.parse_args()
    full = args.full
    root = args.out
    root.mkdir(parents=True, exist_ok=False)
    cfg = config("experiments")
    out = root / "metrics"
    out.mkdir(parents=True, exist_ok=True)
    prefix = "full_" if full else ""
    logs = root / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=logs / (prefix + "run.log"), level=logging.INFO, filemode="w"
    )
    rows = []
    for case in json.loads(Path("data/processed/manifest.json").read_text()):
        scene = case["scene"]
        if not full and case["kind"] == "real" and scene not in cfg["scenes"]:
            continue
        for edge, method, name, width, rep, opt in jobs(case, cfg, full):
            paths = [case["paths"][i] for i in edge]
            row = {
                "kind": case["kind"],
                "scene": scene,
                "edge": "-".join(map(str, edge)),
                "method": method,
                "variant": name,
                "width": width,
                "repeat": rep,
                "success": 0,
            }
            start = perf_counter()
            try:
                r = run(paths, method, width, **opt)
                row.update(r["stats"])
                row.update(evaluate(r, case))
                row["success"] = 1
                if name == "main" and not full:
                    dest = root / "panoramas" / scene
                    dest.mkdir(parents=True, exist_ok=True)
                    if not cv.imwrite(str(dest / (method + ".png")), r["pano"]):
                        raise OSError(dest)
                del r
            except (ValueError, cv.error, np.linalg.LinAlgError) as exc:
                row.update(error=str(exc), failed_s=perf_counter() - start)
            row["process_peak_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            logging.getLogger(__name__).info("%s", row)
            rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(out / (prefix + "raw.csv"), index=False)
    group = df.groupby(["kind", "variant", "width", "method"])
    summary = group[
        ["success", "fit_mean", "gt_rmse", "ssim", "bow_px", "anisotropy", "total_s"]
    ].agg(["mean", "std", "median", "count"])
    summary.to_csv(out / (prefix + "summary.csv"))
    print(
        df.query("variant=='main'")
        .groupby(["kind", "method"])
        .success.agg(["sum", "size"])
    )


if __name__ == "__main__":
    main()
