import numpy as np
import pytest

from stitching.data import synthetic
from stitching.geometry import blend, dlt, normalize, perspective, project, robust
from stitching.pipeline import run

P = np.array([[0.0, 0], [20, 0], [20, 25], [0, 25]])


@pytest.mark.parametrize(
    "H",
    [
        np.eye(3),
        np.array([[1.0, 0, 3], [0, 1, -5], [0, 0, 1]]),
        np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]]),
        np.array([[1.0, 0.1, 2], [0.2, 1, 0], [0.001, 0.003, 1]]),
    ],
)
def test_dlt(H):
    np.testing.assert_allclose(dlt(P, project(H, P)), H, atol=1e-9)


def test_normalize():
    x, T = normalize(P)
    assert np.allclose(x.mean(0), 0) and np.isclose(
        np.linalg.norm(x, axis=1).mean(), np.sqrt(2)
    )
    assert np.allclose(project(T, P), x)


def test_degenerate():
    for p in [P[:3], P * 0, P * [0, 1]]:
        with pytest.raises(ValueError):
            dlt(p, p)


def test_outliers():
    p = np.random.default_rng(1).random((50, 2)) * 200
    q = p + 10
    q[:10] += 100
    _, keep, _ = robust(p, q, 1.0)
    assert keep.sum() == 40 and not keep[:10].any()


def test_black_pixels():
    a = np.zeros((10, 10, 3), np.uint8)
    layers = perspective(a, a + 100, np.eye(3))
    assert np.all(blend(*layers) == 50)


def test_pipeline(tmp_path):
    case = synthetic(tmp_path)[0]
    result = run(case["paths"])
    assert result["stats"]["inliers"] > 50
    assert np.allclose(result["H"], case["H"], atol=0.1)


def test_feature_failure(tmp_path):
    with pytest.raises(ValueError, match="few features"):
        run(synthetic(tmp_path)[6]["paths"])


def test_canvas_guard():
    a = np.ones((10, 10), np.uint8)
    with pytest.raises(ValueError, match="unsafe"):
        perspective(a, a, np.diag([1e6, 1, 1]))
