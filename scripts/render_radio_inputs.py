"""Pinned inputs and exclusive outputs for the six offline render/radio operations."""
import argparse
import contextlib
import hashlib
import io
import itertools
import json
import math
import os
from pathlib import Path
import re
import tempfile

from private_io import ROOT, encode, load_json, read_regular
from thermal_bundle import write_bundle
from thermal_figure_inputs import bounded_model
from thermal_layout_inputs import exact, number, point, sequence

RECEIPT = 'render-radio-execution.json'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(value):
    if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('Independent digest required')


def pinned_file(path, expected, maximum):
    pin(expected)
    if not isinstance(path, (str, Path)) or not Path(path).is_absolute():
        raise ValueError('Absolute input path required')
    content = read_regular(Path(path), maximum)
    if digest(content) != expected:
        raise ValueError('Input digest mismatch')
    return content


def contract():
    document = load_json(read_regular(ROOT / 'scripts/render_radio_contracts.json', 256 * 1024))
    return document


def validate_geometry(data):
    architecture = data.get('source/architecture.json')
    if architecture:
        sequence(architecture['rooms'], 128)
        for room in architecture['rooms']:
            sequence(room['polygon'], 256)
            if len(room['polygon']) < 3:
                raise ValueError('Incomplete room polygon')
            for p in room['polygon']:
                point(p, 2)
            point(room['label'], 2)
    design = data.get('data/design.json')
    if design:
        sequence(design['endpoints'], 256)
        names = set()
        for endpoint in design['endpoints']:
            name = endpoint['id']
            if not isinstance(name, str) or not name or name in names:
                raise ValueError('Ambiguous endpoint identity')
            names.add(name)
            for axis in ('x', 'y', 'z'):
                number(endpoint[axis])
    # Bound model rows before passing them to plotting or joins. These operations
    # consume already computed routing grids, never allocate a new spatial grid.
    for name, model in data.items():
        bounded_model(model)
        if not isinstance(model, dict):
            raise ValueError('Expected input document')
        for key in ('grid', 'cables', 'scenarios', 'pairs', 'sensitivity', 'reference',
                    'endpoints', 'height_sensitivity', 'conductor_comparison'):
            if key in model and isinstance(model[key], list) and len(model[key]) > 100_000:
                raise ValueError('Model row limit')


def validate_radios(data, expected):
    exact(expected, ('radio_names', 'endpoint_ids', 'cochannel_pairs', 'overlapping_pairs'))
    radios = data['source/mist-radio-snapshot.json']['access_points']
    endpoints = [e for e in data['data/design.json']['endpoints'] if e['kind'] == 'ap']
    if len(radios) != 5 or len(endpoints) != 5:
        raise ValueError('This analysis requires five radios and five endpoints')
    names = [r['ap_name'] for r in radios]
    ids = [e['id'] for e in endpoints]
    if len(set(names)) != 5 or len(set(ids)) != 5:
        raise ValueError('Ambiguous radio inventory')
    if sorted(names) != sorted(expected['radio_names']) or sorted(ids) != sorted(expected['endpoint_ids']):
        raise ValueError('Approved radio inventory mismatch')
    for left, right in itertools.combinations(endpoints, 2):
        if math.dist([left[k] for k in ('x', 'y', 'z')], [right[k] for k in ('x', 'y', 'z')]) <= 1e-6:
            raise ValueError('Radio endpoints must be distinct')
    for radio in radios:
        if radio['design_endpoint_id'] is not None:
            raise ValueError('Observed and proposed placement must remain distinct')
        for key in ('radio24', 'radio5'):
            record = radio[key]
            if record['enabled'] is not True:
                raise ValueError('This analysis requires all radios enabled')
            number(record['statistics_power_dbm_per_chain'])
            if not -100 <= record['statistics_power_dbm_per_chain'] <= 100:
                raise ValueError('Radio power range')
            channel = record['primary_channel']
            if type(channel) is not int or not 1 <= channel <= (13 if key == 'radio24' else 196):
                raise ValueError('Radio channel range')
            if record['width_mhz'] != (20 if key == 'radio24' else 80):
                raise ValueError('This analysis preserves the 20/80 MHz scenario')
        block = radio['radio5']['bonded_20mhz_channels']
        if (not isinstance(block, list) or len(block) != 4 or len(set(block)) != 4
                or any(type(c) is not int or not 1 <= c <= 196 for c in block)
                or type(radio['radio5']['dfs_label_present']) is not bool):
            raise ValueError('Invalid bonded channel block')
    actual = [[a['ap_name'], b['ap_name']] for a, b in itertools.combinations(sorted(radios, key=lambda r: r['ap_name']), 2)
              if a['radio24']['primary_channel'] == b['radio24']['primary_channel']]
    if actual != expected['cochannel_pairs'] or len(actual) != 2 or len({n for p in actual for n in p}) != 4:
        raise ValueError('Approved cochannel pair structure mismatch')
    if expected['overlapping_pairs'] != {'2.4': actual, '5': []}:
        raise ValueError('Approved interval overlap structure mismatch')


def validate_dfs_assumptions(kind, data, context):
    radios = data['source/mist-radio-snapshot.json']['access_points']
    actual = {r['ap_name']: r['radio5']['dfs_label_present'] for r in radios}
    if kind == 'analyze_mist_placement':
        dfs = [context[f'selector_{i:03}'] for i in (1, 2, 3)]
        non_dfs = [context[f'selector_{i:03}'] for i in (4, 5)]
    else:
        placement = data['data/mist-placement-analysis.json']
        dfs = placement['five_ghz']['dfs_radios']
        non_dfs = placement['five_ghz']['non_dfs_radios']
        schedule = placement['selected_room_schedule']
        if (not isinstance(schedule, list) or len(schedule) != 5
                or {row['ap'] for row in schedule} != set(actual)
                or any(row['dfs_5'] is not actual[row['ap']] for row in schedule)):
            raise ValueError('Placement DFS schedule mismatch')
    if (not isinstance(dfs, list) or not isinstance(non_dfs, list)
            or len(dfs) != 3 or len(non_dfs) != 2
            or set(dfs) != {name for name, enabled in actual.items() if enabled}
            or set(non_dfs) != {name for name, enabled in actual.items() if not enabled}):
        raise ValueError('DFS model assumptions mismatch')


def load_inputs(kind, path, expected_pin, approval_path, approval_pin):
    rules = contract()
    if kind not in rules['commands']:
        raise ValueError('Unknown operation')
    spec = rules['commands'][kind]
    manifest = load_json(pinned_file(path, expected_pin, 64 * 1024))
    exact(manifest, ('schema', 'command', 'inputs', 'context'))
    if manifest['schema'] != 'house-fiber-atlas.render-radio-inputs.v1' or manifest['command'] != kind:
        raise ValueError('Wrong operation manifest')
    exact(manifest['inputs'], spec['inputs'])
    approval = load_json(pinned_file(approval_path, approval_pin, 128 * 1024))
    exact(approval, ('schema', 'command', 'inputs_sha256', 'context_sha256', 'expected'))
    if approval['schema'] != 'house-fiber-atlas.render-radio-approval.v1' or approval['command'] != kind:
        raise ValueError('Wrong approval scope')
    exact(approval['inputs_sha256'], spec['inputs'])
    frozen, hashes, data = {}, {}, {}
    total = 0
    for name in spec['inputs']:
        entry = manifest['inputs'][name]
        exact(entry, ('path', 'sha256'))
        if approval['inputs_sha256'][name] != entry['sha256']:
            raise ValueError('Input not independently approved')
        content = pinned_file(entry['path'], entry['sha256'], 32 * 1024 * 1024)
        total += len(content)
        if total > 64 * 1024 * 1024:
            raise ValueError('Input byte limit')
        frozen[name], hashes[name], data[name] = content, digest(content), load_json(content)
    entry = manifest['context']; exact(entry, ('path', 'sha256'))
    if entry['sha256'] != approval['context_sha256']:
        raise ValueError('Context not independently approved')
    context_document = load_json(pinned_file(entry['path'], entry['sha256'], 128 * 1024))
    exact(context_document, ('schema', 'command', 'values'))
    if context_document['schema'] != 'house-fiber-atlas.render-radio-context.v1' or context_document['command'] != kind:
        raise ValueError('Wrong context scope')
    context = context_document['values']; exact(context, spec['context'])
    for key, expected_type in spec['context'].items():
        value = context[key]
        if expected_type == 'number':
            number(value)
        elif (not isinstance(value, str) or len(value) > 65536 or not value
              or any(ord(c) < 32 and c not in '\n\t' for c in value)):
            raise ValueError('Invalid context text')
    validate_geometry(data)
    if kind in ('analyze_mist_placement', 'build_mist_radio_review'):
        validate_radios(data, approval['expected'])
        validate_dfs_assumptions(kind, data, context)
        if kind == 'build_mist_radio_review':
            # These are data roles, never arbitrary paths or executable producers.
            # A report's assertions must match separately approved frozen bytes.
            attestation = data['data/mist-placement-analysis.json']['source_sha256']
            roles = ('source/mist-radio-snapshot.json', 'data/design.json', 'source/architecture.json')
            exact(attestation, roles)
            for role in roles:
                pin(attestation[role])
                if attestation[role] != hashes[role]:
                    raise ValueError('Placement source attestation mismatch')
    else:
        exact(approval['expected'], ())
    return frozen, context, approval['expected'], hashes, spec


def source_snapshot(kind):
    names = (kind + '.py', 'render_radio_inputs.py', 'render_radio_contracts.json',
             'private_io.py', 'thermal_bundle.py', 'thermal_figure_inputs.py', 'thermal_layout_inputs.py')
    return {name: read_regular(ROOT / 'scripts' / name, 1024 * 1024) for name in names}


def stage(root, name, content):
    path = root / name
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(content)


def execute(kind, build, path, expected_pin, approval_path, approval_pin, output):
    if not __debug__:
        raise ValueError('Numerical assertions must remain enabled')
    frozen, context, expected, hashes, spec = load_inputs(kind, path, expected_pin, approval_path, approval_pin)
    sources = source_snapshot(kind)
    with tempfile.TemporaryDirectory(prefix='atlas-render-radio-') as temporary:
        root = Path(temporary).resolve()
        for name, content in frozen.items():
            stage(root, name, content)
        for name, content in sources.items():
            stage(root, 'scripts/' + name, content)
        for name in spec['outputs']:
            (root / name).parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        previous = os.environ.get('MPLCONFIGDIR')
        os.environ['MPLCONFIGDIR'] = str(root / 'plot-cache')
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                build(root, context, expected)
        finally:
            if previous is None:
                os.environ.pop('MPLCONFIGDIR', None)
            else:
                os.environ['MPLCONFIGDIR'] = previous
        files = {name: read_regular(root / name, 16 * 1024 * 1024) for name in spec['outputs']}
    if source_snapshot(kind) != sources:
        raise ValueError('Source changed during execution')
    receipt = {'schema': 'house-fiber-atlas.render-radio-execution.v1', 'command': kind,
               'inputs_sha256': expected_pin, 'approval_sha256': approval_pin, 'role_sha256': hashes,
               'source_sha256': {name: digest(content) for name, content in sources.items()},
               'output_sha256': {name: digest(content) for name, content in files.items()},
               'scope': 'Fresh offline output for explicit approved inputs; no live network, installation or historical pipeline qualification.'}
    write_bundle(output, {**files, RECEIPT: encode(receipt)}, (*spec['outputs'], RECEIPT))
    return receipt


def run(kind, build):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--approval', type=Path, required=True)
    parser.add_argument('--approval-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = execute(kind, build, args.inputs, args.inputs_sha256,
                         args.approval, args.approval_sha256, args.output)
    except (OSError, ValueError, TypeError, LookupError, OverflowError, RecursionError, AssertionError, StopIteration):
        parser.exit(1, 'Render/radio operation failed: check private inputs, independent approval and new output directory.\n')
    print(json.dumps({'output_count': len(result['output_sha256'])}))
