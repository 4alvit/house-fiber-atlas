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
if __package__:
    from .private_io import encode, load_json, read_regular, write_outputs
else:
    from private_io import encode, load_json, read_regular, write_outputs

ROOT = Path(__file__).resolve().parents[1]
MAX_MODEL_BYTES = 64 * 1024 * 1024
MAX_CONFIG_BYTES = 1024 * 1024
MAX_PLAN_BYTES = 32 * 1024 * 1024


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
    write_outputs(output, outputs)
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
