"""Point estimation in source-to-reference pixel coordinates."""

import cv2 as cv
import numpy as np


def project(H: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Apply a homography and reject points at infinity."""
    q = p @ H[:, :2].T + H[:, 2]
    if not np.isfinite(q).all() or np.any(abs(q[:, 2]) < 1e-10):
        raise ValueError("infinite projection")
    return q[:, :2] / q[:, 2, None]


def normalize(p: np.ndarray) -> tuple:
    """Hartley normalization to mean radius sqrt(2)."""
    c = p.mean(0)
    r = np.linalg.norm(p - c, axis=1).mean()
    if r < 1e-10:
        raise ValueError("coincident points")
    s = 2**0.5 / r
    return (p - c) * s, np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])


def dlt(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    """Fit H by the last right singular vector, including the 8x9 case."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    if (
        p.shape != q.shape
        or p.shape != (len(p), 2)
        or len(p) < 4
        or not np.isfinite([p, q]).all()
    ):
        raise ValueError("invalid pairs")
    x, T = normalize(p)
    y, U = normalize(q)
    X = np.c_[x, np.ones(len(x))]
    Z = np.zeros_like(X)
    A = np.vstack([np.c_[X, Z, -y[:, 0, None] * X], np.c_[Z, X, -y[:, 1, None] * X]])
    _, s, V = np.linalg.svd(A, full_matrices=len(p) == 4)
    if s[7] < 1e-10 * s[0]:
        raise ValueError("degenerate DLT")
    H = np.linalg.solve(U, V[-1].reshape(3, 3) @ T)
    if np.linalg.cond(H) > 1e12 or abs(H[2, 2]) < 1e-10:
        raise ValueError("singular H")
    return H / H[2, 2]


def robust(p: np.ndarray, q: np.ndarray, threshold: float) -> tuple:
    """Use OpenCV consensus, then independently refit using DLT."""
    if len(p) < 4:
        raise ValueError("few matches")
    H, m = cv.findHomography(p, q, cv.RANSAC, threshold)
    if H is None or m.sum() < 4:
        raise ValueError("no consensus")
    keep = m.ravel().astype(bool)
    return dlt(p[keep], q[keep]), keep, H


def corners(img: np.ndarray) -> np.ndarray:
    """Return four extreme pixel centers."""
    h, w = img.shape[:2]
    return np.array([[0.0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])


def canvas(vertices: np.ndarray, b: np.ndarray) -> tuple:
    """Bound allocations before rasterization."""
    points = np.vstack([vertices, corners(b)])
    lo = np.floor(points.min(0))
    size = np.ceil(points.max(0)) - lo + 1
    if not np.isfinite(size).all() or max(size) > 10000 or size.prod() > 8e6:
        raise ValueError("unsafe canvas")
    return -lo, tuple(map(int, size))


def perspective(a: np.ndarray, b: np.ndarray, H: np.ndarray) -> tuple:
    """Warp into a common canvas with explicit validity masks."""
    p = corners(a)
    if np.min(p @ H[2, :2] + H[2, 2]) <= 0:
        raise ValueError("horizon")
    offset, size = canvas(project(H, p), b)
    T = np.eye(3)
    T[:2, 2] = offset
    return tuple(
        (
            cv.warpPerspective(img, M, size, borderMode=cv.BORDER_REPLICATE),
            cv.warpPerspective(
                np.ones(img.shape[:2], np.uint8), M, size, flags=cv.INTER_NEAREST
            ),
        )
        for img, M in [(a, T @ H), (b, T)]
    )


def blend(left: tuple, right: tuple) -> np.ndarray:
    """Distance feathering followed by bounding-box crop."""
    a, m = left
    b, n = right
    if not (m & n).any():
        raise ValueError("no overlap")

    def distance(mask):
        return cv.distanceTransform(np.pad(mask, 1), cv.DIST_L2, 3)[1:-1, 1:-1, None]

    u, v = distance(m), distance(n)
    out = (
        np.rint((a * u + b * v) / np.maximum(u + v, 1e-6)).clip(0, 255).astype("uint8")
    )
    x, y, w, h = cv.boundingRect(m | n)
    return out[y : y + h, x : x + w]
