"""Run one scene through the Task 01 C++ executable and collect its own diagnostics."""

import argparse
import fcntl
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

import cv2

PACKAGE = Path(__file__).resolve().parents[1]
OFFICIAL = PACKAGE.parent / "data/raw/official"
# Match Parameter.cpp, including its concatenated ".PNG" ".pbm" literals.
SUFFIXES = set(".bmp .dib .jpeg .jpg .jpe .JPG .jp2 .png .PNG.pbm .pgm .ppm .sr .ras .tiff .tif".split())
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"


def prepare_inputs(scene, runtime):
    folder = OFFICIAL / "Dataset" / scene
    graph = folder / f"{scene}-STITCH-GRAPH.txt"
    fields = {}
    for line in graph.read_text().splitlines():
        match = re.fullmatch(r"\s*\{\s*([^|\s]+)\s*\|\s*([^|\s]+)\s*(?:\|[^}]*)?\}\s*", line)
        if not match or match[1] in fields:
            raise ValueError(f"Invalid or duplicate graph entry: {line!r}")
        fields[match[1]] = match[2]
    count = int(fields["images_count"])
    center = int(fields["center_image_index"])
    if count < 2 or not 0 <= center < count or not math.isfinite(float(fields["center_image_rotation_angle"])):
        raise ValueError("Invalid image count, center index or rotation")
    images = [p for p in folder.iterdir() if any(p.name.endswith(s) and len(p.name) > len(s) for s in SUFFIXES)]
    if len(images) != count:
        raise ValueError(f"Graph declares {count} images, found {len(images)}")
    if all(re.fullmatch(r"[0-9]+", p.stem) for p in images):
        images.sort(key=lambda p: (int(p.stem), os.fsencode(p.name)))
        if int(images[-1].stem) >= 2**64:
            raise ValueError("Numeric filename exceeds the C++ sorter's range")
    else:
        images.sort(key=lambda p: os.fsencode(p.name))

    neighbors = [set() for _ in images]
    for key, value in fields.items():
        if key.startswith("matching_graph_image_edges-"):
            origin = int(key.removeprefix("matching_graph_image_edges-"))
            if not 0 <= origin < count or key != f"matching_graph_image_edges-{origin}":
                raise ValueError(f"Invalid edge origin: {key}")
            for edge in value.strip("()").split(","):
                target = int(edge)
                if not 0 <= target < count or target == origin:
                    raise ValueError(f"Invalid graph edge: {origin} -> {target}")
                neighbors[origin].add(target)
                neighbors[target].add(origin)
    seen = {center}
    pending = [center]
    while pending:
        new = neighbors[pending.pop()] - seen
        seen.update(new)
        pending.extend(new)
    if len(seen) != count:
        raise ValueError("Disconnected stitching graph")

    scene_dir = runtime / "input-data" / scene
    scene_dir.mkdir(parents=True)
    (scene_dir / graph.name).symlink_to(graph)
    for image in images:
        pixels = cv2.imread(str(image), cv2.IMREAD_UNCHANGED)
        if pixels is None or pixels.ndim != 3 or pixels.shape[2] not in (3, 4):
            raise ValueError(f"Expected a decodable color image: {image}")
        (scene_dir / image.name).symlink_to(image)
    model = runtime / "model"
    model.mkdir()
    for name in ("deploy.prototxt", "hed_pretrained_bsds.caffemodel"):
        src = OFFICIAL / "Code/model" / name
        if not src.is_file() or not src.stat().st_size:
            raise ValueError(f"Missing HED file: {src}")
        (model / name).symlink_to(src)
    return [p.name for p in images]


def executable(method):
    build = PACKAGE / "build"
    build.mkdir(exist_ok=True)
    binary = build / method / "ges_stitching"
    with (build / ".scene-build.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not binary.is_file():
            if not (PACKAGE / "source").exists():
                subprocess.run([PACKAGE / "scripts/prepare_source.sh"], check=True)
            subprocess.run([PACKAGE / "scripts/build.sh", "0" if method == "gsp" else "1"], check=True)
    return binary


def metrics(log):
    def read(pattern, cast=float, group=1):
        match = re.search(pattern, log, re.MULTILINE)
        return cast(match[group]) if match else None

    shape = r"^A = \[(\d+), (\d+)\]$"
    residual = rf"^\[W_Residual\]\n(?:Image index:[^\n]*\n)*({NUMBER})[ \t]+({NUMBER})[ \t]*$"
    return {
        "input_images": read(r"^images_count = (\d+)$", int),
        "geometric_samples": read(r"^Sample num:(\d+)$", int),
        "matrix_rows": read(shape, int),
        "matrix_columns": read(shape, int, 2),
        "solver_iterations": read(r"^#Iterations:\s+(\d+)$", int),
        "solver_estimated_error": read(rf"^Estimated error: ({NUMBER})$"),
        "solver_runtime_s": read(rf"^\[TIME\] ({NUMBER})s : Solve Ax = b$"),
        "wall_runtime_s": read(rf"^Wall runtime \(s\): ({NUMBER})$"),
        "author_reported_rmse": read(rf"^\[RMSE\]\nRMSE: ({NUMBER})$"),
        "mean_warping_residual": read(residual),
        "author_reported_residual_sd": read(residual, group=2),
    }


def run(method, scene):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", scene) or scene in {"0_results", "1_debugs"}:
        raise ValueError("Expected a single scene directory name")
    dest = PACKAGE / "results" / scene / method
    if dest.exists():
        raise ValueError(f"Output already exists: {dest}. Move it before rerunning.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        runtime = Path(tmp)
        names = prepare_inputs(scene, runtime)
        binary = executable(method)
        env = dict(os.environ)
        env.setdefault("OMP_NUM_THREADS", "2")
        out = runtime / "output"
        out.mkdir()
        log = out / "execution.log"
        with log.open("w") as stream:
            start = time.monotonic()
            result = subprocess.run([binary, scene], cwd=runtime, env=env, stdout=stream, stderr=subprocess.STDOUT)
            elapsed = time.monotonic() - start
        if result.returncode:
            raise ValueError(f"C++ exited with {result.returncode}\n{log.read_text(errors='replace')}")
        text = log.read_text()
        order = re.findall(r"^\[(\d+)\] (.+)$", text, re.MULTILINE)
        if order != [(str(i), name) for i, name in enumerate(names)]:
            raise ValueError("Logged C++ image order differs from validated input order")

        base = runtime / "input-data"
        debug = base / "1_debugs" / f"{scene}-result"
        gsp = method == "gsp"
        tag = "[NISwGSP]" if gsp else "[DPS]"
        suffix = "GSP_" if gsp else "Ours_"
        panorama = base / "0_results" / f"{scene}-result" / f"{scene}-{suffix}.png"
        panorama.rename(out / "panorama.png")
        for overlay in ("Mesh", "Border"):
            image = debug / f"{scene}-{tag}[2D][BLEND_LINEAR][{overlay}].png"
            os.link(image, out / f"{overlay.lower()}.png")
        with log.open("a") as stream:
            print(f"Wall runtime (s): {elapsed:.6f}", file=stream)
            for label in ("RMSE", "W_Residual"):
                report = debug / f"{scene}-{label}-{'[GPS]' if gsp else '[DPS]'}.txt"
                if report.is_file():
                    print(f"[{label}]\n{report.read_text().strip()}", file=stream)
        debug.rename(out / "debug")
        values = metrics(log.read_text())
        (out / "metrics.json").write_text(json.dumps(values, indent=2, allow_nan=False) + "\n")
        out.rename(dest)
    print(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", required=True, choices=("gsp", "ges-gsp"))
    parser.add_argument("--scene", required=True)
    args = parser.parse_args()
    try:
        run(args.method, args.scene)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
