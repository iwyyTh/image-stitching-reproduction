"""Partial GES reproduction. Complex numbers encode planar similarities."""

from dataclasses import dataclass

import cv2 as cv
import numpy as np
from scipy import sparse as sp
from scipy.ndimage import distance_transform_edt
from scipy.sparse.linalg import lsmr

from .geometry import canvas, project


def z(p: np.ndarray) -> np.ndarray:
    """Represent each xy pair by x + iy."""
    return p[..., 0] + 1j * p[..., 1]


def xy(c: np.ndarray) -> np.ndarray:
    """Recover real coordinates."""
    return np.stack([c.real, c.imag], axis=-1)


def grid(shape: tuple, cell: int) -> np.ndarray:
    """Regular grid covering the image through the last pixel center."""
    h, w = shape
    x, y = np.meshgrid(
        np.linspace(0, w - 1, int(np.ceil((w - 1) / cell)) + 1),
        np.linspace(0, h - 1, int(np.ceil((h - 1) / cell)) + 1),
    )
    return np.stack([x, y], axis=2)


def basis(g: np.ndarray, p: np.ndarray) -> sp.csr_matrix:
    """Bilinear interpolation as four sparse coefficients per point."""
    ny, nx = g.shape[:2]
    coord = p / g[-1, -1] * [nx - 1, ny - 1]
    base = np.clip(np.floor(coord).astype(int), 0, [nx - 2, ny - 2])
    u, v = (coord - base).T
    ids = base[:, 1] * nx + base[:, 0]
    cols = ids[:, None] + [0, 1, nx, nx + 1]
    weights = np.c_[(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v]
    return sp.csr_matrix(
        (weights.ravel(), (np.repeat(np.arange(len(p)), 4), cols.ravel())),
        shape=(len(p), nx * ny),
    )


def structures(gray: np.ndarray, interval: int) -> list:
    """Sample long LSD segments and open arcs cut from Canny contours."""
    lines = cv.createLineSegmentDetector().detect(gray)[0]
    paths = [] if lines is None else list(lines.reshape(-1, 2, 2))
    contours, _ = cv.findContours(
        cv.Canny(gray, 60, 150), cv.RETR_EXTERNAL, cv.CHAIN_APPROX_NONE
    )
    for contour in contours:
        p = contour[:, 0, :]
        if len(p) < interval * 2:
            continue
        k = np.argmax(np.linalg.norm(p - p[0], axis=1))
        paths.extend([p[: k + 1], p[k:]])
    samples = []
    for p in paths:
        if np.linalg.norm(p[0] - p[-1]) < interval:
            continue
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        n = int(d[-1] // interval)
        if n >= 2:
            samples.append(
                np.column_stack(
                    [np.interp(np.linspace(0, d[-1], n + 1), d, a) for a in p.T]
                )
            )
    return samples


def cosine(do: np.ndarray, db: np.ndarray) -> np.ndarray:
    """Equation 8 with weight one outside overlap."""
    gamma = do / np.maximum(do + db, 1e-10)
    return np.maximum(0.01, (1 + np.cos(np.pi * gamma)) / 2)


def triangles(
    g: np.ndarray, paths: list, H: np.ndarray, target: tuple, adaptive: bool
) -> sp.csr_matrix:
    """Equations 2–9. Each complex row represents two real residuals."""
    if not paths:
        return sp.csr_matrix((0, g.size // 2))
    a, p, b = np.vstack(
        [
            np.stack(
                [
                    np.tile(s[0], (len(s) - 2, 1)),
                    s[1:-1],
                    np.tile(s[-1], (len(s) - 2, 1)),
                ],
                axis=1,
            )
            for s in paths
        ]
    ).transpose(1, 0, 2)
    ratio = z(p - a) / z(b - a)
    A = basis(g, a)
    R = basis(g, p) - A - sp.diags(ratio) @ (basis(g, b) - A)
    if adaptive:
        centers = (g[:-1, :-1] + g[1:, 1:]) / 2
        q = project(H, centers.reshape(-1, 2))
        overlap = ((q >= 0) & (q < target[::-1])).all(1).reshape(centers.shape[:2])
        step = g[1, 1]
        do = (
            distance_transform_edt(overlap, sampling=step[::-1])
            if not overlap.all()
            else np.zeros_like(overlap, float)
        )
        db = np.minimum(centers, g[-1, -1] - centers).min(2)
        i, j = np.minimum((p / step).astype(int), np.array(do.shape[::-1]) - 1).T
        R = sp.diags(np.sqrt(cosine(do[j, i], db[j, i]))) @ R
    return R


@dataclass
class Mesh:
    """Forward grid and piecewise bilinear inverse rasterizer."""

    g: np.ndarray
    vertices: np.ndarray
    paths: list

    def transform(self, p: np.ndarray) -> np.ndarray:
        """Map source samples to reference coordinates."""
        return basis(self.g, p) @ self.vertices.reshape(-1, 2)

    def warp(self, a: np.ndarray, b: np.ndarray) -> tuple:
        """Invert each convex bilinear patch by Newton iteration."""
        offset, size = canvas(self.vertices.reshape(-1, 2), b)
        maps = np.full(size[::-1], -1 - 1j)
        nodes = z(self.vertices + offset)
        for j, i in np.ndindex(*np.subtract(nodes.shape, 1)):
            A, B, C, D = nodes[j : j + 2, i : i + 2].ravel()
            e, f, k = B - A, C - A, D - B - C + A

            def cross(x, y):
                return (np.conj(x) * y).imag

            if min(cross(x, y) for x in (e, e + k) for y in (f, f + k)) <= 1e-6:
                raise ValueError("folded cell")
            corners = xy(np.array([A, B, C, D]))
            x, y = np.floor(corners.min(0)).astype(int)
            X, Y = np.ceil(corners.max(0)).astype(int) + 1
            r, c = np.mgrid[y:Y, x:X]
            points = c + 1j * r - A
            u = v = 0.5
            for _ in range(7):
                err = points - e * u - f * v - k * u * v
                du, dv = e + k * v, f + k * u
                det = cross(du, dv)
                det = np.where(abs(det) < 1e-8, 1.0, det)
                u, v = (
                    np.clip(u + cross(err, dv) / det, -1, 2),
                    np.clip(v + cross(du, err) / det, -1, 2),
                )
            inside = (np.maximum(abs(u - 0.5), abs(v - 0.5)) <= 0.500001) & (
                abs(points - e * u - f * v - k * u * v) < 0.001
            )
            source = z(self.g[j, i]) + u * self.g[1, 1, 0] + 1j * v * self.g[1, 1, 1]
            maps[y:Y, x:X][inside] = source[inside]
        mask = (maps.real > -0.5).astype("uint8")
        warped = cv.remap(
            a,
            xy(maps).astype("float32"),
            None,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REPLICATE,
        )
        T = np.eye(3)
        T[:2, 2] = offset
        return (warped, mask), (
            cv.warpPerspective(b, T, size),
            cv.warpPerspective(np.ones(b.shape[:2], np.uint8), T, size),
        )


def fit(
    gray: np.ndarray,
    p: np.ndarray,
    q: np.ndarray,
    H: np.ndarray,
    target: tuple,
    cell: int,
    interval: int,
    local: float,
    prior: float,
    ges: float,
    adaptive: bool,
) -> Mesh:
    """Optimize a single grid with cell similarities and a global edge prior."""
    g = grid(gray.shape, cell)
    original = z(g).ravel()
    I = sp.eye(original.size, format="csr")
    ids = np.arange(original.size).reshape(g.shape[:2])
    a, b, c, d = [
        I[idx.ravel()]
        for idx in (ids[:-1, :-1], ids[:-1, 1:], ids[1:, :-1], ids[1:, 1:])
    ]
    vertical = 1j * g[1, 1, 1] / g[1, 1, 0]
    L = sp.vstack([c - a - vertical * (b - a), d - b - vertical * (b - a)])
    edges = sp.vstack([b - a, c - a, d - b, d - c])
    scale = (
        np.vdot(z(p - p.mean(0)), z(q - q.mean(0))) / np.linalg.norm(p - p.mean(0)) ** 2
    )
    paths = structures(gray, interval)
    R = triangles(g, paths, H, target, adaptive)
    system = sp.vstack(
        [basis(g, p), np.sqrt(local) * L, np.sqrt(prior) * edges, np.sqrt(ges) * R],
        format="csr",
    )
    rhs = np.r_[
        z(q),
        np.zeros(L.shape[0]),
        np.sqrt(prior) * scale * (edges @ original),
        np.zeros(R.shape[0]),
    ]
    sol, status = lsmr(system, rhs, atol=1e-10, btol=1e-10, maxiter=2000)[:2]
    if status not in (1, 2, 4, 5) or not np.isfinite(sol).all():
        raise ValueError("mesh solver")
    return Mesh(g, xy(sol).reshape(g.shape), paths)
