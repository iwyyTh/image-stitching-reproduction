"""Isolated check for CLI output protection."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

from stitching.data import synthetic, validate


def test_new_run_only(tmp_path):
    root = Path(__file__).resolve().parents[1]
    shutil.copytree(root / "configs", tmp_path / "configs")
    folder = tmp_path / "data/processed"
    folder.mkdir(parents=True)
    case = validate(synthetic(tmp_path / "samples")[0])
    (folder / "manifest.json").write_text(json.dumps([case]))
    out = tmp_path / "new"
    cmd = [sys.executable, str(root / "scripts/run_experiments.py"), "--out", str(out)]
    options = {
        "cwd": tmp_path,
        "env": {**os.environ, "PYTHONPATH": str(root / "src")},
        "capture_output": True,
    }
    subprocess.run(cmd, **options, check=True)
    raw = out / "metrics/raw.csv"
    before = raw.read_bytes()
    assert pd.read_csv(raw).success.sum() == 7
    assert subprocess.run(cmd, check=False, **options).returncode != 0
    assert raw.read_bytes() == before
