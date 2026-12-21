"""Regenerate comparison plates and charts from the manifest and raw trials."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stitching.evaluation import controls
from stitching.figures import layers, panel, stages
from stitching.geometry import canvas, corners, project
from stitching.pipeline import run

parser = argparse.ArgumentParser()
parser.add_argument("--run", type=Path, default=Path("results/run"))
root = parser.parse_args().run
out = root / "figures"
out.mkdir(parents=True, exist_ok=False)
cases = {
    c["scene"]: c for c in json.loads(Path("data/processed/manifest.json").read_text())
}
df = pd.read_csv(root / "metrics/raw.csv")


def draw_mesh(img: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Draw grid edges over an unmodified copy of the input layer."""
    result = img.copy()
    for line in list(g) + list(g.transpose(1, 0, 2)):
        cv.polylines(
            result, [np.rint(line).astype("int32")], False, (0, 180, 255), 1, cv.LINE_AA
        )
    return result


def compare(scene: str) -> None:
    """Use the identical central reference region for both zooms."""
    case = cases[scene]
    paths = [case["paths"][i] for i in case["pairs"][0]]
    results = [run(paths, m) for m in ["global", "mesh"]]
    a, b = results[0]["images"]
    mesh = results[1]["mesh"]
    plates = []
    zooms = []
    for label, r in zip(["Homography", "Mesh + GES"], results):
        layers(r, out / f"{scene}_{label[:4]}.png")
        verts = (
            mesh.vertices.reshape(-1, 2) if r["mesh"] else project(r["H"], corners(a))
        )
        offset, _ = canvas(verts, b)
        (left, m), (_, n) = r["layers"]
        x, y, _, _ = cv.boundingRect(m | n)
        cx, cy = (offset + [b.shape[1] // 2, b.shape[0] // 2] - [x, y]).astype(int)
        plates.append((label, r["pano"]))
        zooms.append(
            (label + " • tâm ảnh B", r["pano"][cy - 65 : cy + 65, cx - 85 : cx + 85])
        )
    panel(out / f"{scene}_compare.png", plates + zooms)
    if scene != "perspective":
        return
    stages(results[0], out / "stages.png")
    edge = a.copy()
    for path in mesh.paths:
        cv.polylines(edge, [path.astype("int32")], False, (0, 128, 255), 2)
        for p in path:
            cv.circle(edge, tuple(p.astype(int)), 3, (200, 40, 0), -1)
    panel(
        out / "mesh.png",
        [
            ("Lưới ban đầu", draw_mesh(a, mesh.g)),
            ("Lưới biến dạng", draw_mesh(left * m[:, :, None], mesh.vertices + offset)),
            ("Cấu trúc cam • mẫu xanh", edge),
            ("Panorama", r["pano"]),
        ],
    )
    p, q = controls(case, 500)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    errors = [
        np.linalg.norm(pred - q, axis=1)
        for pred in [project(results[0]["H"], p), mesh.transform(p)]
    ]
    for ax, e, title in zip(axes, errors, ["Homography", "Mesh + GES"]):
        sc = ax.scatter(*p.T, c=e, vmin=0, vmax=np.max(errors), cmap="magma")
        ax.set(
            xlim=(0, 500),
            ylim=(360, 0),
            aspect="equal",
            title=title,
            xlabel="x (px)",
            ylabel="y (px)",
        )
    fig.colorbar(sc, ax=axes, label="Sai số GT (px)")
    save(fig, "errors")


def save(fig, name: str) -> None:
    """Export chart as vector and high resolution raster."""
    for fmt in ["pdf", "png"]:
        fig.savefig(out / f"{name}.{fmt}", dpi=220)
    plt.close(fig)


for scene in ["perspective", "parallax", "GES-01_Building-1", "GES-18_RailStation-1"]:
    if scene in cases:
        compare(scene)
items = []
for scene in ["low_overlap", "periodic", "blank"]:
    for method in ["global", "mesh"]:
        row = df.query("scene==@scene and variant=='main' and method==@method").iloc[0]
        img = cv.imread(
            f"{root}/panoramas/{scene}/{method}.png"
            if row.success
            else cases[scene]["paths"][0]
        )
        items.append(
            (
                f"{scene} / {method} • "
                + (
                    f"RMSE {row.gt_rmse:.1f} px"
                    if row.success
                    else "ảnh A, lỗi " + row.error
                ),
                img,
            )
        )
panel(out / "failures.png", items)
fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
for ax, (kind, sub) in zip(axes, df.query("variant=='timing'").groupby("kind")):
    for method, group in sub.groupby("method"):
        t = group.groupby("width").total_s
        ax.errorbar(
            t.mean().index, t.mean(), yerr=t.std(), marker="o", label=method, capsize=5
        )
    ax.set(
        xlabel="Chiều rộng (px)",
        ylabel="Thời gian (s)",
        title=sub.scene.iloc[0] + " • trung bình ± SD",
    )
    ax.legend()
save(fig, "runtime")
fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
sub = df.query("method=='mesh' and variant!='timing'")
kind = "real" if (sub.kind == "real").any() else "synthetic"
sub = sub[(sub.kind == kind) & (~sub.scene.isin(["blank", "periodic", "low_overlap"]))]
for ax, key, label in zip(axes, ["ssim", "bow_px"], ["SSIM", "Độ cong RMS (px)"]):
    means = sub.groupby("variant")[key].mean()
    ax.barh(
        means.index,
        means,
        color=["#d47816" if v == "main" else "#2466a8" for v in means.index],
    )
    ax.set(xlabel=label, title="Trung bình • " + kind)
save(fig, "ablation")
