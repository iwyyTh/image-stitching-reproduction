from pathlib import Path

import pytest

from stitching.data import inspect, read, synthetic, validate


def test_data(tmp_path):
    cases = synthetic(tmp_path)
    assert validate(cases[0])["sizes"] == [(500, 360)] * 2
    with pytest.raises(ValueError):
        read(tmp_path / "missing.jpg")
    folder = Path(cases[0]["paths"][0]).parent
    (folder / "GRAPH.txt").write_text("{images_count | 2 | n}{edges-0 | 1,2 | x}")
    assert inspect(folder)["invalid"] == [[0, 2]]
