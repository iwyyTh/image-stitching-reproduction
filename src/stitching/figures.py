"""Reproducible diagnostic panels, with no automatic image selection."""

from pathlib import Path

import cv2 as cv
import matplotlib.pyplot as plt
import numpy as np


def panel(path: Path, items: list) -> None:
    """Render BGR images at their original aspect ratios."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(
        (len(items) + 1) // 2,
        2,
        figsize=(12, 4 * ((len(items) + 1) // 2)),
        layout="constrained",
    )
    for ax in axes.flat:
        ax.axis("off")
    for ax, (name, img) in zip(axes.flat, items):
        ax.imshow(cv.cvtColor(img, cv.COLOR_BGR2RGB))
        ax.set_title(name)
    fig.savefig(path, dpi=200)
    plt.close(fig)


def stages(result: dict, path: Path) -> None:
    """Show a deterministic sample of at most 60 links per stage."""
    a, b = result["images"]
    ka, kb = result["keys"]
    items = [("Nguồn", a), ("Tham chiếu", b)]
    items.extend(
        ("SIFT " + label, cv.drawKeypoints(img, key, None, color=(255, 160, 0)))
        for label, img, key in zip("AB", [a, b], [ka, kb])
    )
    for name, links in [
        ("KNN", result["initial"]),
        ("Lowe", result["matches"]),
        ("RANSAC • xanh giữ, đỏ loại", result["matches"]),
    ]:
        out = np.hstack(
            [
                cv.copyMakeBorder(
                    img, 0, max(len(a), len(b)) - len(img), 0, 0, cv.BORDER_CONSTANT
                )
                for img in [a, b]
            ]
        )
        for i in np.linspace(0, len(links) - 1, min(len(links), 60), dtype=int):
            m = links[i]
            color = (
                (30, 220, 20)
                if not name.startswith("RANSAC") or result["keep"][i]
                else (0, 0, 255)
            )
            cv.line(
                out,
                tuple(map(int, ka[m.queryIdx].pt)),
                tuple(np.array(kb[m.trainIdx].pt, int) + [a.shape[1], 0]),
                color,
                1,
                cv.LINE_AA,
            )
        items.append((name, out))
    items.append(("Panorama", result["pano"]))
    panel(path, items)


def layers(result: dict, path: Path) -> None:
    """Mark true overlap and show both unblended images."""
    (a, m), (b, n) = result["layers"]
    overlay = cv.addWeighted(a * m[:, :, None], 0.5, b * n[:, :, None], 0.5, 0)
    overlay[(m & n) > 0] = (0, 180, 255)
    panel(
        path,
        [
            ("A sau biến đổi", a * m[:, :, None]),
            ("B trên canvas", b * n[:, :, None]),
            ("Vùng chung • cam", overlay),
            ("Feather", result["pano"]),
        ],
    )
