"""Explicit pinned inputs for the two offline, fixed two-switch power studies."""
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

SOURCES = ('calculate_dual_power.py', 'calculate_dual_balanced_power.py',
           'dual_power_inputs.py', 'private_io.py', 'thermal_bundle.py')
SUFFIXES = ('feeders', 'groups', 'scenarios', 'energy', 'voltage-windows',
            'camera-limits', 'headroom-bounds')
CONTEXT_KEYS = ('schema', 'source_voltages_v', 'battery_charge_upper_v',
                'battery_operating_range_source', 'total_network_switch_count',
                'protected_battery_branches', 'energy_scope', 'caveat_battery',
                'caveat_switches', 'caveat_links', 'balanced_choices', 'assignment_scope')
LIMITS = {'design': 1024 * 1024, 'geometry': 8 * 1024 * 1024,
          'power': 1024 * 1024, 'context': 64 * 1024, 'expected': 2 * 1024 * 1024}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('Invalid input fields')


def number(value, low, high):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError('Invalid finite quantity')


def text(value, limit=4096):
    if (not isinstance(value, str) or not value.strip() or len(value) > limit
            or any(ord(c) < 32 and c not in '\n\t' for c in value)):
        raise ValueError('Invalid input text')


def bounded(value):
    pending, count = [(value, 0)], 0
    while pending:
        value, depth = pending.pop()
        count += 1
        if count > 200_000 or depth > 32:
            raise ValueError('Input expansion limit')
        if isinstance(value, dict):
            pending.extend((part, depth + 1) for pair in value.items() for part in pair)
        elif isinstance(value, list):
            pending.extend((part, depth + 1) for part in value)
        elif isinstance(value, str):
            if len(value) > 65536 or '\x00' in value:
                raise ValueError('Input text limit')
        elif type(value) in (int, float):
            number(value, -1e12, 1e12)


def output_names(kind):
    if kind not in ('regular', 'balanced'):
        raise ValueError('Unsupported study')
    prefix = 'dual-power' if kind == 'regular' else 'dual-balanced-power'
    return (f'data/{prefix}-results.json', *(f'exports/{prefix}-{s}.csv' for s in SUFFIXES))


def projection(kind, data):
    """Consumed site geometry/scalars checked against a separately pinned expectation."""
    plans = data['geometry']['pairs' if kind == 'regular' else 'scenarios']
    return {'endpoints': [{k: e[k] for k in ('id', 'kind', 'x', 'y', 'z')}
                          for e in data['design']['endpoints']],
            'plans': [{'id': p['id'],
                       'switches': [{'id': s['id'], 'location_id': s.get('candidate_id', s['id']),
                                     'endpoint_ids': s['endpoint_ids']} for s in p['switches']],
                       'feeders': [{k: f.get(k) for k in ('switch_id', 'route_geometric_m',
                                   'one_way_design_m', 'route_xyz')} for f in p['dc_feeders']]}
                      for p in plans],
            'resistance': data['power']['resistance'],
            'battery_minimum_v': data['power']['battery']['minimum_v'],
            'battery_capacity_kwh': data['power']['energy']['battery_capacity_kwh'],
            'pv_daily_kwh': data['power']['energy']['pv_daily_kwh'],
            'context': data['context'],
            'choices': data['geometry'].get('choices', {}) if kind == 'regular'
                       else data['context']['balanced_choices']}


def validate(kind, data):
    for value in data.values():
        bounded(value)
    context = data['context']
    exact(context, CONTEXT_KEYS)
    if context['schema'] != 'house-fiber-atlas.dual-power-context.v1':
        raise ValueError('Unsupported context')
    voltages = context['source_voltages_v']
    if not isinstance(voltages, list) or len(voltages) != 4:
        raise ValueError('Four source-voltage scenarios required')
    for value in voltages:
        number(value, 1, 1000)
    if len(set(voltages)) != 4:
        raise ValueError('Repeated voltage scenario')
    number(context['battery_charge_upper_v'], 1, 1000)
    count = context['total_network_switch_count']
    if type(count) is not int or not 2 <= count <= 100:
        raise ValueError('Invalid network switch count')
    branches = context['protected_battery_branches']
    if not isinstance(branches, list) or not 1 <= len(branches) <= 100:
        raise ValueError('Invalid branch inventory')
    for branch in branches:
        text(branch, 256)
    if len(set(branches)) != len(branches):
        raise ValueError('Duplicate branch identity')
    for key in ('battery_operating_range_source', 'energy_scope', 'caveat_battery',
                'caveat_switches', 'caveat_links', 'assignment_scope'):
        text(context[key])
    exact(context['balanced_choices'], ('best_free', 'keep_v1', 'practical_compromise'))
    for value in context['balanced_choices'].values():
        text(value, 256)

    endpoints = data['design']['endpoints']
    if not isinstance(endpoints, list) or len(endpoints) != 24:
        raise ValueError('Exactly 24 endpoints required')
    ids = []
    for endpoint in endpoints:
        for key in ('id', 'kind'):
            text(endpoint[key], 256)
        for axis in ('x', 'y', 'z'):
            number(endpoint[axis], -1e6, 1e6)
        ids.append(endpoint['id'])
    if len(set(ids)) != 24:
        raise ValueError('Ambiguous endpoint identity')
    plans = data['geometry']['pairs' if kind == 'regular' else 'scenarios']
    if not isinstance(plans, list) or not 1 <= len(plans) <= 32:
        raise ValueError('Plan inventory limit')
    plan_ids = []
    for plan in plans:
        text(plan['id'], 256)
        plan_ids.append(plan['id'])
        switches, feeders = plan['switches'], plan['dc_feeders']
        if not isinstance(switches, list) or len(switches) != 2 or not isinstance(feeders, list) or len(feeders) != 2:
            raise ValueError('Exactly two switches and independent feeders required')
        assigned, switch_ids = [], []
        for switch in switches:
            text(switch['id'], 256)
            text(switch.get('candidate_id', switch['id']), 256)
            members = switch['endpoint_ids']
            if not isinstance(members, list) or not 1 <= len(members) <= 16:
                raise ValueError('Switch endpoint capacity exceeded')
            for member in members:
                text(member, 256)
            assigned.extend(members)
            switch_ids.append(switch['id'])
        if len(set(switch_ids)) != 2 or len(assigned) != 24 or set(assigned) != set(ids):
            raise ValueError('Invalid complete endpoint assignment')
        feeder_ids = []
        for feeder in feeders:
            text(feeder['switch_id'], 256)
            feeder_ids.append(feeder['switch_id'])
            for key in ('route_geometric_m', 'one_way_design_m'):
                number(feeder[key], 1e-9, 1e6)
            route = feeder.get('route_xyz')
            if route is not None:
                if not isinstance(route, list) or not 2 <= len(route) <= 1024:
                    raise ValueError('Invalid feeder route')
                for point in route:
                    if not isinstance(point, list) or len(point) != 3:
                        raise ValueError('Invalid route point')
                    for value in point:
                        number(value, -1e6, 1e6)
        if set(feeder_ids) != set(switch_ids):
            raise ValueError('Feeder identity mismatch')
    if len(set(plan_ids)) != len(plan_ids):
        raise ValueError('Duplicate plan identity')
    choices = data['geometry'].get('choices', {}) if kind == 'regular' else context['balanced_choices']
    if not isinstance(choices, dict) or any(not isinstance(v, str) or v not in plan_ids for v in choices.values()):
        raise ValueError('Choice is outside the supplied plan inventory')
    resistance = data['power']['resistance']
    number(resistance['reference_ohm_per_m'], 1e-12, 1000)
    number(resistance['connector_loop_ohm'], 0, 1000)
    number(resistance['reference_temperature_c'], -273, 1000)
    number(resistance['temperature_coefficient_per_c'], -1, 1)
    for temperature in (25, 60):
        number(1 + resistance['temperature_coefficient_per_c'] *
               (temperature - resistance['reference_temperature_c']), 1e-12, 1e6)
    number(data['power']['battery']['minimum_v'], 1, context['battery_charge_upper_v'])
    number(data['power']['energy']['battery_capacity_kwh'], 0, 1e9)
    number(data['power']['energy']['pv_daily_kwh'], 0, 1e9)
    expected = data['expected']
    exact(expected, ('schema', 'command', 'values'))
    if (expected['schema'] != 'house-fiber-atlas.dual-power-expected.v1'
            or expected['command'] != kind or expected['values'] != projection(kind, data)):
        raise ValueError('Independent scenario expectation mismatch')


def load_inputs(kind, path, pin):
    output_names(kind)
    if not isinstance(pin, str) or not re.fullmatch('[0-9a-f]{64}', pin):
        raise ValueError('Approved manifest SHA256 required')
    raw = read_regular(path, 64 * 1024)
    if digest(raw) != pin:
        raise ValueError('Manifest changed')
    manifest = load_json(raw)
    exact(manifest, ('schema', 'command', 'inputs'))
    if manifest['schema'] != 'house-fiber-atlas.dual-power-inputs.v1' or manifest['command'] != kind:
        raise ValueError('Unsupported input manifest')
    exact(manifest['inputs'], LIMITS)
    frozen, data, hashes = {}, {}, {}
    for role, limit in LIMITS.items():
        entry = manifest['inputs'][role]
        exact(entry, ('path', 'sha256'))
        if (not isinstance(entry['path'], str) or not Path(entry['path']).is_absolute()
                or not isinstance(entry['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', entry['sha256'])):
            raise ValueError('Absolute input path and SHA256 required')
        content = read_regular(entry['path'], limit)
        if digest(content) != entry['sha256']:
            raise ValueError('Input changed')
        frozen[role], data[role], hashes[role] = content, load_json(content), digest(content)
    validate(kind, data)
    return frozen, data['context'], hashes


def source_snapshot():
    return {name: read_regular(ROOT / 'scripts' / name, 1024 * 1024) for name in SOURCES}


def execute(kind, build, path, pin, output):
    if not __debug__:
        raise ValueError('Numerical assertions must remain enabled')
    frozen, context, hashes = load_inputs(kind, path, pin)
    sources = source_snapshot()
    geometry_name = 'dual-results.json' if kind == 'regular' else 'dual-balanced-alternatives.json'
    with tempfile.TemporaryDirectory(prefix='atlas-dual-power-') as temporary:
        root = Path(temporary).resolve()
        (root / 'data').mkdir(mode=0o700)
        (root / 'exports').mkdir(mode=0o700)
        for role, name in (('design', 'design.json'), ('geometry', geometry_name), ('power', 'power-design.json')):
            fd = os.open(root / 'data' / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, 'wb') as stream:
                stream.write(frozen[role])
        with contextlib.redirect_stdout(io.StringIO()):
            build(root, context)
        files = {name: read_regular(root / name, 32 * 1024 * 1024) for name in output_names(kind)}
    if source_snapshot() != sources:
        raise ValueError('Source changed during execution')
    receipt = {'schema': 'house-fiber-atlas.dual-power-execution.v1', 'command': kind,
               'inputs_sha256': pin, 'role_sha256': hashes,
               'source_sha256': {name: digest(raw) for name, raw in sources.items()},
               'output_sha256': {name: digest(raw) for name, raw in files.items()},
               'scope': 'Fresh offline fixed-scenario study; no historical attestation, equipment qualification or installation approval.'}
    name = 'dual-power-execution.json'
    write_bundle(output, {**files, name: encode(receipt)}, (*output_names(kind), name))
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
        parser.exit(1, 'Power study failed: check private inputs, approved pin and new output directory.\n')
    print(json.dumps({'output_count': len(result['output_sha256'])}))
