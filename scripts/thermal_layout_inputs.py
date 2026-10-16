"""Pinned snapshots for the existing two-branch conceptual routing calculation."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile

from private_io import ROOT, encode, load_json, read_regular
from thermal_bundle import write_bundle

ROLES = ('architecture', 'design', 'placement', 'inventory', 'context')
OUTPUTS = ('data/thermal-layout.json', 'exports/thermal-route-vertices.csv',
           'thermal-figures/24-thermal-routing.svg', 'thermal-figures/24-thermal-routing.png')
RECEIPT = 'thermal-layout-execution.json'
SOURCES = ('render_thermal_layout.py', 'thermal_layout_inputs.py', 'thermal_bundle.py', 'private_io.py')
CONTEXT_KEYS = {'schema', 'manifold', 'loop_a', 'loop_b', 'heater', 'attic_y', 'service_height',
                'dining_room', 'living_room', 'passage', 'clock', 'clock_source', 'lower_label_rooms',
                'xlim', 'ylim', 'heater_point_source', 'winter_freeze_context', 'frame',
                'partition_basis', 'manifold_note', 'source_labels',
                'common_route_mode', 'partition_route_description', 'inlet_mixing_description', 'partition_label', 'partition_cavity_description', 'inlet_mixing_label', 'source_reference', 'heater_inlet_label', 'heater_inlet_detail', 'relief_device_description'}


def exact(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('Invalid input structure')


def text(value):
    if (not isinstance(value, str) or not value.strip() or len(value) > 4096
            or any(ord(c) < 32 and c not in '\n\t' for c in value)):
        raise ValueError('Invalid input text')


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > 1_000_000:
        raise ValueError('Invalid coordinate')


def point(value, size):
    if not isinstance(value, list) or len(value) != size:
        raise ValueError('Invalid point')
    for item in value:
        number(item)


def sequence(value, maximum=1000):
    if not isinstance(value, list) or not value or len(value) > maximum:
        raise ValueError('Invalid bounded sequence')


def identified(value):
    sequence(value)
    result = {}
    for item in value:
        if not isinstance(item, dict):
            raise ValueError('Invalid identified item')
        text(item['id'])
        if item['id'] in result:
            raise ValueError('Duplicate identity')
        result[item['id']] = item
    return result


def bounded_tree(value):
    pending = [(value, 0)]
    count = 0
    while pending:
        node, depth = pending.pop()
        count += 1
        if count > 200_000 or depth > 32:
            raise ValueError('Input expansion limit')
        if isinstance(node, dict):
            pending.extend((x, depth + 1) for pair in node.items() for x in pair)
        elif isinstance(node, list):
            pending.extend((x, depth + 1) for x in node)
        elif isinstance(node, str):
            if len(node) > 65536 or '\x00' in node:
                raise ValueError('Input text limit')
        elif type(node) in (int, float):
            if not math.isfinite(node):
                raise ValueError('Nonfinite input')


def validate(inputs):
    c = inputs['context']
    exact(c, CONTEXT_KEYS)
    if c['schema'] != 'house-fiber-atlas.thermal-layout-context.v2':
        raise ValueError('Unknown layout context')
    for key in ('manifold', 'heater'):
        point(c[key], 3)
    for key in ('attic_y', 'service_height'):
        number(c[key])
    if c['service_height'] <= 0 or c['attic_y'] != c['manifold'][1]:
        raise ValueError('Inconsistent height assumptions')
    for key in ('loop_a', 'loop_b'):
        loop = c[key]
        sequence(loop, 256)
        for p in loop:
            point(p, 2)
        if loop[0] != loop[-1] or loop[0] != [c['manifold'][0], c['manifold'][2]]:
            raise ValueError('Branch must connect both headers')
        length = sum(math.dist(a, b) for a, b in zip(loop, loop[1:]))
        if abs(length - 50) >= 1e-8 or math.ceil(round(length * 1.10 + 2, 8)) != 57:
            raise ValueError('Existing two 50 m branch model required')
    for key in ('xlim', 'ylim'):
        point(c[key], 2)
        if c[key][0] == c[key][1]:
            raise ValueError('Empty plot limits')
    for key in ('dining_room', 'living_room', 'passage', 'clock', 'clock_source',
                'heater_point_source', 'winter_freeze_context', 'frame', 'partition_basis', 'manifold_note'):
        text(c[key])
    if (not isinstance(c['common_route_mode'], str)
            or not re.fullmatch(r'[a-z][a-z0-9_]{0,127}', c['common_route_mode'])):
        raise ValueError('Invalid route metadata label')
    for key in ('partition_route_description', 'inlet_mixing_description', 'partition_label', 'partition_cavity_description', 'inlet_mixing_label', 'source_reference', 'heater_inlet_label', 'heater_inlet_detail', 'relief_device_description'):
        text(c[key])
    sequence(c['lower_label_rooms'])
    for item in c['lower_label_rooms']:
        text(item)
    exact(c['source_labels'], ROLES[:-1])
    for label in c['source_labels'].values():
        text(label)
    if len(set(c['source_labels'].values())) != 4 or c['clock_source'] != c['source_labels']['inventory']:
        raise ValueError('Ambiguous source labels')
    rooms = identified(inputs['architecture']['rooms'])
    for room in rooms.values():
        text(room['name']); point(room['label'], 2)
        sequence(room['polygon'], 1000)
        if len(room['polygon']) < 3:
            raise ValueError('Invalid room polygon')
        for p in room['polygon']:
            point(p, 2)
    if c['dining_room'] == c['living_room'] or not set(c['lower_label_rooms']) <= set(rooms):
        raise ValueError('Invalid room selectors')
    dining = max(p[1] for p in rooms[c['dining_room']]['polygon'])
    living = min(p[1] for p in rooms[c['living_room']]['polygon'])
    passage = identified(inputs['architecture']['openings'])[c['passage']]
    point(passage['rect_m'], 4)
    if not dining < living or not c['heater'][0] > passage['rect_m'][2]:
        raise ValueError('Candidate partition constraint failed')
    clock = identified(inputs['inventory']['items'])[c['clock']]
    exact(clock['position_m'], ('x', 'y', 'z'))
    for value in clock['position_m'].values():
        number(value)
    text(clock['notes'])
    endpoints = identified(inputs['design']['endpoints'])
    assignment = inputs['placement']['selected']['assignment']
    if not isinstance(assignment, dict) or not assignment or len(assignment) > 1000:
        raise ValueError('Invalid placement inventory')
    for key, value in assignment.items():
        text(key); text(value)
    if len(set(assignment.values())) != len(assignment):
        raise ValueError('Ambiguous placement identity')
    for ap in endpoints.values():
        text(ap['kind'])
        if ap['kind'] == 'ap':
            number(ap['x']); number(ap['z'])
            if ap['id'] not in assignment.values():
                raise ValueError('Missing AP placement')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load_inputs(path, expected):
    if not isinstance(expected, str) or not re.fullmatch('[0-9a-f]{64}', expected):
        raise ValueError('Independent input pin required')
    raw = read_regular(path, 64 * 1024)
    if digest(raw) != expected:
        raise ValueError('Input manifest changed')
    manifest = load_json(raw)
    exact(manifest, ('schema', 'inputs'))
    if manifest['schema'] != 'house-fiber-atlas.thermal-layout-inputs.v1':
        raise ValueError('Unknown input manifest')
    exact(manifest['inputs'], ROLES)
    frozen = {}
    total = 0
    for role in ROLES:
        entry = manifest['inputs'][role]
        exact(entry, ('path', 'sha256'))
        if (not isinstance(entry['path'], str) or not Path(entry['path']).is_absolute()
                or not isinstance(entry['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', entry['sha256'])):
            raise ValueError('Explicit absolute input and digest required')
        content = read_regular(entry['path'], 8 * 1024 * 1024)
        total += len(content)
        if total > 24 * 1024 * 1024 or digest(content) != entry['sha256']:
            raise ValueError('Input changed or exceeded limit')
        frozen[role] = content
    inputs = {role: load_json(content) for role, content in frozen.items()}
    for value in inputs.values():
        bounded_tree(value)
    validate(inputs)
    return inputs, {role: digest(content) for role, content in frozen.items()}


def source_hashes():
    return {name: digest(read_regular(ROOT / 'scripts' / name, 1024 * 1024)) for name in SOURCES}


def execute(build, path, pin, output):
    if not __debug__:
        raise ValueError('Routing assertions must be enabled')
    inputs, hashes = load_inputs(path, pin)
    before = source_hashes()
    previous = os.environ.get('MPLCONFIGDIR')
    with tempfile.TemporaryDirectory(prefix='atlas-plot-') as temporary:
        os.environ['MPLCONFIGDIR'] = temporary
        try:
            files = build(inputs, hashes)
        finally:
            if previous is None:
                os.environ.pop('MPLCONFIGDIR', None)
            else:
                os.environ['MPLCONFIGDIR'] = previous
    if source_hashes() != before:
        raise ValueError('Source changed during rendering')
    receipt = {'schema': 'house-fiber-atlas.thermal-layout-execution.v1', 'inputs_sha256': pin,
               'role_sha256': hashes, 'source_sha256': before,
               'output_sha256': {k: digest(v) for k, v in files.items()},
               'scope': 'Fresh conceptual rendering, not a historical attestation or field approval.'}
    write_bundle(output, {**files, RECEIPT: encode(receipt)}, (*OUTPUTS, RECEIPT))
    return receipt


def run(build):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        receipt = execute(build, args.inputs, args.inputs_sha256, args.output)
    except (OSError, ValueError, TypeError, LookupError, OverflowError, RecursionError, AssertionError):
        parser.exit(1, 'Layout rendering failed: check private inputs, approved pin and new output directory.\n')
    print(json.dumps({'output_count': len(receipt['output_sha256'])}))
