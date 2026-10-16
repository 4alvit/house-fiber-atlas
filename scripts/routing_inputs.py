"""Explicit private inputs and independent approvals for offline routing studies.

No approval is inferred from the candidate manifest. The separately selected
approval binds its exact digest and supplies the original verifier expectations.
"""
import argparse
import contextlib
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import tempfile

from private_io import ROOT, encode, load_json, read_regular
from thermal_bundle import write_bundle

MAX_FILE = 16 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
SOURCES = ('calculate.py', 'calculate_dual.py', 'calculate_dual_balanced.py',
           'deep_route_analysis.py', 'deep_power_analysis.py',
           'calculate_feeder_options.py', 'calculate_decision.py',
           'export_schedules.py', 'verify_dual.py', 'verify_dual_power.py',
           'verify_power.py', 'routing_inputs.py', 'routing_contracts.json',
           'private_io.py', 'thermal_bundle.py', 'calculate_power.py',
           'numerical/dc.py', 'numerical/__init__.py', 'calculate_dual_power.py', 'dual_power_inputs.py')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('Unexpected fields')


def pin(value):
    if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('Independent SHA256 required')


def bounded(value):
    pending, count = [(value, 0)], 0
    while pending:
        value, depth = pending.pop()
        count += 1
        if count > 2_000_000 or depth > 48:
            raise ValueError('Input expansion limit')
        if isinstance(value, dict):
            pending.extend((v, depth + 1) for pair in value.items() for v in pair)
        elif isinstance(value, list):
            if len(value) > 100_000:
                raise ValueError('Input array limit')
            pending.extend((v, depth + 1) for v in value)
        elif type(value) in (int, float):
            if not math.isfinite(value) or abs(value) > 1e12:
                raise ValueError('Finite bounded values required')
        elif isinstance(value, str):
            if len(value) > 65536 or '\x00' in value:
                raise ValueError('Input text limit')
        elif value is not None and type(value) is not bool:
            raise ValueError('Unexpected JSON value')


def check_shape(value, spec):
    if isinstance(spec, dict):
        exact(value, spec)
        for key in spec:
            check_shape(value[key], spec[key])
    elif isinstance(spec, list):
        if not isinstance(value, list) or len(value) != len(spec):
            raise ValueError('Unexpected context inventory')
        for item, rule in zip(value, spec):
            check_shape(item, rule)
    elif spec == 'bool':
        if type(value) is not bool:
            raise ValueError('Boolean required')
    elif spec == 'int':
        if type(value) is not int:
            raise ValueError('Integer required')
    elif spec == 'number':
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError('Finite quantity required')
    elif spec == 'text':
        if not isinstance(value, str):
            raise ValueError('Text required')
    elif spec == 'null':
        if value is not None:
            raise ValueError('Null required')
    else:
        raise ValueError('Invalid context contract')


def contracts():
    return load_json(read_regular(ROOT / 'scripts/routing_contracts.json', 256 * 1024))


def selected(path, expected, limit):
    pin(expected)
    if not Path(path).is_absolute():
        raise ValueError('Absolute private path required')
    raw = read_regular(path, limit)
    if digest(raw) != expected:
        raise ValueError('Selected bytes changed')
    return raw


def limit_members(count):
    if not 0 <= count <= 16:
        raise ValueError('Switch enumeration limit')


def geometry_bounds(data):
    """Resource limits, independent of the operator's expected site counts."""
    for role, value in data.items():
        if not isinstance(value, dict):
            continue
        for key, maximum in (('endpoints', 32), ('candidates', 16), ('pairs', 120),
                             ('attic_footprint', 64),
                             ('rooms', 64), ('openings', 256)):
            if key in value and (not isinstance(value[key], list) or len(value[key]) > maximum):
                raise ValueError('Geometry inventory limit')
        # Enumeration of PoE assignments is exponential in a switch group size.
        plans = value.get('pairs', [])
        if role == 'data/dual-balanced-alternatives.json':
            scenarios = value.get('scenarios')
            if not isinstance(scenarios, list) or len(scenarios) > 120:
                raise ValueError('Geometry scenario inventory limit')
            plans = plans + scenarios
        for plan in plans:
            for switch in plan.get('switches', []):
                if len(switch.get('endpoint_ids', [])) > 16:
                    raise ValueError('Switch enumeration limit')
        dense = value.get('dense_wall_search', {})
        for key in ('fixed_baseline_assignment', 'refined_winners'):
            for candidate in dense.get(key, []):
                assignments = candidate.get('endpoint_assignment', {})
                counts = {}
                for site in assignments.values():
                    counts[site] = counts.get(site, 0) + 1
                for count in counts.values():
                    limit_members(count)
        for group in value.get('groupings', []):
            if sum(len(g.get('endpoint_ids', [])) for g in group.get('groups', [])) > 16:
                raise ValueError('Grouping enumeration limit')


def load_inputs(command, path, expected_pin, approval_path, approval_pin):
    definition = contracts()
    operation = definition['operations'].get(command)
    if operation is None:
        raise ValueError('Unsupported operation')
    manifest_raw = selected(path, expected_pin, 64 * 1024)
    manifest = load_json(manifest_raw)
    exact(manifest, ('schema', 'command', 'files', 'context'))
    if manifest['schema'] != 'house-fiber-atlas.routing-inputs.v1' or manifest['command'] != command:
        raise ValueError('Unsupported input selection')
    exact(manifest['files'], operation['inputs'])
    approval_raw = selected(approval_path, approval_pin, 256 * 1024)
    approval = load_json(approval_raw)
    exact(approval, ('schema', 'command', 'inputs_sha256', 'checks'))
    if (approval['schema'] != 'house-fiber-atlas.routing-approval.v1'
            or approval['command'] != command or approval['inputs_sha256'] != expected_pin):
        raise ValueError('Independent approval does not bind these inputs')
    bounded(approval)
    check_shape(approval['checks'], definition['fields'][command]['expected'])
    frozen, parsed, total = {}, {}, 0
    for name, entry in {**manifest['files'], 'context': manifest['context']}.items():
        exact(entry, ('path', 'sha256'))
        if not isinstance(entry['path'], str):
            raise ValueError('Private input path required')
        raw = selected(entry['path'], entry['sha256'], 256 * 1024 if name == 'context' else MAX_FILE)
        total += len(raw)
        if total > MAX_TOTAL:
            raise ValueError('Input bundle limit')
        frozen[name] = raw
        if name == 'context' or name.endswith('.json'):
            parsed[name] = load_json(raw)
            bounded(parsed[name])
        else:
            raw.decode('utf-8')
    context = parsed.pop('context')
    check_shape(context, definition['fields'][command]['context'])
    geometry_bounds(parsed)
    # Only these data-selected paths are opened by the original algorithms.
    design = parsed.get('data/design.json', {})
    if command == 'calculate' and design['garage']['wall_riser_comparison_reference'] != 'data/snapshots/garage-wall-risers-v4.json':
        raise ValueError('Unapproved snapshot reference')
    if command == 'verify_dual_power':
        for name in ('data/dual-power-results.json', 'data/dual-balanced-power-results.json'):
            for relative in parsed[name]['input_sha256']:
                if not isinstance(relative, str) or 'data/' + relative not in frozen or '/' in relative or '\\' in relative:
                    raise ValueError('Unapproved verification reference')
    checks = approval['checks']
    if 'endpoint_count' in checks:
        actual = design.get('endpoints')
        if actual is None:
            actual = parsed.get('data/dual-results.json', {}).get('endpoints')
        if actual is not None and (type(checks['endpoint_count']) is not int or len(actual) != checks['endpoint_count']):
            raise ValueError('Independent endpoint inventory mismatch')
    if 'candidate_count' in checks:
        candidates = (parsed.get('data/results.json', {}).get('summary') if command == 'verify_power'
                      else parsed.get('data/dual-design.json', {}).get('candidates'))
        if candidates is None or len(candidates) != checks['candidate_count']:
            raise ValueError('Independent candidate inventory mismatch')
    if command == 'calculate':
        if any(type(context[k]) is not int or not 2 <= context[k] <= 512 for k in ('grid_x_stop', 'grid_z_stop')):
            raise ValueError('Grid extent limit')
        if not 0.01 <= context['grid_step_m'] <= 10:
            raise ValueError('Grid resolution limit')
    return frozen, context, checks, operation


def source_snapshot():
    return {name: read_regular(ROOT / 'scripts' / name, 1024 * 1024) for name in SOURCES}


def limit_samples(count):
    if not 0 < count <= 2048:
        raise ValueError('Spatial search sample limit')


def execute(command, build, path, inputs_pin, approval_path, approval_pin, output):
    if not __debug__:
        raise ValueError('Numerical assertions must remain enabled')
    sources = source_snapshot()
    frozen, context, checks, operation = load_inputs(command, path, inputs_pin, approval_path, approval_pin)
    with tempfile.TemporaryDirectory(prefix='atlas-routing-') as temporary:
        root = Path(temporary).resolve()
        for directory in ('data', 'data/snapshots', 'exports', 'source', 'research', 'scripts'):
            (root / directory).mkdir(mode=0o700, exist_ok=True)
        staged = {name: raw for name, raw in frozen.items() if name != 'context'}
        staged.update({'scripts/' + name: raw for name, raw in sources.items()})
        for name, raw in staged.items():
            (root / name).parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with os.fdopen(os.open(root / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), 'wb') as stream:
                stream.write(raw)
        # Legacy progress can contain private coordinates and narratives.
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            build(root, context, checks)
        files = {name: read_regular(root / name, MAX_FILE) for name in operation['outputs']}
        for name, raw in staged.items():
            if name not in operation['outputs'] and read_regular(root / name, MAX_FILE) != raw:
                raise ValueError('Immutable source input changed')
    if source_snapshot() != sources:
        raise ValueError('Executable source changed')
    receipt = {'schema': 'house-fiber-atlas.routing-execution.v1', 'command': command,
               'inputs_sha256': inputs_pin, 'approval_sha256': approval_pin,
               'file_sha256': {name: digest(raw) for name, raw in frozen.items()},
               'source_sha256': {name: digest(raw) for name, raw in sources.items()},
               'output_sha256': {name: digest(raw) for name, raw in files.items()},
               'scope': 'Fresh isolated offline operation. Historical narrative and source data are retained inputs; this is not end-to-end pipeline, installation or live-system approval.'}
    name = 'routing-execution.json'
    write_bundle(output, {**files, name: encode(receipt)}, (*operation['outputs'], name))
    return receipt


def run(command, build):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--approval', type=Path, required=True)
    parser.add_argument('--approval-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = execute(command, build, args.inputs, args.inputs_sha256,
                         args.approval, args.approval_sha256, args.output)
    except Exception:
        parser.exit(1, 'Routing study failed: check private inputs, independent approval and new output directory.\n')
    print(json.dumps({'output_count': len(result['output_sha256'])}))
