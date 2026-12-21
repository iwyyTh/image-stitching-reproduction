import numpy as np

from stitching.evaluation import controls, errors, overlap, probes


def test_metrics():
    assert errors(np.array([[3, 4]]), "gt")["gt_rmse"] == 5
    m = np.ones((40, 40), np.uint8)
    m[:, :15] = 0
    a = np.zeros((40, 40, 3), np.uint8)
    b = a.copy()
    b[:, :15] = 255
    assert overlap(((a, m), (b, m))) == 1
    assert probes(m.shape, lambda p: p + 2)["bow_px"] < 1e-10


def test_parallax():
    p, q = controls(
        {"H": [[1, 0, 140], [0, 1, 0], [0, 0, 1]], "scene": "parallax"}, 500
    )
    assert set((q - p)[:, 0]) == {140, 172}


def test_narrow_overlap():
    p, q = controls(
        {"H": [[1, 0, 490], [0, 1, 0], [0, 0, 1]], "scene": "low_overlap"}, 500
    )
    assert len(p) > 0 and np.all(q[:, 0] < 500)
