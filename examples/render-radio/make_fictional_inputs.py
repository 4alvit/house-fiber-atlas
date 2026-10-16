"""Create an independent five-radio, straight-line fictional input example."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from private_io import encode
from render_radio_inputs import contract
from thermal_bundle import write_bundle


def make(output):
    output = Path(output).absolute()
    name = 'analyze_mist_placement'
    schema = contract()['commands'][name]['context']
    values = {key: ('Fictional offline example' if kind == 'text' else 1.0) for key, kind in schema.items()}
    values.update(dict(zip(('selector_001', 'selector_002', 'selector_003', 'selector_004', 'selector_005'),
                           ('R0', 'R1', 'R2', 'R3', 'R4'))))
    values.update(dict(zip(('selector_006', 'selector_007', 'selector_008', 'selector_009', 'selector_010'),
                           ('N3', 'N4', 'N2', 'N5', 'N1'))))
    context = {'schema': 'house-fiber-atlas.render-radio-context.v1', 'command': name, 'values': values}
    positions = [('N1', 0), ('N2', 3), ('N3', 9), ('N4', 6), ('N5', 12)]
    design = {'endpoints': [{'id': n, 'kind': 'ap', 'room': 'room-example', 'name': 'Fictional endpoint '+n,
                             'x': x, 'y': 2, 'z': 0} for n, x in positions]}
    architecture = {'rooms': [{'id': 'room-example', 'name': 'Fictional room',
                               'polygon': [[-1, -1], [13, -1], [13, 1], [-1, 1]], 'label': [6, 0]}]}
    radios = []
    for i, (channel, start) in enumerate(zip((6, 11, 1, 1, 6), (100, 116, 132, 149, 36))):
        radios.append({'archive': f'fictional-{i}.mhtml', 'captured_at': '2000-01-01T00:00:00Z',
                       'ap_name': f'R{i}', 'design_endpoint_id': None,
                       'radio24': {'enabled': True, 'primary_channel': channel, 'width_mhz': 20,
                                   'configured_power': 'Fictional fixed setting',
                                   'statistics_power_dbm_per_chain': 10, 'clients_at_capture': 0},
                       'radio5': {'enabled': True, 'primary_channel': start, 'width_mhz': 80,
                                  'bonded_20mhz_channels': [start+j*4 for j in range(4)],
                                  'dfs_label_present': i < 3, 'configured_power_dbm_per_chain': 10,
                                  'statistics_power_dbm_per_chain': 10, 'clients_at_capture': 0}})
    files = {'source/architecture.json': encode(architecture), 'data/design.json': encode(design),
             'source/mist-radio-snapshot.json': encode({'access_points': radios}), 'context.json': encode(context)}
    sha = lambda raw: hashlib.sha256(raw).hexdigest()
    roles = {n: {'path': str(output/n), 'sha256': sha(raw)} for n, raw in files.items() if n != 'context.json'}
    manifest = {'schema': 'house-fiber-atlas.render-radio-inputs.v1', 'command': name, 'inputs': roles,
                'context': {'path': str(output/'context.json'), 'sha256': sha(files['context.json'])}}
    approval = {'schema': 'house-fiber-atlas.render-radio-approval.v1', 'command': name,
                'inputs_sha256': {n: v['sha256'] for n, v in roles.items()}, 'context_sha256': sha(files['context.json']),
                'expected': {'radio_names': ['R0', 'R1', 'R2', 'R3', 'R4'],
                             'endpoint_ids': ['N1', 'N2', 'N3', 'N4', 'N5'],
                             'cochannel_pairs': [['R0', 'R4'], ['R2', 'R3']],
                             'overlapping_pairs': {'2.4': [['R0', 'R4'], ['R2', 'R3']], '5': []}}}
    files.update({'inputs.json': encode(manifest), 'approval.json': encode(approval)})
    write_bundle(output, files, files)
    return {'inputs': str(output/'inputs.json'), 'inputs_sha256': sha(files['inputs.json']),
            'approval': str(output/'approval.json'), 'approval_sha256': sha(files['approval.json'])}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(make(args.output), indent=2))
