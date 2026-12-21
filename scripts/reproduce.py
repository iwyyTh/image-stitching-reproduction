"""Independent CPU reproduction. Never write into a reference run."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEY = ["kind", "scene", "edge", "method", "variant", "width", "repeat"]
EXACT = {
    "success",
    "key_a",
    "key_b",
    "initial",
    "filtered",
    "inliers",
    "structures",
    "error",
}
TOL = 1e-9


def digest(path: Path) -> str:
    """Hash the encoded PNG."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprints(root: Path) -> dict:
    """Keep only identity information for non-redistributable images."""
    result = {}
    for p in sorted((root / "panoramas").glob("*/*.png")):
        im = cv2.imread(str(p))
        result[str(p.relative_to(root))] = [
            list(im.shape),
            digest(p),
            hashlib.sha256(im.tobytes()).hexdigest(),
        ]
    return result


def compare_images(ref: Path, run: Path, out: Path) -> bool:
    """Measure changed pixel locations, independently of PNG encoding."""
    expected = fingerprints(ref)
    if not expected:
        expected = json.loads((ref / "reproducibility/image_hashes.json").read_text())
    actual = fingerprints(run)
    rows = []
    for name in sorted(expected.keys() | actual.keys()):
        shape, h, pix = expected.get(name, [None] * 3)
        size, k, new = actual.get(name, [None] * 3)
        same = shape == size and pix == new
        row = {
            "image": name,
            "original_shape": shape,
            "new_shape": size,
            "original_sha256": h,
            "new_sha256": k,
            "file_equal": h == k,
            "pixel_equal": same,
        }
        if same:
            row.update(max_abs=0, mean_abs=0, changed_pct=0)
        elif shape == size and (ref / name).exists():
            diff = cv2.absdiff(cv2.imread(str(ref / name)), cv2.imread(str(run / name)))
            row.update(
                max_abs=int(diff.max()),
                mean_abs=diff.mean(),
                changed_pct=100 * np.any(diff, axis=2).mean(),
            )
            dest = out / "diff" / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not cv2.imwrite(str(dest), diff):
                raise OSError(dest)
        rows.append(row)
    pd.DataFrame(rows).to_csv(out / "image_comparison.csv", index=False)
    return len(rows) == 25 and all(r["pixel_equal"] for r in rows)


def verify(ref: Path, run: Path, out: Path) -> None:
    """Compare paired rows first, then group means. Exclude clocks and RSS."""
    out.mkdir(parents=True, exist_ok=False)
    a, b = [
        pd.read_csv(d / "metrics/raw.csv")
        .set_index(KEY, verify_integrity=True)
        .sort_index()
        for d in [ref, run]
    ]
    if not a.index.equals(b.index) or set(a) != set(b) or len(a) != 119:
        (out / "verification_summary.json").write_text(
            json.dumps(
                {
                    "status": "FAIL",
                    "missing": list(a.index.difference(b.index)),
                    "extra": list(b.index.difference(a.index)),
                }
            )
        )
        raise ValueError("Trial keys, count or columns differ")
    rows = []

    def compare(key, col, x, y):
        missing = pd.isna(x) or pd.isna(y)
        ok = (
            (pd.isna(x) and pd.isna(y))
            if missing
            else (x == y if col in EXACT else np.isclose(x, y, rtol=TOL, atol=TOL))
        )
        delta = None if missing or col == "error" else abs(x - y)
        rows.append(
            {
                **dict(zip(KEY, key)),
                "metric": col,
                "original": x,
                "reproduced": y,
                "absolute": delta,
                "relative": delta / abs(x) if delta is not None and x else None,
                "status": "PASS" if ok else "FAIL",
            }
        )

    cols = [c for c in a if not c.endswith("_s") and c != "process_peak_kib"]
    for key in a.index:
        for c in cols:
            compare(key, c, a.at[key, c], b.at[key, c])
    group = ["kind", "variant", "width", "method"]
    fields = ["fit_mean", "ssim", "bow_px", "anisotropy"]
    means = [d.groupby(level=group)[fields].mean() for d in (a, b)]
    for kind, var, width, method in means[0].index:
        for col in fields:
            compare(
                (kind, "MEAN", "-", method, var, width, "-"),
                col,
                *(m.at[(kind, var, width, method), col] for m in means),
            )
    pd.DataFrame(rows).to_csv(out / "metrics_comparison.csv", index=False)
    pd.concat(
        [
            d.groupby(level=group).total_s.agg(["mean", "std", "median", "count"])
            for d in (a, b)
        ],
        axis=1,
        keys=["reference", "new"],
    ).to_csv(out / "runtime.csv")
    images = compare_images(ref, run, out)
    failures = sum(1 for r in rows if r["status"] == "FAIL")
    status = "PASS" if images and not failures else "FAIL"
    summary = {
        "status": status,
        "atol": TOL,
        "rtol": TOL,
        "rows": len(a),
        "metric_checks": len(rows),
        "mismatches": failures,
        "pixels_equal": images,
        "pipeline_failures": int((b.success == 0).sum()),
    }
    (out / "verification_summary.json").write_text(json.dumps(summary, indent=2))
    print(summary)
    if status != "PASS":
        raise SystemExit(1)


def notebooks(work: Path, out: Path, run: Path) -> None:
    """Clear all cell outputs and start one kernel per notebook."""
    import nbformat

    out.mkdir(parents=True, exist_ok=False)
    os.environ["STITCH_RUN"] = str(run.resolve())
    times = {}
    for src in sorted((work / "notebooks").glob("*.ipynb")):
        book = nbformat.read(src, 4)
        for cell in book.cells:
            if cell.cell_type == "code":
                cell.outputs = []
                cell.execution_count = None
        clean = src
        nbformat.write(book, clean)
        start = time.monotonic()
        subprocess.run(
            [
                sys.executable,
                "-m",
                "nbconvert",
                "--execute",
                "--to",
                "notebook",
                "--output-dir",
                str(out.resolve()),
                "--ExecutePreprocessor.kernel_name=python3",
                str(clean.resolve()),
            ],
            cwd=work,
            check=True,
        )
        times[src.name] = {"seconds": time.monotonic() - start, "status": "PASS"}
        (out / "times.json").write_text(json.dumps(times, indent=2))
    if len(times) != 4:
        raise ValueError("Expected four notebooks")


def main() -> None:
    """Run existing scripts in a clean working directory."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["smoke", "full", "verify"], required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "results/independent")
    parser.add_argument("--reference", type=Path, default=ROOT / "results")
    parser.add_argument("--dataset", type=Path)
    args = parser.parse_args()
    root = args.out.resolve()
    run = root / "full"
    if args.mode == "verify":
        verify(args.reference.resolve(), run, root / "verification")
        return
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MPLBACKEND"] = "Agg"
    target = root / args.mode
    if target.exists():
        raise FileExistsError(target)
    root.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        work = Path(temp)
        for key in (
            "JUPYTER_CONFIG_DIR",
            "JUPYTER_RUNTIME_DIR",
            "MPLCONFIGDIR",
            "XDG_CACHE_HOME",
            "IPYTHONDIR",
        ):
            os.environ[key] = str(work / key)
        for folder in ["configs", "scripts", "notebooks"]:
            shutil.copytree(ROOT / folder, work / folder)

        def call(*args):
            subprocess.run([sys.executable, *map(str, args)], cwd=work, check=True)

        call("-m", "pip", "check")
        if args.mode == "smoke":
            call("-m", "pytest", "-q", ROOT / "tests")
            call("scripts/prepare_dataset.py")
            for method in ["global", "mesh"]:
                call(
                    "scripts/stitch.py",
                    method,
                    "data/samples/perspective/0.png",
                    "data/samples/perspective/1.png",
                    "--out",
                    target,
                )
            return
        call(
            "scripts/prepare_dataset.py",
            *(["--ges", args.dataset.resolve()] if args.dataset else ["--fetch"]),
        )
        manifest = work / "data/processed/manifest.json"
        cases = json.loads(manifest.read_text())
        real = [c for c in cases if c["kind"] == "real"]
        if (
            len(real),
            sum(c["count"] for c in real),
            sum(len(c["pairs"]) for c in real),
            len(cases) - len(real),
        ) != (50, 340, 370, 8):
            raise ValueError("Unexpected dataset")
        call("scripts/run_experiments.py", "--out", run)
        shutil.copy(manifest, run)
        if len(pd.read_csv(run / "metrics/raw.csv")) != 119:
            raise ValueError("Expected 119 trials")
        call("scripts/generate_figures.py", "--run", run)
        notebooks(work, run / "notebooks", run)


if __name__ == "__main__":
    main()
