import numpy as np

from stitching.data import synthetic
from stitching.mesh import Mesh, basis, cosine, grid, triangles, z
from stitching.pipeline import run


def test_basis():
    g = grid((101, 121), 40)
    assert g.shape == (4, 4, 2)
    p = np.array([[0, 0], [120, 100], [32.1, 48]])
    W = basis(g, p)
    assert np.allclose(W.sum(1), 1)
    assert np.allclose(W @ g.reshape(-1, 2), p)


def test_triangle():
    g = grid((121, 121), 40)
    s = np.array([[10, 15], [30, 65], [60, 5], [90, 45]], float)
    R = triangles(g, [s], np.eye(3), (121, 121), False)
    assert np.allclose(R @ (z(g).ravel() * (2 + 3j) + 8), 0)
    assert np.linalg.norm(R @ (z(g).ravel().real)) > 1
    assert np.allclose(cosine(np.arange(3), np.arange(2, -1, -1)), [1, 0.5, 0.01])


def test_warp():
    a = np.arange(80 * 90, dtype=np.uint8).reshape(80, 90)
    g = grid(a.shape, 30)
    (w, m), _ = Mesh(g, g + [5, 0], []).warp(a, a)
    assert np.array_equal(w[:, 5:], a) and m.sum() == a.size


def test_mesh_pipeline(tmp_path):
    r = run(synthetic(tmp_path)[0]["paths"], "mesh")
    assert np.allclose(r["mesh"].vertices, r["mesh"].g + [140, 0], atol=0.3)


def test_fold():
    import pytest

    a = np.ones((40, 50), np.uint8)
    g = grid(a.shape, 20)
    with pytest.raises(ValueError, match="folded"):
        Mesh(g, g[:, ::-1], []).warp(a, a)


def test_curve_weight():
    g = grid((121, 121), 40)
    s = np.array([[0.0, 20], [60, 50], [120, 20]])
    H = np.eye(3)
    H[0, 2] = 40
    base = triangles(g, [s], H, (121, 121), False)
    weighted = triangles(g, [s], H, (121, 121), True)
    assert 0 < np.linalg.norm(weighted.toarray()) < np.linalg.norm(base.toarray())
