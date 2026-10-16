"""Explicit pinned inputs and private output bundles for thermal illustrations."""
import argparse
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
from thermal_layout_inputs import exact, number, point, sequence, text

FIGURES = {
    'attic_hydronic_figures': (('model', 'context'), ('25-hydronic-concept', '26-hydronic-performance')),
    'direct_preheat': (('layout', 'context'), ('30-direct-potable-preheat',)),
    'preheat_improvements': (('model',), ('32-preheat-improvement-comparison',)),
    'collector_improvements': (('layout', 'model'), ('31-collector-improvements',)),
    'parallel_preheat': (('model',), ('33-parallel-preheat-expansion', '34-parallel-preheat-process')),
    'water_options': (('model',), ('29-water-loop-options',)),
}
RECEIPT = 'thermal-figure-execution.json'


def bounded_model(value):
    # Complete transient reports are larger than a routing geometry input.
    pending = [(value, 0)]
    visited = 0
    while pending:
        item, depth = pending.pop()
        visited += 1
        if visited > 1_000_000 or depth > 32:
            raise ValueError('Model expansion limit')
        if isinstance(item, dict):
            pending.extend((part, depth + 1) for pair in item.items() for part in pair)
        elif isinstance(item, list):
            pending.extend((part, depth + 1) for part in item)
        elif isinstance(item, str):
            if len(item) > 65536 or '\x00' in item:
                raise ValueError('Model text limit')
        elif type(item) in (int, float) and not math.isfinite(item):
            raise ValueError('Nonfinite model input')


def quantities(row, keys):
    if not isinstance(row, dict):
        raise ValueError('Expected model record')
    for key in keys:
        number(row[key])


def indexed(rows, keys):
    sequence(rows, 1000)
    result = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Invalid model row')
        values = []
        for key in keys:
            value = row[key]
            if key.endswith('_id') or key == 'id':
                text(value)
            else:
                number(value)
            values.append(value)
        identity = tuple(values)
        if identity in result:
            raise ValueError('Duplicate model selector')
        result[identity] = row
    return result


def trace(row):
    sequence(row['draw_trace'], 10000)
    for sample in row['draw_trace']:
        quantities(sample, ('cumulative_l', 'outlet_c'))


def validate(kind, inputs):
    if kind == 'attic_hydronic_figures':
        model = inputs['model']
        quantities(model['reference_day'], ('active_heat_loss_kwh', 'buffer_heat_remaining_kwh',
                   'draw_heat_loss_kwh', 'hold_heat_loss_kwh', 'loop_heat_stranded_at_stop_kwh',
                   'net_electric_saving_kwh_at_cop3', 'useful_potable_heat_kwh'))
        for key in ('reference_thermal_cold', 'reference_thermal_warm'):
            quantities(model[key], ('heat_w',))
        sequence(model['reference_day_trace'], 10000)
        draws = 0
        for row in model['reference_day_trace']:
            quantities(row, ('elapsed_h', 'buffer_c')); text(row['stage'])
            if row['stage'] == 'draw':
                quantities(row, ('potable_outlet_c',)); draws += 1
        if not draws:
            raise ValueError('Missing modeled draw')
        exact(inputs['context'], ('winter_caption',)); text(inputs['context']['winter_caption'])
    elif kind == 'direct_preheat':
        if inputs['layout']['circuit_type'] != 'direct_potable_mains_preheat':
            raise ValueError('Unsupported circuit')
        quantities(inputs['layout'], ('common_one_way_geometry_m',))
        exact(inputs['context'], ('geometry_caption',)); text(inputs['context']['geometry_caption'])
    elif kind in ('preheat_improvements', 'collector_improvements'):
        model = inputs['model']
        rows = indexed(model['steady'], ('design_id', 'flow_lpm'))
        designs = ('base', 'surface') if kind == 'collector_improvements' else (
            'base', 'compact', 'split', 'slim', 'slim140', 'surface')
        for design in designs:
            quantities(rows[(design, 8)], ('steady_heat_w', 'total_water_l'))
        if kind == 'collector_improvements':
            layout = inputs['layout']
            point(layout['partition_riser_candidate']['attic_xyz_m'], 3)
            point(layout['manifold_xyz_m'], 3)
            quantities(layout, ('common_pair_geometry_m',))
        else:
            rows = indexed(model['transient'], ('design_id', 'schedule_id', 'attic_peak_c'))
            for design in ('base', 'compact', 'surface'):
                for schedule in ('morning', 'sun', 'evening', 'distributed'):
                    quantities(rows[(design, schedule, 45)], ('delivered_signed_heat_kwh',))
            for design in ('base', 'surface'):
                trace(rows[(design, 'sun', 45)])
    elif kind == 'parallel_preheat':
        model = inputs['model']
        designs = indexed(model['designs'], ('id',))
        steady = indexed(model['steady'], ('design_id', 'flow_lpm'))
        transient = indexed(model['transient'], ('design_id', 'schedule_id', 'attic_peak_c'))
        for design in ('two50', 'four50', 'six50', 'eight50'):
            text(designs[(design,)]['name'])
            quantities(steady[(design, 8)], ('active_water_l',))
            trace(transient[(design, 'sun', 45)])
    elif kind == 'water_options':
        rows = indexed(inputs['model']['buffer_cases'], ('buffer_l',))
        quantities(rows[(100,)], ('useful_potable_heat_kwh', 'net_electric_saving_kwh_at_cop3'))
    else:
        raise ValueError('Unknown figure command')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load_inputs(kind, path, pin):
    roles, _ = FIGURES[kind]
    if not isinstance(pin, str) or not re.fullmatch('[0-9a-f]{64}', pin):
        raise ValueError('Independent manifest digest required')
    raw = read_regular(path, 64 * 1024)
    if digest(raw) != pin:
        raise ValueError('Manifest digest mismatch')
    manifest = load_json(raw)
    exact(manifest, ('schema', 'figure', 'inputs'))
    if manifest['schema'] != 'house-fiber-atlas.thermal-figure-inputs.v1' or manifest['figure'] != kind:
        raise ValueError('Manifest does not match figure command')
    exact(manifest['inputs'], roles)
    snapshots = {}
    total = 0
    for role in roles:
        entry = manifest['inputs'][role]
        exact(entry, ('path', 'sha256'))
        if (not isinstance(entry['path'], str) or not Path(entry['path']).is_absolute()
                or not isinstance(entry['sha256'], str) or not re.fullmatch('[0-9a-f]{64}', entry['sha256'])):
            raise ValueError('Invalid input binding')
        content = read_regular(entry['path'], 16 * 1024 * 1024)
        total += len(content)
        if total > 24 * 1024 * 1024 or digest(content) != entry['sha256']:
            raise ValueError('Input digest or size mismatch')
        snapshots[role] = content
    inputs = {role: load_json(content) for role, content in snapshots.items()}
    for value in inputs.values():
        bounded_model(value)
    validate(kind, inputs)
    return inputs, {role: digest(content) for role, content in snapshots.items()}


def source_hashes(kind):
    names = [f'render_{kind}.py', 'thermal_figure_inputs.py', 'thermal_layout_inputs.py',
             'thermal_bundle.py', 'private_io.py']
    if kind == 'attic_hydronic_figures':
        names += ['analyze_attic_hydronics.py', 'thermal_inputs.py', 'numerical/hydronics.py', 'numerical/__init__.py']
    return {name: digest(read_regular(ROOT / 'scripts' / name, 1024 * 1024)) for name in names}


def execute(kind, build, path, pin, output):
    if not __debug__:
        raise ValueError('Model assertions must be enabled')
    inputs, hashes = load_inputs(kind, path, pin)
    before = source_hashes(kind)
    allowed = tuple(f'thermal-figures/{stem}.{ext}' for stem in FIGURES[kind][1] for ext in ('svg', 'png'))
    files = {}

    def write_figure(fig, name, **kwargs):
        if name not in allowed or name in files:
            raise ValueError('Unexpected or duplicate figure output')
        buffer = io.BytesIO()
        extension = name.rsplit('.', 1)[1]
        fig.savefig(buffer, format=extension, **kwargs)
        raw = buffer.getvalue()
        if extension == 'svg':
            raw = ('\n'.join(line.rstrip() for line in raw.decode().splitlines()) + '\n').encode()
        files[name] = raw

    previous = os.environ.get('MPLCONFIGDIR')
    with tempfile.TemporaryDirectory(prefix='atlas-figure-') as temporary:
        os.environ['MPLCONFIGDIR'] = temporary
        try:
            build(inputs, write_figure)
        finally:
            if previous is None:
                os.environ.pop('MPLCONFIGDIR', None)
            else:
                os.environ['MPLCONFIGDIR'] = previous
    if source_hashes(kind) != before or set(files) != set(allowed):
        raise ValueError('Changed source or incomplete figure set')
    receipt = {'schema': 'house-fiber-atlas.thermal-figure-execution.v1', 'figure': kind,
               'inputs_sha256': pin, 'role_sha256': hashes, 'source_sha256': before,
               'output_sha256': {name: digest(raw) for name, raw in files.items()},
               'scope': 'Fresh rendering of selected inputs; no historical freshness or field-approval claim.'}
    write_bundle(output, {**files, RECEIPT: encode(receipt)}, (*allowed, RECEIPT))
    return receipt


def run(kind, build):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--inputs-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        receipt = execute(kind, build, args.inputs, args.inputs_sha256, args.output)
    except (OSError, ValueError, TypeError, LookupError, OverflowError, RecursionError, AssertionError):
        parser.exit(1, 'Figure rendering failed: check private inputs, approved digest and new output directory.\n')
    print(json.dumps({'output_count': len(receipt['output_sha256'])}))
