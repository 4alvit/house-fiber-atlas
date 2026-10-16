"""Assemble a design from explicitly selected private geometry and configuration."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path

if __package__:
    from .extract_source import finite, point as coordinates
    from .private_io import encode, load_json, read_regular, write_outputs
else:
    from extract_source import finite, point as coordinates
    from private_io import encode, load_json, read_regular, write_outputs

MAX_INPUT_BYTES = 8 * 1024 * 1024


def endpoint(identifier, name, room, x, y, z, kind, basis):
    return dict(id=identifier, name=name, room=room, x=x, y=y, z=z,
                kind=kind, anchor=[x, z], basis=basis)


def bounded_list(value, name):
    if not isinstance(value, list) or len(value) > 1000:
        raise ValueError(f"Expected a bounded {name} list")
    return value


def assemble(architecture, config, garage, cameras):
    """Preserve the original centroid/garage/camera assembly without site literals."""
    expected = {"schema", "design", "fixed_endpoints", "centroid_endpoints", "garage", "cameras"}
    if not isinstance(config, dict) or set(config) != expected or config["schema"] != "atlas.design-builder.v1":
        raise ValueError("Unsupported or ambiguous design-builder configuration")
    design = copy.deepcopy(config["design"])
    for name in ("endpoints", "garage", "additional_camera_placements"):
        if name not in design or design[name] is not None:
            raise ValueError("Explicit design template needs empty generated fields")
    rooms = bounded_list(architecture["rooms"], "rooms")
    room_map = {room["id"]: room for room in rooms}
    if len(room_map) != len(rooms):
        raise ValueError("Duplicate room IDs")
    endpoints = copy.deepcopy(bounded_list(config["fixed_endpoints"], "fixed endpoints"))
    for spec in bounded_list(config["centroid_endpoints"], "centroid endpoints"):
        # Load the geometry library only for actual centroid requests.
        from shapely.geometry import Polygon
        room = room_map[spec["room"]]
        polygon = Polygon([coordinates(v) for v in bounded_list(room["polygon"], "polygon")])
        if polygon.is_empty or not polygon.is_valid or polygon.area <= 0:
            raise ValueError("Centroid requires a valid nonempty room polygon")
        digits = spec["round_digits"]
        if type(digits) is not int or not 0 <= digits <= 12:
            raise ValueError("Centroid precision must be 0–12 digits")
        x, z = list(polygon.centroid.coords)[0]
        endpoints.append(endpoint(spec["id"], spec["name_prefix"] + room["name"], spec["room"],
                                  round(x, digits), finite(spec["y"]), round(z, digits),
                                  spec["kind"], spec["basis"]))
    for item in endpoints:
        item["floor"] = "upper"
    garage = copy.deepcopy(garage)
    options = config["garage"]
    replacements = options["risk_replacements"]
    if not isinstance(replacements, dict) or any(not isinstance(k, str) or not k or not isinstance(v, str)
                                                  for k, v in replacements.items()):
        raise ValueError("Explicit risk replacements must contain nonempty text keys")
    risks = []
    for risk in bounded_list(garage["risks"], "garage risks"):
        matches = [value for key, value in replacements.items() if key in risk]
        if len(matches) > 1:
            raise ValueError("Ambiguous risk replacement")
        risks.append(matches[0] if matches else risk)
    garage["risks"] = risks
    selected = [s for s in bounded_list(garage["scenarios"], "garage scenarios")
                if s["id"] == garage["selected_scenario"]]
    if len(selected) != 1:
        raise ValueError("Select exactly one garage scenario")
    selected_endpoints = bounded_list(selected[0]["endpoints"], "garage endpoints")
    specs = options["endpoint_specs"]
    if set(specs) != {item["id"] for item in selected_endpoints}:
        raise ValueError("Explicit garage endpoint names/types must match the selected scenario")
    garage["selected_endpoints"] = selected_endpoints
    design["garage"] = garage
    for item in selected_endpoints:
        x, y, z = item["position_xyz_upper_m"]
        spec = specs[item["id"]]
        result = endpoint(item["id"], spec["name"], options["room"], x, y, z, spec["kind"], item["basis"])
        result.update(floor=options["floor"], routing=options["routing"],
                      garage_lane_entry_xz=item["ceiling_lane_entry_xz_m"],
                      height_above_garage_floor_m=item["height_above_garage_floor_m"],
                      location_status=item["location_status"])
        if "aim_reference" in item:
            result["aim_reference"] = item["aim_reference"]
        endpoints.append(result)
    design["additional_camera_placements"] = copy.deepcopy(cameras)
    for camera in bounded_list(cameras["cameras"], "additional cameras"):
        x, y, z = camera["proposed_xyz_m"]
        result = endpoint(camera["id"], camera["name"], camera["room"], x, y, z, "camera", camera["placement_basis"])
        result.update(floor=config["cameras"]["floor"], power=config["cameras"]["power"],
                      placement_status=config["cameras"]["placement_status"],
                      user_description=camera["user_description"], ambiguities=camera["ambiguities"])
        endpoints.append(result)
    ids = [item["id"] for item in endpoints]
    if any(not isinstance(v, str) or not v for v in ids) or len(set(ids)) != len(ids):
        raise ValueError("Endpoint IDs must be unique nonempty strings")
    for item in endpoints:
        for axis in ("x", "y", "z"):
            finite(item[axis])
        coordinates(item["anchor"])
    design["endpoints"] = endpoints
    return design


def build(architecture_path, config_path, garage_path, cameras_path, output):
    paths = {"architecture": architecture_path, "config": config_path,
             "garage": garage_path, "cameras": cameras_path}
    data = {name: read_regular(path, MAX_INPUT_BYTES) for name, path in paths.items()}
    design = assemble(*(load_json(data[name]) for name in paths))
    rendered = encode(design)
    receipt = {"schema": "atlas.design-build-receipt.v1", "private_design": True,
               "inputs": {name: hashlib.sha256(value).hexdigest() for name, value in data.items()},
               "outputs": {"design.json": hashlib.sha256(rendered).hexdigest()}}
    write_outputs(output, {"design.json": rendered, "design-receipt.json": encode(receipt)})
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("architecture", "config", "garage", "cameras", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    build(args.architecture, args.config, args.garage, args.cameras, args.output)
    print(json.dumps({"status": "assembled", "private_design": True}))


if __name__ == "__main__":
    main()
