"""Import operator-selected geometry into a new private output directory.

This selects architecture fields; it does not anonymize a floorplan. No source
repository, calibration outline, room names, or plan image is selected implicitly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import stat

ROOT = Path(__file__).resolve().parents[1]
MAX_MODEL_BYTES = 64 * 1024 * 1024
MAX_CONFIG_BYTES = 1024 * 1024
MAX_PLAN_BYTES = 32 * 1024 * 1024


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def open_directory(path):
    """Open each path component without following symlinks."""
    path = Path(os.path.abspath(path))
    if os.open not in os.supports_dir_fd or not hasattr(os, "O_NOFOLLOW"):
        raise ValueError("Geometry import requires non-following directory file descriptors")
    fd = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in path.parts[1:]:
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def read_regular(path, limit):
    """Read a bounded immutable snapshot through non-symlink path components."""
    path = Path(os.path.abspath(path))
    parent = open_directory(path.parent)
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        try:
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
                raise ValueError("Input must be a bounded regular file")
            with os.fdopen(fd, "rb", closefd=False) as handle:
                content = handle.read(limit + 1)
            after = os.fstat(fd)
            if len(content) > limit or (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
                    after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                raise ValueError("Input changed or exceeded its size limit")
            return content
        finally:
            os.close(fd)
    finally:
        os.close(parent)


def load_json(data):
    def reject_constant(value):
        raise ValueError(f"Nonfinite JSON number: {value}")
    return json.loads(data, object_pairs_hook=_pairs, parse_constant=reject_constant)


def finite(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("Coordinates must be finite numbers")
    return value


def point(value):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError("Expected a two-coordinate point")
    return [finite(v) for v in value]


def anchors(values):
    if not isinstance(values, list) or not 2 <= len(values) <= 1000:
        raise ValueError("Expected 2–1000 calibration anchors")
    result = [point(v) for v in values]
    if any(b[0] <= a[0] or b[1] <= a[1] for a, b in zip(result, result[1:])):
        raise ValueError("Calibration anchors must increase strictly on both axes")
    return result


def interp(value, axis):
    a, b = axis[:2]
    for a, b in zip(axis, axis[1:]):
        if value <= b[0]:
            break
    return a[1] + (value - a[0]) * (b[1] - a[1]) / (b[0] - a[0])


def extract(model, config):
    expected = {"schema", "room_names", "outline_px", "frame", "ceiling_m",
                "attic_footprint_status", "provenance"}
    if not isinstance(config, dict) or set(config) != expected or config["schema"] != "atlas.geometry-import.v1":
        raise ValueError("Unsupported or ambiguous geometry-import configuration")
    calibration = model["calibration"]
    ax, az = anchors(calibration["x_anchors"]), anchors(calibration["z_anchors"])

    def xy(value):
        x, z = point(value)
        return [interp(x, ax), interp(z, az)]

    rooms = model["rooms"]
    if not isinstance(rooms, list) or not 1 <= len(rooms) <= 1000:
        raise ValueError("Expected 1–1000 rooms")
    ids = [room["id"] for room in rooms]
    names = config["room_names"]
    if len(set(ids)) != len(ids) or set(names) != set(ids) or not all(isinstance(v, str) and v for v in names.values()):
        raise ValueError("Provide one explicit room name for each unique room ID")
    result_rooms = []
    for room in rooms:
        polygon = room["polygon"]
        if not isinstance(polygon, list) or not 3 <= len(polygon) <= 1000:
            raise ValueError("Expected a bounded room polygon")
        result_rooms.append({"id": room["id"], "name": names[room["id"]],
                             "polygon": [xy(v) for v in polygon], "label": xy(room["label"])})
    outline = config["outline_px"]
    if not isinstance(outline, list) or not 3 <= len(outline) <= 1000:
        raise ValueError("Expected a bounded explicit exterior outline")
    ceiling = finite(config["ceiling_m"])
    if ceiling <= 0:
        raise ValueError("Ceiling height must be positive")
    openings = model["openings"]
    if not isinstance(openings, list) or len(openings) > 1000:
        raise ValueError("Too many openings")
    result_openings = []
    for opening in openings:
        rect = opening["rect"]
        if not isinstance(rect, list) or len(rect) != 4:
            raise ValueError("Opening rectangles need four coordinates")
        result_openings.append({**opening, "rect_m": xy(rect[:2]) + xy(rect[2:])})
    if not isinstance(config["provenance"], dict):
        raise ValueError("Provenance must be an explicit object")
    return {"frame": config["frame"], "ceiling_m": ceiling, "rooms": result_rooms,
            "openings": result_openings, "attic_footprint": [xy(v) for v in outline],
            "attic_footprint_status": config["attic_footprint_status"],
            "yard": model["site_context"]["yard"], "calibration": calibration}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def import_geometry(model_path, config_path, output, plan_path=None):
    model_bytes = read_regular(model_path, MAX_MODEL_BYTES)
    config_bytes = read_regular(config_path, MAX_CONFIG_BYTES)
    model, config = load_json(model_bytes), load_json(config_bytes)
    snapshot = extract(model, config)
    provenance = dict(config["provenance"])
    model_sha = hashlib.sha256(model_bytes).hexdigest()
    if "source_model_sha256" in provenance and provenance["source_model_sha256"] != model_sha:
        raise ValueError("Selected model does not match the explicit provenance hash")
    provenance["source_model_sha256"] = model_sha
    outputs = {"architecture.json": encode(snapshot), "provenance.json": encode(provenance)}
    if plan_path is not None:
        outputs["source-plan.png"] = read_regular(plan_path, MAX_PLAN_BYTES)
    receipt = {"schema": "atlas.geometry-import-receipt.v1", "private_geometry": True,
               "model_sha256": model_sha, "config_sha256": hashlib.sha256(config_bytes).hexdigest(),
               "outputs": {name: hashlib.sha256(data).hexdigest() for name, data in outputs.items()}}
    outputs["import-receipt.json"] = encode(receipt)
    output = Path(os.path.abspath(output))
    if output == ROOT or ROOT in output.parents:
        raise ValueError("Geometry output must stay outside the source checkout")
    parent_fd = open_directory(output.parent)
    try:
        # Exclusive creation preserves every existing output, including empty folders.
        os.mkdir(output.name, mode=0o700, dir_fd=parent_fd)
        output_fd = os.open(output.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=parent_fd)
        identity = os.fstat(output_fd)
        created = []
        try:
            for name, data in outputs.items():
                fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=output_fd)
                created.append(name)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(data)
        except BaseException:
            for name in created:
                os.unlink(name, dir_fd=output_fd)
            current = os.stat(output.name, dir_fd=parent_fd, follow_symlinks=False)
            if (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino):
                os.rmdir(output.name, dir_fd=parent_fd)
            raise
        finally:
            os.close(output_fd)
    finally:
        os.close(parent_fd)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--plan-image", type=Path, help="Explicit optional private PNG copy")
    args = parser.parse_args()
    receipt = import_geometry(args.model, args.config, args.output, args.plan_image)
    print(json.dumps({"status": "imported", "files": sorted(receipt["outputs"]),
                      "private_geometry": True}))


if __name__ == "__main__":
    main()
