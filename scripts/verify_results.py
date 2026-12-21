"""Check archived measurements without writing new experiment files."""

import argparse
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np
import pandas as pd

from stitching.evaluation import evaluate
from stitching.pipeline import run


def main() -> None:
    """Re-evaluate selected main rows in memory and compare decoded pixels."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, default=Path("results"))
    parser.add_argument(
        "--scenes", nargs="+", default=["perspective", "GES-01_Building-1"]
    )
    args = parser.parse_args()
    data = json.loads(Path("data/processed/manifest.json").read_text())
    cases = {c["scene"]: c for c in data}
    df = pd.read_csv(args.run / "metrics/raw.csv")
    if df.duplicated(["scene", "edge", "variant", "method", "repeat", "width"]).any():
        raise ValueError("duplicate trial")
    for scene in args.scenes:
        case = cases[scene]
        subset = df[(df.scene == scene) & (df.variant == "main")]
        if sorted(subset.method) != ["global", "mesh"]:
            raise ValueError(scene)
        for row in subset.itertuples():
            ids = list(map(int, row.edge.split("-")))
            paths = [case["paths"][i] for i in ids]
            for i, path in zip(ids, paths):
                if (
                    hashlib.sha256(Path(path).read_bytes()).hexdigest()
                    != case["sha256"][i]
                ):
                    raise ValueError(f"Changed file {path}")
            try:
                result = run(paths, row.method, row.width)
                metrics = result["stats"] | evaluate(result, case)
            except (ValueError, cv.error, np.linalg.LinAlgError) as exc:
                if row.success or str(exc) != row.error:
                    raise
                print(scene, row.method, "expected failure reproduced")
                continue
            if not row.success:
                raise ValueError("unexpected success")
            for key, value in metrics.items():
                if not key.endswith("_s") and value is not None:
                    np.testing.assert_allclose(
                        value, getattr(row, key), atol=1e-7, err_msg=key
                    )
            file = args.run / "panoramas" / scene / (row.method + ".png")
            if file.exists():
                np.testing.assert_array_equal(result["pano"], cv.imread(str(file)))
            print(
                scene,
                row.method,
                "metrics verified",
                "pixels verified" if file.exists() else "no archived image",
            )


if __name__ == "__main__":
    main()
