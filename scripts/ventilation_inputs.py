"""Pinned private inputs and exclusive outputs for the fixed ventilation studies."""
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

ROLES = {
    'architecture': 'source/architecture.json',
    'ventilator': 'source/room-ventilator.json',
    'design': 'data/design.json',
    'furniture': 'inputs/furniture.json',
    'study': 'research/room-ventilation-design.md',
    'research': 'research/ventilation-heat-recovery.md',
    'model': 'data/ventilation-heat-recovery.json',
    'sensible': 'exports/ventilation-sensible-heat.csv',
    'pressure': 'exports/ventilation-room-pressure.csv',
    'flow': 'exports/ventilation-room-flow.csv',
    'transfer': 'exports/ventilation-room-transfer.csv',
}
COMMANDS = {
    'analysis': (('architecture', 'ventilator'), (
        'data/ventilation-heat-recovery.json', 'exports/ventilation-sensible-heat.csv',
        'exports/ventilation-room-pressure.csv', 'exports/ventilation-room-flow.csv',
        'exports/ventilation-room-transfer.csv')),
    'layout': (('architecture', 'design', 'furniture', 'study'), (
        'data/room-ventilation-layout.json', 'exports/room-ventilation-routes.csv',
        'thermal-figures/27-room-ventilation-layout.svg', 'thermal-figures/27-room-ventilation-layout.png')),
    'circuits': (('model',), ('thermal-figures/28-independent-air-circuits.svg',
                            'thermal-figures/28-independent-air-circuits.png')),
    'verification': (('model', 'architecture', 'ventilator', 'study', 'research',
                      'sensible', 'pressure', 'flow', 'transfer'), ('exports/ventilation-verification.json',)),
}
SOURCES = ('analyze_ventilation.py', 'render_room_ventilation_layout.py',
           'render_air_circuits.py', 'verify_ventilation.py', 'ventilation_inputs.py',
           'private_io.py', 'thermal_bundle.py')
CONTEXT_SCHEMA = {'schema': 'text',
 'analysis': {'options': [{'id': 'text',
                           'name': 'text',
                           'status': 'text',
                           'air_path': ['text', 'text', 'text'],
                           'intentional_house_attic_air_transfer': 'boolean',
                           'notes': 'text'},
                          {'id': 'text',
                           'name': 'text',
                           'status': 'text',
                           'air_path': ['text', 'text', 'text', 'text', 'text'],
                           'intentional_house_attic_air_transfer': 'boolean',
                           'intentional_net_attic_exhaust': 'boolean',
                           'notes': 'text'},
                          {'id': 'text',
                           'name': 'text',
                           'status': 'text',
                           'air_path': ['text', 'text', 'text', 'text'],
                           'intentional_house_attic_air_transfer': 'boolean',
                           'intentional_net_attic_exhaust': 'boolean',
                           'notes': 'text'},
                          {'id': 'text',
                           'name': 'text',
                           'status': 'text',
                           'air_path': [],
                           'intentional_house_attic_air_transfer': 'boolean',
                           'notes': 'text'},
                          {'id': 'text',
                           'name': 'text',
                           'status': 'text',
                           'intentional_house_attic_air_transfer': 'boolean',
                           'notes': 'text'}],
              'water_heater_model_anchor_xz_m': ['number', 'number'],
              'lower_floor_y_m': 'number',
              'anchor_status': 'text',
              'clock_reference': {'source': 'text',
                                  'object_id': 'text',
                                  'position_xyz_m': ['number', 'number', 'number'],
                                  'status': 'text',
                                  'assumed_water_heater_offset_xz_m': ['number', 'number']},
              'winter_context': 'text',
              'route_status': 'text',
              'model_status': 'text',
              'ventilator_status': 'text',
              'ventilator_proposed_supply_rooms': ['text', 'text', 'text', 'text'],
              'ventilator_proposed_supply_room_ids': ['text', 'text', 'text', 'text'],
              'recommended_sequence': ['text', 'text', 'text', 'text', 'text']},
 'layout': {'heights': ['number', 'number'],
            'service': ['number', 'number', 'number'],
            'furniture_ids': ['text', 'text', 'text', 'text', 'text'],
            'proposals': [['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text'],
                          ['text', 'text', 'text', 'number', 'number', 'text', 'text']],
            'options': [['text',
                         'text',
                         ['text', 'text', 'text', 'text', 'text', 'text', 'text', 'text'],
                         'text'],
                        ['text', 'text', ['text', 'text', 'text', 'text', 'text'], 'text']],
            'source_labels': ['text', 'text', 'text', 'text'],
            'frame': 'text',
            'method': 'text',
            'limitations': ['text',
                            'text',
                            'text',
                            'text',
                            'text',
                            'text',
                            'text',
                            'text',
                            'text',
                            'text'],
            'service_status': 'text',
            'ceiling_description': 'text',
            'route_note': 'text',
            'footer_note': 'text',
            'target_rooms': ['text', 'text', 'text', 'text'],
            'terminal_label_offsets': {'S1': ['number', 'number'],
                                       'R1': ['number', 'number'],
                                       'S2': ['number', 'number'],
                                       'R2': ['number', 'number'],
                                       'S3': ['number', 'number'],
                                       'R3': ['number', 'number'],
                                       'S4': ['number', 'number'],
                                       'R4': ['number', 'number'],
                                       'RC': ['number', 'number']},
            'room_names': {'B1': 'text', 'B2': 'text', 'B3': 'text', 'L': 'text', 'D': 'text'},
            'skip_rooms': ['text', 'text'],
            'room_label_positions': {'B1': ['number', 'number'],
                                     'B2': ['number', 'number'],
                                     'B3': ['number', 'number'],
                                     'L': ['number', 'number']},
            'xlim': ['number', 'number'],
            'ylim': ['number', 'number'],
            'xticks': ['number', 'number', 'number', 'number', 'number'],
            'yticks': ['number',
                       'number',
                       'number',
                       'number',
                       'number',
                       'number',
                       'number',
                       'number',
                       'number',
                       'number',
                       'number']},
 'circuits': {'placement_caption': 'text',
              'intro_caption': 'text',
              'air_recovery_title': 'text',
              'air_recovery_caption': 'text',
              'room_ventilation_caption': 'text'}}
EXPECTED_SCHEMA = {'schema': 'text', 'analysis': {'footprint_m2': 'number',
    'anchor_xz_m': ['number', 'number'], 'clock_position_xyz_m': ['number', 'number', 'number']},
    'layout': {'service_xyz': ['number', 'number', 'number'],
        'terminals': [{'id': 'text', 'room': 'text', 'function': 'text',
                       'xyz': ['number', 'number', 'number']}] * 9,
        'option_lengths_m': ['number', 'number']}}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('Invalid input fields')


def shape(value, schema):
    if isinstance(schema, dict):
        exact(value, schema)
        for key, child in schema.items():
            shape(value[key], child)
    elif isinstance(schema, list):
        if not isinstance(value, list) or len(value) != len(schema):
            raise ValueError('Invalid fixed scenario shape')
        for item, child in zip(value, schema):
            shape(item, child)
    elif schema == 'number':
        if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > 1_000_000:
            raise ValueError('Invalid finite quantity')
    elif schema == 'text':
        if (not isinstance(value, str) or not value.strip() or len(value) > 4096
                or any(ord(c) < 32 and c not in '\n\t' for c in value)):
            raise ValueError('Invalid input text')
    elif schema == 'boolean':
        if type(value) is not bool:
            raise ValueError('Invalid Boolean')
    elif schema == 'null':
        if value is not None:
            raise ValueError('Expected unknown field')
    else:
        raise ValueError('Invalid schema')


def bounded(value, maximum=200_000):
    pending = [(value, 0)]
    count = 0
    while pending:
        node, depth = pending.pop()
        count += 1
        if count > maximum or depth > 32:
            raise ValueError('Input expansion limit')
        if isinstance(node, dict):
            pending.extend((part, depth + 1) for pair in node.items() for part in pair)
        elif isinstance(node, list):
            pending.extend((part, depth + 1) for part in node)
        elif isinstance(node, str):
            if len(node) > 65536 or '\x00' in node:
                raise ValueError('Input text limit')
        elif type(node) in (int, float) and not math.isfinite(node):
            raise ValueError('Nonfinite input')


def validate(kind, data, context, expected):
    shape(context, CONTEXT_SCHEMA)
    shape(expected, EXPECTED_SCHEMA)
    if (context['schema'] != 'house-fiber-atlas.ventilation-context.v1'
            or expected['schema'] != 'house-fiber-atlas.ventilation-expected.v1'):
        raise ValueError('Unsupported private context')
    c = context['layout']
    if not 0 < c['heights'][0] < c['heights'][1] <= 1000 or c['service'][1] != c['heights'][1]:
        raise ValueError('Invalid route heights')
    if len(set(c['furniture_ids'])) != 5 or len(set(c['source_labels'])) != 4:
        raise ValueError('Ambiguous input selectors')
    if len(set(c['target_rooms'])) != 4 or context['analysis']['ventilator_proposed_supply_room_ids'] != c['target_rooms']:
        raise ValueError('Four-room scenario mismatch')
    proposals = {row[0]: row for row in c['proposals']}
    if len(proposals) != 9 or len([p for p in proposals.values() if p[2] == 'supply']) != 4:
        raise ValueError('Invalid terminal inventory')
    if any(p[2] not in ('supply', 'extract') for p in proposals.values()):
        raise ValueError('Invalid terminal function')
    if set(c['terminal_label_offsets']) != set(proposals):
        raise ValueError('Missing plot terminal label')
    if [len(o[2]) for o in c['options']] != [8, 5]:
        raise ValueError('Fixed comparison inventory changed')
    for option in c['options']:
        if len(set(option[2])) != len(option[2]) or not set(option[2]) <= set(proposals):
            raise ValueError('Invalid option membership')
    for pair in (c['xlim'], c['ylim']):
        if pair[0] == pair[1]:
            raise ValueError('Empty plot limits')
    if 'architecture' in data:
        architecture = data['architecture']
        bounded(architecture)
        points = architecture['attic_footprint']
        if not isinstance(points, list) or not 3 <= len(points) <= 512:
            raise ValueError('Invalid footprint')
        for point in points:
            shape(point, ['number', 'number'])
    if kind == 'layout':
        bounded(data['design'])
        inventory = data['furniture']['inventory']
        if not isinstance(inventory, list) or not 1 <= len(inventory) <= 1000:
            raise ValueError('Furniture inventory limit')
        bounded(inventory)
        chosen = [item for item in inventory if item['id'] in c['furniture_ids']]
        if len(chosen) != 5 or len({item['id'] for item in chosen}) != 5:
            raise ValueError('Missing or ambiguous selected furniture')
        rooms = data['architecture']['rooms']
        if not 1 <= len(rooms) <= 1000 or not 1 <= len(data['design']['endpoints']) <= 1000:
            raise ValueError('Geometry inventory limit')
        for room in rooms:
            if not 3 <= len(room['polygon']) <= 512:
                raise ValueError('Room polygon limit')
        if len({r['id'] for r in rooms}) != len(rooms):
            raise ValueError('Duplicate room')
        for item in chosen:
            for value in item['dimensions_m'].values():
                shape(value, 'number')
                if value <= 0:
                    raise ValueError('Invalid furniture dimensions')
    if 'model' in data:
        bounded(data['model'])
        verify_expected('analysis', data['model'], expected)


def verify_expected(kind, data, expected):
    if kind == 'analysis':
        geometry = data['geometry']
        actual = {'footprint_m2': geometry['traced_footprint_m2'],
                  'anchor_xz_m': geometry['water_heater_model_anchor_xz_m'],
                  'clock_position_xyz_m': geometry['clock_reference']['position_xyz_m']}
    elif kind == 'layout':
        actual = {'service_xyz': data['service_zone']['reference_xyz'],
                  'terminals': [{key: row[key] for key in ('id', 'room', 'function', 'xyz')}
                                for row in data['terminals']],
                  'option_lengths_m': [row['total_branch_geometric_m'] for row in data['options']]}
    else:
        return
    if actual != expected[kind]:
        raise ValueError('Independent expected geometry differs')


def load_inputs(kind, path, pin):
    if not isinstance(pin, str) or not re.fullmatch('[0-9a-f]{64}', pin):
        raise ValueError('Independent input digest required')
    raw = read_regular(path, 64 * 1024)
    if digest(raw) != pin:
        raise ValueError('Input manifest changed')
    manifest = load_json(raw)
    exact(manifest, ('schema', 'command', 'inputs'))
    if manifest['schema'] != 'house-fiber-atlas.ventilation-inputs.v1' or manifest['command'] != kind:
        raise ValueError('Wrong command manifest')
    roles = (*COMMANDS[kind][0], 'context', 'expected')
    exact(manifest['inputs'], roles)
    frozen, data, hashes = {}, {}, {}
    total = 0
    for role in roles:
        entry = manifest['inputs'][role]
        exact(entry, ('path', 'sha256'))
        if (not isinstance(entry['path'], str) or not Path(entry['path']).is_absolute()
                or not isinstance(entry['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', entry['sha256'])):
            raise ValueError('Absolute path and digest required')
        limit = 64 * 1024 * 1024 if role == 'furniture' else 8 * 1024 * 1024
        if role in ('context', 'expected', 'study', 'research'):
            limit = 128 * 1024
        content = read_regular(entry['path'], limit)
        total += len(content)
        if total > 96 * 1024 * 1024 or digest(content) != entry['sha256']:
            raise ValueError('Input changed or exceeded limit')
        frozen[role], hashes[role] = content, digest(content)
        if role not in ('study', 'research', 'sensible', 'pressure', 'flow', 'transfer'):
            data[role] = load_json(content)
    validate(kind, data, data['context'], data['expected'])
    return frozen, data['context'], data['expected'], hashes


def source_snapshot():
    return {name: read_regular(ROOT / 'scripts' / name, 1024 * 1024) for name in SOURCES}


def stage(root, name, content):
    path = root / name
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(content)


def execute(kind, build, path, pin, output):
    if not __debug__:
        raise ValueError('Numerical assertions must remain enabled')
    frozen, context, expected, hashes = load_inputs(kind, path, pin)
    sources = source_snapshot()
    with tempfile.TemporaryDirectory(prefix='atlas-ventilation-') as temporary:
        root = Path(temporary).resolve()
        for role in COMMANDS[kind][0]:
            stage(root, ROLES[role], frozen[role])
        for name, raw in sources.items():
            stage(root, 'scripts/' + name, raw)
        for name in COMMANDS[kind][1]:
            (root / name).parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        previous = os.environ.get('MPLCONFIGDIR')
        os.environ['MPLCONFIGDIR'] = str(root / 'plot-config')
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                build(root, context)
        finally:
            if previous is None:
                os.environ.pop('MPLCONFIGDIR', None)
            else:
                os.environ['MPLCONFIGDIR'] = previous
        files = {name: read_regular(root / name, 16 * 1024 * 1024) for name in COMMANDS[kind][1]}
        if kind in ('analysis', 'layout'):
            verify_expected(kind, load_json(files[COMMANDS[kind][1][0]]), expected)
    if source_snapshot() != sources:
        raise ValueError('Source changed during execution')
    receipt = {'schema': 'house-fiber-atlas.ventilation-execution.v1', 'command': kind,
               'inputs_sha256': pin, 'role_sha256': hashes,
               'source_sha256': {name: digest(raw) for name, raw in sources.items()},
               'output_sha256': {name: digest(raw) for name, raw in files.items()},
               'scope': 'Fresh offline scenario output; no historical attestation, equipment qualification or site approval.'}
    name = 'ventilation-execution.json'
    write_bundle(output, {**files, name: encode(receipt)}, (*COMMANDS[kind][1], name))
    return receipt


def run(kind, build):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = execute(kind, build, args.inputs, args.inputs_sha256, args.output)
    except (OSError, ValueError, TypeError, LookupError, OverflowError, RecursionError, AssertionError):
        parser.exit(1, 'Ventilation study failed: check private inputs, approved pin and new output directory.\n')
    print(json.dumps({'output_count': len(result['output_sha256'])}))
