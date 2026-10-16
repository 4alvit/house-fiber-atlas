"""Explicit private context and outputs for the fixed offline thermal scenarios."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re

try:
    from .private_io import encode, load_json, read_regular, write_outputs
except ImportError:
    from private_io import encode, load_json, read_regular, write_outputs

ROOT = Path(__file__).resolve().parents[1]
MAX_CONTEXT_BYTES = 64 * 1024
SOURCES = tuple('scripts/' + name for name in (
    'analyze_attic_hydronics.py', 'analyze_hydronic_constructability.py',
    'analyze_direct_preheat.py', 'analyze_preheat_improvements.py',
    'analyze_parallel_preheat.py', 'numerical/hydronics.py',
    'thermal_inputs.py', 'private_io.py'))
TEXT = 'text'
SCHEMA = {
    'schema': 'schema',
    'attic': {
        'known': {
            'attic_can_exceed_c': (-100, 150), 'source': TEXT,
            'hpwh_purchase_family': TEXT, 'hpwh_exact_model': TEXT,
            'purchase_evidence': TEXT, 'hydroboost_cold_branch': TEXT,
            'hpwh_planned_location': TEXT, 'winter_freezing': TEXT,
            'solar_daily_energy_reported_kwh': (0, 1_000_000),
            'battery_capacity_reported_kwh': (0, 1_000_000),
        },
        'freeze_note': TEXT,
    },
    'constructability': {'user_priority': TEXT},
    'direct': {
        'status': TEXT, 'geometry_note': TEXT, 'hygiene': TEXT,
        'turnover_open_item': TEXT,
        'owner_water_use_context': {
            'existing_house_pipe_length_m_approx': (0, 1_000_000),
            'normal_use': TEXT, 'basis': TEXT,
            'measured_preheater_branch_l_per_day': 'optional-volume',
            'interpretation': TEXT, 'remaining_temperature_difference': TEXT,
        },
    },
}


def validate(value, schema=SCHEMA):
    """Fixed shape; no user-controlled scenario grids, time steps or expansion."""
    if isinstance(schema, dict):
        if not isinstance(value, dict) or set(value) != set(schema):
            raise ValueError('Invalid context structure')
        for key, child in schema.items():
            validate(value[key], child)
    elif schema == TEXT:
        if (not isinstance(value, str) or not value.strip() or len(value) > 4096
                or any(ord(c) < 32 and c not in '\n\t' for c in value)):
            raise ValueError('Invalid context text')
    elif schema == 'schema':
        if value != 'house-fiber-atlas.thermal-context.v1':
            raise ValueError('Unsupported context schema')
    elif schema == 'optional-volume':
        if value is not None:
            validate(value, (0, 1_000_000))
    elif (type(value) not in (int, float) or not math.isfinite(value)
          or not schema[0] <= value <= schema[1]):
        raise ValueError('Invalid context quantity')


def load_context(path, expected_sha256):
    if not isinstance(expected_sha256, str) or not re.fullmatch('[0-9a-f]{64}', expected_sha256):
        raise ValueError('Expected independent SHA256')
    raw = read_regular(path, MAX_CONTEXT_BYTES)
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected_sha256:
        raise ValueError('Context digest mismatch')
    context = load_json(raw)
    validate(context)
    return context, digest


def csv_bytes(rows):
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def source_hashes():
    return {name: hashlib.sha256(read_regular(ROOT / name, 1024 * 1024)).hexdigest()
            for name in SOURCES}


def analyze(build, driver, context_path, context_sha256, output):
    if not __debug__:
        raise ValueError('Numerical assertions must be enabled')
    context, digest = load_context(context_path, context_sha256)
    before = source_hashes()
    name, report, tables = build(context)
    if source_hashes() != before:
        raise ValueError('Analysis source changed during execution')
    # Existing source hashes refer to this execution. The context no longer
    # comes from a repository-local constraints file.
    report['context_sha256'] = digest
    files = {name: (json.dumps(report, indent=2, allow_nan=False) + '\n').encode(), **tables}
    receipt = {
        'schema': 'house-fiber-atlas.thermal-execution.v1',
        'driver': Path(driver).name,
        'context_sha256': digest,
        'source_sha256': before,
        'output_sha256': {key: hashlib.sha256(data).hexdigest() for key, data in files.items()},
        'scope': 'Fixed synthetic reference scenarios with explicit private narrative context; not a historical attestation or field validation.',
    }
    write_outputs(output, {**files, 'thermal-execution.json': encode(receipt)})
    return receipt


def run(build, driver):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--context', type=Path, required=True)
    parser.add_argument('--context-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        receipt = analyze(build, driver, args.context, args.context_sha256, args.output)
    except (OSError, ValueError, TypeError, LookupError, OverflowError, RecursionError, AssertionError):
        parser.exit(1, 'Thermal analysis failed: check the private context, approved digest, source and new output directory.\n')
    print(json.dumps({'output_count': len(receipt['output_sha256'])}))
